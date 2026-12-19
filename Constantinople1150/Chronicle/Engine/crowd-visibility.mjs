import * as THREE from 'three'
import { witnesses } from './witnesses.mjs'
import { landmark } from './crowd-contact.mjs'

const {smoothstep} = THREE.MathUtils
const left = new THREE.Vector3(), right = new THREE.Vector3()

export function sightline(speaker) {
  if (!speaker) return null
  return witnesses[speaker.id] ?? (speaker.kind === 'person' ? speaker : null)
}

// Apply this in the renderer only. Crossings must never change the visitor's
// collision, a citizen's task or the clock on either side of a conversation.
export function coverage(camera, target, x, y, floor, top, scale) {
  const dx = x - camera.x, dy = y - camera.z
  const over = Math.max(floor - camera.y, camera.y - top, 0)
  const distance = Math.sqrt(dx*dx + dy*dy + over*over)
  const near = smoothstep(distance, .289 * scale, .435 * scale)
  if (!target) return near
  const vx = target.x - camera.x, vy = target.y - camera.z
  const span = vx*vx + vy*vy
  if (span < .001) return near
  const t = (vx*dx + vy*dy) / span
  if (t <= 0 || t > 1.11) return near
  const height = camera.y + (target.z + 1.36 - camera.y) * t
  const vertical = Math.max(floor - height, height - top, 0)
  const lateral = Math.abs(vx*dy - vy*dx) / Math.sqrt(span)
  const gap = Math.sqrt(lateral*lateral + vertical*vertical)
  const radius = .30 * scale + .13 * t
  const cross = smoothstep(gap, radius, radius + .15)
  // Preserve bystanders beyond the speaker even in a long lens.
  const tail = smoothstep(t, .92, 1.11)
  return Math.min(near, Math.max(cross, tail))
}

export function personCoverage(camera, target, actor, n, marks, poses, offset, world) {
  if (actor.role === 2 && marks) {
    // The work cycles can move a worker metres from the route origin.
    landmark(marks.eye_l, poses, offset, world, left)
    landmark(marks.eye_r, poses, offset, world, right)
    const center = left.lerp(right, .5)
    return coverage(camera, target, center.x, center.z, n.z, center.y + .13, actor.scale)
  }
  const lead = .087 * actor.scale
  const top = n.z + (actor.seated ? 1.25 : 1.81) * actor.scale
  return coverage(camera, target, n.x + lead * Math.cos(n.a), n.y + lead * Math.sin(n.a), n.z, top, actor.scale)
}

// Separate thresholds for approaching and leaving a level prevent a small
// sway of the shoulder camera from toggling an entire outfit every frame.
export function chooseLevel(profile, distance, last, previous) {
  const {near, medium, low} = profile
  const pick = Math.min(last, distance < near ? 0 : distance < medium ? 1 : distance < low ? 2 : 3)
  if (previous === undefined || previous === pick) return pick
  if (previous < pick) {
    const upper = previous === 0 ? near : previous === 1 ? medium : low
    if (distance < upper * 1.08) return previous
  } else {
    const lower = previous === 1 ? near : previous === 2 ? medium : low
    if (distance > lower * .92) return previous
  }
  return pick
}

export function adjacentLevel(profile, distance, lod) {
  const {near, medium, low} = profile
  const lower = lod === 0 ? 0 : lod === 1 ? near : lod === 2 ? medium : low
  const upper = lod === 0 ? near : lod === 1 ? medium : lod === 2 ? low : Infinity
  if (distance < lower * 1.12) return lod - 1
  if (distance > upper * .88) return lod + 1
}

// Light admits just the nearest centrally framed person to the expensive
// face and garment silhouette. Keep that choice through small crossings.
export function closeSubject(people, camera, previous, distance) {
  const p = camera.position
  let best = Infinity, choice = null
  for (const actor of people) {
    if (!actor.enabled) continue
    const d2 = (actor.x - p.x)**2 + (actor.y - p.z)**2 + (actor.z + .92 - p.y)**2
    if (d2 > (distance * 1.12)**2) continue
    left.set(actor.x, actor.z + 1.39, actor.y).applyMatrix4(camera.matrixWorldInverse)
    if (left.z >= -.12) continue
    const lateral = camera.projectionMatrix.elements[0] * left.x / -left.z
    if (Math.abs(lateral) > 1.27) continue
    const score = d2 * (1 + .68 * lateral*lateral) * (actor === previous ? .76 : 1)
    if (score < best) {
      choice = actor
      best = score
    }
  }
  return choice
}

export function nearestLoaded(levels, lod, first = 0) {
  for (let i = 1; i < levels.length; i++) {
    if (levels[lod+i]?.mesh) return levels[lod+i]
    if (lod-i >= first && levels[lod-i]?.mesh) return levels[lod-i]
  }
}

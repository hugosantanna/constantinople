import * as THREE from 'three'
import { clamp } from './ground.mjs'
import { readPart } from './delivery.mjs'

// All offsets are in the Y-up, +Z forward rest frame. This layer writes
// no grip, spine, cloth or item joints. Restore the exact mixer output
// before every sample. Three skips unchanged tracks on update(0).
const facial = /^(chin|lip_(upper|lower)(_[lr])?|(brow|crease|cheek|globe|lid)_[lr])$/
const up = new THREE.Vector3(0, 1, 0)
const straight = new THREE.Quaternion()
const axes = new THREE.Euler()
const q = new THREE.Quaternion(), inverse = new THREE.Quaternion()
const eyes = new THREE.Vector3(), aim = new THREE.Vector3()
const reference = new THREE.Vector3(), detail = new THREE.Vector3(), local = new THREE.Vector3()
const hand = new THREE.Vector3(), front = new THREE.Vector3()
const pitchOf = v => -Math.atan2(v.y, Math.hypot(v.x, v.z))
const yawOf = v => Math.atan2(v.x, v.z)
const residual = (a, cap) => a - clamp(a * .39, -cap, cap)

function sampleFace(root, source) {
  const take = {}
  for (const clip of source.animations) {
    if (!['idle', 'talk'].includes(clip.name)) continue
    const steps = []
    for (const track of clip.tracks) {
      const [bone, property] = track.name.split('.')
      if (!facial.test(bone) || !['position', 'quaternion'].includes(property)) continue
      const target = root.getObjectByName(bone)?.[property]
      if (!target) continue
      const sample = track.createInterpolant()
      const value = target.clone()
      steps.push((seconds, weight) => {
        value.fromArray(sample.evaluate(seconds))
        if (weight === 1) target.copy(value)
        else if (target.isQuaternion) target.slerp(value, weight)
        else target.lerp(value, weight)
      })
    }
    take[clip.name] = (t, weight = 1) => {
      const u = t % clip.duration
      for (const step of steps) step(u, weight)
    }
  }
  return take
}

function orient(v, yaw, pitch, roll = 0) {
  return q.setFromEuler(axes.set(
    clamp(-Math.atan2(v.y, Math.hypot(v.x, v.z)), -pitch, pitch),
    clamp(Math.atan2(v.x, v.z), -yaw, yaw),
    roll, 'YXZ'))
}

export class Attention {
  constructor(root, source) {
    const joint = name => root.getObjectByName(name)
    this.root = root
    this.head = joint('head')
    this.neck = joint('neck_01')
    this.eyes = joint('eyes')
    this.globes = [joint('globe_l'), joint('globe_r')].filter(Boolean)
    this.lids = [joint('lid_l'), joint('lid_r')]
    this.lidRest = this.lids.map(lid => lid?.position.z)
    this.brows = [joint('brow_l'),joint('brow_r')].filter(Boolean)
    this.chin = joint('chin')
    this.k = source.descriptor.height / 1.731
    this.face = sampleFace(root, source)
    this.fields = []
    const watch = target => this.fields.push({ target, base: target.clone(), posed: target.clone() })
    root.traverse(child => {
      if (facial.test(child.name)) {
        watch(child.position)
        watch(child.quaternion)
      }
    })
    for (const joint of [this.head,this.neck]) if (joint) watch(joint.quaternion)
    this.releaseTime = 0
  }

  restore() {
    if (!this.changed) return
    for (const { target, base } of this.fields) target.copy(base)
    this.changed = false
  }

  hold() {
    for (const { target, base } of this.fields) base.copy(target)
    this.changed = true
  }

  // Step away, or cut straight to the authored combat performance.
  release(dt, cut = false) {
    this.releaseTime = cut ? 0 : Math.max(0, this.releaseTime - dt)
    if (!this.releaseTime) return
    this.hold()
    const t = this.releaseTime / .285, f = t * t * (3 - 2 * t)
    for (const { target, posed } of this.fields) {
      if (target.isQuaternion) target.slerp(posed, f)
      else target.lerp(posed, f)
    }
    this.neck?.updateMatrixWorld(true)
  }

  perform(part, t, listener, prop, steady, clip) {
    const cue = readPart(part, t, steady)
    this.hold()
    const cough = clip === 'cough' && t < 1.45
    if (!cough && this.face.talk && this.face.idle) {
      // Keep lid rotation AND translation together, including during a
      // suspended handoff. The cheeks and the brows still move between words.
      if (t < part.end + .28) this.face.talk(t * part.tuning.tempo)
      if (t > part.end) this.face.idle(t - part.end, clamp((t - part.end) / .28, 0, 1))
      if (this.chin) {
        const jaw = this.k * (.107 + .032 * Math.sin(2.03 * t) + cue.jaw * .92)
        this.chin.position.y = -.0039 * jaw
        this.chin.position.z = -.0013 * jaw
      }
      for (const brow of this.brows) brow.position.y += this.k * .00168 * cue.brow
    }
    if (listener && this.eyes && this.head && this.neck && cue.contact) {
      this.lookAt(cue, listener, prop, cough ? .17 : 1)
    }
    this.neck?.updateMatrixWorld(true)
    for (const { target, posed } of this.fields) posed.copy(target)
    this.releaseTime = .285
    return cue
  }

  lookAt(cue, listener, prop, weight) {
    const contact = cue.contact * weight
    this.eyes.getWorldPosition(eyes)
    reference.copy(listener).sub(eyes)
    if (reference.lengthSq() < .05) return
    reference.applyAxisAngle(up, cue.side).add(eyes)
    const useProp = prop?.visible && (cue.look || cue.follow)
    if (useProp) {
      prop.getWorldPosition(detail)
      detail.y += .045
    } else detail.copy(reference)
    // The head follows a glance a moment later. Limit the added motion
    // relative to the authored angle, especially when pointing or coughing.
    this.head.getWorldQuaternion(inverse)
    const basePitch = pitchOf(front.set(0, 0, 1).applyQuaternion(inverse))
    inverse.invert()
    local.copy(reference).sub(eyes).applyQuaternion(inverse)
    hand.copy(detail).sub(eyes).applyQuaternion(inverse)
    // Interpolate angles. A point in a hand is much closer than the
    // visitor, and a linear sweep between them accelerates at the wrist.
    const offset = v => clamp(residual(pitchOf(v), .138), -.341, Math.max(0, .579 - basePitch))
    const lo = THREE.MathUtils.lerp(offset(local), offset(hand), cue.follow) + cue.nod
    const yaw = THREE.MathUtils.lerp(clamp(yawOf(local) * .54, -.275, .275),
      clamp(yawOf(hand) * .63, -.275, .275), cue.follow)
    q.setFromEuler(axes.set(lo * .31, yaw * .31, 0, 'YXZ'))
    this.neck.quaternion.multiply(q.slerp(straight, 1 - contact))
    q.setFromEuler(axes.set(lo * .69, yaw * .69, cue.tilt, 'YXZ'))
    this.head.quaternion.multiply(q.slerp(straight, 1 - contact))
    this.head.getWorldQuaternion(inverse).invert()
    aim.lerpVectors(reference, detail, cue.look)
    for (const [index, globe] of this.globes.entries()) {
      globe.getWorldPosition(local)
      local.subVectors(aim, local).applyQuaternion(inverse)
      // The opening and pupil centre sit slightly below the rotation
      // centre. Moving the origin preserves the straight-ahead +Z ray.
      local.y += this.k * .00248
      const rotation = orient(local, .252, .197)
      globe.quaternion.slerp(rotation, contact * .953)
      // Follow a downward glance with the upper rim. Leave full closure
      // untouched, including the outward travel over the cornea.
      const lid = this.lids[index]
      if (!lid) continue
      const open = clamp(1 - lid.quaternion.x / .29, 0, 1)
      const tilt = Math.max(0, globe.quaternion.x) * 1.52 * contact * open
      lid.quaternion.multiply(q.setFromEuler(axes.set(tilt, 0, 0, 'YXZ')))
      if (lid.position.z >= this.lidRest[index] - .00001) lid.position.z += tilt * this.k * .0021
    }
  }
}

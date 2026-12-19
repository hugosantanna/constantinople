import { bearing, distance, clamp } from './ground.mjs'

// The game marker stays at street level. The gallery deck, actor and lens
// are in survey metres. Do not snap the witness to the navigation floor.
export const witnesses = {
  well: { id: 'zoe', x: -172.16357, y: 165.72663, z: 2.819, a: 4.4243643,
    lens: { x: -172.87373, y: 163.75201, z: 3.949 } },
  milion: { id: 'stranger', x: -126.18249, y: 115.90475, z: -.381, a: 2.94961,
    lens: { x: -128, y: 116, z: 1.119 } }
}

export function present(id, story) {
  return id === 'well' || (id === 'milion' && story.flags.includes('tablet') && !story.ending)
}

export function performance(line) {
  if (!line) return null
  if (line.node === 'shutter') return { ...line, gesture: 'cough' }
  // Once the player catches the tablet it is no longer in Zoe's hands.
  if (line.node === 'catch') return { ...line, prop: null, gesture: 'talk' }
  return line
}

export function witnessShot(site, actor, node, narrow, aspect) {
  const lens = site.lens
  const gallery = site.id === 'zoe'
  const focus = { x: site.x, y: site.y, z: site.z + (gallery ? 1.25 : 1.30) }
  const lowering = gallery && node === 'rope' && actor.current === 'lower_tablet' && actor.prop
  let fov = narrow ? 49 : 39
  if (lowering) {
    // Start on the face. Follow the animation down, easing into a close
    // look at the tablet. Cue time is shared with the pose editor.
    const t = clamp((actor.elapsed - .14) / 1.08, 0, 1)
    const blend = t * t * (3 - 2 * t)
    const e = actor.prop.matrixWorld.elements
    focus.x += (e[12] - focus.x) * blend
    focus.y += (e[14] - focus.y) * blend
    focus.z += (e[13] - focus.z + .022) * blend
    fov -= blend * (narrow ? 11 : 18)
  }
  const horizontal = Math.max(.1, distance(focus, lens))
  const crop = narrow ? 0 : Math.atan(Math.min(.54, Math.tan(fov * Math.PI / 360) * aspect * .4))
  const pitch = Math.atan2(focus.z - lens.z, horizontal)
  const tilt = narrow ? pitch - .174 * fov / 49 : Math.atan2(focus.z - lens.z, horizontal * Math.cos(crop))
  const range = Math.hypot(horizontal, focus.z - lens.z)
  const depth = range * Math.cos(crop) * Math.cos(tilt - pitch)
  return { lens, yaw: bearing(lens, focus) + crop, tilt, fov,
    depth: Math.max(.2, depth - (lowering ? .02 : .2)), aperture: lowering ? 1.4 : 2.6 }
}

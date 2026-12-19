import { bearing, distance, offset } from './ground.mjs'

// The beam at the front of the goldsmith's stall is at eye level. Look
// under it from the customer's side, between the post and the pan cords.
// A household balance has a different bench and uses its own site camera.
export function atCounter(site) {
  return site?.id === 'scale' && site.source === 'models' &&
    site.objects?.[0]?.kind === 'TrayBalance' && Boolean(site.target)
}

export function balanceShot(site, narrow, aspect) {
  const side = site.a + Math.PI / 2
  const lens = offset(offset(site, site.a, .2), side, -.15)
  lens.z = site.z + 1.216
  const focus = offset(site.target, side, narrow ? .15 : .064)
  focus.z = site.target.z + (narrow ? -.335 : .005)
  const fov = narrow ? 65 : 60
  const crop = narrow ? 0 : Math.atan(Math.min(.63, Math.tan(fov * Math.PI / 360) * aspect * .405))
  const depth = distance(lens, focus) * Math.cos(crop)
  return { lens, fov, yaw: bearing(lens, focus) + crop,
    tilt: Math.atan2(focus.z - lens.z, depth), depth: depth + .27, aperture: 1.12 }
}

// Bounce from the open side of the stall. Reuse the portrait light so the
// scales, hanging strings and cashier all share a direction and falloff.
export function counterBounce(site) {
  const p = offset(offset(site.target, site.a, -.08), site.a - Math.PI / 2, .88)
  return { ...p, z: site.target.z + .63 }
}

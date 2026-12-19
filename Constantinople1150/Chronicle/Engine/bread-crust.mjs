import { MathUtils } from 'three'

// A linear unroll would collapse the inner wall to one texel. Match the
// circumferential and radial scales on a round tube instead. Integrating
// d(log radius) = ds / (.09 + .054 sin t) gives this half-angle form, with
// .072 = sqrt(.09² - .054²) and about .05 metres of crust per radian.
function ringRadius(turn) {
  const phase = Math.atan((.09 * Math.tan(.5 * turn) + .054) / .072)
  return .09 * Math.exp(.1 / .072 * (phase - Math.atan(.054 / .072)))
}

// District/Tools/bread.py authors a flat projection over the stamped crowns.
// Unroll just the curved shoulder in metres, measured along an ellipse in
// radial section. The ring has an exposed inner face as well as an outer one.
// The return under the loaf stays on the original flat underside.
export function breadCrust({ models, surfaces }, mode = new URLSearchParams(globalThis.location?.search).get('crust')) {
  if (!models || !surfaces || mode === 'source') return
  const crust = surfaces.findIndex(s => s.name === 'HotCrust')
  if (crust < 0) return
  const batches = new Map()
  for (let i = 0; i < 4; i++) {
    const model = models['BreadBatch' + i]
    if (model?.materials.includes(crust)) batches.set(model, i === 2)
  }
  if (!batches.size) return

  return (geometry, model) => {
    const ring = batches.get(model)
    if (ring === undefined) return // Includes crumbs sharing HotCrust on the counter.
    const { position, uv, aSurface } = geometry.attributes
    for (let i = 0; i < position.count; i++) {
      if (aSurface.getX(i) !== crust) continue
      const x = position.getX(i), z = position.getZ(i), h = position.getY(i)
      const r = Math.hypot(x,z)
      if (h <= .005 || r < (ring ? .01 : .077)) continue
      const turn = Math.atan2((r - .09) / .059, (h - (ring ? .044 : .049)) / .054)
      const arc = ring ? ringRadius(turn) : .09 + turn * .055
      const scale = arc / (r * .353)
      const weight = MathUtils.smoothstep(h, .005, .016) * (ring ? 1 : MathUtils.smoothstep(r, .077, .1))
      uv.setXY(i, MathUtils.lerp(uv.getX(i), .5 + x * scale, weight),
        MathUtils.lerp(uv.getY(i), .432 + z * scale, weight))
    }
  }
}

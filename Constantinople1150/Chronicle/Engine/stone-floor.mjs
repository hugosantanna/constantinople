import * as THREE from 'three'

// A reading of arcades.market_marker, in its local frame. Only the single
// uninterrupted field inside banded_floor has new cuts. Keep the thin inlays,
// supports, panels, slab perimeter, walking height and collision survey.
const half = 8.092
const center = [-128, 116], angle = -6 * Math.PI / 180
const ca = Math.cos(angle), sa = Math.sin(angle)
const axes = [-half, -7.59, -6.081, -4.546, -3.011, -1.505, 0, 1.505, 3.011, 4.546, 6.081, 7.59, half]
const columns = axes.flatMap((x, i) => x >= -3.011 && x < 3.011 ? [x, (x + axes[i + 1]) * .5] : [x])
const corners = [[-1,-1], [-1,1], [1,1], [1,-1]]
// A shallow fall into each joint. The shader resolves the narrow gap using
// the footprint of a pixel, even on the far side of the Milion.
const rings = [[0,.0021,.051], [.024,0,0]]
const count = (columns.length - 1) * (axes.length - 1)
const vertices = count * rings.length * 4
const indices = count * (24 * (rings.length - 1) + 6)

// Cut the joint once for both neighbours. Keep the original perimeter and
// the bearing lines under the square piers. The restored course beside the
// cart sits slightly off centre, with a longer replacement at one corner.
function joint(i, j) {
  const x = columns[i], z = axes[j]
  if (Math.abs(x) > 7.55 || Math.abs(z) > 7.55) return [x,z]
  const dx = Math.abs(x) < 3 ? .012 * Math.sin(19*i + 13*j) : 0
  const dz = Math.abs(z) < 3 ? .009 * Math.sin(17*i - 21*j) : 0
  const repair = z > 3 && i === 7 ? .103 : z > 3 && i === 8 ? -.041 : 0
  return [x + dx + repair, z + dz]
}

// The simplified geometry has a different vertex order. Verify all four top
// corners and both triangles on each load, or leave an unfamiliar bake intact.
function survey(geometry, marble) {
  const { position, normal, aSurface } = geometry.attributes
  const ix = geometry.index.array
  const points = new Set(), faces = []
  for (let j = 0; j < ix.length; j += 3) {
    const a = ix[j], b = ix[j+1], c = ix[j+2]
    if (aSurface.getX(a) !== marble || normal.getY(a) < .999 || Math.abs(position.getY(a) + .391) > .001) continue
    points.add(a).add(b).add(c)
    faces.push(j)
  }
  if (faces.length !== 2 || points.size !== 4) return null
  const ordered = []
  for (const [sx, sy] of corners) {
    const x = center[0] + (sx * ca - sy * sa) * half
    const z = center[1] + (sx * sa + sy * ca) * half
    const i = [...points].find(j => Math.hypot(position.getX(j) - x, position.getZ(j) - z) < .001)
    if (i === undefined || aSurface.getX(i) !== marble || normal.getY(i) < .999 ||
        Math.abs(position.getY(i) + .391) > .001) return null
    ordered.push(new THREE.Vector3().fromBufferAttribute(position, i))
  }
  return { ordered, faces }
}

// A bookmatched pair of flags is cut from neighbouring pieces of the same plate.
// Keep a 2.73 m repeat on each face. Turn occasional replacement stones.
function stock(i, j) {
  const pair = i >= 4 && i < 12
  const key = j * 19 + (pair ? i & ~1 : i)
  const n = step => {
    const x = Math.imul(key * 103 + step, 0x9e3779b9)
    return (Math.imul(x ^ (x >>> 16), 0x21f0aaad) >>> 0) / 4294967296
  }
  const direction = Math.abs(j - 5.5) > Math.abs(i - 7.5) * .55
  const turn = ((direction !== (n(2) < .12)) ? .5 : 0) * Math.PI + (n(3) - .5) * .34
  const c = Math.cos(turn) / 2.73, s = Math.sin(turn) / 2.73
  const reflect = pair && i % 2
  const seam = columns[i + (reflect ? 0 : 1)]
  const u = n(5), v = n(7)
  const tone = .599 + .17 * n(11)
  return { tone, uv: (x, z) => {
    const a = reflect ? seam - x : x - seam
    return [u + a * c - z * s, v + z * c + a * s]
  } }
}

// Grow attributes only for this one model. Positions are bilinear samples of
// the decoded perimeter, preserving its quantisation across the two levels.
export function cutMilion(geometry, marble) {
  const source = survey(geometry, marble)
  if (!source) return
  const existing = geometry.attributes.position.count
  for (const [name, attr] of Object.entries(geometry.attributes)) {
    const array = new attr.array.constructor(attr.array.length + attr.itemSize * vertices)
    array.set(attr.array)
    geometry.setAttribute(name, new THREE.BufferAttribute(array, attr.itemSize, attr.normalized))
  }
  const { position, normal, aSurface, uv, color } = geometry.attributes
  const finish = new Uint8Array(position.count)
  finish.fill(20, existing)
  geometry.setAttribute('aLined', new THREE.BufferAttribute(finish, 1))
  const old = geometry.index.array, [first, last] = source.faces
  const next = new Uint32Array(old.length - 6 + indices)
  next.set(old.subarray(0, first))
  next.set(old.subarray(first + 3, last), first)
  next.set(old.subarray(last + 3), last - 3)
  let k = old.length - 6, vertex = existing
  const [a, b, c, d] = source.ordered
  const p = new THREE.Vector3(), q = new THREE.Vector3()
  const edge = half * 2
  for (let j = 0; j < axes.length - 1; j++) for (let i = 0; i < columns.length - 1; i++) {
    const plate = stock(i, j)
    for (const [width, depth, slope] of rings) {
      const base = vertex
      for (const [sx, sz] of corners) {
        const [u, v] = joint(i + (sx > 0), j + (sz > 0))
        const x = u - sx * width, z = v - sz * width
        const s = (x + half) / edge, t = (z + half) / edge
        p.lerpVectors(a, d, s).lerp(q.lerpVectors(b, c, s), t)
        // The original perimeter meets the existing bevel without a gap.
        const rim = Math.abs(x) === half || Math.abs(z) === half
        position.setXYZ(vertex, p.x, p.y - (rim ? 0 : depth), p.z)
        normal.setXYZ(vertex, (ca*sx - sa*sz)*slope, Math.sqrt(1 - 2*slope*slope), (sa*sx + ca*sz)*slope)
        // Store local coordinates and reflectance in the existing colour
        // channels. Adjacent flags have independent UV origins.
        color.setXYZ(vertex, (sx > 0 ? 1 : 0) - sx * width / (columns[i+1]-columns[i]),
          (sz > 0 ? 1 : 0) - sz * width / (axes[j+1]-axes[j]), plate.tone)
        uv.setXY(vertex, ...plate.uv(x, z))
        aSurface.setX(vertex, marble)
        vertex++
      }
      if (width) for (let n = 0; n < 4; n++) {
        const u = base + n, v = base + (n + 1) % 4
        next.set([u-4, v-4, v, u-4, v, u], k)
        k += 6
      }
    }
    next.set([vertex - 4, vertex - 3, vertex - 2, vertex - 4, vertex - 2, vertex - 1], k)
    k += 6
  }
  geometry.setIndex(new THREE.BufferAttribute(next, 1))
}

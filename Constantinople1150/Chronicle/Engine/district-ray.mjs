// Static district triangles only. Local axes in a report always match Ground
// (east, south, up). Three uses east, up, south during intersection.
import * as T from 'three'
import { matrixFor } from './assets.mjs'

const point = p => [p.x, p.z, p.y]
const vector = p => new T.Vector3(p[0], p[2], p[1])
const sameTransform = (m, a, offset) => m.elements.every((v, i) => Math.fround(v) === a[offset + i])
const finite = array => Array.isArray(array) && array.length === 3 && array.every(Number.isFinite)
const intersectionMaterial = new T.MeshBasicMaterial({ side:T.DoubleSide })

// Frustum culling packs active transforms into the first N slots each frame.
// A drawn instance index is *not* the row in the source. Resolve the original
// row on demand and report identical transforms rather than guessing a tag.
function placement(batch, slot) {
  if (batch.rows.has(slot)) return batch.rows.get(slot)
  const indices = []
  for (const [index, row] of batch.model.instances.entries()) {
    if (row[8] !== 'Interpretation' && sameTransform(matrixFor(row), batch.matrices, slot * 16)) indices.push(index)
  }
  const instance = indices[0] ?? null
  const match = { instance, matches:indices.length, tag:batch.model.instances[instance]?.[8] ?? '' }
  batch.rows.set(slot, match)
  return match
}

function batch(name, model, level, geometry, matrices, world, extent) {
  if (!geometry.boundingBox) geometry.computeBoundingBox()
  const mesh = new T.Mesh(geometry, intersectionMaterial)
  return { name, model, level, mesh, matrices, world, extent, rows:new Map() }
}

export function freezeDistrict(district, camera) {
  // Geometry is immutable in a streamed batch. Keep the arrays alive only
  // for this inspection. Matrices, the camera and active counts may change.
  const batches = []
  for (const { mesh, name, model, info, extent } of district.levels) {
    if (!mesh?.visible || !mesh.count) continue
    const matrices = mesh.instanceMatrix.array.slice(0, mesh.count * 16)
    batches.push(batch(name, model, model.levels.indexOf(info), mesh.geometry, matrices,
      mesh.matrixWorld.clone(), extent?.clone().expandByScalar(.0001)))
  }
  const lens = camera.clone(false)
  lens.matrixWorld.copy(camera.matrixWorld)
  lens.matrixWorldInverse.copy(camera.matrixWorldInverse)
  return { batches, lens, data:district.data, loading:district.stats.loading ?? 0 }
}

export function frameRay({lens}, x, y) {
  if (![x, y].every(n => Number.isFinite(n) && n >= 0 && n <= 1))
    throw new RangeError('Expected positions within the frame')
  const cast = new T.Raycaster()
  cast.setFromCamera(new T.Vector2(2 * x - 1, 1 - 2 * y), lens)
  const scale = cast.ray.direction.dot(lens.getWorldDirection(new T.Vector3()))
  return { origin:point(cast.ray.origin), direction:point(cast.ray.direction),
    near:lens.near / scale, far:lens.far / scale }
}

function castFrom(ray) {
  if (!finite(ray?.origin) || !finite(ray?.direction) || !Number.isFinite(ray.near) || ray.near < 0 ||
      !Number.isFinite(ray.far) || ray.far <= ray.near || Math.abs(Math.hypot(...ray.direction) - 1) > 1e-5)
    throw new RangeError('Invalid district ray')
  return new T.Raycaster(vector(ray.origin), vector(ray.direction).normalize(), ray.near, ray.far)
}

function outline(lens, mesh, face) {
  if (!lens) return null
  const vertices = []
  for (const i of [face.a, face.b, face.c]) {
    const v = new T.Vector3().fromBufferAttribute(mesh.geometry.attributes.position, i)
      .applyMatrix4(mesh.matrixWorld).project(lens)
    if (v.z < -1 || v.z > 1) return null
    vertices.push([(1 + v.x) / 2, (1 - v.y) / 2])
  }
  return vertices
}

function probe({ batches, lens, data }, ray) {
  const cast = castFrom(ray)
  const out = []
  const bounds = new T.Box3()
  const contacts = []
  const transform = new T.Matrix3()
  for (const group of batches) {
    const { mesh, level, model, extent } = group
    if (extent && !cast.ray.intersectsBox(extent)) continue
    const { aSurface } = mesh.geometry.attributes
    for (let slot = 0; slot < group.matrices.length / 16; slot++) {
      const world = mesh.matrixWorld.fromArray(group.matrices, slot * 16).premultiply(group.world)
      if (!cast.ray.intersectsBox(bounds.copy(mesh.geometry.boundingBox).applyMatrix4(world))) continue
      contacts.length = 0
      mesh.raycast(cast, contacts)
      for (const hit of contacts) {
        const { face } = hit
        const surfaceId = aSurface?.getX(face.a)
        const surface = data.surfaces[surfaceId]
        const normal = face.normal.clone().applyMatrix3(transform.getNormalMatrix(world)).normalize()
        out.push({ model:group.name, ...placement(group, slot), level, id:model.levels[level].id,
          surface:surface?.name ?? null, surfaceId:surfaceId ?? null, layer:surface?.layer ?? null,
          face:hit.faceIndex, distance:hit.distance, position:point(hit.point), normal:point(normal),
          triangle:outline(lens, mesh, face) })
      }
    }
  }
  out.sort((a,b) => a.distance - b.distance || a.face - b.face)
  // A ray on a triangle edge often touches two faces of the same sheet.
  return out.filter((hit, i) => {
    const prev = out[i - 1]
    return !prev || hit.distance - prev.distance > 1e-5 || hit.id !== prev.id ||
      hit.instance !== prev.instance || hit.surfaceId !== prev.surfaceId || hit.model !== prev.model
  })
}

export function probeFrame(frame, x, y) {
  const ray = frameRay(frame, x, y)
  return { x, y, ray, hits:probe(frame, ray) }
}

// The command-line reader uses the exact same intersection code on a single
// authored instance. Round to float32 just as a hardware instance does.
export function probeInstance(data, name, instance, level, geometry, ray) {
  const model = Object.hasOwn(data.models, name) && data.models[name]
  if (!model || !Number.isInteger(instance) || !model.instances[instance] ||
      !Number.isInteger(level) || !model.levels[level]) throw new RangeError('Invalid district instance')
  const matrix = new Float32Array(matrixFor(model.instances[instance]).elements)
  return probe({ data, batches:[batch(name, model, level, geometry, matrix, new T.Matrix4())] }, ray)
}

export function measure(a, b) {
  const [x, y, z] = b.position.map((v, i) => v - a.position[i])
  return { direct:Math.hypot(x,y,z), horizontal:Math.hypot(x,y), height:z }
}

export function report(frame, sample, depth = 0) {
  const hit = sample.hits[depth]
  if (!hit) return null
  const { triangle, ...details } = hit
  return { kind:'chronicle-district', version:1, source:frame.data.source,
    frame:[sample.x, sample.y], ray:sample.ray, depth, hit:details }
}

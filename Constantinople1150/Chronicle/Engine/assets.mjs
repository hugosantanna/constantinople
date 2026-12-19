import * as THREE from 'three'
import { MeshoptDecoder } from 'meshoptimizer'
import { Ground } from './ground.mjs'
import { stoneTexture } from './stone.mjs'
import { lampCoating } from './lamp-glass.mjs'

export const root = '/assets/district/'
export async function asset(key) {
  const result = await fetch(root + key)
  if (!result.ok) throw Error('Missing ' + key + '. Run Develop.cmd PrepareRPG.')
  return result
}

export async function districtData() {
  const data = await (await asset('district.json')).json()
  if (data.version !== 1) throw Error('Rebuild the district cache for this version of the game.')
  if (new URLSearchParams(globalThis.location?.search).get('textiles') === 'source') sourceTextiles(data)
  const buffer = await (await asset(data.navigation.path)).arrayBuffer()
  return { data, ground: new Ground(data.navigation, buffer) }
}

// Keep the comparison on the same light, sky and surface library. Restore
// only the displays and the six crate instances that carry the rolls.
export function sourceTextiles(data) {
  if (data.textiles?.version !== 1) return
  const { added, source } = data.textiles
  for (const key of added) delete data.models[key]
  Object.assign(data.models, source)
}

export function toWorld(pos, point = new THREE.Vector3()) {
  return point.set(pos.x, pos.z, pos.y)
}

export function matrixFor(row) {
  const [x, y, z, yaw, sx, sy, sz] = row
  return new THREE.Matrix4().makeRotationY(-yaw * Math.PI / 180)
    .scale(new THREE.Vector3(sx, sz, sy)).setPosition(x, z, y)
}

export const geometryBytes = level => level.vertices * 30 + level.triangles * 12

export async function unpack(buffer, model, level) {
  await MeshoptDecoder.ready
  const [magic, n, count, vb, ib] = new Uint32Array(buffer, 0, 5)
  if (magic !== 0x31504752 || n !== level.vertices || count !== level.triangles * 3 || 20 + vb + ib !== buffer.byteLength) {
    throw Error('Damaged district model ' + level.id)
  }
  const vertices = new Uint8Array(n * 24)
  const index = new Uint32Array(count)
  MeshoptDecoder.decodeVertexBuffer(vertices, n, 24, new Uint8Array(buffer, 20, vb))
  MeshoptDecoder.decodeIndexBuffer(new Uint8Array(index.buffer), count, 4, new Uint8Array(buffer, 20 + vb, ib))
  const ui = new Uint16Array(vertices.buffer), i8 = new Int8Array(vertices.buffer)
  const f32 = new Float32Array(vertices.buffer)
  const xyz = new Float32Array(n * 3), normal = new Int8Array(n * 3)
  const rgb = new Uint8Array(n * 3), surface = new Uint16Array(n), uv = new Float32Array(n * 2)
  const mobile = ['LiveHearth', 'ShadeCloth', 'Wick', 'Dust'].includes(model.instances[0]?.[8])
  const loose = mobile ? new Uint8Array(n) : null
  const [lo, hi] = model.bounds, scale = hi.map((top, k) => (top - lo[k]) / 65535)
  // The binary is wound for Unreal. Swapping the vertical and north-south
  // axes reverses handedness once, so no additional index reversal is needed.
  for (let j = 0; j < n; j++) {
    const v = j * 3, w = j * 12, b = j * 24
    xyz[v] = lo[0] + ui[w] * scale[0]
    xyz[v + 1] = lo[2] + ui[w + 2] * scale[2]
    xyz[v + 2] = lo[1] + ui[w + 1] * scale[1]
    surface[j] = model.materials[ui[w + 3]]
    normal[v] = i8[b + 8]
    normal[v + 1] = i8[b + 10]
    normal[v + 2] = i8[b + 9]
    rgb[v] = vertices[b + 12]
    rgb[v + 1] = vertices[b + 13]
    rgb[v + 2] = vertices[b + 14]
    if (loose) loose[j] = vertices[b + 15]
    uv[j * 2] = f32[j * 6 + 4]
    uv[j * 2 + 1] = f32[j * 6 + 5]
  }
  const geo = new THREE.BufferGeometry()
  geo.setAttribute('position', new THREE.BufferAttribute(xyz, 3))
  geo.setAttribute('color', new THREE.BufferAttribute(rgb, 3, true))
  geo.setAttribute('normal', new THREE.BufferAttribute(normal, 3, true))
  geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2))
  geo.setAttribute('aSurface', new THREE.BufferAttribute(surface, 1))
  if (loose) geo.setAttribute('aLoose', new THREE.BufferAttribute(loose, 1, true))
  geo.setIndex(new THREE.BufferAttribute(index, 1))
  geo.boundingBox = new THREE.Box3(new THREE.Vector3(lo[0], lo[2], lo[1]), new THREE.Vector3(hi[0], hi[2], hi[1]))
  geo.boundingSphere = geo.boundingBox.getBoundingSphere(new THREE.Sphere())
  return geo
}

export async function loadGeometry(model, level) {
  const result = await asset('models/' + level.id + '.bin')
  return unpack(await result.arrayBuffer(), model, level)
}

function atlasTexture(bytes, size, depth, albedo = false) {
  const map = new THREE.DataArrayTexture(bytes, size, size, depth)
  if (albedo) map.colorSpace = THREE.SRGBColorSpace
  map.wrapS = map.wrapT = THREE.RepeatWrapping
  map.magFilter = THREE.LinearFilter
  map.minFilter = THREE.LinearMipmapLinearFilter
  map.generateMipmaps = true
  map.anisotropy = albedo ? 4 : 2
  map.needsUpdate = true
  return map
}

async function loadLayers(kit, reduced, onProgress) {
  const { chunks, count, normalSize } = kit
  const size = reduced ? Math.min(256, kit.size) : kit.size
  const albedo = new Uint8Array(size * size * count * 4)
  const pbr = reduced ? null : new Uint8Array(normalSize * normalSize * count * 4)
  let pending = 0, complete = 0
  async function worker() {
    const canvas = document.createElement('canvas')
    const ctx = canvas.getContext('2d', { willReadFrequently: true })
    while (pending < chunks.length) {
      const entry = chunks[pending++]
      const [photo, mask] = await Promise.all([
        asset(entry.color).then(r => r.blob()).then(blob => createImageBitmap(blob)),
        pbr ? asset(entry.pbr).then(r => r.arrayBuffer()) : null
      ])
      canvas.width = size
      canvas.height = entry.count * size
      ctx.drawImage(photo, 0, 0, canvas.width, canvas.height)
      photo.close()
      albedo.set(ctx.getImageData(0, 0, canvas.width, canvas.height).data, entry.first * size * size * 4)
      if (pbr) pbr.set(new Uint8Array(mask), entry.first * normalSize * normalSize * 4)
      onProgress?.(++complete / chunks.length)
    }
  }
  await Promise.all([worker(), worker(), worker()])
  return {
    pigments: atlasTexture(albedo, size, count, true),
    relief: pbr ? atlasTexture(pbr, normalSize, count) : null
  }
}

export async function textures(data, reduced, onProgress) {
  const [layers, stone, coating] = await Promise.all([
    loadLayers(data.atlas, reduced, onProgress), stoneTexture(data.stone, reduced, asset),
    lampCoating(data.coating, asset)
  ])
  const parameters = new Float32Array(data.surfaces.length * 12)
  for (const [index, row] of data.surfaces.entries()) {
    parameters.set([...row.rgb, row.layer, row.rough, row.metal, row.flags, row.alpha, ...row.glow, 0], index * 12)
  }
  const palette = new THREE.DataTexture(parameters, 3, data.surfaces.length, THREE.RGBAFormat, THREE.FloatType)
  palette.needsUpdate = true
  const cfg = data.sky
  const visibility = new Uint8Array(await (await asset(cfg.path)).arrayBuffer())
  const sky = new THREE.DataTexture(visibility, cfg.width, cfg.height)
  sky.magFilter = sky.minFilter = THREE.LinearFilter
  sky.needsUpdate = true
  const grid = new THREE.Vector4(cfg.x, cfg.y, cfg.pitch * cfg.width, cfg.pitch * cfg.height)
  return { ...layers, palette, sky, grid, surfaces: data.surfaces, models: data.models, stone, coating }
}

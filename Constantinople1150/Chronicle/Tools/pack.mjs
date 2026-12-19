/**
 * Encode the bake made by District/Tools/world.py for a streaming WebGL client.
 * At most one source mesh is in working memory. No changes to district inputs.
 * Independent material seams are preserved in the distance representation.
 */
import { readFileSync, writeFileSync, mkdirSync, existsSync, renameSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import { join, resolve, dirname } from 'node:path'
import { createHash } from 'node:crypto'
import { gzipSync } from 'node:zlib'
import { MeshoptEncoder as encoder, MeshoptSimplifier as simplifier } from 'meshoptimizer'

const here = dirname(fileURLToPath(import.meta.url))
const source = resolve(here, '../../District/Art/Scene')
const dest = resolve(here, '../../../Work/Chronicle/District')
const meshes = join(dest, 'models')
const MAGIC = 0x31504752
const hash = bytes => createHash('sha256').update(bytes).digest('hex').slice(0, 24)
const revision = hash(readFileSync(fileURLToPath(import.meta.url)))
const clamp = (x, lo, hi) => Math.max(lo, Math.min(hi, x))

function atomic(path, bytes) {
  const part = path + '.' + process.pid + '.part'
  writeFileSync(part, bytes)
  renameSync(part, path)
}

function readMesh(bytes, meta) {
  const { buffer, byteOffset: base } = bytes
  const [magic, n, faces, slots] = new Uint32Array(buffer, base, 4)
  if (magic !== 115023 || n * 44 + faces * 16 + 16 !== bytes.length ||
      meta.triangles !== faces || meta.materials.length !== slots || slots > 65535) {
    throw Error('Bad .regia mesh header. Rebuild the district before packing.')
  }
  const raw = new Float32Array(buffer, base + 16, n * 11)
  const polys = new Uint32Array(buffer, base + 16 + n * 44, faces * 4)
  const counts = new Uint32Array(slots)
  for (let f = 0; f < faces; f++) counts[polys[f * 4 + 3]] += 3
  const bySlot = Array.from(counts, count => new Uint32Array(count))
  const slot = new Uint16Array(n).fill(65535)
  const split = new Map()
  counts.fill(0)
  for (let f = 0; f < faces; f++) {
    const s = polys[f * 4 + 3]
    for (let k = 0; k < 3; k++) {
      const v = polys[f * 4 + k]
      if (v >= n || s >= slots) throw Error('Invalid corner at face ' + f)
      if (slot[v] !== 65535 && slot[v] !== s) {
        // Narthex pavement slabs can reuse a point with a different finish.
        // The GPU needs one and only one material ID at each corner.
        const code = v * 65536 + s
        if (!split.has(code)) split.set(code, n + split.size)
        bySlot[s][counts[s]++] = split.get(code)
      } else {
        bySlot[s][counts[s]++] = v
        slot[v] = s
      }
    }
  }
  const original = new Uint32Array(buffer, base + 16, n * 11)
  if (!split.size) return { raw, slot, bySlot, n, colors: original }
  const colors = new Uint32Array((n + split.size) * 11)
  const allSlots = new Uint16Array(n + split.size)
  allSlots.set(slot)
  colors.set(original)
  for (const [code, index] of split) {
    const start = Math.floor(code / 65536) * 11
    colors.set(original.subarray(start, start + 11), index * 11)
    allSlots[index] = code % 65536
  }
  return { raw: new Float32Array(colors.buffer), slot: allSlots, n: allSlots.length, colors, bySlot }
}

function reduce(indices, raw, ratio, error, foliage) {
  if (ratio === 1 || indices.length <= 108) return indices
  // Only copy the vertices used by this material. Large house blocks have
  // dozens of small surfaces with independent UV islands.
  const dense = indices.slice()
  const [, count] = simplifier.compactMesh(dense)
  const old = new Uint32Array(count)
  const positions = new Float32Array(count * 3)
  const attributes = new Float32Array(count * 5)
  for (let i = 0; i < dense.length; ++i) old[dense[i]] = indices[i]
  for (let j = 0; j < count; j++) {
    const v = old[j] * 11
    for (let a = 0; a < 3; a++) positions[j * 3 + a] = raw[v + a]
    for (let a = 0; a < 5; a++) attributes[j * 5 + a] = raw[v + a + 3]
  }
  const target = Math.max(36, Math.floor(dense.length * ratio / 3) * 3)
  const result = simplifier.simplifyWithAttributes(
    dense, positions, 3, attributes, 5, [.008, .008, .008, .002, .002], null,
    target, error, ['Permissive', 'Prune', 'ErrorAbsolute', 'RegularizeLight']
  )[0]
  if (!result.length) return indices
  // A tree is many detached leaf cards. Preserve entire islands when the
  // simplifier would remove the whole crown at once.
  if (foliage && result.length < target * .1) return reduce(indices, raw, ratio, error * .35, false)
  for (let i = 0; i < result.length; i++) result[i] = old[result[i]]
  return result
}

function packLevel(input, meta, materials, ratio, error, foliage) {
  const { raw, colors, slot, bySlot, n } = input
  // In StreetEnd the flags and the sloping section are separate skins
  // over a bed of setts. Their 3–5 cm relief falls inside the far mesh's
  // error budget. Simplifying either face cuts holes down to the bedding.
  // The grey and pale inserts share edges with the main course. Retain
  // them with the road, leaving other grey masonry on its usual budget.
  const raised = meta.materials.includes('Causeway')
  const groups = bySlot.map((group,i) => {
    const face = meta.materials[i]
    if (raised && ['Road','Causeway','SlabGrey','SlabLight','Setts'].includes(face)) return group
    return reduce(group, raw, ratio, error, foliage)
  })
  const indices = new Uint32Array(groups.reduce((sum, g) => sum + g.length, 0))
  let pos = 0
  for (const group of groups) { indices.set(group, pos); pos += group.length }
  const [remap, count] = encoder.reorderMesh(indices, true, false)
  if (!count || !indices.length) throw Error('Empty geometry')
  const data = new ArrayBuffer(count * 24)
  const ui = new Uint16Array(data), i8 = new Int8Array(data), u32 = new Uint32Array(data)
  const f32 = new Float32Array(data)
  const [lower, upper] = meta.bbox
  const scales = lower.map((x, i) => 65535 / Math.max(.00001, upper[i] - x))
  const mosaic = meta.materials.map(m => Boolean(materials[m].mosaic))
  for (let j = 0; j < n; j++) {
    const id = remap[j]
    if (id === 0xffffffff || id === undefined) continue
    const v = j * 11
    for (let c = 0; c < 3; c++) {
      ui[id * 12 + c] = clamp(Math.round((raw[v + c] - lower[c]) * scales[c]), 0, 65535)
      i8[id * 24 + 8 + c] = clamp(Math.round(raw[v + 3 + c] * 127), -127, 127)
    }
    ui[id * 12 + 3] = slot[j]
    u32[id * 6 + 3] = colors[v + 10]
    const offset = v + (mosaic[slot[j]] ? 8 : 6)
    for (let a = 0; a < 2; a++) f32[id * 6 + 4 + a] = Math.round(raw[offset + a] * 8192) / 8192
  }
  const verts = encoder.encodeVertexBuffer(new Uint8Array(data), count, 24)
  const tris = encoder.encodeIndexBuffer(new Uint8Array(indices.buffer), indices.length, 4)
  const header = new Uint32Array([MAGIC, count, indices.length, verts.length, tris.length])
  const bytes = gzipSync(Buffer.concat([Buffer.from(header.buffer), verts, tris]), { level: 2 })
  return { bytes, count, faces: indices.length / 3 }
}

export async function pack(force = false) {
  await Promise.all([encoder.ready, simplifier.ready])
  mkdirSync(meshes, { recursive: true })
  const src = readFileSync(join(source, 'world.json'))
  const world = JSON.parse(src)
  const result = { input: hash(src), models: {} }
  const previousPath = join(dest, 'geometry.json')
  const previous = !force && existsSync(previousPath) ? JSON.parse(readFileSync(previousPath)).models : {}
  let completed = 0, cached = 0, total = 0
  const all = Object.entries(world.meshes).filter(([, v]) => !v.proxy)
  for (const [key, meta] of all) {
    if (!/^[A-Za-z0-9_-]+$/.test(key)) throw Error('Unexpected mesh id ' + key)
    const surfaces = meta.materials.map(m => world.materials[m])
    const tag = hash(JSON.stringify([revision, meta.hash, surfaces]))
    const old = previous[key]
    if (old?.tag === tag && old.levels.every(row => existsSync(join(meshes, row.id + '.bin.gz')))) {
      result.models[key] = old
      cached++
      continue
    }
    try {
      const bytes = readFileSync(join(source, key + '.regia'))
      const input = readMesh(bytes, meta)
      const foliage = surfaces.some(m => m.foliage) || /^(Shade|Spire|Fig|Pillar|Orchard)(Bark|Leaves)/.test(key)
      const record = { tag, levels: [] }
      const candidates = meta.triangles > 1200 ? [[1, 0], [foliage ? .045 : .16, foliage ? .13 : .089]] : [[1, 0]]
      for (const [ratio, error] of candidates) {
        const level = packLevel(input, meta, world.materials, ratio, error, foliage)
        if (ratio < 1 && level.faces > .78 * meta.triangles) continue
        const id = hash(level.bytes)
        const path = join(meshes, id + '.bin.gz')
        if (force || !existsSync(path)) atomic(path, level.bytes)
        record.levels.push({ id, triangles: level.faces, vertices: level.count, kb: Math.ceil(level.bytes.length / 1024) })
        total += level.bytes.length
      }
      result.models[key] = record
      if (++completed % 40 === 0) console.log(completed, 'models packed,', (total / 1048576).toFixed(1), 'MiB')
    } catch (e) {
      throw new Error('Packing ' + key + ' failed', { cause: e })
    }
  }
  atomic(previousPath, JSON.stringify(result))
  const rows = Object.values(result.models)
  console.log('Packed', rows.length, 'models including', cached, 'cache hits.',
    rows.reduce((n, x) => n + x.levels[0].triangles, 0), 'detailed triangles,',
    rows.reduce((n, x) => n + x.levels.at(-1).triangles, 0), 'distant.')
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  await pack(process.argv.includes('--force'))
}

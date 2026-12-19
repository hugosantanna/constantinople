/** Compare an exported district hit across detail levels, or survey a named
 * viewpoint without a browser. All geometry comes from the prepared pack. */
import { readFileSync, readdirSync, statSync } from 'node:fs'
import { gunzipSync } from 'node:zlib'
import { pathToFileURL } from 'node:url'
import * as T from 'three'
import { Ground } from '../Engine/ground.mjs'
import { unpack, matrixFor } from '../Engine/assets.mjs'
import { frameRay, probeInstance } from '../Engine/district-ray.mjs'

const root = new URL('../../../Work/Chronicle/District/', import.meta.url)
const raw = key => gunzipSync(readFileSync(new URL(key + '.gz', root)))
const asVector = ([east,south,up]) => new T.Vector3(east,up,south)
const bytes = buffer => buffer.buffer.slice(buffer.byteOffset, buffer.byteOffset + buffer.byteLength)

export const readDistrict = () => JSON.parse(raw('district.json'))

// Search local authored inputs, never a path supplied by the report.
// A literal reference is a lead for a contributor, not a provenance claim.
export function sourceHints({ model, surface }) {
  const folder = new URL('../../District/Tools/',import.meta.url)
  const files = readdirSync(folder,{withFileTypes:true})
    .filter(entry => entry.isFile() && entry.name.endsWith('.py'))
    .map(entry => ['District/Tools/' + entry.name, new URL(entry.name,folder)])
  for (const file of ['Tools/textile_mesh.mjs','Engine/stone.mjs','Engine/surfaces.mjs'])
    files.push(['Chronicle/' + file,new URL('../' + file,import.meta.url)])
  const candidates = { model:[], surface:[] }
  const stem = model.replace(/^Weather_/, '').replace(/\d+$/, '')
  for (const [path,file] of files) {
    const source = readFileSync(file,'utf8')
    const lines = source.split('\n')
    for (const [kind, text] of [['model',model], ['surface',surface]]) {
      if (!text) continue
      let best = 0, at
      const needles = [text]
      if (kind === 'model' && stem !== text && stem.length >= 4) needles.push(stem)
      // wearing.py generates both a weathered copy and a small family
      // of material names. Search the generator and the original name.
      if (kind === 'surface' && /^Regia[A-Z]/.test(text) && source.includes("'Regia'+"))
        needles.push(text.slice(5))
      for (const [i,line] of lines.entries()) {
        for (const term of needles) {
          const start = line.indexOf(term)
          if (start < 0) continue
          const direct = /['"]/.test(line[start - 1]) && /['"%]/.test(line[start + term.length])
          if (kind === 'surface' && term !== text && !direct) continue
          const basis = /\b(?:Piece|yardframe|clone|repair|skin)\(/.test(line)
          const score = (term === text ? 6 : 1) + (direct ? 3 : 0) + (basis ? 2 : 0)
          if (score > best) { best = score; at = i + 1 }
        }
      }
      if (best) candidates[kind].push({ path, at, best })
    }
  }
  for (const key of Object.keys(candidates)) {
    candidates[key] = candidates[key].sort((a,b) => b.best - a.best || a.path.localeCompare(b.path))
      .slice(0,3).map(hit => hit.path + ':' + hit.at)
  }
  return candidates
}

async function hits(data, name, instance, level, ray) {
  const model = data.models[name]
  const info = model.levels[level]
  const geo = await unpack(bytes(raw('models/' + info.id + '.bin')), model, info)
  try { return probeInstance(data, name, instance, level, geo, ray) }
  finally { geo.dispose() }
}

export async function compare(data, record) {
  const { hit, ray } = record ?? {}
  if (record?.kind !== 'chronicle-district' || record.version !== 1 ||
    typeof hit?.model !== 'string' || !Object.hasOwn(data.models, hit.model) ||
    !Number.isInteger(hit.instance) || !Number.isInteger(hit.level) ||
    !Number.isInteger(hit.face) || !Number.isFinite(hit.distance)) throw Error('Invalid district point')
  if (record.source !== data.source) throw Error('District revision differs. Capture a fresh point.')
  const model = data.models[hit.model]
  if (!model.instances[hit.instance] || model.levels[hit.level]?.id !== hit.id) throw Error('No matching pack entry')
  const levels = []
  for (const [level, info] of model.levels.entries()) {
    const found = await hits(data, hit.model, hit.instance, level, ray)
    // A near facade may be in front of the requested plaster or masonry.
    // Match its triangle exactly on the original level. On another level,
    // show the nearest sheet of the same material and the frontmost hit.
    const same = found.filter(p => p.surfaceId === hit.surfaceId)
    const delta = p => Math.abs(p.distance - hit.distance)
    const match = level === hit.level ? same.find(p => p.face === hit.face && delta(p) < .0001)
      : same.sort((a,b) => delta(a) - delta(b))[0]
    if (level === hit.level && !match) throw Error('Saved triangle and ray do not match this pack')
    const front = found[0]
    levels.push({ level, id:info.id, triangles:info.triangles, original:level === hit.level,
      front:front ? { surface:front.surface, distance:front.distance } : null,
      match:match ? { face:match.face, distance:match.distance, shiftMm:(match.distance-hit.distance)*1000,
        position:match.position, normal:match.normal } : null })
  }
  return { model:hit.model, instance:hit.instance, surface:data.surfaces[hit.surfaceId]?.name, levels }
}

// A survey uses the 16:9 first-person lens at rest, with full authored
// geometry. Loaded levels and visibility during play can differ.
export async function survey(data, site, x = .5, y = .5) {
  const [route, key, suffix] = site.split('.')
  if (suffix != null || !Object.hasOwn(data.routes, route) || !Object.hasOwn(data.routes[route], key))
    throw Error('Use a known Route.Stop')
  const ground = new Ground(data.navigation, bytes(raw(data.navigation.path)))
  const p = ground.stop(data.routes, route, key)
  const lens = new T.PerspectiveCamera(61, 16 / 9, .052, 395)
  lens.position.set(p.x, p.z + 1.588, p.y)
  lens.lookAt(lens.position.clone().add(new T.Vector3(Math.cos(p.a), Math.tan(p.pitch), Math.sin(p.a))))
  lens.updateMatrixWorld()
  const ray = frameRay({lens}, x, y)
  const path = new T.Ray(asVector(ray.origin), asVector(ray.direction))
  const items = [], box = new T.Box3(), crossing = new T.Vector3()
  for (const [name, model] of Object.entries(data.models)) {
    const limits = new T.Box3(...model.bounds.map(asVector))
    for (const [instance, row] of model.instances.entries()) {
      if (['Interpretation','Dust'].includes(row[8])) continue
      const m = matrixFor(row)
      // Round placements as in the active instance buffer.
      m.fromArray(new Float32Array(m.elements))
      box.copy(limits).applyMatrix4(m).expandByScalar(.0001)
      if (!path.intersectBox(box, crossing)) continue
      const entry = box.containsPoint(lens.position) ? 0 : crossing.distanceTo(lens.position)
      if (entry <= ray.far) items.push({ entry, name, instance })
    }
  }
  let hit
  for (const item of items.sort((a,b) => a.entry-b.entry)) {
    if (hit && item.entry > hit.distance) break
    const [first] = await hits(data, item.name, item.instance, 0, ray)
    if (first && (!hit || hit.distance > first.distance)) hit = first
  }
  if (!hit) return null
  delete hit.triangle
  return { kind:'chronicle-district', version:1, source:data.source, view:site, frame:[x,y], ray, depth:0, hit }
}

async function main(argv) {
  const args = argv.filter(x => x !== '--json')
  if (!args.length || args[0] === '--help') {
    console.log('node Tools/probe.mjs <point.json> [--json]\nnode Tools/probe.mjs --view Exchange.Houses [0.5 0.5] [--json]')
    return
  }
  const data = readDistrict()
  let record
  if (args[0] === '--view') {
    if (![2,4].includes(args.length)) throw Error('Expected --view Route.Stop and optionally x y in 0..1')
    record = await survey(data, args[1], ...args.slice(2).map(Number))
    if (!record) throw Error('No district geometry along this ray')
  } else {
    if (args.length !== 1 || statSync(args[0]).size > 16384) throw Error('Expected a small district point JSON file')
    const parsed = JSON.parse(readFileSync(args[0], 'utf8').replace(/^\uFEFF/, ''))
    record = parsed?.record ?? parsed
  }
  const result = await compare(data, record)
  result.hints = sourceHints(result)
  if (argv.includes('--json')) return console.log(JSON.stringify({ record, result }, null, 2))
  console.log(result.model, 'row', result.instance, '·', result.surface)
  for (const { level, original, front, match } of result.levels) {
    console.log((original ? '* ' : '  ') + 'LOD ' + level, front?.surface ?? 'no geometry', '·',
      match ? 'triangle ' + match.face + ' at ' + match.distance.toFixed(4) + ' m, ' +
        match.shiftMm.toFixed(2) + ' mm along the ray' : 'no match on this ray')
  }
  for (const [kind, rows] of Object.entries(result.hints))
    if (rows.length) console.log('Possible ' + kind + ' references · ' + rows.join(' · '))
}

if (process.argv[1] && pathToFileURL(process.argv[1]).href === import.meta.url) {
  main(process.argv.slice(2)).catch(error => { console.error(error.message); process.exitCode = 1 })
}

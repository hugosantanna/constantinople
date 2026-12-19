/** Validate every packed level using the game's own decoder. */
import { readFileSync } from 'node:fs'
import { gunzipSync } from 'node:zlib'
import assert from 'node:assert/strict'
import { unpack, matrixFor } from '../Engine/assets.mjs'
import { unpackPerson } from '../Engine/crowd.mjs'
import { readTakes, writePose } from '../Engine/streets.mjs'

const base = new URL('../../../Work/Chronicle/District/', import.meta.url)
const raw = path => gunzipSync(readFileSync(new URL(path + '.gz', base)))
const data = JSON.parse(raw('district.json'))
let triangles = 0, levels = 0, models = 0, placed = 0
for (const [name, model] of Object.entries(data.models)) {
  models++
  for (const instance of model.instances) {
    const matrix = matrixFor(instance)
    assert.ok(matrix.elements.every(Number.isFinite) && matrix.determinant() > 0, name + ' transform')
    placed++
  }
  for (const level of model.levels) {
    const blob = raw('models/' + level.id + '.bin')
    const geometry = await unpack(blob.buffer.slice(blob.byteOffset, blob.byteOffset + blob.length), model, level)
    const { position, uv, aSurface } = geometry.attributes
    const { min, max } = geometry.boundingBox
    const index = geometry.index.array
    assert.equal(index.length, level.triangles * 3)
    assert.equal(position.count, level.vertices)
    for (let i = 0; i < position.count; ++i) {
      const x = position.getX(i), y = position.getY(i), z = position.getZ(i)
      if (!(x >= min.x - .0001 && x <= max.x + .0001 && y >= min.y - .0001 && y <= max.y + .0001 &&
          z >= min.z - .0001 && z <= max.z + .0001 && isFinite(uv.getX(i)) && isFinite(uv.getY(i)))) {
        throw Error(name + ' invalid vertex ' + i)
      }
    }
    const palette = aSurface.array
    for (let i = 0; i < index.length; i += 3) {
      const surface = palette[index[i]]
      if (!data.surfaces[surface] || surface !== palette[index[i+1]] || surface !== palette[index[i+2]]) {
        throw Error(name + ' bad corner material at ' + i)
      }
    }
    geometry.dispose()
    triangles += level.triangles
    levels++
  }
}
for (const chunk of data.atlas.chunks) {
  const bytes = raw(chunk.pbr)
  assert.equal(bytes.length, data.atlas.normalSize ** 2 * chunk.count * 4)
  assert.ok(readFileSync(new URL(chunk.color, base)).length > 16)
}
console.log({ models, placed, levels, triangles, layers: data.atlas.count })

const residents = data.residents
assert.ok(residents?.version === 1 && residents.paths.length, 'Refresh the district to include residents')
const payload = path => {
  const b = raw(path)
  return b.buffer.slice(b.byteOffset, b.byteOffset + b.length)
}
let takes = 0, bodies = 0
for (const p of residents.paths) assert.ok(residents.models[p.name] && p.stops.length)
for (const [name, rig] of Object.entries(residents.models)) {
  const clips = readTakes(payload(rig.motion), rig)
  const positions = new Float32Array(rig.joints * 12)
  for (const [action, clip] of clips.entries()) {
    assert.ok(clip.seconds > 0 && clip.frames > 1 && clip.buffer.every(Number.isFinite), name)
    for (const blend of [0, .3, 1]) {
      positions.fill(NaN)
      writePose(positions, 0, { rig, action, rest: .985, gait: .1072, blend }, clips)
      assert.ok(positions.every(Number.isFinite), name + ' pose')
    }
    takes++
  }
  for (const [index, level] of rig.levels.entries()) {
    const geom = unpackPerson(payload(level.path), rig, { ...level, fine: index === 0 }, 1)
    const a = geom.attributes
    assert.equal(a.position.count, level.vertices, name)
    assert.equal(geom.index.count, level.triangles * 3, name)
    assert.ok(a.position.array.every(Number.isFinite) && geom.index.array.every(i => i < level.vertices), name)
    for (let i = 0; i < level.vertices; i++) {
      let total = 0
      for (let g = 0; g <= (index === 0 ? 1 : 0); g++) {
        const j = a['aJoints' + g].array, w = a['aWeights' + g].array
        for (let k = 4*i; k < 4*i+4; k++) {
          if (j[k] >= rig.joints) throw Error(name + ' invalid joint ' + j[k])
          total += w[k]
        }
      }
      if (!data.surfaces[a.aSurface.array[i]] || !Number.isFinite(a.uv.getX(i)) ||
          !Number.isFinite(a.uv.getY(i)) || (index ? !total : total !== 255)) throw Error(name + ' bad skin ' + i)
    }
    bodies++
    geom.dispose()
  }
}
console.log({ residents: residents.paths.length, wardrobes: Object.keys(residents.models).length, bodies, takes })

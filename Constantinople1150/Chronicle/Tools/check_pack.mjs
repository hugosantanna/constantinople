/** Validate every packed level using the game's own decoder. */
import { readFileSync } from 'node:fs'
import { gunzipSync } from 'node:zlib'
import assert from 'node:assert/strict'
import { unpack, matrixFor } from '../Engine/assets.mjs'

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

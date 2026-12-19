import { test } from 'node:test'
import assert from 'node:assert/strict'
import { existsSync, readFileSync } from 'node:fs'
import { gunzipSync } from 'node:zlib'
import * as THREE from 'three'
import { unpack } from '../Engine/assets.mjs'
import { surfaceMaterials } from '../Engine/surfaces.mjs'
import { stoneTexture, stoneWork } from '../Engine/stone.mjs'

test('old districts need no additional assets and a mismatched mask cannot silently change scale', async () => {
  assert.equal(await stoneTexture(undefined, true), null)
  const charts = { version:1, high:'fine', light:'small' }
  const asset = async key => ({ arrayBuffer: () => new ArrayBuffer(7*4*(key === 'small' ? 256 : 512)**2) })
  const light = await stoneTexture(charts, true, asset)
  const high = await stoneTexture(charts, false, asset)
  assert.equal(light.image.width, 256)
  assert.equal(high.image.width, 512)
  assert.equal(high.image.depth, 7)
  assert.equal(high.colorSpace, THREE.NoColorSpace)
  assert.equal(high.minFilter, THREE.LinearMipmapLinearFilter)
  await assert.rejects(stoneTexture({ ...charts, version:2 }, true, asset), /prepare/)
  await assert.rejects(stoneTexture({ ...charts, high:'small' }, false, asset), /Damaged/)
})

test('the masks stay off the shadow pass, and the vertex slot remains available to close residents', () => {
  for (const active of [true, false]) for (const reduced of [true, false]) {
    const palette = new THREE.DataTexture(new Float32Array(36), 3, 3, THREE.RGBAFormat, THREE.FloatType)
    const surfaces = ['RegiaVia', 'Proconnesian', 'LinenTension'].map(name => ({name}))
    const stone = active ? new THREE.Texture() : null
    const materials = surfaceMaterials({ palette, surfaces, stone, relief:!reduced })
    assert.equal(palette.image.data[11], active ? 16 : 9)
    assert.equal(palette.image.data[23], 0, 'bookmatched panels are opt-in by model')
    assert.equal(palette.image.data[35], 3, 'cloth motion is preserved')
    for (const key of ['lit','depth']) {
      const shader = { ...THREE.ShaderLib[key === 'lit' ? 'standard' : 'depth'], uniforms:{} }
      materials[key].onBeforeCompile(shader)
      const sample = active && key === 'lit'
      assert.equal(shader.fragmentShader.includes('sampler2DArray stoneMasks'), sample)
      assert.equal(shader.fragmentShader.includes('fwidth(vColor.rg)'), sample)
      assert.equal(shader.fragmentShader.includes('textureGrad(stoneMasks'), sample)
      // Engine/crowd.mjs substitutes constants for both declarations. Changing
      // either can exceed the 16 attribute slots in the fine resident pass.
      assert.deepEqual(shader.vertexShader.match(/attribute float \w+;/g),
        ['attribute float aSurface;', 'attribute float aLoose;', 'attribute float aLined;'])
    }
  }
})

const directory = new URL('../../../Work/Chronicle/District/', import.meta.url)
const cached = name => gunzipSync(readFileSync(new URL(name + '.gz', directory)))
const options = { skip: !existsSync(new URL('district.json.gz', directory)) && 'Prepare the district first' }

test('packed drainage panels have intact borders at all three joins in both profiles', options, t => {
  const data = JSON.parse(cached('district.json'))
  if (!data.stone) return t.skip('Prepare the browser district to include the optional stone masks')
  for (const [name,size] of [['high',512],['light',256]]) {
    const bytes = cached(data.stone[name])
    assert.equal(bytes.length, size * size * 4 * 7)
    const overlap = size / 16 * 4
    const row = (layer, y) => (layer * size + y) * size * 4
    for (let panel=3; panel<6; panel++) for (let y=0; y<size; y++) {
      const a = row(panel, y) + 4 * size, b = row(panel+1, y)
      assert.ok(bytes.subarray(a - overlap, a).equals(bytes.subarray(b, b + overlap)),
        'a discontinuity in ' + name + ' panel ' + panel + ' at row ' + y)
    }
  }
})

async function decode(model, level) {
  const raw = cached('models/' + level.id + '.bin')
  return unpack(raw.buffer.slice(raw.byteOffset, raw.byteOffset + raw.byteLength), model, level)
}

test('the two Milion levels meet on the same joints and cover the complete top in the right winding', options, async () => {
  const data = JSON.parse(cached('district.json'))
  const finish = stoneWork({ stone:true, ...data })
  const model = data.models.Milion
  let reference
  for (const level of model.levels) {
    const geo = await decode(model, level)
    const first = geo.attributes.position.count
    const count = geo.index.count
    const original = geo.attributes.position.array.slice()
    finish(geo, model)
    const { position, aLined, aSurface, color, normal, uv } = geo.attributes
    assert.deepEqual(position.array.subarray(0, first*3), original)
    const points = position.array.subarray(first*3)
    assert.equal(points.length, 192 * 8 * 3)
    if (reference) assert.deepEqual(points, reference)
    reference = points
    const point = i => new THREE.Vector3().fromBufferAttribute(position, geo.index.getX(i))
    let area = 0
    for (let i = count - 6; i < geo.index.count; i += 3) {
      const a = point(i), b = point(i+1), c = point(i+2)
      const projected = b.sub(a).cross(c.sub(a)).y * .5
      assert.ok(projected > 0)
      area += projected
    }
    assert.ok(Math.abs(area - 16.184**2) < .014, 'enclosed area within quantisation')
    for (let i = first; i < position.count; i++) {
      assert.equal(aLined.getX(i), 20)
      assert.equal(data.surfaces[aSurface.getX(i)].name, 'Proconnesian')
      assert.ok(Math.abs(position.getY(i) + .391) < .0025)
      assert.ok(normal.getY(i) > .99)
      assert.ok(color.getZ(i) > .56)
      assert.ok(Number.isFinite(uv.getX(i) + uv.getY(i)))
    }
  }
})

test('the pattern remains specific to freestanding street shafts and the surveyed floor', options, async () => {
  const data = JSON.parse(cached('district.json'))
  const finish = stoneWork({ ...data, stone:true })
  for (const name of ['CivicPale', 'MarkerWhite', 'ExchangePale', 'OldArcade', 'SquarePost', 'AtriumFlags']) {
    const model = data.models[name]
    const geo = await decode(model, model.levels.at(-1))
    const { uv, color } = geo.attributes
    const grain = uv.array.slice(), tint = color.array.slice()
    finish(geo,model)
    assert.deepEqual(uv.array, grain)
    if (name === 'SquarePost' || name === 'AtriumFlags') {
      assert.equal(geo.attributes.aLined, undefined)
      assert.deepEqual(color.array, tint)
      continue
    }
    const { aSurface, aLined } = geo.attributes
    assert.ok(aLined.array.some(id => id === 21))
    for (let i=0; i<aSurface.count; i++) {
      if (aLined.getX(i)) assert.equal(data.surfaces[aSurface.getX(i)].name, 'Proconnesian')
    }
  }
})

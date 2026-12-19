import { test } from 'node:test'
import assert from 'node:assert/strict'
import { existsSync, readFileSync } from 'node:fs'
import { gunzipSync } from 'node:zlib'
import * as THREE from 'three'
import { unpack } from '../Engine/assets.mjs'
import { breadCrust } from '../Engine/bread-crust.mjs'

test('crust treatment follows the four bread batches only, independent of surface order', () => {
  const surfaces = ['Wheaten','HotCrust','HeldHotCrust'].map(name => ({name}))
  const models = { BreadBatch1:{materials:[1,0]}, BreadBatch2:{materials:[1,0]},
    Weather_BakeryTables:{materials:[1,0]}, BreadBatch4:{materials:[1]} }
  const g = new THREE.BufferGeometry()
  g.setAttribute('aSurface',new THREE.Uint16BufferAttribute([1,1,0,1,2],1))
  g.setAttribute('position',new THREE.Float32BufferAttribute([
    .148,.045,0, .05,.10,0, .13,.069,0, .12,.003,0, .132,.061,0
  ],3))
  const uv = new THREE.Float32BufferAttribute(new Float32Array(10).fill(.5),2)
  g.setAttribute('uv',uv)
  const fix = breadCrust({models,surfaces})
  const before = uv.array.slice()
  assert.equal(breadCrust({models,surfaces},'source'),undefined)
  assert.equal(breadCrust({models,surfaces:[]}),undefined)
  assert.equal(breadCrust({surfaces}),undefined)
  fix(g, models.Weather_BakeryTables)
  fix(g, models.BreadBatch4)
  assert.deepEqual(uv.array,before)
  fix(g, models.BreadBatch1)
  assert.notEqual(uv.getX(0),.5)
  assert.deepEqual(uv.array.slice(2),before.slice(2))
  fix(g, models.BreadBatch2)
  assert.notEqual(uv.getX(1),.5,'roll down into the open ring')
  assert.ok(uv.array.every(Number.isFinite))
})

// Local distortion from the two singular values of the map between the
// triangle in metres and its image in UV. Exclude the crown and underside.
function sideStretch(g, id) {
  const { position:p, uv, aSurface } = g.attributes, index = g.index.array
  const stretch = []
  const point = i => new THREE.Vector3().fromBufferAttribute(p,i)
  const tex = i => new THREE.Vector2().fromBufferAttribute(uv,i)
  for (let i=0; i<index.length; i+=3) {
    const a = index[i], b = index[i+1], c = index[i+2]
    if (aSurface.getX(a) !== id) continue
    const h = (p.getY(a) + p.getY(b) + p.getY(c)) / 3
    if (h < .016 || h > .082) continue
    const ab = point(b).sub(point(a)), ac = point(c).sub(point(a))
    const area = new THREE.Vector3().crossVectors(ab,ac)
    if (area.length() < 1e-6 || Math.abs(area.y) > .45 * area.length()) continue
    const x = ab.dot(ac) / ab.length(), y = area.length() / ab.length()
    const u = tex(b).sub(tex(a)).divideScalar(ab.length())
    const v = tex(c).sub(tex(a)).addScaledVector(u,-x).divideScalar(y)
    const sum = u.lengthSq() + v.lengthSq(), det = Math.abs(u.cross(v))
    stretch.push((sum + Math.sqrt(Math.max(0,sum*sum - 4*det*det))) / (2 * det))
  }
  stretch.sort((a,b) => a - b)
  return [stretch.length, ...[.5, .9].map(q => stretch[Math.floor(q * stretch.length)])]
}

const cache = new URL('../../../Work/Chronicle/District/', import.meta.url)
const load = name => gunzipSync(readFileSync(new URL(name+'.gz',cache)))
test('grain follows the sides at both district detail levels and keeps the stamps intact', {
  skip: !existsSync(new URL('district.json.gz',cache)) && 'Prepare the district first'
}, async t => {
  const data = JSON.parse(load('district.json'))
  const fix = breadCrust(data)
  if (!fix) return t.skip('This district has no bakery batches')
  const id = data.surfaces.findIndex(row => row.name === 'HotCrust')
  for (let kind = 0; kind < 4; kind++) {
    const model = data.models['BreadBatch'+kind]
    for (const level of model?.levels || []) {
      const b = load('models/'+level.id+'.bin')
      const g = await unpack(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),model,level)
      const {position:p,uv,aSurface} = g.attributes
      const before = uv.array.slice()
      const [count,old] = sideStretch(g,id)
      fix(g,model)
      const [,median,tail] = sideStretch(g,id)
      assert.ok(count > 25 && median < old * .6 && tail < 2.3, 'stretched grain on '+level.id)
      assert.ok(uv.array.every(Number.isFinite))
      for (let i=0; i<p.count; i++) {
        const centre = kind !== 2 && Math.hypot(p.getX(i),p.getZ(i)) < .077
        if (!centre && aSurface.getX(i) === id && p.getY(i) > .005) continue
        assert.equal(uv.getX(i),before[i*2])
        assert.equal(uv.getY(i),before[i*2+1])
      }
      g.dispose()
    }
  }
})

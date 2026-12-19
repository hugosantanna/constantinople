import { test } from 'node:test'
import assert from 'node:assert/strict'
import { existsSync, readFileSync } from 'node:fs'
import { gunzipSync } from 'node:zlib'
import { fileURLToPath } from 'node:url'
import { Vector3 } from 'three'
import { District, profiles } from '../Engine/district.mjs'
import { sourceTextiles, unpack } from '../Engine/assets.mjs'
import { stock, collection } from '../Tools/textile_mesh.mjs'

test('the crate pairs have a finger gap and each upper spindle rests on two lower ones', () => {
  const rolls = stock()
  const spindles = rolls.filter(r => r.spindle)
  const crates = rolls.filter(r => !r.spindle)
  assert.equal(spindles.length, 8)
  assert.equal(crates.length, 12)
  const gap = (a,b) => Math.hypot(a.x-b.x, a.y-b.y, a.z-b.z) - a.radius - b.radius
  for (let i=0; i<crates.length; i+=2) {
    assert.ok(Math.abs(gap(crates[i], crates[i+1]) - .012) < 1e-6)
  }
  const base = spindles.filter(r => r.z < .6)
  assert.equal(base.length, 5)
  for (const r of spindles.filter(r => r.z > .6)) {
    assert.equal(base.filter(b => Math.abs(gap(r,b)) < 1e-6).length, 2)
  }
})

test('the comparison restores every crate and leaves other props and palettes alone', () => {
  const source = {MerchantStands:{id:123}, PlankBox:{instances:[1,2,3]}}
  const other = {Ware_SilkBolt:{id:205}, OtherCounter:{}}
  const data = {models:{...other}, surfaces:[{name:'Indigo'}]}
  const old = structuredClone(data)
  sourceTextiles(data)
  assert.deepEqual(data, old)
  Object.assign(data.models, {MerchantStands:{}, PlankBox:{instances:[2]}, MarketBoxes:{instances:[1,3]}})
  data.textiles = {version:1, added:['MarketBoxes'], source}
  sourceTextiles(data)
  sourceTextiles(data)
  assert.deepEqual(data.models, {...other, ...source})
  assert.deepEqual(data.surfaces, old.surfaces)
})

const directory = new URL('../../../Work/Chronicle/District/', import.meta.url)
const cached = name => gunzipSync(readFileSync(new URL(name + '.gz', directory)))
const options = { skip: !existsSync(new URL('district.json.gz', directory)) && 'Prepare the district first' }

function brief() {
  const data = JSON.parse(cached('district.json'))
  sourceTextiles(data)
  const names = data.surfaces.map(r => r.name)
  const {MerchantStands:source, PlankBox, OilTable} = data.models
  const finishes = {}
  for (const key of [24, 25, 26, 27]) {
    finishes[key] = names.map((name, i) => data.textiles ? names.indexOf('Bolt'+key+'_'+name) : i)
  }
  return {folder:fileURLToPath(directory), source, crates:PlankBox.instances,
    tables:OilTable.instances, names, finishes}
}

test('a moved crate, a changed dye or a moved stand leaves the complete source in place', options, async () => {
  const b = brief()
  assert.equal(await collection({...b, tables:[]}), null)
  const crates = structuredClone(b.crates)
  const [a, c] = stock()
  const first = crates.find(([x,y]) => Math.hypot(x-(a.x+c.x)*.5, y-(a.y+c.y)*.5) < .001)
  first[0] += .08
  assert.equal(await collection({...b, crates}), null)
  const names = b.names.map(k => k === 'Cinnabar' ? 'Indigo' : k === 'Indigo' ? 'Cinnabar' : k)
  assert.equal(await collection({...b, names}), null)
  const source = structuredClone(b.source)
  source.instances[0][0] += .08
  assert.equal(await collection({...b, source}), null)
  source.instances = b.source.instances
  for (const bound of source.bounds) bound[0] += .08
  assert.equal(await collection({...b, source}), null)
})

function decode(model, level) {
  const raw = level.content ? Buffer.from(level.content, 'base64') : cached('models/' + level.id + '.bin')
  return unpack(raw.buffer.slice(raw.byteOffset, raw.byteOffset + raw.byteLength), model, level)
}

function paving(g, id) {
  const {position, aSurface} = g.attributes
  const point = i => new Vector3().fromBufferAttribute(position, i).toArray().join(',')
  const triangles = []
  const ids = g.index.array
  for (let i=0; i<ids.length; i+=3) {
    if (aSurface.getX(ids[i]) !== id) continue
    triangles.push([point(ids[i]), point(ids[i+1]), point(ids[i+2])].sort().join('/'))
  }
  return triangles.sort()
}

test('no camera can outlast the supports at the distance cutoff, even on Light', options, async () => {
  const b = brief()
  const {models, boxes} = await collection(b)
  const data = JSON.parse(cached('district.json'))
  sourceTextiles(data)
  const {PlankBox, OilTable} = data.models
  data.models = {...models, PlankBox:{...PlankBox, instances:boxes.map(i => b.crates[i])}, OilTable}
  for (const profile of Object.keys(profiles)) {
    const district = new District(null, data, profile)
    const {range, small} = district.profile
    const items = key => district.models.find(m => m.name === key).items
    const reach = item => Math.min(range, item.limit, item.radius*900/small)
    for (const [name, supports] of [
      ['MarketLinen', items('PlankBox').slice(0,3)],
      ['MarketDyes', items('PlankBox').slice(3)],
      ['MarketSpindles', items('OilTable').filter(t =>
        t.hull.distanceToPoint(items('MarketSpindles')[0].hull.getCenter(new Vector3())) < .55)]
    ]) {
      const [item] = items(name)
      assert.equal(supports.length, name === 'MarketSpindles' ? 1 : 3)
      assert.ok(reach(item) > 35)
      // Distance to a box is convex. A corner with the largest distance to
      // the support bounds the extra reach required at any eye position.
      for (const support of supports) for (let i=0; i<8; i++) {
        const {min, max} = item.hull
        const corner = new Vector3(i&1 ? min.x : max.x, i&2 ? min.y : max.y, i&4 ? min.z : max.z)
        const extra = support.hull.distanceToPoint(corner)
        assert.ok(reach(item) + extra <= reach(support), name+' in '+profile)
      }
    }
  }
})

test('every packed knot, tie and layer survives quantisation and the original pavement remains intact', options, async () => {
  const b = brief()
  const result = await collection(b)
  assert.equal(result.boxes.length, 6)
  assert.equal(new Set(result.boxes).size, 6)
  assert.equal(Object.keys(result.models).length, 4)
  for (const [name, model] of Object.entries(result.models)) {
    assert.equal(model.levels.length, b.source.levels.length)
    assert.ok(model.materials.every(k => k >= 0 && k < b.names.length))
    for (const [i, level] of model.levels.entries()) {
      const g = await decode(model, level)
      const {position, normal, uv, aSurface} = g.attributes
      const indices = g.index.array
      const [lo, hi] = model.bounds
      assert.equal(indices.length, level.triangles*3)
      assert.ok(uv.array.every(Number.isFinite))
      for (let k=0; k<position.count; k++) {
        const p = [position.getX(k), position.getZ(k), position.getY(k)]
        assert.ok(p.every((v,j) => v >= lo[j]-.0001 && v <= hi[j]+.0001))
      }
      const a = new Vector3(), ab = new Vector3(), ac = new Vector3()
      const n = new Vector3(), scratch = new Vector3()
      for (let j=0; j<indices.length; j+=3) {
        const x = indices[j], y = indices[j+1], z = indices[j+2]
        assert.ok(Math.max(x,y,z) < position.count)
        assert.equal(aSurface.getX(x), aSurface.getX(y))
        assert.equal(aSurface.getX(x), aSurface.getX(z))
        a.fromBufferAttribute(position, x)
        ab.fromBufferAttribute(position, y).sub(a)
        ac.fromBufferAttribute(position, z).sub(a)
        n.fromBufferAttribute(normal,x)
        n.add(scratch.fromBufferAttribute(normal,y)).add(scratch.fromBufferAttribute(normal,z))
        ab.cross(ac)
        assert.ok(ab.length() > 1e-9 && n.dot(ab) > 0, name+' level '+i+' triangle '+j/3)
      }
      if (name === 'MerchantStands') {
        const original = await decode(b.source, b.source.levels[i])
        const id = b.names.indexOf('Setts')
        assert.deepEqual(model.materials, [id])
        assert.deepEqual(paving(g, id), paving(original, id))
      }
    }
  }
})

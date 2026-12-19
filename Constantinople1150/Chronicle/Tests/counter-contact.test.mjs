import { test } from 'node:test'
import assert from 'node:assert/strict'
import { existsSync, readFileSync } from 'node:fs'
import { gunzipSync } from 'node:zlib'
import * as THREE from 'three'
import { unpack } from '../Engine/assets.mjs'
import { District } from '../Engine/district.mjs'
import { counterContacts, setTableContact } from '../Engine/counter-contact.mjs'
import { gradeFor, groups, parseGrade, schema } from '../Interface/filter-state.mjs'

test('new grades store tabletop strength and earlier studies replay their original look', () => {
  const grade = gradeFor('default','dawn')
  assert.equal(grade.lighting.counter,.8)
  assert.ok(groups.sun.includes('counter'))
  for (const value of [0,.21,.8,1]) {
    grade.lighting.counter = value
    assert.deepEqual(parseGrade(JSON.stringify(grade)),grade)
  }
  for (const value of [null,NaN,Infinity,-.01,1.01,'1',true]) {
    grade.lighting.counter = value
    assert.throws(() => parseGrade(grade))
  }
  delete grade.lighting.counter
  assert.throws(() => parseGrade(grade))
  for (const v of [3,2,1]) {
    grade.schema = 'chronicle.light.v'+v
    if (v < 3) delete grade.filters.layered
    if (v === 1) delete grade.weather
    const restored = parseGrade(grade)
    assert.equal(restored.schema,schema)
    assert.equal(restored.lighting.counter,0)
    assert.equal(restored.filters.layered,v < 3 ? 0 : grade.filters.layered)
    assert.ok(!Object.hasOwn(grade.lighting,'counter'))
    const broken = structuredClone(grade)
    delete broken.lighting.sunlight
    assert.throws(() => parseGrade(broken))
  }
})

function mock() {
  const data = {
    contacts:{version:1,size:96,shapes:[['Cup',.8]],tables:{Bench:[[0,0,0,.5]]}},
    surfaces:[{name:'Cedar'},{name:'Wheaten'}]
  }
  const bench = {slot:0,matrix:new THREE.Matrix4().makeTranslation(0,.5,0)}
  const cup = {slot:0}, model = {instances:[[0,0,.5,90,.5,1,1]]}
  const models = [{name:'Bench',items:[bench]}, {name:'Cup',items:[cup],levels:[{model}]}]
  const g = new THREE.BufferGeometry()
  // Only the left half has a board. A mirrored underside and an adjoining
  // horizontal surface with a completely different finish must be ignored.
  g.setAttribute('position', new THREE.Float32BufferAttribute([
    -1,0,-1, -1,0,1, 0,0,1, 0,0,-1, 0,0,-1, 0,0,1, 1,0,1, 1,0,-1
  ],3))
  g.setAttribute('aSurface', new THREE.Uint16BufferAttribute([0,0,0,0,1,1,1,1],1))
  g.setIndex([0,1,2,0,2,3, 0,2,1,0,3,2, 4,5,6,4,6,7])
  const level = {name:'Bench',mesh:{geometry:g}}
  return {data,bench,cup,models,level}
}

const texture = n => async () => ({arrayBuffer:()=>new ArrayBuffer(n)})
const visible = {intersectsSphere:()=>true}

test('older caches do not request a contact atlas and damaged maps fail before drawing', async () => {
  const {data,models} = mock()
  assert.equal(await counterContacts({}),null)
  await assert.rejects(counterContacts({...data,contacts:{version:0}}),/Rebuild/)
  await assert.rejects(counterContacts(data,texture(95),{},new THREE.Scene(),models),/Damaged/)
})

test('restrict to the supporting board and share visibility with both streamed objects', async () => {
  const {data,models,bench,cup,level} = mock()
  const scene = new THREE.Scene(), state = {}
  setTableContact(state,.7)
  const table = await counterContacts(data,texture(96*96),state,scene,models)
  table.begin()
  const bytes = table.prepare(level), mesh = scene.children[0]
  assert.ok(bytes > 0)
  assert.equal(mesh.material.uniforms.strength.value,.7)
  assert.equal(mesh.material.depthWrite,false)
  assert.equal(mesh.material.depthTest,true)
  assert.equal(mesh.castShadow,false)
  assert.equal(mesh.visible,false)
  const stats = {draws:0,triangles:0}, eye = new THREE.Vector3()
  const update = () => table.draw(eye,visible,stats)
  bench.contactLevel = level
  update()
  assert.equal(mesh.visible,false)
  cup.contactLevel = {}
  update()
  assert.equal(stats.draws,1)
  const {position,contact} = mesh.geometry.attributes
  let area = 0
  const read = i => new THREE.Vector3().fromBufferAttribute(position,i)
  for (let i=0; i<position.count; i++) {
    assert.ok(position.getX(i) <= 1e-6 && position.getX(i) >= -.40001)
    assert.ok(Math.abs(position.getZ(i)) <= .20001)
    assert.equal(position.getY(i),.5)
    assert.equal(contact.getW(i),0)
    assert.ok(contact.getX(i) >= -1e-6 && contact.getX(i) <= 1.000001)
    if (!(i%3)) area += new THREE.Triangle(read(i),read(i+1),read(i+2)).getArea()
  }
  assert.ok(Math.abs(area-.16)<1e-5)
  setTableContact(state,0)
  assert.equal(mesh.material.visible,false)
  setTableContact(state,.3)
  assert.equal(mesh.material.visible,true)
  assert.equal(mesh.material.uniforms.strength.value,.3)
  eye.set(10,0,0)
  update()
  assert.equal(mesh.visible,false)
  eye.set(0,0,0)
  bench.contactLevel = {}
  update()
  assert.equal(mesh.visible,false)
  bench.contactLevel = level
  update()
  assert.equal(mesh.visible,true)
  table.begin()
  update()
  assert.equal(mesh.visible,false)
  assert.equal(table.discard(level),bytes)
  assert.equal(table.discard(level),0)
  assert.equal(scene.children.length,0)
  table.release()
  assert.equal(state.tableMaterial,undefined)
})

const cache = new URL('../../../Work/Chronicle/District/', import.meta.url)
const load = name => gunzipSync(readFileSync(new URL(name+'.gz',cache)))
const buffer = b => b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength)
test('each prepared tabletop placement has a receiver at every detail level', {
  skip: !existsSync(new URL('district.json.gz',cache)) && 'Prepare the district first'
}, async t => {
  const data = JSON.parse(load('district.json'))
  const cfg = data.contacts
  if (!cfg) return t.skip('Older cache without tabletop lighting')
  const scene = new THREE.Scene(), district = new District(scene,data)
  const asset = path => ({arrayBuffer:()=>buffer(load(path))})
  const table = await counterContacts(data,asset,{},scene,district.models)
  const model = key => district.models.find(e=>e.name===key)
  for (const name of Object.keys(cfg.tables)) {
    const entry = model(name)
    assert.ok(entry,name)
    assert.ok(cfg.tables[name]?.length)
    for (const level of entry.levels) {
      const b = buffer(load('models/'+level.info.id+'.bin'))
      level.mesh = {geometry:await unpack(b,level.model,level.info)}
      assert.ok(table.prepare(level))
      for (const [instance,layer,slot] of cfg.tables[name]) {
        const [key] = cfg.shapes[layer]
        const item = model(key).items.find(q=>q.slot===slot)
        table.begin()
        entry.items.find(q=>q.slot===instance).contactLevel = level
        item.contactLevel = {}
        const stats = {draws:0,triangles:0}
        table.draw(item.hull.getCenter(new THREE.Vector3()),visible,stats)
        assert.equal(stats.draws,1,name+' · '+key+' '+slot)
        assert.ok(stats.triangles > 0)
      }
      table.discard(level)
      level.mesh.geometry.dispose()
    }
  }
  table.release()
})

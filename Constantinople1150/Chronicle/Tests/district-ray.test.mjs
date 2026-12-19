import test from 'node:test'
import assert from 'node:assert/strict'
import { existsSync } from 'node:fs'
import * as T from 'three'
import { matrixFor } from '../Engine/assets.mjs'
import { freezeDistrict, frameRay, measure, probeFrame, probeInstance, report } from '../Engine/district-ray.mjs'
import { compare, readDistrict, sourceHints, survey } from '../Tools/probe.mjs'

const position = (x, y, note = '') => [x,y,0,0,1,1,1,0,note]
function scene() {
  const camera = new T.PerspectiveCamera(55, 2, .1, 80)
  camera.updateMatrixWorld()
  const geometry = new T.PlaneGeometry(3, 2)
  geometry.setAttribute('aSurface', new T.Uint16BufferAttribute([0,0,0,0], 1))
  const rows = [position(0,-3,'Interpretation'),position(22,-3),
    position(0,-3,'Lime'),position(0,-3.011,'Brick'),position(0,-7,'Reserve')]
  const model = { instances:rows, levels:[{ id:'all' },{ id:'low' }] }
  const data = { source:'sample', surfaces:[{ name:'Plaster', layer:4 }], models:{ Door:model } }
  const mesh = new T.InstancedMesh(geometry,new T.MeshBasicMaterial(),3)
  mesh.setMatrixAt(0, matrixFor(rows[3]))
  mesh.setMatrixAt(1, matrixFor(rows[2]))
  mesh.setMatrixAt(2, matrixFor(rows[4]))
  mesh.count = 2
  const level = { name:'Door', mesh, model, info:model.levels[1] }
  const district = { levels:[level], data, stats:{loading:0} }
  const frame = freezeDistrict(district,camera)
  return { district, frame, mesh, camera, data, model }
}

test('source row survives frustum compaction, a moved camera and later streaming', () => {
  const {frame,mesh,camera,district} = scene()
  mesh.setMatrixAt(1,new T.Matrix4())
  mesh.visible = false
  camera.position.set(7,3,8)
  camera.updateMatrixWorld()
  const sample = probeFrame(frame,.5,.5)
  assert.equal(sample.hits.length,2,'shared triangle edges do not produce duplicate surfaces')
  const [a,b] = sample.hits
  assert.deepEqual([a.instance,a.level,a.id,a.tag,a.matches,a.surface,a.layer], [2,1,'low','Lime',1,'Plaster',4])
  assert.deepEqual(a.position,[0,-3,0])
  assert.ok(a.triangle.flat().every(v => v >= 0 && v <= 1))
  assert.ok(Math.abs(a.distance-3) < .00001)
  assert.equal(b.instance,3)
  assert.ok(Math.abs(measure(a,b).direct-.011) < .00001)
  assert.equal(measure(a,b).height,0)
  assert.equal(probeFrame(freezeDistrict(district,camera), .5,.5).hits.length, 0)
  assert.equal(probeFrame(frame, .04,.06).hits.length,0)
  assert.equal(report(frame,sample,9),null)
})

test('exact export can be replayed at another level and excludes the screen outline', () => {
  const {frame,mesh,data} = scene()
  const sample = probeFrame(frame,.53,.56)
  const record = JSON.parse(JSON.stringify(report(frame,sample,1)))
  assert.equal(record.hit.instance,3)
  assert.equal(record.hit.triangle,undefined)
  assert.ok(record.hit.position[0]>0 && record.hit.position[2]<0)
  assert.equal(record.source,data.source)
  const hits = probeInstance(data,'Door',3,0,mesh.geometry,record.ray)
  assert.equal(hits.length,1)
  assert.ok(measure(record.hit,hits[0]).direct < 1e-6)
  assert.equal(hits[0].id,'all')
})

test('invalid coordinates and untrusted record keys cannot select another shape', async () => {
  const {frame,data,mesh} = scene()
  for (const p of [[-1,0],[.1,1.01],['1',.5],[0,NaN]]) assert.throws(()=>frameRay(frame,...p),RangeError)
  const sample = probeFrame(frame,.5,.5)
  const record = report(frame,sample)
  for (const q of [{direction:[1,1,1]},{origin:[null,0,0]},{near:-1},{far:Infinity}])
    assert.throws(()=>probeInstance(data,'Door',2,1,mesh.geometry,{...sample.ray,...q}),RangeError)
  for (const q of [{model:'__proto__'},{level:-1},{instance:23},{id:'x'}])
    await assert.rejects(compare(data,{...record,hit:{...record.hit,...q}}))
  await assert.rejects(compare(data,{...record,source:'old'}),/revision/)
  await assert.rejects(survey(data,'__proto__.a'))
})

test('same transforms report ambiguity. Two points measure horizontal and vertical spans', () => {
  const {frame,model} = scene()
  model.instances.push(position(0,-3,'Other'))
  const [a] = probeFrame(frame,.5,.5).hits
  assert.equal(a.matches,2)
  assert.equal(a.instance,2)
  assert.deepEqual(measure({position:[2,3,6]},{position:[5,7,-6]}), {direct:13,horizontal:5,height:-12})
})

test('a numbered dwelling and its plaster find local references without a generated pack', () => {
  const hints = sourceHints({model:'Domus_003',surface:'LimePatch'})
  assert.ok(hints.model.some(row=>row.startsWith('District/Tools/dwellings.py:')))
  assert.ok(hints.surface.some(row=>row.startsWith('District/Tools/finishes.py:')))
  const way = sourceHints({model:'Weather_WornWay',surface:'RegiaVia'})
  for (const references of Object.values(way)) {
    assert.ok(references.some(row=>row.startsWith('District/Tools/wearing.py:')))
  }
})

const prepared = existsSync(new URL('../../../Work/Chronicle/District/district.json.gz',import.meta.url))
test('prepared district survey, material and original triangle round-trip in both detail levels',
  { skip:!prepared && 'Prepare the district cache.' }, async () => {
    const data = readDistrict()
    const record = await survey(data,'Bread.Door',.43,.61)
    assert.ok(record?.hit?.surface)
    const { levels } = await compare(data,record)
    const original = levels.find(item => item.original)
    assert.equal(original.match.face,record.hit.face)
    assert.ok(Math.abs(original.match.shiftMm) < .001)
    assert.equal(levels.length,data.models[record.hit.model].levels.length)
    await assert.rejects(compare(data,{...record,hit:{...record.hit,face:-1}}))
  })

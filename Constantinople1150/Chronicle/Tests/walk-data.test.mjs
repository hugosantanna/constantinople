import { test } from 'node:test'
import assert from 'node:assert/strict'
import { inspectWalk,pairFrame,parseWalk,seekTime,stamp,walkReport } from '../Tools/walk-data.mjs'

const headers='seconds,frame_ms,game_ms,render_ms,rhi_ms,gpu_ms,x,y,z,yaw,leg'
const source=[
  [1,0,1,2,3,7,0,0,0,0,0,300,1],
  [2,90,1,2,3,7,1,0,0,0,0,300,1],
  [3,10,1,2,3,7,2,0,0,0,1,310,1],
  [4,50,1,2,3,8,3,0,0,-90,1,20,0],
  [5,20,1,2,3,8,3,0,0,-89,2,4,0],
  [6,10,1,2,3,7,4,0,0,-80,2,240,1],
  [7,999,1,2,3,7,4,0,0,-80,3,240,1]
]
const csv=(rows=source,old=false)=>[headers+(old?'':',arm_cm,body'),...rows.map(row=>row.slice(0,old?11:13))].join('\r\n')
const walk=parseWalk('\ufeff'+csv()+'\n')
const legacy=parseWalk(csv(source,true))

test('Regia report excludes warm-up and the settling tail and interpolates percentiles',()=>{
  const m=inspectWalk(walk)
  assert.equal(m.frames,4)
  assert.equal(m.fps,1000/22.5)
  assert.equal(m.average,22.5)
  assert.ok(Math.abs(m.p95-45.5)<1e-8)
  assert.equal(m.slow,1)
  assert.equal(m.gpu,7.5)
  assert.equal(m.worst,3)
  assert.deepEqual(m.retract,{amount:290,index:3})
  assert.equal(m.shortest,4)
  assert.equal(m.bodyAway,.07)
  assert.deepEqual([...walk.legs.keys()],[1,2])
  assert.equal(inspectWalk(walk,walk.legs.get(2),16.6667).slow,1)
  assert.equal(inspectWalk(legacy).shortest,null)
  assert.equal(inspectWalk(legacy).retract,null)
  assert.equal(inspectWalk(legacy).bodyAway,null)
})

test('local pairing follows the same leg, with unequal frame counts and missing legs',()=>{
  const other=parseWalk(csv(source.filter((_,i)=>i!==2),true))
  assert.deepEqual(pairFrame(walk,other,3),{index:2,distance:0})
  assert.deepEqual(pairFrame(walk,other,4),{index:3,distance:0})
  const short=parseWalk(csv(source.filter(r=>r[10]!==1)))
  assert.equal(pairFrame(walk,short,3),null)
  assert.equal(walkReport(walk,walk,3,33,short).reference,undefined)
  const data=walkReport(walk,walk.legs.get(1),3,33,other)
  assert.equal(data.reference.frames,1)
  assert.equal(data.reference.sample.row,4)
  assert.equal(data.selected.sample.row,5)
  assert.equal(data.selected.sample.previousArmCm,310)
  assert.equal(data.distanceMetres,0)
  assert.equal(data.selected.legStart,1)
  assert.equal(data.selected.legEnd,1)
})

test('scrubbing clamps to the measured range, including one-leg views',()=>{
  for(const [t,i] of [[0,2],[3.1,2],[3.6,3],[4.8,4],[8,5]]) assert.equal(seekTime(walk,t),i)
  assert.equal(seekTime(walk,10,walk.legs.get(1)),3)
  assert.equal(seekTime(walk,0,walk.legs.get(2)),4)
  assert.throws(()=>stamp(walk,6))
  assert.equal(stamp(walk,3).frame_ms,50)
})

test('reject non-walk CSV, inverted clocks, duplicate columns, NaN and negative time',()=>{
  for(const bad of [csv().replace('seconds','foo'),csv().replace('arm_cm','leg'),
    csv().replace('90,1,2','NaN,1,2'),csv().replace('90,1,2','-1,1,2'),
    csv().replace('7,999','0,999'),csv().replace('1,0,1','==,0,1'),
    csv().replace('7,999','7,'),csv(source.slice(0,4)),csv([...source,source[1]])])
    assert.throws(()=>parseWalk(bad))
})

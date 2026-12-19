import test from 'node:test'
import assert from 'node:assert/strict'
import { existsSync,readFileSync } from 'node:fs'
import { gunzipSync } from 'node:zlib'
import { Ground,distance } from '../Engine/ground.mjs'
import { delivery } from '../Engine/courier.mjs'
import { dimensions,sightFan,streetPlane,trialRules,traceTrial } from '../Engine/letter-trace.mjs'
import { letterTrial,predictRun } from '../Engine/letter-practice.mjs'

const path=[{x:13,y:-7},{x:7,y:2},{x:6,y:8}]
const point=(x=0,y=0,a=0)=>({x,y,a,z:0})
const query=s=>new URLSearchParams(s)
const slot=new URL('../../../Work/Chronicle/District/',import.meta.url)
const read=key=>gunzipSync(readFileSync(new URL(key+'.gz',slot)))
let world
if (existsSync(new URL('district.json.gz',slot))) {
  const data=JSON.parse(read('district.json')), nav=read(data.navigation.path)
  world={data,ground:new Ground(data.navigation,new Int16Array(nav.buffer,nav.byteOffset,nav.length/2))}
}
const prepared={skip:!world && 'Prepare the district first'}

test('the editor only accepts known ranges and leaves all contact markers and campaign rules intact',()=>{
  const rules=trialRules(query('notice=6.77&ear=8.749&cone=1.2205&decoy=13&chase=4.756&remember=2.51&grab=.2&reach=2&contact=1'))
  assert.deepEqual(rules,{...delivery,notice:6.8,ear:8.75,cone:1.22,chase:4.76,remember:2.5})
  for (const [key,[lo,hi]] of Object.entries(dimensions)) {
    for (const bad of ['NaN','','-2','2e0','0x03','1,2',lo-.001,hi+.001]) {
      assert.deepEqual(trialRules(query(key+'='+bad)),delivery)
    }
    for (const x of [lo,hi,delivery[key]]) assert.equal(trialRules(query(key+'='+x))[key],x)
  }
  assert.ok(Object.isFrozen(rules))
  assert.equal(delivery.chase,4.58)
})

test('street coordinates round trip off-axis bends at metre scale',()=>{
  const plane=streetPlane(path)
  for (const p of [...path,point(15,5)]) {
    const q=plane.project(p)
    assert.ok(distance(p,plane.world(q.x,q.y))<1e-8)
    assert.ok(Math.abs(distance(path[1],p)-distance(plane.project(path[1]),q))<1e-8)
  }
  assert.ok(Math.abs(plane.project(path.at(-1)).y)<1e-8)
})

test('fields of view stop at solid ground boundaries and shorten after dark',()=>{
  const data=new Int16Array(260*240)
  const view=new Ground({x:-13,y:-12,width:260,height:240,step:.1,blocked:-32768},data)
  const p=point(),ray=hour=>sightFan(view,p,delivery,hour,10)[6]
  assert.ok(Math.abs(ray('day').x-delivery.notice)<.01)
  assert.ok(Math.abs(ray('night').x-delivery.notice*.76)<.01)
  for(let i=0;i<240;i++) view.field[i*260+160]=-32768
  assert.ok(ray('day').x>2.7 && ray('day').x<3)
})

test('a long pause at one post cannot grow the trace unboundedly or change earlier frames',()=>{
  const e={elapsed:0,phase:'courier',player:point(),speed:0,game:{stamina:5},decoys:2,
    held:false,drops:[],watchers:[],bodies:[point(1,1),point(20,20),{...point(),seated:true}]}
  const t=traceTrial(e,{})
  e.bodies[0].x=5
  assert.deepEqual(t.frames[0].neighbours,[point(1,1)])
  t.note({type:'step'})
  assert.equal(t.events.length,0)
  for (let i=1;i<=2401;i++) {
    e.elapsed=i/10
    t.note({type:'dispatch',result:'read',time:e.elapsed})
    e.record()
  }
  assert.ok(t.clipped && t.frames.length<=1201 && t.frames.length>=1101)
  assert.equal(t.events.length,160)
  assert.equal(t.frames.at(-1).t,240.1)
})

test('preview yields to the author and cancels without changing an active journey',prepared,async()=>{
  const config=query('to=milion&plan=decoy&view=first&hour=day')
  const original=letterTrial(world,config)
  const snapshot=()=>({...JSON.parse(original.encode()),savedAt:0})
  const saved=snapshot()
  let n=0
  assert.equal(await predictRun(world,config,'walk',()=>n++,()=>n>0),null)
  assert.equal(n,1)
  const t=await predictRun(world,config,'lure')
  assert.equal(t.action.outcome,'clean')
  assert.equal(t.events.filter(e=>e.result==='bait').length,2)
  assert.equal(t.frames.at(-1).t,t.action.elapsed)
  assert.equal(t.frames[0].decoys,2)
  assert.equal(t.frames.at(-1).decoys,0)
  assert.deepEqual(snapshot(),saved)
  assert.equal(original.trial.frames.length,1)
})

test('the preview replays legal decisions and the loss path without changing the seed',prepared,async()=>{
  const config=query('build=scribe&to=well&plan=plain&round=2&hour=day&chase=4.57')
  const a=await predictRun(world,config,'risk')
  const b=await predictRun(world,config,'risk')
  assert.equal(a.action.rules.chase,4.57)
  assert.equal(a.action.outcome,'lost')
  assert.equal(a.policy,'risk')
  assert.deepEqual(a.events,b.events)
  assert.deepEqual(a.frames,b.frames)
  assert.ok(a.frames.every(f=>f.watchers.length===3 && f.watchers.every(w=>Number.isFinite(w.gap))))
})

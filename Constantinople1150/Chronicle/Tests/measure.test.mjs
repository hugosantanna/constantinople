import test from 'node:test'
import assert from 'node:assert/strict'
import { existsSync,readFileSync } from 'node:fs'
import { gunzipSync } from 'node:zlib'
import { Lesson,staffRecord } from '../Engine/lesson.mjs'
import { atMark,blow,intercept,mark,pairAt,preparedStaff,stepDistance,timings,yard } from '../Engine/measure.mjs'
import { Ground,distance } from '../Engine/ground.mjs'
import { Campaign } from '../Engine/campaign.mjs'
import { sortWick } from '../Engine/practice-light.mjs'
import { lightMark,lessonShot,contactPoint } from '../Engine/measure.mjs'

const dir=new URL('../../../Work/Chronicle/District/',import.meta.url)
const read=key=>gunzipSync(readFileSync(new URL(key+'.gz',dir)))
const face={x:0,y:0,z:0,a:.1}
const practice=(match=false,tempo=1)=>new Lesson({player:{},opponent:{},view:{}},face,{match,tempo})
function play(e,n) { for(let i=0;i<n;i++) e.tick() }
function wait(e,when) {
  for(let i=0;i<1100;i++) {
    if (when()) return
    e.tick()
  }
  assert.fail([e.phase,e.cue,e.verdict,e.clock].join(' '))
}
const press=e=>{e.guard(true);e.guard(false)}

test('the same wick leaves the shadow and colour passes in daylight, with the wax still intact',()=>{
  const ids=Uint16Array.of(0,0,0,1,1,1,0,0,0)
  const array=Uint32Array.of(3,4,5,0,1,2,6,8,7)
  const mesh={attributes:{aSurface:{array:ids}},index:{array}}
  assert.equal(sortWick(mesh,['Wax','Fit_Flame','Flame'].map(name=>({name}))),6)
  assert.deepEqual([...array],[0,1,2,6,8,7,3,4,5])
  assert.deepEqual([...ids],[0,0,0,2,2,2,0,0,0])
  assert.equal(lightMark({height:()=>.07,trace:()=>1},face),null)
  assert.equal(lightMark({height:()=>0,trace:()=>0},face),null)
})

test('the orbit aims at the physical contact point in both orientations',()=>{
  const map={height:()=>0,trace:()=>1}
  for(const a of [0,1.5,3.7,6.1]) {
    const q={...face,a},p=atMark(q)
    const point=contactPoint(p,{impact:{local:[0,1.36,.88]}})
    assert.ok(Math.abs(distance(point,q)-.66)<1e-9)
    assert.equal(point.z,1.36)
    for(const aspect of [.45,.6,1,1.78,2.4]) for(const yaw of [-114,4,96]) {
      const shot=lessonShot(map,p,q,aspect,{yaw,target:point})
      assert.ok(Math.abs(Math.hypot(distance(shot,point),point.z-shot.z)-shot.depth)<1e-9)
      assert.ok(Math.abs(Math.sin(shot.pitch)*shot.depth+shot.z-point.z)<1e-9)
    }
  }
})

test('the wide mark and the closed mark share a level floor and a reversible closing step',()=>{
  assert.equal(yard({trace:()=>0,height:()=>0},face),null)
  assert.equal(yard({trace:()=>1,height:()=>.003},face),null)
  const here=yard({trace:()=>1,height:()=>0},face)
  assert.ok(here)
  assert.ok(Math.abs(distance(atMark(here),here)-mark)<1e-9)
  const e=practice()
  assert.equal(e.move(-1),false)
  e.move(1)
  const frames=[]
  for(let i=0;i<=44;i++) {
    const at=e.motion('player').motion
    if (i<44) assert.equal(at.action,'staff_close')
    assert.ok(Math.abs(distance(e.leon,e.player)-stepDistance(i))<1e-9)
    frames.push(e.gap)
    if (i<44) play(e,1)
  }
  e.move(-1)
  for(let i=44;i>=0;i--) {
    assert.equal(e.gap,frames[i])
    play(e,1)
  }
})

test('catching the staff has a hard cutoff and a shared impact frame in both directions',()=>{
  for(const actor of ['leon','player']) for(const [weight,rule] of Object.entries(timings)) {
    const s=blow(actor,weight,mark)
    assert.equal(intercept(s,s.decide+1),false)
    assert.equal(pairAt(s,s.contact,s.receiver).motion.action,'staff_tagged')
    assert.equal(intercept(s,s.decide),true)
    assert.equal(pairAt(s,s.decide,actor).motion.action,rule.wood)
    assert.equal(pairAt(s,s.decide,s.receiver).motion.action,'staff_raise')
    assert.equal(pairAt(s,s.contact,s.receiver).motion.elapsed,0)
    assert.equal(pairAt(s,s.contact,actor).motion.elapsed,s.contact/100)
    assert.equal(pairAt(s,s.contact,s.receiver).motion.action,'staff_answer')
    assert.equal(pairAt(s,s.end,s.receiver).motion.action,'staff_open')
    const far=blow(actor,weight,1.94,0)
    assert.equal(far.target,'air')
    assert.equal(pairAt(far,rule.contact,far.receiver).motion.action,'staff_open')
    assert.equal(pairAt(far,rule.contact,'anna'),null)
  }
})

test('a missed step, held guard, late input and fair return teach distinct consequences',()=>{
  const e=practice()
  e.hit('light')
  play(e,32)
  assert.equal(e.verdict,'short')
  wait(e,()=>e.phase==='lead')
  e.move(1)
  assert.equal(e.hit('light'),false)
  play(e,44)
  e.hit('light')
  play(e,86)
  e.hit('light')
  play(e,32)
  assert.equal(e.verdict,'stronger')
  wait(e,()=>e.phase==='lead')
  e.hit('heavy')
  play(e,126)
  e.guard(true)
  play(e,128+60)
  assert.equal(e.verdict,'early')
  e.guard(false)
  wait(e,()=>e.parry)
  play(e,47)
  press(e)
  play(e,13)
  assert.equal(e.verdict,'late')
  wait(e,()=>e.parry)
  play(e,46)
  press(e)
  play(e,14)
  assert.equal(e.verdict,'caught')
  assert.ok(e.hit('light'))
  wait(e,()=>e.completed)
  wait(e,()=>e.intermission)
  assert.deepEqual(e.events.filter(i=>i.type==='staffRecord'),[{type:'staffRecord',winner:null}])
  assert.ok(e.call())
  assert.equal(e.call(),false)
})

test('stepping out lets Leon miss. A step back in is required to score',()=>{
  const e=practice(true)
  assert.equal(e.cue,'read')
  assert.ok(e.move(-1))
  play(e,188)
  assert.equal(e.verdict,'evaded')
  wait(e,()=>e.phase==='lead')
  assert.equal(e.cue,'answer')
  e.move(1)
  play(e,44)
  e.hit('light')
  play(e,86)
  assert.deepEqual(e.score,{player:1,leon:0})
  wait(e,()=>e.result)
  assert.equal(e.score.leon,3)
  assert.equal(e.score.player,1)
  assert.equal(e.events.filter(i=>i.type==='staffRecord').length,1)
})

test('the same response wins at 20–240 Hz with one sound for each contact',()=>{
  for(const tempo of [.5,1,1.25]) for(const rate of [20,24,30,60,73,120,144,240]) {
    const e=practice(true,tempo)
    for(let n=0;n<rate*45 && !e.intermission;n++) {
      if (e.phase==='lead' && e.cue!=='read') e.hit(e.cue==='bind'?'heavy':'light')
      if (e.parry && e.clock>=22) press(e)
      e.advance(1/rate)
    }
    assert.equal(e.result,'player')
    assert.deepEqual(e.score,{player:3,leon:0})
    assert.deepEqual(e.events.filter(v=>v.kind && v.kind!=='lift').map(v=>v.kind),
      ['wood','linen','linen','wood','linen'])
    assert.equal(e.events.filter(v=>v.kind==='lift').length,5)
  }
})

test('the journal retains a result without equipment changes or a stranded guard on reload',
  {skip:!existsSync(new URL('district.json.gz',dir)) && 'Prepare the district'},()=>{
  const data=JSON.parse(read('district.json')),nav=read(data.navigation.path)
  const world={data,ground:new Ground(data.navigation,new Int16Array(nav.buffer,nav.byteOffset,nav.length/2))}
  const c=new Campaign(world)
  assert.equal(c.practise(),false)
  c.travel(c.opponent)
  const entry=JSON.parse(c.encode())
  assert.ok(c.practise({match:true}))
  const e=c.lesson
  assert.equal(c.bout('spar').ok,false)
  assert.equal(c.travel(c.sites.anna),false)
  assert.equal(c.nearby(),null)
  for(let i=0;i<480;i++) {
    if (e.parry) press(e)
    if (e.phase==='lead' && e.cue!=='read') e.hit(e.cue==='bind'?'heavy':'light')
    c.step(1/30)
  }
  assert.equal(e.result,'player')
  assert.deepEqual(c.staff,{v:1,wins:1,best:0})
  const back=new Campaign({...world,saved:c.encode()})
  assert.equal(back.lesson,null)
  assert.deepEqual(back.staff,c.staff)
  assert.equal(back.nearby(),back.opponent)
  assert.ok(c.leaveIntervention())
  for(const key of ['game','player','view','visited','story','knock','basket','table','quay','tracked','notes'])
    assert.deepEqual(JSON.parse(c.encode())[key],entry[key])
  assert.equal(staffRecord({v:1,wins:2,best:99}),null)
  assert.equal(staffRecord({v:1,wins:0,best:0}),null)
})

const manifest=new URL('../../../Work/Characters/manifest.json',import.meta.url)
test('the two physical rigs and eye rig agree with the authored distances and tick cuts',
  {skip:!existsSync(manifest) && 'Build the cast'},t=>{
  const {assets}=JSON.parse(readFileSync(manifest))
  if (!assets.leon?.clips.staff_close) return t.skip('Older pack, paired practice unavailable')
  for(const id of ['player','player_view','leon']) assert.ok(preparedStaff(assets[id].clips,id==='player_view'),id)
})

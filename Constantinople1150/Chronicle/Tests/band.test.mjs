import test from 'node:test'
import assert from 'node:assert/strict'
import { existsSync,readFileSync } from 'node:fs'
import { gunzipSync } from 'node:zlib'
import { Ground,distance } from '../Engine/ground.mjs'
import { Campaign } from '../Engine/campaign.mjs'
import { bandTrial } from '../Engine/band-practice.mjs'
import { Band,streetFrame } from '../Engine/band.mjs'
import { rollPoint,rollSample,rollerShot } from '../Engine/band-roll.mjs'
import { progress,parity } from '../Engine/loom-repair.mjs'
import { binding,sampleDraft } from '../Engine/loom.mjs'
import { weave } from '../Engine/loom-texture.mjs'
import { beginBand,scenes } from '../Story/loom-story.mjs'

const slot=new URL('../../../Work/Chronicle/District/',import.meta.url)
const read=key=>gunzipSync(readFileSync(new URL(key+'.gz',slot)))
let world
if (existsSync(new URL('district.json.gz',slot))) {
  const data=JSON.parse(read('district.json')), nav=read(data.navigation.path)
  world={data,ground:new Ground(data.navigation,new Int16Array(nav.buffer,nav.byteOffset,nav.length/2))}
}
const prepared={skip:!world && 'Prepare the district first'}
const trial=ending=>bandTrial(world,new URLSearchParams({ending}))
const frame=[-200.78922,151.86613,-.395,73.85,1,1,1,88,'']

function *repair(ending,mark) {
  let s=beginBand(ending)
  for (let i=0;i<19;i++) {
    yield {v:1,ending,lang:'pt',mode:'repair',repair:s,draft:sampleDraft('eyes')}
    if (s.phase==='finished') return
    if (s.phase==='locate') s=progress(s,'find',s.fault)
    else if (s.phase==='choose') s=progress(s,'mark',mark)
    else if (s.phase==='lift') s=progress(s,'lift',parity(s.row))
    else s=progress(s,s.phase)
  }
  assert.fail('Repair never ended')
}

test('the accessible frame wins even with a closer upstairs loom',()=>{
  const mark={x:-203.6466,y:151.65758,z:-.401}
  const upstairs=[mark.x,mark.y,2.6,90,1,1,1]
  const find=instances=>streetFrame({models:{FrameLoom0:{instances}}},mark)
  assert.equal(find([upstairs]),null)
  assert.equal(find([upstairs,frame]),frame)
  assert.equal(streetFrame({},mark),null)
})

test('both marked endings survive every interruption and the roller has its own copy',()=>{
  for(const ending of Object.keys(scenes)) for(const mark of ['sign','match']) {
    const knock={repeat:true,complete:true,outcome:{id:ending}}
    const site={}
    let band=new Band(knock,site,null)
    assert.equal(band.offered,true)
    let snapshot
    for(const state of repair(ending,mark)) {
      assert.ok(band.update(state))
      assert.equal(band.update(state,'draft'),state.repair.phase==='finished')
      snapshot=JSON.parse(JSON.stringify(band.serialize()))
      assert.ok(JSON.stringify(snapshot).length<1100)
      band=new Band(knock,site,snapshot)
      assert.equal(band.damaged,false)
      assert.deepEqual(band.state,state)
    }
    assert.equal(band.offered,false)
    assert.equal(band.result.mark,mark)
    assert.deepEqual(band.result.text,scenes[ending][mark])
    assert.equal(band.update([...repair(ending,mark==='sign'?'match':'sign')].at(-1)),false)
    const other={...band.state,mode:'design',draft:sampleDraft('quay')}
    assert.equal(band.update(other),true)
    assert.deepEqual(band.cloth,snapshot.state.draft)
    assert.ok(band.update(other,'draft'))
    assert.deepEqual(band.cloth,other.draft)
    assert.ok(band.update(other,'band'))
    assert.deepEqual(band.cloth,band.result.draft)
    assert.equal(band.update({...band.state,repair:beginBand(ending)}),false)
  }
})

test('an unbound pattern can be edited and reopened without replacing the displayed sample',()=>{
  const knock={repeat:true,complete:true,outcome:{id:'supper'}}
  const band=new Band(knock,{},null)
  const state=[...repair('supper','match')].at(-1)
  const loose={...state.draft,lifts:'f'.repeat(24)}
  assert.equal(binding(loose).bound,false)
  assert.ok(band.update(state))
  assert.ok(band.update(state,'draft'))
  const next={...state,draft:loose,mode:'design'}
  assert.ok(band.update(next))
  assert.equal(band.update(next,'draft'),false)
  const restored=new Band(knock,{},band.serialize())
  assert.deepEqual(restored.state.draft,loose)
  assert.deepEqual(restored.cloth,state.draft)
  const damaged=new Band(knock,{},{...band.serialize(),work:loose})
  assert.ok(damaged.damaged)
  assert.equal(damaged.result.mark,'match')
  assert.equal(damaged.work,null)
  assert.equal(new Band({...knock,outcome:{id:'third'}},{},band.serialize()).state,null)
  assert.equal(new Band({...knock,repeat:false},{},band.serialize()).state,null)
})

test('the sample wraps clear of the front axle and keeps a right-side-out normal around the bend',()=>{
  for(let row=0;row<=70;row++) for(const u of [0,.14,.5,.87,1]) {
    const [,y,z]=rollPoint(u,row*.009)
    assert.ok(Math.hypot(y-.931,z-1.0685)>.1169)
    assert.ok(y>.39)
  }
  const draft=sampleDraft('quay')
  const mesh=rollSample(draft,weave(draft,96),frame)
  assert.equal(mesh.material.map.image.width,96)
  assert.ok(mesh.geometry.boundingSphere.radius<.65)
  const normal=mesh.geometry.getAttribute('normal')
  assert.ok(normal.getY(1)>.9)
  assert.ok(normal.getZ(55*27)>.9)
  for (const yaw of [-42,0,42]) for (const aspect of [390/844,16/9]) {
    const wide=rollerShot(frame,{zoom:1,yaw},aspect)
    const detail=rollerShot(frame,{zoom:6,yaw},aspect)
    assert.deepEqual(wide.eye,detail.eye)
    assert.ok(wide.depth>1 && wide.depth<1.3)
    assert.ok(wide.fov>51 && detail.fov<14)
  }
})

test('all seven letters unlock a walkable bench and keep the paid history intact',prepared,()=>{
  const fresh=new Campaign(world)
  assert.equal(fresh.sites.loom.offstage,true)
  assert.equal(fresh.travel(fresh.sites.loom),false)
  assert.equal(fresh.weave(null),false)
  for(const ending of Object.keys(scenes)) {
    const c=trial(ending), loom=c.sites.loom
    assert.equal(c.band.ending,ending)
    assert.equal(c.nearby(),loom)
    assert.equal(c.goal,loom)
    const money=c.game.coins, xp=c.game.xp, history=c.knock.serialize()
    assert.ok(c.travel(c.sites.irene))
    const done=[...repair(ending,'match')].at(-1)
    assert.equal(c.weave(done),false)
    if (ending==='third') {
      assert.ok(c.follow(loom))
      for (let i=0;i<2000 && c.guide;i++) c.step(1/30)
      assert.equal(c.guide,null)
      assert.ok(distance(c.player,loom)<.075)
    } else assert.ok(c.travel(loom))
    assert.equal(c.nearby(),loom)
    for(const state of repair(ending,'match')) assert.ok(c.weave(state))
    assert.ok(c.weave(done,'draft'))
    const back=new Campaign({...world,saved:c.encode()})
    assert.equal(back.game.coins,money)
    assert.equal(back.game.xp,xp)
    assert.deepEqual(back.knock.serialize(),history)
    assert.equal(back.band.result.mark,'match')
    assert.deepEqual(back.band.cloth,done.draft)
    assert.equal(back.nearby(),back.sites.loom)
    assert.ok(back.speak('irene').choices.some(r=>r.id==='round'))
  }
})

test('each household remembers the hanging at dusk through the change of shift and cloth',prepared,()=>{
  for(const ending of Object.keys(scenes)) for(const mark of ['match','sign']) {
    const start=trial(ending), done=[...repair(ending,mark)].at(-1)
    const history=start.knock.serialize(), purse=[start.game.coins,start.game.xp]
    assert.ok(start.weave(done))
    assert.ok(start.weave(done,'draft'))
    start.hour='day'
    const host=start.goal
    assert.ok(start.travel(host))
    assert.equal(start.nearby(),host)
    assert.equal(start.lamp.available,false)
    assert.equal(start.askHousehold(host),null)
    start.hour='night'
    assert.equal(start.lamp.available,true)
    const line=start.askHousehold(host)
    assert.ok(start.travel(start.sites.loom))
    assert.equal(start.choose(line.node,'show').ok,false)
    assert.ok(start.travel(host))
    assert.ok(start.choose(line.node,'wait').ok)
    assert.equal(start.household.visit,null)
    assert.equal(start.choose(line.node,'show').ok,false)
    assert.ok(start.choose(start.askHousehold(host).node,'show').ok)
    const k=new Campaign({...world,saved:start.encode()})
    assert.equal(k.lamp.available,false)
    assert.ok(k.travel(k.sites.loom))
    assert.ok(k.weave(done,'band'))
    assert.equal(k.band.work,null)
    assert.equal(k.lamp.display,'draft')
    k.hour='dawn'
    assert.ok(k.travel(k.goal))
    const morning=k.askHousehold(k.nearby()), choice=morning.choices[1].id
    assert.ok(k.choose(morning.node,choice).ok)
    assert.equal(k.choose(morning.node,morning.choices[0].id).ok,false)
    const back=new Campaign({...world,saved:k.encode()})
    assert.equal(back.lamp.complete,true)
    assert.deepEqual(back.household.serialize(),{v:1,ending,mark,display:'draft',choice})
    assert.deepEqual([back.game.coins,back.game.xp],purse)
    assert.deepEqual(back.knock.serialize(),history)
  }
})

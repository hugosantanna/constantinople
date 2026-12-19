import test from 'node:test'
import assert from 'node:assert/strict'
import { existsSync,readFileSync } from 'node:fs'
import { gunzipSync } from 'node:zlib'
import { Campaign } from '../Engine/campaign.mjs'
import { Ground, bearing, distance, offset } from '../Engine/ground.mjs'
import { Courier, delivery, screenBetween } from '../Engine/courier.mjs'
import { LetterRoad, posts, stepAround } from '../Engine/letter-road.mjs'
import { pass, offer, passPose, profileShot, stepPass } from '../Engine/letter-pass.mjs'
import { castPacket, advancePacket } from '../Engine/packet-flight.mjs'
import { paperVoice } from '../Engine/post-sound.mjs'
import { letterTrial,practiceSettings } from '../Engine/letter-practice.mjs'
import { makeDispatch } from '../Story/knock.mjs'
import { createGame, inspect } from '../Systems/index.mjs'

const place=(x=0,y=0,a=0)=>({x,y,z:0,a})
const slot=new URL('../../../Work/Chronicle/District/',import.meta.url)
const read=key=>gunzipSync(readFileSync(new URL(key+'.gz',slot)))
let world
if (existsSync(new URL('district.json.gz',slot))) {
  const data=JSON.parse(read('district.json')), nav=read(data.navigation.path)
  world={data,ground:new Ground(data.navigation,new Int16Array(nav.buffer,nav.byteOffset,nav.length/2))}
}
const prepared={skip:!world && 'Prepare the district first'}
function court(wall=false) {
  const field=new Int16Array(250*100)
  if (wall) for (let j=0;j<82;j++) field[j*250+65]=-32768
  return new Ground({width:250,height:100,x:-5,y:-5,step:.1,blocked:-32768},field)
}
function small(wall=false) {
  const ground=court(wall), player={...place(),radius:.71}
  const sites={irene:{...place(-1.3,0),id:'irene'},well:{...place(17,1),id:'well'}}
  const challenge=makeDispatch(1150,'well')
  const game=createGame(), view={a:0,pitch:0}
  const e=new Courier({ground,player,sites,game,view,challenge,people:[sites.irene]})
  return {e,ground,player,game,view}
}

test('both handoffs change ownership once, on the same facing mark, with a planted final step',()=>{
  const ground=court(),reader={...place(),id:'irene'}
  for (const collect of [true,false]) {
    const p=place(1.52,.23), beat=offer(ground,p,reader,collect,[reader])
    assert.ok(beat)
    let swaps=0,holder=collect
    for (let f=0;f<500;f++) {
      const old={...p}
      const end=stepPass(beat,p,ground,.01,[reader])
      assert.ok(distance(old,p)<=.015201)
      if (end) break
      if (beat.walking) continue
      assert.ok(Math.abs(distance(p,reader)-pass.spacing)<.00051)
      assert.ok(Math.cos(p.a-bearing(p,reader))>.999)
      const take=passPose(collect,beat.time)
      assert.equal([take.player,take.reader].filter(t=>t.prop==='letter').length,1)
      if (holder!==!!take.reader.prop) {
        swaps++
        holder=!holder
        assert.ok(Math.abs(take.player.motion.elapsed-pass.meet)<=.011)
        assert.ok(Math.abs(take.reader.motion.elapsed-pass.receive)<=.011)
      }
      if (f===61) for (const aspect of [.46,1.777]) {
        const lens=profileShot(ground,p,reader,aspect,1,beat.time,false)
        assert.equal(ground.trace(reader,lens),1)
        assert.ok(lens.z>1.4 && lens.fov>35)
      }
    }
    assert.equal(swaps,1)
  }
  assert.equal(offer(ground,place(1.6),reader,true,[place(1.14)]),null)
  assert.equal(offer(court(true),place(1.92),reader,true,[]),null)
})

test('aim and launch agree in all quadrants and a packet slides down a wall instead of tunnelling',()=>{
  for (const a of [0,Math.PI/2,Math.PI,-Math.PI/2]) for (const step of [.01,.025]) {
    const g=court(),p=place(0,0,a),drop=castPacket(g,p)
    assert.equal(drop.landed,false)
    let contacts=0,top=0
    for (let i=0;i<120;i++) {
      if (advancePacket(g,drop,step)) contacts++
      top=Math.max(top,drop.z)
    }
    assert.equal(contacts,1)
    assert.ok(top>1.30 && top<1.32)
    assert.ok(distance(p,drop)>3.11 && distance(p,drop)<3.19)
    assert.ok(Math.cos(bearing(p,drop)-a)>.994)
    assert.equal(drop.z,.006)
    assert.ok(drop.age>=.69 && drop.age<.726)
  }
  const g=court(true),p=place(),d=castPacket(g,p)
  for (let i=0;i<85;i++) advancePacket(g,d,.01)
  assert.ok(d.landed && d.stopped)
  assert.ok(d.x>1.4 && d.x<1.45)
  assert.equal(g.trace(p,d),1)
  const near=castPacket(g,place(1.34))
  assert.ok(near.stopped && near.x<1.45)
})

test('sight distinguishes bystanders, seated neighbours, separate storeys and a gap between people',()=>{
  const q=place(0),p=place(4)
  assert.equal(screenBetween(q,p,[p,q,place(5),place(-.55),place(1,.42)]),0)
  assert.equal(screenBetween(q,p,[{...place(2),enabled:false},{...place(2),z:1},{...place(1),seated:true}]),0)
  assert.equal(screenBetween(q,p,[place(2)]),1)
  assert.ok(screenBetween(q,p,[place(2,.31)])<.49)
  assert.equal(screenBetween(q,p,[place(1,-.44),place(2,.47)]),0)
})

test('a closed corner defeats even a noisy runner and guides turn around the physical wall',()=>{
  const {ground,e,player}=small(true)
  const n=e.watchers[0]
  Object.assign(n,place(3,0,Math.PI),{gap:3})
  e.speed=5
  for (let j=0;j<300;j++) e.notice(n)
  assert.equal(n.attention,0)
  assert.equal(n.visible,false)
  const road=new LetterRoad(ground,player,e.destination)
  assert.ok(road.route.length>2)
  assert.ok(road.remaining>distance(player,e.destination))
  assert.equal(ground.trace(player,road.aim(player,.04)),1)
  assert.equal(stepAround(ground,player,place(1),[],1.6,{}),0)
  assert.ok(Math.abs(stepAround(ground,player,place(1),[place(.65)],2,{}))>1)
})

test('detection can fade, a feint cannot cross a wall, and the closer guard changes course only at landing',()=>{
  const {e,game,player}=small(true)
  const n=e.watchers[0]
  Object.assign(n,place(3,0),{gap:3,attention:.68})
  e.distract(place(.6))
  assert.equal(e.events.at(-1).result,'miss')
  assert.notEqual(n.mode,'investigate')
  for (let i=0;i<120;i++) e.notice(n)
  assert.equal(n.attention,0)
  const other=small()
  const f=other.e
  while(f.pass) f.advance(.01,{},inspect(other.game))
  assert.ok(f.call())
  assert.equal(f.call(),false)
  f.advance(.41,{},inspect(other.game))
  assert.equal(f.decoys,2)
  assert.equal(f.drops.length,0)
  f.advance(.01,{},inspect(other.game))
  assert.equal(f.decoys,1)
  assert.equal(f.drops.length,1)
  assert.equal(f.drops[0].landed,false)
  assert.equal(f.motion('player').prop,null)
  f.advance(.73,{},inspect(other.game))
  assert.equal(f.drops[0].landed,true)
  assert.equal(f.watchers.filter(w=>w.mode==='investigate'||w.mode==='read').length,1)
  assert.equal(f.events.filter(x=>x.result==='bait').length,1)
  assert.equal(game.duel,null)
  assert.equal(player.x,0)
})

test('the hand signal, stamina and first contact are distinct from a duel',()=>{
  for (const [when,kind] of [[null,'broken'],[.01,'blocked'],[.32,'turned']]) {
    const {e,player,game}=small()
    const before=game.stamina
    e.pass=null
    const n=e.watchers[0]
    Object.assign(n,offset(player,0,delivery.reach),{a:Math.PI,gap:delivery.reach,attention:1})
    const state=inspect(game)
    e.advance(.19,{},state)
    assert.equal(n.mode,'signal')
    assert.equal(e.grab,null)
    while (!e.grab && e.elapsed<2) e.advance(.01,{},state)
    assert.equal(e.grab,n)
    const at=e.elapsed
    for (let i=0;i<43;i++) {
      if (when!==null && n.age>=when) e.guard(true)
      e.advance(.01,{},state)
    }
    assert.equal(e.reaction.kind,kind)
    assert.ok(Math.abs(e.reaction.time-at-delivery.contact)<.0001)
    assert.equal(game.duel,null)
    assert.equal(e.pending,when===null?'lost':null)
    if (when!==null) assert.ok(game.stamina<before)
  }
})

test('fold, sleeve and tear have bounded reproducible audio at both output rates',()=>{
  for (const name of ['fold','throw','drop','cuff','tear']) for (const rate of [44100,48000]) {
    const wave=paperVoice(name,rate)
    const peak=wave.reduce((a,v)=>Math.max(a,Math.abs(v)),0)
    assert.ok(peak>.05 && peak<1)
    assert.equal(Math.abs(wave[0]),0)
    assert.equal(Math.abs(wave.at(-1)),0)
    assert.deepEqual(wave,paperVoice(name,rate))
  }
})

test('practice links carry bounded choices only, with earlier letters built through real receipts',prepared,()=>{
  assert.deepEqual(practiceSettings(new URLSearchParams('to=here&plan=x&round=400&build=toString&hour=0&ending=none')),
    {to:'milion',plan:'decoy',ending:'cords',round:'1',build:'runner',hour:'day',view:'third'})
  assert.equal(practiceSettings(new URLSearchParams('ending=name&plan=relay')).plan,'decoy')
  for (const build of ['runner','porter','scribe']) for (const ending of ['cords','hired','name','escort','oven','pail','knots']) {
    const c=letterTrial(world,new URLSearchParams({build,ending,round:3,to:'well',view:'first'}))
    assert.equal(c.table.outcome.id,ending)
    assert.equal(c.knock.letters.length,2)
    assert.equal(c.game.build,build)
    assert.equal(c.view.first,true)
    const e=c.encounter
    assert.equal(e.watchers.length,3)
    const r=posts(c.ground,c.sites,e.challenge)
    assert.ok(r.length>52)
    for (const w of r.patrol) for (const q of w.stops) {
      assert.equal(c.ground.trace(w.home,q),1)
      assert.equal(c.ground.height(q.x,q.y),q.z)
    }
    assert.equal(c.follow(c.sites.well),false)
    assert.equal(c.travel(c.sites.well),false)
    assert.equal(c.bout('training').ok,false)
    const restored=new Campaign({...world,saved:c.encode()})
    assert.equal(restored.knock.interrupted,'courier')
    assert.equal(restored.knock.target,'irene')
    assert.equal(restored.knock.state.phase,'plan')
    assert.equal(restored.encounter,null)
    assert.equal(c.leaveIntervention('clean'),false)
    assert.equal(c.leaveIntervention(),true)
    assert.equal(c.knock.state.phase,'retry')
  }
})

function walk(url,fps,style) {
  const c=letterTrial(world,new URLSearchParams(url)), e=c.encounter
  const pad={ahead:1,help:true,sprint:style==='rush'}
  const seen=new Set()
  while (c.encounter && e.elapsed<68) {
    const s=e.observed(),n=s.watcher
    if (e.pass && !e.pass.walking) seen.add(e.pass.reader.id)
    if (style==='lure' && e.running && s.decoys && n.gap>2.55 && n.gap<6.9 &&
        n.attention>.17 && n.mode!=='chase' && !e.reaction) e.call()
    pad.guard=style!=='lose' && s.close && s.contact<=.128
    c.step(1/fps,pad)
    for (const w of e.watchers) {
      assert.ok(distance(w,c.player)>.545)
      assert.notEqual(c.ground.height(w.x,w.y),null)
    }
    assert.notEqual(c.ground.height(c.player.x,c.player.y),null)
  }
  assert.ok(e.outcome,'route stalled at '+JSON.stringify(c.player))
  assert.equal(c.encounter,null)
  assert.equal(c.knock.state.result,e.outcome)
  assert.ok(seen.has('irene'))
  if (e.outcome==='lost') {
    assert.equal(c.knock.target,'irene')
    assert.equal(c.knock.state.phase,'retry')
    assert.equal(c.knock.letters.length,0)
  } else {
    const to=e.challenge.to
    if (to==='milion') assert.ok(seen.has('stranger'))
    assert.equal(c.nearby()?.id,to)
    const line=c.speak(to)
    assert.ok(c.choose(line.node,'keep').ok)
    assert.equal(c.choose(line.node,'share').ok,false)
    const again=new Campaign({...world,saved:c.encode()})
    assert.deepEqual(again.knock.history,c.knock.history)
    assert.equal(again.goal.id,'irene')
  }
  return e
}

test('the Milion accepts a stitched packet past all three lookouts without combat at 30 and 60 Hz',prepared,()=>{
  for (const fps of [30,60]) {
    const e=walk('to=milion&plan=decoy',fps,'lure')
    assert.equal(e.outcome,'clean')
    assert.equal(e.drops.length,2)
    assert.ok(e.drops.every(d=>d.landed && d.takenBy))
  }
})

test('the runner loses pursuit, a porter turns a hand, and a scribe can lose the letter and retry',prepared,()=>{
  assert.equal(walk('to=milion&plan=plain',30,'rush').outcome,'crowd')
  assert.equal(walk('to=well&plan=plain&build=porter',30,'rush').outcome,'guard')
  assert.equal(walk('to=well&plan=plain&build=scribe',60,'lose').outcome,'lost')
})

import test from 'node:test'
import assert from 'node:assert/strict'
import { existsSync, readFileSync } from 'node:fs'
import { gunzipSync } from 'node:zlib'
import { Campaign } from '../Engine/campaign.mjs'
import { bearing, distance, Ground } from '../Engine/ground.mjs'
import { Intervention, chase, shove } from '../Engine/intervention.mjs'
import { advance, brace, createGame, inspect, save } from '../Systems/index.mjs'
import { readTable } from '../Story/table-rehearse.mjs'
import { readAction } from '../Interface/exchange.mjs'
import { Sound } from '../Engine/sound.mjs'
import { gestureAt } from '../Engine/delivery.mjs'

const packed = new URL('../../../Work/Chronicle/District/district.json.gz',import.meta.url)
const withTown = {skip:!existsSync(packed) && 'Prepare the district to exercise real pursuit routes.'}
const roles = ['runner','porter','scribe']
const favors = ['trial','six','water','circle','pair']
const frames = [24,30,60,120,144]
const en = text => text
const pt = (_,text) => text
const near = (value,expected,d=.0001) => assert.ok(Math.abs(value-expected)<d,value + ' versus ' + expected)

function subject(build,favor,params={}) {
  const ground = {height:()=>0}
  const game = createGame(build)
  const sites = {leon:{home:{x:0,y:0,z:0}},changer:{x:10,y:1},petros:{},maria:{}}
  const challenge = {kind:'rush',favor,warning:favor==='circle'?.28:0,lead:0}
  return new Intervention({ground,sites,game,challenge,player:{},view:{},...params})
}

function input(e,take) {
  const v = e.observed()
  const guard = take==='parry' ? v.pulse : !['still','off'].includes(take)
  const right = take==='off' ? 1 : take==='cover' && e.defenses ? v.side : 0
  return {guard,right}
}

function perform(e,fps,take) {
  const dt=1/fps
  const points = []
  const clips = new Set()
  let gap=Infinity, span=0, phase
  for(let i=0;i<fps*14 && !e.outcome;i++) {
    const step = input(e,take)
    e.advance(dt,step,inspect(e.game))
    advance(e.game,dt,{moving:e.playerSpeed>.05})
    gap = Math.min(gap,distance(e.player,e.petros))
    if (phase!==e.phase) {
      phase = e.phase
      points.push({phase,time:e.elapsed})
    }
    for (const who of ['player','petros','leon']) {
      const {motion,pose} = e.motion(who)
      if (motion) {
        assert.ok(Number.isFinite(motion.elapsed))
        clips.add(motion.action)
      } else if (pose) clips.add(pose)
    }
    const v = e.observed()
    const cue = readAction(e,take==='still' ? pt:en,false,false)
    assert.ok(cue.message && cue.amount>=0 && cue.amount<=1)
    if (v.pulse) span+=dt
  }
  return {outcome:e.outcome,gap,points,span,events:e.events,clips}
}

test('the coin catch is tied to Leon’s contact, including a pause and a second rehearsal',()=>{
  const sound=new Sound()
  const effects=[]
  sound.ctx={}
  sound.buffer=()=>{}
  sound.play=(id,volume,pan)=>{ if(id==='SmallChange') effects.push({volume,pan}) }
  for(const trial of [0,1]){
    const e=subject('porter','trial')
    const c={encounter:e,view:e.view,player:e.player,hour:'day',sites:{counter:{x:4,y:4}}}
    assert.equal(e.motion('leon').pose,'hold_bowl')
    const tick=()=>{
      e.advance(.01,{guard:false,right:1},inspect(e.game))
      sound.update(c,.01,false)
    }
    for(let i=0;i<700 && e.struck!==e.leon;i++)tick()
    assert.equal(e.struck,e.leon)
    assert.equal(e.motion('leon').motion.action,'save_bowl')
    for(let i=0;i<25;i++) tick()
    sound.update(c,1,true)
    assert.equal(effects.length,trial)
    tick()
    assert.equal(effects.length,trial+1)
    for(let i=0;i<105;i++)tick()
    assert.equal(e.motion('leon').pose,'hold_bowl')
    assert.equal(effects.length,trial+1)
    assert.ok(Math.abs(effects[trial].pan)<=.72)
  }
  const clips={hold_bowl:{seconds:3.8,loop:true}}
  const long=gestureAt(clips,'hold_bowl',8.1,4)
  assert.equal(long.name,'hold_bowl')
  near(long.seconds,.5)
})

test('a late shove uses kit and real stamina, never health or a hidden duel', () => {
  for (const role of roles) {
    const game=createGame(role), {hp,stamina}=game
    const stats=inspect(game)
    assert.equal(brace(game,null).kind,'broken')
    assert.equal(brace(game,NaN).kind,'broken')
    assert.equal(game.stamina,stamina)
    const perfect=brace(game,stats.parryWindow)
    assert.equal(perfect.kind,'turned')
    const early=brace(game,stats.parryWindow+.001)
    assert.equal(early.kind,'blocked')
    assert.ok(early.cost>perfect.cost)
    assert.equal(game.stamina,stamina-perfect.cost-early.cost)
    game.stamina=4
    assert.deepEqual(brace(game,0),{kind:'broken',cost:4})
    assert.equal(game.stamina,0)
    assert.equal(game.winded,true)
    assert.equal(game.hp,hp)
    assert.ok(!game.duel)
  }
})

test('release, immediately repeat and a perfectly timed single press are distinct',()=>{
  const e=subject('runner','water')
  const stats=inspect(e.game)
  while (!e.observed().pulse) e.advance(.01,{guard:false},stats)
  e.guard(true)
  e.advance(.04,{},stats)
  e.guard(false)
  e.guard(true)
  e.advance(.22,{},stats)
  assert.equal(e.events[0].result,'blocked')
  const clean=perform(subject('runner','water'),100,'parry')
  assert.equal(clean.events.length,1)
  assert.equal(clean.events[0].result,'turned')
  assert.ok(clean.clips.has('deflect') && clean.clips.has('stagger'))
  near(clean.events[0].time,2.94)
  near(clean.span,stats.parryWindow)
  near(clean.gap,shove.spacing)
})

test('cover both lanes, miss the second, step aside, stand still or deflect at five frame rates',()=>{
  for (const role of roles) for (const favor of favors) for (const fps of frames) {
    for (const take of ['cover','one','off','still','parry']) {
      const e=subject(role,favor)
      const {outcome,gap,events,clips}=perform(e,fps,take)
      const id=[role,favor,fps,take].join('/')
      assert.equal(outcome,['cover','parry'].includes(take)?'held':'broken',id)
      assert.equal(events.filter(v=>v.target==='leon').length,outcome==='broken'?1:0,id)
      assert.ok(gap>.66,id+' '+gap)
      if (take==='cover') {
        assert.deepEqual(events.map(v=>v.result),['blocked','blocked'])
        assert.ok(clips.has(['pair','water'].includes(favor)?'sidestep_l':'sidestep_r'),id)
        assert.ok(clips.has('absorbed'))
        near(events[0].time,favor==='circle'?3.22:2.94)
        near(gap,shove.spacing)
      }
      if (take==='still') {
        assert.deepEqual(events.map(v=>v.target),['player','leon'])
        assert.ok(clips.has('unbraced'))
      }
      if (take==='off') assert.deepEqual(events.map(v=>v.target),['leon'])
    }
  }
})

function town(){
  const data=JSON.parse(gunzipSync(readFileSync(packed)))
  const field=gunzipSync(readFileSync(new URL(data.navigation.path+'.gz',packed)))
  const ground=new Ground(data.navigation,field.buffer.slice(field.byteOffset,field.byteOffset+field.byteLength))
  return {data,ground}
}

function race(options,build,favor,fps,take) {
  const c=new Campaign({...options,build})
  const {player,view,game,ground,sites}=c
  const challenge={kind:'chase',lead:favor==='trial'?.85:0,warning:0,favor}
  const e=new Intervention({ground,sites,player,view,game,challenge,routes:c.data.routes})
  c.people.push(e.maria)
  const dt=1/fps
  let closest=Infinity
  assert.equal(e.call(),false)
  for(let i=0;i<fps*12 && !e.outcome;i++) {
    const input={help:take!=='straight',ahead:take==='aim'?0:1,sprint:take!=='walk'}
    const {near:inRange}=e.observed()
    if (take==='call' && inRange && !e.pending) {
      view.a=bearing(player,e.maria)+Math.PI
      assert.equal(e.call(),false)
      view.a-=Math.PI
      assert.ok(e.call())
    }
    if(e.running){
      const running = c.movePlayer(dt,e.steer(input,dt))
      advance(game,dt,{sprinting:running,moving:c.speed>.05})
      c.stats=inspect(game)
    }
    e.advance(dt,input,c.stats)
    closest=Math.min(closest,e.gap)
    assert.ok(ground.height(e.maria.x,e.maria.y)!=null)
    assert.ok(ground.height(player.x,player.y)!=null)
  }
  assert.equal(e.events.length,1)
  assert.equal(e.events[0].type,'pursuit')
  return {closest,when:e.events[0].time-chase.ready,result:e.outcome}
}

test('the surveyed alley rewards cutting the turn, and the earlier favour saves time',withTown,()=>{
  // Isolate the moving bodies from the variable phase of the larger crowd.
  const options=town()
  options.data.residents=null
  for(const role of roles) for(const fps of frames){
    const helped=race(options,role,'pair',fps,'help')
    assert.equal(helped.result,'caught',role+' '+fps)
    assert.ok(helped.when>3.4 && helped.when<5)
    assert.ok(helped.closest>.68 && helped.closest<=chase.catch)
    const trial=race(options,role,'trial',fps,'help')
    assert.equal(trial.result,'caught')
    assert.ok(trial.when>1.8 && trial.when+1.4<helped.when)
    const call=race(options,role,'pair',fps,'call')
    assert.ok(call.when<helped.when && call.closest>chase.catch)
    assert.equal(call.result,'caught')
    for(const take of ['aim','straight','walk']) assert.equal(race(options,role,'water',fps,take).result,'lost')
  }
})

test('pedestrians give both crossings room, watch the guard and return to their own routes',withTown,()=>{
  const options=town()
  const {table}=readTable({favor:'pair'})
  const {basket}=table, {quay}=basket
  const saved={...JSON.parse(new Campaign(options).encode()),story:quay.story,game:JSON.parse(save(table.game)),
    quay:quay.serialize(),basket:basket.serialize()}
  const dt=1/30
  // Early and late crossings once overlapped at the second rush and at
  // the bend. Keep these phases even as the resident IDs change.
  for(const clock of [0,7.7,9.9,22,23.1,39.6,41.8,42.9,45.1,47.3,104.5,106.7]){
    const c=new Campaign({...options,saved:structuredClone(saved)})
    const choose=(person,id)=>assert.ok(c.choose(c.speak(person).node,id).ok)
    c.street.advance(clock,c)
    c.travel(c.goal)
    choose('changer','step')
    let gap=Infinity
    for(let frame=0;frame<30*22 && c.encounter;frame++){
      const e=c.encounter, rush=e.type==='rush'
      c.step(dt,rush ? input(e,clock===0 || clock===7.7 ? 'cover':'parry') :
        {sprint:true,help:true,ahead:1})
      for (const who of [c.player,rush?e.petros:e.maria]) for (const n of c.street.people)
        if (n.enabled) gap=Math.min(gap,distance(who,n))
      if (!c.encounter && c.table.state.phase==='held') choose('leon','chase')
    }
    assert.ok(gap>=.58,clock+' s, clearance '+gap)
    assert.equal(c.table.state.chase,'caught')
    assert.equal(c.nearby()?.id,'maria')
    for(let i=0;i<30*7;i++) c.street.advance(dt,c)
    assert.ok(c.street.people.every(n=>!n.aside))
  }
})

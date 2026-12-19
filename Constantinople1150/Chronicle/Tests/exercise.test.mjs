import test from 'node:test'
import assert from 'node:assert/strict'
import { existsSync, readFileSync } from 'node:fs'
import { gunzipSync } from 'node:zlib'
import { controls, decode, encode, Exercise, settings, takes } from '../Tools/exercise.mjs'
import { Ground } from '../Engine/ground.mjs'

const packed=new URL('../../../Work/Chronicle/District/district.json.gz',import.meta.url)
const prepared={skip:!existsSync(packed) && 'PrepareRPG builds the workshop stage.'}
const read = fields=>settings(new URLSearchParams(fields))
function town(crowd=false){
  const data=JSON.parse(gunzipSync(readFileSync(packed)))
  if (!crowd) delete data.residents
  const nav=gunzipSync(readFileSync(new URL(data.navigation.path+'.gz',packed)))
  return {data,ground:new Ground(data.navigation,nav.buffer.slice(nav.byteOffset,nav.byteOffset+nav.byteLength))}
}
const build = (world,act,take,params,assets)=>new Exercise(world,read({act,take,...params}),assets).complete()

test('links accept ten key states, bound their length and preserve ordered changes',()=>{
  const keys=[[0,0],[3,1023],[251,8],[701,0]]
  assert.deepEqual(decode(encode(keys)),keys)
  assert.deepEqual(controls(1+4+8+32+64),{guard:true,right:1,ahead:1,sprint:true,help:true,catch:false,look:0})
  for (const bad of ['0-.',null,'00-aa-.','a-0','0-0.1-0.1-1','0-zz','0-0.1e8-a','0-0.<style>','0-0.'.repeat(700)])
    assert.equal(decode(bad),null,bad)
  const bad=read({act:'__proto__',favor:'prototype',keys:'-',reaction:'Infinity',window:55,t:-30})
  assert.equal(bad.parryWindow,.35)
  assert.equal(bad.time,0)
  assert.equal(bad.take,'cover')
  assert.equal(bad.favor,'pair')
  assert.equal(bad.reaction,.17)
})

test('all ten published takes replay from key changes and rewind without drift',prepared,()=>{
  const world=town()
  for(const [act,list] of Object.entries(takes))for(const take of list){
    const a=build(world,act,take)
    const b=build(world,act,'own',{keys:a.saved})
    assert.equal(b.settings.take,'own')
    assert.equal(b.finished,a.finished)
    assert.equal(b.frames.length,a.frames.length)
    assert.deepEqual(b.marks,a.marks)
    for(const n of [2.94,0,1.6,a.duration,1.3,2.94]){
      const f=a.seek(n)
      const g=b.seek(n)
      assert.deepEqual(f.points,g.points)
      assert.deepEqual(f.v,g.v)
      assert.equal(g.stamina,b.c.game.stamina)
      assert.equal(g.gap,b.e.gap)
      assert.equal(a.e.phase,b.e.phase)
    }
  }
})

test('the same press can fail or turn as the practice window changes',prepared,()=>{
  const world=town()
  const before=build(world,'rush','turn',{lead:.25})
  const after=build(world,'rush','own',{keys:before.saved,window:.32})
  assert.equal(before.finished,'broken')
  assert.equal(after.finished,'held')
  assert.equal(before.seek(2.94).v.result,'blocked')
  assert.equal(after.seek(2.94).v.result,'turned')
  assert.equal(before.c.game.tuning.parryWindow,.16)
  assert.equal(after.c.game.tuning.parryWindow,.32)
  assert.notEqual(before.c.game,after.c.game)
})

test('a mixed-input recording restores crowd samples, root positions and time on the contact clip',prepared,()=>{
  const assets={petros:{clips:{idle:{seconds:1,loop:true},shove:{seconds:.78,contact:.34}}}}
  const a=new Exercise(town(true),read({act:'rush'}),assets)
  assert.throws(()=>a.seek(1))
  while(!a.done) a.record(a.e.defenses===0?1:a.e.observed().side===-1?3:1)
  const snapshot=()=>{
    const f=a.seek(2.94)
    return [f.samples.petros,f.points,a.c.street.people.map(n=>[n.a,n.x,n.y,n.rest])]
  }
  const first=snapshot()
  assert.equal(a.finished,'held')
  assert.equal(first[0].name,'shove')
  assert.ok(Math.abs(first[0].time-.34)<1e-8)
  a.seek(7.62)
  assert.deepEqual(snapshot(),first)
  assert.deepEqual(decode(a.saved),a.input)
})

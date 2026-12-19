import assert from 'node:assert/strict'
import test from 'node:test'
import {Group} from 'three'
import {toss} from './dish.mjs'

const clip = {release:.08, toss:['bowl_coin_06','bowl_coin_07']}
function make() {
  const bowl = new Group()
  const contents = new Group()
  bowl.add(contents)
  for (const [name,x,y,z] of [
    ['bowl_coin_05',-.014,.0018,.010], ['bowl_coin_06',.025,.00185,.01],
    ['bowl_coin_07',-.006,.0037,-.003]
  ]) {
    const coin = new Group()
    coin.name = name
    coin.position.set(x,y,z)
    coin.rotation.y = .37
    contents.add(coin)
  }
  return bowl
}
function snapshot(bowl) {
  return bowl.children[0].children.map(coin=>[...coin.position.toArray(),...coin.quaternion.toArray()])
}

test('the dish can be sought in either direction without accumulated motion',()=>{
  const bowl = make(), rest = snapshot(bowl)
  assert.equal(toss(bowl,clip,.08),0)
  assert.deepEqual(snapshot(bowl),rest)
  assert.equal(toss(bowl,clip,.17),2)
  const peak = snapshot(bowl)
  assert.deepEqual(peak[0],rest[0])
  assert.ok(peak[1][1]>.035 && peak[2][1]>.052)
  for (const t of [.297,.124,.206,.079,.299,.294,.44]) toss(bowl,clip,t)
  assert.deepEqual(snapshot(bowl),rest)
  for (let i=0; i<50; i++) toss(bowl,clip,.17)
  assert.deepEqual(snapshot(bowl),peak)
  toss(bowl,clip,0)
  assert.deepEqual(snapshot(bowl),rest)
  toss(bowl,clip,.27)
  toss(bowl,{loop:true},.17)
  assert.deepEqual(snapshot(bowl),rest)
})

test('both coins land inside the bowl and leave the shared source undisturbed',()=>{
  const source = make(), rest = snapshot(source), bowl = source.clone()
  for (let i=0; i<=460; i++) {
    const t = i*.001
    toss(bowl,clip,t)
    const now = snapshot(bowl)
    for (let j=1; j<=2; j++) {
      const [x,y,z] = now[j]
      assert.ok(Math.hypot(x,z)<.039 && y>=rest[j][1] && y<.067)
    }
    assert.deepEqual(now[0],rest[0])
  }
  assert.deepEqual(snapshot(source),rest)
  assert.deepEqual(snapshot(bowl),rest)
  assert.equal(toss(new Group(),clip,.17),0)
  assert.equal(toss(null,clip,.17),0)
})

import test from 'node:test'
import assert from 'node:assert/strict'
import { AnimationClip, BoxGeometry, Group, Mesh, MeshStandardMaterial, Scene } from 'three'
import { Library, Cast } from '../Engine/actors.mjs'
import { exchangeCast, exchangeProps, exchangeSites } from '../Engine/exchange-sites.mjs'
import { distance } from '../Engine/ground.mjs'

function asset(id) {
  const person = exchangeCast.includes(id)
  const clips = person ? {idle:{seconds:4,loop:true}, talk:{seconds:3},
    show_purse:{seconds:2,hold:1}, return_purse:{seconds:2,hold:1.2}, rub_coin:{seconds:2,hold:.85}} : {}
  return {file:id+'.glb', sha256:'abc'.repeat(20), kind:person?'actor':'prop', clips}
}

function mock(available) {
  const lib = new Library(), scene = new Scene()
  lib.assets = Object.fromEntries(available.map(id => [id,asset(id)]))
  lib.portraits.mount = () => {}
  const reads = []
  const build = path => {
    const id = path.split('/').pop().split('.')[0]
    reads.push(id)
    const root = new Group(), socket = new Group()
    socket.name = 'item'
    root.add(socket)
    const animations = Object.entries(lib.assets[id].clips).map(([key,{seconds}])=>new AnimationClip(key,seconds,[]))
    return { scene:root,animations }
  }
  lib.loader.loadAsync = async path => build(path)
  return { lib,scene,reads,build,cast:new Cast(scene,lib) }
}

test('an old library needs no optional downloads and the late cast is shared by simultaneous requests', async () => {
  for (const available of [[],['petros'],[...exchangeCast,...exchangeProps]]) {
    const {cast,scene,reads} = mock(available)
    const all = available.includes('maria')
    assert.deepEqual(await Promise.all([cast.exchange(),cast.exchange()]), [all,all])
    assert.deepEqual(reads,available)
    const visible = Object.values(cast.actors)
    assert.equal(visible.length,available.filter(id=>exchangeCast.includes(id)).length)
    for (const {object} of visible) {
      assert.ok(!object.visible)
      assert.equal(object.parent,scene)
    }
    cast.release()
    assert.equal(scene.children.length,0)
    assert.equal(await cast.exchange(),false)
  }
})

test('a request finishing after the stage closes cannot attach a rig or retain its geometry', async () => {
  const {lib,cast,scene,build} = mock(['petros'])
  let done, count=0
  const box = new BoxGeometry()
  box.addEventListener('dispose',() => count++)
  lib.loader.loadAsync = path => new Promise(resolve => {
    done = () => {
      const source = build(path)
      source.scene.add(new Mesh(box,new MeshStandardMaterial()))
      resolve(source)
    }
  })
  const ready = cast.exchange()
  cast.release()
  done()
  assert.equal(await ready,false)
  assert.equal(count,1)
  assert.equal(scene.children.length,0)
  assert.equal(lib.loaded.size,0)
})

test('retry loads only the missing asset, and each purse stays with its own handoff', async () => {
  const {lib,cast,build,reads} = mock([...exchangeCast,...exchangeProps,'coin'])
  let missing = true
  lib.loader.loadAsync = async path => {
    if (missing && path.includes('petros.glb')) throw Error('Try again')
    return build(path)
  }
  await assert.rejects(cast.exchange(), /Try again/)
  missing = false
  assert.ok(await cast.exchange())
  await lib.load('coin')
  assert.equal(reads.length,6)
  for (const [id,gesture,prop] of [['maria','show_purse','purse_heavy'],['maria','return_purse','purse_heavy'],
    ['changer','show_purse','purse_light'],['changer','rub_coin','coin']]) {
    const actor = cast.actors[id]
    actor.play(0,{speak:{node:'table.' + gesture, speaker:id, gesture, prop, text:'A question.'},take:1})
    assert.equal(actor.current,gesture)
    assert.equal(actor.equipped,prop)
    assert.equal(actor.prop.parent,actor.socket)
    assert.equal(actor.socket.children.filter(o=>o.visible).length,1)
  }
  cast.release()
})

test('late sites are staged off the original walking and interaction roster', () => {
  assert.deepEqual(exchangeSites({routes:{}},{},{}),{})
  const data = {routes:{Exchange:{Wagon:[],North:[],Houses:[]}}}
  const ground = {stop:()=>({x:-10,y:0,z:.25}),nearest:(x,y)=>({x,y,z:.25})}
  const p = exchangeSites(data,ground,{x:0,y:0})
  assert.deepEqual(Object.keys(p),exchangeCast)
  for (const s of Object.values(p)) {
    assert.ok(s.offstage && s.name.pt && s.action.en && s.place.pt && s.role.en)
    assert.equal(distance(s,s.home),0)
    assert.equal(s.z,.25)
  }
})

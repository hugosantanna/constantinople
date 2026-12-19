import assert from 'node:assert/strict'
import test from 'node:test'
import * as THREE from 'three'
import { equip, fittingIds, loadout } from './fittings.mjs'

const travel = { armor:'quilted', accessory:'sash' }
const sparring = { armor:'quilted', accessory:'wraps' }

function sample(offset=0) {
  const scene = new THREE.Group()
  const joint = new THREE.Bone()
  joint.name = 'forearm_roll_1_r'
  joint.position.y = offset
  const skinned = new THREE.SkinnedMesh()
  scene.add(joint,skinned)
  scene.updateMatrixWorld()
  skinned.bind(new THREE.Skeleton([joint]))
  return { scene, joint, skinned }
}

function fitting(id, offset) {
  const descriptor = {
    kind:'fitting', actor:id==='wraps_view' ? 'player_view' : 'player', appearance:'trial'
  }
  return { descriptor, ...sample(offset) }
}

function fixture(id='player', available=fittingIds) {
  const rig = sample()
  const loaded = new Map(available.map(key => [key, fitting(key)]))
  return { ...rig, id, object:rig.scene, actor:{appearance:'trial'}, library:{loaded} }
}

const parts = actor => actor.object.children.filter(part => part.userData.fitting)
const worn = actor => parts(actor).map(part => part.userData.fitting)

test('both cameras, default clothes and cuts for each layer', () => {
  assert.deepEqual(loadout('player',null),[])
  assert.deepEqual(loadout('player',{ armor:'linen' }),[])
  assert.deepEqual(loadout('player',{ accessory:'sash' }),['sash'])
  assert.deepEqual(loadout('player',travel),['quilted','sash_quilted'])
  assert.deepEqual(loadout('player',sparring),['quilted','wraps'])
  assert.deepEqual(loadout('player_view',sparring),['wraps_view'])
  assert.deepEqual(loadout('player_view',travel),[])
  assert.deepEqual(loadout('leon',travel),[])
})

test('change clothes under animation without rebinding the body to the current pose', () => {
  const wearer = fixture()
  const host = wearer.skinned.skeleton
  const inverse = host.boneInverses[0].clone()
  wearer.joint.position.set(.24,.1,.02)
  wearer.joint.rotation.x = .83
  wearer.object.updateMatrixWorld()
  equip(wearer,travel)
  const [vest,sash] = parts(wearer)
  assert.equal(vest.skeleton,host)
  assert.equal(sash.skeleton,host)
  assert.ok(inverse.equals(host.boneInverses[0]))
  const donor = wearer.library.loaded.get('quilted')
  assert.equal(donor.skinned.parent,donor.scene)
  assert.notEqual(vest,donor.skinned)
  assert.equal(vest.geometry,donor.skinned.geometry)
  assert.equal(vest.material,donor.skinned.material)
  equip(wearer,sparring)
  assert.equal(sash.parent,null)
  assert.deepEqual(worn(wearer),['quilted','wraps'])
  equip(wearer,{})
  assert.equal(vest.parent,null)
  for (let i=0; i<20; i++) equip(wearer,travel)
  assert.equal(parts(wearer).length,2)
  assert.equal(parts(wearer)[0],vest)
  assert.equal(parts(wearer)[1],sash)
  const camera = fixture('player_view')
  assert.deepEqual(equip(camera,sparring),['wraps_view'])
  assert.equal(parts(camera)[0].castShadow,false)
})

test('old or partial libraries leave unsupported layers off', () => {
  assert.deepEqual(equip(fixture('player',[]),travel),[])
  const partial = fixture('player',['sash_quilted'])
  assert.deepEqual(equip(partial,travel),[])
  partial.library.loaded.set('quilted', fitting('quilted'))
  assert.deepEqual(equip(partial,travel),['quilted','sash_quilted'])
})

test('reject an incompatible donor before replacing existing clothes', () => {
  const wearer = fixture()
  equip(wearer,travel)
  wearer.library.loaded.set('wraps',fitting('wraps',.14))
  assert.throws(() => equip(wearer,sparring),/skeleton/)
  assert.deepEqual(worn(wearer),['quilted','sash_quilted'])
  wearer.library.loaded.get('wraps').descriptor.appearance = 'old'
  assert.throws(() => equip(wearer,sparring),/together/)
  assert.deepEqual(worn(wearer),['quilted','sash_quilted'])
})

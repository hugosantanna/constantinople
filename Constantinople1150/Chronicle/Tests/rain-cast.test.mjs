import { test } from 'node:test'
import assert from 'node:assert/strict'
import * as THREE from 'three'
import { WeatherClock, weatherProfile } from '../Engine/weather.mjs'
import { castExposure, RainCast } from '../Engine/rain-cast.mjs'
import { PortraitLight } from '../Engine/portrait-light.mjs'
import { rainPortrait } from '../Engine/rain-cast-light.mjs'

const roofs = {
  pitch:.2, grid:{x:0,y:0},
  sample(x,y,cell) {
    return Object.assign(cell, {top:x<0?6:0, cover:x<0?1:0})
  }
}

function weather(name) {
  const clock = new WeatherClock()
  clock.set(weatherProfile(name))
  return { clock, roofs }
}

function body(id, x = 1) {
  const object = new THREE.Group()
  object.position.x = x
  return {id,object,actor:{height:1.72}}
}

function cloth(rig, name, descriptor, shoulder) {
  const geo = new THREE.BufferGeometry()
  geo.setAttribute('_sky',new THREE.Uint8BufferAttribute([128,128,255,250],4,true))
  const mesh = new THREE.SkinnedMesh(geo, new THREE.MeshStandardMaterial({name}))
  const scene = new THREE.Group()
  if (Number.isFinite(shoulder)) {
    const arm = new THREE.Bone()
    arm.name = 'upperarm_l'
    arm.position.y = shoulder
    scene.add(arm)
  }
  scene.add(mesh)
  rig.mount({scene,descriptor})
  return mesh
}

function program(material) {
  const shader = {...THREE.ShaderLib.standard, uniforms:{}}
  material.onBeforeCompile(shader)
  return shader
}

test('shoulder sampling distinguishes a roof, a raised floor, a partial eave and a missing cell', () => {
  assert.equal(castExposure(roofs,1,0,0,1.7),1)
  assert.equal(castExposure(roofs,-1,0,0,1.7),0)
  assert.equal(castExposure(roofs,-1,0,6,1.7),1)
  assert.equal(castExposure(roofs,.1,0,0,1.7),7/8)
  assert.ok(castExposure(roofs,.07,0,0,1.7,1)<.5)
  assert.equal(castExposure({...roofs,sample:()=>null},-1,0,0,1.7),1)
  let previous = 0
  for (let i=-225;i<=225;i++) {
    const current = castExposure(roofs,i/1000,.037,0,1.7)
    assert.ok(current>=previous && current-previous<.006)
    previous = current
  }
})

test('fresh sheen stops at the door, absorbed water and splashed hems drain by elapsed seconds', () => {
  const cast = new RainCast(), rain = weather('downpour')
  const actors = {leon:body('leon'), anna:body('anna',-1)}
  cast.update(actors,rain)
  const amount = id => cast.slot(id).water.value.toArray()
  assert.deepEqual(amount('leon'),[1,.95,.98,.8])
  assert.deepEqual(amount('anna'),[0,0,0,.8])
  actors.leon.object.position.x = -.41
  rain.clock.advance(.5)
  cast.update(actors,rain)
  assert.deepEqual(amount('leon'),[Math.exp(-.5/19),0,.98*Math.exp(-.5/13),.8])
  const stop = amount('leon')
  rain.clock.paused = true
  rain.clock.advance(2)
  cast.update(actors,rain)
  assert.deepEqual(amount('leon'),stop)
  rain.clock.paused = false
  for (let i=0;i<19;i++) {
    rain.clock.advance(.5)
    cast.update(actors,rain)
  }
  const [cloth,film,hem] = amount('leon')
  assert.equal(film,0)
  assert.ok(Math.abs(cloth-Math.exp(-10/19))<1e-10)
  assert.ok(Math.abs(hem-.98*Math.exp(-10/13))<1e-10)
  rain.clock.set(weatherProfile('clear'))
  cast.update(actors,rain)
  assert.deepEqual(amount('leon'),[0,0,0,0])
})

test('a pinned comparison, a preset jump and a teleport cannot leak water across takes', () => {
  const rig = new RainCast(), live = weather('rain')
  const actors = {player:body('player',-1)}
  const player = {x:1,y:0,z:0}
  actors.player.object.visible = false
  rig.update(actors,live,player)
  const amount = () => rig.slot('player').water.value.toArray()
  const initial = amount()
  assert.ok(initial[0]>.5 && initial[1]===.52)
  player.x = -.43
  live.clock.advance(.25)
  rig.update(actors,live,player)
  const entering = amount()
  assert.ok(entering[0]>0 && entering[0]<initial[0])
  assert.equal(entering[1],0)
  rig.update(actors,weather('after'),player)
  assert.deepEqual(amount(),[0,0,0,.17])
  rig.update(actors,weather('clear'),player)
  assert.deepEqual(amount(),[0,0,0,0])
  rig.update(actors,live,player)
  assert.deepEqual(amount(),entering)
  player.x = 20
  live.clock.advance(.01)
  rig.update(actors,live,player)
  assert.deepEqual(amount(),initial)
  live.clock.set(weatherProfile('after'))
  rig.update(actors,live,player)
  assert.deepEqual(amount(),[.54*Math.sqrt(.84),0,.84,.17])
})

test('the passing storm sheds moisture gently and a paused seek resets the droplet phase', () => {
  const rig = new RainCast(), rain = weather('passing')
  const actors = {leon:body('leon')}
  rain.clock.set(weatherProfile('passing',{phase:84}))
  rig.update(actors,rain)
  const amount = () => rig.slot('leon').water.value.toArray()
  const peak = amount(), phase = rig.cycle.value
  assert.deepEqual(peak,[1,.95,.98,.8])
  for (let i=0;i<155;i++) {
    rain.clock.advance(1)
    rig.update(actors,rain)
  }
  const [cloth,film,hem] = amount()
  assert.equal(film,0)
  assert.ok(cloth>0 && cloth<.01 && hem<.01)
  rain.clock.advance(1)
  rig.update(actors,rain)
  assert.deepEqual(amount(),[0,0,0,0])
  rain.clock.paused = true
  rain.clock.set(weatherProfile('passing',{phase:84}))
  rig.update(actors,rain)
  assert.deepEqual(amount(),peak)
  assert.equal(rig.cycle.value,phase)
})

test('opt-in recompiles each affected class once, leaving dry, eye, metal, mouths and props untouched', () => {
  const rig = new PortraitLight()
  const descriptor = {kind:'actor',file:'leon.glb'}
  const types = {Portrait0:'skin', Lock:'hair', Homespun:'linen', MadderWool:'wool',
    WovenBands:'trim', Brocade:'trim', Cobbler:'leather', TravelLinen:'padded', TravelLeather:'leather',
    Iris:null, CopperThin:null, Mouth:null}
  const materials = Object.keys(types).map(name=>cloth(rig,name,descriptor).material)
  const old = materials.map(m=>[m.customProgramCacheKey(),m.version,program(m)])
  const actors = {leon:body('leon')}
  rig.weather(actors,weather('overcast'))
  rig.weather(actors,{...weather('rain'),roofs:null})
  assert.equal(rig.outdoors.enabled,false)
  const rain = weather('rain')
  rig.weather(actors,rain)
  rig.weather(actors,rain)
  for (let i=0;i<materials.length;i++) {
    const m = materials[i], kind = types[m.name]
    const [key,version,before] = old[i]
    assert.equal(before.uniforms.garmentWater,undefined)
    const after = program(m)
    assert.equal(m.version,version+Number(!!kind))
    assert.equal(m.customProgramCacheKey(),key+(kind?'-wet-'+kind:''))
    assert.equal(after.uniforms.garmentWater,kind?rig.outdoors.slot('leon').water:undefined)
    assert.equal(after.uniforms.garmentCycle,kind==='skin'?rig.outdoors.cycle:undefined)
    assert.equal(after.fragmentShader.includes('garmentWater'),!!kind)
    assert.equal(after.vertexShader.includes('vGarment'),!!kind)
    assert.equal(after.vertexShader.match(/attribute /g)?.length,before.vertexShader.match(/attribute /g)?.length)
    assert.equal(after.fragmentShader.match(/sampler/g)?.length,before.fragmentShader.match(/sampler/g)?.length)
    assert.ok(!after.fragmentShader.includes('undefined'))
  }
  const prop = cloth(rig,'Homespun',{kind:'prop',file:'purse.glb'}).material
  assert.equal(program(prop).uniforms.garmentWater,undefined)
  assert.throws(()=>rainPortrait({vertexShader:'',fragmentShader:''},{},false),/anchors/)
})

test('first-person sleeves and fittings use the world coordinates of the same wrists', () => {
  for (const reverse of [false,true]) {
    const rig = new PortraitLight()
    const group = [
      [{kind:'actor',file:'player.glb'},1.36,'Homespun'],
      [{kind:'view',file:'player_view.glb'},-.16,'Homespun'],
      [{kind:'fitting',actor:'player'},1.36,'TravelLinen'],
      [{kind:'fitting',actor:'player_view'},-.16,'TravelLinen']
    ]
    const hands = (reverse?group.reverse():group).map(([d,y,label])=>[cloth(rig,label,d,y),y])
    rig.weather({player:body('player')},weather('downpour'))
    for (const [mesh,y] of hands) {
      const {uniforms:u} = program(mesh.material)
      assert.equal(u.garmentWater,rig.outdoors.slot('player').water)
      assert.ok(Math.abs(u.garmentLift.value+y-1.36)<1e-10)
    }
  }
})

test('borrowed street performers keep separate wet uniforms and share the original texture', () => {
  const rig = new PortraitLight()
  const actor = body('leon'), hired = body('leon',-1)
  const mesh = cloth(rig,'Homespun',{kind:'actor',file:'leon.glb'})
  mesh.material.map = new THREE.Texture()
  actor.object.add(mesh)
  const copy = new THREE.Mesh(mesh.geometry,mesh.material)
  hired.object.add(copy)
  const actors = {leon:actor, lookout:hired}
  const rain = weather('downpour')
  rig.weather(actors,rain)
  const material = copy.material
  assert.notEqual(material,mesh.material)
  assert.equal(material.map,mesh.material.map)
  assert.equal(material.customProgramCacheKey(),mesh.material.customProgramCacheKey())
  assert.equal(program(material).uniforms.garmentWater.value.y,0)
  assert.equal(program(mesh.material).uniforms.garmentWater.value.y,.95)
  rig.weather(actors,rain)
  assert.equal(copy.material,material)
  let disposed = 0
  material.addEventListener('dispose',()=>disposed++)
  mesh.material.dispose()
  assert.equal(disposed,1)
})

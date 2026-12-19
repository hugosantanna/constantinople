import { test } from 'node:test'
import assert from 'node:assert/strict'
import * as THREE from 'three'
import { portraitReturn, shadeReturn } from '../Engine/portrait-return.mjs'
import { PortraitLight } from '../Engine/portrait-light.mjs'
import { illuminationFor } from '../Engine/surfaces.mjs'
import { WeatherClock, weatherProfile } from '../Engine/weather.mjs'

function district() {
  const maps = { grid:new THREE.Vector4(10,11,12,13), sky:new THREE.DataTexture() }
  const rig = illuminationFor()
  rig.volume.value = new THREE.Data3DTexture()
  return [maps,rig]
}

function outfit(cast, name, sky = true) {
  const geometry = new THREE.BufferGeometry()
  if (sky) geometry.setAttribute('_sky',new THREE.Uint8BufferAttribute([128,128,255,241],4,true))
  const material = new THREE.MeshStandardMaterial({name})
  const body = new THREE.SkinnedMesh(geometry,material)
  const scene = new THREE.Group()
  scene.add(body)
  cast.mount({scene,descriptor:{kind:'actor',file:'leon.glb'}})
  return material
}

function shader(material) {
  const program = {...THREE.ShaderLib.standard,uniforms:{}}
  material.onBeforeCompile(program)
  return program
}

test('district illumination borrows both images and all live vectors without taking ownership', () => {
  const [maps,rig] = district()
  const u = portraitReturn(maps,rig)
  assert.equal(u.portraitGrid.value,maps.grid)
  assert.equal(u.portraitSky.value,maps.sky)
  assert.equal(u.portraitRooms,rig.volume)
  assert.equal(u.portraitPower.value,rig.circuits)
  assert.equal(u.portraitSun.value,rig.sun)
  assert.equal(u.portraitAir.value,rig.air)
  assert.equal(u.portraitDamp.value,0)
  assert.equal(u.portraitGain.value,1)
  rig.air.x = .42
  rig.volume.value = new THREE.Data3DTexture()
  assert.equal(u.portraitAir.value.x,.42)
  assert.equal(u.portraitRooms.value,rig.volume.value)
  assert.equal(portraitReturn(maps,illuminationFor()),null)
  assert.equal(portraitReturn({},rig),null)
  assert.equal(portraitReturn(maps,{}),null)
})

test('classic, context-free and legacy casts preserve the shader and key', () => {
  const [maps,rig] = district()
  const old = new PortraitLight(), classic = new PortraitLight(), stage = new PortraitLight()
  classic.bindDistrict(maps,rig,new URLSearchParams('portraitLight=classic'))
  stage.bindDistrict(maps,rig)
  for (const name of ['Portrait1','Lock','Homespun','Iris','Brocade']) {
    for (const [cast,hasSky] of [[classic,true],[stage,false]]) {
      const a = outfit(old,name,hasSky), b = outfit(cast,name,hasSky)
      assert.equal(a.customProgramCacheKey(), b.customProgramCacheKey())
      assert.equal(shader(a).fragmentShader,shader(b).fragmentShader)
      assert.equal(shader(a).vertexShader,shader(b).vertexShader)
      assert.equal(shader(b).uniforms.portraitGain,undefined)
    }
  }
})

test('a stage may bind after mounting. Each material receives one pass and no new vertex inputs', () => {
  const cast = new PortraitLight()
  const original = THREE.ShaderChunk.lights_fragment_begin
  const materials = ['Portrait1','Lock','Iris','Homespun','WovenBands','TravelLeather'].map(name=>outfit(cast,name))
  const baseline = materials.map(m=>[m.customProgramCacheKey(),shader(m)])
  cast.bindDistrict(...district())
  for (const [i,m] of materials.entries()) {
    const [key,reference] = baseline[i]
    const {fragmentShader:fs,vertexShader:vs,uniforms:u} = shader(m)
    assert.equal(m.customProgramCacheKey(),key+'-district')
    assert.equal(vs,reference.vertexShader)
    assert.equal(u.portraitGain,cast.returnLight.portraitGain)
    assert.equal(fs.split('uniform float portraitGain;').length,2)
    assert.equal(fs.split('portraitNearSpill +=').length,2)
    assert.equal(fs.split('texture(portraitRooms,').length,2)
    assert.equal(fs.split('texture2D(portraitSky,').length,2)
    assert.equal(fs.includes('mix(field,normalize(vCrown.xyz)'),m.name==='Lock')
    assert.doesNotMatch(fs,/CROWN_FIELD|GLOSS_SHARE|DIFFUSE_SHARE|undefined/)
    assert.match(fs,/portraitAir.x\*portraitFinish.x\*portraitGain/)
  }
  assert.equal(THREE.ShaderChunk.lights_fragment_begin,original)
  assert.throws(()=>shadeReturn({fragmentShader:''},'skin',{}),/Recheck/)
})

test('a damp street can light a dry face under cover, and resets without another material compile', () => {
  const cast = new PortraitLight()
  cast.bindDistrict(...district())
  const m = outfit(cast,'Portrait1')
  const object = new THREE.Group()
  const actors = {leon:{id:'leon',actor:{height:1.7},object}}
  const clock = new WeatherClock()
  const roofs = {grid:{x:0,y:0},pitch:.2,sample:()=>({top:5,cover:1})}
  clock.set(weatherProfile('rain'))
  cast.weather(actors,{clock,roofs})
  const after = m.version
  const u = shader(m).uniforms
  assert.equal(u.portraitDamp.value,.72)
  assert.deepEqual(u.garmentWater.value.toArray().slice(0,3),[0,0,0])
  assert.match(m.customProgramCacheKey(),/-wet-skin-district$/)
  clock.set(weatherProfile('clear'))
  cast.weather(actors,{clock,roofs})
  assert.equal(u.portraitDamp.value,0)
  assert.equal(m.version,after)
})

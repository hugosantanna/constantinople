import { test } from 'node:test'
import assert from 'node:assert/strict'
import { existsSync, readFileSync } from 'node:fs'
import { gunzipSync } from 'node:zlib'
import * as THREE from 'three'
import { unpack } from '../Engine/assets.mjs'
import { lampBatches, lampCoating, markOil, orderVessel } from '../Engine/lamp-glass.mjs'
import { surfaceMaterials } from '../Engine/surfaces.mjs'

function rig() {
  const surfaces = [
    {name:'Fit_SodaGlass', flags:4, alpha:.312},
    {name:'Fit_Flame', flags:0, alpha:1},
    {name:'Jet', flags:4, alpha:.427},
    {name:'Naos_LampGlass', flags:4, alpha:.37}
  ]
  const models = {
    Glazing_Lamp_GlassSingle:{materials:[0], casts:false},
    Fit_Lamp_GlassSingle:{materials:[1], casts:true},
    Glazing_Lamp_SilverDish:{materials:[0,1], casts:false},
    Glazing_Polykandelon_Disc:{materials:[0], casts:true},
    Glazing_Polykandelon_Cross:{materials:[2], casts:false},
    Naos_Glass:{materials:[3], casts:false},
    WaterInFont:{materials:[2], casts:false},
    TriCandle:{materials:[1], casts:true}
  }
  const palette = new THREE.DataTexture(new Float32Array(48), 3, 4, THREE.RGBAFormat, THREE.FloatType)
  return {models,surfaces,palette}
}

test('only clearly identified thin glass gets a transparent pass', () => {
  const maps = rig(), { models:m } = maps
  const {glass,fixtures} = lampBatches(maps)
  assert.deepEqual([...glass], [m.Glazing_Lamp_GlassSingle,m.Naos_Glass])
  assert.deepEqual([...fixtures], [m.Fit_Lamp_GlassSingle])
  assert.equal(lampBatches(maps,'classic').glass.size, 0)
  maps.surfaces[0].alpha = 1
  assert.equal(lampBatches(maps).fixtures.size, 0)
  assert.equal(lampBatches(maps).glass.size, 1)
  maps.surfaces[3].flags = 5
  assert.equal(lampBatches(maps).glass.size, 0)
  assert.equal(lampBatches({surfaces:[]}).glass.size, 0)
})

test('the optional coating handles previous packs and validates its linear mask', async () => {
  const loader = async path => ({arrayBuffer: () => new ArrayBuffer(path === 'good' ? 256*256*4 : 8)})
  const settings = {version:1,path:'good'}
  assert.equal(await lampCoating(null,loader),null)
  assert.equal(await lampCoating(settings,loader,'classic'),null)
  await assert.rejects(lampCoating({...settings,version:9},loader), /Rebuild/)
  await assert.rejects(lampCoating({...settings,path:'bad'},loader), /Damaged/)
  const map = await lampCoating(settings,loader)
  assert.equal(map.wrapS,THREE.RepeatWrapping)
  assert.equal(map.wrapT,THREE.ClampToEdgeWrapping)
  assert.equal(map.minFilter,THREE.LinearMipmapLinearFilter)
  assert.equal(map.colorSpace,THREE.NoColorSpace)
  assert.equal(map.generateMipmaps,true)
  map.dispose()
})

test('the vessel tests scene depth and leaves opaque focus and shadow passes alone', () => {
  for (const coating of [null,new THREE.Texture()]) for (const relief of [null, true]) {
    const maps = {...rig(),coating,relief}
    const {lit,glass,depth,needsDepth} = surfaceMaterials(maps)
    assert.equal(lit.transparent,false)
    assert.equal(glass.transparent,true)
    assert.equal(glass.depthWrite,false)
    assert.equal(glass.depthTest,true)
    assert.equal(glass.side,THREE.FrontSide)
    assert.equal(needsDepth(maps.models.WaterInFont),true)
    assert.equal(needsDepth(maps.models.Fit_Lamp_GlassSingle),true)
    assert.notEqual(lit.customProgramCacheKey(),glass.customProgramCacheKey())
    for (const mat of [lit,glass,depth]) {
      const shader = {...THREE.ShaderLib[mat === depth ? 'depth' : 'standard'], uniforms:{}}
      mat.onBeforeCompile(shader)
      const active = Boolean(coating) && mat === glass
      assert.equal('cityCoating' in shader.uniforms,active)
      assert.equal(shader.fragmentShader.includes('texture(cityCoating'),active)
      assert.equal('CITY_GLASS' in mat.defines,mat === glass)
      assert.equal(shader.fragmentShader.includes('float grazing ='),mat === glass)
      assert.equal(shader.fragmentShader.includes('surfaceClass == 24'),true)
      assert.equal(shader.vertexShader.match(/attribute float \w+;/g).length,3)
      mat.dispose()
    }
  }
})

test('a bad oil UV or an occupied slot leaves the original geometry alone', () => {
  const g = new THREE.BufferGeometry()
  g.setAttribute('aSurface',new THREE.Uint16BufferAttribute([1,1,2],1))
  g.setAttribute('uv',new THREE.Float32BufferAttribute([.06,.5,.5,.2,0,0],2))
  markOil(g,1)
  assert.equal(g.getAttribute('aLined'),undefined)
  g.attributes.uv.setX(1,.63)
  markOil(g,1)
  assert.deepEqual([...g.attributes.aLined.array],[24,24,0])
  markOil(g,2)
  assert.deepEqual([...g.attributes.aLined.array],[24,24,0])
})

test('the oil points at its own wick while other materials and the flame keep their colours', () => {
  const g = new THREE.BufferGeometry()
  g.setAttribute('aSurface',new THREE.Uint16BufferAttribute([1,1,1,1,1,2],1))
  g.setAttribute('position',new THREE.Float32BufferAttribute([
    0,0,0, .18,0,0, .01,-.01,0, .17,-.01,0, .01,-.05,0, 0,0,0
  ],3))
  g.setAttribute('uv',new THREE.Float32BufferAttribute([
    .1,1, .1,1, .8,.14, .8,.14, .8,.45, .8,.14
  ],2))
  const rgb = new THREE.Uint8BufferAttribute(new Uint8Array(18).fill(213),3,true)
  g.setAttribute('color',rgb)
  markOil(g,1)
  for (const i of [0,1,5]) assert.equal(rgb.array[i*3],213)
  const offset = i => new THREE.Vector3().fromBufferAttribute(rgb,i).subScalar(.5).multiplyScalar(.128)
  assert.ok(offset(2).distanceTo(new THREE.Vector3(-.01,.02,0)) < .0005)
  assert.ok(offset(3).distanceTo(new THREE.Vector3(.01,.02,0)) < .0005)
  assert.equal(rgb.getX(4),0)
})

test('draw the inner lip before the shell in one unchanged index buffer', () => {
  const g = new THREE.BufferGeometry()
  g.setAttribute('uv',new THREE.Float32BufferAttribute([0,0, 1,0, 1,.1, 1,1],2))
  g.setIndex([0,3,1, 0,1,2, 0,3,2])
  const original = g.index
  orderVessel(g)
  assert.equal(g.index,original)
  assert.deepEqual([...original.array],[0,1,2, 0,3,1, 0,3,2])
  assert.equal(g.groups.length,0)
  g.setIndex([0,3,1, 0,1,2, 0,1,3])
  orderVessel(g)
  assert.deepEqual([...g.index.array],[0,3,1, 0,1,2, 0,1,3], 'unknown layout')
})

const home = new URL('../../../Work/Chronicle/District/', import.meta.url)
const load = name => gunzipSync(readFileSync(new URL(name+'.gz',home)))
test('the prepared projection preserves all oil UVs in both levels', {
  skip: !existsSync(new URL('district.json.gz',home)) && 'Prepare the Chronicle district first'
}, async t => {
  const data = JSON.parse(load('district.json'))
  const { glass, fixtures, flame } = lampBatches(data)
  if (!fixtures.size) return t.skip('This scene has no separate vessel batches')
  assert.ok(glass.size >= fixtures.size)
  for (const model of fixtures) for (const level of model.levels) {
    const b = load('models/'+level.id+'.bin')
    const g = await unpack(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),model,level)
    markOil(g,flame)
    const {aSurface,aLined,uv} = g.attributes
    assert.ok(aLined,'unrecognized UV layout in '+level.id)
    let water = 0, wick = 0
    for (let i=0; i<aSurface.count; i++) {
      const lit = aSurface.getX(i) === flame
      assert.equal(aLined.getX(i),lit ? 24 : 0)
      if (lit && uv.getX(i)>.5) water++
      else if (lit) wick++
    }
    assert.ok(water)
    if (level === model.levels[0]) assert.ok(wick,'missing wick in '+level.id)
    g.dispose()
  }
})

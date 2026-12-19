import { test } from 'node:test'
import assert from 'node:assert/strict'
import * as THREE from 'three'
import { PortraitLight, portraitKind, shadePortrait } from '../Engine/portrait-light.mjs'

test('portrait links round trip, reject malformed ranges and leave the current look intact', () => {
  const rig = new PortraitLight()
  const primary = rig.settings
  const controls = rig.finish.value
  assert.ok(rig.tune({ amount: .8, cloth: .54, scatter: .887, relief: 1.3, shade: .714 }))
  const url = new URLSearchParams('frame=bust')
  rig.record(url)
  const second = new PortraitLight()
  assert.ok(second.read(url))
  assert.equal(url.get('frame'), 'bust')
  assert.deepEqual(second.settings, rig.settings)
  const chosen = second.settings
  for (const bad of ['-.01,1,1,1,1','0,1,1,1','1,1,,0,1','1,1e0,1,0,1','1,1,1,0,1.01','1,2.01,1,0,0']) {
    assert.equal(second.read(new URLSearchParams({ portrait: bad })), false)
    assert.deepEqual(second.settings, chosen)
  }
  for (const bad of [null, 'a', [], { shade: NaN }, { cloth: 1, amount: Infinity }, { slot:1 }]) {
    assert.equal(second.tune(bad), false)
    assert.deepEqual(second.settings, chosen)
  }
  second.read(new URLSearchParams('complexion=original'))
  assert.deepEqual(second.settings, { ...chosen, amount: 0 })
  rig.reset()
  assert.deepEqual(rig.settings, primary)
  assert.equal(rig.finish.value, controls, 'live shader still shares the same vector')
})

test('the pinned shader supports the old cast, a bare cast and the district charts', () => {
  const base = THREE.ShaderLib.standard
  const rig = new PortraitLight()
  const head = new THREE.Vector4(0,1.5,.12,1)
  rig.charts = { value: {} }
  for (const label of ['Portrait3','Iris','Homespun','Brocade','Lock','CopperThin']) {
    for (const baked of [false,true]) for (const charts of [false,true]) {
      const kind = portraitKind(label)
      const detailed = kind === 'skin' && charts
      const shader = { ...base, uniforms: {} }
      shadePortrait(shader, kind, rig, head, .03, detailed, baked)
      assert.equal(shader.uniforms.portraitFinish, rig.finish)
      assert.equal(shader.uniforms.performerCharts, detailed ? rig.charts : undefined)
      assert.equal(shader.fragmentShader.includes('sampler2DArray performerCharts'), detailed)
      assert.equal(shader.vertexShader.includes('attribute vec4 _sky;'), baked)
      assert.equal(shader.fragmentShader.includes('getIBLIrradiance( skyNormal )'), baked)
      assert.equal(shader.fragmentShader.includes('facingSkin'), kind === 'skin')
      assert.equal(shader.fragmentShader.includes('float shadeTop'), kind === 'eye')
      const optics = kind === 'eye' || kind === 'hair'
      assert.equal(shader.uniforms.portraitOptics, optics ? rig.optics : undefined)
      assert.equal(shader.fragmentShader.includes('float annulus'), kind === 'eye')
      assert.equal(shader.fragmentShader.includes('vec3 glint'), kind === 'hair')
      assert.equal(shader.vertexShader.includes('vec4 vCrown'), kind === 'hair')
      if (kind === 'hair') {
        assert.equal(shader.uniforms.restHead.value, head)
        assert.match(shader.vertexShader, /skinMatrix \* vec4\(field,0\.\)/)
        assert.match(shader.fragmentShader, /back\*portraitOptics\*portraitFinish.x/)
        assert.ok(shader.fragmentShader.includes('#ifdef USE_TANGENT'))
      }
      if (kind === 'eye') assert.match(shader.fragmentShader, /iris\*annulus/)
      assert.ok(!shader.fragmentShader.includes('undefined'))
    }
  }
})

test('rest markers and material variants stay bound across a moving rig and a second renderer', () => {
  const rig = new PortraitLight()
  const scene = new THREE.Group()
  for (const [name,x] of [['eyes',0],['globe_l',.031]]) {
    const marker = new THREE.Bone()
    marker.name = name
    marker.position.set(x,1.61,.105)
    scene.add(marker)
  }
  const surface = new THREE.MeshStandardMaterial({ normalMap:new THREE.Texture() })
  surface.name = 'Portrait5'
  const geo = new THREE.BufferGeometry()
  geo.setAttribute('_sky',new THREE.Uint8BufferAttribute([128,128,255,250],4,true))
  scene.add(new THREE.SkinnedMesh(geo,surface))
  rig.mount({ scene, descriptor:{ kind:'actor', height:1.731 } })
  const old = surface.customProgramCacheKey()
  scene.position.set(-70, 3, 15)
  const shader = { ...THREE.ShaderLib.standard, uniforms:{} }
  rig.charts = { value: {} }
  surface.onBeforeCompile(shader)
  assert.ok(rig.baked)
  assert.notEqual(surface.customProgramCacheKey(), old)
  assert.deepEqual(shader.uniforms.restHead.value.toArray(), [0,1.61,.105,1])
  assert.equal(shader.uniforms.eyeSpacing.value, .031)
  assert.equal(shader.uniforms.performerCharts, rig.charts)
})

test('the sparse beard treatment stays on the short stubble asset', () => {
  const rig = new PortraitLight()
  for (const [file, expected] of [['leon.glb',1], ['stranger.glb',0], ['player.glb',0], [undefined,0]]) {
    const scene = new THREE.Group()
    const lock = new THREE.MeshStandardMaterial()
    lock.name = 'Lock'
    scene.add(new THREE.SkinnedMesh(new THREE.BufferGeometry(), lock))
    rig.mount({scene, descriptor:{kind:'actor', file}})
    const shader = {...THREE.ShaderLib.standard, uniforms:{}}
    lock.onBeforeCompile(shader)
    assert.equal(shader.uniforms.shortWhiskers.value, expected)
    assert.equal(shader.uniforms.portraitOptics, rig.optics)
    assert.ok(shader.fragmentShader.includes('fwidth(nonPerturbedNormal)'))
  }
})

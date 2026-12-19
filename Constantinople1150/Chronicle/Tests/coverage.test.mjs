import { test } from 'node:test'
import assert from 'node:assert/strict'
import * as THREE from 'three'
import { samplePigment } from '../Engine/coverage.mjs'
import { surfaceMaterials } from '../Engine/surfaces.mjs'
import { PortraitLight, shadePortrait } from '../Engine/portrait-light.mjs'
import { surfacePass } from '../Engine/crowd-material.mjs'

const shader = (kind = 'standard') => ({ ...THREE.ShaderLib[kind], uniforms:{} })
const qualifiers = (source, name) =>
  source.match(new RegExp('centroid varying vec4 ' + name + ';','g'))?.length || 0

function assertCentred(shader, name, expected = 1) {
  for (const part of ['vertexShader','fragmentShader']) {
    assert.equal(qualifiers(shader[part],name), expected, part+' '+name)
  }
}

test('MSAA samples only change the colour qualifier, never global Three shader chunks', () => {
  const s = shader()
  samplePigment(s)
  samplePigment(s)
  assertCentred(s,'vColor')
  for (const stage of ['vertex','fragment']) {
    const name = 'color_pars_'+stage, source = stage+'Shader'
    const chunk = THREE.ShaderChunk[name]
    assert.ok(chunk.includes('varying vec4 vColor;'))
    assert.ok(!chunk.includes('centroid'))
    assert.equal(s[source].replace('centroid ',''), THREE.ShaderLib.standard[source]
      .replace('#include <'+name+'>',chunk))
  }
  assert.deepEqual(s.uniforms,{})
})

test('district and resident pigments stay covered across profiles, glass and shadow passes are untouched', () => {
  for (const fine of [false,true]) {
    const palette = new THREE.DataTexture(new Float32Array(12),3,1,THREE.RGBAFormat,THREE.FloatType)
    const {lit,glass,depth} = surfaceMaterials({ palette, surfaces:[{name:'Jet'}], relief:fine })
    for (const m of [lit,glass,depth]) {
      const s = shader(m === depth ? 'depth' : 'standard')
      m.onBeforeCompile(s)
      assertCentred(s,'vColor',m === lit ? 1 : 0)
      if (m === glass) assert.ok(s.fragmentShader.includes('#include <color_pars_fragment>'))
      if (m === lit) {
        surfacePass(s,fine ? new THREE.Texture() : null,fine)
        assertCentred(s,'vColor')
        assertCentred(s,'vChart')
        assert.ok(s.fragmentShader.includes('flat in vec2 vTailor;'))
      }
    }
  }
})

test('cast skinned pigments use the same interpolation with and without the complexion charts', () => {
  for (const kind of ['skin','hair','cloth','trim','eye',null]) {
    const s = shader()
    shadePortrait(s, kind, {}, new THREE.Vector4(), .032, kind === 'skin', true)
    assertCentred(s,'vColor')
    assert.ok(s.fragmentShader.includes('#include <color_fragment>'))
    assert.ok(s.vertexShader.includes('#include <skinning_vertex>'))
  }
})

test('a carried ash staff gets covered pigment without replacing authored prop shaders', () => {
  const rig = new PortraitLight(), scene = new THREE.Group()
  const ash = new THREE.MeshStandardMaterial({vertexColors:true})
  const custom = ash.clone(), clear = ash.clone(), plain = new THREE.MeshStandardMaterial()
  const authored = () => {}
  clear.transparent = true
  custom.onBeforeCompile = authored
  for (const m of [ash,custom,clear,plain]) scene.add(new THREE.Mesh(new THREE.BufferGeometry(),m))
  rig.mount({scene, descriptor:{kind:'weapon'}})
  const s = shader()
  ash.onBeforeCompile(s)
  assertCentred(s,'vColor')
  assert.equal(custom.onBeforeCompile,authored)
  assert.equal(clear.onBeforeCompile,THREE.Material.prototype.onBeforeCompile)
  assert.equal(plain.onBeforeCompile,THREE.Material.prototype.onBeforeCompile)
})

import { test } from 'node:test'
import assert from 'node:assert/strict'
import * as THREE from 'three'
import { SunLight } from 'three/addons/lights/SunLight.js'
import { districtShadows } from '../Engine/illumination-shadows.mjs'
import { contactShadows, sunContact } from '../Engine/sun-contact.mjs'
import { illuminationFor, surfaceMaterials } from '../Engine/surfaces.mjs'

test('the optional map follows its own scene and the Light path uses no texture', () => {
  const light = new THREE.DirectionalLight()
  const high = new SunLight(), second = new SunLight()
  assert.equal(sunContact(light,'contact'), null)
  assert.equal(sunContact(high,'source'), null)
  assert.equal(sunContact(high,'unknown'), null)
  assert.equal(sunContact(high), null)
  const first = sunContact(high,'contact')
  assert.equal(first.value, null)
  high.shadow.map = {texture:new THREE.Texture()}
  assert.equal(first.value, high.shadow.map.texture)
  assert.equal(sunContact(second,'contact').value, null)
  high.shadow.map = {texture:new THREE.Texture()}
  assert.equal(first.value, high.shadow.map.texture)
})

test('the contact filter touches only cascaded PCF in the lit district material', () => {
  const source = THREE.ShaderChunk.shadowmap_pars_fragment
  const contact = contactShadows()
  assert.notEqual(contact, districtShadows)
  assert.equal(contactShadows(), contact)
  assert.equal((contact.match(/sum \+= cityBlocker\(/g) || []).length, 9)
  assert.equal((contact.match(/textureLod\(atlas,/g) || []).length, 5+13+25)
  const facing = contact.indexOf('if (cityIncidence <= 0.)')
  assert.ok(contact.indexOf('axis*dFdy(vViewPosition)') > 0)
  assert.ok(contact.indexOf('axis*dFdy(vViewPosition)') < facing)
  assert.ok(facing < contact.indexOf('sum += cityBlocker('))
  assert.match(contact, /!defined\(USE_REVERSED_DEPTH_BUFFER\)/)
  assert.match(contact, /sunShadowMatrix\[ cascadeOffset \+ i \]/)
  assert.match(contact, /smoothstep\( cascade.z, cascade.y, viewDepth \)/)
  assert.equal(THREE.ShaderChunk.shadowmap_pars_fragment, source)
  assert.ok(!districtShadows.includes('cityCasterMap'))

  for (const active of [true,false]) {
    const surfaces = [{name:'Flax'}]
    const state = illuminationFor(surfaces)
    state.sunCaster = active ? sunContact(new SunLight(),'contact') : null
    const palette = new THREE.DataTexture(new Float32Array(12), 3, 1, THREE.RGBAFormat, THREE.FloatType)
    const maps = {palette, surfaces, relief:true}
    const materials = surfaceMaterials(maps)
    for (const pass of ['lit','depth']) {
      const shader = {...THREE.ShaderLib[pass==='lit' ? 'standard' : 'depth'], uniforms:{}}
      const contactPass = active && pass === 'lit'
      materials[pass].onBeforeCompile(shader)
      assert.equal(shader.fragmentShader.includes('citySunShadow'), contactPass)
      const incidence = 'cityIncidence = dot(geometryNormal,directLight.direction);'
      assert.equal(shader.fragmentShader.includes(incidence), contactPass)
      if (contactPass) {
        const source = shader.fragmentShader
        const normal = source.indexOf('getSunLightInfo( sunLight, directLight );')
        const use = source.indexOf('getSunShadow( sunShadowMap[')
        assert.ok(normal > 0 && normal < source.indexOf(incidence) && source.indexOf(incidence) < use)
        assert.ok(source.slice(normal, use).includes('!defined(USE_CLEARCOAT)'))
      }
      assert.equal('cityCasterMap' in shader.uniforms, contactPass)
      assert.equal(materials[pass].customProgramCacheKey().endsWith('-sun'), contactPass)
      if (contactPass) assert.equal(shader.uniforms.cityCasterMap, state.sunCaster)
      if (pass === 'depth') assert.equal(shader.fragmentShader.includes('cityBlocker'), false)
    }
  }
})

test('row lengths recover scene metres for both moving cascades', () => {
  for (const [size,far] of [[2048,48], [4096,60]]) {
    const sun = new SunLight()
    const {shadow} = sun
    shadow.mapSize.set(size,size)
    shadow.camera.far = far
    const eye = new THREE.PerspectiveCamera(61,16/9,.06,395)
    eye.position.set(-152,1.24,126)
    eye.lookAt(-130,-.46,122)
    eye.updateMatrixWorld()
    for (const [x,y,z] of [[1,.3,-.1],[.187,.55,.82],[-.14,.27,-.19]]) {
      sun.position.set(x,y,z).normalize()
      sun.updateMatrixWorld()
      shadow.updateMatrices(sun,eye)
      for (let i=0; i<2; i++) {
        const matrix = shadow.getMatrix(i), m = matrix.elements
        const transform = p => p.clone().applyMatrix4(matrix)
        const point = eye.position.clone().addScaledVector(eye.getWorldDirection(new THREE.Vector3()), i ? 27 : 5)
        const projected = transform(point)
        assert.ok(projected.x >= i*.5 && projected.x < (i+1)*.5)
        const zScale = Math.hypot(m[2],m[6],m[10])
        const density = size*Math.hypot(m[1],m[5],m[9])
        const camera = shadow.getCamera(i)
        const up = new THREE.Vector3(0,1,0).applyQuaternion(camera.quaternion)
        const yGap = transform(point.clone().add(up)).y - projected.y
        assert.ok(Math.abs(yGap*size-density) < 1.e-7)
        for (const distance of [.12,1,4,9,16]) {
          const caster = transform(point.clone().addScaledVector(sun.position,distance))
          assert.ok(Math.abs((projected.z-caster.z)/zScale-distance) < 1.e-7)
          assert.ok(Math.hypot(projected.x-caster.x,projected.y-caster.y) < 1.e-7)
        }
      }
    }
  }
})

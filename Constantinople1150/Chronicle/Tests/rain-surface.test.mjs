import { test } from 'node:test'
import assert from 'node:assert/strict'
import * as THREE from 'three'
import { bindRainSurface, colonnade, rainFlags, setRainSurface } from '../Engine/rain-surface.mjs'
import { surfaceMaterials } from '../Engine/surfaces.mjs'

function street(stone = true, reduced = false) {
  const surfaces = ['RegiaVia','Shady','Flags','LinenTension','Proconnesian','Naos_Floor'].map(name => ({name}))
  const palette = new THREE.DataTexture(new Float32Array(surfaces.length * 12), 3, surfaces.length,
    THREE.RGBAFormat, THREE.FloatType)
  palette.image.data[6] = 5
  const maps = { stone, surfaces, palette, relief: !reduced }
  return { ...surfaceMaterials(maps), surfaces, palette }
}

function compile(mat) {
  const source = mat.isMeshDepthMaterial ? THREE.ShaderLib.depth : THREE.ShaderLib.standard
  const shader = { ...source, uniforms: {} }
  mat.onBeforeCompile(shader)
  return shader
}

function atlas() {
  return { texture: new THREE.DataTexture(), grid: new THREE.Vector4(-325,-96,446,311) }
}

test('rain class preserves low bits and material identity', () => {
  const { palette } = street()
  const bytes = palette.image.data
  assert.equal(bytes[6], 5 | rainFlags('RegiaVia'))
  assert.equal(bytes[11], 16)
  assert.ok(rainFlags('Shady') > 0)
  assert.ok(rainFlags('RegiaVia') !== rainFlags('Shady'))
  for (const name of ['LinenTension', 'Proconnesian', 'Naos_Floor', 'Flame', 'LampWall']) {
    assert.equal(rainFlags(name), 0)
  }
})

test('the projected colonnade follows positions across a shuffled bake and rejects other arrangements', () => {
  const a = -16.15 * Math.PI / 180, c = Math.cos(a), s = Math.sin(a)
  function row(side) {
    return Array.from({length:16}, (_,i) => {
      const u = -88 + 5*i, v = 6.066 * side
      return [-128 + c*u - s*v, 116 + s*u + c*v, -.448]
    })
  }
  const models = { StoaSupport04: { instances:row(1).reverse() }, StoaSupport01: { instances:row(-1) } }
  const values = colonnade(models)
  assert.equal(values.length,64)
  for (let i=0; i<16; i++) {
    const [north, light, south, dark] = values.subarray(i*4,i*4+4)
    assert.ok(Math.abs(north - (5*i-88)) < .01)
    assert.ok(Math.abs(south - (5*i-88)) < .01)
    assert.ok(light > dark)
  }
  models.StoaSupport04.instances[2][0] += 1
  assert.deepEqual(colonnade(models),colonnade())
  assert.deepEqual(colonnade({StoaSupport01:models.StoaSupport01}),colonnade())
  assert.deepEqual(colonnade({StoaSupport01:{}}),colonnade())
  models.StoaSupport04.instances[2][0] = NaN
  assert.deepEqual(colonnade(models),colonnade())
})

test('a late bind changes only the colour program and responds to further uniform updates', () => {
  const { lit, depth, surfaces } = street()
  const dry = lit.customProgramCacheKey(), shadow = depth.customProgramCacheKey()
  const roofs = atlas()
  const start = lit.version
  setRainSurface(surfaces, { rain:.52, wetness:.72 })
  assert.equal(lit.version, start)
  assert.equal(compile(lit).uniforms.cityRainRoofs, undefined)
  bindRainSurface(surfaces, roofs)
  assert.equal(lit.version, start+1)
  assert.notEqual(lit.customProgramCacheKey(), dry)
  assert.equal(depth.customProgramCacheKey(), shadow)
  assert.equal(compile(depth).uniforms.cityRainRoofs, undefined)
  const shader = compile(lit)
  const { cityRainRoofs, cityRain, cityRainGrid } = shader.uniforms
  assert.equal(cityRainRoofs.value, roofs.texture)
  assert.deepEqual(cityRainGrid.value.toArray(), roofs.grid.toArray())
  assert.deepEqual(cityRain.value.toArray(), [.52,.72])
  setRainSurface(surfaces, { rain:0, wetness:.84 })
  assert.deepEqual(cityRain.value.toArray(), [0,.84])
  setRainSurface(surfaces)
  assert.deepEqual(cityRain.value.toArray(), [0,0])
  assert.equal(lit.version, start+1)
  bindRainSurface(surfaces, null)
  assert.equal(lit.version, start+2)
  assert.equal(lit.customProgramCacheKey(), dry)
  assert.equal(compile(lit).uniforms.cityRainRoofs, undefined)
})

test('a loaded map serves both profiles while old caches and other worlds remain dry', () => {
  for (const reduced of [true, false]) {
    const world = street(true, reduced)
    const old = street(false, reduced)
    const neighbour = street(true, reduced)
    const roofs = atlas()
    for (const v of [old,world]) bindRainSurface(v.surfaces,roofs)
    assert.equal(compile(old.lit).uniforms.cityRainRoofs, undefined)
    assert.equal(compile(neighbour.lit).uniforms.cityRainRoofs, undefined)
    const { fragmentShader:text } = compile(world.lit)
    assert.ok(text.includes('roadDrainage = track.rg'))
    assert.ok(text.includes('uniform highp sampler2D cityRainRoofs'))
    assert.ok(text.includes('texelFetch(cityRainRoofs'))
    assert.ok(text.includes('rainExposure(positionUV)'))
    assert.equal(Object.hasOwn(world.lit.defines, 'CITY_REDUCED'), reduced)
    assert.ok(text.indexOf('roughnessFactor = mix(') < text.indexOf('#include <lights_physical_fragment>'))
    assert.ok(text.indexOf('#include <lights_fragment_maps>') < text.indexOf('radiance = mix(radiance'))
    assert.ok(text.indexOf('radiance = mix(radiance') < text.indexOf('#include <lights_fragment_end>'))
  }
})

test('editing another survey leaves existing wetness intact and disposed materials detached', () => {
  const v = street(), a = atlas(), b = atlas()
  const state = v.surfaces
  bindRainSurface(state, a)
  const { cityRain, cityRainRoofs } = compile(v.lit).uniforms
  const start = v.lit.version
  bindRainSurface(state,b)
  assert.equal(cityRainRoofs.value,b.texture)
  assert.equal(v.lit.version,start)
  setRainSurface(state, { rain:-3, wetness:2 })
  assert.deepEqual(cityRain.value.toArray(),[0,1])
  setRainSurface(state, { rain:NaN, wetness:Infinity })
  assert.deepEqual(cityRain.value.toArray(),[0,0])
  const invalid = atlas()
  invalid.grid.z = 0
  assert.throws(() => bindRainSurface(state,invalid), /grid/)
  assert.equal(cityRainRoofs.value,b.texture)
  v.lit.dispose()
  bindRainSurface(state,null)
  assert.equal(v.lit.version,start)
})

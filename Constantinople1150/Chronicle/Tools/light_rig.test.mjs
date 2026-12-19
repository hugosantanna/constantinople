import { test } from 'node:test'
import assert from 'node:assert/strict'
import * as THREE from 'three'
import { Lighting, hours, lightingLimits } from '../Engine/lighting.mjs'
import { lampSources, lampVolume } from '../Engine/illumination-lamps.mjs'
import { surfaceMaterials } from '../Engine/surfaces.mjs'
import { District } from '../Engine/district.mjs'

const grid = { width: 16, height: 16, pitch: 1, x: -8, y: -8 }
const lamp = (x, kind = 'Oil') => [x, 0, 2, kind, 46, 400, 2360]

function stand({ lights = [], hour = 'dawn', shadow = 2048, count = 2, surfaces = [] } = {}) {
  const scene = new THREE.Scene()
  const renderer = { shadowMap: {} }
  const camera = new THREE.PerspectiveCamera(61, 16 / 9, .06, 395)
  camera.position.y = 1.64
  const rig = new Lighting(scene, renderer, { lights, sky: grid, surfaces }, { lamps: count, shadow }, hour)
  return { rig, camera, scene, renderer }
}

test('Light retains the skyline and facing gallery without extending the whole district', () => {
  const x = 250, y = -310
  const model = (offset = 0, limit = 0) => ({
    bounds: [[-12,-5,0], [12,5,30]], materials: [], casts: true,
    instances: [[x, y + offset, 0, 0, 1, 1, 1, limit, '']],
    levels: [{ vertices: 3000, triangles: 5000 }]
  })
  const data = { surfaces: [], models: {
    GreatDome: model(), Tower_WS: model(28, 80), OuterBayEastNorth: model(-28),
    OuterBayEastSouth: model(28), ImperialBronze: model(60), Stoa_0: model(35), Furniture: model()
  } }
  const camera = new THREE.PerspectiveCamera(61, 16 / 9, .06, 395)
  function requested(profile, offset) {
    const district = new District(new THREE.Scene(), data, profile)
    district.startJobs = () => {} // Inspect streaming decisions without fetching assets.
    camera.position.set(x, 1.64, y + offset)
    camera.lookAt(x, 18, y)
    district.update(camera, 0)
    return district.queue.map(l => l.name).sort()
  }
  assert.deepEqual(requested('light', 135), ['GreatDome', 'ImperialBronze', 'OuterBayEastSouth', 'Stoa_0'])
  assert.deepEqual(requested('light', -135), ['GreatDome', 'OuterBayEastNorth'])
  assert.deepEqual(requested('light', 190), [])
  assert.ok(requested('light', 48).includes('Furniture'))
  assert.ok(!requested('high', 135).includes('GreatDome'))
  assert.ok(requested('study', 135).includes('Furniture'))
})

test('the high and light profiles point at the same source and release their scene objects', () => {
  for (const shadow of [1024, 2048, 4096]) {
    const { rig, camera, scene } = stand({ shadow })
    assert.equal(Boolean(rig.sun.isSunLight), shadow > 1024)
    for (const preset of Object.keys(hours)) {
      rig.setHour(preset)
      rig.update(camera, 1 / 60)
      const beam = rig.sun.position.clone()
      if (rig.sun.target) beam.sub(rig.sun.target.position)
      assert.ok(beam.normalize().distanceTo(rig.direction) < 1e-6)
      assert.ok(rig.direction.y > 0)
    }
    rig.release()
    assert.equal(scene.children.length, 0)
    assert.equal(scene.environment, null)
  }
})

test('a change of hour crosses the angle seam smoothly and ends at the named settings', () => {
  const { rig, camera } = stand({ hour: 'dusk' })
  rig.update(camera, 0)
  const start = rig.direction.clone()
  rig.setHour('night', 1)
  rig.update(camera, .5)
  assert.ok(start.angleTo(rig.direction) < Math.PI * .5)
  assert.ok(rig.sun.intensity > hours.night.sunPower && rig.sun.intensity < hours.dusk.sunPower)
  const halfway = rig.direction.clone()
  rig.setHour('day', 1)
  rig.update(camera, 0)
  assert.ok(halfway.distanceTo(rig.direction) < 1e-6)
  rig.update(camera, 1)
  assert.equal(rig.azimuth, hours.day.azimuth)
  assert.equal(rig.altitude, hours.day.altitude)
  assert.equal(rig.sun.color.getHex(), hours.day.sun)
  assert.equal(rig.transition, null)
  assert.equal(rig.setHour('constructor'), false)
  assert.equal(rig.setSun(NaN, 40), false)
  rig.release()
})

test('sky and haze change together, preserving wind phase and the selected atmosphere across hours', () => {
  const { rig, camera } = stand()
  const sky = rig.dome.material.uniforms
  assert.equal(rig.atmosphere, 'district')
  assert.equal(sky.coastal, rig.uniforms.coastal)
  assert.equal(rig.setAtmosphere('coastal'), true)
  assert.equal(sky.coastal.value, true)
  rig.update(camera, 3)
  rig.tune({ wind: 0 })
  rig.setHour('night', 1)
  rig.update(camera, 1)
  assert.equal(sky.time.value, 3)
  rig.tune({ wind: 2 })
  rig.update(camera, .5)
  assert.equal(sky.time.value, 4)
  assert.equal(rig.setAtmosphere('northerly'), false)
  assert.equal(rig.atmosphere, 'coastal')
  assert.equal(rig.setAtmosphere('district'), true)
  assert.equal(sky.coastal.value, false)
  rig.release()
})

test('the evening circuit lights its wicks and respects the fire slider', () => {
  const { rig, camera } = stand({ count: 1, lights: [lamp(0, 'Vesper'), lamp(2, 'ShopDay')] })
  rig.update(camera, 0)
  assert.equal(rig.lamps[0].userData.source, 1)
  rig.setHour('night')
  rig.update(camera, 0)
  assert.equal(rig.lamps[0].userData.source, 0)
  rig.tune({ flame: 0, exposure: Infinity, ambient: -5, sunlight: 1e9, rogue: 1 })
  rig.update(camera, 1 / 30)
  assert.equal(rig.options.ambient, lightingLimits.ambient.min)
  assert.equal(rig.options.sunlight, lightingLimits.sunlight.max)
  assert.equal(rig.options.exposure, 1)
  assert.ok(!Object.hasOwn(rig.options, 'rogue'))
  assert.equal(rig.uniforms.clock.y, 0)
  assert.equal(rig.uniforms.circuits.y, 0)
  assert.equal(rig.lamps[0].intensity, 0)
  rig.release()
})

test('a camera cut cannot favour a lamp left over from a previous view', () => {
  const { rig, camera } = stand({ count: 1, lights: [lamp(-2), lamp(2)] })
  camera.position.x = 2
  rig.update(camera, 0)
  assert.equal(rig.lamps[0].userData.source, 1)
  camera.position.x = 0
  rig.update(camera, .15)
  assert.equal(rig.lamps[0].userData.source, 1)
  rig.adapted = null
  rig.update(camera, 0)
  assert.equal(rig.lamps[0].userData.source, 0)
  rig.release()
})

test('walking past one light to another fades the old one to zero before its slot moves', () => {
  const { rig, camera } = stand({ count: 1, lights: [lamp(-5), lamp(5)] })
  camera.position.x = -5
  rig.update(camera, 0)
  const fixture = rig.lamps[0]
  assert.equal(fixture.position.x, -5)
  assert.ok(fixture.intensity > 0)
  let moved = false
  for (let i = 0; i < 180; i++) {
    camera.position.x += 1 / 15
    rig.update(camera, 1 / 30)
    if (fixture.position.x !== -5 && !moved) {
      moved = true
      assert.equal(fixture.intensity, 0)
    }
  }
  assert.ok(moved)
  assert.ok(fixture.intensity > 0)
  assert.deepEqual(rig.candidates.map(s => s.active), [false, true])
  rig.release()
})

test('exposure continuously crosses half-cell boundaries and adapts over time', () => {
  const { rig, camera } = stand()
  rig.sky = new Uint8Array(grid.width * grid.height * 4)
  for (let z = 0; z < grid.height; z++) for (let x = 8; x < grid.width; x++) {
    const first = (z * grid.width + x) * 4
    rig.sky.fill(255, first, first + 4)
  }
  const at = (x, y = 1.64) => rig.exposureAt(new THREE.Vector3(x, y, 0))
  for (const center of [-1.5, -.5, .5, 1.5]) assert.ok(Math.abs(at(center - .001) - at(center + .001)) < .01)
  assert.ok(at(-4) > 1)
  assert.equal(at(-4, 30), 1)
  assert.equal(at(4), 1)
  camera.position.x = 4
  rig.update(camera, 0)
  camera.position.x = -4
  rig.update(camera, 1 / 60)
  assert.ok(rig.adapted > 1 && rig.adapted < at(-4))
  rig.release()
})

test('the return light volume separates its circuits and preserves the authored hearth orientation', () => {
  const scene = {
    lights: [lamp(-4), lamp(4, 'Vesper'), lamp(5, 'SkyFill'), [0, .1, 1, 'Oil', 20, 300, 2100],
      [0, -.1, 1, 'Oil', 26, 300, 1840]],
    models: { BurningBillets: { instances: [[0, 0, 1, 0, 1, 1, 1, 0, 'LiveHearth']] } }
  }
  const sources = lampSources(scene)
  assert.deepEqual(sources.map(s => s.kind), ['Oil', 'Vesper', 'SkyFill', 'Hearth', 'Coals'])
  assert.ok(sources[3].position.z > scene.lights[3][1])
  const texture = lampVolume(sources, grid, false)
  const { data, width, height, depth } = texture.image
  assert.equal(data.length, width * height * depth * 4)
  for (let k = 0; k < 4; k++) assert.ok(data.some((v, i) => i % 4 === k && v > 0))
  texture.dispose()
})

test('the colour and depth materials share the motion uniforms and use matching shader hooks', () => {
  const surfaces = ['Stone', 'Tongue', 'LinenTension', 'MealDust'].map(name => ({ name }))
  const palette = new THREE.DataTexture(new Float32Array(surfaces.length * 12), 3, surfaces.length)
  const { rig } = stand({ surfaces })
  const { lit, depth, needsDepth } = surfaceMaterials({ surfaces, palette, relief: true })
  assert.equal(needsDepth({ materials: [0] }), false)
  assert.equal(needsDepth({ materials: [0, 2] }), true)
  assert.equal(needsDepth({ materials: [3] }), true)
  function compile(mat, name) {
    const shader = { ...THREE.ShaderLib[name], uniforms: {} }
    mat.onBeforeCompile(shader)
    assert.equal(shader.uniforms.cityClock.value, rig.uniforms.clock)
    assert.equal(shader.uniforms.cityCoastal, rig.uniforms.coastal)
    assert.match(shader.vertexShader, /attribute float aLoose;/)
    assert.match(shader.fragmentShader, /int surfaceClass =/)
    return shader.fragmentShader
  }
  assert.match(compile(depth, 'depth'), /surfaceClass == 4\) discard/)
  const fragment = compile(lit, 'standard')
  assert.match(fragment, /localSpill \+= directLight.color/)
  assert.match(fragment, /cityCoastal && cityAir.y/)
  assert.match(fragment, /texture\(cityVolume,/)
  assert.match(fragment, /vec3 plane = cross\(dFdx\(point\), dFdy\(point\)\)/)
  assert.match(fragment, /normal = normalize\(tbn \* localNormal\)/)
  assert.deepEqual([...palette.image.data.filter((_, i) => i % 12 === 11)], [0, 1, 3, 4])
  rig.release()
  lit.dispose()
  depth.dispose()
  palette.dispose()
})

test('opposed linen faces use their own side while a single cloth stays double sided', () => {
  const surfaces = [{ name: 'Flax' }]
  const palette = new THREE.DataTexture(new Float32Array(12), 3, 1)
  const { prepare, lit, depth } = surfaceMaterials({ surfaces, palette })
  const model = { materials: [0] }
  const geo = new THREE.BufferGeometry()
  const front = [0, 0, 0, 1, 0, 0, 1, 0, 1, 0, 0, 1]
  geo.setAttribute('position', new THREE.Float32BufferAttribute([...front, ...front, ...front], 3))
  const up = [0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0]
  geo.setAttribute('normal', new THREE.Float32BufferAttribute([...up, ...up.map(n => -n), ...up], 3))
  geo.setAttribute('aSurface', new THREE.Uint16BufferAttribute(new Uint16Array(12), 1))
  geo.setIndex([0, 1, 2, 2, 3, 0, 7, 6, 5, 5, 4, 7, 8, 9, 10, 10, 11, 8])
  prepare(geo, model)
  assert.deepEqual([...geo.attributes.aLined.array], [1, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0])
  geo.deleteAttribute('aLined')
  geo.attributes.position.setY(4, .001)
  prepare(geo, model)
  assert.equal(geo.attributes.aLined, undefined)
  geo.dispose()
  palette.dispose()
  lit.dispose()
  depth.dispose()
})

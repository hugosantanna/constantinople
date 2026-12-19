import * as THREE from 'three'
import { SunLight } from 'three/addons/lights/SunLight.js'
import { clamp } from './ground.mjs'
import { atmosphere, reflectionSky } from './illumination-sky.mjs'
import { assignLamps, lampSources, lampVolume } from './illumination-lamps.mjs'
import { illuminationFor } from './surfaces.mjs'
import { setTableContact, tableDefault } from './counter-contact.mjs'
import { sunContact, sunSpread } from './sun-contact.mjs'

// Angles point toward the light. LightStudy.cpp stores the direction in
// which it travels. Dawn is an art direction choice for this street view
// (see Tools/light_scan.py). Use setSun(-25, 23) for the source direction.
export const hours = {
  dawn: { azimuth: -4, altitude: 19, sun: 0xffd39c, sunPower: 6.74, sky: 0xc5ddff, earth: 0xf5c99c,
    ambient: 1.24, zenith: 0x547cb2, horizon: 0xffddb1, fog: 0xe6be98, density: .0096, exposure: 1.07,
    lights: .54, vesper: 0, daylight: 1, window: 1, cloud: .76, spread: 1, adjust: 1.5 },
  day: { azimuth: 81, altitude: 32, sun: 0xffedd4, sunPower: 5.9, sky: 0xc5dfff, earth: 0xebcba5,
    ambient: 1.63, zenith: 0x305b9a, horizon: 0xddecff, fog: 0xd0d9dd, density: .0067, exposure: .97,
    lights: .51, vesper: 0, daylight: 1, window: 1.14, cloud: .69, spread: .82, adjust: 1.27 },
  dusk: { azimuth: 128, altitude: 14, sun: 0xffb273, sunPower: 6.75, sky: 0xb4ccff, earth: 0xeebd95,
    ambient: 1.09, zenith: 0x485794, horizon: 0xffb47a, fog: 0xd49e76, density: .0126, exposure: 1.14,
    lights: .67, vesper: .47, daylight: .85, window: .77, cloud: .95, spread: 1.33, adjust: 1.46 },
  night: { azimuth: -139, altitude: 26, sun: 0x9dc7ff, sunPower: .415, sky: 0x9bb7f3, earth: 0x8c859b,
    ambient: .445, zenith: 0x0a1231, horizon: 0x394766, fog: 0x374466, density: .0145, exposure: 1.44,
    lights: .94, vesper: 1.24, daylight: 0, window: .047, cloud: .54, spread: 1.12, adjust: .53 }
}

function multiplier(en, pt, max = 2, min = 0, value = 1) {
  return Object.freeze({ name: Object.freeze({ en, pt }), value, min, max, step: .01 })
}

export const lightingLimits = Object.freeze({
  exposure: multiplier('Exposure', 'Exposição', 3, .1),
  adaptation: multiplier('Eye adaptation', 'Adaptação dos olhos'),
  sunlight: multiplier('Direct light', 'Luz direta', 3),
  ambient: multiplier('Sky light', 'Luz do céu', 3),
  bounce: multiplier('Reflected light', 'Luz refletida'),
  softness: multiplier('Shadow softness', 'Suavidade das sombras', 2, .3),
  counter: multiplier('Tabletop contact', 'Contato na mesa', 1, 0, tableDefault),
  lamps: multiplier('Local lights', 'Luzes locais', 3),
  window: multiplier('Window light', 'Luz das janelas'),
  flame: multiplier('Firelight', 'Luz das chamas'),
  fog: multiplier('Haze', 'Névoa', 3),
  cloud: multiplier('Clouds', 'Nuvens'),
  wind: multiplier('Breeze', 'Brisa'),
  dust: multiplier('Flour in the air', 'Farinha no ar')
})
export const lightingDefaults = Object.freeze(Object.fromEntries(
  Object.entries(lightingLimits).map(([k, rule]) => [k, rule.value])
))
export const lightRanges = Object.freeze(Object.fromEntries(
  Object.entries(lightingLimits).map(([k, rule]) => [k, Object.freeze([rule.min, rule.max])])
))

const tints = new Set(['sun', 'sky', 'earth', 'zenith', 'horizon', 'fog'])
const cloudLight = new THREE.Color(0xd0dae4), coolGround = new THREE.Color(0x97928b)
const rainFog = new THREE.Color(0x9baab4)
function palette(preset) {
  const result = {}
  for (const [key, field] of Object.entries(preset)) result[key] = tints.has(key) ? new THREE.Color(field) : field
  return result
}

function setupSun(profile) {
  const size = profile.shadow
  const sun = size >= 2048 ? new SunLight() : new THREE.DirectionalLight()
  sun.castShadow = true
  const shadow = sun.shadow
  shadow.mapSize.set(size, size)
  if (sun.isSunLight) {
    // Two stable cascades, first split near 13 m on high. Coverage should
    // roughly match the district's retention of large structural casters.
    shadow.camera.near = .5
    shadow.camera.far = size === 2048 ? 48 : 60
    shadow.normalBias = size === 2048 ? .021 : .014
    shadow.bias = -.000062
  } else {
    Object.assign(shadow.camera, { top: 15, right: 15, bottom: -15, left: -15, near: 1, far: 144 })
    shadow.normalBias = .034
    shadow.bias = -.000135
  }
  shadow.camera.updateProjectionMatrix()
  return sun
}

export class Lighting {
  constructor(scene, renderer, data, profile, hour = 'dawn') {
    this.scene = scene
    this.renderer = renderer
    this.renderer.toneMapping = THREE.ACESFilmicToneMapping
    this.renderer.shadowMap.enabled = true
    this.renderer.shadowMap.type = THREE.PCFShadowMap
    this.sun = setupSun(profile)
    this.ambient = new THREE.HemisphereLight()
    this.direction = new THREE.Vector3()
    this.look = new THREE.Vector3()
    this.uniforms = illuminationFor(data.surfaces)
    this.uniforms.sunCaster = sunContact(this.sun)
    this.setAtmosphere('district')
    this.dome = atmosphere(this.direction, this.sun.color, this.uniforms.coastal)
    this.candidates = lampSources(data)
    this.lamps = Array.from({ length: profile.lamps }, () => new THREE.PointLight(0xffc590, 0, 8))
    scene.add(this.sun, this.ambient, this.dome, ...this.lamps)
    if (this.sun.target) scene.add(this.sun.target)
    scene.environment = reflectionSky()
    scene.fog = new THREE.FogExp2()
    this.uniforms.volume.value = lampVolume(this.candidates, data.sky, profile.shadow < 2048)
    this.options = { ...lightingDefaults }
    this.power = {}
    this.bank = 0
    this.clock = 0
    this.select = 0
    this.lookRotation = new THREE.Quaternion()
    this.adapted = null
    this.survey = data.sky
    this.setHour(Object.hasOwn(hours, hour) ? hour : 'dawn')
  }

  get atmosphere() {
    return this.uniforms.coastal.value ? 'coastal' : 'district'
  }

  setAtmosphere(name) {
    if (name !== 'district' && name !== 'coastal') return false
    this.uniforms.coastal.value = name === 'coastal'
    return true
  }

  // An immediate change is useful for comparison cameras. Passing seconds
  // fades actual illumination, including the aperture and lamp circuits.
  setHour(name, seconds = 0) {
    if (!Object.hasOwn(hours, name)) return false
    this.hour = name
    if (this.current && Number.isFinite(seconds) && seconds > 0) {
      const from = palette(this.current), to = palette(hours[name])
      to.azimuth = from.azimuth + THREE.MathUtils.euclideanModulo(to.azimuth - from.azimuth + 180, 360) - 180
      this.transition = { from, to, time: 0, seconds }
    } else {
      this.transition = null
      this.current = palette(hours[name])
      this.applyPalette()
      this.reset = true
    }
    this.select = 0
    return true
  }

  blend(dt) {
    const blend = this.transition
    if (!blend) return
    blend.time += dt
    const t = THREE.MathUtils.smoothstep(blend.time, 0, blend.seconds)
    for (const [key, start] of Object.entries(blend.from)) {
      if (tints.has(key)) this.current[key].lerpColors(start, blend.to[key], t)
      else this.current[key] = THREE.MathUtils.lerp(start, blend.to[key], t)
    }
    if (t >= 1) {
      this.current.azimuth = hours[this.hour].azimuth
      this.transition = null
    }
    this.applyPalette()
  }

  applyPalette() {
    const c = this.current
    this.setSun(c.azimuth, c.altitude)
    const sky = this.dome.material.uniforms
    sky.topColor.value.copy(c.zenith).multiplyScalar(1.5)
    sky.horizon.value.copy(c.horizon).multiplyScalar(1.43)
    sky.daylight.value = c.daylight
    this.tune({})
  }

  setCloudBank(value) {
    const bank = Number.isFinite(value) ? clamp(value, 0, 1) : 0
    if (bank === this.bank) return
    this.bank = bank
    this.tune({})
  }

  setSun(azimuth, altitude) {
    if (!Number.isFinite(azimuth) || !Number.isFinite(altitude)) return false
    this.azimuth = this.current.azimuth = azimuth
    this.altitude = this.current.altitude = altitude
    const a = THREE.MathUtils.degToRad(azimuth), t = THREE.MathUtils.degToRad(altitude)
    this.direction.set(Math.cos(a) * Math.cos(t), Math.sin(t), Math.sin(a) * Math.cos(t))
    this.scene.environmentRotation.y = a
    return true
  }

  tune(values = {}) {
    const o = this.options, c = this.current
    for (const [key, value] of Object.entries(values)) {
      if (!Object.hasOwn(lightRanges, key) || !Number.isFinite(value)) continue
      o[key] = clamp(value, ...lightRanges[key])
    }
    // Clouds scatter the beam over the sky hemisphere. Keep artist values
    // and the time-of-day transition untouched when weather changes.
    const bank = this.bank, scattered = bank * c.daylight
    this.sun.color.copy(c.sun).lerp(cloudLight, .79 * scattered)
    this.ambient.color.copy(c.sky).lerp(cloudLight, .69 * scattered)
    this.ambient.groundColor.copy(c.earth).lerp(coolGround, .8 * scattered)
    this.sun.intensity = c.sunPower * o.sunlight * (1 - (.72 + .245 * c.daylight) * bank)
    this.sun.shadow.radius = o.softness * c.spread * (this.sun.isSunLight ? sunSpread : 1.35) * (1 + 1.04*bank)
    setTableContact(this.uniforms, o.counter)
    this.ambient.intensity = c.ambient * o.ambient * (1 + .41 * scattered)
    this.scene.fog.color.copy(c.fog).lerp(rainFog, .93 * scattered)
    this.scene.fog.density = (c.density + .011 * bank) * o.fog
    this.scene.environmentIntensity = .246 * o.ambient * c.ambient * (.47 + .53 * c.daylight) * (1 - .17*bank)
    this.renderer.toneMappingExposure = c.exposure * o.exposure * (this.adapted ?? 1)
    this.dome.material.uniforms.cover.value = c.cloud * o.cloud
    this.dome.material.uniforms.storm.value = bank
    this.power.window = c.window * o.window
    this.power.fire = o.flame * (.83 + .17 * c.daylight)
    this.power.oil = c.lights * o.flame
    this.power.vesper = c.vesper * o.flame
    this.uniforms.circuits.set(this.power.oil, this.power.vesper, this.power.window, this.power.fire)
      .multiplyScalar(o.lamps)
  }

  // Bilinear taps avoid a discrete brightness change each time the camera
  // crosses a survey pixel. Altitude blends use the same four layers as stone.
  exposureAt(p) {
    if (!this.sky || !this.survey) return 1
    const { width, height, pitch, x, y } = this.survey
    const u = (p.x - x) / pitch - .5, v = (p.z - y) / pitch - .5
    if (u < 1 || v < 1 || u >= width - 2 || v >= height - 2) return 1
    const col = Math.floor(u), row = Math.floor(v)
    const a = u - col, b = v - row
    const layer = p.y < 2.4 ? 0 : p.y < 5.8 ? 1 : 2
    const high = layer === 0 ? 2.4 : layer === 1 ? 5.8 : 12
    const low = layer === 0 ? .35 : layer === 1 ? 2.4 : 5.8
    const blend = clamp((p.y - low) / (high - low) + (layer === 0 ? .17 : 0), 0, 1)
    let sum = 0
    for (let dy = 0; dy <= 1; dy++) for (let dx = 0; dx <= 1; dx++) {
      const corner = (dy ? b : 1 - b) * (dx ? a : 1 - a)
      for (let j = -1; j <= 1; j++) for (let i = -1; i <= 1; i++) {
        const at = ((row + dy + j) * width + col + dx + i) * 4 + layer
        const weight = (i ? 1 : 2) * (j ? 1 : 2)
        sum += corner * weight * THREE.MathUtils.lerp(this.sky[at], this.sky[at+1], blend)
      }
    }
    const cover = 1 - THREE.MathUtils.smoothstep(sum / (255 * 16), .17, .64)
    return 1 + cover * this.current.adjust * this.options.adaptation * (1 - THREE.MathUtils.smoothstep(p.y, 12, 26))
  }

  update(camera, dt) {
    const fresh = this.adapted === null || this.reset
    this.reset = false
    this.clock += dt
    this.blend(dt)
    const p = camera.position
    const target = this.exposureAt(p)
    this.adapted = fresh ? target : THREE.MathUtils.damp(this.adapted, target, target > this.adapted ? 2.45 : 4.5, dt)
    this.renderer.toneMappingExposure = this.current.exposure * this.options.exposure * this.adapted
    this.dome.position.copy(p)
    // Accumulate drift so changing the breeze never teleports a cloud.
    this.dome.material.uniforms.time.value += dt * this.options.wind * (1 + 1.62 * this.bank)
    camera.getWorldDirection(this.look)
    if (this.sun.isSunLight) this.sun.position.copy(this.direction)
    else {
      const center = this.sun.target.position
      center.copy(p).addScaledVector(this.look, 4)
      const axis = this.sun.shadow.camera
      const pixel = (axis.right - axis.left) / this.sun.shadow.mapSize.x
      this.lookRotation.copy(axis.quaternion).invert()
      center.applyQuaternion(this.lookRotation)
      center.multiplyScalar(1 / pixel).round().multiplyScalar(pixel).applyQuaternion(axis.quaternion)
      this.sun.position.copy(center).addScaledVector(this.direction, 78)
    }
    this.uniforms.clock.set(this.clock, this.power.vesper, this.power.fire, this.options.wind)
    this.uniforms.sun.set(this.direction.x, this.direction.y, this.direction.z, this.sun.intensity)
    this.uniforms.air.set(this.options.bounce, this.current.daylight, this.options.dust * (1 - .78*this.bank), this.options.fog)
    assignLamps(this, p, dt, fresh)
  }

  release() {
    this.scene.remove(this.sun, this.ambient, this.dome, ...this.lamps)
    if (this.sun.target) this.scene.remove(this.sun.target)
    this.sun.dispose()
    this.uniforms.volume.value?.dispose()
    this.scene.environment?.dispose()
    this.scene.environment = null
    this.dome.material.dispose()
    this.dome.geometry.dispose()
  }
}

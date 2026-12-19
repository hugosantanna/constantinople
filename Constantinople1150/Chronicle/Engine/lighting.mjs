import * as THREE from 'three'
import { clamp } from './ground.mjs'

export const hours = {
  dawn: { azimuth: 16, altitude: 17, sun: 0xffca8b, sunPower: 5.2, sky: 0xc8dbff, earth: 0xffd7b5,
    ambient: 1.42, zenith: 0x6582b5, horizon: 0xffdfb4, fog: 0xd9bca1, density: .0093, exposure: 1.06, lights: .7 },
  day: { azimuth: 109, altitude: 38, sun: 0xffedcd, sunPower: 4.55, sky: 0xbddcff, earth: 0xd8bc95,
    ambient: 1.76, zenith: 0x32629e, horizon: 0xe7f4ff, fog: 0xd8dddc, density: .0065, exposure: .98, lights: .35 },
  dusk: { azimuth: 158, altitude: 11, sun: 0xffa664, sunPower: 5.5, sky: 0xacc5ff, earth: 0xe4ae82,
    ambient: 1.15, zenith: 0x435395, horizon: 0xffbc82, fog: 0xe2ae8c, density: .011, exposure: 1.15, lights: 1 },
  night: { azimuth: -28, altitude: 36, sun: 0xa9cbff, sunPower: .47, sky: 0x94a9ed, earth: 0x78738c,
    ambient: .48, zenith: 0x0c1434, horizon: 0x3a4769, fog: 0x374666, density: .015, exposure: 1.39, lights: 1.75 }
}

const skyVertex = `
varying vec3 ray;
void main() {
  ray = position;
  vec4 projected = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
  gl_Position = projected.xyww;
}`

const skyFragment = `
uniform vec3 sunDir;
uniform vec3 sunTint;
uniform vec3 topColor;
uniform vec3 horizon;
uniform float daylight;
varying vec3 ray;
float hash21(vec2 p) {
  vec3 v = fract(p.xyx * vec3(.1031,.1030,.0973));
  v += dot(v, v.yzx + 33.33);
  return fract((v.x + v.y) * v.z);
}
float cloud(vec2 u) {
  vec2 p = floor(u), f = fract(u);
  f = f * f * (3. - 2. * f);
  return mix(mix(hash21(p),hash21(p + vec2(1,0)),f.x),
             mix(hash21(p + vec2(0,1)),hash21(p + vec2(1,1)),f.x),f.y);
}
void main() {
  vec3 dir = normalize(ray);
  float elevation = max(dir.y,0.);
  vec3 color = mix(horizon,topColor,smoothstep(0.,.92,pow(elevation,.58)));
  float sun = clamp(dot(dir, sunDir),0.,1.);
  vec2 projection = dir.xz / max(.08, elevation) * vec2(1.2, 2.4) + vec2(12.2, -6.0);
  float haze = cloud(projection) * .52 + cloud(projection * 2.17) * .24 + cloud(projection * 4.4) * .14
    + cloud(projection * 9.32) * .07 + cloud(projection * 21.2) * .03;
  float cover = smoothstep(.52,.82,haze) * smoothstep(0.,.2,elevation);
  color = mix(color, horizon * 1.23, cover * .48);
  color += sunTint * (.16 * pow(sun,6.) + .64 * pow(sun,54.) + 1.7 * pow(sun,750.)) * daylight;
  color += sunTint * smoothstep(.999935, .999958, sun) * 16.;
  gl_FragColor = vec4(color,1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`

// Analytic low-frequency environment for metals, eyes and wet stone. The
// directional light supplies the solar highlight and the local shadow.
function reflectionSky(hour) {
  const w = 128, h = 64, pixels = new Float32Array(w * h * 4)
  const top = new THREE.Color(hour.sky), bottom = new THREE.Color(hour.earth)
  const color = new THREE.Color()
  for (let j = 0; j < h; j++) {
    const y = Math.sin(((j + .5) / h - .5) * Math.PI)
    color.copy(bottom).multiplyScalar(.3).lerp(top, clamp(y * 3 + .5, 0, 1))
    const rate = (.65 + .54 * (1 - Math.abs(y))) * hour.ambient
    for (let i = 0; i < w; i++) {
      const v = (j * w + i) * 4
      pixels[v] = color.r * rate
      pixels[v + 1] = color.g * rate
      pixels[v + 2] = color.b * rate
      pixels[v + 3] = 1
    }
  }
  const map = new THREE.DataTexture(pixels, w, h, THREE.RGBAFormat, THREE.FloatType)
  map.mapping = THREE.EquirectangularReflectionMapping
  map.needsUpdate = true
  return map
}

export class Lighting {
  constructor(scene, renderer, data, profile, hour = 'dawn') {
    this.scene = scene
    this.renderer = renderer
    this.renderer.toneMapping = THREE.ACESFilmicToneMapping
    this.renderer.shadowMap.enabled = true
    this.renderer.shadowMap.type = THREE.PCFShadowMap
    this.sun = new THREE.DirectionalLight()
    this.sun.castShadow = true
    const size = profile.shadow
    this.sun.shadow.mapSize.set(size, size)
    const reach = size === 1024 ? 15 : size === 2048 ? 21 : 29
    Object.assign(this.sun.shadow.camera, { top: reach, right: reach, bottom: -reach, left: -reach, near: 1, far: 144 })
    this.sun.shadow.camera.updateProjectionMatrix()
    this.sun.shadow.normalBias = .029
    this.sun.shadow.bias = -.000137
    this.sun.shadow.radius = 2.2
    this.ambient = new THREE.HemisphereLight()
    this.direction = new THREE.Vector3()
    this.look = new THREE.Vector3()
    const sky = new THREE.ShaderMaterial({
      uniforms: {
        sunDir: { value: this.direction }, sunTint: { value: this.sun.color },
        topColor: { value: new THREE.Color() }, horizon: { value: new THREE.Color() }, daylight: { value: 1 }
      },
      side: THREE.BackSide, depthWrite: false, vertexShader: skyVertex, fragmentShader: skyFragment
    })
    this.dome = new THREE.Mesh(new THREE.SphereGeometry(24, 36, 24), sky)
    this.dome.frustumCulled = false
    this.dome.renderOrder = 200
    this.candidates = data.lights.map(([x, y, z, kind, lumens, radius, temp], id) => ({
      position: new THREE.Vector3(x, z, y), kind, id, lumens, radius: radius / 100,
      color: new THREE.Color(temp < 2700 ? 0xffa050 : temp < 3500 ? 0xffcd89 : 0xffe8c5),
      score: 0
    }))
    this.lamps = Array.from({ length: profile.lamps }, () => new THREE.PointLight(0xffc590, 0, 8))
    scene.add(this.sun, this.sun.target, this.ambient, this.dome, ...this.lamps)
    this.clock = 0
    this.select = 0
    this.options = { exposure: 1, sunlight: 1, ambient: 1, fog: 1, lamps: 1, adaptation: 1 }
    this.lookRotation = new THREE.Quaternion()
    this.adapted = null
    this.survey = data.sky
    this.setHour(hour)
  }

  setHour(name) {
    if (!hours[name]) return
    const preset = hours[name]
    this.hour = name
    this.setSun(preset.azimuth, preset.altitude)
    this.sun.color.setHex(preset.sun)
    this.ambient.color.setHex(preset.sky)
    this.ambient.groundColor.setHex(preset.earth)
    const sky = this.dome.material.uniforms
    sky.topColor.value.setHex(preset.zenith).multiplyScalar(1.45)
    sky.horizon.value.setHex(preset.horizon).multiplyScalar(1.4)
    sky.daylight.value = name === 'night' ? .13 : 1
    this.scene.fog = new THREE.FogExp2(preset.fog, preset.density)
    this.scene.environment?.dispose()
    this.scene.environment = reflectionSky(preset)
    this.scene.environmentIntensity = .27
    this.select = 0
    this.tune({})
  }

  setSun(azimuth, altitude) {
    this.azimuth = azimuth
    this.altitude = altitude
    const a = azimuth * Math.PI / 180, t = altitude * Math.PI / 180
    this.direction.set(Math.cos(a) * Math.cos(t), Math.sin(t), Math.sin(a) * Math.cos(t))
  }

  tune(values) {
    const o = Object.assign(this.options, values)
    const preset = hours[this.hour]
    this.sun.intensity = preset.sunPower * o.sunlight
    this.ambient.intensity = preset.ambient * o.ambient
    this.scene.fog.density = preset.density * o.fog
    this.renderer.toneMappingExposure = preset.exposure * o.exposure * (this.adapted ?? 1)
  }

  // The same measured sky visibility drives the ambient term and the
  // gradual change in exposure as eyes adjust under an arcade or in a shop.
  exposureAt(p) {
    if (!this.sky) return 1
    const { width, height, pitch, x, y } = this.survey
    const u = (p.x - x) / pitch, v = (p.z - y) / pitch
    if (u < 1 || v < 1 || u >= width - 1 || v >= height - 1) return 1
    const layer = p.y < 4 ? 1 : p.y < 8 ? 2 : 3
    let sum = 0
    for (let j = -1; j <= 1; j++) for (let i = -1; i <= 1; i++) {
      const at = ((Math.floor(v) + j) * width + Math.floor(u) + i) * 4
      sum += .64 * this.sky[at + layer] + .36 * this.sky[at]
    }
    const cover = 1 - clamp((sum / (255 * 9) - .18) / .45, 0, 1)
    return 1 + cover ** 1.4 * (this.hour === 'night' ? .5 : 1.05) * this.options.adaptation
  }

  update(camera, dt) {
    this.clock += dt
    const p = camera.position
    const target = this.exposureAt(p)
    this.adapted = this.adapted === null ? target :
      THREE.MathUtils.damp(this.adapted, target, target > this.adapted ? 2.4 : 4.5, dt)
    this.renderer.toneMappingExposure = hours[this.hour].exposure * this.options.exposure * this.adapted
    this.dome.position.copy(p)
    const center = this.sun.target.position
    camera.getWorldDirection(this.look)
    // Snap in light space so sub-pixel camera motion does not crawl through
    // masonry. Keep a small lead in the direction of travel.
    center.copy(p).addScaledVector(this.look, 4)
    const axis = this.sun.shadow.camera
    const pixel = (axis.right - axis.left) / this.sun.shadow.mapSize.x
    this.lookRotation.copy(axis.quaternion).invert()
    center.applyQuaternion(this.lookRotation)
    center.multiplyScalar(1 / pixel).round().multiplyScalar(pixel).applyQuaternion(axis.quaternion)
    this.sun.position.copy(center).addScaledVector(this.direction, 78)
    this.select -= dt
    if (this.select <= 0) {
      this.select = .29
      const choices = []
      for (const light of this.candidates) {
        const d = light.position.distanceToSquared(p)
        if (d > (light.radius + 10) ** 2) continue
        light.score = light.lumens / (d + 2) * (light.kind === 'ShopDay' ? 3 : 1)
        choices.push(light)
      }
      choices.sort((a, b) => b.score - a.score)
      this.selected = choices
    }
    for (let j = 0; j < this.lamps.length; j++) {
      const source = this.selected[j]
      const lamp = this.lamps[j]
      if (!source) { lamp.intensity = 0; continue }
      lamp.position.copy(source.position)
      lamp.color.copy(source.color)
      lamp.distance = source.radius
      const fill = source.kind === 'SkyFill' || source.kind === 'ShopDay'
      const power = fill ? (this.hour === 'night' ? .075 : source.kind === 'ShopDay' ? 1.96 : .32) :
        hours[this.hour].lights * (.93 + .05 * Math.sin(11 * this.clock + source.id) + .02 * Math.sin(23 * this.clock))
      lamp.intensity = this.options.lamps * power * source.lumens / (4 * Math.PI)
    }
  }
}

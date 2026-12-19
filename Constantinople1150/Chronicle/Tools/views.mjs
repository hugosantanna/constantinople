import * as THREE from 'three'
import { districtData } from '../Engine/assets.mjs'
import { Lighting } from '../Engine/lighting.mjs'
import { District, profiles } from '../Engine/district.mjs'
import { Finish } from '../Engine/finish.mjs'
import { Rain } from '../Engine/rain.mjs'
import { readWeather } from '../Engine/weather.mjs'

const query = new URLSearchParams(location.search)
const profile = Object.hasOwn(profiles, query.get('profile')) ? query.get('profile') : 'high'
const note = document.querySelector('output')
const canvas = document.querySelector('canvas')
const renderer = new THREE.WebGLRenderer({ canvas, antialias: profile !== 'light', powerPreference: 'high-performance' })
renderer.setSize(innerWidth, innerHeight, false)
const camera = new THREE.PerspectiveCamera(61, innerWidth / innerHeight, .06, 395)
const scene = new THREE.Scene()
const { data } = await districtData()
const district = new District(scene, data, profile)
const lighting = new Lighting(scene, renderer, data, profiles[profile])
const rain = new Rain(scene, data, lighting, profile)
if (query.has('atmosphere')) lighting.setAtmosphere(query.get('atmosphere'))
const finish = new Finish(renderer, profile !== 'light')
renderer.info.autoReset = false
await district.init(p => { note.textContent = 'Materials ' + Math.round(100 * p) + '%' })
lighting.sky = district.textures.sky.image.data
if (!await rain.set(readWeather(query))) throw rain.error

async function view(name = 'WalkFilm.Road', hour = 'dawn', correction = {}) {
  const [route, stop] = name.split('.')
  const [x, y, z, pitch, yaw] = data.routes[route][stop]
  const a = (correction.yaw ?? yaw) * Math.PI / 180
  const v = (correction.pitch ?? pitch) * Math.PI / 180
  const height = correction.height ?? 1.64
  camera.position.set(x, z + height, y)
  camera.lookAt(x + Math.cos(a), z + height + Math.tan(v), y + Math.sin(a))
  if (hour !== lighting.hour) lighting.setHour(hour)
  lighting.tune(correction.lighting || {})
  lighting.adapted = null
  lighting.select = 0
  finish.tune(correction.finish || {})
  if (correction.sun) lighting.setSun(...correction.sun)
  if (correction.weather && !await rain.set(correction.weather)) throw rain.error
  note.hidden = false
  await district.warm(camera, p => { note.textContent = 'Building ' + name + ' · ' + Math.round(100 * p) + '%' })
  note.hidden = true
  for (let frame = 0; frame < 3; frame++) {
    rain.update(camera, 1 / 60)
    renderer.info.reset()
    finish.render(scene, camera)
    await new Promise(resolve => requestAnimationFrame(resolve))
  }
  return { ...district.stats, rendered: renderer.info.render.triangles, frame: renderer.info.render.frame }
}

window.view = view
if (query.has('inspect')) window.inspection = { scene, renderer, camera, district, lighting, finish, data, rain }
// An exact bearing makes a long sightline reproducible without changing
// the surveyed stop or mutating subsequent scripted calls to view().
const pose={}
for (const [key,lo,hi] of [['yaw',-360,360],['pitch',-88,88],['height',.1,12]]) {
  const n=query.get(key)
  if (n && n.trim() && +n>=lo && +n<=hi) pose[key]=+n
}
window.initial = await view(query.get('view') || undefined, query.get('hour') || undefined, pose)

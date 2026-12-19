import { test } from 'node:test'
import assert from 'node:assert/strict'
import * as T from 'three'
import { WeatherClock, fronts, passing, period, readWeather, shelterAt, waterKeys, weatherNames,
  weatherProfile, weatherQuery } from '../Engine/weather.mjs'
import { decodeRoofs, rainRoofs } from '../Engine/rain-roofs.mjs'
import { Eaves } from '../Engine/eaves.mjs'
import { Rain } from '../Engine/rain.mjs'
import { Lighting, hours } from '../Engine/lighting.mjs'
import { gradeFor, parseGrade } from '../Interface/filter-state.mjs'

test('a shower wets the ground slowly and the runoff outlives the rain', () => {
  assert.deepEqual(passing(0),fronts.clear)
  assert.deepEqual(passing(-period),fronts.clear)
  assert.deepEqual(passing(84),fronts.downpour)
  assert.deepEqual(passing(156+period),fronts.after)
  assert.ok(passing(42).rain > passing(42).wetness)
  assert.ok(passing(136).rain === 0 && passing(136).drop > .68)
  assert.ok(passing(214).wetness > .2 && passing(214).drop === 0)
  let last = fronts.clear
  for (let i=1; i<=period*30; i++) {
    const p = passing(i/30)
    for (const key of waterKeys) {
      assert.ok(p[key]>=0 && p[key]<=1 && Math.abs(p[key]-last[key]) < .004)
    }
    last = p
  }
})

test('weather links carry a single reproducible front and ignore invalid edits', () => {
  for (const name of weatherNames) {
    const p = weatherProfile(name,{rain:.4, wetness:.9, phase:55.5})
    assert.deepEqual(readWeather(weatherQuery(p)),p)
  }
  assert.equal(String(weatherQuery(weatherProfile('clear'))),'')
  assert.deepEqual(readWeather(new URLSearchParams('weather=__proto__&phase=3&bank=2&wetness=-2&rain=NaN&drop=4px&gust=1e9')),
    {...weatherProfile('clear'),bank:1})
})

test('pausing, retargeting a fade and seeking a storm do not create jumps', () => {
  const clock = new WeatherClock()
  clock.set({name:'downpour'},2)
  clock.advance(1)
  const mid = {...clock.current}
  assert.equal(mid.rain,fronts.downpour.rain / 2)
  clock.paused = true
  assert.deepEqual(clock.advance(16),mid)
  clock.paused = false
  clock.set({name:'after'},1)
  assert.deepEqual(clock.advance(-1),mid)
  assert.deepEqual(clock.advance(1),fronts.after)
  clock.set({name:'passing',phase:232})
  assert.deepEqual(clock.advance(8),fronts.clear)
  assert.deepEqual(clock.advance(84),fronts.downpour)
  assert.equal(clock.profile.phase,84)
  clock.set({name:'passing',phase:period})
  assert.equal(clock.profile.phase,period)
  assert.deepEqual(clock.advance(.5),passing(.5))
})

test('strict light studies migrate old dry files and validate all weather channels', () => {
  const frame = gradeFor('default','day')
  const legacy = {...frame,schema:'chronicle.light.v1'}
  delete legacy.weather
  assert.deepEqual(parseGrade(JSON.stringify(legacy)),frame)
  frame.weather = weatherProfile('rain',{gust:.08})
  assert.deepEqual(parseGrade(frame),frame)
  for (const edits of [{rain:1.01},{gust:-.02},{phase:241},{bank:NaN},{name:'storm'},{extra:0}])
    assert.throws(() => parseGrade({...frame,weather:{...frame.weather,...edits}}))
  assert.throws(() => parseGrade({...legacy,weather:frame.weather}))
})

const grid = { width:48,height:60,x:-6,y:-7.5,pitch:.25 }
const survey = { ...grid, version:1, path:'roofs-'+'a'.repeat(24)+'.bin' }
function roofBuffer() {
  // Open to the south of an awning ending at Y = 0.
  const a = new Uint16Array(grid.width * grid.height * 4)
  for (let i=0; i<a.length/4; i++) {
    const cell = i < grid.width*grid.height/2 ? [3,2.875,.25,1] : [0,-120,0,0]
    a.set(cell.map(v => T.DataUtils.toHalfFloat(v)),4*i)
  }
  return a.buffer
}

test('texture and ears agree at a south-facing eave and across a 180 degree turn', () => {
  const roofs = decodeRoofs(survey,roofBuffer())
  assert.deepEqual(roofs.sample(0,-.1),{top:3,under:2.875,light:.25,cover:1})
  assert.equal(roofs.sample(0,0).under,-120)
  assert.equal(roofs.sample(6,0),null)
  assert.equal(roofs.sample(0,-7.501),null)
  assert.equal(shelterAt(roofs,0,2,1.6).shelter,0)
  assert.equal(shelterAt(roofs,0,-2,1.6).shelter,1)
  assert.equal(shelterAt(roofs,0,-2,3.5).shelter,0)
  const a = shelterAt(roofs,0,-1,1.6), b = shelterAt(roofs,0,-1,1.6,Math.PI)
  assert.ok(a.eave>.45 && a.pan>.85 && b.pan<-.85)
  assert.equal(a.eave,b.eave)
  assert.throws(() => decodeRoofs(survey,roofBuffer().slice(4)))
  assert.throws(() => decodeRoofs({...survey,pitch:0},roofBuffer()))
})

test('drips follow exposed edges, remain fixed as we move and respect the instance budget', () => {
  const roofs = decodeRoofs(survey,roofBuffer())
  const edges = new Eaves(roofs,15)
  assert.equal(edges.sample(0,0),15)
  const version = edges.attr.version
  const initial = edges.attr.array.slice()
  for (let i=0; i<edges.count; i++) {
    assert.ok(edges.attr.getY(i)>0 && edges.attr.getY(i)<.125)
    assert.ok(edges.attr.getZ(i)>2.85 && edges.attr.getZ(i)<2.875)
    assert.equal(edges.attr.getW(i),0)
  }
  edges.sample(.02,.02)
  assert.equal(edges.attr.version,version)
  assert.equal(edges.sample(50,10),0)
  edges.sample(0,0)
  assert.deepEqual(edges.attr.array,initial)
})

function fixture(profile='high', load = async () => ({arrayBuffer:roofBuffer})) {
  const scene = new T.Scene()
  const renderer = {shadowMap:{},getDrawingBufferSize: v => v.set(800,600)}
  const data = {surfaces:[],lights:[],sky:grid,stone:{},rain:survey}
  const lighting = new Lighting(scene,renderer,data,{lamps:1,shadow:profile==='light'?1024:2048})
  const rain = new Rain(scene,data,lighting,profile,load)
  const camera = new T.PerspectiveCamera(67,4/3,.04,200)
  camera.position.set(0,1.7,-1.2)
  return {rain,lighting,camera,scene,data}
}

test('clear and overcast do not request a texture, and late rain never beats the latest choice', async () => {
  let loads = 0, resolve
  const { rain,scene,data } = fixture('high',() => {
    loads++
    return new Promise(done => { resolve = done })
  })
  const start = scene.children.length
  await rain.set('clear')
  await rain.set('overcast')
  assert.equal(loads,0)
  const ready = rain.set('downpour')
  assert.equal(rain.pending,true)
  await rain.set('clear')
  resolve({arrayBuffer:roofBuffer})
  assert.equal(await ready,false)
  assert.equal(scene.children.length,start)
  assert.equal(rain.pending,false)
  assert.ok(await rain.set('rain'))
  assert.equal(loads,1)
  assert.equal(scene.children.length,start+4)
  rain.release()
  assert.equal(scene.children.length,start)
  assert.equal(await rainRoofs({},()=>assert.fail()),null)
  await assert.rejects(rainRoofs({...data,rain:{...survey,path:'../roofs.bin'}},()=>assert.fail()))
})

test('a missing or broken atlas keeps the yard playable and can be retried', async () => {
  let fail = true
  const { rain,data } = fixture('light',async () => {
    if (fail) throw Error('Offline')
    return {arrayBuffer:roofBuffer}
  })
  delete data.rain
  assert.equal(await rain.set('after'),false)
  assert.match(rain.error.message,/PrepareRPG/)
  data.rain = survey
  assert.equal(await rain.set('rain'),false)
  assert.equal(rain.requested.name,'clear')
  fail = false
  assert.equal(await rain.set('rain'),true)
  assert.equal(rain.error,null)
  assert.equal(rain.drops.meshes.length,3)
  rain.release()
})

test('the four hours recover their authored lighting and pinned previews never move time', async () => {
  const {rain,lighting:l,camera} = fixture()
  const measure = () => [l.scene.fog.density,l.sun.intensity,l.ambient.intensity,l.sun.shadow.radius,
    l.dome.material.uniforms.storm.value,...l.sun.color,...l.scene.fog.color,...l.ambient.groundColor]
  for (const hour of Object.keys(hours)) {
    l.setHour(hour)
    rain.update(camera,0)
    const before = measure()
    assert.ok(await rain.set('passing'))
    rain.update(camera,84)
    assert.ok(l.sun.intensity < before[1] && l.scene.fog.density>before[0])
    assert.equal(rain.sound.surface,'cloth')
    assert.ok(rain.drops.meshes.every(m => m.visible))
    const saved = rain.clock
    rain.preview(weatherProfile('after'),7,() => {
      rain.update(camera,0)
      assert.equal(rain.clock.elapsed,7)
      assert.deepEqual(rain.drops.meshes.map(m=>m.visible),[false,false,false,true])
    })
    assert.equal(rain.clock,saved)
    assert.equal(rain.clock.elapsed,84)
    assert.throws(() => rain.preview(weatherProfile('rain'),12,() => {throw Error('lost')}))
    assert.equal(rain.clock,saved)
    await rain.set('clear')
    rain.update(camera,.1)
    assert.deepEqual(measure(),before)
    assert.ok(rain.drops.meshes.every(m => !m.visible))
  }
  rain.release()
  l.release()
})

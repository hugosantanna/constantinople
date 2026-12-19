import * as THREE from 'three'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'
import { Library, Actor } from '../Engine/actors.mjs'
import { BasketProp } from '../Engine/basket-prop.mjs'
import { BasketCarry } from '../Engine/basket-carry.mjs'

const el = s => document.querySelector(s)
const canvas = el('canvas'), action = el('#action'), state = el('#state'), time = el('#time')
let pt = new URLSearchParams(location.search).get('lang') === 'pt'
let seam = 2, playing = false, elapsed = .24, raf = null
const text = (a, b) => pt ? b : a
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true })
renderer.setPixelRatio(Math.min(2, devicePixelRatio))
renderer.shadowMap.enabled = true
renderer.shadowMap.type = THREE.PCFShadowMap
renderer.toneMapping = THREE.ACESFilmicToneMapping
renderer.toneMappingExposure = 1.14

const stage = new THREE.Scene()
stage.background = new THREE.Color(0x122528)
const camera = new THREE.PerspectiveCamera(35, 1, .01, 30)
const controls = new OrbitControls(camera, canvas)
controls.minDistance = .08
controls.maxDistance = 5
controls.maxPolarAngle = Math.PI / 2 + .14
const sky = new THREE.HemisphereLight(0xfff5df, 0x98aeb9, 1.45)
const sun = new THREE.DirectionalLight(0xffe8c9, 2.65)
sun.position.set(-1.6, 3, 1)
sun.castShadow = true
sun.shadow.mapSize.set(1536, 1536)
sun.shadow.normalBias = .00055
sun.shadow.bias = -.00011
sun.shadow.radius = 3
const back = new THREE.DirectionalLight(0xbfe8ff, 1.8)
back.position.set(1.8, 1.2, -2)
stage.add(sky, sun, sun.target, back)
const ground = new THREE.Mesh(new THREE.PlaneGeometry(20, 20),
  new THREE.MeshStandardMaterial({ color: 0x222a28, roughness: .96 }))
ground.rotation.x = -Math.PI / 2
ground.receiveShadow = true
stage.add(ground)
const library = await new Library().init()
await library.preload(['player', 'loaf', 'player_view'])
const actor = new Actor(library, 'player')
const arms = library.loaded.has('player_view') ? new Actor(library, 'player_view') : null
const pilot = new BasketCarry(stage, actor), hands = arms && new BasketCarry(stage, arms)
stage.add(actor.object)
if (arms) stage.add(arms.object)
const basket = new BasketProp(library)
stage.add(basket.object)
const settings = {
  still: ['Study the weave', 'Examinar o trançado'],
  roll: ['Quarter turn', 'Girar um quarto de volta'],
  tuck: ['Tuck the end', 'Prender a ponta'],
  tie: ['Tie the witness knot', 'Fazer o nó de prova'],
  cut: ['Remove the mark', 'Tirar a marca'],
  idle: ['At rest', 'Em pé'],
  walk: ['Walk', 'Andar'],
  run: ['Run', 'Correr']
}
if (actor.clips.carry_pick) settings.pick = ['Lift from a counter', 'Erguer do balcão']
if (actor.clips.carry_pass) settings.pass = ['Pass it up', 'Passar para cima']
if (hands?.available && arms.clips.carry_walk) settings.view = ['First person', 'Primeira pessoa']
const loads = {
  full: ['Three loaves', 'Três pães'],
  kept: ['Empty, knot intact', 'Vazia com o nó'],
  cut: ['Empty, knot removed', 'Vazia sem o nó']
}
const bench = () => ['still', 'roll', 'tuck', 'tie', 'cut'].includes(action.value)
function fill(select, map) {
  const value = select.value
  select.replaceChildren(...Object.entries(map).map(([key, title]) => new Option(text(...title), key)))
  if (map[value]) select.value = value
}
function language() {
  document.documentElement.lang = pt ? 'pt-BR' : 'en'
  document.title = el('h1').textContent = text('The Empty Basket', 'A cesta vazia')
  el('#lang').textContent = pt ? 'EN' : 'PT'
  el('#home').textContent = text('← Writing desk', '← Mesa de roteiro')
  el('#home').href = '/Story/editor.html' + (pt ? '?lang=pt' : '')
  el('[for=action]').textContent = text('Movement', 'Movimento')
  el('[for=state]').textContent = text('Load', 'Carga')
  el('[for=time]').textContent = text('Point in the movement', 'Momento do gesto')
  el('#play').textContent = playing ? text('Pause', 'Pausar') : text('Play', 'Reproduzir')
  el('#reset').textContent = text('Frame', 'Enquadrar')
  el('#left').textContent = text('Seam ↶', 'Costura ↶')
  el('#right').textContent = text('Seam ↷', 'Costura ↷')
  fill(action, settings)
  fill(state, loads)
}
function frame() {
  const detail = action.value === 'roll' || action.value === 'tuck'
  const first = action.value === 'view'
  stage.fog = bench() ? new THREE.Fog(0x102225, 1.15, 3.6) : new THREE.Fog(0x102225, 4.5, 7.8)
  controls.enabled = !first
  const point = detail ? [0, -.025, .016] : bench() ? [0, -.168, 0] : [-.11, .85, .06]
  const eye = detail ? [-.16, .115, .185] : bench() ? [-.77, .12, .43] : [-2.16, 1.41, 2.6]
  camera.position.fromArray(eye)
  controls.target.fromArray(point)
  camera.fov = first ? 67 : 35
  if (first) {
    camera.position.set(0, 0, 0)
    camera.lookAt(0, 0, 1)
  } else {
    camera.position.sub(controls.target).multiplyScalar(Math.max(1, 1 / camera.aspect)).add(controls.target)
    controls.update()
  }
  camera.updateProjectionMatrix()
  const c = sun.shadow.camera, r = bench() ? .34 : 1.26
  Object.assign(c, { left: -r, right: r, bottom: -r, top: r, near: .1, far: 8 })
  sun.target.position.fromArray(point)
  c.updateProjectionMatrix()
}

const counter = new THREE.Mesh(new THREE.BoxGeometry(.58, .04, .4),
  new THREE.MeshStandardMaterial({ color: 0x80523a, roughness: .88 }))
counter.position.set(-.31, .7, .55)
counter.castShadow = counter.receiveShadow = true
const leg = new THREE.BoxGeometry(.057, .68, .057)
for (const x of [-.24, .24]) for (const z of [-.15, .15]) {
  const support = new THREE.Mesh(leg, counter.material)
  support.castShadow = support.receiveShadow = true
  support.position.set(x, -.36, z)
  counter.add(support)
}
stage.add(counter)

const clip = () => ({ pick: 'carry_pick', pass: 'carry_pass' })[action.value]
function duration() {
  const id = action.value
  if (clip()) return actor.clips[clip()].seconds
  if (id === 'view') return arms.clips.carry_walk.seconds
  if (id === 'walk' || id === 'run') return (actor.clips['carry_' + id] ?? actor.clips['armed_' + id]).seconds
  return id === 'idle' ? (actor.clips.carry ?? actor.clips.ready).seconds : 1.8
}
function load() {
  return { loaves: state.value === 'full' ? 3 : 0, seam, tucked: action.value === 'tuck' || state.value !== 'full',
    marked: state.value === 'kept' }
}
function pose(dt = 0) {
  const id = action.value, first = id === 'view'
  const actorVisible = !bench() && !first
  actor.object.visible = actorVisible
  if (arms) arms.object.visible = first
  basket.object.visible = bench()
  ground.visible = !first
  ground.position.y = bench() ? -.337 : 0
  counter.visible = id === 'pick'
  const carry = load(), driver = first ? hands : pilot
  if (!actorVisible) pilot.hide()
  if (!first) hands?.hide()
  if (bench()) {
    basket.set(carry, id, elapsed)
  } else if (clip()) {
    pilot.hide()
    const at = actor.clips[clip()]
    const contact = at.contact ?? (id === 'pick' ? .8 : at.hold ?? at.seconds)
    const second = at.seconds * elapsed
    const hold = id === 'pick' ? Math.max(contact, second) : Math.min(contact, second)
    actor.setPose(clip(), hold)
    pilot.follow(0, carry, true)
    actor.setPose(clip(), second)
  } else {
    const walker = first ? arms : actor
    const gait = id === 'idle' ? '' : id === 'run' ? 'run' : 'walk'
    const style = walker.clips['carry_' + gait] || walker.clips['armed_' + gait]
    const speed = gait ? style.stride / style.seconds : 0
    // The stand samples both paused and moving poses by absolute phase.
    // Feeding the last time step lets the pendulum feel the walk.
    walker.phase = (elapsed + 1 - dt / (style?.seconds ?? 1)) % 1
    walker.elapsed = Math.max(0, elapsed * duration() - dt)
    if (!dt) driver.hide()
    driver.play(dt, { speed }, carry)
    if (!gait && !dt) {
      walker.elapsed = elapsed * duration()
      driver.play(0, {}, carry)
    }
  }
  renderer.render(stage, camera)
  const count = renderer.info.render
  const measure = first ? text('Depth', 'Distância') : text('Grip', 'Mão')
  const value = driver.prop?.object.position[first ? 'z' : 'y']
  el('#measure').textContent = bench() ?
    text('Handle 32 mm · drop 337 mm', 'Alça de 32 mm · altura de 337 mm') :
    measure + ' ' + Math.round(value * 1000) + ' mm · ' +
      (driver.angle * 180 / Math.PI).toFixed(1) + '°'
  el('#measure').title = count.triangles + ' △ · ' + count.calls
  time.value = Math.round(elapsed * 1000)
  return { triangles: count.triangles, calls: count.calls, clip: driver.actor.current,
    swing: driver.angle, visible: driver.visible, bench: basket.object.visible }
}
function reframe() {
  const w = canvas.clientWidth, h = canvas.clientHeight
  const first = action.value === 'view'
  const width = first ? Math.floor(Math.min(w, 16 * h / 9)) : w
  const height = first ? Math.floor(Math.min(h, 9 * w / 16)) : h
  camera.aspect = width / height
  renderer.setSize(w, h, false)
  canvas.style.clipPath = first ? 'inset(' + (h-height)/2 + 'px ' + (w-width)/2 + 'px)' : ''
  renderer.setViewport((w - width) / 2, (h - height) / 2, width, height)
  el('footer').textContent = first ? text('First-person camera · 16∶9 · 67°', 'Câmera em primeira pessoa · 16∶9 · 67°') :
    text('Drag to orbit. Scroll to inspect a binding. This is an original prop study for Zoe’s trial.',
      'Arraste para girar. Use a roda para ver uma amarração de perto. Estudo original para o teste de Zoé.')
  frame()
  pose()
}
function select() {
  const id = action.value
  state.disabled = ['roll', 'tuck', 'cut', 'tie'].includes(id)
  if (id === 'tie' || id === 'pass') state.value = 'kept'
  if (id === 'cut') state.value = 'cut'
  if (id === 'roll' || id === 'tuck' || id === 'pick') state.value = 'full'
  if (id === 'roll' || id === 'tuck') seam = 0
  if (id === 'idle' || id === 'walk' || id === 'view') seam = 2
  el('#left').disabled = el('#right').disabled = state.value === 'cut'
  reframe()
}
function playback(run) {
  cancelAnimationFrame(raf)
  playing = run
  el('#play').textContent = run ? text('Pause', 'Pausar') : text('Play', 'Reproduzir')
  if (!run) return
  let last = performance.now()
  function step(now) {
    const dt = THREE.MathUtils.clamp((now - last) / 1000, 0, .095)
    elapsed = (elapsed + dt / duration()) % 1
    pose(dt)
    last = now
    raf = requestAnimationFrame(step)
  }
  raf = requestAnimationFrame(step)
}
language()
reframe()
el('#loading').hidden = true
action.onchange = select
state.onchange = () => {
  el('#left').disabled = el('#right').disabled = state.value === 'cut'
  pose()
}
el('#left').onclick = () => { seam = (seam + 3) % 4; pose() }
el('#right').onclick = () => { seam = (seam + 1) % 4; pose() }
el('#lang').onclick = () => { pt = !pt; language(); reframe() }
el('#reset').onclick = reframe
el('#play').onclick = () => playback(!playing)
time.oninput = () => { playback(false); elapsed = time.valueAsNumber / 1000; pose() }
controls.addEventListener('change', () => renderer.render(stage, camera))
new ResizeObserver(reframe).observe(canvas)
window.basketPreview = {
  actions: Object.keys(settings),
  report(id, fill, moment) {
    playback(false)
    action.value = id
    state.value = fill
    elapsed = moment
    select()
    return pose()
  }
}

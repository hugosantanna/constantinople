import * as THREE from 'three'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'
import { Actor, weaponPose } from './actors.mjs'
import { Dyes } from './dyes.mjs'
import { equip } from '../Characters/fittings.mjs'
import { Concession } from './release.mjs'
import { softBox } from './display.mjs'
import { clamp } from './ground.mjs'

const standing = ['ready','guard','armed_walk','armed_run','attack','heavy','hit','yield','dodge']
const look = new THREE.Vector3()
const TAU = Math.PI * 2
const pi = Math.PI

export function availableProps(asset, clip, assets) {
  const meta = asset.clips?.[clip]
  if (meta?.props) return meta.props.filter(id => Object.hasOwn(assets, id))
  if (asset.clips?.shove) return []
  if (clip.startsWith('staff_')) return ['staff']
  if (!standing.includes(clip)) return []
  return Object.keys(assets).filter(id => assets[id].kind === 'weapon')
}

export const studioLights = {
  silk: { key: '#ffead0', rim: '#a9dcff', sky: '#fff0dd', floor: '#797981', power: 2.84, fill: 1.03, edge: 2.8, ev: 1.1, angle: -36, pitch: 33 },
  market: { key: '#fff1de', rim: '#fff2c8', sky: '#d7eaff', floor: '#be9469', power: 3.85, fill: 1.62, edge: 1.35, ev: 1.07, angle: 38, pitch: 51 },
  lamp: { key: '#ffa658', rim: '#8ac0ff', sky: '#c2d2f5', floor: '#bc8e69', power: 3.5, fill: .47, edge: 1.88, ev: 1.03, angle: -51, pitch: 4 },
  form: { key: '#f9fafb', rim: '#ffffff', sky: '#f3f7ff', floor: '#333333', power: 3.1, fill: .7, edge: 3.2, ev: 1.04, angle: 62, pitch: 28 }
}

function turntable(scene) {
  const group = new THREE.Group()
  const ground = new THREE.Mesh(new THREE.CircleGeometry(2.4, 144),
    new THREE.ShadowMaterial({ opacity: .38, transparent: true, depthWrite: false }))
  ground.rotation.x = -pi/2
  ground.receiveShadow = true
  group.add(ground)
  const line = new THREE.LineBasicMaterial({ color: 0xd4b284, transparent: true, opacity: .34 })
  for (const radius of [.68, .715]) {
    const points = Array.from({ length: 144 }, (_, i) => new THREE.Vector3(
      radius * Math.cos(i * TAU / 144), .002, radius * Math.sin(i * TAU / 144)))
    group.add(new THREE.LineLoop(new THREE.BufferGeometry().setFromPoints(points), line))
  }
  const ticks = []
  for (let i = 0; i < 72; i++) {
    const dir = new THREE.Vector3(Math.cos(i * TAU / 72), .003, Math.sin(i * TAU / 72))
    ticks.push(dir.clone().multiplyScalar(i % 9 ? .70 : .68), dir.multiplyScalar(.715))
  }
  group.add(new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints(ticks), line))
  scene.add(group)
  return group
}

export class Atelier {
  constructor(canvas, library) {
    this.library = library
    this.canvas = canvas
    const renderer = this.renderer = new THREE.WebGLRenderer({
      canvas, antialias: true, alpha: true, powerPreference: 'high-performance'
    })
    renderer.shadowMap.enabled = true
    renderer.shadowMap.type = THREE.PCFShadowMap
    renderer.toneMapping = THREE.ACESFilmicToneMapping
    this.scene = new THREE.Scene()
    this.concession = new Concession(this.scene)
    this.camera = new THREE.PerspectiveCamera(33, 1, .003, 30)
    this.orbit = new OrbitControls(this.camera, canvas)
    this.orbit.enableDamping = true
    this.orbit.dampingFactor = .16
    this.orbit.minDistance = .09
    this.orbit.maxDistance = 12
    this.orbit.addEventListener('change', () => { this.dirty = true })
    this.orbit.addEventListener('start', () => { this.turning = false; this.moved = true })
    this.rig = softBox(this.scene, renderer)
    const { key } = this.rig
    key.castShadow = true
    key.shadow.mapSize.setScalar(2048)
    Object.assign(key.shadow.camera, { left: -1.9, right: 1.9, top: 1.9, bottom: -1.9, near: .12, far: 12 })
    key.shadow.camera.updateProjectionMatrix()
    key.shadow.bias = -.00015
    key.shadow.normalBias = .0017
    key.shadow.radius = 4.8
    this.floor = turntable(this.scene)
    this.light = { ...studioLights.silk }
    this.illuminate()
    this.flags = { rig: false, wire: false, marks: true }
    this.equipment = { armor: 'linen', accessory: 'none' }
    this.turning = false
    this.playing = true
    this.loop = true
    this.speed = 1
    this.serial = 0
    this.resize()
    this.observer = new ResizeObserver(() => this.resize())
    this.observer.observe(canvas.parentElement)
  }

  illuminate() {
    const { key, rim, sky } = this.rig
    const { power, fill, edge, ev, angle, pitch } = this.light
    key.color.set(this.light.key)
    key.intensity = power
    const turn = angle * pi / 180
    key.position.setFromSphericalCoords(4, pi/2 - pitch * pi / 180, turn)
    key.target.position.set(0, this.actor && !this.hands ? .91 : 0, 0)
    key.position.add(key.target.position)
    key.target.updateMatrixWorld()
    sky.color.set(this.light.sky)
    sky.groundColor.set(this.light.floor)
    sky.intensity = fill
    rim.color.set(this.light.rim)
    rim.intensity = edge
    rim.position.setFromSphericalCoords(4, pi * .35, turn + pi)
    this.renderer.toneMappingExposure = ev
    this.dirty = true
  }

  resize() {
    const width = Math.max(1, this.canvas.parentElement.clientWidth)
    const height = Math.max(1, this.canvas.parentElement.clientHeight)
    this.camera.aspect = width / height
    this.camera.updateProjectionMatrix()
    this.renderer.setPixelRatio(Math.min(2, devicePixelRatio))
    this.renderer.setSize(width, height, false)
    if (this.model && !this.moved) this.frame(this.framing)
    this.dirty = true
  }

  unload() {
    this.concession.clear()
    if (this.skeleton) {
      this.skeleton.removeFromParent()
      this.skeleton.dispose()
    }
    if (this.dyes) this.dyes.release()
    if (this.actor) this.actor.release()
    this.model?.removeFromParent()
    this.skeleton = this.actor = this.model = this.dyes = null
  }

  async choose(id, source) {
    const serial = ++this.serial
    const lib = this.library
    const gltf = await lib.load(id)
    if (!gltf) throw Error(id)
    if (serial !== this.serial) return false
    this.unload()
    this.id = id
    this.meta = gltf.descriptor
    this.hands = this.meta.kind === 'view'
    this.turning = false
    this.time = 0
    this.clip = this.prop = null
    if (this.meta.clips) {
      this.actor = new Actor(lib, id)
      this.model = this.actor.object
      this.dyes = new Dyes(this.model, source)
      this.dress()
      this.skeleton = new THREE.SkeletonHelper(this.model)
      this.skeleton.material.depthTest = false
      this.skeleton.material.transparent = true
      this.skeleton.material.opacity = .84
      this.skeleton.renderOrder = 99
      this.scene.add(this.skeleton)
    } else {
      this.model = lib.copy(id)
      if (['staff', 'sword', 'baton'].includes(id)) this.model.rotation.z = -.38
      if (['loaf', 'figs'].includes(id)) this.model.rotation.x = .54
      const bounds = new THREE.Box3().setFromObject(this.model)
      this.model.position.sub(bounds.getCenter(new THREE.Vector3()))
      this.size = bounds.getSize(new THREE.Vector3())
    }
    this.scene.add(this.model)
    this.setFlags()
    this.illuminate()
    return true
  }

  dress(patch = {}) {
    if (!this.actor || !['player', 'player_view'].includes(this.id)) return
    for (const [slot, ids] of Object.entries({ armor: ['linen','quilted'], accessory: ['none','wraps','sash'] })) {
      if (ids.includes(patch[slot])) this.equipment[slot] = patch[slot]
    }
    this.worn = equip(this.actor, this.equipment)
    this.setFlags()
  }

  setFlags() {
    if (this.skeleton) this.skeleton.visible = this.flags.rig
    this.floor.visible = Boolean(this.actor && !this.hands && this.flags.marks && !this.action?.line)
    this.model?.traverse(part => {
      if (part.isMesh) part.material.wireframe = this.flags.wire
    })
    this.dirty = true
  }

  start(clip, prop, time = 0) {
    if (!this.actor) return
    const used = weaponPose(this.meta.clips, clip, prop)
    this.clip = this.meta.clips[used] ? used : 'idle'
    this.prop = prop
    this.action = this.meta.clips[this.clip]
    this.actor.item(prop)
    this.setFlags()
    this.seek(time)
  }

  seek(time) {
    if (!this.actor) return
    this.time = clamp(time, 0, this.action.seconds)
    this.actor.setPose(this.clip, this.time)
    this.concession.update(this.actor)
    this.dirty = true
  }

  frame(name = 'body') {
    if (!this.model) return
    this.framing = name
    this.moved = false
    const camera = this.camera, orbit = this.orbit
    const height = this.meta.height || 1.68
    const width = camera.aspect
    orbit.enabled = !(this.hands && name === 'eyes')
    camera.fov = orbit.enabled ? 30 : 67
    const f = 2 * Math.tan(pi * camera.fov / 360)
    const direction = new THREE.Vector3(.34, .07, 1)
    let size = Math.max(height, .79/width) * (this.canvas.clientHeight < 490 ? 1.39 : 1.32)
    const target = orbit.target
    target.set(0, height * .50, 0)
    if (!this.actor) {
      target.set(0, 0, 0)
      size = 1.26 * Math.max(this.size.x / width, this.size.y) + this.size.z * .34
      direction.set(.21, .24, 1)
    } else if (!orbit.enabled) {
      camera.position.set(0, 0, 0)
      camera.rotation.set(0, pi, 0)
    } else if (name === 'face' || name === 'bust') {
      this.actor.eyes?.getWorldPosition(look)
      target.set(look.x, look.y - (name === 'face' ? .024 : .24), look.z)
      size = name === 'face' ? Math.max(.385, .285/width) : Math.max(.92, .73/width)
      direction.set(.27, .04, 1)
    } else if (name === 'grip') {
      const locator = this.action?.socket === 'item' ? this.actor.socket : this.actor.grip
      locator?.getWorldPosition(target)
      size = Math.max(.58, .64/width)
      direction.set(-.8, .62, 1)
    } else if (name === 'feet') {
      target.set(0, .215 * height, 0)
      size = Math.max(.53 * height, .48 / width)
      direction.set(1, .26, .55)
    } else if (this.hands) {
      target.set(0, -.14, .38)
      size = Math.max(1, .83 / width)
      direction.set(.73, .22, -1)
    } else {
      if (this.action?.line) {
        // The lowered tablet reaches two metres below the gallery.
        target.set(0, -.23, .18)
        size = Math.max(4.55, 1.15 / width)
      }
      if (name === 'side') direction.set(1, .013, 0)
      else if (name === 'back') direction.set(-.25, .042, -1)
    }
    if (orbit.enabled) {
      orbit.minDistance = Math.min(.1, size / 3)
      orbit.maxDistance = Math.max(4, size * 5)
      camera.position.copy(target).addScaledVector(direction.normalize(), size / f)
      // Flush any pending drag before applying the new framing.
      orbit.enableDamping = false
      orbit.update()
      orbit.enableDamping = true
    }
    camera.updateProjectionMatrix()
    this.dirty = true
  }

  paint(dt = 0) {
    if (!this.model) return
    if (this.actor && this.playing && dt > 0) {
      let next = this.time + dt * this.speed
      if (next >= this.action.seconds) {
        if (this.loop) next %= this.action.seconds
        else { next = this.action.seconds; this.playing = false }
      }
      this.seek(next)
    }
    if (this.orbit.enabled) {
      this.orbit.autoRotate = this.turning
      this.orbit.autoRotateSpeed = 1.65
      this.orbit.update(dt)
    }
    if (!this.dirty) return
    this.renderer.render(this.scene, this.camera)
    this.dirty = false
  }

  portrait(id) {
    const actor = new Actor(this.library, id)
    const scene = new THREE.Scene()
    const r = this.renderer
    const camera = new THREE.PerspectiveCamera(30, 1, .03, 4)
    const y = actor.actor.height - .17
    camera.position.set(.22, y + .04, .945)
    camera.lookAt(0, y, 0)
    actor.setPose('idle', .28)
    scene.environment = this.scene.environment
    scene.environmentIntensity = .44
    const light = new THREE.DirectionalLight(0xfff3da, 2.43)
    light.position.set(-3, 5, 4)
    scene.add(actor.object, light, new THREE.HemisphereLight(0xffefd8, 0x7398bd, 1.25))
    const icon = document.createElement('canvas')
    const extent = icon.width = icon.height = 120
    const dim = Math.min(extent, this.canvas.width, this.canvas.height)
    const vp = r.getViewport(new THREE.Vector4())
    const factor = r.getPixelRatio(), exposure = r.toneMappingExposure
    try {
      // Reuse the small corner of the existing back buffer. Restore the
      // active camera before the next browser frame.
      r.toneMappingExposure = 1.11
      r.setViewport(0, 0, dim / factor, dim / factor)
      r.render(scene, camera)
      icon.getContext('2d').drawImage(this.canvas, 0, this.canvas.height - dim, dim, dim, 0, 0, extent, extent)
    } finally {
      r.toneMappingExposure = exposure
      r.setViewport(vp)
      actor.release()
      this.dirty = true
      this.paint()
    }
    return icon
  }

  capture() {
    this.dirty = true
    this.paint()
    return new Promise(resolve => this.canvas.toBlob(resolve))
  }

  release() {
    ++this.serial
    this.unload()
    this.observer.disconnect()
    this.orbit.dispose()
    this.floor.traverse(node => { node.geometry?.dispose(); node.material?.dispose() })
    this.rig.key.shadow.dispose()
    this.rig.target.dispose()
    this.library.release()
    this.renderer.dispose()
  }
}

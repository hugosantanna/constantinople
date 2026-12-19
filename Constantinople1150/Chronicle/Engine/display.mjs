import * as THREE from 'three'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js'

export function softBox(scene, renderer) {
  const environment = new RoomEnvironment()
  const pmrem = new THREE.PMREMGenerator(renderer)
  const target = pmrem.fromScene(environment, .035)
  environment.dispose()
  pmrem.dispose()
  scene.environment = target.texture
  scene.environmentIntensity = .35
  const sky = new THREE.HemisphereLight(0xffefd2, 0x7b879b, 1.07)
  const key = new THREE.DirectionalLight(0xffeed8, 2.6)
  key.position.set(-2.5, 3, 4)
  const rim = new THREE.DirectionalLight(0xd4e6ff, 2.35)
  rim.position.set(2, 3, -2.5)
  scene.add(sky, key, rim)
  return { target, sky, key, rim }
}

export class Display {
  constructor() {
    const renderer = new THREE.WebGLRenderer({ alpha: true, antialias: true, powerPreference: 'high-performance' })
    renderer.toneMapping = THREE.ACESFilmicToneMapping
    this.renderer = renderer
    this.canvas = renderer.domElement
    this.scene = new THREE.Scene()
    this.camera = new THREE.PerspectiveCamera(30, 1, .001, 24)
    this.lights = softBox(this.scene, renderer)
    this.controls = new OrbitControls(this.camera, this.canvas)
    this.controls.enablePan = false
    this.controls.enableDamping = true
    this.controls.dampingFactor = .16
    this.controls.addEventListener('change', () => { this.dirty = true })
    this.controls.addEventListener('start', () => { this.auto = false })
    this.pivot = new THREE.Group()
    this.scene.add(this.pivot)
    this.observer = new ResizeObserver(() => this.resize())
    this.visible = false
  }

  show(el, library, id, alt, auto = false) {
    this.hide()
    this.visible = true
    this.auto = auto
    this.model = library.copy(id)
    const obj = this.model
    if (['staff', 'sword', 'baton'].includes(id)) obj.rotation.z = -1.02
    else if (id === 'loaf' || id === 'figs') obj.rotation.x = .79
    else if (id === 'board') obj.rotation.x = -.24
    else if (id.startsWith('selvedge')) obj.rotation.z = -.13
    const bounds = new THREE.Box3().setFromObject(obj)
    obj.position.sub(bounds.getCenter(new THREE.Vector3()))
    const size = bounds.getSize(new THREE.Vector3())
    this.size = size
    this.pivot.rotation.set(0, 0, 0)
    this.pivot.add(obj)
    this.camera.position.set(.035, .04, 1)
    this.controls.target.set(0, 0, 0)
    this.controls.update()
    this.canvas.setAttribute('aria-label', alt || id)
    this.canvas.setAttribute('role', 'img')
    el.append(this.canvas)
    this.container = el
    this.observer.observe(el)
    this.dirty = true
    this.resize()
  }

  resize() {
    if (!this.visible) return
    const w = this.container.clientWidth, h = this.container.clientHeight
    if (w < 1 || h < 1) return
    this.renderer.setPixelRatio(Math.min(2, devicePixelRatio))
    this.renderer.setSize(w, h, false)
    this.camera.aspect = w / h
    const f = this.size, stretch = Math.max(f.x / this.camera.aspect, f.y, .01)
    const dist = 1.95 * stretch + f.z * .62
    this.camera.position.normalize().multiplyScalar(dist)
    this.controls.minDistance = dist * .21
    this.controls.maxDistance = dist * 2.6
    this.camera.far = Math.max(3, dist * 4)
    this.camera.updateProjectionMatrix()
    this.dirty = true
  }

  paint(dt) {
    if (!this.visible) return
    this.controls.update()
    if (this.auto) {
      this.pivot.rotation.y = Math.sin(performance.now() * .00068) * .21
      this.dirty = true
    }
    if (this.dirty) this.renderer.render(this.scene, this.camera)
    this.dirty = false
  }

  hide() {
    this.observer.disconnect()
    this.canvas.remove()
    this.pivot.clear()
    this.visible = false
  }

  release() {
    this.hide()
    this.lights.target.dispose()
    this.controls.dispose()
    this.renderer.dispose()
  }
}

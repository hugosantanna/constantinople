import * as THREE from 'three'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js'
import { Actor, weaponPose } from './actors.mjs'
import { costume } from './costume.mjs'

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

// Project the extremes of the complete breathing cycle into the camera basis.
// For each axis the opposing edges give two lower bounds on distance. Meeting
// them halfway fits the weapon without shrinking the actor to a distant dot.
export function fitFigure(points, direction, fov, aspect) {
  const forward = direction.clone().normalize()
  const right = new THREE.Vector3().crossVectors(new THREE.Vector3(0, 1, 0), forward).normalize()
  const up = new THREE.Vector3().crossVectors(forward, right)
  const vertical = .92 * Math.tan(fov * Math.PI / 360)
  const frame = (axis, tangent) => {
    let lo = -Infinity, hi = -Infinity
    for (const p of points) {
      const depth = p.dot(forward)
      const projected = p.dot(axis) / tangent
      lo = Math.max(lo, depth - projected)
      hi = Math.max(hi, depth + projected)
    }
    return { distance: (lo + hi) * .5, center: (hi - lo) * tangent * .5 }
  }
  const x = frame(right, vertical * aspect), y = frame(up, vertical)
  const distance = Math.max(x.distance, y.distance)
  const target = right.multiplyScalar(x.center).addScaledVector(up, y.center)
  return { target, position: forward.multiplyScalar(distance).add(target), distance }
}

function outline(actor) {
  const points = []
  const h = actor.actor.height
  for (const y of [-.5, .5]) for (const z of [-.17,.17]) for (const x of [-.15,.15]) {
    points.push(new THREE.Vector3(x, y*h, z))
  }
  for (const z of [-.36,.32]) for (const x of [-.43,.43]) points.push(new THREE.Vector3(x, .23, z))
  if (actor.prop) {
    const box = new THREE.Box3()
    for (let i=0; i<12; i++) {
      actor.setPose(actor.current, i * actor.clips[actor.current].seconds / 12)
      actor.prop.traverse(mesh => {
        if (!mesh.isMesh) return
        if (!mesh.geometry.boundingBox) mesh.geometry.computeBoundingBox()
        box.copy(mesh.geometry.boundingBox)
        for (const x of [box.min.x, box.max.x]) for (const y of [box.min.y, box.max.y])
          for (const z of [box.min.z, box.max.z]) points.push(new THREE.Vector3(x,y,z).applyMatrix4(mesh.matrixWorld))
      })
    }
    actor.setPose(actor.current, .3)
  }
  return points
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
    this.model = library.copy(id)
    const obj = this.model
    if (['staff', 'sword', 'baton'].includes(id)) obj.rotation.z = -1.02
    else if (id === 'loaf' || id === 'figs') obj.rotation.x = .79
    else if (id === 'board') obj.rotation.x = -.24
    else if (id.startsWith('selvedge')) obj.rotation.z = -.13
    const bounds = new THREE.Box3().setFromObject(obj)
    obj.position.sub(bounds.getCenter(new THREE.Vector3()))
    const size = bounds.getSize(new THREE.Vector3())
    this.attach(el, obj, size, alt || id, auto)
  }

  showPlayer(el, library, alt, equipment, shade, animate) {
    this.hide()
    this.wearer = new Actor(library, 'player')
    this.model = this.wearer.object
    this.motion = animate
    const h = this.wearer.actor.height
    this.model.position.y = -h * .5
    this.clothes(equipment, shade)
    this.attach(el, this.model, new THREE.Vector3(1.17, h*1.035, .72), alt, false)
    this.turn(.39)
  }

  clothes(equipment, shade, showWeapon = true) {
    const actor = this.wearer
    if (!actor) return
    costume(actor, equipment, shade)
    const weapon = showWeapon ? equipment.weapon : null
    const reframe = !this.outline || actor.equipped !== weapon
    actor.item(weapon)
    const pose = weaponPose(actor.clips, weapon ? 'ready' : 'idle', weapon)
    actor.setPose(pose, .3)
    actor.elapsed = .3
    if (reframe) {
      this.outline = outline(actor)
      if (this.visible) this.resize()
    }
    this.dirty = true
  }

  turn(angle) {
    this.controls.enableDamping = false
    this.controls.update()
    this.controls.enableDamping = true
    this.controls.target.set(0, 0, 0)
    this.camera.position.set(Math.sin(angle), .035, Math.cos(angle))
    this.resize()
    this.controls.update()
    this.dirty = true
  }

  attach(el, obj, size, alt, auto) {
    this.visible = true
    this.auto = auto
    this.size = size
    this.pivot.rotation.set(0, 0, 0)
    this.pivot.add(obj)
    this.camera.position.set(.035, .04, 1)
    this.controls.target.set(0, 0, 0)
    this.controls.update()
    this.canvas.setAttribute('aria-label', alt)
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
    let dist = 1.95 * stretch + f.z * .62
    if (this.wearer && this.outline) {
      const dir = this.camera.position.clone().sub(this.controls.target)
      if (dir.lengthSq() < .01) dir.set(.38, .035, 1)
      const pose = fitFigure(this.outline, dir, this.camera.fov, this.camera.aspect)
      this.camera.position.copy(pose.position)
      this.controls.target.copy(pose.target)
      dist = pose.distance
    } else this.camera.position.normalize().multiplyScalar(dist)
    this.controls.minDistance = dist * .21
    this.controls.maxDistance = dist * 2.6
    this.camera.far = Math.max(3, dist * 4)
    this.camera.updateProjectionMatrix()
    this.dirty = true
  }

  paint(dt) {
    if (!this.visible) return
    this.controls.update()
    if (this.wearer && this.motion) {
      this.wearer.play(dt, { weapon: this.wearer.equipped })
      this.dirty = true
    }
    if (this.auto) {
      this.pivot.rotation.y = Math.sin(performance.now() * .00068) * .21
      this.dirty = true
    }
    if (this.dirty) this.renderer.render(this.scene, this.camera)
    this.dirty = false
  }

  hide() {
    this.observer.disconnect()
    this.wearer?.release()
    this.wearer = null
    this.outline = null
    this.model = null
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

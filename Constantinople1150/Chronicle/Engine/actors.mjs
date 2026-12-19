import * as THREE from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { clone } from 'three/addons/utils/SkeletonUtils.js'
import { clamp, distance, bearing, turn } from './ground.mjs'
import { toWorld } from './assets.mjs'
import { FootContact } from './contact.mjs'
import { Concession } from './release.mjs'
import { performance as witnessLine, present, witnesses } from './witnesses.mjs'
import { fittingIds } from '../Characters/fittings.mjs'
import { costume } from './costume.mjs'
import { PortraitLight } from './portrait-light.mjs'

const castRoot = '/assets/characters/'
const handItems = new Set(['staff', 'sword', 'baton'])
const inHand = id => id?.startsWith('selvedge') ? 'show_tape' : 'show_' + id
const yawFlip = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), Math.PI)
const up = new THREE.Vector3(0, 1, 0)
const from = new THREE.Vector3(), to = new THREE.Vector3()
const lamplight = new THREE.Color(0xffc480)
const reflectingWall = new THREE.Color(0xffefdd)

export function weaponPose(clips, name, weapon) {
  return weapon === 'staff' && clips['staff_' + name] ? 'staff_' + name : name
}

// A held object pins both arms. Sample the facial bones independently so
// the speaker can finish a phrase, glance and blink without moving the grip.
function facialTracks(root, clip) {
  return clip.tracks.flatMap(track => {
    const [bone, property] = track.name.split('.')
    if (!/^(chin|lip_(upper|lower)(_[lr])?|(brow|crease|cheek|globe|lid)_[lr])$/.test(bone)) return []
    const target = root.getObjectByName(bone)?.[property]
    if (!target || !['position', 'quaternion'].includes(property)) return []
    const sample = track.createInterpolant()
    return [seconds => target.fromArray(sample.evaluate(seconds))]
  })
}

export class Library {
  constructor() {
    this.loaded = new Map()
    this.wait = new Map()
    this.loader = new GLTFLoader()
    this.portraits = new PortraitLight()
  }

  async init() {
    const index = await fetch(castRoot + 'manifest.json')
    if (!index.ok) throw Error('The cast is missing. Run Develop.cmd PrepareRPG.')
    const manifest = await index.json()
    if (manifest.up !== '+Y' || manifest.forward !== '+Z' || manifest.unit !== 'metre') throw Error('Unsupported cast axes')
    this.assets = manifest.assets
    return this
  }

  async load(id) {
    if (!Object.hasOwn(this.assets, id)) return null
    if (this.wait.has(id)) return this.wait.get(id)
    const descriptor = this.assets[id]
    const future = this.loader.loadAsync(castRoot + descriptor.file + '?build=' + descriptor.sha256.slice(0, 12))
      .then(gltf => {
        const source = { ...gltf, descriptor }
        source.scene.traverse(part => {
          if (!part.isMesh) return
          part.castShadow = descriptor.kind !== 'view'
          part.receiveShadow = descriptor.kind !== 'view'
          part.frustumCulled = !part.isSkinnedMesh
          const mat = part.material
          if (mat.map) mat.map.anisotropy = 4
          if (mat.normalMap) mat.normalMap.anisotropy = 2
        })
        this.portraits.mount(source)
        this.loaded.set(id, source)
        return source
      })
    this.wait.set(id, future)
    return future
  }

  async preload(ids, progress) {
    let completed = 0
    await Promise.all(ids.map(async id => {
      await this.load(id)
      progress?.(++completed / ids.length)
    }))
  }

  copy(id) {
    const source = this.loaded.get(id)
    if (!source) throw Error('Unknown cast item ' + id)
    const skinned = source.animations.length > 0 || source.descriptor.kind === 'fitting'
    const object = skinned ? clone(source.scene) : source.scene.clone()
    object.name = id
    return object
  }

  release() {
    const dispose = new Set()
    for (const { scene } of this.loaded.values()) scene.traverse(o => {
      if (!o.isMesh) return
      dispose.add(o.geometry)
      dispose.add(o.material)
      for (const value of Object.values(o.material)) if (value?.isTexture) dispose.add(value)
    })
    for (const resource of dispose) resource.dispose()
    this.loaded.clear()
    this.wait.clear()
  }
}

// Attack poses are fitted on both sides of the authored contact instant. The
// staff and the faster baton can share a clip without moving its impact frame.
export function motionTime(clip, action) {
  if (!action?.duration) return 0
  const t = clamp(action.elapsed, 0, action.duration)
  if (!clip.contact || !action.contact) return t / action.duration * clip.seconds
  return t <= action.contact ? t * clip.contact / action.contact :
    clip.contact + (t - action.contact) * (clip.seconds - clip.contact) / (action.duration - action.contact)
}

export class Actor {
  constructor(library, id) {
    this.library = library
    this.id = id
    const source = library.loaded.get(id)
    this.object = library.copy(id)
    this.actor = source.descriptor
    this.clips = this.actor.clips
    this.mixer = new THREE.AnimationMixer(this.object)
    this.actions = {}
    this.items = new Map()
    this.expression = {}
    this.grip = this.object.getObjectByName('grip_r')
    this.socket = this.object.getObjectByName('item')
    this.eyes = this.object.getObjectByName('eyes')
    for (const clip of source.animations) {
      const action = this.mixer.clipAction(clip)
      action.paused = true
      action.setLoop(THREE.LoopOnce, 1)
      action.clampWhenFinished = true
      this.actions[clip.name] = action
      if (this.socket && (clip.name === 'idle' || clip.name === 'talk')) {
        this.expression[clip.name] = facialTracks(this.object, clip)
      }
    }
    this.setPose('idle', 0)
    this.elapsed = (id.charCodeAt(0) % 5) * .54
    this.phase = 0
  }

  item(id) {
    if (this.equipped === id) return
    if (this.cord) this.cord.visible = false
    if (this.prop) this.prop.visible = false
    this.equipped = null
    this.prop = null
    const socket = handItems.has(id) ? this.grip : this.socket
    if (!id || !socket || !this.library.loaded.has(id)) return
    if (!this.items.has(id)) {
      const item = this.library.copy(id)
      if (this.actor.kind === 'view') item.traverse(o => { o.castShadow = o.receiveShadow = false })
      socket.add(item)
      this.items.set(id, item)
    }
    this.prop = this.items.get(id)
    this.prop.visible = true
    this.equipped = id
  }

  // The tablet and the paying-out hand each have their own animated
  // attachment. Join them after the mixer, including when scrubbing backwards.
  drawCord(line) {
    if (this.cord) this.cord.visible = false
    if (!line || !this.prop) return
    const top = this.object.getObjectByName(line.start)
    const bottom = this.prop.getObjectByName(line.end)
    if (!top || !bottom) return
    if (!this.cord) {
      this.cord = new THREE.Mesh(new THREE.CylinderGeometry(1, 1, 1, 8),
        new THREE.MeshStandardMaterial({ color: 0xcaa060, roughness: .94 }))
      this.cord.name = 'Tablet thread'
      this.cord.receiveShadow = true
      this.object.add(this.cord)
    }
    this.object.worldToLocal(top.getWorldPosition(from))
    this.object.worldToLocal(bottom.getWorldPosition(to))
    const length = from.distanceTo(to)
    if (length < .0001) return
    this.cord.position.lerpVectors(from, to, .5)
    this.cord.quaternion.setFromUnitVectors(up, from.sub(to).normalize())
    this.cord.scale.set(line.radius, length, line.radius)
    this.cord.visible = true
    this.cord.updateMatrixWorld()
  }

  at(pos, heading = pos.a) {
    toWorld(pos, this.object.position)
    this.object.rotation.set(0, Math.PI / 2 - heading, 0)
    return this
  }

  // Exact-time sampling is shared by the editor, duel and performance checks.
  setPose(name, seconds, fade = 0) {
    if (!this.actions[name]) name = 'idle'
    if (this.current !== name) {
      const current = this.actions[name]
      if (this.previous) this.previous.stop()
      this.previous = this.actions[this.current] || null
      this.current = name
      current.reset()
      current.paused = true
      current.play()
      this.fade = this.previous ? fade : 0
      this.cross = this.fade
    }
    const current = this.actions[name]
    current.time = clamp(seconds, 0, current.getClip().duration)
    if (this.previous && this.cross > 0 && fade > 0) {
      const u = this.cross / this.fade
      const w = u * u * (3 - 2 * u)
      this.previous.setEffectiveWeight(w)
      current.setEffectiveWeight(1 - w)
    } else {
      if (this.previous) this.previous.stop()
      this.previous = null
      current.setEffectiveWeight(1)
    }
    this.mixer.update(0)
    this.object.updateMatrixWorld(true)
    this.drawCord(this.clips[name]?.line)
  }

  play(dt, { speed = 0, reverse = false, weapon, motion, speak, pose, steady = false } = {}) {
    let next = weapon && this.clips.ready ? 'ready' : 'idle'
    let fade = .16, sec = null
    if (this.line !== speak?.node) {
      this.line = speak?.node
      this.lineTime = 0
    }
    this.lineTime = (this.lineTime || 0) + dt
    if (pose && this.clips[pose]) {
      next = pose
    } else if (speak) {
      const show = speak.node === 'rope' && this.clips.lower_tablet ? 'lower_tablet' : inHand(speak.prop)
      const fallback = speak.gesture || 'talk'
      next = this.clips[show] ? show : this.clips[fallback] ? fallback : 'talk'
      if (!this.clips[next]?.loop && this.current === next && !this.clips[next]?.hold &&
          this.elapsed > this.clips[next].seconds) {
        this.spoken = speak.node
      }
      if (this.spoken === speak.node) next = 'talk'
      weapon = this.clips[show] || handItems.has(speak.prop) ? speak.prop : null
    } else if (motion && motion.action !== 'idle') {
      next = weaponPose(this.clips, motion.action, weapon)
      if (motion.action !== 'guard' && this.clips[next]) sec = motionTime(this.clips[next], motion)
      fade = motion.action === 'hit' ? .042 : .072
    } else if (speed > .08) {
      const gait = speed > 2.85 ? 'run' : 'walk'
      next = weaponPose(this.clips, weapon && this.clips['armed_' + gait] ? 'armed_' + gait : gait, weapon)
      const clip = this.clips[next]
      this.phase = (this.phase + dt * speed * (reverse ? -1 : 1) / clip.stride + 1) % 1
      sec = this.phase * clip.seconds
      fade = .13
    }
    if (!speak) next = weaponPose(this.clips, next, weapon)
    if (!speak) this.spoken = null
    // Use the authored return stroke when a visitor steps away. If the
    // interruption came early, lower from the current height instead.
    const previous = this.clips[this.current]
    if (previous?.hold && !previous.line && !speak && !weapon && !pose && speed <= .08 && !motion?.duration) {
      if (!this.lowering) {
        const phase = Math.min(previous.hold, this.elapsed)
        this.lowering = { phase, direction: phase < previous.hold ? -1 : 1 }
      }
      this.lowering.phase += this.lowering.direction * dt * 1.55
      if (this.lowering.phase > 0 && this.lowering.phase < previous.seconds) {
        this.setPose(this.current, this.lowering.phase)
        return
      }
    }
    this.lowering = null
    const clip = this.clips[next] || this.clips.idle
    if (next !== this.current) this.elapsed = 0
    this.elapsed += dt
    if (steady && clip.line && clip.hold) {
      this.elapsed = Math.max(clip.hold, this.elapsed)
      fade = 0
    }
    this.cross = Math.max(0, this.cross - dt)
    if (sec === null) sec = clip.loop ? this.elapsed % clip.seconds : Math.min(this.elapsed, clip.hold ?? clip.seconds)
    if (clip.hold && !clip.line && this.elapsed > clip.hold) {
      // Stay inside the stationary part of the lift. The measured fingers
      // and the article always sample exactly the same animation instant.
      sec = clip.hold + .052 * clip.seconds * Math.sin((this.elapsed - clip.hold) * 1.38)
    }
    this.item(weapon)
    this.setPose(next, sec, fade)
    if (speak && clip.hold && this.elapsed > clip.hold * .83 && this.expression.talk) {
      const t = Math.max(0, this.lineTime - .83 * clip.hold)
      const phrase = this.clips.talk.seconds
      const mode = t < phrase ? 'talk' : 'idle'
      const sample = mode === 'talk' ? t : (t - phrase) % this.clips.idle.seconds
      for (const apply of this.expression[mode]) apply(sample)
    }
  }

  release() {
    this.fabric?.release()
    this.cord?.geometry.dispose()
    this.cord?.material.dispose()
    this.mixer.stopAllAction()
    this.mixer.uncacheRoot(this.object)
    this.object.traverse(o => { if (o.isSkinnedMesh) o.skeleton.dispose() })
    this.object.removeFromParent()
  }
}

export class Cast {
  constructor(scene, library) {
    this.scene = scene
    this.library = library
    this.actors = {}
    for (const id of ['player', 'anna', 'irene', 'leon', 'zoe', 'stranger']) {
      if (!library.loaded.has(id)) continue
      const actor = new Actor(library, id)
      this.actors[id] = actor
      this.scene.add(actor.object)
    }
    this.shadows = new FootContact(this.scene, this.actors)
    this.concession = new Concession(scene)
    this.hands = new THREE.Scene()
    this.handsCamera = new THREE.PerspectiveCamera(67, 1, .022, 8)
    this.handsSky = new THREE.HemisphereLight()
    this.handsKey = new THREE.DirectionalLight()
    this.hands.add(this.handsSky, this.handsKey, this.handsKey.target)
    if (library.loaded.has('player_view')) {
      this.arms = new Actor(library, 'player_view')
      this.hands.add(this.arms.object)
    }
    this.portraitLight = new THREE.PointLight(0xffebd5, 0, 3.3)
    this.scene.add(this.portraitLight)
    this.directions = new Map()
  }

  static async load(scene, progress) {
    const library = await new Library().init()
    await library.preload(['player', 'player_view', 'anna', 'irene', 'leon', 'zoe', 'stranger', 'staff', 'baton', 'sword',
      'loaf', 'selvedge', 'selvedge_a', 'selvedge_b', 'tablet', 'board', 'figs', 'coin',
      ...fittingIds.filter(id => library.assets[id])], progress)
    return new Cast(scene, library)
  }

  update(c, camera, dt, { conversation, speaker, first, result, steady } = {}) {
    const weapon = c.fighting || c.weaponDrawn || result ? c.game.equipment.weapon : null
    const inView = first && !speaker && !result
    const player = this.actors.player
    costume(player, c.game.equipment, c.cloth)
    costume(this.arms, c.game.equipment, c.cloth)
    const movement = {
      speed: c.speed, weapon, motion: c.stats.player,
      pose: result && result.outcome !== 'won' ? 'yield' : null,
      reverse: c.fighting && c.velocity.x * Math.cos(c.player.a) + c.velocity.y * Math.sin(c.player.a) < 0
    }
    const playerRange = camera.position.distanceTo(toWorld(c.player).add(new THREE.Vector3(0, 1.24, 0)))
    player.object.visible = !inView && !speaker && playerRange > .55
    if (player.object.visible) player.at(c.player).play(dt, movement)
    this.showHands = Boolean(inView && this.arms && weapon)
    if (this.showHands) {
      const cameraArms = this.arms.object
      cameraArms.position.copy(camera.position)
      cameraArms.quaternion.copy(camera.quaternion).multiply(yawFlip)
      this.arms.play(dt, movement)
    }
    for (const site of c.people) {
      const actor = this.actors[site.id]
      if (!actor) continue
      const d = distance(c.player, site)
      const speaking = speaker?.id === site.id
      actor.object.visible = d < 45 || speaking
      if (!actor.object.visible) continue
      const foe = site.id === 'leon'
      let heading = site.a
      if (speaking) {
        heading = bearing(site, { x: camera.position.x, y: camera.position.z })
        heading = turn(this.directions.get(site.id) ?? site.a, heading, 10, dt)
      }
      this.directions.set(site.id, heading)
      actor.at(site, heading)
      actor.play(dt, {
        motion: foe ? c.stats.enemy : null,
        speed: foe && c.fighting ? site.speed : 0,
        reverse: site.reverse,
        weapon: foe ? c.stats.enemy?.weapon || result?.opponentWeapon : null,
        speak: speaking ? conversation || { node: 'address', gesture: 'talk' } : null,
        pose: foe && result?.outcome === 'won' ? 'yield' : null
      })
    }
    for (const [id, site] of Object.entries(witnesses)) {
      const actor = this.actors[site.id]
      if (!actor) continue
      const speaking = speaker?.id === id
      const onDuty = present(id, c.story) || (id === 'milion' && c.quay?.atMilion)
      actor.object.visible = speaking || (onDuty && distance(c.player, site) < 42)
      if (actor.object.visible) actor.at(site).play(dt, { speak: speaking ? witnessLine(conversation) : null, steady })
      else if (actor.line) actor.play(0)
    }
    const loser = result && (result.outcome === 'won' ? this.actors.leon : player)
    this.concession.update(loser, c.ground, this.onLanding)
    this.shadows.update(c.ground, camera)
    const light = this.portraitLight
    const subject = this.actors[witnesses[speaker?.id]?.id || speaker?.id]
    light.intensity = 0
    if (subject) {
      const night = c.hour === 'night'
      const t = this.library.portraits.finish.value.x
      light.color.setHex(0xffebd5).lerp(night ? lamplight : reflectingWall, t)
      light.position.copy(camera.position)
      light.position.y += .52 - (night ? .37 * t : 0)
      light.position.addScaledVector(from.set(1, 0, 0).applyQuaternion(camera.quaternion), -.44 - t * (night ? .55 : .17))
      // Compensate for the longer distance to the gallery. Limit the gain
      // as the tablet drops so the camera cannot overlight the street below.
      subject.eyes.getWorldPosition(to)
      const distance2 = clamp(to.distanceToSquared(light.position), 1.22, 4.95)
      const power = (night ? .93 : .62) * distance2
      light.intensity = THREE.MathUtils.lerp(night ? .72 : 1.65, power, t)
    }
  }

  renderArms(renderer, camera, lighting) {
    if (!this.showHands) return
    const cam = this.handsCamera
    cam.position.copy(camera.position)
    cam.quaternion.copy(camera.quaternion)
    cam.aspect = camera.aspect
    cam.updateProjectionMatrix()
    this.hands.environment = this.scene.environment
    this.hands.environmentIntensity = this.scene.environmentIntensity
    this.handsKey.position.copy(lighting.direction)
    this.handsKey.color.copy(lighting.sun.color)
    this.handsKey.intensity = lighting.sun.intensity * .65 / (lighting.adapted ?? 1)
    this.handsSky.intensity = lighting.ambient.intensity
    this.handsSky.color.copy(lighting.ambient.color)
    this.handsSky.groundColor.copy(lighting.ambient.groundColor)
    const auto = renderer.autoClear
    renderer.autoClear = false
    renderer.clearDepth()
    renderer.render(this.hands, cam)
    renderer.autoClear = auto
  }

  release() {
    this.concession.clear()
    for (const actor of Object.values(this.actors)) actor.release()
    this.arms?.release()
    this.shadows.release()
    this.portraitLight.removeFromParent()
    this.library.release()
  }
}

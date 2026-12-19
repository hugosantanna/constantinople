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
import { Attention } from './attention.mjs'
import { atCounter, counterBounce } from './market-shot.mjs'
import { BasketCarry } from './basket-carry.mjs'
import { gestureAt, wordsFor, writePart } from './delivery.mjs'
import { exchangeCast, exchangeProps } from './exchange-sites.mjs'
import { toss } from '../Characters/dish.mjs'
import { bowlPart, CoveredBowl } from './covered-bowl.mjs'
import { hire, postCast, PostStage } from './post-stage.mjs'
import { preparedStaff } from './measure.mjs'

const castRoot = '/assets/characters/'
const handItems = new Set(['staff', 'sword', 'baton'])
const inHand = id => id?.startsWith('selvedge') ? 'show_tape' : 'show_' + id
const yawFlip = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), Math.PI)
const up = new THREE.Vector3(0, 1, 0)
const from = new THREE.Vector3(), to = new THREE.Vector3()
const lamplight = new THREE.Color(0xffc480)
const reflectingWall = new THREE.Color(0xffefdd)
const paleBrick = new THREE.Color(0xfff0e0)

function disposeSources(sources) {
  const dispose = new Set()
  for (const {scene} of sources) scene.traverse(o => {
    if (!o.isMesh) return
    dispose.add(o.geometry)
    dispose.add(o.material)
    for (const value of Object.values(o.material)) if (value?.isTexture) dispose.add(value)
  })
  for (const resource of dispose) resource.dispose()
}

function articleTake(clips, speak) {
  if (speak.prop === 'coin_bowl') return speak.gesture === 'point' ? 'point_bowl' : 'hold_bowl'
  if (speak.node === 'rope' && clips.lower_tablet) return 'lower_tablet'
  if (exchangeProps.includes(speak.prop)) {
    if (speak.gesture === 'return_purse' && clips.return_purse) return 'return_purse'
    return 'show_purse'
  }
  if (speak.prop === 'coin' && speak.gesture === 'rub_coin' && clips.rub_coin) return 'rub_coin'
  return inHand(speak.prop)
}

export function weaponPose(clips, name, weapon) {
  return weapon === 'staff' && clips['staff_' + name] ? 'staff_' + name : name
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
    if (this.closed || !Object.hasOwn(this.assets, id)) return null
    if (this.wait.has(id)) return this.wait.get(id)
    const descriptor = this.assets[id]
    const future = this.loader.loadAsync(castRoot + descriptor.file + '?build=' + descriptor.sha256.slice(0, 12))
      .then(gltf => {
        if (this.closed) {
          disposeSources([gltf])
          return null
        }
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
      }).catch(error => {
        this.wait.delete(id)
        throw error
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
    this.closed = true
    disposeSources(this.loaded.values())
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
    this.grip = this.object.getObjectByName('grip_r')
    this.socket = this.object.getObjectByName('item')
    this.eyes = this.object.getObjectByName('eyes')
    if (this.eyes && id !== 'player') this.attention = new Attention(this.object, source)
    for (const clip of source.animations) {
      const action = this.mixer.clipAction(clip)
      action.paused = true
      action.setLoop(THREE.LoopOnce, 1)
      action.clampWhenFinished = true
      this.actions[clip.name] = action
    }
    this.setPose('idle', 0)
    this.elapsed = (id.charCodeAt(0) % 5) * .54
    this.phase = 0
  }

  item(id) {
    if (this.equipped === id) return
    if (this.equipped === 'coin_bowl') toss(this.prop,null,0)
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

  wages(visible) {
    if (this.equipped!=='coin_bowl') return
    if (visible && !this.pouch && this.library.loaded.has('purse_light')) {
      this.pouch=this.library.copy('purse_light')
      // The rounded foot rests on the uppermost of seven coins, in local
      // metres. Keep this slot empty while Leon is catching loose change.
      this.pouch.position.set(-.006,.05655,-.003)
      this.prop.add(this.pouch)
    }
    if (this.pouch) this.pouch.visible=visible
  }

  // The tablet and the paying-out hand each have their own animated
  // attachment. Join them after the mixer, including when scrubbing backwards.
  drawCord(line,waiting=false) {
    if (this.cord) this.cord.visible = false
    if (!line || (!this.prop && !waiting)) return
    const top = this.object.getObjectByName(line.start)
    // The free end waits for the knot. Use the exported offset without
    // duplicating the letter that the visitor is still carrying.
    const bottom = waiting ? this.library.loaded.get('letter')?.scene.getObjectByName(line.end) :
      this.prop.getObjectByName(line.end)
    if (!top || !bottom) return
    if (!this.cord) {
      this.cord = new THREE.Mesh(new THREE.CylinderGeometry(1, 1, 1, 8),
        new THREE.MeshStandardMaterial({ color: 0xcaa060, roughness: .94 }))
      this.cord.name = 'Tablet thread'
      this.cord.receiveShadow = true
      this.object.add(this.cord)
    }
    this.object.worldToLocal(top.getWorldPosition(from))
    bottom.getWorldPosition(to)
    if (waiting) this.socket.localToWorld(to)
    this.object.worldToLocal(to)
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
    this.attention?.restore()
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
    if (this.equipped === 'coin_bowl') toss(this.prop,this.clips[name],current.time)
    this.object.updateMatrixWorld(true)
    const lineClip=this.clips[name]
    const lift=name==='lift_letter'
    this.drawCord(lift && current.time>=lineClip.release ? null : lineClip?.line,
      lift && current.time<lineClip.receive)
  }

  // A seek always reconstructs the two poses on either side of a blend.
  // The live scene instead blends from the last pose the player actually saw.
  deliver(speak, dt, { listener, lang, steady, direction, take, raw }) {
    const show = articleTake(this.clips, speak)
    const fallback = speak.gesture || 'talk'
    const start = this.clips[show] ? show : this.clips[fallback] ? fallback : 'talk'
    const item = this.clips[show] || handItems.has(speak.prop) ? speak.prop : null
    const seek = Number.isFinite(take)
    if (!this.part || this.line !== speak.node || this.part.lang !== lang ||
        this.part.text !== wordsFor(speak, lang) || this.direction !== direction) {
      this.part = writePart(this.id, speak, lang, direction)
      this.direction = direction
      this.offset = this.current === start && item === this.equipped && this.clips[start].hold ? this.elapsed : 0
      this.line = speak.node
      this.lineTime = 0
    }
    this.lineTime = seek ? Math.max(0,take) : this.lineTime + dt
    const time = this.lineTime + (seek ? 0 : this.offset)
    const { name, seconds, fade, since, before, at } = gestureAt(this.clips, start, time, this.part.end, steady)
    this.elapsed = steady && this.clips[name].line ? Math.max(since,this.clips[name].hold) : since
    this.item(item)
    if (seek && since < fade && name !== before) {
      this.setPose(before, at)
      this.setPose(name, seconds, fade)
      this.cross = fade - since
    } else this.cross = seek ? 0 : Math.max(0, this.cross - dt)
    this.setPose(name, seconds, seek && since >= fade ? 0 : fade)
    this.cue = raw || !this.attention ? null : this.attention.perform(this.part, this.lineTime, listener,
      this.clips[name].hold ? this.prop : null, steady, name)
    this.lowering = null
  }

  play(dt, { speed = 0, reverse = false, weapon, prop, motion, speak, pose, steady = false,
    listener, lang = 'en', direction, take, raw } = {}) {
    if (speak && !pose) return this.deliver(speak, dt, { listener, lang, steady, direction, take, raw })
    // Earlier travel packs can still open a save compiled with the new cast.
    if (pose==='brace' && !this.clips.brace) pose = 'guard'
    if (motion?.action?.startsWith('catch_') && !this.clips[motion.action])
      motion={...motion,action:motion.action.slice(6)}
    if (motion && !this.clips[motion.action]) {
      if (['unbraced','absorbed','deflect'].includes(motion.action)) motion = {...motion,action:'hit'}
      else if (motion.action==='save_bowl') motion = {...motion,action:'hit',duration:.52}
      else if (motion.action?.startsWith('sidestep_')) pose = 'guard'
    }
    const spoken = !!this.part
    this.part = this.line = this.cue = null
    let next = weapon && this.clips.ready ? 'ready' : 'idle'
    let fade = .16, sec = null
    if (pose && this.clips[pose]) {
      next = pose
    } else if (motion && motion.action !== 'idle') {
      next = weaponPose(this.clips, motion.action, weapon)
      if (motion.action !== 'guard' && this.clips[next]) sec = motionTime(this.clips[next], motion)
      fade = motion.action === 'hit' ? .042 : .072
      if (motion.paired) fade=0
      if ((this.current==='reach' && next==='stagger') ||
          (this.current==='brace' && next.startsWith('catch_'))) fade=0
    } else if (speed > .08) {
      const gait = speed > 2.85 ? 'run' : 'walk'
      next = weaponPose(this.clips, weapon && this.clips['armed_' + gait] ? 'armed_' + gait : gait, weapon)
      const clip = this.clips[next]
      this.phase = (this.phase + dt * speed * (reverse ? -1 : 1) / clip.stride + 1) % 1
      sec = this.phase * clip.seconds
      fade = .13
    }
    next = weaponPose(this.clips, next, weapon)
    // Use the authored return stroke when a visitor steps away. If the
    // interruption came early, lower from the current height instead.
    const previous = this.clips[this.current]
    const playedOut = ['pass_letter','check_letter'].includes(this.current) ||
      this.current==='show_letter' && !spoken && !this.lowering
    if (previous?.hold && !playedOut && !previous.line && !speak && !weapon && !pose && speed <= .08 && !motion?.duration) {
      if (!this.lowering) {
        const phase = Math.min(previous.hold, this.elapsed)
        this.lowering = { phase, direction: phase < previous.hold ? -1 : 1 }
      }
      this.lowering.phase += this.lowering.direction * dt * 1.55
      if (this.lowering.phase > 0 && this.lowering.phase < previous.seconds) {
        this.setPose(this.current, this.lowering.phase)
        this.attention?.release(dt)
        return
      }
    }
    this.lowering = null
    const clip = this.clips[next] || this.clips.idle
    if (next !== this.current) this.elapsed = 0
    this.elapsed += dt
    // Hold the letter until the visitor calls. A long wait on the street
    // must not skip the reply or restart the lift when languages change.
    if (pose==='show_letter' && clip.hold) this.elapsed=Math.min(clip.hold,this.elapsed)
    this.cross = Math.max(0, this.cross - dt)
    if (sec === null) sec = clip.loop ? this.elapsed % clip.seconds : Math.min(this.elapsed, clip.hold ?? clip.seconds)
    this.item(weapon || prop)
    this.setPose(next, sec, fade)
    this.attention?.release(dt, !!motion?.duration || !!pose || speed > .08)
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
    this.dish = new CoveredBowl(scene,library)
    this.post = new PostStage(scene,library)
    this.hands = new THREE.Scene()
    this.handsCamera = new THREE.PerspectiveCamera(67, 1, .022, 8)
    this.handsSky = new THREE.HemisphereLight()
    this.handsKey = new THREE.DirectionalLight()
    this.hands.add(this.handsSky, this.handsKey, this.handsKey.target)
    if (library.loaded.has('player_view')) {
      this.arms = new Actor(library, 'player_view')
      this.hands.add(this.arms.object)
    }
    this.carrier = new BasketCarry(scene, this.actors.player)
    this.handCarry = new BasketCarry(this.hands, this.arms)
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

  // Keep the opening chapters usable with a smaller cast. An explicit
  // rehearsal, a saved visit or an invitation to the exchange can all ask
  // for this group concurrently. Only one copy of each rig enters the scene.
  async exchange(progress) {
    if (this.library.closed) return false
    if (this.exchangeTask) return this.exchangeTask
    const {library, scene} = this
    this.exchangeTask = (async () => {
      const ids = [...exchangeCast,...exchangeProps,'coin_bowl',...postCast].filter(id => library.assets[id])
      await library.preload(ids,progress)
      if (library.closed) return false
      const late = {}
      for (const id of exchangeCast) {
        if (!library.loaded.has(id)) continue
        const actor = late[id] = this.actors[id] = new Actor(library,id)
        actor.object.visible = false
        scene.add(actor.object)
      }
      Object.assign(late,hire(library,this.actors,scene,Actor))
      if (Object.keys(late).length) this.exchangeShadows = new FootContact(scene,late)
      return exchangeCast.every(id => this.actors[id])
    })().catch(error => {
      this.exchangeTask = null
      throw error
    })
    return this.exchangeTask
  }

  update(c, camera, dt, { conversation, speaker, first, result, steady, lang, direction, take, raw, samples } = {}) {
    const exchange = c.encounter
    const part=c.lesson ? null : bowlPart(c,conversation,!!result)
    this.dish.update(c,part)
    this.post.update(c,this.actors,camera,first,dt)
    const rush = exchange?.type==='rush'
    const post = exchange?.type==='courier' && !!(exchange.hand || exchange.grab || exchange.held || exchange.recovering)
    const weapon = c.lesson ? 'staff' : c.fighting || c.weaponDrawn || result ? c.game.equipment.weapon : null
    const inView = first && !speaker && !result
    const player = this.actors.player
    costume(player, c.game.equipment, c.cloth)
    costume(this.arms, c.game.equipment, c.cloth)
    const movement = {
      speed: c.speed, weapon, motion: c.stats.player,
      pose: result && result.outcome !== 'won' ? 'yield' : null,
      reverse: c.fighting && c.velocity.x * Math.cos(c.player.a) + c.velocity.y * Math.sin(c.player.a) < 0,
      ...exchange?.motion('player')
    }
    const playerRange = camera.position.distanceTo(toWorld(c.player).add(new THREE.Vector3(0, 1.24, 0)))
    player.object.visible = !inView && !speaker && playerRange > .55
    if (player.object.visible) player.at(c.player)
    const load = c.basket?.carry
    if (!this.carrier.play(dt, movement, load, { steady }) && player.object.visible)
      player.play(dt, movement)
    if (inView && this.arms && (weapon || load || rush || post)) {
      const cameraArms = this.arms.object
      cameraArms.position.copy(camera.position)
      cameraArms.quaternion.copy(camera.quaternion).multiply(yawFlip)
    }
    const haveLoad = this.handCarry.play(dt, movement, load, { steady, shown:inView })
    this.showHands = Boolean(inView && this.arms && (weapon || haveLoad || rush || post))
    // The loaned staffs can pass either side of each other. Render these
    // calibrated arms in the district's depth buffer so the nearest wins.
    const handsScene=c.lesson && this.showHands ? this.scene : this.hands
    if (this.arms && this.arms.object.parent!==handsScene) handsScene.add(this.arms.object)
    if (this.showHands && !haveLoad) this.arms.play(dt, movement)
    for (const id of exchangeCast) if (this.actors[id]) this.actors[id].object.visible = false
    const people = speaker?.offstage && exchangeCast.includes(speaker.id) ? [...c.people,speaker] : c.people
    for (const site of people) {
      const actor = this.actors[site.id]
      if (!actor) continue
      const d = distance(c.player, site)
      const speaking = speaker?.id === site.id
      actor.object.visible = d < 45 || speaking
      if (!actor.object.visible) continue
      const foe = site.id === 'leon'
      let address = speaking ? conversation || { node:'address', gesture:'talk' } : null
      const bowl = foe && part && part!=='covered' && this.library.loaded.has('coin_bowl') && actor.clips.hold_bowl
      if (bowl && address?.node?.startsWith('table.')) address={...address,prop:'coin_bowl'}
      let heading = site.a
      if (speaking) heading = bearing(site, { x: camera.position.x, y: camera.position.z })
      const receiver=exchange?.pass?.reader
      const directed = exchange && (site === exchange.petros || site === exchange.maria || foe || receiver?.id===site.id)
      if (receiver?.id===site.id) heading=receiver.a
      if (!directed && !steady && !Number.isFinite(take) && !(foe && (c.fighting || result)))
        heading = turn(this.directions.get(site.id) ?? site.a, heading, speaking ? 9 : 4.4, dt)
      this.directions.set(site.id, heading)
      actor.at(site, heading)
      actor.play(dt, {
        motion: foe ? c.stats.enemy : null,
        speed: foe && c.fighting ? site.speed : 0,
        reverse: site.reverse,
        weapon: foe ? c.stats.enemy?.weapon || result?.opponentWeapon : null,
        listener: camera.position, steady, lang, direction, take, raw,
        speak: address,
        pose: foe && result?.outcome === 'won' ? 'yield' : bowl && !speaking ? 'hold_bowl' : null,
        prop: bowl ? 'coin_bowl' : null,
        ...exchange?.motion(site.id)
      })
      if (bowl) actor.wages(part==='wages')
    }
    for (const [id, site] of Object.entries(witnesses)) {
      const actor = this.actors[site.id]
      if (!actor) continue
      const speaking = speaker?.id === id
      const courier = id==='milion' && (c.knock?.target===id || exchange?.challenge?.to===id)
      const onDuty = present(id, c.story) || (id === 'milion' && c.quay?.atMilion) || courier
      actor.object.visible = speaking || (onDuty && distance(c.player, site) < 42)
      const reader=exchange?.pass?.reader
      const waiting=!exchange && !speaking && c.knock?.state?.phase==='reply' &&
        c.knock.state.to===id && actor.clips.show_letter && this.library.loaded.has('letter')
      if (actor.object.visible) actor.at(reader?.id===site.id ? reader : site).play(dt, {
        speak: speaking ? witnessLine(conversation) : null,
        listener: camera.position, steady, lang, direction, take, raw,
        ...(waiting ? {prop:'letter',pose:'show_letter'} : exchange?.motion(site.id)) })
      else if (actor.line) actor.play(0)
    }
    // Re-seek both sides of a recorded blend, including a reverse step.
    // Never let the previous mouse position change an authored contact.
    if (samples) for (const [id,values] of Object.entries(samples)) {
      const actor = id==='player_view' ? this.arms : this.actors[id]
      if (!actor) continue
      if (values.before) {
        actor.setPose(values.before.name,values.before.time)
        actor.setPose(values.name,values.time,values.fade)
        actor.cross = values.fade-values.since
      }
      actor.setPose(values.name,values.time,values.before ? values.fade : 0)
    }
    const loser = result && (result.outcome === 'won' ? this.actors.leon : player)
    this.concession.update(loser, c.ground, this.onLanding)
    this.shadows.update(c.ground, camera)
    this.exchangeShadows?.update(c.ground,camera)
    const light = this.portraitLight
    const subject = this.actors[witnesses[speaker?.id]?.id || speaker?.id]
    light.intensity = 0
    light.distance = 3.3
    const contact=exchange?.contactActor
    if (exchange?.pass || contact) {
      // Both faces fall into the same courtyard shadow at dawn. Give the
      // short bounce a shared centre so it also reaches the offered edge.
      const reader=contact || exchange.pass.reader
      to.set((c.player.x+reader.x)*.5,reader.z+1.37,(c.player.y+reader.y)*.5)
      if (exchange.pass?.gallery) {
        const k=clamp((exchange.pass.time-1.12)/3.23,0,1)
        to.set(exchange.pass.anchor.x,exchange.pass.anchor.z+.29+3.14*k,exchange.pass.anchor.y)
      }
      from.copy(camera.position).sub(to).normalize()
      light.position.copy(to).addScaledVector(from,1.04)
      light.position.y+=.20
      light.color.setHex(c.hour==='night' ? 0xffd7a7 : 0xffecda)
      light.distance=2.65
      light.intensity=exchange.pass?.gallery && exchange.pass.walking ? 0 : c.hour==='night' ? .63 : 1.22
      if (contact && !first) {
        // A face in profile receives very little light from the lens side.
        // Bring the bounce across the cuffs to catch both brows, especially
        // against the dark wall near the first lookout.
        from.set(reader.x-c.player.x,0,reader.y-c.player.y).normalize()
        light.position.addScaledVector(from,.26)
        light.intensity=c.hour==='night' ? 1.56 : 1.76
      }
    } else if (atCounter(speaker)) {
      const night = c.hour === 'night'
      const p = counterBounce(speaker)
      light.position.set(p.x, p.z, p.y)
      light.color.copy(night ? lamplight : reflectingWall)
      light.intensity = night ? 1.65 : 2.42
    } else if (subject) {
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
      // Maria stops in the shade against a pale wall. The broad fill
      // aimed up to the gallery leaves her eyes lost below the cloth.
      // Move the existing light down to a short, warm bounce here.
      if (speaker.id==='maria' && t>0) {
        from.copy(camera.position).sub(to).normalize()
        to.addScaledVector(from,.84)
        to.addScaledVector(from.set(1,0,0).applyQuaternion(camera.quaternion),-.36)
        to.y+=.12
        light.position.lerp(to,t)
        light.distance=THREE.MathUtils.lerp(3.3,1.54,t)
        light.color.lerp(night ? lamplight : paleBrick,t)
        const bounce = night ? 1.28 : c.hour==='day' ? 2.1 : 2.68
        light.intensity=THREE.MathUtils.lerp(light.intensity,bounce,t)
      }
    }
  }

  get staffReady() {
    return this.library.loaded.has('staff') && preparedStaff(this.actors.player.clips) &&
      preparedStaff(this.actors.leon?.clips) && preparedStaff(this.arms?.clips,true)
  }

  renderArms(renderer, camera, lighting) {
    if (!this.showHands || this.arms.object.parent===this.scene) return
    const cam = this.handsCamera
    cam.position.copy(camera.position)
    cam.quaternion.copy(camera.quaternion)
    cam.aspect = camera.aspect
    cam.fov = this.arms.current==='check_letter' ? 67+clamp((.7-cam.aspect)*46,0,16) : 67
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
    this.dish.release()
    this.post.release()
    this.carrier.release()
    this.handCarry.release()
    for (const actor of Object.values(this.actors)) actor.release()
    this.arms?.release()
    this.shadows.release()
    this.exchangeShadows?.release()
    this.portraitLight.removeFromParent()
    this.library.release()
  }
}

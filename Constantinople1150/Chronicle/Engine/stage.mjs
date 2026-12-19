import * as THREE from 'three'
import { districtData, toWorld } from './assets.mjs'
import { District, profiles } from './district.mjs'
import { Lighting } from './lighting.mjs'
import { Rain } from './rain.mjs'
import { BandRoll,rollerShot } from './band-roll.mjs'
import { WaterStand,waterShot } from './water-stand.mjs'
import { Finish } from './finish.mjs'
import { Cast } from './actors.mjs'
import { Crowd } from './crowd.mjs'
import { witnesses, witnessShot } from './witnesses.mjs'
import { profileShot,reachShot } from './letter-pass.mjs'
import { galleryShot } from './letter-lift.mjs'
import { atCounter, balanceShot } from './market-shot.mjs'
import { approach, bearing, clamp, distance, offset } from './ground.mjs'
import { shove } from './intervention.mjs'
import { lessonShot } from './measure.mjs'
import { PracticeLight } from './practice-light.mjs'

export const cameraDefaults = { fov: 61, distance: 3.05, shoulder: .39, height: 1.37, bob: .65, shake: .55 }
const cameraGoal = new THREE.Vector3()
const ease = THREE.MathUtils.damp

export class Stage {
  constructor(canvas, { profile = 'high', resolution = 1 } = {}) {
    this.profile = Object.hasOwn(profiles, profile) ? profile : 'high'
    this.canvas = canvas
    this.options = { ...cameraDefaults }
    this.scene = new THREE.Scene()
    this.camera = new THREE.PerspectiveCamera(61, 1, .052, 395)
    this.renderer = new THREE.WebGLRenderer({
      canvas, antialias: this.profile === 'light', powerPreference: 'high-performance', alpha: false
    })
    this.renderer.info.autoReset = false
    this.resolution = resolution
    this.bob = 0
    this.punch = 0
    this.shake = 0
    this.subtle = 0
    this.position = new THREE.Vector3()
    this.first = false
    this.projected = new THREE.Vector3()
    this.resize()
  }

  resize() {
    const width = Math.max(2, this.canvas.clientWidth), height = Math.max(2, this.canvas.clientHeight)
    const ratio = Math.min(window.devicePixelRatio, profiles[this.profile].resolution) * this.resolution
    this.renderer.setPixelRatio(ratio)
    this.renderer.setSize(width, height, false)
    this.camera.aspect = width / height
    this.camera.updateProjectionMatrix()
    if (this.district) this.district.dirty = true
  }

  async load(world, progress = () => {}) {
    this.world = world || await districtData()
    const { data } = this.world
    this.lighting = new Lighting(this.scene, this.renderer, data, profiles[this.profile])
    this.rain = new Rain(this.scene,data,this.lighting,this.profile)
    this.band = new BandRoll(this.scene)
    this.water = new WaterStand(this.scene)
    this.finish = new Finish(this.renderer, this.profile !== 'light')
    this.district = new District(this.scene, data, this.profile)
    let cast = 0, surface = 0
    const report = () => progress(.02 + .26 * cast + .39 * surface)
    const [actors] = await Promise.all([
      Cast.load(this.scene, n => { cast = n; report() }),
      this.district.init(n => { surface = n; report() })
    ])
    this.cast = actors
    this.practiceLight=new PracticeLight(this.scene,this.district)
    if (data.residents) this.crowd = new Crowd(this.scene, this.district, this.profile)
    this.portraits = this.cast.library.portraits
    this.portraits.charts = this.crowd?.charts
    this.portraits.bindDistrict(this.district.textures, this.lighting.uniforms)
    this.lighting.sky = this.district.textures.sky.image.data
  }

  async enter(c, progress = () => {}) {
    this.lighting.adapted = null
    this.cameraBase = c.player.z
    this.reach = this.options.distance
    this.lighting.setHour(c.hour)
    this.frame(c, 0)
    await Promise.all([this.district.warm(this.camera, p => progress(.68 + .29 * p)), this.crowd?.warm(c, this.camera),
      c.lesson && this.practiceLight.load()])
    this.paint(c, 0)
    progress(1)
  }

  impact(event) {
    if (event.type==='staff' && event.kind==='wood') this.shake=event.heavy ? .024 : .012
    if (event.type==='staff' && event.kind==='linen') this.shake=.012
    if (event.type==='interpose') this.shake = event.result==='broken' ? .073 : .032
    if (event.type==='dispatch' && ['turned','blocked','broken'].includes(event.result))
      this.shake=event.result==='broken' ? .052 : .026
    if (event.type === 'attack' && event.actor === 'player') this.punch = event.action === 'heavy' ? .09 : .048
    if (['parry', 'block', 'hit'].includes(event.type)) {
      this.shake = event.target === 'player' && event.type === 'hit' ? .09 : .037
    }
  }

  face(a, pitch, fov) {
    const cam = this.camera
    const p = cam.position
    cameraGoal.set(p.x + Math.cos(a), p.y + Math.tan(pitch), p.z + Math.sin(a))
    cam.lookAt(cameraGoal)
    if (Math.abs(cam.fov - fov) > .001) {
      cam.fov = fov
      cam.updateProjectionMatrix()
      if (this.district) this.district.dirty = true
    }
    cam.updateMatrixWorld()
  }

  conversation(c, speaker, narrow, node) {
    const site = witnesses[speaker.id], actor = this.cast.actors[site?.id]
    if ((site && actor) || atCounter(speaker)) {
      const shot = site ? witnessShot(site, actor, node, narrow, this.camera.aspect, this.options.bob === 0) :
        balanceShot(speaker, narrow, this.camera.aspect)
      this.camera.position.set(shot.lens.x, shot.lens.z, shot.lens.y)
      this.face(shot.yaw, shot.tilt, shot.fov)
      this.finish.tune({ focus: shot.depth, aperture: shot.aperture })
      this.first = false
      return
    }
    const portrait = speaker.kind === 'person'
    const focus = speaker.target || speaker
    let angle = bearing(c.player, speaker)
    // Leon carries the bowl in his left hand. Leave the right side of
    // the screen for replies and lift the eye enough to see into the rim.
    const dish = speaker.id==='leon' && node?.startsWith('table.') &&
      !node.startsWith('table.done') && this.cast.library.loaded.has('coin_bowl')
    const ground = c.ground, fov = dish ? (narrow ? 60 : 46) : portrait ? (narrow ? 53 : 43) : 55
    const offsetFov = Math.tan(fov * Math.PI / 360)
    const factor = dish ? (narrow ? .37 : .54) : narrow ? 0 : .39
    const crop = Math.atan(Math.min(.58, offsetFov * this.camera.aspect * factor))
    if (portrait) {
      const adult = this.cast.actors[speaker.id]
      const height = adult?.actor.height ?? 1.68
      const eyes = height - .115
      const horizontal = dish && narrow ? 2.08 : 1.68
      // Look from the visitor's side, slightly off axis. Only use clear rays.
      for (const delta of [.15, -.16, 0, .44, -.4, .8, -.8]) {
        const q = offset(speaker, angle + Math.PI + delta, horizontal)
        const ray = ground.trace(speaker, q)
        if (ray > .88) { angle += delta; break }
      }
      const pos = offset(speaker, angle + Math.PI, horizontal)
      const range = clamp(ground.trace(speaker, pos) * horizontal - .06, .78, horizontal)
      const at = offset(speaker, angle + Math.PI, range)
      this.camera.position.set(at.x, speaker.z + eyes + (dish ? .18 : -.04), at.y)
      // Reserve the lower half of a portrait screen for answers. Both the
      // eyes and the offered article must sit in front of the clear sky area.
      const tilt = dish ? (narrow ? -.42 : Math.atan2(-.53,range)) : narrow ? -.335 : Math.atan2(-.31, range)
      this.face(angle + crop, tilt, fov)
      const eyeDepth = (range - .14) * Math.cos(crop) * Math.cos(tilt)
      this.finish.tune({ focus: Math.max(.22, eyeDepth - .015), aperture: 3.4 })
    } else {
      const source = speaker.target ? speaker : c.player
      let z = focus.z + (speaker.target ? 0 : speaker.id === 'well' ? 2.8 : 1.9)
      if (speaker.id === 'well' || speaker.id === 'milion') {
        const point = offset(speaker, speaker.home.a, 5)
        cameraGoal.set(point.x, z, point.y)
      } else cameraGoal.set(focus.x, z, focus.y)
      const target = { x: cameraGoal.x, y: cameraGoal.z }
      const d = Math.max(.3, distance(source, target))
      this.camera.position.set(source.x, source.z + 1.53, source.y)
      this.face(bearing(source, target) + crop, Math.atan2(z - this.camera.position.y, d), fov)
      this.finish.tune({ focus: d * Math.cos(crop), aperture: 1.7 })
    }
    this.first = false
  }

  // Shoot across Leon's line of sight. The guard, traveller and porter all
  // fit before the first rush. Follow the changing distance on contact.
  intervention(c,dt) {
    const e = c.encounter, p = e.player, q = e.petros, b = e.leon
    const {aspect} = this.camera, {shoulder,shake,fov} = this.options
    const narrow = clamp((1.34-aspect)/.84,0,1)
    const axis = e.axis + e.sign * shove.angle * (
      e.phase==='recover' ? clamp(e.time/.84,0,1) : e.attacking===e.axis ? 0 : 1)
    const across = (shoulder<0?-1:1) * (.94 - narrow*.55)
    const focus = {x:(3*p.x+2*q.x+2*b.x)/7,y:(3*p.y+2*q.y+2*b.y)/7}
    const lens = clamp(fov-11,42,66) + narrow*16
    const frame = (.86 + Math.max(0,distance(q,b)-2)*.045) * 2.14 / Math.tan(lens*Math.PI/360)
    const arm = frame + narrow*1.15 + .28
    const destination = offset(focus,axis+Math.PI-across,arm)
    const trace = c.ground.trace(focus,destination)
    const eye = offset(focus,axis+Math.PI-across,arm*trace*.99)
    const elevation = p.z + 1.85 + narrow*1.16
    const at = this.camera.position
    const cut = !dt || this.stand!==e
    this.stand = e
    at.set(cut ? eye.x : ease(at.x,eye.x,8,dt),cut ? elevation : ease(at.y,elevation,10,dt),
      cut ? eye.y : ease(at.z,eye.y,8,dt))
    const from = {x:at.x,y:at.z}
    const pulse = this.shake*shake
    this.face(bearing(from,focus) + Math.sin(c.time*69)*pulse*.17,
      Math.atan2(p.z+1.07-at.y,distance(from,focus)) + Math.cos(c.time*51)*pulse*.19, lens)
    this.first = false
  }

  frame(c, dt, state = {}) {
    const { speaker, result } = state
    const water=this.water?.arrange(c,state,dt)
    if (water) {
      const aspect=this.camera.aspect
      const shot=waterShot(this.water.root,water,state.water.desk,aspect,
        aspect<=1.15 || (this.canvas.clientWidth<=800 && aspect<=1.5),this.canvas.clientHeight<=555)
      const w=this.canvas.clientWidth,h=this.canvas.clientHeight
      this.camera.setViewOffset(w,h,w*(.5-shot.x),h*(.5-shot.y),w,h)
      this.camera.position.copy(shot.eye)
      this.waterView=true
      this.face(shot.yaw,shot.pitch,shot.fov)
      this.first=false
      this.finish.tune({focus:shot.focus,aperture:.74})
      return
    }
    if (this.waterView) {
      this.camera.clearViewOffset()
      this.waterView=false
      this.district.dirty=true
    }
    if (state.roller) {
      const shot=rollerShot(c.band.site.frame,state.roller,this.camera.aspect)
      this.camera.position.copy(shot.eye)
      this.face(shot.yaw,shot.pitch,shot.fov)
      this.first=false
      this.finish.tune({focus:shot.depth,aperture:.83})
      return
    }
    if (speaker) {
      this.conversation(c, speaker, this.camera.aspect <= 1.15 ||
        (this.canvas.clientWidth <= 800 && this.camera.aspect <= 1.5), state.conversation?.node)
      return
    }
    if (this.lastSpeaker) this.finish.tune({ aperture: 0 })
    const p = c.player, options = this.options
    this.shake = approach(this.shake, 0, 14, dt)
    this.punch = approach(this.punch, 0, 8, dt)
    if (!c.view.first && c.encounter?.type==='rush') return this.intervention(c,dt)
    const beat=c.encounter?.pass
    const cuff=!c.view.first && c.encounter?.contactActor
    if (this.letterFocus && !cuff && !beat?.gallery) {
      this.letterFocus=false
      this.finish.tune({aperture:0})
    }
    if (c.lesson) {
      this.lessonFocus=true
      const {aspect}=this.camera
      this.first=c.view.first
      const eye=this.first && this.cast.arms?.clips.staff_open?.eye
      if (eye) {
        const cam=offset(offset(p,p.a,-eye.back),p.a-Math.PI/2,eye.lateral??0)
        this.camera.position.set(cam.x,p.z+eye.height,cam.y)
        this.face(p.a,eye.pitch,67+clamp((.9-aspect)*42,0,19))
        this.finish.tune({focus:c.lesson.gap,aperture:.48})
        return
      }
      this.first=false
      const shot=lessonShot(c.ground,p,c.opponent,aspect,{...options,steady:options.bob===0,...state.staff})
      const pulse=state.staff?0:this.shake*options.shake
      this.camera.position.set(shot.x,shot.z,shot.y)
      this.face(shot.yaw+Math.sin(c.time*68)*pulse*.13,shot.pitch+Math.cos(c.time*61)*pulse*.15,shot.fov)
      this.finish.tune({focus:shot.depth,aperture:state.staff ? .4 : 1.06})
      return
    }
    if (this.lessonFocus) {
      this.lessonFocus=false
      this.finish.tune({aperture:0})
    }
    if (cuff || beat?.gallery && !beat.walking) {
      const shot=cuff ? reachShot(c.ground,p,cuff,this.camera.aspect,options.shoulder) :
        galleryShot(beat,this.camera.aspect,options.shoulder,options.bob===0)
      this.camera.position.set(shot.x,shot.z,shot.y)
      this.first=false
      const pulse=cuff ? this.shake*options.shake : 0
      this.face(shot.yaw+Math.sin(c.time*69)*pulse*.17,shot.pitch+Math.cos(c.time*51)*pulse*.19,shot.fov)
      this.letterFocus=true
      this.finish.tune({focus:shot.depth,aperture:options.bob===0 ? 0 : .85})
      return
    }
    if (beat && !beat.gallery) {
      const shot=profileShot(c.ground,p,beat.reader,this.camera.aspect,options.shoulder,beat.time,options.bob===0)
      this.camera.position.set(shot.x,shot.z,shot.y)
      this.first=false
      this.face(shot.yaw,shot.pitch,shot.fov)
      return
    }
    this.stand = null
    this.bob += c.speed * dt * (c.speed > 2.85 ? 2.5 : 4.6)
    const effect = options.shake
    const yaw = c.view.a + Math.sin(c.time * 69) * this.shake * effect * .27
    const pitch = c.view.pitch + Math.cos(c.time * 51) * this.shake * effect * .35 + this.punch * effect
    this.cameraBase = dt > 0 ? ease(this.cameraBase, p.z, 21, dt) : p.z
    const ledge = this.cameraBase
    let aim = yaw
    // Fighting directly down the line of a staff hides the other fighter.
    // A three-quarter camera leaves both hands and the incoming strike visible.
    const combat = c.fighting || Boolean(result)
    const pursuit = c.encounter?.type==='chase'
    const gap = combat ? distance(p, c.opponent) : 0
    const rail = combat ? (options.shoulder < 0 ? -1 : 1) * (2.08 + Math.abs(options.shoulder) + gap * .10) :
      pursuit ? (options.shoulder<0?-1:1)*clamp(this.camera.aspect*.78,.45,1.24) : options.shoulder
    const arm = combat ? options.distance * .46 + Math.max(0, gap - 2) * .24 : options.distance
    const anchor = offset(p, yaw + Math.PI / 2, rail)
    const wanted = offset(anchor, yaw + Math.PI, arm * Math.cos(pitch))
    const horizontal = Math.max(.01, distance(p, wanted))
    const fraction = c.ground.trace(p, wanted)
    const permitted = Math.max(0, (horizontal * fraction - (fraction < 1 ? .1 : 0)) / horizontal)
    this.reach = Math.min(arm * permitted, dt > 0 ? ease(this.reach, arm, 6.7, dt) : arm)
    // The letter faces the person holding it. Borrow their eye for the
    // reading and restore the chosen camera as soon as the hands lower.
    const reading = c.encounter?.hand?.action==='check_letter'
    this.first = !result && (reading || c.view.first || this.reach < .64)
    if (this.first) {
      // A short, unarmed exchange uses a matched pair of shoulder roots.
      // Match the eye transform embedded in that clip, so the two pairs
      // of hands touch at the same screen point in world and arm passes.
      const eye = (c.encounter?.type==='rush' || c.encounter?.grab || c.encounter?.recovering) &&
        this.cast.arms?.clips.brace?.eye
      if (eye) {
        const cam = offset(offset(p,p.a,-eye.back),p.a-Math.PI/2,eye.lateral??0)
        this.camera.position.set(cam.x,ledge+eye.height,cam.y)
        this.face(p.a,eye.pitch,this.cast.handsCamera.fov)
        return
      }
      const amount = clamp(c.speed / 1.84, 0, 1.12) * options.bob
      const lateral = .018 * amount * Math.sin(this.bob)
      const cam = offset(p, yaw + Math.PI / 2, lateral)
      this.camera.position.set(cam.x, ledge + 1.588 - Math.cos(this.bob * 2) * .022 * amount, cam.y)
      this.face(yaw, pitch + .0028 * Math.sin(this.bob) * amount, clamp(options.fov + 6, 45, 92))
    } else {
      const scale = this.reach / arm
      const x = p.x + (wanted.x - p.x) * scale, y = p.y + (wanted.y - p.y) * scale
      const elevation = clamp(ledge + options.height + (combat ? .46 : pursuit ? .42 : 0) - this.reach * Math.sin(pitch), ledge + .34, ledge + 2.44)
      this.camera.position.set(x, elevation, y)
      let tilt = Math.atan2(ledge + options.height - elevation, Math.max(.01, horizontal * scale))
      if (c.fighting || result) {
        const foe = c.opponent
        const target = { x: p.x + (foe.x - p.x) * .49, y: p.y + (foe.y - p.y) * .49 }
        aim = bearing({ x, y }, target)
        tilt = Math.atan2(ledge + .98 - elevation, Math.max(.01, distance({ x, y }, target)))
      } else if (pursuit) {
        // Keep a view past the traveller's shoulder all the way to the call.
        // Movement still follows the player's heading, including free look.
        const lead = offset(p,yaw,Math.max(1,c.encounter.gap))
        aim = bearing({x,y},lead)
        tilt = pitch - .11
      } else {
        // Once the camera touches its vertical travel limit, keep the extra
        // look angle so a visitor can still inspect the vaults overhead.
        tilt += (pitch - tilt) * .91
      }
      this.face(aim, tilt, combat ? clamp(options.fov - 10, 43, 72) : options.fov)
    }
  }

  paint(c, dt, state = {}) {
    this.renderer.info.reset()
    const hour=state.roller?.hour ?? c.hour
    if (this.lighting.hour !== hour) this.lighting.setHour(hour, dt > 0 && !state.roller ? 1.55 : 0)
    this.frame(c, dt, state)
    const speaker=state.roller ? c.band.site : state.speaker
    this.lastSpeaker = !!speaker
    this.cast.update(c, this.camera, dt, { ...state, speaker, first: this.first, steady: this.options.bob === 0 })
    if (state.conversation?.node === 'rope' && state.speaker) this.frame(c, 0, state)
    // During a conversation and in the lighting tools, game time is paused.
    // Keep the street moving without advancing the visitor or the duel.
    this.crowd?.update(c, this.camera, state.playing ? 0 : dt, state.speaker)
    this.rain.update(this.camera, dt)
    this.practiceLight.update(c.lesson,this.lighting,this.cast.portraitLight,this.options.bob===0,this.rain.sound.rain)
    if (this.waterView) this.water.light(this.cast.portraitLight,hour)
    this.band.update(c,state.roller)
    this.portraits.weather(this.cast.actors,this.rain,c.player)
    this.district.update(this.camera, dt)
    const review = this.finish.temporalMode === 'motion' ? {
      cut: [hour, this.first, speaker?.id, state.conversation?.node, !!state.roller].join('/')
    } : undefined
    this.finish.render(this.scene, this.camera, review)
    this.cast.renderArms(this.renderer, this.camera, this.lighting)
  }

  project(site, lift = 2) {
    const v = toWorld(site, this.projected)
    v.y += lift
    v.project(this.camera)
    return { x: (1 + v.x) * .5, y: (1 - v.y) * .5, behind: v.z > 1 || v.z < -1 }
  }

  release() {
    this.practiceLight?.release()
    this.water?.release()
    this.band?.release()
    this.rain?.release()
    this.crowd?.release()
    this.district?.release()
    this.cast?.release()
    this.finish?.release()
    if (this.lighting?.release) this.lighting.release()
    else this.lighting?.sun?.shadow?.dispose?.()
    this.scene.environment?.dispose()
    this.renderer.dispose()
  }
}

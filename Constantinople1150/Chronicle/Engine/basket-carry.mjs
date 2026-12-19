// The wrist defines both position and handle direction. Only twisting around
// that line is free. Artist-authored clips take precedence over the small
// analytical arm solve for early cast packs.
import * as THREE from 'three'
import { BasketProp } from './basket-prop.mjs'
import { clamp } from './ground.mjs'

const vec = () => new THREE.Vector3()
const quat = () => new THREE.Quaternion()
const right = vec().set(1, 0, 0), up = vec().set(0, 1, 0), forward = vec().set(0, 0, 1)
const position = bone => bone.getWorldPosition(vec())

// Orient a bone in the existing shoulder plane without changing its length
// or the rotation of any ancestor. This is only needed by the older pack.
function setWorld(bone, rotation) {
  bone.quaternion.copy(bone.parent.getWorldQuaternion(quat()).invert().multiply(rotation))
  bone.updateWorldMatrix(false, true)
}
function aim(bone, child, target) {
  const origin = position(bone)
  const q = quat().setFromUnitVectors(position(child).sub(origin).normalize(), target.sub(origin).normalize())
  setWorld(bone, q.multiply(bone.getWorldQuaternion(quat())))
}

class EarlyGrip {
  constructor(actor) {
    this.actor = actor
    this.bones = ['upperarm_r', 'lowerarm_r', 'hand_r'].map(k => actor.object.getObjectByName(k))
    this.rest = this.bones.map(quat)
    this.valid = this.bones.every(Boolean) && actor.grip?.parent === this.bones[2]
  }

  apply(speed, steady) {
    if (!this.valid) return
    const { object, grip, phase } = this.actor
    const [arm, elbow, wrist] = this.bones
    this.bones.forEach((b, i) => this.rest[i].copy(b.quaternion))
    this.changed = true
    const shoulder = position(arm)
    const a = position(elbow).distanceTo(shoulder)
    const b = position(elbow).distanceTo(position(wrist))
    const heading = object.getWorldQuaternion(quat())
    const hand = heading.clone().multiply(quat().setFromAxisAngle(right, Math.PI / 2))
      .multiply(grip.quaternion.clone().invert())
    const step = steady ? 0 : clamp(speed / 1.6, 0, 1) * Math.sin(phase * 2 * Math.PI)
    const target = vec().set(-.427, object.worldToLocal(shoulder.clone()).y - .463, .134 + .052 * step)
    object.localToWorld(target).sub(grip.position.clone().applyQuaternion(hand))
    const direction = target.clone().sub(shoulder).normalize()
    const d = clamp(shoulder.distanceTo(target), Math.abs(a - b) + .002, a + b - .003)
    const reach = (d * d + a * a - b * b) / (2 * d)
    const pole = vec().set(-.24, 0, -1).applyQuaternion(heading)
    pole.addScaledVector(direction, -pole.dot(direction)).normalize()
    const bend = shoulder.clone().addScaledVector(direction, reach)
      .addScaledVector(pole, Math.sqrt(Math.max(0, a * a - reach * reach)))
    aim(arm, elbow, bend)
    aim(elbow, wrist, shoulder.addScaledVector(direction, d))
    setWorld(wrist, hand)
  }

  restore() {
    if (!this.changed) return
    this.bones.forEach((b, i) => b.quaternion.copy(this.rest[i]))
    this.bones[0].updateWorldMatrix(true, true)
    this.changed = false
  }
}

export class BasketCarry {
  constructor(scene, actor) {
    this.actor = actor
    this.view = actor?.actor.kind === 'view'
    this.older = actor?.grip && !this.view ? new EarlyGrip(actor) : null
    this.scene = scene
    this.handle = quat()
    this.shaft = vec()
    this.vertical = vec()
    this.lateral = vec()
    this.basis = new THREE.Matrix4()
    this.last = vec()
    this.motion = vec()
    this.velocity = vec()
    this.tilt = quat()
    this.angle = this.rate = 0
  }

  get available() {
    return !!(this.actor?.grip && (this.actor.clips.carry || this.older?.valid))
  }

  // Call once every frame, including hidden frames, before normal playback.
  // Returns true if the controller took ownership of this particular pose.
  play(dt, movement, load, { steady = false, shown = this.actor?.object.visible } = {}) {
    this.older?.restore()
    const { speed = 0, motion, weapon, pose, speak } = movement
    if (!shown || !load || weapon || pose || speak || (motion?.action && motion.action !== 'idle') || !this.available)
      return this.hide()
    const actor = this.actor
    const gait = speed > 2.85 ? 'run' : speed > .08 ? 'walk' : ''
    const authored = gait ? 'carry_' + gait : 'carry'
    const name = actor.clips[authored] ? authored : gait ? 'armed_' + gait : 'ready'
    if (!actor.clips[name] || (authored !== name && !this.older?.valid)) return this.hide()
    const clip = actor.clips[name]
    if (actor.current !== name) actor.elapsed = 0
    actor.elapsed += dt
    if (gait) actor.phase = (actor.phase + dt * speed / (clip.stride || 1.4)) % 1
    const t = gait ? actor.phase * clip.seconds : actor.elapsed % clip.seconds
    actor.cross = Math.max(0, actor.cross - dt)
    actor.item(null)
    actor.setPose(name, t, steady || !this.visible ? 0 : .14)
    if (name !== authored) this.older.apply(speed, steady)
    this.follow(dt, load, steady)
    return true
  }

  // Also usable after an exact-time sample of a pickup or handoff clip.
  follow(dt, load, steady = false) {
    if (!this.prop) {
      this.prop = new BasketProp(this.actor.library)
      if (this.view) this.prop.object.traverse(o => { o.castShadow = o.receiveShadow = false })
      this.scene.add(this.prop.object)
    }
    const prop = this.prop.set(load).object
    const { grip } = this.actor
    prop.visible = true
    grip.getWorldPosition(prop.position)
    grip.getWorldQuaternion(this.handle)
    this.shaft.copy(up).applyQuaternion(this.handle)
    this.vertical.copy(up)
    if (this.view) this.vertical.applyQuaternion(this.actor.object.quaternion)
    this.lateral.crossVectors(this.vertical, this.shaft)
    if (this.lateral.lengthSq() < .0001) this.lateral.copy(right).applyQuaternion(this.handle)
    this.lateral.normalize()
    this.vertical.crossVectors(this.shaft, this.lateral).normalize()
    this.basis.makeBasis(this.lateral, this.vertical, this.shaft)

    // A damped pendulum, driven by acceleration of the hand across the
    // handle. Settle discontinuities such as teleportation or camera cuts.
    const p = prop.position
    if (!this.visible || steady || dt > .15 || dt < 0 || this.last.distanceToSquared(p) > 1) {
      this.angle = this.rate = 0
      this.velocity.set(0, 0, 0)
    } else if (dt > 0) {
      this.motion.subVectors(p, this.last).multiplyScalar(1 / dt)
      const dv = this.motion.sub(this.velocity).multiplyScalar(1 - Math.exp(-18 * dt))
      this.velocity.add(dv)
      const acceleration = clamp(dv.dot(this.lateral) / dt, -8, 8)
      const length = load.loaves ? .223 : .255
      const damping = load.loaves ? 4.1 : 5.7
      const n = Math.ceil(dt * 120), step = dt / n
      for (let i = 0; i < n; i++) {
        const restoring = 9.81 * Math.sin(this.angle) + acceleration * Math.cos(this.angle)
        this.rate -= (restoring / length + damping * this.rate) * step
        this.angle += this.rate * step
        // The wearer's leg is on the positive side of this axis.
        if (this.angle < -.29 || this.angle > .038) {
          this.angle = clamp(this.angle, -.29, .038)
          this.rate *= -.12
        }
      }
    }
    this.last.copy(p)
    prop.quaternion.setFromRotationMatrix(this.basis).multiply(this.tilt.setFromAxisAngle(forward, this.angle))
    prop.updateMatrixWorld(true)
    this.visible = true
    return this.prop
  }

  hide() {
    this.older?.restore()
    if (this.prop) this.prop.object.visible = false
    this.visible = false
    return false
  }

  release() {
    this.hide()
    this.prop?.release()
    this.prop = null
  }
}

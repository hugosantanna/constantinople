import { Quaternion, Vector3 } from 'three'

const step = 1 / 120
const localAxis = new Vector3(0, 1, 0)
const span = new Vector3()
const lift = new Quaternion()

function point(pose, y) {
  return localAxis.clone().applyQuaternion(pose.q).multiplyScalar(y).add(pose.p)
}

// At concession the fighter lets go. Integrate both ends at 120 Hz so one
// end can touch the paving and bounce while the other is still descending.
// Keep the release samples so the workshop can scrub backwards exactly.
export class Rod {
  constructor(bounds, start, previous, interval, floor) {
    const [lo, hi] = bounds
    this.offset = lo[1]
    this.length = hi[1] - lo[1]
    this.radius = Math.max(.009, Math.min(.04, (hi[0] - lo[0]) * .5))
    this.start = start
    this.floor = floor
    this.axis = localAxis.clone().applyQuaternion(start.q)
    this.samples = [lo[1], hi[1]].map(y => {
      const p = point(start, y)
      const v = p.clone().sub(point(previous, y)).divideScalar(interval).clampLength(0, 4.6)
      return { p, v }
    })
    this.reset()
  }

  reset() {
    this.ends = this.samples.map(({ p, v }) => ({ p: p.clone(), v: v.clone(), last: p.clone() }))
    this.steps = 0
    this.firstImpact = null
    this.speed = 0
  }

  integrate() {
    const [a, b] = this.ends
    this.steps++
    for (const end of this.ends) {
      end.last.copy(end.p)
      end.v.y -= 9.81 * step
      end.p.addScaledVector(end.v, step)
      end.bounce = null
    }
    for (let i = 0; i < 9; i++) {
      span.subVectors(b.p, a.p)
      const length = Math.max(1.e-6, span.length())
      span.multiplyScalar(.5 * (1 - this.length / length))
      a.p.add(span)
      b.p.sub(span)
      for (const end of this.ends) {
        const y = this.floor(end.p.x, end.p.z) + this.radius
        if (end.p.y >= y) continue
        end.p.y = y
        if (!this.firstImpact && end.v.y < -.42) {
          this.firstImpact = this.steps * step
          this.speed = -end.v.y
        }
        end.bounce = end.v.y < -.58 ? -end.v.y * .21 : 0
      }
    }
    for (const end of this.ends) {
      end.v.subVectors(end.p, end.last).divideScalar(step)
      if (end.bounce !== null) {
        end.v.x *= .81
        end.v.z *= .81
        end.v.y = end.bounce
      }
    }
  }

  sample(time, object) {
    const steps = Math.round(Math.min(3, Math.max(0, time)) / step)
    if (steps < this.steps) this.reset()
    while (this.steps < steps) this.integrate()
    const [a, b] = this.ends
    const axis = span.subVectors(b.p, a.p).normalize()
    lift.setFromUnitVectors(this.axis, axis)
    object.quaternion.copy(this.start.q).premultiply(lift)
    object.position.copy(a.p).addScaledVector(axis, -this.offset)
    return this.firstImpact
  }
}

export class Concession {
  constructor(scene) { this.scene = scene }
  clear() {
    this.object?.removeFromParent()
    if (this.held) this.held.visible = this.actor.prop === this.held
    this.held = this.actor = this.object = this.body = null
    this.played = false
  }

  update(actor, ground, landing) {
    if (!actor?.prop || !['yield', 'staff_yield'].includes(actor.current)) {
      if (this.actor) this.clear()
      return
    }
    const clip = actor.clips[actor.current]
    const sec = actor.actions[actor.current].time
    if (!clip.contact || sec < clip.contact) {
      if (this.actor) this.clear()
      return
    }
    if (this.actor !== actor || this.held !== actor.prop) {
      this.clear()
      this.actor = actor
      this.held = actor.prop
      const pose = t => {
        actor.setPose(actor.current, t)
        return { p: this.held.getWorldPosition(new Vector3()), q: this.held.getWorldQuaternion(new Quaternion()) }
      }
      const h = 1 / 60
      const earlier = pose(clip.contact - h)
      const now = pose(clip.contact)
      actor.setPose(actor.current, sec)
      const geometry = actor.library.assets[actor.equipped]
      const level = actor.actor.kind === 'view' ? -1.58 : actor.object.position.y
      this.body = new Rod(geometry.bounds, now, earlier, h, (x, z) => ground?.height(x, z) ?? level)
      this.object = this.held.clone()
      this.object.visible = true
      this.held.visible = false
      this.scene.add(this.object)
    }
    this.held.visible = false
    const hit = this.body.sample(sec - clip.contact, this.object)
    if (hit && !this.played) {
      this.played = true
      landing?.(this.body.speed, actor.equipped)
    }
  }
}

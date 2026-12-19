import { Vector3, Vector4 } from 'three'
import { period } from './weather.mjs'

// The roof atlas is in district metres, with height last. A quadratic
// B-spline spans about a shoulder width on the .192 m chart. Read
// individual heights, then filter exposure across the edge of the eave.
export function castExposure(roofs, x, y, z, height, wind = 0, scratch = {}) {
  x -= .854 * wind * .105
  y += .52 * wind * .105
  const { grid, pitch:p } = roofs
  const dx = (x-grid.x)/p, dy = (y-grid.y)/p
  const tx = dx-Math.floor(dx), ty = dy-Math.floor(dy)
  x += (.5-tx)*p
  y += (.5-ty)*p
  const left = .5*(1-tx)**2, right = .5*tx*tx
  const near = .5*(1-ty)**2, far = .5*ty*ty
  const open = (a,b) => {
    const cell = roofs.sample(a,b,scratch)
    return !cell || cell.top < z + height*.81 ? 1 : 1-cell.cover
  }
  const row = b => left*open(x-p,b) + (1-left-right)*open(x,b) + right*open(x+p,b)
  const exposure = near*row(y-p) + (1-near-far)*row(y) + far*row(y+p)
  return exposure > .99999 ? 1 : exposure < .00001 ? 0 : exposure
}

function garment(name) {
  if (/^Portrait\d+$/.test(name)) return 'skin'
  switch (name) {
    case 'Homespun': return 'linen'
    case 'MadderWool': return 'wool'
    case 'TravelLinen': return 'padded'
    case 'Brocade': case 'WovenBands': return 'trim'
    case 'Cobbler': case 'TravelLeather': return 'leather'
    case 'Lock': return 'hair'
    default: return null
  }
}

// The game, first-person arms, fitted sleeves and coat share a single
// exposure per wearer. No data crosses a library or a weather preview.
function wearer(descriptor) {
  if (descriptor.kind === 'view') return 'player'
  if (descriptor.kind === 'fitting') return descriptor.actor === 'player_view' ? 'player' : descriptor.actor
  return descriptor.file?.replace(/\.glb$/, '')
}

function follow(value, target, dt, rise, decay) {
  return target + (value-target)*Math.exp(-dt/(target > value ? rise : decay))
}

export class RainCast {
  constructor() {
    this.slots = new Map()
    this.pending = new Set()
    this.bound = new WeakSet()
    this.separated = new WeakSet()
    this.enabled = false
    this.cell = {}
    this.origin = { value: 0 }
    this.viewLift = { value: 1.527 }
    this.cycle = { value: 0 }
  }

  // Characters/viewmodel.py rebases both arms at the head. Restore
  // height above the sole for the shared sleeve and wrist charts,
  // independently of which glTF request finishes first.
  register(scene, descriptor) {
    if (wearer(descriptor) !== 'player') return
    const shoulder = scene.getObjectByName('upperarm_l')
    if (!shoulder) return
    const y = shoulder.getWorldPosition(new Vector3()).y
    if (descriptor.kind === 'view' || descriptor.actor === 'player_view') this.viewY = y
    else this.bodyY = y
    if (Number.isFinite(this.viewY) && Number.isFinite(this.bodyY)) {
      this.viewLift.value = this.bodyY - this.viewY
    }
  }

  slot(id) {
    let slot = this.slots.get(id)
    if (!slot) {
      slot = { water: { value: new Vector4(0,0,0,0) }, histories: new WeakMap() }
      this.slots.set(id, slot)
    }
    return slot
  }

  bind(material, descriptor) {
    const id = wearer(descriptor), kind = garment(material.name)
    if (!id || !kind) return null
    if (!this.enabled) this.pending.add(material)
    this.bound.add(material)
    const lift = descriptor.kind === 'view' || descriptor.actor === 'player_view' ? this.viewLift : this.origin
    return { kind, water: this.slot(id).water, lift, cycle:this.cycle }
  }

  // A previous cache can borrow an existing actor for a street watcher.
  // SkeletonUtils shares that actor's materials. Give the second wearer
  // its own uniform, retaining all textures, programs and geometry.
  separate(object, water) {
    if (this.separated.has(object)) return
    const copies = new Map()
    object.traverse(part => {
      const m = part.material
      if (!this.bound.has(m)) return
      if (!copies.has(m)) {
        const copy = m.clone()
        copy.customProgramCacheKey = m.customProgramCacheKey
        copy.onBeforeCompile = (shader, renderer) => {
          m.onBeforeCompile(shader, renderer)
          shader.uniforms.garmentWater = water
        }
        m.addEventListener('dispose', () => copy.dispose())
        copies.set(m, copy)
      }
      part.material = copies.get(m)
    })
    this.separated.add(object)
  }

  update(actors, rain, player) {
    const { clock, roofs } = rain
    const { rain:fall, wetness, gust } = clock.current
    if (!roofs || !(fall || wetness)) {
      if (this.wet) for (const slot of this.slots.values()) {
        slot.water.value.set(0,0,0,0)
        slot.histories.delete(clock)
      }
      this.wet = false
      return
    }
    if (!this.enabled) {
      this.enabled = true
      for (const m of this.pending) m.needsUpdate = true
      this.pending.clear()
    }
    this.wet = true
    const wind = Math.min(1.9, gust*(rain.lighting?.options.wind ?? 1))
    const time = clock.elapsed
    this.cycle.value = (time % period)/period
    for (const id in actors) {
      const actor = actors[id]
      const hero = id === 'player' && player
      if (!hero && !actor.object.visible) continue
      const slot = this.slot(id)
      if (actor.id !== id) this.separate(actor.object, slot.water)
      const pos = actor.object.position
      const x = hero ? hero.x : pos.x, y = hero ? hero.y : pos.z, z = hero ? hero.z : pos.y
      const exposed = castExposure(roofs,x,y,z,actor.actor.height || 1.73,wind,this.cell)
      const film = exposed*fall
      const target = Math.min(1, .54*Math.sqrt(wetness) + .53*fall)*exposed
      const splash = wetness*exposed

      // Seek, teleport and instantaneous weather changes go straight to
      // equilibrium. A normal walk under cover lets the fibres drain slowly.
      let saved = slot.histories.get(clock)
      const dt = saved ? time-saved.time : 0
      if (!saved || dt < 0 || dt > 3 || (saved.profile !== clock.profile && !clock.transition) ||
          Math.hypot(x-saved.x,y-saved.y) > (dt === 0 ? .03 : 2.2)) {
        saved = { soak: target, hem: splash }
        slot.histories.set(clock,saved)
      } else if (dt > 0) {
        saved.soak = follow(saved.soak, target, dt, 1.5, 19)
        saved.hem = follow(saved.hem, splash, dt, .7, 13)
      }
      saved.x = x
      saved.y = y
      saved.profile = clock.profile
      saved.time = time
      // The last seconds of a weather blend can take the road all the way
      // to zero before a garment finishes draining. Taper that remainder.
      const fade = Math.min(1, 16*(fall+wetness))
      slot.water.value.set(saved.soak*fade, film, saved.hem*fade, wind)
    }
  }
}

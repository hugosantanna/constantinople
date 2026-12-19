import * as THREE from 'three'
import { asset } from './assets.mjs'
import { WeatherClock, shelterAt, weatherProfile } from './weather.mjs'
import { rainRoofs } from './rain-roofs.mjs'
import { RainDrops } from './rain-drops.mjs'
import { bindRainSurface, setRainSurface } from './rain-surface.mjs'

export class Rain {
  constructor(scene, data, lighting, profile, loader = asset) {
    this.scene = scene
    this.data = data
    this.lighting = lighting
    this.profile = profile
    this.loader = loader
    this.clock = new WeatherClock()
    this.sound = {}
    this.listen = new THREE.Vector3()
    this.pending = false
    this.revision = 0
    this.lastListen = -1
    this.requested = this.clock.profile
  }

  get ready() { return Boolean(this.data.rain && this.data.stone) }

  // Use a separate clock for the reference half of a comparison. Reapplying
  // the pinned take to the live clock would restart a passing storm on pan.
  preview(profile, seconds, draw) {
    const clock = this.clock
    const reference = new WeatherClock()
    reference.elapsed = seconds
    reference.set(profile)
    this.clock = reference
    try { return draw() }
    finally {
      this.clock = clock
      this.lastListen = -1
    }
  }

  async set(profile, seconds = 0) {
    const id = ++this.revision
    const request = typeof profile === 'string' ? weatherProfile(profile) : weatherProfile(profile.name,profile)
    this.requested = request
    this.error = null
    try {
      const need = request.name === 'passing' || request.rain || request.wetness || request.drop
      if (need && !this.roofs) {
        if (!this.ready) throw Error('Update the district shelter survey with Develop.cmd PrepareRPG.')
        this.pending = true
        const roofs = await rainRoofs(this.data,this.loader)
        if (this.revision !== id) return false
        this.roofs = roofs
        this.drops = new RainDrops(this.scene, roofs, this.profile)
        bindRainSurface(this.data.surfaces,roofs)
      }
      this.clock.set(request, this.clock.paused ? 0 : seconds)
      this.requested = this.clock.profile
      this.lastListen = -1
      return true
    } catch (error) {
      if (id === this.revision) {
        this.error = error
        this.requested = this.clock.profile
      }
      return false
    } finally {
      if (id === this.revision) this.pending = false
    }
  }

  update(camera, dt) {
    const wet = this.clock.advance(dt)
    const light = this.lighting
    light.setCloudBank(wet.bank)
    if (this.roofs) setRainSurface(this.data.surfaces, wet)
    light.update(camera,dt)
    this.drops?.update(wet,this.clock.elapsed,light,light.renderer,camera)
    if (!this.roofs) return
    const s = this.sound
    s.rain = wet.rain
    s.wetness = wet.wetness
    s.wind = Math.min(1, wet.gust*light.options.wind)
    s.drop = wet.drop
    if (s.rain + s.drop < .001 && wet.wetness < .001) return
    if (this.lastListen >= 0 && this.clock.elapsed >= this.lastListen && this.clock.elapsed - this.lastListen < .078 && dt > 0) return
    this.lastListen = this.clock.elapsed
    const p = camera.position, look = camera.getWorldDirection(this.listen)
    shelterAt(this.roofs,p.x,p.z,p.y,Math.atan2(look.z,look.x),s)
    const roof = this.roofs.sample(p.x,p.z)
    // The survey gives height, not the actual roof material. Approximate
    // a hanging shade, a gallery deck and a high roof by vertical span.
    s.surface = s.shelter < .5 || !roof ? 'stone' :
      roof.top - roof.under < .21 ? 'cloth' : roof.top < 4.7 ? 'wood' : 'tile'
  }

  release() {
    this.revision++
    this.pending = false
    this.drops?.release()
    if (this.roofs) {
      setRainSurface(this.data.surfaces,{})
      bindRainSurface(this.data.surfaces,null)
      this.roofs.texture.dispose()
    }
    this.drops = this.roofs = null
  }
}

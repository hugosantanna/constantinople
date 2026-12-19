import { bearing, clamp, distance } from './ground.mjs'
import { RainSound } from './rain-sound.mjs'

const environment = [
  ['LoopBreeze', 0, 0, 0, .34],
  ['LoopEvening', 0, 0, 0, .56],
  ['LoopOven', -140.15, 136.08, 11, .59],
  ['LoopVoices0', -216.9, 141.9, 32, .36],
  ['LoopVoices1', -131.5, 117.3, 28, .38],
  ['LoopSpout', -173.9, 155.6, 13, .46],
  ['LoopCourt', -75.595, 0, 27, .46]
]

export class Sound {
  constructor() {
    this.pending = new Map()
    this.rooms = []
    this.stepCount = 0
    this.foot = 0
    this.distance = .27
    this.volume = 0
  }

  begin(level) {
    if (!window.AudioContext) return
    if (!this.ctx) {
      const c = this.ctx = new AudioContext({ latencyHint: 'interactive' })
      this.master = c.createGain()
      this.master.gain.value = 0
      this.master.connect(c.destination)
      this.rain = new RainSound(c, this.master)
      for (const [key, x, y, radius, strength] of environment) {
        this.buffer(key).then(sample => {
          if (!sample) return
          const gain = c.createGain(), pan = c.createStereoPanner()
          const sound = c.createBufferSource()
          sound.buffer = sample
          sound.loop = true
          gain.gain.value = 0
          sound.connect(gain).connect(pan).connect(this.master)
          sound.start()
          this.rooms.push({ key, x, y, radius, strength, gain, pan })
        })
      }
      for (const id of ['Road0', 'Road1', 'Crust', 'SmallChange', 'Shuttle']) this.buffer(id)
    }
    if (this.ctx.state === 'suspended') this.ctx.resume().catch(() => {})
    this.set(level)
  }

  set(level) {
    this.volume = level
    this.rain?.setEnabled(level > 0)
    if (this.master) this.master.gain.setTargetAtTime(level, this.ctx.currentTime, .035)
  }

  buffer(id) {
    if (!this.pending.has(id)) this.pending.set(id,
      fetch('/assets/sounds/' + id + '.wav').then(r => {
        if (!r.ok) throw Error('Unavailable local recording')
        return r.arrayBuffer()
      }).then(bytes => this.ctx.decodeAudioData(bytes)).catch(() => null))
    return this.pending.get(id)
  }

  async play(id, amount = .35, pan = 0, rate = 1) {
    if (!this.ctx || !this.volume) return
    const sample = await this.buffer(id)
    if (!sample || !this.volume || document.hidden) return
    const c = this.ctx, gain = c.createGain(), stereo = c.createStereoPanner()
    const sound = c.createBufferSource()
    sound.buffer = sample
    sound.playbackRate.value = rate
    gain.gain.value = amount
    stereo.pan.value = clamp(pan, -1, 1)
    sound.connect(gain).connect(stereo).connect(this.master)
    sound.start()
    sound.onended = () => { sound.disconnect(); gain.disconnect(); stereo.disconnect() }
  }

  wood(strong, parry) {
    if (!this.volume || !this.ctx) return
    const c = this.ctx, now = c.currentTime
    const pitch = (parry ? 1.3 : strong ? .88 : 1) * (.95 + .1 * Math.random())
    for (const [frequency, amplitude, decay] of [[126, .27, .095], [369, .1, .07], [840, .12, .041], [1620, .05, .038]]) {
      const oscillator = c.createOscillator(), gain = c.createGain()
      oscillator.frequency.setValueAtTime(frequency * pitch, now)
      oscillator.frequency.exponentialRampToValueAtTime(frequency * pitch * .74, now + .06)
      gain.gain.setValueAtTime(amplitude * (strong ? 1.2 : .87), now)
      gain.gain.exponentialRampToValueAtTime(.0001, now + decay)
      oscillator.connect(gain).connect(this.master)
      oscillator.start(now)
      oscillator.stop(now + decay + .02)
      oscillator.onended = () => { gain.disconnect(); oscillator.disconnect() }
    }
  }

  swish(heavy) {
    if (!this.ctx || !this.volume) return
    const c = this.ctx, length = heavy ? .235 : .15, now = c.currentTime
    const noise = c.createBuffer(1, Math.ceil(c.sampleRate * length), c.sampleRate)
    const samples = noise.getChannelData(0)
    for (let j = 0; j < samples.length; ++j) samples[j] = (Math.random() * 2 - 1) * Math.sin(j / samples.length * Math.PI) ** 2
    const source = c.createBufferSource(), shape = c.createBiquadFilter(), gain = c.createGain()
    source.buffer = noise
    shape.type = 'bandpass'
    shape.frequency.setValueAtTime(1800, now)
    shape.frequency.exponentialRampToValueAtTime(320, now + length)
    shape.Q.value = .6
    gain.gain.value = .37
    source.connect(shape).connect(gain).connect(this.master)
    source.start()
    source.onended = () => { source.disconnect(); gain.disconnect(); shape.disconnect() }
  }

  event(event) {
    if (['hit', 'block', 'parry'].includes(event.type)) this.wood(event.action === 'heavy', event.type === 'parry')
    if (event.type === 'coins') this.play('SmallChange', .39)
    if (event.type === 'meal') this.play('Crust', .42)
    if (event.type === 'equipment') this.play('OtherStep1', .23, .2, 1.18)
    if (event.type === 'attack' && this.ctx) {
      const at = this.ctx.currentTime
      setTimeout(() => {
        if (this.ctx.currentTime - at < event.contact + .08 && !document.hidden) this.swish(event.action === 'heavy')
      }, 1000 * Math.max(0, event.contact - .145))
    }
  }

  update(c, dt, paused, weather) {
    if (!this.ctx) return
    const p = c.player, night = c.hour === 'night'
    if (!paused && c.speed > .12) {
      this.distance += dt * c.speed
      const stride = c.speed < 2.85 ? .68 : 1.23
      if (this.distance > stride) {
        this.distance -= stride
        this.foot = (this.foot + 3) % 8
        const indoor = distance(p, c.sites.counter) < 3.6
        this.play((indoor ? 'StepStone' : 'Road') + this.foot, c.speed > 2.85 ? .5 : .34,
          this.foot % 2 ? -.17 : .17, .964 + .076 * Math.random())
      }
    }
    if ((this.stepCount += dt) < .09) return
    this.stepCount = 0
    this.rain?.update(weather, { paused })
    const indoors = distance(p, c.sites.counter) < 3.6
    for (const site of this.rooms) {
      const range = site.radius ? clamp(1 - distance(site, p) / site.radius, 0, 1) : 1
      const pan = site.radius ? .77 * Math.sin(bearing(p, site) - c.view.a) : 0
      const amount = site.key === 'LoopEvening' ? Number(night) : night && site.key.includes('Voices') ? .07 : 1
      const enclosure = indoors && site.key !== 'LoopOven' ? .24 : 1
      const gain = site.strength * range ** 1.36 * amount * enclosure * (paused ? .44 : 1)
      site.gain.gain.setTargetAtTime(gain, this.ctx.currentTime, .18)
      site.pan.pan.setTargetAtTime(pan, this.ctx.currentTime, .12)
    }
  }
}

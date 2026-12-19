// Original stereo rainfall for the Mese. Both the offline checks and the
// AudioWorklet use this renderer. Samples are generated at the host rate,
// with no clips, browser dependencies or allocation in the rendering loop.
export const rainNode = 'constantinople-rain-1'

// Art direction for individual impacts, not measured historical materials.
// Centre of attack band, resonant body, decay in seconds, ring and strength.
const surfaces = {
  earth: [2450, 660, .0029, .105, .67],
  stone: [8250, 3250, .0035, .20, 1],
  wood: [3040, 710, .0068, .33, .80],
  tile: [5250, 1550, .0058, .32, .81],
  cloth: [1650, 320, .0048, .15, .60],
  water: [7700, 2860, .0055, .46, .79]
}

const unit = a => Number.isFinite(a) ? Math.min(1, Math.max(0, a)) : 0
const signed = a => Number.isFinite(a) ? Math.min(1, Math.max(-1, a)) : 0

// Wet paving stays quiet after the last actual drip. Returning null here also
// means no registration, AudioNode construction or messaging on a dry day.
export function rainMix(s, paused = false) {
  if (!s) return null
  const rain = unit(s.rain), drop = unit(s.drop)
  if (rain <= .001 && drop <= .001) return null
  return {
    rain, drop, wetness: unit(s.wetness), shelter: unit(s.shelter),
    eave: unit(s.eave), wind: unit(s.wind), pan: signed(s.pan),
    surface: typeof s.surface === 'string' && Object.hasOwn(surfaces, s.surface) ? s.surface : 'stone',
    duck: paused ? .44 : 1
  }
}

const coefficient = (hz, rate) => 1 - Math.exp(-2 * Math.PI * Math.min(rate * .4, hz) / rate)
const block = 32

// Preserve normal transients. Only a cluster of unusually close impacts
// reaches the knee. This applies to rain alone, upstream of the game master.
function limit(v) {
  if (v > .11) return .11 + (v - .11) / (1 + (v - .11) / .047)
  if (v < -.11) return -.11 + (v + .11) / (1 - (v + .11) / .047)
  return v
}

export class RainVoice {
  constructor(rate, initial, seed = 1150) {
    this.rate = rate
    this.randomState = (seed >>> 0) || 1150
    this.impactState = (this.randomState ^ 0xc17a58d1) || 307
    this.airState = (this.randomState ^ 0x9012ac4f) || 621
    this.target = initial
    this.coarse = coefficient(120, rate)
    this.near = coefficient(715, rate)
    this.presence = coefficient(2410, rate)
    this.hiss = coefficient(7550, rate)
    this.norm = Math.sqrt(rate / 48000)
    this.lag = 1 - Math.exp(-block / (rate * .087))
    this.slow = 1 - Math.exp(-block / (rate * .42))
    this.strikes = new Float32Array(3)
    for (let i = 0; i < 3; i++) this.strikes[i] = this.interval()
    // Future impacts, including the first short return from stone walls.
    this.size = Math.ceil(.24 * rate)
    this.left = new Float32Array(this.size)
    this.right = new Float32Array(this.size)
    this.at = this.count = 0
    this.low = this.middle = this.high = this.mid0 = this.mid1 = this.mid2 = this.mid3 = 0
    this.side0 = this.side1 = this.side2 = this.side3 = 0
    this.l0 = this.l1 = this.r0 = this.r1 = 0
    this.rain = this.drop = this.gust = this.gustTarget = this.gustTime = 0
    this.shelter = initial.shelter
    this.wetness = initial.wetness
    this.wind = initial.wind
    this.pan = initial.pan
    this.eave = initial.eave
    this.duck = initial.duck
    this.life = Infinity
    this.tail = Math.ceil(rate * .06)
    this.total = 0
  }

  // Independent streams keep air movement and the spacing of drops stable
  // when the surface or duration of an individual impact changes.
  random() {
    let n = this.randomState
    n ^= n << 13
    n ^= n >>> 17
    n ^= n << 5
    this.randomState = n
    return (n >>> 0) / 4294967296
  }

  interval() { return -Math.log(1 - this.random()) }

  // A single impact has a short filtered spray and one decaying material
  // mode. On saturated ground a smaller resonant bubble follows the splash.
  strike(offset, layer) {
    const wet = this.wetness, edge = this.eave
    const drip = layer === 2, roof = layer === 1
    const opening = this.pan * edge
    const spread = 2 * this.random() - 1
    const pan = signed(roof ? .77 * spread : drip ? opening + .33 * spread :
      .87 * spread * (1 - this.shelter * .66) + opening * this.shelter)
    const base = this.target.surface
    const surface = roof && base !== 'cloth' && base !== 'wood' && base !== 'tile' ? 'tile' :
      !roof && this.random() < wet * (drip ? .72 : .19) ? 'water' : base
    const spec = surfaces[surface]
    const water = surface === 'water'
    const size = .70 + this.random() * .83
    const mode = spec[1] / size * (.83 + .34 * this.random()) * (drip ? .75 : 1)
    const band = coefficient(spec[0] / size, this.rate)
    const thud = coefficient((roof ? 210 : 740) / size, this.rate)
    const life = spec[2] * size * (drip ? 1.8 : 1)
    const decay = Math.exp(-1 / (this.rate * life))
    const rise = Math.exp(-1 / (this.rate * (drip ? .00067 : .00019)))
    const delay = water ? Math.ceil(this.rate * .0027 * size) : 0
    const end = delay + Math.ceil(this.rate * life * 4.7)
    const frequency = 2 * Math.PI * Math.min(.38, mode / this.rate)
    let c = 2 * Math.cos(frequency)
    const sweep = water ? (2 * Math.cos(frequency * 1.13) - c) / (end - delay) : 0
    let y1 = 0, y2 = -Math.sin(frequency), filter = 0, body = 0, amp = 1, attack = 1
    const level = (drip ? .135 : roof ? .056 : .093) * (.46 + this.random() ** 2 * 1.24) * spec[4]
    const l = level * Math.sqrt(.5 - pan * .5), r = level * Math.sqrt(.5 + pan * .5)
    const reflect = .045 + this.shelter * (base === 'cloth' ? .05 : .18)
    const ring = spec[3]
    let start = (this.at + offset) % this.size
    let echo = (start + Math.round(this.rate * (.019 + .022 * this.random()))) % this.size
    let noise = this.impactState
    for (let i = 0; i < end; i++) {
      noise ^= noise << 13
      noise ^= noise >>> 17
      noise ^= noise << 5
      filter += (noise / 2147483648 - filter) * band
      body += (filter - body) * thud
      if (i >= delay) {
        const next = c * y1 - y2
        y2 = y1
        y1 = next
        c += sweep
      }
      const p = ((filter - body) * this.norm + y1 * ring) * amp * (1 - attack)
      this.left[start] += p * l
      this.right[start] += p * r
      this.left[echo] += p * r * reflect
      this.right[echo] += p * l * reflect
      if (++start === this.size) start = 0
      if (++echo === this.size) echo = 0
      amp *= decay
      attack *= rise
    }
    this.impactState = noise
    this.total++
  }

  // An exponential arrival clock for each kind of impact. Computed over a
  // fixed interval independent of render quantum, step rate and frame rate.
  schedule(layer, rate) {
    if (rate <= 0) return
    const advance = rate * block / this.rate
    let time = this.strikes[layer]
    while (time < advance) {
      const offset = Math.floor(block * time / advance)
      this.strike(offset, layer)
      if (layer === 2 && this.random() < .21)
        this.strike(offset + Math.round(this.rate * (.032 + this.random() * .07)), layer)
      time += this.interval()
    }
    this.strikes[layer] = time - advance
  }

  advance() {
    const s = this.target, a = this.lag
    this.rain += (s.rain - this.rain) * a
    this.drop += (s.drop - this.drop) * a
    this.shelter += (s.shelter - this.shelter) * a
    this.eave += (s.eave - this.eave) * a
    this.wetness += (s.wetness - this.wetness) * a
    this.wind += (s.wind - this.wind) * a
    this.pan += (s.pan - this.pan) * a
    this.duck += (s.duck - this.duck) * a
    if ((this.gustTime -= block) <= 0) {
      this.gustTime = this.rate * (.46 + this.random() * 1.93)
      this.gustTarget = this.random() * 2 - 1
    }
    this.gust += (this.gustTarget - this.gust) * this.slow
    const energy = this.rain ** .72 * (1 + (.12 + .12 * this.wind) * this.gust)
    const open = 1 - this.shelter, edge = this.shelter * this.eave
    const near = open + .71 * edge
    const portal = this.pan * edge
    // At a threshold the nearest outside band takes on a direction. Keep
    // some low-frequency room energy centred even deep inside the arcade.
    this.low = energy * this.norm * (.068 + .052 * near + .02 * this.wind)
    this.middle = energy * this.norm * (.020 + .061 * near)
    this.high = energy * this.norm * (.002 + (.031 + .009 * this.wind) * near * near)
    this.l = Math.sqrt(1 - .87 * portal)
    this.r = Math.sqrt(1 + .87 * portal)
    // Soften the air path before the output, especially behind the roof
    // line. This keeps the almost white fine spray from masking the street.
    this.damping = coefficient(2420 + near * 4270, this.rate)
    this.schedule(0, this.rain * (145 * open + 48 * edge))
    this.schedule(1, 93 * this.rain * this.shelter)
    this.schedule(2, (this.drop * 4.8 + this.rain * this.wetness * 2.4) *
      (.16 + .86 * this.eave + .09 * open))
  }

  retire() { this.life = Math.min(this.life, this.tail) }

  render(left, right) {
    if (!this.life) {
      left.fill(0)
      right.fill(0)
      return false
    }
    let n = this.airState
    for (let i = 0; i < left.length; i++) {
      if (!this.count) this.advance()
      this.count = (this.count + 1) % block
      n ^= n << 13
      n ^= n >>> 17
      n ^= n << 5
      const mid = n / 2147483648
      n ^= n << 13
      n ^= n >>> 17
      n ^= n << 5
      const side = n / 2147483648
      this.mid0 += (mid - this.mid0) * this.coarse
      this.mid1 += (mid - this.mid1) * this.near
      this.mid2 += (mid - this.mid2) * this.presence
      this.mid3 += (mid - this.mid3) * this.hiss
      this.side0 += (side - this.side0) * this.coarse
      this.side1 += (side - this.side1) * this.near
      this.side2 += (side - this.side2) * this.presence
      this.side3 += (side - this.side3) * this.hiss
      const low = this.low * (this.mid1 - this.mid0)
      const diff = .34 * this.low * (this.side1 - this.side0)
      const air = this.middle * (this.mid2 - this.mid1) + this.high * (this.mid3 - this.mid2)
      const wide = .58 * this.middle * (this.side2 - this.side1) + .82 * this.high * (this.side3 - this.side2)
      const at = this.at
      const a = this.damping
      this.l0 += a * (low + diff + (air + wide) * this.l + this.left[at] - this.l0)
      this.r0 += a * (low - diff + (air - wide) * this.r + this.right[at] - this.r0)
      this.l1 += a * (this.l0 - this.l1)
      this.r1 += a * (this.r0 - this.r1)
      const volume = this.duck * Math.min(1, this.life / this.tail)
      left[i] = limit(this.l1 * 1.39) * volume
      right[i] = limit(this.r1 * 1.39) * volume
      this.left[at] = this.right[at] = 0
      if (++this.at === this.size) this.at = 0
      if (!--this.life) {
        left.fill(0, i + 1)
        right.fill(0, i + 1)
        return false
      }
    }
    this.airState = n
    return true
  }
}

if (typeof registerProcessor === 'function') {
  class RainProcessor extends AudioWorkletProcessor {
    constructor({ processorOptions: { initial, seed } }) {
      super()
      this.voice = new RainVoice(sampleRate, initial, seed)
      this.port.onmessage = e => {
        if (e.data === 'stop') this.voice.life = 0
        else if (e.data === 'fade') this.voice.retire()
        else this.voice.target = e.data
      }
    }

    process(_, outputs) {
      const active = this.voice.render(outputs[0][0], outputs[0][1])
      if (!active) {
        this.port.postMessage('ended')
        this.port.close()
      }
      return active
    }
  }
  registerProcessor(rainNode, RainProcessor)
}

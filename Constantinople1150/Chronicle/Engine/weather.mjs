import { clamp } from './ground.mjs'

// Water on the paving outlasts the downpour. Cloud, falling water and
// runoff have separate clocks, independent of the player's save and hour.
const state = (bank, rain, wetness, gust, drop) => Object.freeze({ bank, rain, wetness, gust, drop })
export const fronts = Object.freeze({
  clear: state(0,0,0,0,0),
  overcast: state(.87,0,0,.32,0),
  rain: state(.81,.52,.72,.41,.39),
  downpour: state(1,.95,.98,.8,.92),
  after: state(.22,0,.84,.17,.37)
})
export const waterKeys = Object.freeze(Object.keys(fronts.clear))
const cycle = [
  [0, fronts.clear], [22, state(.48,0,0,.42,0)], [42, state(.84,.09,.018,.54,0)],
  [68, state(.97,.82,.45,.79,.34)], [84, fronts.downpour],
  [99, state(.91,.61,1,.63,.98)], [122, state(.73,.12,.95,.25,.86)],
  [136, state(.64,0,.94,.2,.72)], [156, fronts.after],
  [178, state(.07,0,.64,.08,.085)], [214, state(.02,0,.22,.035,0)], [240, fronts.clear]
]
export const period = cycle.at(-1)[0]
export const weatherNames = Object.freeze([...Object.keys(fronts), 'passing'])
const fraction = v => clamp(v, 0, 1)

function interpolate(a, b, t, out) {
  const blend = t*t*(3 - 2*t)
  for (const key of waterKeys) out[key] = a[key] + (b[key] - a[key]) * blend
  return out
}

export function passing(seconds, out = {}) {
  const s = Number.isFinite(seconds) ? (seconds % period + period) % period : 0
  const i = cycle.findIndex(([time]) => time > s)
  const [start,a] = cycle[i-1], [end,b] = cycle[i]
  return interpolate(a,b,(s-start)/(end-start),out)
}

export function weatherProfile(name, edits = {}) {
  const phase = Number.isFinite(edits.phase) ? clamp(edits.phase, 0, period) : 0
  if (name === 'passing') return { name, phase, ...passing(phase) }
  const preset = Object.hasOwn(fronts,name) ? name : 'clear'
  const profile = { name:preset, phase:0, ...fronts[preset] }
  for (const key of waterKeys) {
    if (Number.isFinite(edits[key])) profile[key] = fraction(edits[key])
  }
  return profile
}

export function readWeather(params) {
  const edits = {}
  for (const k of [...waterKeys,'phase']) {
    const raw = params.get(k)
    if (raw && /^-?(?:\d+\.?\d*|\.\d+)$/.test(raw)) edits[k] = Number(raw)
  }
  return weatherProfile(params.get('weather'), edits)
}

export function weatherQuery(profile) {
  const p = new URLSearchParams()
  const { name, phase } = profile
  const base = fronts[name] ?? fronts.clear
  if (name !== 'clear') p.set('weather', name)
  if (name === 'passing') {
    if (phase > 0) p.set('phase', +phase.toFixed(2))
  } else for (const k of waterKeys) if (profile[k] !== base[k]) p.set(k, +profile[k].toFixed(3))
  return p
}

export class WeatherClock {
  constructor() {
    this.profile = weatherProfile('clear')
    this.current = { ...fronts.clear }
    this.elapsed = 0
    this.transition = null
    this.paused = false
  }

  set(profile, duration = 0) {
    this.profile = weatherProfile(profile.name, profile)
    const { name, phase } = this.profile
    if (name === 'passing') this.elapsed = phase
    this.transition = Number.isFinite(duration) && duration > 0 ?
      { start:{ ...this.current }, elapsed:0, duration } : null
    this.advance(0)
  }

  advance(dt) {
    const p = this.profile
    const t = !this.paused && Number.isFinite(dt) && dt > 0 ? dt : 0
    this.elapsed += t
    if (p.name === 'passing') {
      // Allow seeking to the final still on a paused timeline. The next
      // advancing frame wraps back to the beginning of the same shower.
      if (t || p.phase !== period) p.phase = this.elapsed % period
      passing(p.phase, p)
    }
    const blend = this.transition
    if (blend && (blend.elapsed += t) < blend.duration) {
      return interpolate(blend.start,p,blend.elapsed/blend.duration,this.current)
    }
    this.transition = null
    for (const k of waterKeys) this.current[k] = p[k]
    return this.current
  }
}

// Estimate sound coming through the nearest open edge. A direction based
// on the whole visible arc stays stable when a listener moves past a post.
export function shelterAt(roofs, x, y, height, yaw = 0, out = {}) {
  const scratch = {}
  const covered = (a, b) => {
    const cell = roofs.sample(a,b,scratch)
    if (!cell || cell.top < height + .04) return 0
    return cell.cover
  }
  let cover = covered(x,y) * 4, wx = 0, wy = 0, edge = 0
  const count = 16
  for (let i=0; i<count; i++) {
    const a = Math.PI*2*i/count, dx = Math.cos(a), dy = Math.sin(a)
    let last = covered(x + dx*.32, y + dy*.32)
    cover += last
    for (const r of [.68,1.28,2.18,3.4,5.6]) {
      const next = covered(x + dx*r, y + dy*r)
      const change = (last - next) / (1 + .5*r)
      wx += dx*change
      wy += dy*change
      edge += Math.abs(change)
      if (r === .68) cover += next
      last = next
    }
  }
  out.shelter = fraction(cover / (4+2*count))
  out.eave = fraction(edge * 3 / count)
  out.pan = clamp((wy*Math.cos(yaw) - wx*Math.sin(yaw)) / Math.max(2,Math.hypot(wx,wy)), -.96,.96)
  return out
}

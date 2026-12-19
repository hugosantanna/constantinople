// A reading of the visible line, without a recorded voice. Derive the
// phrasing once. Every mark is a time in seconds, including punctuation.
import { clamp } from './ground.mjs'

const sCurve = x => x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x)
const rise = (t, a, b) => sCurve((t - a) / (b - a))
const beat = (t, a, b, c, d) => rise(t, a, b) * (1 - rise(t, c, d))

const readers = {
  anna:     { pace: 1.07, side: -1, lead: .31, bow: 1.09, openness: 1.02 },
  irene:    { pace: .92, side: 1, lead: .46, bow: .76, openness: .83 },
  leon:     { pace: 1.03, side: 1, lead: .26, bow: 1.15, openness: 1.06 },
  zoe:      { pace: .96, side: -1, lead: .38, bow: .58, openness: .78 },
  stranger: { pace: .93, side: 1, lead: .48, bow: .53, openness: .91 },
  changer:  { pace: 1.08, side: -1, lead: .22, bow: .87, openness: .95 },
  petros:   { pace: .98, side: 1, lead: .33, bow: .76, openness: 1.03 },
  maria:    { pace: 1.12, side: 1, lead: .29, bow: .94, openness: .94 }
}

export const directionDefaults = Object.freeze({ tempo: 1, contact: 1, attention: 1, emphasis: 1 })
export const directionRanges = Object.freeze({
  tempo: [.72, 1.34], contact: [0, 1], attention: [0, 1], emphasis: [0, 1.35]
})

export function direction(values) {
  const result = { ...directionDefaults }
  for (const key of Object.keys(result)) {
    const value = values?.[key]
    if (Number.isFinite(value)) result[key] = clamp(value, ...directionRanges[key])
  }
  return result
}

export function readDirection(query) {
  const values = {}
  for (const key of Object.keys(directionDefaults)) {
    const n = query.get(key)
    if (n && /^\d(?:\.\d{1,3})?$/.test(n)) values[key] = Number(n)
  }
  return direction(values)
}

// The pose editor and a live conversation share the same sequence.
// Keep the listener in an idle clip after a single speaking gesture.
export function gestureAt(clips, start, t, end, steady = false) {
  const opening = clips[start]
  if (start === 'idle' || start === 'hold_bowl')
    return { name:start, seconds:t % opening.seconds, since:t, fade:0, before:start, at:0 }
  if (opening.hold) {
    let seconds = steady && opening.line ? opening.hold : Math.min(t, opening.hold)
    if (!opening.line && t > opening.hold)
      seconds += .052 * opening.seconds * Math.sin((t - opening.hold) * 1.38)
    return { name: start, seconds, since: t, fade: steady && opening.line ? 0 : .22, before:'idle', at:0 }
  }
  const delay = start === 'talk' ? 0 : opening.seconds
  if (t < delay) return { name: start, seconds:t, since:t, fade:.22, before:'idle', at:0 }
  const limit = Math.max(delay, Math.min(end + .13, clips.talk.seconds))
  if (t < limit) return { name:'talk', seconds:t-delay, since:t-delay, fade:.22,
    before: delay ? start : 'idle', at:delay }
  return { name:'idle', seconds:(t-limit) % clips.idle.seconds, since:t-limit, fade:.31,
    before:limit > delay ? 'talk' : start, at:limit-delay || delay }
}

export function wordsFor(line, lang) {
  return String(line?.text?.[lang] ?? line?.text?.en ?? (typeof line?.text === 'string' ? line.text : '')).trim()
}

// A broad visible shape, estimated from spelling. Use both ends of a
// cluster so the lips can round into the last vowel of "meu" or "ou".
function lipShape(vowel, lang) {
  const shape = letter => letter === 'u' ? .88 : letter === 'o' ? .66 :
    letter === 'i' || letter === 'y' ? -.26 : letter === 'e' ? -.17 : 0
  if (lang !== 'pt' && /^(oo|ou|oa)$/.test(vowel)) return [.71, vowel === 'oo' ? .88 : .58]
  return [shape(vowel[0]), shape(vowel.at(-1))]
}

export function writePart(id, line, lang = 'en', adjustments) {
  const reader = readers[id] || readers.anna
  const tuning = direction(adjustments)
  const text = wordsFor(line, lang)
  const pace = reader.pace * tuning.tempo
  const lead = line?.node === 'shutter' ? 1.48 : reader.lead
  let time = lead
  const syllables = [], phrases = []
  let start = time, phrase = []
  const close = stop => {
    if (!phrase.length) return
    const gap = (/[?!.…]/.test(stop) ? .32 : .16) / pace
    const end = time - .033
    phrases.push({ start, end, text: phrase.join(' ') + stop, question: stop.includes('?') })
    start = time += gap
    phrase = []
  }
  // Vowel clusters give rough timing in English and Portuguese. Add a
  // little space for consonants and shorten an unstressed final e.
  for (const token of text.slice(0, 1200).match(/[\p{L}\p{M}\d’'-]+|[.!?,:;…—]+/gu) || []) {
    if (/^[.!?,:;…—]+$/.test(token)) { close(token); continue }
    phrase.push(token)
    let word = token.toLowerCase().normalize('NFD').replace(/\p{M}/gu, '')
    if (lang !== 'pt' && word.length > 3) word = word.replace(/([^aeiou])e$/, '$1')
    const groups = [...word.matchAll(lang === 'pt' ? /[aeiou]+/g : /[aeiouy]+/g)]
    if (!groups.length) groups.push(Object.assign([''], { index:word.length }))
    const space = (.050 + Math.min(.076, word.length * .009)) / pace
    time += space * .46
    for (let i = 0; i < groups.length; i++) {
      const vowel = groups[i][0]
      const last = groups[i-1]
      const onset = word.slice(last ? last.index + last[0].length : 0, groups[i].index)
      const [roundIn, roundOut] = lipShape(vowel, lang)
      const wide = /[ao]/.test(vowel)
      const stop = /[mbpfv]/.test(onset)
      const stressed = word.length > 3 && (i === 0 || (lang === 'pt' && i === groups.length - 2))
      const duration = (.155 + .019 * Number(wide) + (stressed ? .034 : 0)) / pace
      const peak = time + duration * (stop ? .64 : .51)
      const strength = (wide ? .82 : .61) * (stressed ? 1.12 : .88)
      syllables.push({ peak, width: duration * (stop ? .69 : .91), strength,
        roundIn, roundOut, lift: /[lntdzs]/.test(onset) ? 1 : /[iey]/.test(vowel) ? .48 : .13,
        seal: /[mbp]/.test(onset) ? 1 : stop ? .56 : 0 })
      time += duration
    }
    time += space * .54
  }
  close('')
  const end = phrases.at(-1)?.end ?? lead
  const prop = line?.prop && !['staff', 'sword', 'baton'].includes(line.prop)
  const delay = line?.node === 'rope' ? .31 : .17
  // Hold the eye on the cord through the catch, then raise it a beat
  // before the head. The heavier pouch takes longer to settle.
  const inspect = line?.gesture==='show_purse' ? (line.prop==='purse_heavy'?1.51:1.29) :
    line?.gesture==='rub_coin' ? 1.62 : line?.gesture==='return_purse' ? 1.3 :
      line?.gesture==='inspect' ? 1.54 : 1.14
  return {
    id, lang, text, node: line?.node, phrases, syllables, lead, end, reader, tuning,
    look: prop && line?.node !== 'catch' ? [delay, line.node === 'rope' ? 4.85 :
      Math.min(end, delay + inspect)] : null
  }
}

export function readPart(part, t, steady = false) {
  const { phrases, syllables, end, lead, reader, look, tuning } = part
  const small = steady ? .24 : 1
  const voice = beat(t, lead - .09, lead + .03, end, end + .13)
  let jaw = 0, index = -1, brow = 0, nod = 0, glance = 0
  let rounding = 0, total = 0, tongueLift = 0, seal = 0
  if (voice > 0) {
    for (const s of syllables) {
      // The tongue and corners anticipate jaw opening. Blending adjacent
      // groups avoids snapping between the two target mouth shapes.
      const u = (t - s.peak) / s.width
      if (u < -2) break
      if (u > 1.2) continue
      const weight = 1 - sCurve(Math.abs(u + .105) / 1.19)
      const glide = sCurve((u + .42) / .87)
      rounding += weight * (s.roundIn + glide * (s.roundOut - s.roundIn))
      total += weight
      jaw = Math.max(jaw, (1 - sCurve(Math.abs(u))) * s.strength)
      tongueLift = Math.max(tongueLift, (1 - sCurve(Math.abs(u + .32))) * s.lift)
      seal = Math.max(seal, (1 - sCurve(Math.abs(u + .92) / .57)) * s.seal)
    }
    for (const [i, p] of phrases.entries()) {
      if (p.start > t + .19) break
      if (p.end + .47 < t) continue
      const start = p.start, tail = p.end
      if (t >= start && t < tail) index = i
      const emphasis = p.question ? 1 : .49
      brow += emphasis * beat(t, start - .11, start + .16, start + .25, start + .53)
      // A question lifts the chin. A statement lands on its last beat.
      nod += (p.question ? -.81 : .73) * beat(t, tail - .21, tail + .014, tail + .08, tail + .43)
      if (i + 1 < phrases.length && tail > lead + 1.6 && i % 2 === 1)
        glance += beat(t, tail - .09, tail + .01, tail + .34, tail + .52)
    }
  }
  const strength = reader.bow * tuning.emphasis
  const listening = rise(t, end + .13, end + .68)
  // Look away briefly while waiting. No continuous wandering during a line.
  const wait = (Math.max(0, t - end) + reader.lead) % 8.42
  const away = beat(wait, 2.57, 2.70, 3.22, 3.38) - .59 * beat(wait, 6.51, 6.65, 6.94, 7.11)
  const evidence = (delay, speed) => look && look[1] > look[0] ?
    beat(t - delay, look[0], look[0] + speed, look[1], look[1] + speed) * tuning.attention : 0
  const side = reader.side * (glance * .088 + listening * away * .149) * small
  jaw = Math.min(1, jaw * voice * reader.openness * tuning.emphasis) * (1 - seal)
  const shape = voice * sCurve((jaw - .22) / .38)
  return {
    t, index, voice, listening, jaw,
    rounding: clamp(rounding / Math.max(.45, total), -.26, .88) * shape,
    tongueLift: tongueLift * voice * (1 - seal) * sCurve(jaw / .27),
    brow: Math.min(1.24, brow * strength), nod: .043 * nod * strength * small,
    side, tilt: .014 * reader.side * strength * small * Math.sin(t * 1.28) * voice,
    look: evidence(0, .141), follow: evidence(.073, .428),
    contact: rise(t, 0, steady ? .11 : .24) * tuning.contact
  }
}

import test from 'node:test'
import assert from 'node:assert/strict'
import { RainSound } from '../Engine/rain-sound.mjs'
import { RainVoice, rainMix, rainNode } from '../Engine/rain-voice.mjs'

const open = { rain: 1, wetness: 1, wind: .5, drop: .6 }
const edge = { ...open, shelter: 1, eave: 1, pan: 1 }
const hall = { ...edge, eave: 0 }
const drops = { ...edge, rain: 0, drop: 1 }
const db = x => 10 * Math.log10(Math.max(1e-18, x))
const ratio = (a, b) => db(a / b)

function run(input, { rate = 48000, seconds = 3, paused = false, seed = 1150, size = 0 } = {}) {
  const voice = new RainVoice(rate, rainMix(input, paused), seed)
  const l = new Float32Array(Math.floor(seconds * rate)), r = l.slice()
  for (let i = 0; i < l.length; i += size || l.length)
    voice.render(l.subarray(i, i + (size || l.length)), r.subarray(i, i + (size || r.length)))
  let a = 0, b = 0, c = 0, dc = 0, peak = 0, slope = 0
  for (let i = 0; i < l.length; i++) {
    a += l[i] * l[i]
    b += r[i] * r[i]
    c += l[i] * r[i]
    dc += l[i] + r[i]
    peak = Math.max(peak, Math.abs(l[i]), Math.abs(r[i]))
    if (i) slope += (l[i] - l[i - 1]) ** 2 + (r[i] - r[i - 1]) ** 2
  }
  assert.ok(peak < .157 && peak > 0)
  assert.ok(Math.abs(dc / (2 * l.length)) < .00012)
  return { l, r, rms: db((a+b) / (2*l.length)), pan: ratio(b,a), stereo: c / Math.sqrt(a*b),
    brightness: ratio(slope, a+b), count: voice.total, peak }
}

test('a dry or invalid sky stays silent even if the pavement is still wet', () => {
  for (const state of [null, {}, { wetness: 1, wind: 1 }, { rain: Infinity, drop: NaN }])
    assert.equal(rainMix(state), null)
  assert.deepEqual(rainMix({ rain: 2, pan: -5, eave: -1, surface: 'constructor', shelter: 4 }, true),
    { rain: 1, drop: 0, wetness: 0, wind: 0, eave: 0, shelter: 1, pan: -1, duck: .44, surface: 'stone' })
})

test('seeded samples are invariant to block boundaries, including a short final quantum', () => {
  const source = run(edge, { seconds: .913 })
  for (const size of [64, 128, 359]) {
    const split = run(edge, { seconds: .913, size })
    assert.deepEqual(source.l, split.l)
    assert.deepEqual(source.r, split.r)
  }
  const next = run(edge, { seconds: .913, seed: 1151 })
  assert.notEqual(next.l[911], source.l[911])
})

test('street level, headroom and stereo width stay within budget across audio rates', () => {
  for (const rate of [22050, 32000, 44100, 48000, 96000]) {
    const s = run(open, { rate })
    assert.ok(s.rms < -28.8 && s.rms > -32, s.rms)
    assert.ok(s.stereo > .25 && s.stereo < .88, s.stereo)
    assert.ok(Math.abs(s.pan) < .65)
  }
  const normal = run(open)
  const paused = run(open, { paused: true })
  assert.ok(Math.abs(paused.rms - normal.rms - db(.44 ** 2)) < .001)
  const light = run({ ...open, rain: .15, drop: 0 })
  assert.ok(light.rms < normal.rms - 8 && light.count < normal.count / 3)
})

test('a roof suppresses the fine spray and the nearest opening moves to the correct ear', () => {
  const street = run(open), inside = run(hall), right = run(edge), left = run({ ...edge, pan: -1 })
  assert.ok(inside.rms < street.rms - 6)
  assert.ok(inside.brightness < street.brightness - 5)
  assert.ok(right.rms > inside.rms + 4)
  assert.ok(right.pan > 2 && left.pan < -2)
  const residual = run(drops, { seconds: 6 })
  assert.ok(residual.pan > 6 && residual.rms < -40)
  assert.ok(residual.count >= 8 && residual.count < 70)
  assert.ok(residual.l.filter(v => v === 0).length > 48000)
})

test('cloth, timber, tile, earth, paving and pools produce distinct local impacts', () => {
  const profiles = new Set()
  for (const surface of ['earth', 'wood', 'cloth', 'water', 'stone', 'tile']) {
    const mix = run({ ...drops, wetness: 0, surface }, { seconds: 4 })
    profiles.add(mix.rms.toFixed(2) + '/' + mix.brightness.toFixed(2))
  }
  assert.equal(profiles.size, 6)
})

test('a 60 ms weather fade writes exact silence, including the end of a partial block', () => {
  const voice = new RainVoice(48000, rainMix(open))
  const l = new Float32Array(4093), r = l.slice()
  assert.equal(voice.render(l, r), true)
  voice.retire()
  assert.equal(voice.render(l, r), false)
  assert.ok(l[0] && r[0])
  assert.ok(l.subarray(2880).every(x => x === 0) && r.subarray(2880).every(x => x === 0))
  assert.equal(voice.render(l, r), false)
  assert.ok(l.every(x => x === 0) && r.every(x => x === 0))
})

test('no graph on a dry day, no late start after hiding and no changes to the game gain', async t => {
  let registrations = 0, activate
  const context = { audioWorklet: { addModule: () => {
    registrations++
    return new Promise(resolve => { activate = resolve })
  } } }
  const master = { gain: { value: .55 } }
  const page = new EventTarget()
  const actual = Object.getOwnPropertyDescriptor(globalThis, 'AudioWorkletNode')
  t.after(() => {
    if (actual) Object.defineProperty(globalThis, 'AudioWorkletNode', actual)
    else delete globalThis.AudioWorkletNode
  })
  const sent = []
  globalThis.AudioWorkletNode = class {
    constructor(ctx, key, options) {
      assert.equal(ctx, context)
      assert.equal(key, rainNode)
      assert.deepEqual(options.outputChannelCount, [2])
      this.port = { postMessage: x => sent.push(x), close() {} }
    }
    connect(where) { assert.equal(where, master); this.live = true }
    disconnect() { this.live = false }
  }
  const rain = new RainSound(context, master, { page })
  rain.update({ rain: 0 })
  assert.equal(registrations, 0)
  rain.update(open)
  page.hidden = true
  page.dispatchEvent(new Event('visibilitychange'))
  activate()
  await rain.ready
  assert.equal(rain.node, null)
  page.hidden = false
  rain.update(open)
  await rain.ready
  const node = rain.node
  assert.ok(node.live)
  rain.update(open)
  assert.equal(sent.length, 0)
  rain.update(edge, { paused: true })
  assert.equal(sent.at(-1).duck, .44)
  rain.update(null)
  assert.equal(sent.at(-1), 'fade')
  rain.setEnabled(false)
  assert.equal(sent.at(-1), 'stop')
  assert.equal(node.live, false)
  assert.equal(rain.nodes.size, 0)
  rain.update(open)
  assert.equal(rain.node, null)
  rain.setEnabled(true)
  rain.update(open)
  await rain.ready
  assert.ok(rain.node.live)
  rain.release()
  rain.update(open)
  assert.equal(rain.nodes.size, 0)
  assert.equal(master.gain.value, .55)
  assert.equal(registrations, 1)
})

import { test } from 'node:test'
import assert from 'node:assert/strict'
import { existsSync, readFileSync } from 'node:fs'
import { gunzipSync } from 'node:zlib'
import { Streets, readTakes, sample, writePose } from '../Engine/streets.mjs'
import { Ground, distance } from '../Engine/ground.mjs'
import { Campaign } from '../Engine/campaign.mjs'

const dir = new URL('../../../Work/Chronicle/District/', import.meta.url)
const cached = key => gunzipSync(readFileSync(new URL(key + '.gz', dir)))
const data = existsSync(new URL('district.json.gz', dir)) ? JSON.parse(cached('district.json')) : null
const options = { skip: !data?.residents && 'Run Develop.cmd PrepareRPG first' }
const world = () => {
  const raw = cached(data.navigation.path)
  return { data, ground: new Ground(data.navigation, new Int16Array(raw.buffer, raw.byteOffset, raw.length / 2)) }
}

test('a walker crosses a loop seam and turns through north by the shorter route', () => {
  const previous = { x: 0, y: 2, z: 0, a: 3.1, gait: .97, rest: .99, blend: 0 }
  const person = { previous, x: 1, y: 2, z: .04, a: -3.1, gait: .07, rest: .01, blend: .4 }
  const mid = sample(person, .5)
  assert.ok(Math.abs(mid.a - Math.PI) < 1e-6)
  assert.ok(Math.abs(mid.gait - .02) < 1e-6)
  assert.ok(Math.abs(mid.rest) < 1e-6)
  assert.equal(mid.blend, .2)
  assert.equal(mid.x, .5)
  assert.equal(mid.z, .02)
})

test('poses crossfade between walk and work samples and reject missing joints', () => {
  const rig = { name: 'Test', joints: 1, tracks: Array(3).fill({ frames: 2, seconds: 1 }) }
  const raw = Float32Array.from({ length: 72 }, (_, i) => Math.floor(i / 12))
  assert.throws(() => readTakes(raw.buffer.slice(0, -4), rig), /Damaged motion Test/)
  const takes = readTakes(raw.buffer, rig)
  const out = new Float32Array(24).fill(-1)
  writePose(out, 12, { rig, action: 0, rest: .375, gait: .875, blend: .25 }, takes)
  assert.ok(out.subarray(0,12).every(v => v === -1))
  const expected = .75 * .75 + .25 * (5 * .25 + 4 * .75)
  assert.ok(out.subarray(12).every(v => v === expected))
})

test('residents stay on clear ground and overtake without overlapping in a long walk', options, () => {
  const c = new Campaign(world())
  const { people } = c.street
  const walkers = people.filter(n => n.way && !n.path.home && n.role < 3)
  assert.ok(walkers.length >= 35)
  let smallest = Infinity
  for (let i = 0; i < 30 * 180; ++i) {
    c.street.advance(1/30, c)
    if (i % 3) continue
    for (const n of walkers) {
      assert.ok(c.ground.height(n.x, n.y) !== null, 'Off road ' + n.name)
      for (const m of people) {
        if (m === n || m.path.home || m.role >= 3 || Math.abs(n.z - m.z) >= 1 ||
            Math.abs(n.x - m.x) > 1 || Math.abs(n.y - m.y) > 1) continue
        smallest = Math.min(smallest, distance(m,n))
      }
    }
  }
  assert.ok(smallest > .38, 'Closest pair ' + smallest + ' m')
  assert.ok(walkers.every(n => n.total > 80), 'A resident stopped walking')
})

test('night closes day-only workplaces, including their collision volumes', options, () => {
  const { ground } = world()
  const s = new Streets(data.residents, ground)
  const n = s.people.find(p => p.day)
  assert.ok(s.around(n, []).includes(n))
  s.advance(.01, { hour: 'night' })
  assert.ok(!s.around(n, []).includes(n))
  assert.ok(s.people.some(p => p.enabled))
  s.advance(.01, { hour: 'day' })
  assert.ok(s.people.every(p => p.enabled))
})

test('24, 30 and 144 Hz drive the same district clock and walk', options, () => {
  const { ground } = world()
  const run = rate => {
    const s = new Streets(data.residents, ground)
    for (let i=0; i<4*rate; i++) s.advance(1/rate)
    assert.ok(Math.abs(s.clock - 4) < .00001)
    return s.people.map(p => [p.total, p.x, p.y, p.a, p.blend, p.rest, p.gait])
  }
  const control = run(30)
  assert.deepEqual(run(24), control)
  assert.deepEqual(run(144), control)
})

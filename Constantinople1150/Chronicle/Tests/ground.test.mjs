import assert from 'node:assert/strict'
import { test } from 'node:test'
import { readFileSync, existsSync } from 'node:fs'
import { gunzipSync } from 'node:zlib'
import { distance, Ground } from '../Engine/ground.mjs'

function survey(rows) {
  return new Ground({ width: rows[0].length, height: rows.length, x: 0, y: 0, step: 1, blocked: -32768 },
    Int16Array.from(rows.join(''), c => c === '#' ? -32768 : c === '!' ? 410 : c === '+' ? 200 : 0))
}

test('contact follows pavement, slides along a wall and stops at a high curb', () => {
  const g = survey(['...#...', '.+.#...', '...#...', '...#...', '...#...', '!!!#...'])
  assert.equal(g.height(1, 1), .2)
  assert.equal(g.height(.5, 1), .1)
  assert.equal(g.height(-2, 1), null)
  assert.equal(g.nearest(3, 1, .25), null)
  const p = { x: 1, y: 1, z: .2 }
  g.move(p, 4, 3)
  assert.ok(p.x < 2.5 && Math.abs(p.y - 4) < 1e-6)
  g.move(p, 0, 3)
  assert.ok(p.y < 4.5)
  assert.equal(g.path(p, { x: 6, y: 2 }), null)
})

test('a trail uses the doorway and cannot cross two touching corners', () => {
  const g = survey(['....#....', '....#....', '.........', '....#....', '....#....'])
  const a = { x: 1, y: 0, z: 0 }, b = { x: 7, y: 0, z: 0 }
  assert.ok(g.trace(a, b) < 1)
  const trail = g.path(a, b)
  assert.ok(trail?.length > 2)
  for (let n = 1; n < trail.length; n++) assert.equal(g.trace(trail[n - 1], trail[n]), 1)
  const small = survey(['.#', '#.'])
  assert.equal(small.path({ x: 0, y: 0 }, { x: 1, y: 1 }), null)
})

const directory = new URL('../../../Work/Chronicle/District/', import.meta.url)
const cached = name => gunzipSync(readFileSync(new URL(name + '.gz', directory)))
test('walk between every pair of opening stops on the real district surface',
  { skip: !existsSync(new URL('district.json.gz', directory)) && 'Prepare the city to check the live ground' }, () => {
    const data = JSON.parse(cached('district.json'))
    const raw = cached(data.navigation.path)
    const ground = new Ground(data.navigation, new Int16Array(raw.buffer, raw.byteOffset, raw.length / 2))
    const keys = ['WalkFilm.Road', 'Bread.Door', 'Weavers.Yard', 'Exchange.Stalls',
      'WellHouse.Facade', 'Headway.Mile', 'Bread.Sale']
    const stops = keys.map(k => ground.stop(data.routes, ...k.split('.')))
    for (const start of stops) for (const end of stops) {
      if (start === end) continue
      const points = ground.path(start, end)
      assert.ok(points)
      const p = { ...start }
      for (const mark of points.slice(1)) {
        ground.move(p, mark.x - p.x, mark.y - p.y)
        assert.ok(distance(p, mark) < .002, 'Movement diverged from the marked path')
      }
    }
  })

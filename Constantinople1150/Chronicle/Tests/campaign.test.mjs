import { test } from 'node:test'
import assert from 'node:assert/strict'
import { existsSync, readFileSync } from 'node:fs'
import { gunzipSync } from 'node:zlib'
import { Campaign } from '../Engine/campaign.mjs'
import { distance, Ground } from '../Engine/ground.mjs'
import { Archive } from '../Engine/store.mjs'
import { storyData } from '../Story/index.mjs'
import { validateStory } from '../Story/validate.mjs'
import { locate } from '../Story/rehearse.mjs'

const dir = new URL('../../../Work/Chronicle/District/', import.meta.url)
function cached(key) { return gunzipSync(readFileSync(new URL(key + '.gz', dir))) }
let world
if (existsSync(new URL('district.json.gz', dir))) {
  const data = JSON.parse(cached('district.json'))
  const buf = cached(data.navigation.path)
  const ground = new Ground(data.navigation, new Int16Array(buf.buffer, buf.byteOffset, buf.length / 2))
  world = { data, ground }
}
const usingDistrict = { skip: !world && 'Requires the district cache' }

function walkTo(c, id) {
  if (c.nearby()?.id === id) return
  assert.ok(c.follow(c.sites[id]), 'Could not find a route to ' + id)
  for (let i = 0; i < 6400 && c.guide; i++) c.step(.02)
  assert.equal(c.nearby()?.id, id)
}

test('each ending can be reached by walking, saving and reloading the district', usingDistrict, () => {
  const { paths } = validateStory(storyData)
  for (const id of Object.keys(storyData.endings)) {
    const route = paths['#' + id]
    const { settings } = locate(route)
    let c = new Campaign({ ...world, build: settings.build })
    for (const step of route) {
      const [node, choice] = step.split('/')
      const person = storyData.nodes[node].speaker
      walkTo(c, person)
      assert.equal(c.speak(person)?.node, node)
      assert.equal(c.choose(node, choice).ok, true, step)
      c = new Campaign({ ...world, saved: c.encode() })
    }
    assert.equal(c.status.ending.id, id)
    assert.equal(c.status.markers.length, 0)
  }
})

test('a saved story bout resumes without a held guard, yields and continues the conversation', usingDistrict, () => {
  const route = validateStory(storyData).paths['@']
  const c = new Campaign(world)
  for (const step of route) {
    const [node, choice] = step.split('/')
    walkTo(c, storyData.nodes[node].speaker)
    assert.ok(c.choose(node, choice).ok)
  }
  assert.equal(c.fighting, true)
  c.step(.1)
  c.action({ type: 'guard', held: true })
  const resume = new Campaign({ ...world, saved: c.encode() })
  assert.equal(resume.game.duel.guarding, false)
  assert.equal(resume.game.duel.tick, c.game.duel.tick)
  assert.ok(resume.action({ type: 'yield' }).ok)
  assert.equal(resume.afterBout.speaker, 'leon')
  const last = new Campaign({ ...world, saved: resume.encode() })
  assert.equal(last.speak('leon').node, resume.afterBout.node)
  assert.equal(last.fighting, false)
})

test('a real opponent closes distance and the first lesson awards its prize once', usingDistrict, () => {
  const c = new Campaign(world)
  walkTo(c, 'leon')
  for (let k = 0; k < 2; k++) {
    c.action({ type: 'rest' })
    assert.ok(c.bout('spar').ok)
    for (let tick = 0; tick < 1500 && c.fighting; tick++) {
      c.step(.02)
      if (c.fighting && distance(c.player, c.opponent) < 1.9 && c.stats.player.action === 'idle') {
        c.action({ type: 'heavy' })
      }
    }
    assert.equal(c.lastDuel.outcome, 'won')
    assert.equal(c.lastDuel.rewarded, k === 0)
    c.returnToMark()
  }
  assert.equal(c.game.coins, 4)
  assert.equal(c.game.xp, 12)
})

test('manual movement overrides a guided walk, and corrupted positions cannot load', usingDistrict, () => {
  const c = new Campaign(world)
  c.follow()
  c.step(.25)
  assert.ok(c.guide)
  c.step(.1, { right: 1 })
  assert.equal(c.guide, null)
  const bad = JSON.parse(c.encode())
  bad.player.x = 1e20
  assert.throws(() => new Campaign({ ...world, saved: bad }))
})

test('an update in another tab preserves local and earlier saves', () => {
  const m = new Map()
  const medium = { getItem: k => m.get(k) ?? null, setItem: (k, v) => m.set(k, v) }
  const first = new Archive(false, medium)
  const other = new Archive(false, medium)
  const draft = new Archive(true, medium)
  for (const a of [first, other, draft]) assert.equal(a.open(0), null)
  assert.ok(first.put('one'))
  assert.ok(first.put('two'))
  assert.ok(draft.put('draft'))
  assert.equal(other.put('overwrite'), false)
  assert.equal(other.conflict, true)
  assert.equal(first.contents(0), 'two')
  assert.equal(first.contents(0, true), 'one')
  assert.equal(draft.contents(0), 'draft')
})

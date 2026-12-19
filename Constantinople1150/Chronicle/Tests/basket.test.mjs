import assert from 'node:assert/strict'
import { existsSync, readFileSync } from 'node:fs'
import { gunzipSync } from 'node:zlib'
import test from 'node:test'
import { Campaign } from '../Engine/campaign.mjs'
import { Ground } from '../Engine/ground.mjs'
import { atCounter, balanceShot, counterBounce } from '../Engine/market-shot.mjs'
import { journeyLabel } from '../Story/journey-label.mjs'
import { storyData } from '../Story/index.mjs'
import { locate } from '../Story/rehearse.mjs'
import { validateStory } from '../Story/validate.mjs'

const folder = new URL('../../../Work/Chronicle/District/', import.meta.url)
const packed = new URL('district.json.gz', folder)
const withTown = { skip: !existsSync(packed) && 'Prepare the district for campaign path checks.' }

function shop() {
  const data = JSON.parse(gunzipSync(readFileSync(packed)))
  const field = gunzipSync(readFileSync(new URL(data.navigation.path + '.gz', folder)))
  return { data, ground: new Ground(data.navigation,
    field.buffer.slice(field.byteOffset, field.byteOffset + field.byteLength)) }
}

function say(c, who, words) {
  assert.equal(c.nearby()?.id, who)
  for (const id of words.split(' ')) {
    const line = c.speak(who)
    assert.ok(line?.choices.some(option => option.id === id), who + ' / ' + id)
    const next = c.choose(line.node, id)
    assert.ok(next.ok, id)
    if (line.node.startsWith('basket.')) assert.ok(next.basket && !next.quay)
  }
}

test('an older paid agreement can lead to either price without duplicating payment', withTown, () => {
  const events = []
  const setup = { ...shop(), emit(e) { if (e.type === 'basket') events.push(e.result) } }
  const path = validateStory(storyData).paths['#thread']
  let c = new Campaign({ ...setup, build: locate(path).settings.build })
  for (const step of path) {
    const [node, id] = step.split('/')
    const who = storyData.nodes[node].speaker
    assert.ok(c.travel(c.sites[who]))
    say(c, who, id)
  }
  const opening = structuredClone(c.story)
  say(c, 'leon', 'investigate')
  assert.ok(c.travel(c.sites.milion))
  say(c, 'milion', 'copy wage')
  assert.ok(c.travel(c.sites.leon))
  say(c, 'leon', 'round')
  const legacy = JSON.parse(c.encode())
  delete legacy.basket
  const xp = c.game.xp, coins = c.game.coins
  const start = () => {
    c = new Campaign({ ...setup, saved: structuredClone(legacy) })
    assert.equal(c.goal.id, 'well')
    assert.equal(c.lead.chapter, 'basket')
    assert.ok(c.travel(c.goal))
    say(c, 'well', 'terms')
  }
  const resume = () => {
    const saved = c.encode()
    assert.ok(journeyLabel(saved, 'pt').includes('A cesta vazia'))
    c = new Campaign({ ...setup, saved })
    assert.equal(c.quay.outcome.id, 'round')
    assert.deepEqual(c.story, opening)
    assert.equal(c.status.ending.id, 'thread')
  }
  start()
  say(c, 'well', 'board add add ask pair')
  resume()
  assert.equal(c.game.xp, xp + 20)
  assert.equal(c.game.coins, coins)
  assert.deepEqual(c.goals, ['changer'])
  assert.equal(c.basket.outcome.id, 'pair')
  start()
  say(c, 'well', 'carry')
  assert.equal(c.goal.id, 'anna')
  assert.ok(c.travel(c.goal))
  c.weaponDrawn = true
  say(c, 'anna', 'help')
  assert.equal(c.weaponDrawn, false)
  const walk = id => {
    assert.equal(c.goal.id, id)
    assert.equal(c.travel(c.goal), false)
    assert.equal(c.travel(c.notebook.markers[0]), false)
    assert.ok(c.follow())
    for (let i = 0; i < 4000 && c.guide; ++i) c.step(1/30)
    assert.equal(c.nearby()?.id, id)
  }
  resume()
  assert.equal(c.basket.carry.loaves, 3)
  walk('scale')
  assert.deepEqual(events, ['vouch'])
  say(c, 'scale', 'roll roll tuck test')
  resume()
  assert.equal(c.basket.carry, null)
  assert.ok(c.commission('scale', 'en').title)
  say(c, 'scale', 'keep')
  assert.equal(c.basket.carry.loaves, 0)
  resume()
  walk('well')
  assert.deepEqual(events, ['vouch', 'divert', 'seen'])
  say(c, 'well', 'hand')
  const final = c.speak('well').node
  say(c, 'well', 'circle')
  assert.equal(c.choose(final, 'circle').ok, false)
  resume()
  assert.equal(c.game.coins, coins + 1)
  assert.equal(c.game.xp, xp + 24)
  assert.equal(c.game.claimed.filter(k => k.startsWith('district.basket.')).length, 1)
  assert.equal(c.basket.outcome.id, 'circle')
  assert.deepEqual(c.goals, ['changer'])
  assert.ok(c.travel(c.sites.anna))
})

test('the merchant plate clears the booth lintel only for the surveyed counter', withTown, () => {
  const c = new Campaign(shop()), site = c.sites.scale
  assert.equal(atCounter(c.sites.potter), false)
  assert.equal(atCounter({ ...site, source:'wares' }), false)
  assert.equal(atCounter(site), site.source === 'models')
  if (!atCounter(site)) return
  const light = counterBounce(site)
  assert.ok(light.z > site.target.z)
  for (const aspect of [.46, .75, 1, 1.34, 1.78, 2.2]) {
    const shot = balanceShot(site, aspect <= 1.15, aspect)
    assert.ok(shot.lens.z - site.z < 1.25 && shot.lens.z - site.z > 1.15)
    assert.ok(shot.depth > 1 && shot.depth < 2)
    assert.ok(Number.isFinite(shot.yaw + shot.tilt))
  }
})

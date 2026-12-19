// Campaign boundaries for The Overturned Table. Physical tuning has its own
// tests. These pass real motion and legal earlier receipts across a save.
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { existsSync, readFileSync } from 'node:fs'
import { gunzipSync } from 'node:zlib'
import { Campaign } from '../Engine/campaign.mjs'
import { bowlPart, CoveredBowl } from '../Engine/covered-bowl.mjs'
import { Group, Scene } from 'three'
import { distance, Ground } from '../Engine/ground.mjs'
import { journeyLabel } from '../Story/journey-label.mjs'
import { readTable } from '../Story/table-rehearse.mjs'
import { save } from '../Systems/index.mjs'

const folder = new URL('../../../Work/Chronicle/District/', import.meta.url)
const bytes = key => gunzipSync(readFileSync(new URL(key + '.gz', folder)))
let world
if (existsSync(new URL('district.json.gz', folder))) {
  const data = JSON.parse(bytes('district.json'))
  const tiles = bytes(data.navigation.path)
  const ground = new Ground(data.navigation, new Int16Array(tiles.buffer, tiles.byteOffset, tiles.length / 2))
  world = { data, ground }
}
const prepared = { skip: !world && 'Prepare the district cache.' }
const claims = c => c.game.claimed.filter(key => key.startsWith('district.table.'))
const hearing = events => events.filter(event => event.type === 'table').map(event => event.result)
const travel = { sprint: true, ahead: 1, help: true }
const protect = e => ({ guard: true, right: e.observed().side })
const record = c => JSON.parse(c.encode())

function previous(favor = 'trial') {
  const { table } = readTable({ favor })
  const { basket } = table, { quay } = basket
  const slot = record(new Campaign(world))
  delete slot.table
  delete slot.messenger
  return { ...slot, story: quay.story, game: JSON.parse(save(table.game)),
    quay: quay.serialize(), basket: basket.serialize() }
}

function chapter(favor) {
  const events = []
  const open = saved => new Campaign({ ...world, saved, emit: e => events.push(e) })
  const prior = previous(favor)
  const c = open(prior)
  assert.equal(c.lead.chapter, 'table')
  assert.equal(c.table.serialize(), null)
  assert.equal(c.goal.id, 'changer')
  assert.ok(c.travel(c.goal))
  assert.equal(c.nearby()?.id, 'changer')
  return { c, prior, events, open }
}

function choose(c, id) {
  const line = c.speak(c.table.target)
  assert.ok(line?.choices.some(row => row.id === id), c.table.state.phase + ' / ' + id)
  const result = c.choose(line.node, id)
  assert.ok(result.ok && result.table)
  assert.equal(c.choose(line.node, id).ok, false, 'accepted a stale reply')
  return result
}

function done(c, input = {}) {
  assert.ok(c.encounter)
  for (let frame = 0; frame < 1200 && c.encounter; frame++) {
    c.step(1 / 60, typeof input === 'function' ? input(c.encounter) : input)
  }
  assert.equal(c.encounter, null)
  assert.equal(c.intervening, false)
  assert.equal(c.speed, 0)
  assert.equal(c.leaveIntervention(), false)
}

function chase(c) {
  choose(c, 'step')
  done(c, protect)
  assert.equal(c.goal.id, 'leon')
  choose(c, 'chase')
  assert.equal(c.encounter.type, 'chase')
}

test('an old slot keeps the previous label and all five bargains reach the exchange with their own receipts', prepared, () => {
  for (const [favor, reply] of Object.entries({
    trial: 'escort', pair: 'knots', six: 'oven', circle: 'escort', water: 'pail'
  })) {
    const { c, prior, open } = chapter(favor)
    assert.equal(c.table.favor, favor)
    assert.equal(c.sites.petros.bystander, true)
    assert.equal(c.sites.maria.offstage, true)
    assert.equal(c.plan(c.sites.petros), null)
    assert.equal(c.plan(c.sites.maria), null)
    assert.equal(c.travel(c.sites.petros),false)
    assert.equal(c.travel(c.sites.maria),false)
    assert.equal(c.speak('maria'), null)
    assert.equal(journeyLabel(prior), journeyLabel(c.encode()))
    assert.ok(journeyLabel(c.encode(), 'pt').startsWith('A cesta vazia'))
    choose(c, 'hands')
    assert.equal(c.goal.id, 'leon')
    assert.ok(c.travel(c.goal))
    const line = choose(c, reply).dialogue
    assert.notEqual(line.text.en, c.lead.objective.en)
    const paid = open(c.encode())
    assert.deepEqual(paid.table.outcome, c.table.outcome)
    assert.deepEqual(paid.basket.serialize(), prior.basket)
    assert.deepEqual(paid.quay.serialize(), prior.quay)
    assert.equal(paid.story.ending, prior.story.ending)
    assert.ok(journeyLabel(paid.encode()).startsWith('The Overturned Table'))
    assert.equal(claims(paid).length, 1)
    assert.equal(paid.speak('changer'), null)
    assert.throws(() => open({ ...record(paid), table: null }))
  }
})

test('pause drops the guard and movement. Each active save reopens only its own decision', prepared, () => {
  for (const mode of ['rush', 'chase']) {
    const { c, events, open } = chapter()
    if (mode === 'rush') choose(c, 'step')
    else chase(c)
    const encounter = c.encounter
    assert.equal(c.follow(c.sites.leon), false)
    assert.equal(c.travel(c.sites.changer), false)
    assert.equal(c.bout('spar').ok, false)
    assert.equal(c.nearby(), null)
    assert.equal(c.leaveIntervention('caught'), false)
    if (mode === 'rush') {
      c.step(.16, { guard: true, right: 1 })
      assert.equal(encounter.held, true)
    } else {
      c.step(1)
      c.step(.2, travel)
      assert.ok(c.speed > 0)
    }
    const elapsed = encounter.elapsed
    c.stop()
    assert.equal(encounter.elapsed, elapsed)
    assert.equal(encounter.held, false)
    assert.equal(encounter.press, null)
    assert.deepEqual(c.velocity, { x: 0, y: 0 })
    assert.equal(c.guide, null)
    c.step(1 / 60)
    assert.equal(c.speed, 0)
    const receipt = c.encode()
    assert.ok(journeyLabel(receipt).endsWith(mode === 'rush' ? 'Holding Petros back' : 'Before the alley'))
    const count = events.length
    const next = open(receipt)
    assert.equal(next.table.interrupted, mode)
    assert.equal(events.length, count)
    assert.equal(next.encounter, null)
    assert.equal(next.observation, null)
    assert.equal(next.tracked, null)
    assert.equal(next.table.state.phase, mode === 'rush' ? 'offer' : 'held')
    assert.equal(next.goal.id, mode === 'rush' ? 'changer' : 'leon')
    assert.deepEqual(claims(next), [])
    choose(next, mode === 'rush' ? 'step' : 'chase')
    assert.equal(next.encounter.elapsed, 0)
    assert.equal(next.leaveIntervention(), true)
    assert.equal(next.leaveIntervention(), false)
    assert.equal(next.table.state.phase, 'truce')
    assert.equal(next.goal.id, 'leon')
    assert.deepEqual(hearing(events), mode === 'rush' ? ['withdraw'] : ['held', 'withdraw'])
    choose(next, 'escort')
    assert.equal(open(next.encode()).table.outcome.id, 'escort')
  }
})

test('a catch emits once, saves the actual contact point and recovers from impossible messenger positions', prepared, () => {
  const { c, open, events } = chapter()
  chase(c)
  done(c, travel)
  assert.equal(c.table.state.phase, 'caught')
  assert.deepEqual(hearing(events), ['held', 'caught'])
  assert.equal(events.filter(e => e.type === 'pursuit').length, 1)
  assert.equal(c.nearby()?.id, 'maria')
  assert.equal(c.sites.maria.bystander, false)
  const saved = record(c)
  assert.ok(distance(saved.messenger, c.sites.maria.home) > 1)
  const restored = open(saved)
  assert.ok(distance(restored.sites.maria, saved.messenger) < .02)
  assert.equal(restored.sites.maria.a, saved.messenger.a)
  const raised = open({ ...saved, messenger: { ...saved.messenger, z: 800 } })
  assert.equal(raised.sites.maria.z, restored.sites.maria.z)
  assert.equal(restored.goal.id, 'maria')
  assert.equal(restored.speak('maria').prop, 'purse_heavy')
  const distant = world.ground.stop(world.data.routes, 'WalkFilm', 'Road')
  assert.ok(distance(distant, c.sites.leon.home) > 30)
  for (const messenger of [null, distant, {}, { x: NaN, y: 0, a: 0 }, { x: 1e6, y: 0, a: 0 },
    { ...saved.messenger, a: 1e8 }, { ...saved.messenger, y: 'street' }]) {
    const back = open({ ...saved, messenger })
    assert.ok(distance(back.sites.maria, back.sites.maria.home) < .02)
    assert.ok(back.plan(back.goal))
    assert.ok(back.travel(back.goal))
    assert.equal(back.nearby()?.id, 'maria')
    choose(back, 'listen')
    assert.equal(back.speak('maria').gesture, 'return_purse')
    choose(back, 'return')
    assert.equal(back.goal.id, 'changer')
  }
  choose(restored, 'return')
  choose(restored, 'name')
  const paid = open(restored.encode())
  assert.equal(paid.table.outcome.messenger, 'named')
  assert.deepEqual(hearing(events), ['held', 'caught'])
  assert.equal(claims(paid).length, 1)
})

test('a live spar cannot hide an interrupted intervention or an unfinished private exchange', prepared, () => {
  const { c, open } = chapter()
  assert.ok(c.bout('spar').ok)
  const spar = record(c)
  assert.ok(open(spar).fighting)
  for (const choices of ['step', 'step held chase', 'hands offer turn']) {
    const table = readTable({ path: choices.split(' ') }).table.serialize()
    const conflict = { ...spar, table }
    assert.equal(journeyLabel(conflict), null)
    assert.throws(() => open(conflict), /overlap/)
  }
})

test('lost runs and a missed guard both keep the anonymous return and its partial progress across a reload', prepared, () => {
  for (const mode of ['broken', 'lost']) {
    const { c, open, events } = chapter()
    if (mode === 'broken') choose(c, 'step')
    else chase(c)
    done(c)
    assert.equal(c.sites.maria.offstage, true)
    assert.equal(c.table.state.phase, 'truce')
    assert.equal(c.table.target, 'leon')
    assert.ok(c.travel(c.goal))
    choose(c, 'offer')
    choose(c, 'turn')
    assert.equal(c.mustWalk, true)
    assert.equal(c.travel(c.sites.changer), false)
    assert.equal(c.follow(c.sites.leon), false)
    assert.equal(c.action({ type: 'duel', id: 'spar' }).ok, false)
    assert.ok(c.follow())
    for (let i = 0; i < 650 && c.table.state.progress < .33; i++) c.step(1 / 60)
    const partial = c.table.state.progress
    assert.ok(partial >= .33 && partial < 1)
    const next = open(c.encode())
    assert.equal(next.table.state.progress, partial)
    assert.equal(bowlPart(c),'wages')
    assert.equal(bowlPart(next),'wages')
    assert.equal(next.observation, null)
    assert.equal(next.tracked, null)
    assert.ok(next.follow())
    for (let i = 0; i < 650 && next.guide; i++) next.step(1 / 60)
    assert.equal(next.nearby()?.id, 'changer')
    assert.equal(next.table.state.screen, 'turned')
    assert.equal(bowlPart(next),'covered')
    assert.equal(bowlPart(open(next.encode())),'covered')
    assert.equal(next.mustWalk, false)
    assert.deepEqual(hearing(events), mode === 'broken' ? ['broken', 'returned'] : ['held', 'lost', 'returned'])
    assert.equal(next.speak('changer').choices.some(choice => choice.id === 'name'), false)
    choose(next, 'hired')
    assert.equal(open(next.encode()).table.outcome.id, 'hired')
    assert.equal(bowlPart(next),null)
  }
})

test('a covered bowl rests on its rim and remains optional on an older cast', prepared, () => {
  const { c }=chapter()
  const scene=new Scene(), loaded=new Set()
  const library={loaded,assets:{coin_bowl:{rim:.09}},copy(){
    const item=new Group(), coins=new Group()
    coins.name='loose_coins'
    item.add(coins)
    return item
  }}
  const lid=new CoveredBowl(scene,library)
  lid.update(c,'covered')
  assert.equal(scene.children.length,0)
  loaded.add('coin_bowl')
  lid.update(c,'covered')
  const {x,y,z}=lid.object.position
  assert.ok(Math.abs(y-c.ground.height(x,z)-.09)<.00001)
  assert.equal(lid.object.rotation.x,Math.PI)
  assert.equal(lid.object.getObjectByName('loose_coins').visible,false)
  lid.update(c,'wages')
  assert.equal(lid.object.visible,false)
  lid.update(c,'covered')
  assert.equal(scene.children.length,1)
  lid.release()
  assert.equal(scene.children.length,0)
})

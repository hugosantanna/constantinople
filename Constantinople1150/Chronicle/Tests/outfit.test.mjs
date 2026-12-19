import { test } from 'node:test'
import assert from 'node:assert/strict'
import * as THREE from 'three'
import { act, apply, createGame, inspect, save } from '../Systems/index.mjs'
import { cloth, cloths, dress, fitting } from '../Engine/outfit.mjs'
import { fitFigure } from '../Engine/display.mjs'
import { loadout } from '../Characters/fittings.mjs'

test('a preview includes all effects but does not spend money or equip anything', () => {
  const g = createGame('runner')
  assert.ok(apply(g, { items: { quilted:1, sash:1, baton:1 } }).ok)
  const before = save(g)
  const proposed = { weapon:'baton', armor:'quilted', accessory:'sash' }
  const test = fitting(g, proposed)
  assert.ok(test.ok)
  assert.deepEqual(test.game.equipment, proposed)
  assert.ok(test.stats.protection > inspect(g).protection)
  assert.equal(test.stats.capacity, inspect(g).capacity + 3)
  assert.equal(test.game.coins, g.coins)
  assert.equal(save(g), before)
  const events = []
  const c = { game:g, handle: changes => events.push(...changes), refresh() { this.stats = inspect(this.game) } }
  assert.ok(dress(c, proposed, 'indigo').ok)
  assert.deepEqual(events.map(e => e.slot), ['weapon','armor','accessory'])
  assert.equal(c.game, g, 'other systems keep the same ledger')
  assert.deepEqual(g.equipment, proposed)
  assert.equal(c.cloth, 'indigo')
  assert.equal(c.stats.protection, test.stats.protection)
})

test('an overloaded sash cannot be removed by a combined change', () => {
  const game = createGame('runner')
  assert.ok(apply(game, { items: { sash:1, baton:1 } }).ok)
  assert.ok(act(game,{ type:'equip', id:'sash' }).ok)
  assert.ok(apply(game, { items: { bread:13 } }).ok)
  const snapshot = save(game)
  const c = { game, cloth: 'walnut' }
  const result = dress(c, { weapon:'baton', accessory:null }, 'cypress')
  assert.equal(result.reason, 'capacity')
  assert.equal(save(c.game), snapshot)
  assert.equal(c.cloth, 'walnut')
})

test('reject a mismatched slot or unowned item and sanitize old or invalid colours', () => {
  const g = createGame('runner')
  for (const choice of [{ armor:'staff' },{ weapon:null },{ weapon:'sword' },{ accessory:'constructor' }]) {
    assert.equal(fitting(g, choice).ok, false)
  }
  for (const invalid of [null, undefined, {}, ['plum'], 'constructor', '__proto__']) {
    assert.equal(cloth(invalid), 'original')
  }
  assert.equal(cloth('cypress'), 'cypress')
  for (const item of Object.values(cloths)) assert.ok(item.colors.every(color => /^#[0-9a-f]{6}$/.test(color)))
  assert.ok(act(g, { type:'duel', id:'spar' }).ok)
  assert.equal(fitting(g, {}).reason, 'combat')
})

test('a sash has two cuts and the sleeve view follows the worn accessory', () => {
  assert.deepEqual(loadout('player', { armor:'linen', accessory:'sash' }), ['sash'])
  assert.deepEqual(loadout('player', { armor:'quilted', accessory:'sash' }), ['quilted','sash_quilted'])
  assert.deepEqual(loadout('player_view', { armor:'quilted', accessory:'sash' }), [])
  assert.deepEqual(loadout('player_view', { armor:'linen', accessory:'wraps' }), ['wraps_view'])
  assert.deepEqual(loadout('anna', { armor:'quilted', accessory:'wraps' }), [])
})

test('the outer points of a staff and both boots stay in all turntable presets', () => {
  const points = [[-.62,1.29,1.02], [.17,.02,.26], [-.24,-.86,.13], [.18,-.86,-.25],
    [0,.86,0],[-.39,.26,.13],[.39,.26,.13]].map(p => new THREE.Vector3(...p))
  for (const angle of [0, .39, 1.54, Math.PI]) for (const aspect of [.61, 1, 1.84, 2.57]) {
    const camera = new THREE.PerspectiveCamera(30,aspect,.01,24)
    const fit = fitFigure(points, new THREE.Vector3(Math.sin(angle),.035,Math.cos(angle)),camera.fov,aspect)
    camera.position.copy(fit.position)
    camera.lookAt(fit.target)
    camera.updateMatrixWorld()
    for (const p of points) {
      const result = p.clone().project(camera)
      assert.ok(Math.abs(result.x) < .921 && Math.abs(result.y) < .921 && result.z < 1)
    }
  }
})

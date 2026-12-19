import test from 'node:test'
import assert from 'node:assert/strict'
import { motionTime, weaponPose } from '../Engine/actors.mjs'
import { catalog } from '../Systems/index.mjs'

test('two-handed poses are opt-in per clip, character and equipped staff', () => {
  const library = { ready: {}, staff_ready: {}, attack: {}, staff_attack: {}, hit: {} }
  assert.equal(weaponPose(library, 'ready', 'staff'), 'staff_ready')
  assert.equal(weaponPose(library, 'attack', 'staff'), 'staff_attack')
  assert.equal(weaponPose(library, 'hit', 'staff'), 'hit')
  assert.equal(weaponPose(library, 'attack', 'sword'), 'attack')
  assert.equal(weaponPose(library, 'ready', null), 'ready')
})

test('all weapon attacks hit on the authored staff contact frame', () => {
  for (const item of Object.values(catalog.items).filter(i => i.kind === 'weapon')) {
    for (const key of ['attack', 'heavy']) {
      const authored = catalog.items.staff[key]
      const clip = { seconds: authored.duration, contact: authored.contact }
      const move = item[key]
      const sample = elapsed => motionTime(clip, { ...move, elapsed })
      assert.equal(sample(0), 0)
      assert.ok(Math.abs(sample(move.contact) - clip.contact) < 1e-8)
      assert.ok(Math.abs(sample(move.duration) - clip.seconds) < 1e-8)
      for (let i = 0; i < 120; i++) {
        const t = i * move.duration / 120
        assert.ok(sample(t + move.duration / 120) > sample(t))
      }
    }
  }
})

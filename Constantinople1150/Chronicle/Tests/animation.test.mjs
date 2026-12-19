import test from 'node:test'
import assert from 'node:assert/strict'
import { motionTime } from '../Engine/actors.mjs'
import { catalog } from '../Systems/index.mjs'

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

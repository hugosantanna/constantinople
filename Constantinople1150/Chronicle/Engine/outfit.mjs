import { act, catalog, inspect } from '../Systems/index.mjs'

// Art direction choices for the fictional traveller. Only the stable names
// enter the save. Price, capacity and armour always come from game rules.
export const cloths = {
  original: { name: { en: 'Madder & blue', pt: 'Garança e azul' }, colors: ['#974835', '#375e75', '#d8ae6d'] },
  cypress: { name: { en: 'Cypress', pt: 'Cipreste' }, colors: ['#345248', '#98744c', '#dbbb83'] },
  indigo: { name: { en: 'Deep indigo', pt: 'Anil profundo' }, colors: ['#284565', '#535056', '#c69b5d'] },
  saffron: { name: { en: 'Saffron', pt: 'Açafrão' }, colors: ['#b67e36', '#3f5c50', '#f4ce8f'] },
  plum: { name: { en: 'Damson', pt: 'Ameixa' }, colors: ['#603744', '#823927', '#e7bf76'] },
  walnut: { name: { en: 'Walnut', pt: 'Nogueira' }, colors: ['#5e4537', '#857661', '#cbb292'] }
}

export const cloth = key => typeof key === 'string' && Object.hasOwn(cloths, key) ? key : 'original'
export const slots = ['weapon', 'armor', 'accessory']

export function fitting(game, proposed) {
  if (game.duel) return { ok: false, reason: 'combat' }
  const draft = structuredClone(game)
  const events = []
  for (const slot of slots) {
    if (!Object.hasOwn(proposed, slot) || draft.equipment[slot] === proposed[slot]) continue
    const next = proposed[slot]
    if (next !== null && (typeof next !== 'string' || !Object.hasOwn(catalog.items, next) ||
        catalog.items[next].slot !== slot)) return { ok: false, reason: 'invalid' }
    const action = next === null ? { type: 'unequip', id: draft.equipment[slot] } : { type: 'equip', id: next }
    const result = act(draft, action)
    if (!result.ok) return result
    events.push(...result.events)
  }
  return { ok: true, game: draft, stats: inspect(draft), events }
}

// Evaluate every selected item before applying any of them. A capacity
// failure on the final slot must leave the original weapon and colours intact.
export function dress(c, proposed, shade) {
  const draft = fitting(c.game, proposed)
  if (!draft.ok) return draft
  // Other systems, including the quay clerk, keep the same ledger across
  // changes of dress. Replacing it would lose their next payment on save.
  Object.assign(c.game, draft.game)
  draft.game = c.game
  c.cloth = cloth(shade)
  c.handle(draft.events)
  c.refresh()
  return draft
}

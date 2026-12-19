import { Display } from '../Engine/display.mjs'
import { cloths, dress, fitting, slots } from '../Engine/outfit.mjs'
import { catalog } from '../Systems/index.mjs'
import { badge, block, button, el, label, line, select, title, toggle } from './elements.mjs'
import { topbar } from './menu.mjs'

export function wardrobe(app) {
  const { t, l, c, dressing } = app
  const model = block('fitting-stage')
  const display = app.display ||= new Display()
  display.showPlayer(model, app.stage.cast.library, t('The traveller', 'Viajante'),
    dressing.equipment, dressing.cloth, app.prefs.motion > 0)
  const swatches = block('cloth-samples')
  const titleColor = line('dye-name')
  const gear = block('garments')
  const readout = block('fitting-stats')
  const equipment = dressing.equipment
  const status = line('fitting-notice')
  status.setAttribute('role', 'status')
  const slotNames = { weapon: t('Weapon', 'Arma'), armor: t('Armour', 'Armadura'), accessory: t('Accessory', 'Acessório') }
  const submit = button(t('Wear outfit', 'Vestir'), () => {
    const result = dress(c, equipment, dressing.cloth)
    if (!result.ok) { status.textContent = l(catalog.messages[result.reason]); return }
    app.persist(true)
    app.back()
  }, 'primary', { glyph: 'check', id: 'wear' })

  function update() {
    display.clothes(equipment, dressing.cloth, dressing.drawn)
    const changed = dressing.cloth !== c.cloth || slots.some(slot => equipment[slot] !== c.game.equipment[slot])
    submit.disabled = !changed
    status.textContent = changed ? t('Preview · changes take effect when worn.', 'Prévia · vista a roupa para aplicar as mudanças.') :
      t('Current outfit', 'Traje atual')
    const trial = fitting(c.game, equipment)
    if (!trial.ok) {
      status.textContent = l(catalog.messages[trial.reason])
      submit.disabled = true
      return
    }
    const stats = trial.stats
    const value = n => Number(n.toFixed(2)).toLocaleString(app.lang === 'pt' ? 'pt-BR' : 'en')
    const comparison = (glyph, name, before, after, unit = '') => {
      const change = Number((after - before).toFixed(2))
      return block('', badge(glyph, name), block('row', el('b', '', value(after) + unit), change !== 0 &&
        line(change > 0 ? 'increased' : 'decreased', (change > 0 ? '+' : '') + value(change))))
    }
    readout.replaceChildren(comparison('hands', t('Reach', 'Alcance'), c.stats.weapon.reach, stats.weapon.reach, ' m'),
      comparison('stat', t('Protection', 'Proteção'), c.stats.protection, stats.protection),
      comparison('pack', t('Capacity', 'Capacidade'), c.stats.capacity, stats.capacity, ' kg'))
    for (const b of swatches.children) {
      const current = b.dataset.shade === dressing.cloth
      b.setAttribute('aria-pressed', current)
      b.classList.toggle('chosen', current)
    }
    titleColor.textContent = l(cloths[dressing.cloth].name)
    for (const select of gear.querySelectorAll('select')) select.value = equipment[select.dataset.slot] || 'none'
  }

  for (const [id, recipe] of Object.entries(cloths)) {
    const name = l(recipe.name)
    const b = button('', () => { dressing.cloth = id; update() }, 'cloth', { id: 'cloth-' + id, tip: name })
    b.setAttribute('aria-label', name)
    b.dataset.shade = id
    const [accent, body, trim] = recipe.colors
    b.style.setProperty('--mantle', accent)
    b.style.setProperty('--body', body)
    b.style.setProperty('--trim', trim)
    swatches.append(b)
  }
  for (const slot of slots) {
    const items = slot === 'weapon' ? {} : { none: t('None', 'Nenhum') }
    for (const [id, item] of Object.entries(catalog.items)) {
      if (c.game.inventory[id] && item.slot === slot) items[id] = l(item.name)
    }
    const field = select(slotNames[slot], equipment[slot] || 'none', items, id => {
      const next = id === 'none' ? null : id
      const result = fitting(c.game, { ...equipment, [slot]: next })
      if (!result.ok) {
        field.querySelector('select').value = equipment[slot] || 'none'
        status.textContent = l(catalog.messages[result.reason])
        return
      }
      equipment[slot] = next
      update()
    })
    field.querySelector('select').dataset.slot = slot
    gear.append(field)
  }
  const reset = button(t('Revert', 'Restaurar'), () => {
    Object.assign(equipment, c.game.equipment)
    dressing.cloth = c.cloth
    update()
  }, 'quiet', { id: 'revert' })
  const stage = block('fitting-portrait', model, block('row turntable',
    button(t('Front', 'Frente'), () => display.turn(0), 'quiet', { id: 'front' }),
    button(t('Back view', 'Costas'), () => display.turn(Math.PI), 'quiet', { id: 'turn' }),
    button(t('Side', 'Perfil'), () => display.turn(1.54), 'quiet', { id: 'side' })))
  update()
  return block('page dressing', topbar(app, () => app.back()),
    block('dressing-layout', stage, block('fitting-panel', label(l(catalog.builds[c.game.build].name)),
      title(t('Your outfit', 'Seu traje')), gear,
      toggle(t('Show weapon', 'Mostrar arma'), dressing.drawn, value => { dressing.drawn = value; update() }),
      block('fitting-color', block('row spread', label(t('Cloak and tunic', 'Capa e túnica')), titleColor), swatches),
      readout, status, block('row', submit, reset))))
}

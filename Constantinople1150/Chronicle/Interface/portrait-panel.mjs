import { portraitSettings } from '../Engine/portrait-light.mjs'
import { block, button, el, range } from './elements.mjs'

// Campaign and studio share names, ranges and uniforms. Reset the
// material controls without disturbing camera, lights or time.
export function portraitPanel(rig, t, changed = () => {}) {
  const rows = block('stack settings sliders')
  let previous = rig.settings.amount || 1
  const refresh = () => {
    const values = rig.settings
    rows.replaceChildren()
    for (const [key, { name, max }] of Object.entries(portraitSettings)) {
      if (key === 'shade' && !rig.baked || key === 'relief' && !rig.charts) continue
      const control = range(t(...name), values[key], 0, max, .01, n => {
        rig.tune({ [key]: n })
        changed()
      })
      control.querySelector('input').dataset.material = key
      rows.append(control)
    }
    const compare = button('', () => {
        rig.tune({ amount: rig.settings.amount === 0 ? previous : 0 })
        changed()
        refresh()
    }, 'quiet', { id: 'portrait-compare' })
    const update = () => {
      const n = rig.settings.amount
      if (n) previous = n
      compare.querySelector('.action-label').textContent = n ? t('Original', 'Original') : t('Apply', 'Aplicar')
    }
    rows.querySelector('[data-material=amount]').addEventListener('input', update)
    update()
    rows.append(block('row', compare,
      button(t('Reset', 'Restaurar'), () => {
        rig.reset()
        changed()
        refresh()
      }, 'quiet', { id: 'portrait-reset' })))
  }
  refresh()
  return el('details', 'portrait-light', el('summary', '', t('Character materials','Materiais dos personagens')), rows)
}

import { basketArt } from '../Story/basket-art.mjs'
import { block, button, copy, el, icon, label, line, title } from './elements.mjs'

const set = (node, text) => { if (node.textContent !== text) node.textContent = text }

export class BasketWatch {
  constructor(app) {
    this.app = app
    this.cue = line('basket-cue')
    this.cue.setAttribute('role','status')
    this.meter = line('basket-fill')
    this.person = line('basket-person')
    this.observer = block('basket-sight', icon('eye',17), this.person, line('basket-progress',this.meter))
    this.observer.setAttribute('aria-hidden','true')
    this.node = block('basket-watch', this.cue, this.observer)
    this.node.hidden = true
  }

  update(info) {
    this.node.hidden = !info
    if (!info) return
    const { l } = this.app
    const state = info.mode === 'show' ? 'invite' : info.watched ? 'alert' : 'clear'
    if (this.node.dataset.state !== state) this.node.dataset.state = state
    set(this.cue,l(info.text))
    this.observer.hidden = !(info.name && info.visible)
    if (!this.observer.hidden) {
      set(this.person,l(info.name) + ' · ' + Math.round(info.gap) + ' m')
      this.meter.style.transform = `scaleX(${info.exposure})`
    }
  }
}

export function basketPlate(dialogue, lang) {
  if (!dialogue?.node.startsWith('basket.')) return null
  const plate = basketArt(dialogue,lang)
  return plate ? block('basket-art',plate) : null
}

export function basketCard(app, target) {
  const { c, l, t } = app
  const lead = c.lead
  const body = block('stack basket-card', label(l(lead.section)), title(l(lead.title)), copy(l(lead.objective)))
  if (lead.complete) {
    const { coins, xp } = lead.outcome
    const paid = coins ? '  ·  ' + (coins>0?'+':'−') + Math.abs(coins) + t(' coin',' moeda') : ''
    body.append(line('badge',icon('check',15), t('Complete','Concluído') + '  ·  +' + xp + ' XP' + paid))
  } else {
    if (c.basket.active) {
      const outward = c.basket.carry.loaves > 0
      const view = c.basket.observe(c.player)
      body.append(block('basket-ledger', line('',icon(outward ? 'loaf':'pack',18),
        outward ? t('Three loaves','Três pães') : t('An empty basket','Cesta vazia')),copy(l(view.text))))
      if (view.mode === 'hide') body.append(copy(t(
        'F follows the public path. To avoid curious eyes, walk around the far side of the well. You can still bargain if you are recognised.',
        'F segue o caminho público. Para evitar olhares curiosos, contorne o poço pelo lado de lá. Mesmo que alguém reconheça a alça, ainda dá para negociar.')))
    }
    body.append(block('row',lead.targets.map(id=>target(app,{id})),c.basket.active &&
      button(t('Resume','Continuar'),()=>app.play(),'quiet',{id:'basket-resume'})))
  }
  if (lead.noticed) body.append(line('quay-known',icon('eye',16),l(lead.noticed)))
  return body
}

export function previousAgreement(c, l) {
  const done = c.quay.describe()
  return el('li','',el('strong','',l(done.title)), ' · ', l(done.objective))
}

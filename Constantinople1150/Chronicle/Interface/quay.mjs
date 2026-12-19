import { block, button, copy, el, icon, label, line, title } from './elements.mjs'
import { watch } from '../Story/quay-route.mjs'

const set = (node, text) => { if (node.textContent !== text) node.textContent = text }

// Keep changing distances out of the live region. The cue itself changes
// only when the player needs to know about a glance, a corner or a risk.
export class QuayMeter {
  constructor(app) {
    this.app = app
    this.gap = line('quay-gap')
    this.cue = line('quay-cue')
    this.cue.setAttribute('role', 'status')
    this.needle = line('quay-needle')
    this.risk = line('quay-risk')
    this.scale = line('quay-scale', this.needle, this.risk)
    this.scale.setAttribute('aria-hidden', 'true')
    this.node = block('quay-meter', this.cue,
      block('quay-distance', icon('eye', 17), this.gap, this.scale))
    this.node.hidden = true
  }

  update(info) {
    this.node.hidden = !info
    if (!info) return
    const { l, t } = this.app
    const { cue, visible, gap, exposure, lost } = info
    const alarm = exposure > 0 || lost > 0
    const state = exposure > 0 ? 'danger' : lost > 0 || cue === 'warn' || cue === 'turn' ? 'watch' : 'safe'
    if (this.node.dataset.state !== state) this.node.dataset.state = state
    set(this.gap, visible ? Math.round(gap) + ' m' : t('Hidden', 'Oculto'))
    set(this.cue, l(info.text))
    this.needle.hidden = !visible || alarm
    this.risk.hidden = !alarm
    this.scale.classList.toggle('alarm', alarm)
    if (!this.needle.hidden) this.needle.style.left = Math.min(100, 100 * gap / watch.outOfReach) + '%'
    if (alarm) this.risk.style.transform = 'scaleX(' + Math.max(exposure, lost) + ')'
  }
}

export function leaveTrail(app) {
  return button(app.t('Break off the pursuit', 'Parar de seguir'), () => {
    if (app.c.leaveTrail()) app.play()
  }, 'secondary', { id: 'quay-stop', glyph: 'back' })
}

export function quayCard(app, target) {
  const { c, t, l } = app
  const lead = c.lead
  if (!lead) return null
  const body = block('stack quay-card', label(l(lead.section)), title(l(lead.title)),
    copy(l(lead.objective)))
  if (c.quay.active) {
    body.append(copy(t('Walk with the movement keys. Press F to face the clerk while he is in sight. You can try again or read the copy at the Milion.',
      'Use as teclas de movimento. Pressione F para olhar para o escrivão enquanto ele estiver à vista. Dá para tentar de novo ou ler a cópia no Milion.')),
    block('row', button(t('Resume', 'Continuar'), () => app.play(), 'primary', { id: 'quay-resume' }), leaveTrail(app)))
  } else if (lead.complete) {
    const { cost, xp } = lead.outcome
    const paid = cost ? t('  ·  −1 coin', '  ·  −1 moeda') : ''
    body.append(line('badge', icon('check', 15), t('Complete', 'Concluído') + '  ·  +' + xp + ' XP' + paid))
  } else {
    body.append(block('row', lead.targets.map(id => target(app, { id }))))
  }
  if (lead.noticed) body.append(line('quay-known', icon('eye', 16), l(lead.noticed)))
  return body
}

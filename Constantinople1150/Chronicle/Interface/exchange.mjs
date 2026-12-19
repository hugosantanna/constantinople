import { block, button, icon, line } from './elements.mjs'
import { shove } from '../Engine/intervention.mjs'
import { clamp } from '../Engine/ground.mjs'

const set = (node, text) => { if (node.textContent!==text) node.textContent = text }

export function hold(label, shortcut, id, press) {
  const node = button(label, null, 'nav-command', {hint:shortcut,id})
  node.onpointerdown = event => {
    node.setPointerCapture(event.pointerId)
    press(true)
  }
  node.onlostpointercapture = () => press(false)
  node.onkeydown = event => {
    if (['Enter',' '].includes(event.key)) press(true)
  }
  node.onkeyup = node.onblur = () => press(false)
  return node
}

// The same cues can be inspected one frame at a time in the action workshop.
export function readAction(e, t, help, touch) {
  const v = e.observed()
  if (e.type==='chase') {
    const message = e.pending==='caught' ? t('She stops', 'Ela parou') :
      e.pending==='lost' ? t('Out of sight', 'Fora de vista') :
      v.near ? t('Call out now', 'Chame agora') :
      v.phase==='ready' ? t('Catch the runner', 'Alcance a mensageira') :
      t('Runner','Mensageira') + '  ·  ' + Math.ceil(v.gap) + ' m'
    const hint = e.pending ? '' : v.near ? t('E  ·  Call out','E  ·  Chamar') :
      touch ? t('Push the stick fully forward. Hold Aim.', 'Leve o controle até a borda. Segure Mirar.') :
      help ? t('Shift + W  ·  Sprint', 'Shift + W  ·  Correr') :
        t('Shift + W  ·  Sprint     F  ·  Aim','Shift + W  ·  Correr     F  ·  Mirar')
    return {message,hint,amount:1-v.fraction,good:v.near}
  }
  const gap = !v.covered && !e.passed
  const won = e.pending==='held'
  const lost = e.pending==='broken' || e.passed
  const message = lost ? t('Petros slips through','Pedro passou') :
    won ? v.result==='turned' ? t('Turned aside','Golpe desviado') : t('Leon is safe','Leão está a salvo') :
    gap ? v.side<0 ? t('A  ·  Step left','A  ·  Vá para a esquerda') : t('D  ·  Step right','D  ·  Vá para a direita') :
    v.pulse && !v.guard ? t('X  ·  Deflect','X  ·  Desvie') :
    v.defenses===1 && v.phase==='shove' ? t('Blocked','Bloqueou') :
    v.guard ? t('Hold steady', 'Fique firme') : t('Protect Leon','Proteja Leão')
  const hint = won || lost ? '' : touch ? t('Step into his path. Hold Guard.', 'Fique na frente dele. Segure Defesa.') :
    v.guard ? t('A / D  ·  Stay in his path', 'A / D  ·  Feche a passagem') :
      t('Hold X to brace or tap on contact', 'Segure X ou aperte no impacto')
  const span = e.warning + shove.stride/shove.speed + shove.contact
  const amount = v.remaining==null ? 0 : 1 - v.remaining/span
  return {message,hint,amount,good:won || (v.pulse && !gap),bad:lost || gap}
}

export class ExchangeMeter {
  constructor(app) {
    this.app = app
    const {t} = app
    this.head = line('opponent-name')
    this.prompt = line('exchange-hint')
    this.fill = line('timing-inner')
    this.indicator = block('exchange-meter',this.head,block('timing',this.fill),this.prompt)
    this.head.setAttribute('aria-live','polite')
    this.guard = hold(t('Guard','Defesa'),'X','brace',state=>app.guard(state))
    this.help = hold(t('Aim','Mirar'),'F','aim',state=>{ app.controls.assist=state })
    this.call = button(t('Call','Chamar'),()=>app.interact(),'nav-command',{id:'call',hint:'E'})
    this.commands = block('combat-actions exchange-actions',this.guard,this.help,this.call)
    this.text = line()
    this.progress = line('timing-inner')
    this.bowl = block('bowl-cue',line('',icon('eye',16),this.text),block('timing',this.progress))
    this.bowl.hidden = true
  }

  update() {
    const {c,t,l,prefs,controls} = this.app
    const e = c.encounter
    this.bowl.hidden = !c.table.blind
    if (c.table.blind) {
      const cover = c.table.observe(c.player,c.view)
      set(this.text,l(cover.text))
      this.bowl.classList.toggle('covered',cover.hidden)
      this.progress.style.transform = 'scaleX(' + cover.progress + ')'
    }
    this.indicator.hidden = this.commands.hidden = e?.type!=='rush' && e?.type!=='chase'
    if (this.commands.hidden) return
    const rush = e.type==='rush'
    const help = controls.assist || controls.keys.has('KeyF')
    const cue = readAction(e,t,help,prefs.touch)
    set(this.head,cue.message)
    set(this.prompt,cue.hint)
    this.indicator.classList.toggle('held',!!cue.good)
    this.indicator.classList.toggle('lost',!!cue.bad)
    this.fill.style.transform = 'scaleX(' + clamp(cue.amount,0,1) + ')'
    this.guard.hidden = !rush
    this.help.hidden = this.call.hidden = rush
    this.guard.classList.toggle('pressed',e.held)
    this.help.classList.toggle('pressed',help)
    this.call.classList.toggle('pressed',!rush && e.observed().near)
  }
}

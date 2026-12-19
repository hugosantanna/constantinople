import { block, line, icon, button, symbol } from './elements.mjs'
import { hold } from './exchange.mjs'
import { angleGap, bearing, clamp } from '../Engine/ground.mjs'
import { delivery } from '../Engine/courier.mjs'

const set = (node,value) => { if (node.textContent!==value) node.textContent=value }
const alarm = n => ['signal','chase','reach'].includes(n.mode)
const distracted = n => ['investigate','read','stagger','rest'].includes(n.mode)
const css = (node,key,value) => { if (node.style[key]!==value) node.style[key]=value }

export function letterCue(e,s,t,touch=false) {
  const n=s.watcher
  if (e.pending) return e.pending==='lost' ? t('The letter tore','A carta rasgou') :
    t('The knot held','O nó resistiu')
  if (s.close) return s.guard ? t('Hold steady','Segure firme') :
    touch ? t('Defend now','Defenda agora') : t('X  ·  Guard now','X  ·  Defenda agora')
  if (s.reaction && e.elapsed-s.reaction.time<1.22)
    return s.reaction.kind==='turned' ? t('Hand turned aside','Mão desviada') : t('Blocked','Bloqueou')
  if (n.mode==='chase') return touch ? t('Run or guard','Corra ou defenda') :
    t('Shift  ·  Run     X  ·  Guard','Shift  ·  Corra     X  ·  Defesa')
  if (s.showing) return t('Throwing a decoy','Jogando a isca')
  if (n.mode==='signal') return s.decoys && n.gap>2.6 ?
    (touch ? t('Throw a decoy','Jogue uma isca') : t('E  ·  Draw them off','E  ·  Use a isca')) :
    t('Spotted  ·  Run','Viram você  ·  Corra')
  if (s.checking) return t('Check the five stitches','Confira os cinco pontos')
  if (s.cover>.79 && n.gap<8) return t('Hidden in the crowd','Oculto na multidão')
  if (n.mode==='investigate' || n.mode==='read') return t('Distracted  ·  Slip by','Vigia distraído  ·  Passe')
  if (n.attention>(s.decoys ? .16 : .34) && n.noticing) return s.decoys && n.gap>2.25 ?
    (touch ? t('Stop or use a decoy','Pare ou use a isca') : t('Pause or tap E for a decoy','Pare ou use a isca com E')) :
    n.gap<1.65 ? t('Keep moving','Continue andando') : t('Stop to lose attention','Pare para despistar')
  if (n.attention>.12 && !n.noticing) return t('Suspicion fading','Suspeita diminuindo')
  if (s.remaining<6) return t('A few more steps','Mais alguns passos')
  if (n.gap<7.6 && n.visible) return t('Walk past quietly','Passe em silêncio')
  return touch ? t('Hold Guide as you walk','Segure Guia ao andar') :
    t('W + F  ·  Follow the street','W + F  ·  Seguir a rua')
}

export class LetterMeter {
  constructor(app) {
    this.app=app
    const {t}=app
    this.arrow=line('letter-bearing',icon('arrow',19))
    this.route=line()
    this.sense=line('letter-alert')
    this.sense.setAttribute('aria-live','polite')
    this.thread=line('timing-inner')
    this.distance=line('letter-distance')
    this.header=block('letter-route',block('letter-heading',this.arrow,this.route,this.distance),
      block('timing',this.thread),this.sense)
    this.guide=hold(t('Guide','Guia'),'F','street-guide',v=>{ app.controls.assist=v })
    this.defend=hold(t('Guard','Defesa'),'X','street-guard',v=>app.guard(v))
    this.lure=button('',()=>app.interact(),'nav-command',{id:'street-decoy',hint:'E'})
    this.check=button(t('Letter','Carta'),()=>app.c.encounter?.check?.(),'nav-command',{id:'street-letter',hint:'Q'})
    this.view=symbol('eye',t('Change view','Mudar visão'),()=>app.view(),'letter-view')
    this.log=symbol('journal',t('Journal and map','Diário e mapa'),()=>app.open('journal'),'letter-log')
    this.actions=block('combat-actions exchange-actions letter-actions',this.guide,this.check,this.lure,this.defend)
    this.eyes=Array.from({length:3},()=>line('letter-eye',icon('eye',20)))
    this.text=block('letter-fold')
    this.node=block('letter-run',this.header,this.actions,...this.eyes,this.text,this.view,this.log)
    this.node.hidden=true
  }

  update() {
    const {c,stage,t,l,controls,prefs}=this.app
    const e=c.encounter
    this.node.hidden=e?.type!=='courier' || !!e.pass
    if (this.node.hidden) return
    const s=e.observed(), n=s.watcher
    const reveal=prefs.guidance || prefs.touch
    this.view.hidden=this.log.hidden=!prefs.touch
    this.node.classList.toggle('compact',!reveal)
    this.actions.hidden=!reveal || !!e.pending
    this.guide.classList.toggle('pressed',controls.assist || controls.keys.has('KeyF'))
    this.defend.classList.toggle('pressed',s.guard || s.close)
    this.check.classList.toggle('pressed',s.checking)
    this.lure.disabled=!s.decoys
    set(this.lure.querySelector('.action-label'),t('Decoy','Isca')+'  '+s.decoys)
    this.lure.hidden=!e.challenge.decoys
    set(this.route,e.challenge.to==='milion' ? t('The Milion','Milion') : t('Zoe at the well','Zoé no poço'))
    set(this.distance,Math.ceil(s.remaining)+' m')
    // The shared arrow icon points right. Zero bearing means straight ahead.
    this.arrow.hidden=!!e.contactActor
    if (s.target) css(this.arrow,'transform','rotate('+(angleGap(c.view.a,bearing(c.player,s.target))-Math.PI/2).toFixed(2)+'rad)')
    const alarmed=alarm(n) && !e.pending
    const good=s.pulse || e.pending && e.pending!=='lost' || distracted(n)
    const amount=s.close ? 1-s.contact/delivery.contact : n.attention
    this.header.classList.toggle('alert',alarmed || e.pending==='lost')
    this.header.classList.toggle('safe',!!good)
    css(this.thread,'transform','scaleX('+clamp(amount,0,1).toFixed(3)+')')
    set(this.sense,letterCue(e,s,t,prefs.touch))
    this.text.hidden=!s.checking
    if (s.checking) set(this.text,l(c.lead.evidence))
    e.watchers.forEach((w,i)=>{
      const badge=this.eyes[i]
      const point=stage.project(w,2.06)
      badge.hidden=!reveal || !!e.grab || !!e.pending || w.gap>14 || point.behind ||
        point.y<.18 || point.y>.92 || point.x<.02 || point.x>.98 || c.ground.trace(c.player,w)!==1
      if (badge.hidden) return
      badge.classList.toggle('alert',alarm(w))
      badge.classList.toggle('safe',distracted(w))
      css(badge,'left',(point.x*100).toFixed(2)+'%')
      css(badge,'top',(point.y*100).toFixed(2)+'%')
      css(badge,'opacity',(.5+.5*w.attention).toFixed(2))
    })
  }
}

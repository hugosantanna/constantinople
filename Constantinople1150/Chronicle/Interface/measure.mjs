import { block, button, line, symbol } from './elements.mjs'

const set=(node,text)=>{ if (node.textContent!==text) node.textContent=text }

function notices(t) {
  return {
    early:t('Safe. Let me lift it first.','Boa defesa. Espere eu erguer o bastão.'),
    caught:t('You caught it. Answer now.','Aparou. Responda agora.'),
    late:t('A breath too late.','Um instante tarde demais.'),
    marked:t('Your sleeve. Again.','Sua manga. De novo.'),
    returned:t('A clean return.','Boa resposta.'),
    evaded:t('Out of reach. Step in.','Fora do alcance. Avance.'),
    short:t('Only air. Come closer.','Só o ar. Chegue mais perto.'),
    pressed:t('The wood gives.','A madeira cede.'),
    stronger:t('Use both hands. Press.','Use as duas mãos. Pressione.'),
    lighter:t('A lighter touch.','Um toque mais leve.'),
    patience:t('Wait for my hands.','Espere minhas mãos.'),
    touched:t('A touch on the linen.','Um toque no linho.')
  }
}

function coach(e,t) {
  if (e.phase==='complete') return [t('Ready for three touches?','Vamos aos três toques?'),'again']
  if (e.result) return [e.result==='player' ? !e.score.leon ? t('Three touches. Clean sleeves.','Três toques. Mangas limpas.') :
    t('You have the measure.','Você acertou a distância.') : t('Leon takes the set.','Leão venceu a série.'),'again']
  if (e.step) return [e.step.direction===1?t('Close the distance','Encurte a distância'):t('Let the staff pass','Deixe o bastão passar'),null]
  if (e.phase==='swing') {
    if (e.queued) return [t('Return ready','Resposta pronta'),null]
    if (e.next==='answer') return e.close ? [t('Touch the sleeve','Toque a manga'),'light'] :
      [t('Wait for his arm to fall','Espere o braço baixar'),null]
    if (e.verdict) return [null,null]
    if (e.stroke.actor==='player') return [e.stroke.weight==='heavy'?
      t('Press through the guard','Pressione a guarda'):t('Aim for the sleeve','Mire na manga'),null]
    if (e.parry) return [t('Catch the wood','Apare o golpe'),'guard']
    if (e.stroke.target==='wood') return [t('Hold the line','Firme a guarda'),null]
    return [e.close?t('Watch your sleeve','Cuidado com a manga'):t('Stay wide','Fique longe'),null]
  }
  if (e.cue==='read') return [e.held ? t('Release before he lifts','Solte antes que ele levante') :
    t('Wait for the lift','Espere o bastão subir'),null]
  if (!e.close) return [t('Step inside his reach','Dê um passo à frente'),'step']
  if (e.cue==='bind') return [t('Press against the wood','Pressione o bastão'),'heavy']
  return [e.cue==='tap'?t('Touch my sleeve','Toque minha manga'):t('Answer with a tap','Responda com um toque'),'light']
}

export class StaffLesson {
  constructor(app) {
    this.app=app
    const {t}=app
    this.say=notices(t)
    this.title=line('measure-name')
    this.score=line('measure-score')
    this.gap=line('measure-gap')
    this.prompt=line('measure-cue')
    this.prompt.setAttribute('role','status')
    this.notice=line('measure-note')
    this.bar=line('measure-ribbon')
    this.guide=block('measure-rule',this.bar)
    const lesson=()=>app.c.lesson
    this.commands={
      step:button('',()=>lesson()?.move(lesson().close?-1:1),'',{id:'step',hint:'W'}),
      light:button(t('Touch','Tocar'),()=>lesson()?.hit('light'),'',{id:'tap',hint:'Z'}),
      guard:button(t('Parry','Aparar'),null,'',{id:'catch',hint:'X'}),
      heavy:button(t('Press','Pressionar'),()=>lesson()?.hit('heavy'),'',{id:'press',hint:'C'})
    }
    const guard=this.commands.guard
    guard.onpointerdown=ev=>{ guard.setPointerCapture(ev.pointerId); app.guard(true) }
    guard.onlostpointercapture=()=>app.guard(false)
    guard.onclick=ev=>{ if (!ev.detail && ev.pointerType!=='touch') { app.guard(true); app.guard(false) } }
    this.drill=block('measure-hand',Object.values(this.commands))
    this.next=button('',()=>app.interact(),'next-set',{id:'three',hint:'E'})
    this.rest=block('measure-hand',this.next,button(app.staffTrial?t('Leave','Sair'):
      t('Return the staff','Devolver o bastão'),()=>app.returnStaff(),'',{id:'return-staff'}))
    this.view=symbol('eye',t('Change camera · V','Trocar câmera · V'),()=>app.view(),'measure-view')
    this.node=block('staff-lesson',
      block('measure-head',this.title,this.score),this.view,
      block('measure-foot',this.notice,this.prompt,this.guide,this.drill,this.rest,this.gap))
    this.node.hidden=true
  }

  update() {
    const {app}=this,{c,t}=app,e=c.lesson
    this.node.hidden=!e
    if (!e) return
    const [words,signal]=coach(e,t)
    const {score}=e
    const order=e.cue==='tap'?1:e.cue==='bind'?2:3
    set(this.title,e.match?t('First to three','Três toques'):t('The long measure','O alcance do bastão'))
    set(this.score,e.match ? t('You','Você')+'  '+score.player+'  –  '+score.leon+'  '+t('Leon','Leão') :
      e.completed ? t('Lesson complete','Treino concluído') : t('Lesson ','Treino ')+order+' / 3')
    this.rest.hidden=!e.intermission
    this.drill.hidden=e.intermission
    const feedback=this.say[e.feedback]
    set(this.notice,words && !e.intermission && feedback ? feedback : '')
    set(this.prompt,words||feedback||'')
    this.node.classList.toggle('catching',e.parry)
    const shape=e.parry ? e.clock/e.stroke.decide : e.limit ? e.remaining/e.limit : 0
    this.bar.style.transform='scaleX('+shape+')'
    this.guide.classList.toggle('waiting',Boolean(e.limit))
    const step=this.commands.step
    set(step.firstElementChild,e.close?t('Back','Recuar'):t('Step in','Avançar'))
    set(step.lastElementChild,e.close?'S':'W')
    for (const [key,btn] of Object.entries(this.commands))
      btn.classList.toggle('mark',signal===key && (!e.match || app.prefs.guidance))
    set(this.next.firstElementChild,e.result?t('Another set','Outra série'):t('First to three','Três toques'))
    set(this.gap,e.intermission?t('No stakes · No injuries','Sem apostas · Sem ferimentos'):
      (app.lang==='pt'?e.gap.toFixed(2).replace('.',','):e.gap.toFixed(2))+' m  ·  '+
      (e.close?t('In reach','Ao alcance'):t('Outside','Fora do alcance')))
  }
}

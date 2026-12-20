import { waterTrial } from '../Engine/water-practice.mjs'
import { waterCue,waterBeat } from '../Story/water-motion.mjs'
import { equilibrium,measure,jarFraction } from '../Engine/water-level.mjs'
import { forms,levelAtJoint } from '../Engine/water-vessels.mjs'
import { clamp } from '../Engine/ground.mjs'
import { anchor,block,button,download,el,line,range,select,symbol } from './elements.mjs'

const poses={left:1.38,right:1.38,tap:1.21,look:1.26,pour:1.27,fish:0}
const read=(params,k,lo,hi,base)=>params.has(k) && Number.isFinite(Number(params.get(k))) ?
  clamp(Number(params.get(k)),lo,hi) : base
export function fieldDesk(app) {
  if (!app.waterTrial || app.modal() || !app.c?.waterLead || app.c.fighting || app.c.encounter) return
  const {c:live,stage,t,l}=app
  const params=new URLSearchParams(location.search)
  const c=waterTrial(app.world,new URLSearchParams({at:'lift'}))
  const preset=params.get('cue')
  const settings={yaw:read(params,'turn',-66,66,13),pitch:read(params,'pitch',-8,69,21),
    zoom:read(params,'zoom',.6,2.65,1),hour:live.hour}
  let take=Object.hasOwn(poses,preset)?preset:'left'
  let cue,playing=false,now=0,zero=0,raf=0,redraw=0,current
  const lab=el('dialog','vessel-desk')
  lab.setAttribute('aria-label',t('Water study','Estudo da água'))
  const clock=el('input','vessel-clock')
  Object.assign(clock,{type:'range',min:0,step:.01})
  clock.setAttribute('aria-label',t('Time in seconds','Tempo em segundos'))
  const play=button('',()=>playing?stop():run(),'primary',{id:'vessel-play'})
  const moment=el('output','vessel-seconds')
  const phase=line('vessel-legend')
  const info=line('vessel-readout')
  const status=line('vessel-action')
  const prev=symbol('back',t('Previous 10 ms','Voltar 10 ms'),()=>seek(now-.01))
  const next=symbol('arrow',t('Next 10 ms','Avançar 10 ms'),()=>seek(now+.01))
  const actions={left:t('Left up','Esquerda para cima'),right:t('Right up','Direita para cima'),
    tap:t('Tap','Bater'),look:t('Inspect','Examinar'),pour:t('Fill','Encher'),fish:t('Underside','Fundo')}
  const choice=select(t('Study','Ação'),take,actions,k=>{take=k;reset()})
  const slider=(key,label,a,b,step)=>range(label,settings[key],a,b,step,v=>{
    settings[key]=v
    paint()
  },v=>step===1?v+'°':v.toFixed(2)+'×')
  const hour=select(t('Light','Luz'),settings.hour,{dawn:t('Dawn','Amanhecer'),day:t('Day','Dia'),
    dusk:t('Dusk','Entardecer'),night:t('Night','Noite')},v=>{settings.hour=v;paint()})
  const jump=button(t('Key moment','Instante chave'),()=>seek(poses[take]),'quiet',{id:'vessel-key'})
  const stroke=button(t('Share view','Compartilhar'),async()=>{
    const url=new URL('/',location.href)
    url.search=new URLSearchParams({practice:'water',at:'lift',desk:1,cue:take,when:now.toFixed(2),
      turn:settings.yaw,pitch:settings.pitch,zoom:settings.zoom,hour:settings.hour,lang:app.lang})
    try {await navigator.clipboard.writeText(url.href);status.textContent=t('View copied','Vista copiada')}
    catch {history.replaceState(null,'',url);status.textContent=t('Copy the address bar','Copie a barra de endereços')}
  },'quiet',{id:'vessel-link'})
  const data=button(t('Measurements','Medidas'),()=>{
    const samples=[]
    for(let i=0;i<=Math.round((cue?.duration??0)*100);i++) samples.push(sample(i*.01))
    download('water-'+take+'.json',{version:1,study:take,intervalMs:10,settings,samples})
  },'quiet',{id:'vessel-data'})
  async function saveShape(id) {
    stop()
    model.disabled=basin.disabled=true
    try {
      const blob=await stage.water.save(id)
      const a=document.createElement('a')
      a.download='well-'+id+'.glb'
      a.href=URL.createObjectURL(blob)
      a.click()
      setTimeout(()=>URL.revokeObjectURL(a.href),3500)
      status.textContent=t('Model saved','Modelo salvo')
    } catch(error) {
      console.error(error)
      status.textContent=t('Model unavailable','Modelo indisponível')
    } finally {model.disabled=basin.disabled=false}
  }
  const model=button('GLB',()=>saveShape(take==='fish'||take==='pour'?'cup':'jar'),'quiet',{id:'vessel-glb'})
  const basin=button(t('Basin GLB','Bacia GLB'),()=>saveShape('pan'),'quiet',{id:'vessel-pan'})
  const story=anchor(t('Story & sound','História e som'),'/Story/water-lab.html?lang='+app.lang,'journal','quiet')
  Object.assign(story,{target:'_blank',rel:'noopener'})
  const exit=button(t('Resume','Continuar'),()=>lab.close(),'secondary',{hint:'F4',id:'vessel-exit'})
  lab.append(block('vessel-head',el('h2','',l(live.waterLead.title)),exit),
    block('vessel-preview',phase,info),
    block('vessel-console',block('vessel-row',choice,hour,play,jump),
      block('vessel-track',prev,clock,next,moment),
      block('vessel-camera',slider('yaw',t('Turn','Giro'),-66,66,1),slider('pitch',t('Height','Altura'),-8,69,1),
        slider('zoom',t('Lens','Lente'),.6,2.65,.01)),
      block('vessel-footer',model,basin,data,stroke,story,status)))
  app.controls.clear()
  app.hud.root.hidden=true
  document.body.append(lab)
  lab.showModal()
  function sample(at) {
    const beat=waterBeat(cue,at)
    const axis=equilibrium('jar',jarFraction(beat.fill),beat.tilt)
    return {seconds:at,tilt:beat.tilt,lift:beat.lift,jarMl:measure('jar',axis,beat.tilt),
      cupMl:measure('cup',forms.cup.mark)*beat.cup,wetMm:levelAtJoint(beat.tilt,axis),
      seamWet:levelAtJoint(beat.tilt,axis)>=0,caption:beat.caption,impact:beat.leak}
  }
  function paint() {
    if (!lab.open) return
    const speaker=c.sites[take==='tap' || take==='look'?'water_gap':'water_pan']
    const beat=waterBeat(cue,now)
    const state={desk:settings,cue,time:now,beat,phase:speaker.id==='water_gap'?'clue':take==='pour'?'carry':'lift',
      choice:take==='fish'?'buy':null,bottom:take==='fish'}
    c.hour=settings.hour
    stage.paint(c,0,{speaker,water:state,conversation:{node:'water.lab.'+take,speaker:speaker.id,choices:[]}})
    current=sample(now)
    const n=x=>x.toFixed(1).replace('.',t('.',','))
    phase.textContent=take==='fish'?t('A fish in blue','Um peixe azul'):l(beat.caption)||actions[take]
    info.textContent=take==='fish'?t('Cup · 85 mm','Caneca · 85 mm'):take==='pour'?
      n(current.cupMl)+' mL':n(current.jarMl/1000)+' L  ·  '+n(Math.abs(current.wetMm))+' mm '+
        (current.seamWet?t('above the split','acima da fenda'):t('below the split','abaixo da fenda'))
    moment.textContent=now.toFixed(2)+' s'
    clock.value=now
  }
  function stop() {
    cancelAnimationFrame(raf)
    app.sound.water.silence()
    playing=false
    play.firstChild.textContent=t('Play','Reproduzir')
  }
  function seek(v) {
    stop()
    now=clamp(Math.round(v*100)/100,0,cue?.duration??0)
    paint()
  }
  function run() {
    if (!cue) return
    stop()
    playing=true
    zero=performance.now()
    app.sound.water.play(cue)
    play.firstChild.textContent=t('Pause','Pausa')
    const frame=tick=>{
      if (!lab.open || !playing) return
      now=clamp((tick-zero)/1000,0,cue.duration)
      paint()
      if(now<cue.duration) raf=requestAnimationFrame(frame)
      else stop()
    }
    frame(zero)
  }
  function reset(first=false) {
    cue=take==='fish'?null:['left','right'].includes(take)?waterCue('lift',take):waterCue(take)
    status.textContent=''
    clock.max=cue?.duration??0
    play.disabled=jump.disabled=prev.disabled=next.disabled=clock.disabled=!cue
    seek(first?read(params,'when',0,cue?.duration??0,poses[take]):poses[take])
  }
  clock.oninput=()=>seek(clock.valueAsNumber)
  lab.onkeydown=e=>{
    if (e.ctrlKey || e.altKey || e.metaKey) return
    if (e.code==='F4') { e.preventDefault();e.stopPropagation();if(!e.repeat)lab.close();return }
    if (e.target.matches('select,input')) return
    if (e.code==='Space') {e.preventDefault();if(!e.repeat)play.click()}
    if (e.code==='ArrowRight' || e.code==='ArrowLeft') {
      e.preventDefault();seek(now+(e.code==='ArrowRight'?.01:-.01))
    }
  }
  function update() {
    if (lab.open && !playing && stage.district.dirty) paint()
    if (lab.open) redraw=requestAnimationFrame(update)
  }
  function hidden(){if(document.hidden)stop()}
  lab.addEventListener('close',()=>{
    stop()
    cancelAnimationFrame(redraw)
    window.removeEventListener('resize',paint)
    document.removeEventListener('visibilitychange',hidden)
    app.controls.clear()
    lab.remove()
    app.timeLast=performance.now()
    app.hud.root.hidden=app.screen!=='play'||app.hiddenHud
    stage.paint(live,0,app.stageState())
    if (app.screen==='play') app.canvas.focus({preventScroll:true})
  },{once:true})
  document.addEventListener('visibilitychange',hidden)
  window.addEventListener('resize',paint)
  reset(true)
  stage.water?.ready?.then(()=>paint()).catch(()=>{status.textContent=t('Glaze unavailable','Esmalte indisponível')})
  update()
}

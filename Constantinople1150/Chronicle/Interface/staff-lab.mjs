import { Campaign } from '../Engine/campaign.mjs'
import { clamp } from '../Engine/ground.mjs'
import { blow,contactPoint,lessonYaw,mark,pairAt,stride,timings } from '../Engine/measure.mjs'
import { block,button,download,el,label,line,range,select,symbol } from './elements.mjs'

const showTime=i=>String(i*10).padStart(3,'0')+' ms'
const field=(node,key)=>{ node.lastChild.dataset.field=key; return node }

// Use a second campaign with the same street geometry and loaded cast.
// Sampling, re-lighting and scrubbing must leave the live exchange untouched.
export function fieldDesk(app) {
  if (!app.staffTrial || app.modal() || !app.c?.lesson) return
  const {c:live,stage,t}=app
  const current=live.lesson
  app.controls.clear()
  const c=new Campaign({...app.world,saved:live.encode()})
  if (!c.practise()) return
  const e=c.lesson, prior=live.view.first, start=current.stroke
  const config={actor:start?.actor??'player',weight:start?.weight??'heavy',target:start?.target??'wood',
    first:prior,hour:live.hour,speed:.4,yaw:lessonYaw(stage.camera.aspect),elevation:1.49,scale:1,pin:true,
    guard:start?.guard===0?'early':'late'}
  const desk=el('dialog','staff-study')
  desk.setAttribute('aria-label',t('Contact study','Estudo do contato'))
  const change=el('input','stroke-range')
  Object.assign(change,{type:'range',min:0,step:1})
  change.setAttribute('aria-label',t('Position in stroke','Instante do golpe'))
  const marker=line('staff-point')
  const stamp=line('stroke-stamp'),phase=line('stroke-phase')
  const point=line('stroke-point'),status=block('stroke-status',stamp,phase,point)
  const tickText=el('output','stroke-time')
  const step=button(t('Play','Reproduzir'),()=>playing?stop():run(),'stroke-play',{id:'stroke-play',hint:'Space'})
  const prev=symbol('back',t('Previous 10 ms','Voltar 10 ms'),()=>seek(frame-1),'stroke-prev')
  const next=symbol('arrow',t('Next 10 ms','Avançar 10 ms'),()=>seek(frame+1),'stroke-next')
  const split=button('',()=>seek(e.stroke.decide),'',{id:'commit-frame'})
  const contact=button('',()=>seek(e.stroke.contact),'',{id:'impact-frame'})
  const finish=button(t('Settle','Recompor'),()=>seek(e.stroke.end),'',{id:'end-frame'})
  const lane=block('stroke-lane',prev,change,next,tickText)
  const rail=block('stroke-cuts',step,split,contact,finish)
  const choices=(key,name,options)=>field(select(name,config[key],options,value=>{
    config[key]=value
    reset()
  }),key)
  const target=choices('target',t('Target','Alvo'),{wood:t('Staff','Bastão'),linen:t('Sleeve','Manga'),air:t('Miss','Fora de alcance')})
  const who=choices('actor',t('Lead','Quem ataca'),{player:t('Traveller','Viajante'),leon:t('Leon','Leão')})
  const weight=choices('weight',t('Stroke','Golpe'),{light:t('Touch','Toque'),heavy:t('Press','Pressão')})
  const guard=choices('guard',t('Cover','Defesa'),{early:t('Early','Cedo'),late:t('Last instant','Último instante')})
  const hour=choices('hour',t('Hour','Hora'),{dawn:t('Dawn','Manhã'),day:t('Day','Dia'),dusk:t('Dusk','Entardecer'),night:t('Night','Noite')})
  const tune=(key,name,min,max,step,unit)=> {
    const ctrl=range(name,config[key],min,max,step,value=>{
      config[key]=value
      paint()
    },n=>n.toFixed(step<1?2:0)+unit)
    ctrl.querySelector('input').dataset.field=key
    return ctrl
  }
  const side=tune('yaw',t('Orbit','Giro'),-165,165,1,'°')
  const height=tune('elevation',t('Height','Altura'),.48,3.2,.01,' m')
  const scale=tune('scale',t('Lens','Lente'),.8,3,.05,'×')
  const speed=tune('speed',t('Speed','Ritmo'),.1,1.25,.05,'×')
  const first=button('',()=>{
    config.first=!config.first
    view()
    paint()
  },'',{id:'eyes',hint:'V'})
  const pointToggle=button('',()=>{
    config.pin=!config.pin
    view()
    paint()
  },'',{id:'pin-point'})
  function view() {
    first.firstChild.textContent=config.first?t('Both figures','Ver os dois'):t('My eyes','Meus olhos')
    pointToggle.firstChild.textContent=config.pin?t('Hide target','Ocultar alvo'):t('Show target','Mostrar alvo')
    for (const row of [side,height,scale]) row.querySelector('input').disabled=config.first
  }
  const exportTake=button(t('Export','Exportar'),()=>{
    const s=e.stroke
    const joints=Object.fromEntries(['player','leon'].map(id=>[id,stage.cast.actors[id].actor.sha256]))
    const stamps=Array.from({length:s.end+1},(_,i)=>({
      tick:i,player:pairAt(s,i,'player').motion,leon:pairAt(s,i,'leon').motion
    }))
    download('measure-'+config.actor+'-'+config.weight+'-'+config.target+'.json',{
      version:1,district:c.data.source,hz:100,frame,config,stroke:s,casts:joints,
      pan:config.first?0:clamp(stage.project(s.actor==='player'?c.player:c.opponent,1.25).x*2-1,-1,1),
      view:stage.cast.arms.actor.sha256,point:e.stroke.target==='air'?null:pointAt(),stamps
    })
  },'',{id:'staff-data',glyph:'file'})
  const listen=el('a','',t('Sound','Som'))
  Object.assign(listen,{href:'/Story/staff-audio.html?lang='+app.lang,target:'_blank',rel:'noopener',
    title:t('Open the sound desk in another tab','Abrir a mesa de som em outra aba')})
  const controls=block('stroke-controls',block('stroke-selects',who,weight,target,guard,hour),
    block('stroke-ranges',side,height,scale,speed),block('stroke-actions',pointToggle,listen,exportTake))
  const settings=button(t('Adjust','Ajustar'),()=>{
    controls.hidden=!controls.hidden
    settings.setAttribute('aria-expanded',String(!controls.hidden))
  },'',{id:'change-take',glyph:'settings'})
  controls.hidden=true
  settings.setAttribute('aria-expanded','false')
  const tray=block('stroke-tray',controls,rail,lane)
  const head=block('stroke-head',block('',label(t('The long measure','O alcance do bastão')),status),
    block('stroke-actions',settings,first,button(t('Resume','Continuar'),()=>desk.close(),'',{id:'resume-staff',hint:'F4'})))
  desk.append(marker,head,tray)
  let frame=0,playing=false,raf=0,last=0,carry=0,cut=0
  function pointAt() {
    const s=e.stroke, source=s.actor==='player'?c.player:c.opponent
    const clip=stage.cast.actors[s.actor].clips[pairAt(s,s.contact,s.actor).motion.action]
    return contactPoint(source,clip)
  }
  function paint() {
    if (!desk.open) return
    const s=e.stroke,pos=pointAt()
    c.hour=config.hour
    c.view.first=config.first
    e.time=e.clock=frame
    e.phase='swing'
    stage.paint(c,0,{staff:{...config,steady:true,target:config.scale>1.2?pos:null}})
    tickText.textContent=showTime(frame)
    change.value=frame
    phase.textContent=frame===s.contact?(s.target==='air'?t('Wide','Longe'):t('Contact','Contato')):
      frame<=s.decide?t('Lift','Preparação'):frame<s.contact?t('Committed','Em curso'):t('Rebound','Retorno')
    stamp.textContent=s.actor==='player'?t('Traveller','Viajante'):t('Leon','Leão')
    point.textContent=(s.target==='wood'?t('Wood','Madeira'):s.target==='air'?t('Air','Ar'):t('Linen','Linho'))+
      '  ·  '+e.gap.toFixed(2)+' m'
    const projection=pos && stage.project(pos,0)
    marker.hidden=!projection || projection.behind || !config.pin || s.target==='air'
    if (!marker.hidden) {
      marker.style.left=(100*projection.x)+'%'
      marker.style.top=(100*projection.y)+'%'
      marker.classList.toggle('on-mark',Math.abs(frame-s.contact)<=1)
    }
    contact.classList.toggle('selected',frame===s.contact)
    split.classList.toggle('selected',frame===s.decide)
    finish.classList.toggle('selected',frame===s.end)
  }
  function stop() {
    playing=false
    cancelAnimationFrame(raf)
    step.firstChild.textContent=t('Play','Reproduzir')
  }
  function run() {
    if (frame>=e.stroke.end) frame=0
    playing=true
    last=performance.now()
    carry=0
    step.firstChild.textContent=t('Pause','Pausa')
    const loop=now=>{
      carry+=Math.max(0,Math.min(now-last,120))*.1*config.speed
      last=now
      frame=Math.min(e.stroke.end,frame+Math.floor(carry))
      carry%=1
      paint()
      if (frame>=e.stroke.end || !desk.open) stop()
      else raf=requestAnimationFrame(loop)
    }
    raf=requestAnimationFrame(loop)
  }
  function seek(value) {
    stop()
    frame=clamp(Math.round(value),0,e.stroke.end)
    paint()
  }
  function reset(initial=false) {
    const {weight,actor,target,guard:timing}=config
    e.place(mark+(target==='air'?stride:0))
    const block=target==='wood'?(timing==='late'?timings[weight].decide:0):null
    const s=e.stroke=blow(actor,weight,e.gap,block)
    guard.querySelector('select').disabled=target!=='wood'
    change.max=s.end
    split.firstChild.textContent=t('Commit','Decisão')+' · '+showTime(s.decide)
    contact.firstChild.textContent=(s.target==='air'?t('Wide','Longe'):t('Contact','Contato'))+' · '+showTime(s.contact)
    seek(initial && start?current.clock:s.contact)
    // A paused, newly loaded district may finish a tile on the next frame.
    cancelAnimationFrame(cut)
    cut=requestAnimationFrame(()=>{if (!playing) paint()})
  }
  change.addEventListener('input',()=>seek(change.valueAsNumber))
  desk.addEventListener('keydown',ev=>{
    if (ev.ctrlKey || ev.altKey || ev.metaKey) return
    if (ev.code==='F4') {
      ev.preventDefault()
      ev.stopPropagation()
      if (!ev.repeat) desk.close()
      return
    }
    if (ev.code==='KeyV') { ev.preventDefault();first.click();return }
    if (ev.target.matches('select,input')) return
    if (ev.code==='Space') { ev.preventDefault();if(!ev.repeat) step.click() }
    if (ev.code==='ArrowRight') { ev.preventDefault();seek(frame+1) }
    if (ev.code==='ArrowLeft') { ev.preventDefault();seek(frame-1) }
  })
  const resize=()=>{ if (!playing) paint() }
  desk.addEventListener('close',()=>{
    stop()
    cancelAnimationFrame(cut)
    window.removeEventListener('resize',resize)
    desk.remove()
    app.controls.clear()
    app.timeLast=performance.now()
    app.hud.root.hidden=app.screen!=='play' || app.hiddenHud
    stage.paint(live,0,app.stageState())
    if (app.screen==='play') app.canvas.focus({preventScroll:true})
  },{once:true})
  document.body.append(desk)
  desk.showModal()
  app.hud.root.hidden=true
  window.addEventListener('resize',resize)
  view()
  reset(true)
}

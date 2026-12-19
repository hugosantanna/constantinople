import { block,button,copy,download,el,icon,label,line,range,select,title } from './elements.mjs'
import { LetterPlot } from './letter-plot.mjs'
import { dimensions } from '../Engine/letter-trace.mjs'
import { practiceOptions,practiceSettings,predictRun } from '../Engine/letter-practice.mjs'
import { delivery } from '../Engine/courier.mjs'
import { tableTitles } from '../Story/chapter-titles.mjs'
import { catalog } from '../Systems/index.mjs'
import { clamp } from '../Engine/ground.mjs'

const words={
  collect:['Taking the letter','Recebendo a carta'], search:['Looking','Observando'],patrol:['Walking','Andando'],
  chase:['Chase','Perseguição'],signal:['Signal','Sinal'],reach:['Reach','Tentativa'],slipped:['Escaped','Escapou'],
  stagger:['Reeling','Cambaleando'],rest:['Resting','Descanso'],investigate:['Lured','Atraído'],read:['Checking','Examinando'],
  back:['Returning','Voltando'],turned:['Deflected','Desviou'],blocked:['Blocked','Defendeu'],broken:['Torn','Rasgou'],
  throw:['Throw','Lançamento'],pass:['Handoff','Entrega'],bait:['Decoy taken','Seguiu a isca'],miss:['Decoy missed','Isca perdida'],
  lost:['Letter lost','Carta perdida'],crowd:['Pursuit lost','Despistou'],guard:['Guarded','Defesa'],clean:['Unseen','Sem ser visto'],
  withdraw:['Returned','Devolveu'],courier:['In transit','A caminho'],arrival:['Arrived','Chegou'],seized:['Stopped','Parou']
}
const controls={
  notice:['Daylight sight','Alcance diurno'],cone:['Vision arc','Campo de visão'],ear:['Hearing','Audição'],
  chase:['Pursuit speed','Velocidade de perseguição'],remember:['Time out of sight','Tempo fora de vista'],decoy:['Decoy range','Alcance da isca']
}
const seconds=n=>n.toFixed(1)+' s'
const nearest=(samples,t)=>clamp(Math.round((t-samples[0].t)*10),0,samples.length-1)

function selectors(app) {
  const {l,t}=app
  const names=(list,get)=>Object.fromEntries(list.map(k=>[k,get(k)]))
  return {
    to:[t('Destination','Destino'),{milion:'Milion',well:t('The well','Poço')}],
    round:[t('Letter','Carta'),{1:'I',2:'II',3:'III'}],
    plan:[t('Carry','Carga'),{plain:t('Just the letter','Só a carta'),decoy:t('Two decoys','Duas iscas'),relay:t('Relay','Recado')}],
    build:[t('Traveller','Viajante'),names(practiceOptions.build,k=>l(catalog.builds[k].name))],
    ending:[t('At the table','Na banca'),names(practiceOptions.ending,k=>l(tableTitles[k]))],
    hour:[t('Hour','Hora'),{dawn:t('Dawn','Manhã'),day:t('Day','Dia'),dusk:t('Dusk','Entardecer'),night:t('Night','Noite')}],
    view:[t('View','Visão'),{third:t('Shoulder','Ombro'),first:t('Eyes','Olhos')}]
  }
}

export function fieldDesk(app) {
  const {t,c}=app, actual=c.trial
  if (!actual || app.modal()) return
  const fmt=id=>words[id] ? t(...words[id]) : id
  app.controls.clear()
  c.stop()
  const dialog=el('dialog','field-desk')
  const heading=title(t('On the lookout','De olho na rua'))
  heading.id='field-title'
  dialog.setAttribute('aria-labelledby',heading.id)
  const changes=new URLSearchParams(actual.config)
  for (const key of Object.keys(dimensions)) {
    const value=actual.action.rules[key]
    if (value!==delivery[key]) changes.set(key,String(value))
  }
  const view=el('canvas','field-map')
  view.setAttribute('aria-label',t('Route and lookout sight lines','Rota e campo de visão dos vigias'))
  const plot=new LetterPlot(view,c.ground)
  const output=line('field-status')
  output.setAttribute('role','status')
  const titleLine=line('field-take')
  const stat=line('field-stat')
  const gauges=block('field-readings'),log=block('field-log')
  const clock=el('input','field-clock')
  Object.assign(clock,{type:'range',min:'0',step:'1'})
  clock.setAttribute('aria-label',t('Street time','Tempo na rua'))
  const at=el('output','field-time')
  const frame=block('field-playhead',clock,at)
  const previews=new Map()
  let replay=actual,run=0
  const flags=actual.action.watchers.map((n,i)=>{
    const key=line('field-person',['I','II','III'][i])
    const reading=line('field-value')
    const bar=el('meter')
    bar.min=0; bar.max=1
    bar.setAttribute('aria-label',t('Attention','Atenção')+' '+key.textContent)
    const status=line('field-read')
    gauges.append(block('field-watcher',key,reading,bar,status))
    return {reading,bar,status}
  })
  function inspect(index) {
    const s=replay.frames[index]
    if (!s) return
    plot.show(replay,index)
    clock.value=index
    at.textContent=seconds(s.t)
    stat.textContent=s.speed.toFixed(1)+' m/s  ·  '+Math.ceil(s.stamina)+' '+t('stamina','fôlego')+'  ·  '+
      s.decoys+' '+(s.decoys===1 ? t('decoy','isca') : t('decoys','iscas'))
    s.watchers.forEach((n,i)=>{
      const {reading,bar,status}=flags[i]
      reading.textContent=fmt(n.mode)+' · '+n.gap.toFixed(1)+' m'
      bar.value=n.attention
      const cue=n.mode==='chase'||n.mode==='reach' ? t('Closing','Aproximação') :
        n.cover>.8 ? t('Obscured','Encoberto') :
        n.heard ? t('Heard','Ouviu') : n.seen ? t('Seen','Avistou') : t('No contact','Sem contato')
      status.textContent=cue+' · '+Math.round(100*n.attention)+'%'
    })
  }
  clock.oninput=()=>inspect(clock.valueAsNumber)
  function load(trial) {
    replay=trial
    const policy=trial===actual ? t('Your run','Sua passagem') : options[trial.policy]
    const last=trial.frames.length-1
    clock.max=last
    const duration=trial.frames[last].t
    titleLine.textContent=policy+'  ·  '+fmt(trial.action.outcome||trial.frames[last].phase)+'  ·  '+seconds(duration)
    log.replaceChildren(...trial.events.map(entry=>{
      const skip=button(seconds(entry.time)+'  '+fmt(entry.result),()=>inspect(nearest(trial.frames,entry.time)),'quiet')
      skip.disabled=entry.time<trial.frames[0].t
      return skip
    }))
    if (!log.children.length) log.append(copy(t('Walk or simulate a run to record events.',
      'Ande ou simule uma passagem para registrar os sinais.')))
    const first=trial.events.find(evt=>['signal','reach','throw'].includes(evt.result))
    inspect(trial===actual ? last : first ? nearest(trial.frames,first.time) : Math.floor(last*.5))
  }
  const params=new URLSearchParams(changes), selects={},sliders={}
  const set=(key,value)=>{
    run++
    if (value===delivery[key]) params.delete(key)
    else params.set(key,value)
    output.textContent=t('Edited settings. Simulate or play to apply.','Ajustes pendentes. Simule ou jogue para aplicar.')
    if (key==='ending') {
      const q=selects.plan
      const closed=value==='name'
      q.querySelector('option[value=relay]').disabled=closed
      if (closed && q.value==='relay') {q.value='decoy';params.set('plan','decoy')}
    }
  }
  const settings=block('field-options')
  for (const [id,[name,list]] of Object.entries(selectors(app))) {
    const field=select(name,params.get(id),list,v=>set(id,v))
    const target=selects[id]=field.querySelector('select')
    target.name=id
    settings.append(field)
  }
  selects.plan.querySelector('option[value=relay]').disabled=params.get('ending')==='name'
  const tuning=block('field-adjust')
  for (const [id,[lo,hi,step,unit]] of Object.entries(dimensions)) {
    const display=n=>id==='cone' ? Math.round(360*n/Math.PI)+'°' : n.toFixed(step===.1?1:2)+' '+unit
    const row=range(t(...controls[id]),actual.action.rules[id],lo,hi,step,n=>set(id,n),display)
    sliders[id]=row.querySelector('input')
    sliders[id].name=id
    tuning.append(row)
  }
  const reset=button(t('Game values','Valores do jogo'),()=>{
    for (const [id,input] of Object.entries(sliders)) {
      input.value=delivery[id]
      input.dispatchEvent(new Event('input'))
    }
  },'quiet',{id:'reset-rules'})
  const options={walk:t('Walk and guard','Andar e defender'),rush:t('Sprint','Correr'),
    lure:t('Lure and slip by','Usar iscas'),risk:t('Walk unguarded','Sem defesa')}
  let way='lure'
  const pilot=select(t('Test route','Teste da rota'),way,options,id=>{
    way=id
    run++
    output.textContent=t('Simulate to test this approach.','Simule para testar esta opção.')
  })
  pilot.querySelector('select').name='policy'
  async function predict() {
    const ticket=++run,id=way,url=new URLSearchParams(params),key=url.toString()+'|'+id
    try {
      let result=previews.get(key)
      if (!result) {
        result=await predictRun(app.world,url,id,time=>new Promise(resolve=>{
          output.textContent=t('Testing','Testando')+'  ·  '+seconds(time)
          requestAnimationFrame(()=>resolve())
        }),()=>ticket!==run)
      }
      if (!result || ticket!==run) return
      previews.set(key,result)
      if (previews.size>6) previews.delete(previews.keys().next().value)
      output.textContent=t('Simulation at 30 Hz. Your run is paused.','Simulação a 30 Hz. Sua passagem está em pausa.')
      load(result)
    } catch(err) {
      output.textContent=t('Could not simulate this route.','Não foi possível simular a rota.')
      console.error(err)
    }
  }
  const link=()=>{
    const url=new URL(location.href)
    for (const key of [...Object.keys(practiceOptions),...Object.keys(dimensions),'desk','inspect']) url.searchParams.delete(key)
    url.searchParams.set('practice','letter')
    url.searchParams.set('lang',app.lang)
    for (const [key,value] of params) url.searchParams.set(key,value)
    return url
  }
  const share=button(t('Copy run','Copiar teste'),async()=>{
    const href=link().href
    try {
      await navigator.clipboard.writeText(href)
      output.textContent=t('Link copied','Link copiado')
    } catch {
      const input=el('input')
      input.value=href; input.readOnly=true
      input.setAttribute('aria-label',t('Run link','Link do teste'))
      output.replaceChildren(input);input.select()
    }
  },'quiet',{id:'copy-route'})
  const play=button(t('Play these settings','Jogar com ajustes'),()=>{
    const url=link()
    dialog.close()
    app.replay(url)
  },'primary',{id:'play-route',glyph:'arrow'})
  const getData=button(t('Export','Exportar'),()=>{
    const {action:e,frames,events,config,clipped,policy}=replay
    download('courier-'+config.to+'-'+config.round+'.json',{
      version:1, seconds:true, district:c.data.source, config:practiceSettings(new URLSearchParams(config)),
      rules:e.rules, path:e.path, challenge:e.challenge, outcome:e.outcome, clipped, policy:policy||'player',events,frames
    })
  },'quiet',{id:'route-data',glyph:'file'})
  const actions=block('row',share,getData)
  const resume=button(t('Resume','Continuar'),()=>dialog.close(),'quiet',{hint:'F4',id:'back-route'})
  const board=block('field-board',
    block('row spread',line('field-badge',icon('eye'),t('Sight lines','Campo de visão')),stat),
    view,frame,gauges,block('row spread',titleLine,button(t('Your run','Sua passagem'),()=>{
      run++;output.textContent='';load(actual)
    },'quiet',{id:'own-route'})),log,
    block('field-sim',pilot,button(t('Simulate','Simular'),predict,'secondary',{id:'test-run'})), output)
  const form=block('field-controls',label(t('Set the scene','Preparar a cena')),settings,
    block('row spread',label(t('Lookouts','Vigias')),reset),tuning,play,actions)
  dialog.append(block('field-top',heading,resume),block('field-layout',board,form))
  dialog.addEventListener('close',()=>{
    run++
    dialog.remove()
    app.controls.clear()
    if (app.screen==='play') app.canvas.focus({preventScroll:true})
    app.timeLast=performance.now()
  },{once:true})
  dialog.addEventListener('keydown',ev=>{
    if (ev.code!=='F4' || ev.altKey || ev.ctrlKey || ev.metaKey) return
    ev.preventDefault()
    ev.stopPropagation()
    if (!ev.repeat) dialog.close()
  })
  document.body.append(dialog)
  dialog.showModal()
  load(actual)
}

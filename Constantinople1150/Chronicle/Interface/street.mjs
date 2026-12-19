import { Stage } from '../Engine/stage.mjs'
import { bearing, clamp, distance, offset } from '../Engine/ground.mjs'
import { HZ, catalog } from '../Systems/index.mjs'
import { readWeather, weatherQuery, weatherProfile, fronts } from '../Engine/weather.mjs'
import { Exercise, keys, settings, takes } from '../Tools/exercise.mjs'
import { readAction } from './exchange.mjs'
import { anchor, block, button, el, icon, line, range, select } from './elements.mjs'

const $=id=>document.getElementById(id)
const query=new URLSearchParams(location.search)
const config=settings(query)
let weather=readWeather(query)
const shots=['street','eyes','close','high','bowl']
const choice=(key,list)=>list.includes(query.get(key))?query.get(key):list[0]
const clock=n=>n.toFixed(2).replace('.',t('.',','))
const set=(node,value)=>{ if(node.textContent!==value) node.textContent=value }
let lang=choice('lang',['en','pt']),shot=choice('camera',shots)
const t=(en,pt)=>lang==='pt'?pt:en
let stage,exercise,ready=false,recording=false,playing=false,dirty=false
let stamp=0,playhead=0,time=config.time,speed=1,mask=0,buffer=0,toast
let taps=0
const values={}
const phrases={
  street:['Street','Rua'],eyes:['First person','1ª pessoa'],close:['Contact','Contato'],high:['Overhead','Do alto'],
  bowl:['Bowl','Tigela'],
  rush:['Protect Leon','Proteja Leão'],chase:['Catch the runner','Alcance a mensageira'],
  cover:['Cover both lanes','Bloquear os dois lados'],turn:['Time a deflection','Desviar na hora certa'],
  late:['Hold one position','Ficar parado em guarda'],still:['Leave guard down','Baixar a guarda'],
  aside:['Step aside','Sair da frente'],help:['Sprint and steer','Correr com assistência'],
  call:['Call out early','Chamar de longe'],straight:['Run straight','Correr em frente'],walk:['Walk','Andar'],
  wait:['Wait here','Esperar'],own:['Your take','Sua tentativa'],
  day:['Day','Dia'],dawn:['Dawn','Amanhecer'],dusk:['Dusk','Entardecer'],night:['Night','Noite'],
  clear:['Clear','Céu limpo'],overcast:['Overcast','Nublado'],rain:['Rain','Chuva'],
  after:['After rain','Após a chuva'],downpour:['Downpour','Temporal'],passing:['Passing shower','Pancada de chuva'],
  trial:['One sample','Uma amostra'],six:['Six grips','Seis alças'],pair:['Two pay slips','Dois pagamentos'],
  circle:['The shared order','Encomenda dividida'],water:['Water carried','Água entregue'],
  blocked:['Blocked','Defesa'],turned:['Turned aside','Golpe desviado'],broken:['Guard broken','Guarda rompida'],
  held:['Leon protected','Leão protegido'],caught:['Runner reached','Mensageira alcançada'],
  lost:['Out of sight','Fora de vista'],warning:['Watch his shoulders','Atenção aos ombros'],
  recover:['Second approach','Nova investida'],start:['Your first step','Seu primeiro passo'],
  run:['The runner moves','Ela começa a correr'],stagger:['The guard reels','O guarda cambaleia'],
  ready:['Ready','Em posição'],shove:['Arms extend','Braços estendidos'],halt:['Stop','Parada'],
  stand_down:['The guard relents','O guarda desiste']
}
const words=id=>phrases[id]?t(...phrases[id]):catalog.builds[id]?.name?.[lang]??id
const format=n=>clock(n)+' s'
const rush=()=>config.act==='rush'
const options=ids=>Object.fromEntries(ids.map(id=>[id,words(id)]))
function notice(text){
  clearTimeout(toast)
  $('toast').textContent=text
  toast=setTimeout(()=>$('toast').textContent='',3200)
}

class StageStudy extends Stage {
  frame(c,dt,state){
    const previous=c.view.first
    c.view.first=shot==='eyes'
    super.frame(c,dt,state)
    c.view.first=previous
    if(shot==='street'||shot==='eyes') return
    const {player,petros:q,maria:r,leon,axis,attacking}=c.encounter
    if(shot==='bowl'){
      const aim=offset(offset(leon,leon.a,.38),leon.a-Math.PI/2,.315)
      const from=offset(aim,leon.a-Math.PI/2-.28,.58)
      const lift=.51
      this.camera.position.set(from.x,leon.z+1.135+lift,from.y)
      this.face(bearing(from,aim),Math.atan2(-lift,distance(from,aim)),clamp(37/this.camera.aspect,34,72))
      this.first=false
      return
    }
    const high=shot==='high'
    const hitLeon = rush() && c.encounter.target===leon &&
      (c.encounter.struck===leon || c.encounter.phase==='shove')
    const p=hitLeon && !high ? leon : player
    const other=rush()?q:r
    const center={x:(p.x+other.x)/2,y:(p.y+other.y)/2}
    const separation=distance(p,other)
    const narrow=clamp(1.12-this.camera.aspect,0,.72)
    if(high){
      const from=offset(center,axis+Math.PI,2.3)
      const h=clamp(6+separation*.58+narrow*4,6,11.8)
      this.camera.position.set(from.x,p.z+h,from.y)
      this.face(axis,Math.atan2(1-h,2.3),54)
    } else {
      const a=rush()?attacking:bearing(p,r)
      const arm=(1.12+separation*(.62+narrow))*Math.max(1,1.04/this.camera.aspect)
      const side=hitLeon && c.encounter.arc>0 ? -1 : 1
      const pos=offset(center,a+side*(Math.PI/2+.14),arm)
      const ray=c.ground.trace(center,pos)
      const from=offset(center,a+side*(Math.PI/2+.14),Math.max(arm*ray,.71))
      this.camera.position.set(from.x,p.z+1.44,from.y)
      this.face(bearing(from,center),Math.atan2(-.13,distance(from,center)),44)
    }
    this.first=false
  }
}

function url(){
  const {act,take,build,hour,favor,parryWindow,reaction,lead,stamina}=config
  const params={lang,act,favor,build,take,hour,profile:stage.profile,camera:shot,window:parryWindow,
    reaction,lead,stamina,t:time.toFixed(2)}
  if(take==='own') {
    if(!exercise.saved) return null
    params.keys=exercise.saved
  }
  const link=new URL(location.pathname,location.href)
  const result=new URLSearchParams(params)
  for(const [id,value] of weatherQuery(weather)) result.set(id,value)
  if(query.has('portrait') || query.has('complexion')) stage.portraits.record(result)
  link.search=result
  return link
}

async function share(){
  const link=url()
  if(!link) return notice(t('Too many inputs for a link. Record a shorter take.','Comandos demais. Grave uma tentativa menor.'))
  try {
    await navigator.clipboard.writeText(link.href)
    notice(t('Take and camera copied. Open with the same local build.','Ensaio e câmera copiados. Abra na mesma versão local.'))
  }catch{
    history.replaceState(null,'',link)
    notice(t('Copy the address in the browser.','Copie o endereço no navegador.'))
  }
}

function heading(){
  document.documentElement.lang=lang==='pt'?'pt-BR':'en'
  const title=t('Street rehearsal','Ensaio de rua')
  document.title=title+' · Constantinople 1150'
  const path=rush()?'step':'step.held.chase'
  const home=anchor(t('Story desk','Roteiro'),'/Story/table-lab.html?'+new URLSearchParams({lang,favor:config.favor,path}),'back','back')
  home.title=t('Return to the story desk','Voltar ao roteiro')
  const copy=button(t('Copy take','Copiar cena'),share,'gold',{id:'share',glyph:'file'})
  copy.title=copy.textContent
  $('top').replaceChildren(home,el('h1','',title),
    button(t('PT','EN'),()=>{lang=t('pt','en');repaint()},'lang',{id:'language'}),copy)
  $('frame').setAttribute('aria-label',words(config.act))
}

function toolbar(){
  const play=button(playing?t('Pause','Pausar'):t('Play','Reproduzir'),toggle,'play gold',{id:'play'})
  const sign=icon('arrow',17)
  sign.firstChild.setAttribute('d',playing?'M5 4h5v16H5zM14 4h5v16h-5z':'M6 3v18l14-9Z')
  play.prepend(sign)
  play.title=play.textContent
  const rate=el('select')
  for(const n of [.25,.5,1,1.5]) rate.append(new Option(n+'×',n,false,n===speed))
  rate.setAttribute('aria-label',t('Playback speed','Velocidade'))
  rate.onchange=()=>{speed=+rate.value}
  const prev=button('−',()=>step(-1),'',{id:'back',tip:t('Step back 10 ms','Voltar 10 ms')})
  const next=button('+',()=>step(1),'',{id:'next',tip:t('Step ahead 10 ms','Avançar 10 ms')})
  const out=el('output')
  out.id='timer'
  $('transport').replaceChildren(play,prev,next,rate,out,
    button(t('First contact','Primeiro contato'),()=>seek(contactTime()),'original',{id:'contact',glyph:'pin'}))
  $('time').setAttribute('aria-label',t('Time in seconds','Tempo em segundos'))
  $('time').max=exercise.duration
  $('keys').replaceChildren(block('legend',line('feet',t('Distance','Distância')),
    line('pulse',rush()?t('Deflect','Desvio'):t('Call','Chamar')),
    line('arrival',t('Contact','Contato'))),line('',t('← →  10 ms  ·  Space  Play','← →  10 ms  ·  Espaço  Tocar')))
  const available=shots.filter(id=>id!=='bowl' || rush() && stage.cast.library.loaded.has('coin_bowl'))
  if(!available.includes(shot)) shot='street'
  $('camera').replaceChildren(...available.map(id=>{
    const b=button(words(id),()=>{shot=id;toolbar();dirty=true},'',{id:'camera-'+id})
    b.setAttribute('aria-pressed',String(id===shot))
    return b
  }))
}

function contactTime(){
  return (exercise.marks.find(m=>m.result)?.index??0)/HZ
}

function choose(name,key,list){
  const field=select(name,config[key],options(list),value=>{
    config[key]=value
    if (key==='act') {
      config.take=takes[config.act][0]
      config.recorded=null
    } else if (key==='take' && value!=='own') config.recorded=null
    if (key==='hour') stage.lighting.setHour(value)
    rebuild(key!=='hour')
  })
  field.lastChild.dataset.field=key
  return field
}

function dial(name,key,min,max,by,display=format){
  const row=range(name,config[key],min,max,by,()=>{},display)
  const r=row.querySelector('input')
  r.dataset.field=key
  r.addEventListener('change',()=>{config[key]=r.valueAsNumber; rebuild(true)})
  return row
}

function panel(){
  const weatherMenu=select(t('Weather','Clima'),weather.name,options([...Object.keys(fronts),'passing']),async name=>{
    weatherMenu.lastChild.disabled=true
    const next=weatherProfile(name,name==='passing'?{phase:62}:{})
    if(await stage.rain.set(next)) weather=next
    else notice(t('Rebuild the shelter survey.','Atualize o mapa de abrigos.'))
    weatherMenu.lastChild.value=weather.name
    weatherMenu.lastChild.disabled=recording
    dirty=true
  })
  weatherMenu.lastChild.dataset.field='weather'
  const preset=el('section','',
    el('h2','',words(config.act)),choose(t('Action','Ação'),'act',Object.keys(takes)),
    choose(t('Take','Cena'),'take',config.recorded?['own',...takes[config.act]]:takes[config.act]),
    choose(t('Build','Ofício'),'build',Object.keys(catalog.builds)),
    choose(t('Bargain','Acordo'),'favor',['pair','circle','trial','six','water']),
    choose(t('Light','Luz'),'hour',['day','dawn','dusk','night']),weatherMenu,
    button(t('Try it yourself','Tentar agora'),begin,'practice gold',{id:'try',glyph:'compass'}))
  const controls=rush()?t('A / D to step. Hold X to block or press just before the shove.','A / D para mover. Segure X para defender ou aperte pouco antes do empurrão.') :
    t('Shift + W to sprint. Steer with ← → or hold F. Call with E.','Shift + W para correr. Vire com ← → ou segure F. Chame com E.')
  preset.append(el('p','help',controls))
  const telemetry=el('section','',el('p','eyebrow',t('Measurement','Medição')))
  const map=block('values')
  for(const [key,label] of [['distance',t('Separation','Distância')],['energy',t('Stamina','Fôlego')],
      ['motion',t('Action','Movimento')],['timing',rush()?t('Before contact','Até o contato'):t('To the alley','Até a viela')]]){
    values[key]=el('strong')
    map.append(block('report',line('',label),values[key]))
  }
  telemetry.append(map)
  const events=block('events')
  for(const m of exercise.marks){
    if(!m.result && !['warning','recover','start','run','stagger'].includes(m.phase)) continue
    const label=m.target==='leon'?t('Leon is struck','Leão é atingido'):words(m.result??m.phase)
    events.append(button([el('em','',format(m.index/HZ)),label],()=>seek(m.index/HZ),'',{id:'event-'+m.index}))
  }
  telemetry.append(events)
  const restore=button(t('Reset','Restaurar'),()=>{
    Object.assign(config,{parryWindow:.16,stamina:100,reaction:.17,lead:.08})
    rebuild(true)
  },'',{id:'reset'})
  const tune=el('section','',el('p','eyebrow',t('Timing','Tempos'),restore),
    dial(t('Starting stamina','Fôlego inicial'),'stamina',0,100,1,n=>n+'%'))
  if(rush()) tune.append(dial(t('Base parry window','Janela de desvio'),'parryWindow',.06,.35,.01))
  if(config.take==='turn') tune.append(dial(t('Press before impact','Antecedência da defesa'),'lead',.01,.3,.01))
  if(['cover','help','call','walk','straight'].includes(config.take))
    tune.append(dial(rush()?t('Step delay','Atraso do passo'):t('Start after the cut','Iniciar após o corte'),'reaction',0,1.6,.01))
  tune.append(el('p','help',t('Only this study changes. Copy a link to compare the inputs and this frame.','Só muda este ensaio. Copie o link para comparar os comandos e este quadro.')))
  $('script').replaceChildren(preset,telemetry,tune,el('p','private',t('Practice leaves all three saves untouched.','O treino preserva os três jogos salvos.')))
}

function graph(){
  const svg=$('reading'), dial=$('dial'), frames=exercise.frames
  svg.replaceChildren()
  dial.replaceChildren()
  const n=frames.length-1
  const x=i=>1000*i/n
  const max=Math.max(...frames.map(f=>f.gap),1)
  const y=f=>78-44*f.gap/max
  function node(tag,attrs){
    const p=document.createElementNS('http://www.w3.org/2000/svg',tag)
    for(const [k,v] of Object.entries(attrs)) p.setAttribute(k,v)
    svg.append(p)
  }
  const every=svg.clientWidth<450?2:1
  for(let i=0;i<=n;i+=every*HZ){
    node('path',{d:'M'+x(i)+' 21V82',stroke:'#344847','stroke-width':1})
    const label=line('',String(i/HZ)+'s')
    label.style.left=x(i)*.1+'%'
    dial.append(label)
  }
  let open=null
  for(let i=0;i<=n;i++){
    const v=frames[i].v
    const cue=rush()?v.pulse:v.near && !frames[i].state.pending
    if(cue && open===null) open=i
    if(open!==null && (!cue || i===n)){
      node('rect',{x:x(open),width:x(i-open),y:21,height:61,fill:'#74c9b79e'})
      open=null
    }
  }
  const path=frames.map((f,i)=>(i?'L':'M')+x(i).toFixed(2)+' '+y(f).toFixed(2)).join(' ')
  node('path',{d:path+' L1000 82H0Z',fill:'#8ab48820'})
  node('path',{d:path,stroke:'#c5d3ab',fill:'none','stroke-width':'1.9','vector-effect':'non-scaling-stroke'})
  for(const m of exercise.marks) if(m.result){
    node('path',{d:'M'+x(m.index)+' 21V82',stroke:'#edbb77','stroke-width':'2.2','vector-effect':'non-scaling-stroke'})
    node('circle',{cx:x(m.index),cy:y(frames[m.index]),r:5,fill:'#ecb774'})
  }
}

function repaint(){
  heading()
  panel()
  toolbar()
  graph()
  dirty=true
}

function render(){
  const frame=recording?exercise.frames.at(-1):exercise.seek(time)
  const {c,e,duration}=exercise
  stage.bob=frame.bob
  stage.rain.clock.elapsed=weather.phase+c.time
  stage.reach=stage.options.distance
  stage.paint(c,0,{samples:frame.samples,playing:true,lang})
  const v=frame.v
  const state=readAction(e,t,Boolean(mask&64),false)
  set($('cue'),state.message)
  set($('prompt'),state.hint)
  set($('readout'),recording?t('Recording','Gravando'):words(exercise.finished))
  set(values.distance,clock(frame.gap)+' m')
  set(values.energy,Math.ceil(frame.stamina)+' / '+c.stats.maxStamina)
  set(values.motion,v.phase==='rush'?t('Running','Correndo'):words(v.phase))
  set(values.timing,rush()?v.remaining==null?'—':format(Math.max(0,v.remaining)):clock(Math.max(0,v.remaining))+' m')
  set($('timer'),format(time)+(recording?'':' / '+format(duration)))
  $('time').value=time
  $('cursor').style.left=100*time/(recording?16:duration)+'%'
  dirty=false
}

function rebuild(focus=false){
  if(recording)return
  playing=false
  exercise=new Exercise(stage.world,config,stage.cast.library.assets).complete()
  time=focus?contactTime():clamp(time,0,exercise.duration)
  repaint()
  stage.frame(exercise.c,0)
  render()
}
function seek(seconds){
  if(recording)return
  if(playing){playing=false;toolbar()}
  time=clamp(Math.round(seconds*HZ)/HZ,0,exercise.duration)
  dirty=true
}
function step(by){seek(time+by/HZ)}
function toggle(){
  if(recording)return
  if(time>=exercise.duration)time=0
  playhead=time
  playing=!playing
  stamp=performance.now()
  toolbar()
  dirty=true
}

function press(code,down){
  const i=keys.indexOf(code==='ShiftRight'?'ShiftLeft':code)
  if(i<0)return
  // A tap can begin and end between two animation frames on a busy street.
  if(down) taps|=1<<i
  mask=down?mask|(1<<i):mask&~(1<<i)
  for(const b of $('controls').children){
    const bits=Number(b.dataset.keys)
    b.classList.toggle('pressed',!!bits && (mask&bits)===bits)
  }
}

function liveKeys(){
  const actions=rush()?[['A',2],['D',4],[t('Guard','Defesa'),1]] :
    [['←',256],['→',512],[t('Sprint','Correr'),40],[t('Aim','Mirar'),64],[t('Call','Chamar'),128]]
  $('controls').replaceChildren(...actions.map(([name,code])=>{
    const b=button(name,null,'')
    b.dataset.keys=code
    const set=down=>keys.forEach((key,i)=>{if (code&1<<i)press(key,down)})
    b.onpointerdown=event=>{b.setPointerCapture(event.pointerId);set(true)}
    b.onlostpointercapture=()=>set(false)
    return b
  }))
}
function practice(active){
  recording=active
  taps=mask=0
  $('controls').hidden=!active
  $('camera').hidden=active
  $('picture').classList.toggle('trying',active)
  for(const node of document.querySelectorAll('button, select, input'))
    if (!node.closest('#controls') && node.dataset.action!=='try') node.disabled=active
  const tryButton=document.querySelector('[data-action=try]')
  set(tryButton.querySelector('span'),active?t('Cancel','Cancelar'):t('Try it yourself','Tentar agora'))
  $('score').style.visibility=active?'hidden':'visible'
  if (active) {
    $('frame').focus({preventScroll:true})
    $('picture').scrollIntoView({block:'nearest'})
  }
}
function begin(){
  if(recording) return cancel()
  playing=false
  time=buffer=0
  liveKeys()
  exercise=new Exercise(stage.world,{...config,recorded:null},stage.cast.library.assets)
  practice(true)
  stamp=performance.now()
  render()
}
function cancel(){
  practice(false)
  time=0
  rebuild()
}
function finish(){
  practice(false)
  config.take='own'
  config.recorded=exercise.input
  time=contactTime()
  repaint()
  notice(t('Your take is ready. Scrub or replay.','Cena gravada. Reveja ou avance quadro a quadro.'))
}
function tick(now){
  const dt=clamp((now-stamp)/1000,0,.14)
  stamp=now
  if(!document.hidden && ready){
    if(recording){
      buffer+=dt*HZ
      while(buffer>=1 && !exercise.done){
        exercise.record(mask|taps)
        taps=0
        buffer--
      }
      time=exercise.duration
      if(exercise.done)finish()
      dirty=true
    }else if(playing){
      playhead+=dt*speed
      time=clamp(Math.round(playhead*HZ)/HZ,0,exercise.duration)
      if(time>=exercise.duration){playing=false;toolbar()}
      dirty=true
    }
    if(dirty || stage.district.stats.loading || stage.crowd?.stats.loading)render()
  }
  requestAnimationFrame(tick)
}

function keydown(event){
  if(!ready || event.metaKey || event.altKey || event.ctrlKey)return
  if(recording){
    event.preventDefault()
    if (event.code==='Escape') return cancel()
    press(event.code,true)
    return
  }
  if(event.target.matches('input,select'))return
  if(event.code==='ArrowLeft')step(-1)
  else if(event.code==='ArrowRight')step(1)
  else if(event.code==='Space' && !event.target.closest('button,a')) toggle()
  else if(event.code==='KeyR' && !event.repeat) begin()
  else return
  event.preventDefault()
}

async function boot(){
  set($('status'),t('Preparing the exchange…','Preparando o mercado…'))
  stage=new StageStudy($('frame'),{profile:query.get('profile')||'high'})
  const progress=n=>$('loading').querySelector('progress').value=n
  await stage.load(null,progress)
  if(!await stage.cast.exchange())throw Error('Prepare the exchange performers')
  if(!await stage.rain.set(weather)) weather=weatherProfile('clear')
  stage.portraits.read(query)
  exercise=new Exercise(stage.world,config,stage.cast.library.assets).complete()
  time=clamp(time,0,exercise.duration)
  exercise.seek(time)
  await stage.enter(exercise.c,progress)
  repaint()
  render()
  $('loading').hidden=true
  $('time').oninput=e=>seek(e.target.valueAsNumber)
  window.addEventListener('keydown',keydown)
  window.addEventListener('keyup',e=>{if(recording)press(e.code,false)})
  window.addEventListener('blur',()=>{
    if(recording)cancel()
    if(playing)toggle()
  })
  new ResizeObserver(()=>{
    if(ready){stage.resize();if(!recording)graph();dirty=true}
  }).observe($('picture'))
  ready=true
  document.body.dataset.ready='true'
  if(query.has('inspect')) window.streetStudy={
    stage,config,seek,get recording(){return recording},get playing(){return playing},
    get exercise(){return exercise},get time(){return time},url
  }
  requestAnimationFrame(tick)
}
boot().catch(error=>{
  $('loading').hidden=false
  set($('status'),t('Run Develop.cmd PrepareRPG to load the district and cast.',
    'Execute Develop.cmd PrepareRPG para carregar o bairro e o elenco.'))
  console.error(error)
})

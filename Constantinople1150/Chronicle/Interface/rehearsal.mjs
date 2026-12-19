import * as THREE from 'three'
import { Stage } from '../Engine/stage.mjs'
import { Campaign } from '../Engine/campaign.mjs'
import { clamp } from '../Engine/ground.mjs'
import { directionDefaults, directionRanges, readDirection, readPart, writePart } from '../Engine/delivery.mjs'
import { witnesses, performance as witness } from '../Engine/witnesses.mjs'
import { storyData } from '../Story/index.mjs'
import { anchor, block, button, el, icon, label, line, range, select } from './elements.mjs'

const get = id => document.getElementById(id)
const query = new URLSearchParams(location.search)
const choose = (id, values, fallback) => values.includes(query.get(id)) ? query.get(id) : fallback
const dialogues = { ...storyData.nodes }, people = { ...storyData.speakers }
const entries = Object.entries(dialogues)
const nodes = Object.keys(storyData.nodes)
let node = choose('node', nodes, 'oven'), lang = choose('lang', ['en','pt'], 'en')
let hour = choose('hour', ['dawn','day','dusk','night'], 'dawn')
let camera = choose('camera',['portrait','hands','street','mouth'],'portrait')
let settings = readDirection(query), raw = query.get('raw') === '1'
let seconds = query.has('t') && Number.isFinite(Number(query.get('t'))) ? Number(query.get('t')) : 2.07
let stage, game, actor, part, state, duration, warmed, ready = false, playing = false, rate = 1
let last = 0, dirty = false, revision = 0, messageTimer, telling
const t = (en, pt) => lang === 'pt' ? pt : en
const names = {
  tempo:['Speaking pace','Ritmo da fala'], contact:['Eye contact','Contato visual'],
  attention:['Attention to object','Atenção ao objeto'], emphasis:['Emphasis','Ênfase']
}
const clock = time => time.toFixed(2).replace('.', t('.',','))
const point = new THREE.Vector3(), focus = new THREE.Vector3()
const headFrame = new THREE.Quaternion()
const speakerName = () => people[dialogues[node].speaker]
const playGlyph = () => {
  const svg = icon('arrow', 18)
  svg.firstChild.setAttribute('d','M7 4v16l13-8Z')
  svg.style.fill='currentColor'
  return svg
}

function shared(gameOnly = false) {
  const url = new URL(gameOnly ? '/' : '/Tools/rehearsal.html',location.href)
  const params = { lang, profile:stage.profile, ...settings }
  if (!gameOnly && node === 'table') Object.assign(params, telling)
  if (!gameOnly) Object.assign(params, { node, hour, camera, t:seconds.toFixed(3), raw: raw ? 1 : 0 })
  url.search = new URLSearchParams(params)
  return url
}

function notify(text) {
  clearTimeout(messageTimer)
  get('toast').textContent = text
  messageTimer = setTimeout(() => { get('toast').textContent = '' }, 2600)
}

async function share() {
  pause()
  const url = shared()
  history.replaceState(null,'',url)
  try {
    await navigator.clipboard.writeText(url.href)
    notify(t('Take link copied','Link do ensaio copiado'))
  } catch {
    notify(t('Copy this page address','Copie o endereço da página'))
  }
}

// A single linked beat joins the original script for this rehearsal only.
// Other visits never request the extra cast or the replay module.
async function tableBeat() {
  const { readLink, writeLink, speakerCards } = await import('../Story/table-rehearse.mjs')
  const desk = readLink(query)
  telling = Object.fromEntries(writeLink(desk))
  delete telling.lang
  const row = desk.run.line
  if (!row || desk.repaired) {
    get('status').textContent = t('Open a speaking part from the story desk.', 'Abra uma fala pela mesa de roteiro.')
  } else {
    if (row.speaker !== 'leon') await stage.cast.exchange?.()
    else if (stage.cast.library.assets.coin_bowl)
      await stage.cast.library.preload(['coin_bowl','purse_light'])
    if (game.sites[row.speaker] && stage.cast.actors[row.speaker]) {
      dialogues.table = row.speaker==='leon' && stage.cast.library.loaded.has('coin_bowl') &&
        !row.node.startsWith('table.done') ? {...row,prop:'coin_bowl'} : row
      people[row.speaker] = speakerCards[row.speaker]
      entries.push(['table', row])
      node = 'table'
      return true
    }
    get('status').textContent = t('This cast is missing. Run Develop.cmd PrepareRPG.',
      'Falta o elenco desta cena. Rode Develop.cmd PrepareRPG.')
  }
  get('loading').querySelector('progress').hidden = true
  get('loading').querySelector('a').replaceWith(tellingLink())
  return false
}

function tellingLink() {
  const params = new URLSearchParams({ ...telling, lang })
  const text = telling ? t('Return to the decision','Voltar à decisão') : t('The Overturned Table','A banca virada')
  const link = anchor(text, '/Story/table-lab.html?' + params, 'news', 'telling')
  link.id = 'telling'
  return link
}

function buildPart() {
  const row = { node, ...dialogues[node] }
  const site = game.sites[row.speaker]
  actor = stage.cast.actors[witnesses[site.id]?.id || site.id]
  if (!actor) throw Error('Missing speaker ' + site.id)
  state = { speaker:site, conversation:row, lang, take:seconds, direction:settings, raw }
  part = writePart(actor.id,witness(row),lang,settings)
  duration = Math.ceil((part.end + 2.55) * 10) / 10
  get('time').max = duration
  game.hour = hour
  game.placeVisitor(site)
  stage.cameraBase = game.player.z
}

function drawScore() {
  const svg = get('reading')
  svg.replaceChildren()
  get('dial').replaceChildren()
  function shape(tag, attrs) {
    const element = document.createElementNS('http://www.w3.org/2000/svg', tag)
    for(const [k,v] of Object.entries(attrs)) element.setAttribute(k,v)
    svg.append(element)
  }
  const x = s => (s * 1000 / duration).toFixed(2)
  for(const p of part.phrases) {
    shape('rect',{ x:x(p.start), y:24, width:x(p.end - p.start),height:36,fill:'#1b3638',rx:2 })
  }
  const stride = Math.max(1, Math.ceil(45 * duration / Math.max(1,svg.clientWidth)))
  for(let n=0;n<duration;n++) {
    shape('path',{d:'M'+x(n)+' 19v65',stroke:'#405456','stroke-width':.8})
    if (n % stride === 0 && n + .24 < duration) {
      const mark = line('',n+'s')
      mark.style.left=x(n)/10+'%'
      get('dial').append(mark)
    }
  }
  let voice = 'M0 59', look = 'M0 82', lips = 'M0 54'
  for(let i=0;i<=800;i++) {
    const s=i*duration/800, cue=readPart(part,s)
    voice += 'L'+x(s)+' '+(59-33*cue.jaw).toFixed(1)
    lips += 'L'+x(s)+' '+(54-30*cue.rounding).toFixed(1)
    look += 'L'+x(s)+' '+(82-13*cue.look).toFixed(1)
  }
  shape('path',{d:voice+' V59Z',fill:'#efc28c','fill-opacity':.82,stroke:'#f1c88e','stroke-width':1})
  shape('path',{d:lips,fill:'none',stroke:'#371e21','stroke-width':3,'vector-effect':'non-scaling-stroke'})
  shape('path',{d:lips,fill:'none',stroke:'#f29b8d','stroke-width':1.6,'vector-effect':'non-scaling-stroke'})
  shape('path',{d:look+' V82Z',fill:'#89c9b7','fill-opacity':.82,stroke:'#86c7b6','stroke-width':1})
}

function top() {
  const back = anchor(t('Cast workshop','Oficina'), '/workshop.html?lang='+lang, 'back','back')
  const save = button(t('Copy take link','Copiar link'),share,'gold',{glyph:'file',id:'share'})
  const play = anchor(t('Play with settings','Jogar com ajustes'),shared(true),'arrow','play-game')
  for(const a of [back,save,play]) {
    a.title = a.textContent
    a.setAttribute('aria-label',a.title)
  }
  document.documentElement.lang = lang === 'pt' ? 'pt-BR' : 'en'
  const name = t('Dialogue rehearsal','Ensaio de falas')
  document.title = name + ' · Constantinople 1150'
  get('top').replaceChildren(back,el('h1','',name),
    button(t('PT','EN'),() => { lang = t('pt','en'); loadLine() },'lang',{id:'lang'}),play,save)
}

function slate() {
  const who = speakerName()
  get('slate').replaceChildren(block('', el('h2','',who.name[lang]),el('p','',who.place[lang])),
    line('stamp', icon('lens',16), raw ? t('Original clip','Clipe original') : t('Directed','Com direção')))
  get('frame').setAttribute('aria-label', who.name[lang]+' · '+who.place[lang])
  const views = { street:t('Street','Cena'),portrait:t('Portrait','Retrato'),
    mouth:t('Mouth','Boca'),hands:t('Hands','Mãos') }
  const item = witness(state.conversation)?.prop
  const detail = !!item && (['staff','sword','baton'].includes(item) ||
    (node === 'table' && actor.clips[state.conversation.gesture]) ||
    actor.clips['show_' + (item.startsWith('selvedge') ? 'tape' : item)])
  if (!detail && camera === 'hands') camera='portrait'
  get('camera').replaceChildren(...Object.entries(views).map(([id,name])=>{
    const b = button(name,()=>{ camera=id; slate(); dirty=true },'',{id})
    b.setAttribute('aria-pressed',camera===id)
    b.disabled = id === 'hands' && !detail
    return b
  }))
}

function phrases() {
  const lines = part.phrases.flatMap((p,i) => {
    const b = el('button','',p.text)
    b.dataset.beat=i
    b.addEventListener('click',()=>{ pause(); seek((p.start+Math.min(p.end,p.start+.52))*.5) })
    return [b,' ']
  })
  get('phrases').replaceChildren(...lines)
}

async function inspectDistrict() {
  pause()
  try {
    const { openProbe } = await import('./district-probe.mjs')
    await openProbe({stage, lang, active:()=>ready, draw:()=>draw(0)})
  } catch { notify(t('Could not inspect the district.', 'Não foi possível examinar o bairro.')) }
}

function panel() {
  const who = state.speaker.id
  const roles = Object.fromEntries(Object.entries(people).map(([id,s]) => [id,s.name[lang]]))
  const lines = Object.fromEntries(entries.filter(([,s])=>s.speaker===who)
    .map(([id,s])=>[id,s.text[lang].split(/[?!.]/)[0].slice(0,48)]))
  const pick = (id,...args)=>{
    const row = select(...args)
    row.querySelector('select').id=id
    return row
  }
  const hours = { dawn:t('Dawn','Amanhecer'),day:t('Day','Dia'),dusk:t('Dusk','Entardecer'),night:t('Night','Noite') }
  const book = el('section','',
    pick('role',t('Speaker','Pessoa'),who,roles,value=>{
      node=entries.find(([,s])=>s.speaker===value)[0]
      seconds=2.02
      loadLine()
    }),
    pick('node',t('Line','Fala'),node,lines,value=>{node=value; seconds=value==='rope'?3:2.02; loadLine()}),
    pick('hour',t('Light','Luz'),hour,hours,value=>{hour=value; loadLine()}),
    block('row',tellingLink(),button(t('District','Bairro'),inspectDistrict,'telling',
      {id:'probe',glyph:'compass',tip:t('Inspect district · G','Examinar bairro · G')})))
  const script = el('section','',block('row',label(t('Phrasing','Fraseado')),
    button(t('From the start','Do início'),()=>{ pause(); seek(0) },'',{id:'start'})),
    el('p'))
  script.lastChild.id='phrases'
  const knobs = el('section','',
    block('row',label(t('Direction','Direção')),
      button(t('Reset','Restaurar'),()=>{ settings={...directionDefaults}; raw=false; loadLine() },'',{id:'reset'})),
    ...Object.entries(names).map(([key,pair])=>{
      const row=range(t(...pair),settings[key],...directionRanges[key],.01,value=>{
        pause()
        raw=false
        settings={...settings,[key]:value}
        state.raw=false
        state.direction=settings
        part=writePart(actor.id,witness(state.conversation),lang,settings)
        duration=Math.ceil((part.end+2.55)*10)/10
        get('time').max=duration
        phrases()
        drawScore()
        slate()
        seek(seconds)
        get('top').querySelector('.play-game').href=shared(true)
      }, n=>Math.round(n*100)+'%')
      row.querySelector('input').id=key
      return row
    }),
    el('p','help',t('Select a phrase to see its delivery. The marks estimate spoken rhythm from the text. No voice is recorded.',
      'Escolha uma frase para ensaiar. As marcas estimam o ritmo pelo texto. Não há voz gravada.')))
  get('script').replaceChildren(book,script,knobs)
  phrases()
}

function transport() {
  const b = (text,fn,id,glyph,cls) => {
    const control = button(text,fn,cls,{glyph,id})
    control.setAttribute('aria-label',text)
    control.title=text
    return control
  }
  const toggle = b(t('Original','Original'),()=>{ raw=!raw;state.raw=raw;slate(); seek(seconds) },'original','eye','original')
  const previous = b(t('Previous frame','Quadro anterior'),()=>step(-1),'before','back')
  const next = b(t('Next frame','Próximo quadro'),()=>step(1),'after','arrow')
  previous.lastChild.remove()
  next.lastChild.remove()
  const speed=el('select')
  speed.id='rate'
  speed.setAttribute('aria-label',t('Playback speed','Velocidade'))
  for(const n of [.25,.5,1,1.5]) speed.append(new Option(n+'×',n,false,n===rate))
  speed.onchange=()=>{rate=Number(speed.value)}
  const readout=el('output')
  readout.id='clock'
  get('transport').replaceChildren(b(t('Play','Iniciar'),run,'play','arrow','gold play'),previous,next,readout,speed,toggle)
  get('time').setAttribute('aria-label',t('Reading time','Tempo da fala'))
  get('keys').replaceChildren(block('legend',line('',t('Jaw','Queixo')),line('lips',t('Round lips','Lábios em O')),
    line('evidence',t('Look at object','Olhar o objeto'))),
    line('tips',t('Space to play   ·   ← →   Step   ·   B   Compare','Espaço para iniciar   ·   ← →   Avançar   ·   B   Comparar')))
  playback()
}

function playback() {
  const control=document.querySelector('[data-action=play]')
  if (!control) return
  const note=playing?t('Pause','Pausar'):t('Play','Iniciar')
  control.title=note
  control.setAttribute('aria-label',note)
  control.firstChild.replaceWith(playing?icon('pause'):playGlyph())
  control.lastChild.textContent=note
}

function seek(value) {
  seconds=clamp(value,0,duration)
  get('time').value=seconds
  get('time').setAttribute('aria-valuetext',clock(seconds)+' s')
  get('cursor').style.left=seconds*100/duration+'%'
  get('clock').replaceChildren(el('b','',clock(seconds)), ' / '+clock(duration)+' s')
  const index=readPart(part,seconds).index
  for (const b of get('phrases').children) b.classList.toggle('current',+b.dataset.beat===index)
  document.querySelector('[data-action=original]').setAttribute('aria-pressed',raw)
  dirty=true
}

function pause() {
  if (playing) { playing=false; playback() }
}
function run() {
  if (!ready) return
  if (playing) return pause()
  if(seconds>=duration) seek(0)
  last=performance.now()
  playing=true
  playback()
}
function step(sign) {
  pause()
  seek((Math.round(seconds*30)+sign)/30)
}

function draw(dt) {
  const cam=stage.camera
  state.take=seconds
  stage.renderer.info.reset()
  stage.frame(game,0,state)
  stage.cast.update(game,cam,0,state)
  if (node==='rope') stage.frame(game,0,state)
  if(camera!=='street') {
    // Inspect the pose through a new lens only after the actor has looked
    // at the visitor. Zooming in never alters the eye or prop target.
    const hands = camera==='hands' && actor.prop
    const target = hands ? actor.prop : actor.eyes
    target.getWorldPosition(focus)
    if (camera==='mouth') {
      actor.attention.head.getWorldQuaternion(headFrame)
      focus.add(point.set(0,-.069,.015).multiplyScalar(actor.attention.k).applyQuaternion(headFrame))
    } else if (!hands) focus.y-=.045
    const distance=cam.position.distanceTo(focus)
    const field=(hands ? .46 : camera==='mouth' ? .136 : .445)/Math.min(1,cam.aspect*1.21)
    cam.fov=THREE.MathUtils.radToDeg(2*Math.atan(field/(2*distance)))
    cam.lookAt(focus)
    cam.updateProjectionMatrix()
    cam.updateMatrixWorld()
    stage.finish.tune({ focus:Math.max(.1,distance-.012), aperture:1.45 })
  }
  stage.crowd?.update(game,cam,dt,state.speaker)
  stage.lighting.update(cam,dt)
  stage.district.update(cam,dt)
  stage.finish.render(stage.scene,cam)
  dirty=false
}

function tick(now) {
  if(!document.hidden && ready) {
    const dt=playing?clamp((now-last)/1000,0,.1)*rate:0
    if(playing) {
      seek(seconds+dt)
      if(seconds>=duration) pause()
    }
    if(dirty || stage.district.stats.loading || stage.crowd?.stats.loading) draw(dt)
  }
  last=now
  requestAnimationFrame(tick)
}

async function loadLine() {
  pause()
  const seq=++revision
  ready=false
  buildPart()
  panel()
  top()
  slate()
  transport()
  seek(seconds)
  stage.resize()
  drawScore()
  stage.lighting.setHour(hour)
  stage.lighting.adapted=null
  stage.frame(game,0,state)
  const key=state.speaker.id+':'+hour
  if(key!==warmed) {
    get('loading').hidden=false
    await Promise.all([stage.district.warm(stage.camera), stage.crowd?.warm(game,stage.camera)])
    if(seq!==revision) return
    warmed=key
  }
  get('loading').hidden=true
  draw(0)
  ready=true
  document.body.dataset.node=node
  if (query.has('inspect')) window.take = { stage, game, part, actor, state, draw, seek }
}

async function boot(){
  get('status').textContent=t('Preparing the district…','Preparando o bairro…')
  stage=new Stage(get('frame'),{ profile:query.get('profile') || 'high' })
  await stage.load(null,n=>get('loading').querySelector('progress').value=n)
  game=new Campaign(stage.world)
  if(query.get('node') === 'table' && !await tableBeat()) return
  await loadLine()
  get('time').addEventListener('input',e=>{pause(); seek(e.target.valueAsNumber)})
  window.addEventListener('keydown',event=>{
    if(!ready || event.ctrlKey || event.altKey || event.metaKey || event.target.matches('input,select')) return
    if(event.code==='KeyB') document.querySelector('[data-action=original]').click()
    else if(event.code==='KeyG' && !event.repeat && !event.target.matches('textarea') &&
            !event.target.isContentEditable) inspectDistrict()
    else if(event.code==='ArrowLeft') step(-1)
    else if(event.code==='ArrowRight') step(1)
    else if(event.code==='Space' && !event.target.closest('button,a')) run()
    else return
    event.preventDefault()
  })
  new ResizeObserver(()=>{ if(ready) {stage.resize(); drawScore(); dirty=true} }).observe(get('picture'))
  document.addEventListener('visibilitychange',()=>{ if(document.hidden) pause() })
  requestAnimationFrame(tick)
}

boot().catch(error=>{
  get('loading').hidden=false
  get('status').textContent=t('Could not open the rehearsal. Run Develop.cmd PrepareRPG.','Não foi possível abrir o ensaio. Rode Develop.cmd PrepareRPG.')
  console.error(error)
})

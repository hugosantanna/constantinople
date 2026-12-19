import { fronts, passing, period, waterKeys, weatherProfile, weatherQuery } from '../Engine/weather.mjs'
import { anchor, block, button, el, line, range, select, toggle } from './elements.mjs'

const percent = n => Math.round(n * 100) + '%'
const minute = n => Math.floor(n/60) + '∶' + String(Math.floor(n%60)).padStart(2,'0')

// The curve is drawn from the exact same sampler as the storm in the game.
// A single time cursor can therefore find the dry interval after the cloud,
// the first dark patches and the peak of the runoff in either editor.
function plot(t) {
  const ns = 'http://www.w3.org/2000/svg'
  const make = (name, attrs) => {
    const node = document.createElementNS(ns, name)
    for (const [key,value] of Object.entries(attrs)) node.setAttribute(key,value)
    return node
  }
  const svg = make('svg', {viewBox:`0 0 ${period} 46`, preserveAspectRatio:'none', 'aria-hidden':true})
  const points = Array.from({length:period+1},(_,i) => passing(i))
  for (const x of [60,120,180]) svg.append(make('path',{d:`M${x} 0V46`,stroke:'#efdaa73b'}))
  for (const [key,colour] of [['wetness','#dbb375'],['rain','#85d6df']]) {
    const d = points.map((p,i) => `${i},${(44 - 41*p[key]).toFixed(2)}`).join(' ')
    svg.append(make('polygon',{points:`0,46 ${d} ${period},46`,fill:colour+'1f'}))
    svg.append(make('polyline',{points:d,stroke:colour,'stroke-width':1.35,fill:'none'}))
  }
  const trace = make('path',{d:'M0 0V46',stroke:'#f8f3e6','stroke-width':1.5})
  svg.append(trace)
  const names = block('climate-key',line('',t('Rain','Chuva')),line('',t('Wet stone','Pedra molhada')))
  return { node:block('climate-plot',svg,names), trace }
}

function locationFor(stage, profile, lang, studio, hour) {
  const q = weatherQuery(profile)
  if (stage.profile !== 'high') q.set('profile',stage.profile)
  if (lang === 'pt') q.set('lang','pt')
  if (stage.lighting.atmosphere === 'coastal') q.set('atmosphere','coastal')
  if (studio) {
    q.set('hour',hour)
    q.set('group','sky')
  }
  const url = new URL(studio ? '/Tools/grade.html' : '/', location.href)
  url.search = q.toString()
  return url.href
}

export function weatherPanel(stage, t, options) {
  const {rain} = stage, {studio, lang, changed, repaint, seek} = options
  const names = {
    clear:t('Clear','Céu limpo'), overcast:t('Overcast','Encoberto'), rain:t('Steady rain','Chuva constante'),
    downpour:t('Downpour','Temporal'), after:t('After rain','Depois da chuva'),
    passing:t('Passing shower','Chuva passageira'), edited:t('Custom','Personalizado')
  }
  const labels = {
    bank:t('Cloud cover','Nuvens'), rain:t('Rainfall','Chuva'), wetness:t('Wet stone','Pedra molhada'),
    gust:t('Crosswind','Vento lateral'), drop:t('Runoff','Goteiras')
  }
  const update = (p, commit, fade = 0) => {
    const ready = rain.set(p,fade)
    refresh(true)
    if (commit) changed()
    ready.then(ok => {
      if (ok || rain.error) {
        stage.lighting.adapted = null
        refresh(true)
        repaint()
      }
    })
  }
  const preset = select(t('Weather','Clima'),rain.requested.name,names,
    name => update(weatherProfile(name),true,studio || name === 'passing' ? 0 : 1.35))
  const menu = preset.querySelector('select')
  menu.dataset.weather = 'preset'
  for (const option of menu.options) {
    option.disabled = option.value === 'edited' || (!rain.ready && !['clear','overcast'].includes(option.value))
  }
  const controls = {}
  function slider(key, label, max, step, edit, format) {
    const row = range(label,rain.requested[key],0,max,step,edit,format)
    const input = row.querySelector('input'), output = row.querySelector('output')
    input.dataset.weather = key
    input.disabled = !rain.ready && ['phase','rain','wetness','drop'].includes(key)
    input.addEventListener('change',changed)
    controls[key] = n => {
      const value = format(n)
      if (+input.value !== n) input.value = n
      if (output.textContent !== value) output.textContent = value
      input.style.setProperty('--fill',percent(n/max))
      input.setAttribute('aria-valuetext',value)
    }
    return row
  }
  const fields = waterKeys.map(key => slider(key,labels[key],1,.01,value => {
    const p = rain.requested
    // Touching a single parameter keeps the other four at the sampled time.
    update(weatherProfile(p.name === 'passing' ? 'clear' : p.name, {...p,[key]:value}),false)
  },percent))
  const graph = plot(t)
  const phase = slider('phase',t('Storm time','Tempo da chuva'),period,.1,n => {
    seek()
    update(weatherProfile('passing',{phase:n}),false)
  },minute)
  const crossing = block('climate-time',graph.node,phase)
  const pause = !studio && toggle(t('Freeze weather','Congelar o clima'),rain.clock.paused,
    value => { rain.clock.paused = value })
  const note = el('p','climate-note')
  const cover = el('p','climate-note')
  const link = anchor(studio ? t('Play in this weather','Jogar com este clima') : t('Light studio','Estúdio de luz'),
    '/', 'arrow','quiet')
  link.target = '_blank'
  link.rel = 'noopener'
  const play = () => locationFor(stage,rain.requested,lang,false)
  const fallback = el('input','climate-url')
  fallback.type = 'text'
  fallback.readOnly = fallback.hidden = true
  fallback.setAttribute('aria-label',t('Weather link','Link do clima'))
  const share = button(t('Copy weather link','Copiar link do clima'),async () => {
    const href = play()
    try {
      await navigator.clipboard.writeText(href)
      const label = share.querySelector('.action-label')
      label.textContent = t('Link copied','Link copiado')
      setTimeout(() => { label.textContent = t('Copy weather link','Copiar link do clima') },1600)
    } catch {
      fallback.value = href
      fallback.hidden = false
      fallback.select()
    }
  },'quiet',{id:'weather-link'})
  const node = block('climate',preset,crossing,note,fields,pause,cover,block('climate-links',link,share),fallback)
  let lastTime = -1
  function refresh(force = false) {
    if (!force && (!node.isConnected || performance.now()-lastTime < 98)) return
    lastTime = performance.now()
    const p = rain.requested
    const moving = p.name === 'passing'
    const edited = !moving && waterKeys.some(k => p[k] !== fronts[p.name][k])
    menu.value = edited ? 'edited' : p.name
    crossing.hidden = !moving
    if (moving) {
      graph.trace.setAttribute('transform',`translate(${p.phase} 0)`)
      controls.phase(p.phase)
    }
    for (const k of waterKeys) controls[k](p[k])
    if (pause) pause.querySelector('input').checked = rain.clock.paused
    const s = rain.sound
    const wet = p.rain + p.wetness + p.drop > .001
    note.hidden = rain.ready && !rain.error && !rain.pending
    note.textContent = note.hidden ? '' : rain.pending ? t('Loading the roof survey…','Lendo os telhados…') :
      t('Run Develop.cmd PrepareRPG to rebuild the roof survey.','Execute Develop.cmd PrepareRPG para atualizar os telhados.')
    const where = s.shelter > .72 ? t('Under cover','Sob abrigo') :
      s.shelter > .18 ? t('At the eaves','Na beirada') : t('Open street','Ao ar livre')
    cover.hidden = !wet || !Number.isFinite(s.shelter) || !note.hidden
    if (!cover.hidden) cover.textContent = where + ' · ' + percent(s.shelter) + t(' shelter',' de cobertura')
    link.href = locationFor(stage,p,lang,!studio,options.hour())
  }
  refresh(true)
  return { node, refresh }
}

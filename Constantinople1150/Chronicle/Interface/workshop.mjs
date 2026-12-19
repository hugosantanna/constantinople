import { Library } from '../Engine/actors.mjs'
import { complexionMap } from '../Engine/crowd-material.mjs'
import { portraitPanel } from './portrait-panel.mjs'
import { Atelier, availableProps, studioLights } from '../Engine/atelier.mjs'
import { Recipes, swatches, bounds } from '../Engine/dyes.mjs'
import { read, write } from '../Engine/store.mjs'
import { anchor, block, button, copy, download, el, icon, label, line, pickFile, range, select, title, toggle } from './elements.mjs'
import { localize } from './workshop-copy.mjs'

const get = id => document.getElementById(id)
const query = new URLSearchParams(location.search)
const t = (en, pt) => lang === 'pt' ? pt : en
let lang = query.get('lang') === 'pt' ? 'pt' : 'en'
const name = id => localize(id, lang, library)
const options = ids => Object.fromEntries(ids.map(id => [id, name(id)]))
const saveKey = 'chronicle.wardrobe.v1'
const portraits = new Map()
const presets = { anna: 'show_loaf', irene: 'show_tape', leon: 'guard', player: 'walk', player_view: 'attack',
  zoe: 'lower_tablet', stranger: 'show_tape', petros:'warning', changer:'rub_coin', maria:'show_purse' }
const library = new Library()
let desk, books, selected, section, tab, favorite = 'silk', busy = false
let request = 0, timer, showSource = false
const specId = () => desk.hands ? 'player' : desk.id
const current = () => books.data[specId()]
const timing = () => desk.action && (desk.action.frames - 1) / desk.action.seconds
const tick = () => Math.round(desk.time * timing())

function notify(message, delay = 3000) {
  clearTimeout(timer)
  get('message').textContent = message
  if (delay) timer = setTimeout(() => { get('message').textContent = '' }, delay)
}

function top() {
  document.documentElement.lang = lang === 'pt' ? 'pt-BR' : 'en'
  document.title = t('Cast workshop · Constantinople 1150', 'Oficina de personagens · Constantinopla 1150')
  const suffix = '?lang=' + lang
  const logo = el('img', 'seal')
  logo.src = '/Interface/seal.svg'
  logo.alt = ''
  const brand = anchor(t('Cast workshop', 'Oficina de personagens'), '/' + suffix, '', 'brand')
  brand.prepend(logo)
  const pages = [[t('Story', 'História'), '/Story/editor.html', 'journal'],
    [t('Duels', 'Duelos'), '/Systems/lab.html', 'hands'], [t('Light & lens', 'Luz e lente'), '/Tools/grade.html', 'sun']]
  get('top').replaceChildren(brand, el('nav', '', pages.map(([title, href, glyph]) => anchor(title, href + suffix, glyph, 'quiet'))),
    block('row right-group', button(t('PT', 'EN'), () => { lang = t('pt', 'en'); render() }, 'language', { id: 'lang' }),
      anchor(t('Play', 'Jogar'), '/' + suffix, 'arrow', 'primary')))
}

function collection() {
  const persons = section === 'people'
  const switcher = block('switcher', [['people',t('Cast','Elenco')],['props',t('Objects','Objetos')]].map(([key, text]) =>
    button(text, () => { section = key; collection() }, '', { active: key === section, id: key })))
  const entries = el('div', 'entries')
  for (const [id, meta] of Object.entries(library.assets)) {
    if (meta.kind === 'fitting' || persons !== !!meta.clips) continue
    const tag = meta.trade?.[lang] || name(meta.kind)
    const row = button(block('entry-title', line('', name(id)), el('small', '', tag)), () => selectAsset(id), 'entry', {
      active: selected === id, id: 'asset-' + id
    })
    const portrait = portraits.get(id)
    const thumbnail = block('thumbnail', portrait || icon(meta.kind === 'view' ? 'eye' :
      meta.kind === 'weapon' ? 'hands' : meta.kind === 'currency' ? 'coin' : meta.kind === 'food' ? 'loaf' : 'stat', 25))
    row.prepend(thumbnail)
    entries.append(row)
  }
  const contact = anchor(t('Contact sheets', 'Folhas de poses'), '/Characters/review.html?plate=cast', 'eye', 'quiet')
  get('library').replaceChildren(switcher, entries, contact)
  entries.querySelector('.chosen')?.scrollIntoView({ block: 'nearest', inline: 'nearest' })
}

function redrawColour() {
  const spec = showSource ? books.source[specId()] : current()
  if (!spec) return
  desk.dyes.apply(spec)
  desk.dirty = true
}

function clips() {
  const actions = desk.meta.clips
  // Pair dedicated staff takes with their one-handed versions in the same
  // menu. The weapon selector decides which performance is sampled.
  return Object.keys(actions).filter(key => !key.startsWith('staff_') || !actions[key.slice(6)])
}
function plainClip() {
  const clip = desk.clip
  return clip?.startsWith('staff_') && desk.meta.clips[clip.slice(6)] ? clip.slice(6) : clip
}

function perform(clip, wanted, time = 0) {
  const changeHeight = !!desk.action?.line !== !!desk.meta.clips[clip]?.line
  const props = availableProps(desk.meta, clip, library.assets)
  const prop = props.includes(wanted) ? wanted : props[0]
  desk.start(clip, prop, time)
  if (desk.framing === 'grip' || (changeHeight && !desk.moved)) desk.frame(desk.framing)
}

async function selectAsset(id, params = null) {
  const token = ++request
  busy = true
  const previous = desk.id
  selected = id
  section = library.assets[id].clips ? 'people' : 'props'
  collection()
  notify(t('Preparing ', 'Preparando ') + name(id) + '…', 0)
  try {
    const meta = library.assets[id]
    const props = Object.keys(library.assets).filter(key => {
      const entry = library.assets[key]
      return entry.kind === 'fitting' ? entry.actor === id : !entry.clips
    })
    await library.preload(meta.clips ? [...props, id] : [id])
    if (request !== token) return
    const source = books.source[meta.kind === 'view' ? 'player' : id]
    if (!await desk.choose(id, source) || request !== token) return
    if (desk.actor) {
      if (params) desk.dress({ armor: params.get('armor'), accessory: params.get('accessory') })
      const clip = Object.hasOwn(meta.clips, params?.get('clip')) ? params.get('clip') : presets[id] || 'idle'
      const wanted = params?.get('prop') || (clip.startsWith('staff_') ? 'staff' : null)
      const time = Number(params?.get('time'))
      perform(clip, wanted, Number.isFinite(time) ? time : 0)
      desk.playing = !params?.has('time') && !matchMedia('(prefers-reduced-motion: reduce)').matches
      showSource = false
      redrawColour()
    } else {
      desk.playing = false
      desk.turning = !matchMedia('(prefers-reduced-motion: reduce)').matches
    }
    const wantedFrame = params?.get('frame')
    desk.frame(frames().includes(wantedFrame) ? wantedFrame : desk.hands ? 'eyes' : 'body')
    tab = desk.actor ? 'pose' : 'light'
    notify('')
    render()
  } catch (error) {
    if (request !== token) return
    if (previous) { selected = previous; collection() }
    console.error(error)
    notify(t('Cannot open that model. Check PrepareRPG.', 'Não foi possível abrir. Confira PrepareRPG.'), 0)
  } finally {
    if (request === token) busy = false
  }
}

function frames() {
  return !desk.actor ? ['body'] : desk.hands ? ['eyes','body','grip'] : ['body','bust','face','grip','feet','side','back']
}

function cameraBar() {
  const cameras = block('cameras', frames().map(key =>
    button(name(key), () => { desk.frame(key); cameraBar() }, '', { active: key === desk.framing, id: 'view-' + key })))
  get('studio-tools').replaceChildren(cameras)
  const extra = specId() === 'player' ? desk.worn?.reduce((n,key) => n + library.assets[key].triangles, 0) : 0
  const count = (desk.meta.triangles + (extra || 0)).toLocaleString(lang === 'pt' ? 'pt-BR' : 'en')
  get('view-id').replaceChildren(line('', desk.id + '.glb'),
    line('', count + t(' triangles', ' triângulos')), line('', desk.meta.joints && desk.meta.joints + t(' joints',' juntas')))
  desk.canvas.setAttribute('aria-label', name(desk.id))
}

function saveImage() {
  const filename = `${desk.id}-${desk.clip || 'model'}-${desk.actor ? tick() : 0}.png`
  desk.capture().then(blob => {
    if (!blob) return notify(t('Unable to save PNG.', 'Erro ao salvar o PNG.'))
    const link = anchor('', URL.createObjectURL(blob))
    link.download = filename
    link.click()
    setTimeout(() => URL.revokeObjectURL(link.href), 1000)
  })
}

function snapshotLink() {
  const url = new URL('/workshop.html', location.href)
  const p = url.searchParams
  p.set('lang', lang)
  p.set('asset', desk.id)
  p.set('frame', desk.framing)
  p.set('lamp', favorite)
  library.portraits.record(p)
  for (const key of Object.keys(lampRanges)) p.set(key, desk.light[key])
  if (desk.actor) {
    p.set('clip', desk.clip)
    if (desk.prop) p.set('prop', desk.prop)
    p.set('time', desk.time.toFixed(6))
    if (specId() === 'player') {
      p.set('armor', desk.equipment.armor)
      p.set('accessory', desk.equipment.accessory)
    }
  }
  return url
}

async function copyPose() {
  const url = snapshotLink()
  try { await navigator.clipboard.writeText(url.href); notify(t('Local pose link copied', 'Link local da pose copiado')) }
  catch { history.replaceState(null, '', url); notify(t('Copy this page address', 'Copie o endereço desta página')) }
}

function stopAt(time) {
  desk.playing = false
  desk.seek(time)
  meters()
}

function skip(n) {
  if (!desk.actor) return
  stopAt((tick() + n) / timing())
}
function play() {
  if (desk.actor) {
    if (desk.time >= desk.action.seconds) desk.seek(0)
    desk.playing = !desk.playing
  } else desk.turning = !desk.turning
  meters()
}

function meters() {
  const button = get('play-state')
  if (!button) return
  const active = desk.actor ? desk.playing : desk.turning
  const text = active ? t('Pause', 'Pausa') : desk.actor ? t('Play', 'Reproduzir') : t('Rotate','Girar')
  if (button.textContent !== text) {
    button.textContent = text
    button.parentElement.dataset.playing = String(active)
  }
  if (!desk.actor) return
  get('scrub').value = desk.time
  get('timecode').textContent = `${desk.time.toFixed(2)} / ${desk.action.seconds.toFixed(2)} s`
  get('counter').textContent = `${t('Frame','Quadro')} ${tick()} / ${desk.action.frames - 1}`
}

function timeline() {
  const group = get('score')
  const caption = line()
  caption.id = 'play-state'
  const main = button(caption, play, 'playback', { id: 'play', hint: '' })
  const time = el('output')
  time.id = 'timecode'
  const counter = line()
  counter.id = 'counter'
  if (!desk.actor) {
    group.replaceChildren(block('line-up', main,
      line('muted', t('Drag to turn · Wheel to zoom', 'Arraste para girar · Use a roda para ampliar')),
      button('PNG', saveImage, 'quiet', { glyph: 'lens', id: 'png' })))
  } else {
    const input = el('input')
    Object.assign(input, { id: 'scrub', type: 'range', min: 0, max: desk.action.seconds, value: desk.time, step: 'any' })
    input.setAttribute('aria-label', t('Pose time', 'Tempo da pose'))
    input.addEventListener('input', () => stopAt(input.valueAsNumber))
    const cue = desk.action.contact || desk.action.hold
    const cueLabel = desk.action.line ? t('Catch', 'Receber') : desk.action.contact ? t('Contact', 'Impacto') : t('Offer', 'Oferta')
    const mark = cue && button(cueLabel + ' · ' + cue + ' s', () => stopAt(cue), 'cue', { id: 'cue' })
    const divider = cue && line('needle')
    if (divider) divider.style.left = 100 * cue / desk.action.seconds + '%'
    const step = (dir, text) => button(dir < 0 ? '‹' : '›', () => skip(dir), 'step', { id: dir < 0 ? 'prev' : 'next', tip: text })
    group.replaceChildren(
      block('line-up', line('clip-name', name(desk.clip)), mark, counter, time),
      block('ruler', divider, input),
      block('line-up', main, step(-1, t('Previous frame','Quadro anterior')), step(1, t('Next frame','Próximo quadro')),
        select(t('Rate','Ritmo'), String(desk.speed), { '0.1': '0.1×', '0.25': '0.25×', '0.5': '0.5×', '1': '1×', '1.5': '1.5×', '2': '2×' },
          value => { desk.speed = Number(value) }),
        button('PNG', saveImage, 'quiet', { glyph: 'lens', id: 'png' })))
  }
  meters()
}

function performancePanel() {
  const clip = plainClip()
  const props = availableProps(desk.meta, clip, library.assets)
  const pose = select(t('Take', 'Ação'), clip, options(clips()), value => {
    perform(value, desk.prop)
    timeline()
    inspector()
  })
  pose.querySelector('select').id = 'motion'
  const prop = props.length > 0 && select(t('In hand','Na mão'), desk.prop, options(props), value => {
    const time = desk.time
    perform(clip, value, time)
    timeline()
    inspector()
  })
  if (prop) prop.querySelector('select').id = 'prop'
  const panel = block('stack settings', pose, prop,
    toggle(t('Loop', 'Repetir'), desk.loop, value => { desk.loop = value }),
    toggle(t('Show bones','Mostrar ossos'), desk.flags.rig, value => { desk.flags.rig = value; desk.setFlags() }),
    toggle(t('Wireframe', 'Malha'), desk.flags.wire, value => { desk.flags.wire = value; desk.setFlags() }))
  const points = block('parameters')
  const metric = (key, value) => points.append(block('datum', line('', key), line('', value)))
  metric(t('Sample rate','Amostragem'), timing().toFixed(1) + ' fps')
  if (desk.action.stride) {
    metric(t('Stride','Passada'), desk.action.stride.toFixed(2) + ' m')
    metric(t('Travel speed','Velocidade'), (desk.action.stride / desk.action.seconds).toFixed(2) + ' m/s')
  }
  if (desk.prop) metric(t('Attachment','Encaixe'), desk.action.socket || 'grip_r')
  const firstLine = { anna:'oven', irene:'loom', leon:'staff', zoe:'message', stranger:'proof' }[desk.id]
  return block('stack', panel, points, button(t('Copy pose link','Copiar link da pose'), copyPose, 'quiet', { id: 'pose-url', glyph: 'pin' }),
    desk.meta.face && anchor(t('Shape this face','Modelar este rosto'),
      '/Characters/face.html?'+new URLSearchParams({actor:desk.id,lang,motion:desk.clip,light:favorite}), 'eye', 'quiet'),
    firstLine && anchor(t('Rehearse dialogue','Ensaiar falas'), '/Tools/rehearsal.html?lang='+lang+'&node='+firstLine, 'ask', 'quiet'),
    specId() === 'player' && anchor(t('Carry Zoe’s basket','Levar a cesta de Zoé'),
      '/Tools/basket_review.html?lang=' + lang, 'pack', 'quiet'),
    copy(t('Drag to turn. Use the wheel to zoom. Space pauses and the arrow keys step by one frame.',
      'Arraste para girar. Use a roda para ampliar. Espaço pausa e as setas avançam um quadro.')))
}

const lampRanges = { angle:[-180,180,1], pitch:[-15,85,1], power:[0,8,.05], fill:[0,5,.05], edge:[0,6,.05], ev:[.25,2,.01] }

function lightingPanel() {
  const lights = desk.light
  const names = Object.keys(studioLights)
  const change = key => { favorite = key; desk.light = { ...studioLights[key] }; desk.illuminate(); inspector() }
  return block('stack', block('looks', names.map(key => button(name(key), () => change(key),
    'look ' + key, { id: 'light-' + key, active: key === favorite }))),
    block('stack settings sliders', Object.entries(lampRanges).map(([key, [lo, hi, step]]) =>
      range(name(key), lights[key], lo, hi, step, n => { lights[key] = n; desk.illuminate() },
        n => step === 1 ? n + '°' : n.toFixed(2)))),
    desk.actor && portraitPanel(library.portraits, t, () => { desk.dirty = true }),
    !desk.actor && toggle(t('Wireframe', 'Malha'), desk.flags.wire, value => { desk.flags.wire = value; desk.setFlags() }),
    copy(t('These lights stay in the studio. Open Light & lens for the actual streets.',
      'Estas luzes ficam na oficina. Abra Luz e lente para ver as ruas.')))
}

function undoRedo(offset) {
  if (books.seek(offset)) {
    showSource = false
    redrawColour()
    inspector()
  }
}

function record() {
  books.record()
  if (get('undo')) get('undo').disabled = !books.index
  if (get('redo')) get('redo').disabled = books.index === books.states.length - 1
}

function garmentTools() {
  if (specId() !== 'player') return
  const field = (key, text, choices) => {
    const control = select(text, desk.equipment[key], choices, id => {
      desk.dress({ [key]:id })
      cameraBar()
    })
    control.querySelector('select').dataset.garment = key
    return control
  }
  if (desk.hands) return library.assets.wraps_view &&
    toggle(t('Hand wraps','Faixas para as mãos'), desk.equipment.accessory === 'wraps', on => {
      desk.dress({ accessory:on ? 'wraps' : 'none' })
      cameraBar()
    })
  if (!library.assets.quilted) return
  return block('stack settings',
    field('armor', t('Armour','Armadura'), { linen:t('Linen','Linho'), quilted:t('Quilted vest','Colete acolchoado') }),
    field('accessory', t('Accessory','Acessório'), { none:t('None','Nenhum'), wraps:t('Hand wraps','Faixas para as mãos'),
      sash:t('Carrying sash','Faixa de carga') }))
}

function wardrobe() {
  const spec = current()
  const dye = key => {
    const input = el('input')
    Object.assign(input, { type: 'color', value: spec[key], disabled: showSource })
    input.dataset.dye = key
    const value = el('output', '', spec[key])
    input.oninput = () => { value.textContent = spec[key] = input.value; redrawColour() }
    input.onchange = record
    return el('label', 'swatch', input, line('', name(key)), value)
  }
  const mode = block('switcher', [false, true].map(isSource =>
    button(isSource ? t('Original', 'Original') : t('Trial', 'Teste'), () => {
      showSource = isSource
      redrawColour()
      inspector()
    }, '', { active: showSource === isSource, id: isSource ? 'original' : 'trial' })))
  const undo = button(t('Undo', 'Desfazer'), () => undoRedo(-1), 'quiet', { glyph: 'back', muted: books.index === 0 })
  const redo = button(t('Redo', 'Refazer'), () => undoRedo(1), 'quiet', { glyph: 'arrow', muted: books.index === books.states.length - 1 })
  undo.id = 'undo'
  redo.id = 'redo'
  const head = block('stack', mode, block('colours', swatches.map(dye)),
    block('line-up', undo, redo, button(t('Reset', 'Restaurar'), () => {
      books.data[specId()] = structuredClone(books.source[specId()])
      showSource = false
      record()
      redrawColour()
      inspector()
    }, 'quiet', { id: 'reset-cast' })))
  const shape = el('details', '', el('summary', '', t('Pattern & performance', 'Molde e atuação')))
  const adjust = (data, key, [lo, hi, step]) => {
    const slider = range(name(key), data[key], lo, hi, step, value => { data[key] = value },
      n => step === 1 ? String(n) : n.toFixed(3))
    slider.querySelector('input').addEventListener('change', record)
    return slider
  }
  shape.append(block('stack settings sliders', Object.keys(bounds).filter(key => key !== 'portrait')
    .map(key => adjust(spec, key, bounds[key]))))
  const loadTrial = data => {
    books.load(data)
    showSource = false
    redrawColour()
    inspector()
  }
  const invalid = () => notify(t('Recipe rejected. Check the cast and numeric limits.', 'Receita inválida. Confira o elenco e os limites numéricos.'))
  const open = pickFile(t('Import','Importar'), 128 * 1024, loadTrial, invalid)
  const persist = () => notify(write(saveKey, books.data)
    ? t('Trial saved on this device', 'Teste salvo neste dispositivo') : t('Save failed', 'Erro ao salvar'))
  const recall = () => { try { loadTrial(read(saveKey)) } catch { invalid() } }
  const save = button(t('Save trial', 'Salvar teste'), () => { persist(); inspector() }, 'quiet', { id: 'save-trial', glyph: 'sign' })
  const restore = button(t('Load trial', 'Ler teste'), recall, 'quiet', { id:'load-trial', muted: !read(saveKey) })
  const exportFile = button(t('Export cast','Exportar elenco'), () => download('trial.json', books.data), 'primary',
    { id: 'export', glyph: 'file' })
  return block('stack', garmentTools(), head, shape,
    copy(t('Dyes are a preview. Export the cast and rebuild for exact fabric, proportions and timing.',
      'A cor é uma prévia. Exporte o elenco e gere os modelos para conferir tecido, proporções e ritmo.')),
    block('line-up', save, restore), block('line-up file-tools', exportFile, open))
}

function inspector() {
  const meta = desk.meta
  const item = el('div', 'inspector-title', label(meta.trade?.[lang] || name(meta.kind)), title(name(desk.id)))
  const tabs = desk.actor ? ['pose','outfit','light'] : ['light']
  const selectTab = block('switcher', tabs.map(key => button(name(key), () => {
    tab = key
    inspector()
  }, '', { id: 'tab-' + key, active: tab === key })))
  const contents = tab === 'pose' ? performancePanel() : tab === 'outfit' ? wardrobe() : lightingPanel()
  const file = anchor(t('Original GLB','GLB original'), '/assets/characters/' + meta.file, 'file', 'quiet')
  file.download = meta.file
  const size = el('small', '', (meta.bytes / 1e6).toFixed(2) + ' MB')
  const manifest = el('div', 'original', block('line-up', file, size), el('code', '', meta.sha256.slice(0, 16)),
    anchor(t('Sources and rights', 'Fontes e licenças'),
      'https://github.com/hugosantanna/constantinople/blob/main/Constantinople1150/CREDITS.md', 'arrow', 'quiet'))
  get('inspector').replaceChildren(item, selectTab, block('contents', contents, manifest))
}

function render() {
  top()
  if (!desk?.model) return
  collection()
  timeline()
  cameraBar()
  inspector()
}

async function thumbnails() {
  for (const [key, meta] of Object.entries(library.assets)) {
    if (meta.kind !== 'actor') continue
    try {
      await library.load(key)
      const picture = desk.portrait(key)
      portraits.set(key, picture)
      get('library').querySelector('[data-action="asset-' + key + '"] .thumbnail')?.replaceChildren(picture)
    } catch (error) { console.warn(error) }
    await new Promise(requestAnimationFrame)
  }
}

function keys(event) {
  if (busy || !desk?.model || event.altKey || event.metaKey || event.ctrlKey ||
    ['INPUT','SELECT','BUTTON','SUMMARY','A'].includes(event.target.tagName)) return
  if (event.code === 'Space') { event.preventDefault(); if (!event.repeat) play() }
  if (event.code === 'ArrowRight') skip(1)
  if (event.code === 'ArrowLeft') skip(-1)
  if (event.code === 'KeyR') desk.frame(desk.framing)
  if (event.code === 'KeyB' && desk.actor && !event.repeat) {
    showSource = !showSource
    redrawColour()
    if (tab === 'outfit') inspector()
    notify(showSource ? t('Original dyes', 'Cores originais') : t('Trial dyes','Cores de teste'))
  }
}

async function studioCharts() {
  // The workshop remains usable with only a cast, before the city bake.
  try {
    const path = '/assets/district/'
    const pack = await fetch(path + 'district.json')
    if (!pack.ok) return
    const data = (await pack.json()).residents?.complexion
    if (!data) return
    const reply = await fetch(path + data.path)
    if (!reply.ok) return
    library.portraits.charts = { value: complexionMap(await reply.arrayBuffer(), data.size) }
  } catch (error) { console.warn('Using the original GLB normal map', error) }
}

async function init() {
  top()
  const [response,exchange] = await Promise.all([
    fetch('/Characters/cast.json'), fetch('/Characters/exchange.json'), library.init(), studioCharts()
  ])
  books = new Recipes({ ...await response.json(), ...await exchange.json() })
  library.portraits.read(query)
  desk = new Atelier(get('studio'), library)
  if (Object.hasOwn(studioLights, query.get('lamp'))) favorite = query.get('lamp')
  desk.light = { ...studioLights[favorite] }
  for (const [key,[lo,hi]] of Object.entries(lampRanges)) {
    const raw = query.get(key), value = Number(raw)
    if (raw?.trim() && Number.isFinite(value) && value >= lo && value <= hi) desk.light[key] = value
  }
  desk.illuminate()
  const id = query.get('asset')
  await selectAsset(Object.hasOwn(library.assets, id) && library.assets[id].kind !== 'fitting' ? id : 'anna', query)
  if (!desk.model) return
  document.addEventListener('keydown', keys)
  let previous = performance.now()
  const draw = now => {
    const dt = Math.max(0, Math.min(.08, (now - previous) / 1000))
    previous = now
    if (!document.hidden && !busy) {
      desk.paint(dt)
      meters()
    }
    requestAnimationFrame(draw)
  }
  requestAnimationFrame(draw)
  window.addEventListener('pagehide', event => {
    if (!event.persisted) {
      library.portraits.charts?.value.dispose()
      desk.release()
    }
  })
  if (query.has('inspect')) window.workshop = { desk, books, library }
  void thumbnails()
}

init().catch(error => {
  notify(t('Run Develop.cmd PrepareRPG and reload. ', 'Execute Develop.cmd PrepareRPG e recarregue. ') + error.message, 0)
  console.error(error)
})

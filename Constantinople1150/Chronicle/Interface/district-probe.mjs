// Loaded by an explicit author action. Capture into a 2D canvas immediately
// after drawing. WebGL's back buffer is free to clear on the next frame.
import { freezeDistrict, measure, probeFrame, report } from '../Engine/district-ray.mjs'
import { block, button, download, el, icon, line } from './elements.mjs'

let sheet
function loadSheet() {
  if (!sheet) sheet = new Promise((resolve, reject) => {
    const css = el('link')
    css.rel = 'stylesheet'
    css.href = new URL('./district-probe.css', import.meta.url)
    css.onload = resolve
    css.onerror = () => { sheet = null; css.remove(); reject(Error('Missing district probe CSS')) }
    document.head.append(css)
  })
  return sheet
}

const svg = (id, attrs) => {
  const node = document.createElementNS('http://www.w3.org/2000/svg',id)
  for (const [key, value] of Object.entries(attrs)) node.setAttribute(key,value)
  return node
}
const clamp = n => Math.max(0, Math.min(1, n))
const pct = v => (v*100).toFixed(5) + '%'
const label = (name, value, cls = '') => block('dp-pair ' + cls, line('',name), el('b','',value))
const action = (id, text, glyph, run, tip) => button(text, run, '', { glyph, tip, id:'probe-' + id })

// Only the district arrays present in this frame are selectable. The host
// retains its camera and game controls. Closing releases all frame references.
export async function openProbe({stage, lang, draw, active, onClose}) {
  const previously = document.activeElement?.shadowRoot?.activeElement ?? document.activeElement
  await loadSheet()
  if ((active && !active()) || document.querySelector('dialog.district-probe[open]')) return
  const t = (en,pt) => lang === 'pt' ? pt : en
  const language = t('en','pt-BR')
  const n = (number, decimals = 0) => number.toLocaleString(language, {
    minimumFractionDigits:decimals, maximumFractionDigits:decimals })
  const metre = (v, d = 3) => n(v,d) + ' m'
  const canvas = el('canvas','dp-image')
  const width = canvas.width = stage.canvas.width
  const height = canvas.height = stage.canvas.height
  const picture = canvas.getContext('2d', { alpha:false })
  draw()
  picture.drawImage(stage.canvas,0,0,width,height)
  const frame = freezeDistrict(stage.district, stage.camera)
  const dialog = el('dialog','district-probe')
  const heading = t('Inspect the district','Examinar o bairro')
  dialog.lang = language
  dialog.setAttribute('aria-label',heading)
  const close = action('close',t('Back','Voltar'),'close',()=>dialog.close(), 'Esc')
  const shot = line('dp-size', t('Frozen frame','Quadro fixo') + ' · ' + width + ' × ' + height)
  const top = block('dp-top',icon('compass',26),el('h2','',heading),shot,close)
  const pointer = block('dp-cross')
  const first = block('dp-pin',line('','A'))
  first.hidden = true
  const marker = svg('svg',{viewBox:'0 0 1 1', preserveAspectRatio:'none','aria-hidden':'true'})
  const triangle = svg('polygon',{'vector-effect':'non-scaling-stroke'})
  const path = svg('line',{'vector-effect':'non-scaling-stroke'})
  marker.append(triangle,path)
  const screen = block('dp-screen',canvas,marker,first,pointer)
  const tray = block('dp-tray',screen)
  canvas.tabIndex = 0
  canvas.setAttribute('aria-label',t('Choose a point on the district image','Escolha um ponto na imagem do bairro'))
  const hint = line('dp-hint',t('Click a surface or use the arrow keys. Shift moves 12 pixels.',
    'Clique numa superfície ou use as setas. Shift avança 12 pixels.'))
  hint.id = 'probe-instructions'
  canvas.setAttribute('aria-describedby', hint.id)
  const cursor = line('dp-readout')
  const border = action('edge', t('Triangle','Triângulo'), 'eye', () => {
    const shown = border.getAttribute('aria-pressed') !== 'true'
    border.setAttribute('aria-pressed', shown)
    triangle.style.visibility = shown ? '' : 'hidden'
  })
  border.setAttribute('aria-pressed', true)
  const main = block('dp-main',tray,block('dp-bottom',cursor,hint,border))
  const sheetName = line('dp-tag')
  const headingName = el('h3','dp-title')
  const loupe = el('canvas','dp-detail')
  loupe.width = loupe.height = 104
  loupe.setAttribute('aria-hidden','true')
  const title = block('dp-subject',block('',sheetName,headingName),loupe)
  const position = block('dp-pos')
  const identity = block('dp-model')
  const previous = action('near',t('Nearer','Mais perto'),'back',()=>shift(-1))
  const next = action('far',t('Farther','Mais longe'),'arrow',()=>shift(1))
  const layers = line('dp-layers')
  const depth = block('dp-controls',previous,layers,next)
  const surface = block('dp-hit',title,identity,position,depth)
  const gap = block('dp-distance')
  const pin = action('pin',t('Set point A','Marcar ponto A'),'pin',()=> {
    origin = origin ? null : report(frame,sample,index)
    paint()
  })
  const notice = block('dp-notice')
  notice.setAttribute('role','status')
  const copy = action('copy',t('Copy','Copiar'),'journal',async ()=>{
    try {
      await navigator.clipboard.writeText(JSON.stringify(record(),null,2))
      notice.textContent = t('Point copied as JSON.','Ponto copiado em JSON.')
    } catch { notice.textContent = t('Clipboard unavailable. Use Save JSON.','Use Salvar JSON para guardar o ponto.') }
  })
  const save = action('save',t('Save JSON','Salvar JSON'),'file',() => {
    download('district-point.json',record())
    notice.textContent = t('Saved district-point.json','Arquivo district-point.json salvo')
  })
  const files = block('dp-files',copy,save)
  const caveat = el('p','dp-caveat', t('Street geometry only. People, weather and texture transparency are ignored.',
    'Só a geometria do bairro. A leitura ignora pessoas, clima e transparência das texturas.'))
  if (frame.loading) caveat.append(t(' Some models were loading.',' Havia modelos em carregamento.'))
  const panel = block('dp-panel',surface,block('dp-measure',pin,gap),files,caveat,notice)
  dialog.append(top,main,panel)

  let sample, index, origin = null
  const record = () => {
    const point = report(frame,sample,index)
    if (origin) Object.assign(point,{ from:origin, metres:measure(origin.hit,point.hit) })
    return point
  }
  const focus = p => {
    const brush = loupe.getContext('2d')
    brush.imageSmoothingEnabled = false
    brush.fillStyle = '#0e2022'
    brush.fillRect(0,0,104,104)
    brush.drawImage(canvas, width*p.x-13,height*p.y-13,26,26,0,0,104,104)
    brush.strokeStyle = '#0b191b'
    brush.lineWidth = 4
    brush.strokeRect(48,48,8,8)
    brush.strokeStyle = '#ffd77e'
    brush.lineWidth = 2
    brush.strokeRect(48,48,8,8)
  }

  function paint() {
    const {hits,x,y} = sample
    const hit = hits[index]
    const front = hits[0]
    notice.textContent = ''
    cursor.textContent = Math.min(width-1,Math.floor(width*x)) + ' × ' + Math.min(height-1,Math.floor(height*y)) + ' px'
    pointer.style.left = pct(x)
    pointer.style.top = pct(y)
    first.hidden = !origin
    if (origin) {
      first.style.left = pct(origin.frame[0])
      first.style.top = pct(origin.frame[1])
      first.firstChild.style.left = origin.frame[0] > .12 ? '-19px' : '19px'
      first.firstChild.style.top = origin.frame[1] > .2 ? '-19px' : '19px'
      path.setAttribute('x1',origin.frame[0])
      path.setAttribute('y1',origin.frame[1])
      path.setAttribute('x2',x)
      path.setAttribute('y2',y)
    }
    path.style.visibility = origin && hit ? '' : 'hidden'
    triangle.setAttribute('points',hit?.triangle?.map(v=>v.join(',')).join(' ') || '')
    focus(sample)
    pin.disabled = !(origin || hit)
    pin.setAttribute('aria-pressed',String(!!origin))
    pin.querySelector('span').textContent = origin ? t('Clear A','Apagar A') : t('Set point A','Marcar ponto A')
    copy.disabled = save.disabled = !hit
    previous.disabled = !index
    next.disabled = index >= hits.length - 1
    depth.hidden = !hit
    layers.textContent = (index + 1) + ' / ' + hits.length
    const span = origin && hit ? measure(origin.hit,hit) : null
    gap.replaceChildren()
    if (span) {
      const short = span.direct < 1
      gap.append(label('A → B',short ? n(span.direct*1000,1) + ' mm' : metre(span.direct)),
        label(t('Rise','Desnível'),metre(span.height)))
    } else gap.append(origin ? t('Pick a second point.','Escolha outro ponto.') :
      t('Measure between two points.','Meça entre dois pontos.'))
    identity.replaceChildren()
    position.replaceChildren()
    if (!hit) {
      sheetName.textContent = t('No intersection','Sem interseção')
      headingName.textContent = t('Open view','Vista livre')
      identity.textContent = t('Try a roof, a wall or the street.','Tente um telhado, uma parede ou a rua.')
      canvas.setAttribute('aria-label',headingName.textContent + ' · ' + cursor.textContent)
      return
    }
    sheetName.textContent = t('Material','Material') + ' · ' + t('layer ','camada ') + (hit.layer ?? '—')
    headingName.textContent = hit.surface ?? t('Unknown','Desconhecido')
    const rowId = hit.instance ?? '—'
    identity.append(label(t('Model','Modelo'),hit.model,'dp-primary'),
      label(t('Row','Linha'),hit.matches > 1 ? rowId + ' · ' + hit.matches + t(' copies',' cópias') : rowId),
      label(t('Detail level','Detalhe'),'LOD ' + hit.level),
      label(t('Face','Face'),hit.face))
    const names = [t('East','Leste'), t('South','Sul'), t('Height','Altura')]
    position.append(label(t('Distance','Distância'),metre(hit.distance),'dp-primary'))
    if (index) position.append(label(t('Behind first','Após a primeira'),n(1000*(hit.distance-front.distance),1)+' mm'))
    position.append(block('dp-axis', ...names.map((key,i) => label(key, n(hit.position[i],3)))))
    canvas.setAttribute('aria-label',[hit.surface,hit.model,metre(hit.distance),cursor.textContent].join(' · '))
  }

  function shift(by) {
    if (!sample?.hits[index+by]) return
    index += by
    paint()
  }
  function select(x, y) {
    sample = probeFrame(frame,clamp(x),clamp(y))
    index = 0
    paint()
  }
  function fit() {
    const ratio = Math.min(tray.clientWidth/width,tray.clientHeight/height)
    screen.style.width = Math.floor(width*ratio) + 'px'
    screen.style.height = Math.floor(height*ratio) + 'px'
  }

  const observer = new ResizeObserver(fit)
  canvas.addEventListener('click', event => {
    const rect = canvas.getBoundingClientRect()
    canvas.focus({preventScroll:true})
    select((event.clientX-rect.left)/rect.width,(event.clientY-rect.top)/rect.height)
  })
  const direction = {ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,-1],ArrowDown:[0,1]}
  dialog.addEventListener('keydown',event=>{
    event.stopPropagation()
    if (event.altKey || event.metaKey || event.ctrlKey) return
    if (event.key === 'Escape') dialog.close()
    else if (event.target !== canvas) return
    else if (event.key === 'Home') select(.5,.5)
    else if (event.key === 'PageUp' || event.key === 'PageDown') shift(event.key === 'PageUp' ? -1 : 1)
    else if (event.code === 'Space' && !event.repeat) pin.click()
    else if (Object.hasOwn(direction,event.key)) {
      const [dx,dy] = direction[event.key]
      const step = event.shiftKey ? 12 : 1
      select(sample.x + step*dx/width, sample.y + step*dy/height)
    } else return
    event.preventDefault()
  })
  dialog.addEventListener('keyup',e=>e.stopPropagation())
  dialog.addEventListener('close',()=>{
    observer.disconnect()
    dialog.remove()
    if (previously?.isConnected) previously.focus({preventScroll:true})
    onClose?.()
  },{once:true})
  select(.5,.5)
  document.body.append(dialog)
  dialog.showModal()
  fit()
  observer.observe(tray)
  canvas.focus({preventScroll:true})
  return dialog
}

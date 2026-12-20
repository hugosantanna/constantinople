import { bearing, distance } from '../Engine/ground.mjs'
import { block, button, el, icon, label, line, title } from './elements.mjs'
import { topbar } from './menu.mjs'
import { leaveTrail } from './quay.mjs'
import { pauseLetter } from './letters.mjs'

const surveyCache = new WeakMap()
function plan(ground) {
  if (surveyCache.has(ground)) return surveyCache.get(ground)
  const plate = el('canvas'), cfg = ground.config
  const step = 2
  plate.width = Math.ceil(cfg.width / step)
  plate.height = Math.ceil(cfg.height / step)
  const ctx = plate.getContext('2d')
  const colors = ctx.createImageData(plate.width, plate.height)
  const rgba = colors.data
  let random = 1150
  for (let y = 0, k = 0; y < plate.height; y++) {
    for (let x = 0; x < plate.width; x++) {
      const i = x * step, j = y * step
      const z = ground.sample(i, j)
      random = Math.imul(1664525, random) + 1013904223 | 0
      const n = (random >>> 27) / 4
      const open = z !== cfg.blocked
      const outside = ground.sample(i - step, j) === cfg.blocked || ground.sample(i, j - step) === cfg.blocked
      const shade = n + (open ? (outside ? -40 : 0) + Math.max(-22, Math.min(10, z * .04 + 11)) :
        (x + y) % 7 === 0 ? 12 : -1)
      rgba[k++] = (open ? 211 : 45) + shade
      rgba[k++] = (open ? 189 : 61) + shade
      rgba[k++] = (open ? 146 : 60) + shade
      rgba[k++] = 255
    }
  }
  ctx.putImageData(colors, 0, 0)
  const result = { plate, step: cfg.step * step, x: cfg.x, y: cfg.y }
  surveyCache.set(ground, result)
  return result
}

function ordered(c) {
  const labels = [...c.goals, c.tracked, 'anna', 'counter', 'irene', 'leon',
    'market', 'well', 'milion', 'potter', 'scale', 'table', 'changer','loom']
  return [...new Set(labels)].map(id => c.sites[id]).filter(site => site && !site.offstage && !site.bystander)
}

function paint(canvas, c, sites, selection, path, lang, choose) {
  if (!canvas.isConnected || canvas.clientWidth < 1) return
  const image = plan(c.ground)
  const w = canvas.clientWidth, h = canvas.clientHeight
  const ratio = Math.min(2, window.devicePixelRatio)
  canvas.width = Math.ceil(w * ratio)
  canvas.height = Math.ceil(h * ratio)
  const ctx = canvas.getContext('2d')
  ctx.scale(ratio, ratio)
  const pins = [c.player, ...sites, ...(path || [])]
  const x = pins.map(p => p.x), y = pins.map(p => p.y)
  const x0 = Math.min(...x), x1 = Math.max(...x)
  const y0 = Math.min(...y), y1 = Math.max(...y)
  // Keep even the outermost active pin inside the canvas on a narrow phone.
  const fit = (pixels, span, pad) => Math.min(pixels / (span + pad * 2), Math.max(1, pixels - 46) / Math.max(1, span))
  const spacing = Math.min(fit(w, x1 - x0, 8), fit(h, y1 - y0, 10))
  const a = w * .5 - spacing * (x0 + x1) * .5, b = h * .5 - spacing * (y0 + y1) * .5
  const pixel = p => [a + spacing * p.x, b + spacing * p.y]
  ctx.fillStyle = '#1b3335'
  ctx.fillRect(0, 0, w, h)
  ctx.drawImage(image.plate, a + image.x * spacing, b + image.y * spacing,
    image.plate.width * image.step * spacing, image.plate.height * image.step * spacing)
  ctx.globalAlpha = .14
  ctx.strokeStyle = '#eece99'
  ctx.beginPath()
  for (let k = (a % (spacing * 10)); k < w; k += spacing * 10) { ctx.moveTo(k, 0); ctx.lineTo(k, h) }
  for (let k = (b % (spacing * 10)); k < h; k += spacing * 10) { ctx.moveTo(0, k); ctx.lineTo(w, k) }
  ctx.stroke()
  ctx.globalAlpha = 1
  if (path) {
    ctx.beginPath()
    ctx.moveTo(...pixel(path[0]))
    for (const p of path.slice(1)) ctx.lineTo(...pixel(p))
    ctx.lineCap = ctx.lineJoin = 'round'
    ctx.strokeStyle = '#633d2e'
    ctx.lineWidth = 5
    ctx.stroke()
    ctx.lineWidth = 2.5
    ctx.strokeStyle = '#f4c47c'
    ctx.setLineDash([5, 6])
    ctx.stroke()
    ctx.setLineDash([])
  }
  const hits = []
  const marker = (site, active) => {
    const [cx, cy] = pixel(site)
    const primary = c.goals.includes(site.id)
    const n = sites.indexOf(site) + 1
    ctx.save()
    ctx.translate(cx, cy)
    const size = active ? 16 : 12
    ctx.rotate(Math.PI / 4)
    ctx.fillStyle = active ? '#883f30' : primary ? '#6f4629' : '#172d31'
    ctx.strokeStyle = active ? '#ffe4a4' : '#d4b475'
    ctx.lineWidth = active ? 2.5 : 1.5
    ctx.fillRect(-size * .79, -size * .79, size * 1.58, size * 1.58)
    ctx.strokeRect(-size * .79, -size * .79, size * 1.58, size * 1.58)
    ctx.rotate(-Math.PI / 4)
    ctx.font = (active ? '700 17px ' : '600 13px ') + 'Source, sans-serif'
    ctx.fillStyle = '#fef3d8'
    ctx.textAlign = 'center'
    ctx.textBaseline = 'middle'
    ctx.fillText(n, 0, 1)
    ctx.restore()
    hits.push({ cx, cy, site })
  }
  for (const s of sites) if (s !== selection) marker(s, false)
  ctx.save()
  ctx.translate(...pixel(c.player))
  ctx.rotate(c.view.a)
  ctx.beginPath()
  ctx.moveTo(13, 0)
  ctx.lineTo(-8, 8)
  ctx.lineTo(-5, 0)
  ctx.lineTo(-8, -8)
  ctx.closePath()
  ctx.fillStyle = '#abf3d7'
  ctx.strokeStyle = '#102829'
  ctx.lineWidth = 2.5
  ctx.stroke()
  ctx.fill()
  ctx.restore()
  if (selection) marker(selection, true)
  const wash = ctx.createRadialGradient(w * .5, h * .5, Math.min(w, h) * .28, w * .5, h * .5, Math.hypot(w, h) * .55)
  wash.addColorStop(0, '#07161900')
  wash.addColorStop(1, '#061516b0')
  ctx.fillStyle = wash
  ctx.fillRect(0, 0, w, h)
  ctx.fillStyle = '#112627e6'
  ctx.fillRect(14, h - 46, 10 * spacing + 24, 33)
  ctx.fillStyle = '#f7dfad'
  ctx.fillRect(26, h - 38, spacing * 10, 2)
  ctx.textAlign = 'center'
  ctx.font = '600 12px Source, sans-serif'
  ctx.fillText('10 m', 26 + 5 * spacing, h - 20)
  canvas.setAttribute('aria-label', lang === 'pt' ? 'Mapa do bairro e rota selecionada' : 'District and selected route')
  canvas.onclick = event => {
    const at = hits.map(hit => ({ site: hit.site, gap: Math.hypot(event.offsetX - hit.cx, event.offsetY - hit.cy) }))
      .sort((m, n) => m.gap - n.gap)[0]
    if (at?.gap < 23) choose(at.site)
  }
}

export function mapPage(app) {
  const { c, t, l } = app
  // Keep the six details on a separate page. The bakery drawing would
  // otherwise cover Anna and the counter at ordinary map scales.
  const carrying = c.knock?.active
  const end = carrying && c.sites[c.knock.challenge.to]
  const places = end ? [end] : ordered(c), notes = carrying ? [] : app.notes?.markers || []
  const start = end || [...places, ...notes].find(site => site.id === app.mapChoice) || c.target || places[0]
  const modes = block('map-modes')
  modes.setAttribute('role', 'group')
  modes.setAttribute('aria-label', t('Map layer', 'Camada do mapa'))
  const canvas = el('canvas', 'chart')
  const area = block('atlas', canvas, line('north', icon('compass', 36), 'N'))
  const destinations = block('destinations')
  const info = block('route-actions')
  const recent = new Map([[places, c.goal], [notes, c.observation || notes.find(site => !site.found)]])
  let sites, selected, trail
  const redraw = () => paint(canvas, c, sites, selected, trail, app.lang, choose)
  const choose = site => {
    selected = site
    recent.set(sites, site)
    app.mapChoice = site.id
    trail = c.plan(site)
    const length = trail?.slice(1).reduce((sum, p, i) => sum + distance(p, trail[i]), 0)
    for (const entry of destinations.children) {
      const current = entry.dataset.action === site.id
      entry.classList.toggle('chosen', current)
      entry.setAttribute('aria-current', String(current))
    }
    // Journal links can select a place below the fold. Move only the
    // destination list, leaving the route and its actions where they are.
    requestAnimationFrame(()=>{
      if (!destinations.isConnected || selected!==site) return
      const row=destinations.querySelector('.chosen')
      if (!row) return
      const box=destinations.getBoundingClientRect(),area=row.getBoundingClientRect()
      const delta=area.top<box.top ? area.top-box.top : Math.max(0,area.bottom-box.bottom)
      if (delta) destinations.scrollTop+=delta
    })
    if (carrying) info.replaceChildren(
      label(l(c.lead.objective)),
      button(t('Resume', 'Continuar'), () => app.play(), 'primary', { id: 'knock-resume' }),
      pauseLetter(app))
    else if (c.quay.active) info.replaceChildren(
      label(t('Following on foot', 'Seguindo a pé')),
      button(t('Resume', 'Continuar'), () => app.play(), 'primary', { id: 'quay-resume' }),
      leaveTrail(app))
    else info.replaceChildren(
      label(l(site.kind === 'margin' ? site.place : site.name) + '  ·  ' + (trail ? Math.round(length) + ' m' : t('Off route', 'Sem rota'))),
      button(t('Walk there', 'Ir a pé'), () => { if (c.follow(site)) app.play() }, 'primary', {
        glyph: 'compass', id: 'follow', muted: !trail
      }),
      button(c.table.blind ? t('Walk back','Voltar a pé') :
        c.basket.active || c.carryingCup ? t('Carry on foot','Levar a pé') : t('Visit now', 'Visitar agora'), () => app.jump(site), 'secondary', {
        glyph: c.mustWalk ? 'lock' : 'arrow', id: 'visit', muted: !trail || c.mustWalk
      }))
    redraw()
  }
  const show = (layer, entry) => {
    sites = layer
    for (const control of modes.children) {
      control.setAttribute('aria-pressed', String((control.dataset.action === 'map-notes') === (sites === notes)))
    }
    destinations.replaceChildren()
    for (const [i, site] of sites.entries()) {
      const goal = c.goals.includes(site.id)
      const item = button(l(site.name), () => choose(site), 'destination', { id: site.id })
      item.prepend(line('number', i + 1))
      if (goal || carrying) item.append(icon('pin', 15))
      else if (site.id === 'irene' && c.knock?.complete) {
        item.append(icon('news', 16))
        item.title = t('Letters from the neighbours', 'Cartas da vizinhança')
        item.setAttribute('aria-label', l(site.name) + ' · ' + item.title)
      } else if (site.found || c.visited.has(site.id)) item.append(icon('check', 15))
      destinations.append(item)
    }
    choose(entry || recent.get(layer) || layer[0])
  }
  if (notes.length) modes.append(
    button(t('Places', 'Lugares'), () => show(places), 'quiet', { id: 'map-places' }),
    button(t('City notes', 'Notas da cidade'), () => show(notes), 'quiet', { id: 'map-notes' }))
  const sidebar = block('locations', title(t('Map', 'Mapa')), modes, destinations, info)
  const observer = new ResizeObserver(redraw)
  observer.observe(canvas)
  app.cleanup.push(() => observer.disconnect())
  show(start.kind === 'margin' ? notes : places, start)
  return block('page map-page', topbar(app, () => app.play()), block('map-layout', area, sidebar))
}

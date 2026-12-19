import { sign } from './filter-copy.mjs'

export function el(tag, className = '', text = '') {
  const n = document.createElement(tag)
  if (className) n.className = className
  if (text) n.textContent = text
  return n
}

export function button(label, glyph, click, iconOnly = false) {
  const n = el('button', iconOnly ? 'icon-button' : '')
  n.type = 'button'
  n.title = label
  n.setAttribute('aria-label', label)
  if (glyph) n.append(sign(glyph))
  if (!iconOnly) n.append(el('span', '', label))
  n.addEventListener('click', click)
  return n
}

export function select(label, rows, value, change) {
  const wrap = el('label', 'choice')
  const n = el('select')
  n.setAttribute('aria-label', label)
  for (const [id, title] of rows) n.add(new Option(title, id))
  n.value = value
  n.addEventListener('change', () => change(n.value))
  wrap.append(n, sign('angle', 15))
  return wrap
}

export function download(blob, name) {
  const url = URL.createObjectURL(blob)
  const link = el('a')
  link.href = url
  link.download = name
  link.click()
  setTimeout(() => URL.revokeObjectURL(url), 5000)
}

function copyInto(target, source) {
  if (target.width !== source.width) target.width = source.width
  if (target.height !== source.height) target.height = source.height
  target.getContext('2d', { alpha: false }).drawImage(source, 0, 0)
}

// The reference is a frame of the real camera. Copy it synchronously while
// the drawing buffer is valid. Comparing light changes then costs one render.
export class ImageView {
  constructor(owner) {
    this.owner = owner
    const { options, stage } = owner
    this.source = stage.canvas
    this.sourceHome = this.source.parentNode
    this.sourceNext = this.source.nextSibling
    this.wrap = el('section', 'viewport')
    this.frame = el('div', 'image')
    this.live = options.standalone ? this.source : el('canvas')
    this.reference = el('canvas', 'reference')
    this.reference.hidden = true
    this.frame.tabIndex = 0
    this.frame.append(this.live, this.reference)
    this.divider = el('div', 'divider')
    this.divider.setAttribute('role', 'slider')
    this.divider.setAttribute('aria-valuemin', '0')
    this.divider.setAttribute('aria-valuemax', '100')
    this.divider.tabIndex = 0
    this.divider.append(sign('split', 22))
    this.left = el('span', 'badge before')
    this.right = el('span', 'badge after')
    this.reticle = el('i', 'reticle')
    this.reticle.hidden = true
    this.frame.append(this.divider, this.left, this.right, this.reticle)
    this.meter = el('figure', 'meter')
    this.plot = el('canvas')
    this.plot.width = 288
    this.plot.height = 76
    this.low = el('span')
    this.high = el('span')
    const key = el('figcaption')
    key.append(this.low, this.high)
    this.meter.append(this.plot, key)
    this.meter.hidden = true
    this.sampler = el('canvas')
    this.sampler.width = 160
    this.sampler.height = 96
    this.status = el('div', 'notice')
    this.status.setAttribute('role', 'status')
    this.hint = el('div', 'hint')
    this.wrap.append(this.frame, this.meter, this.hint, this.status)
    this.setSplit(.5)
    this.showCompare(false)
    this.bindDivider()
    this.bindImage()
    this.observer = new ResizeObserver(() => this.resize())
    this.observer.observe(this.wrap)
  }

  labels() {
    const { words: t, options } = this.owner
    this.frame.setAttribute('aria-label', options.onMove ? t.pan : t.pickHint)
    this.divider.setAttribute('aria-label', t.split)
    this.left.textContent = 'A · ' + t.left
    this.right.textContent = 'B · ' + t.right
    this.meter.setAttribute('aria-label', t.meter)
    this.explain()
  }

  resize() {
    const { owner, source } = this
    if (!owner.active || !this.wrap.clientWidth || !this.wrap.clientHeight) return
    const width = this.wrap.clientWidth, height = this.wrap.clientHeight
    if (owner.options.standalone) {
      this.frame.style.width = width + 'px'
      this.frame.style.height = height + 'px'
      if (this.viewWidth !== width || this.viewHeight !== height) {
        this.viewWidth = width
        this.viewHeight = height
        owner.stage.resize()
        owner.options.onResize?.()
      }
    } else {
      const ratio = Math.min(width / source.width, height / source.height)
      this.frame.style.width = Math.floor(source.width * ratio) + 'px'
      this.frame.style.height = Math.floor(source.height * ratio) + 'px'
    }
    owner.requestFrame(true)
  }

  setSplit(fraction) {
    this.split = Math.max(0, Math.min(1, fraction))
    const pct = this.split * 100
    this.frame.style.setProperty('--split', pct + '%')
    this.divider.setAttribute('aria-valuenow', String(Math.round(pct)))
    this.left.style.visibility = pct < 20 ? 'hidden' : ''
    this.right.style.visibility = pct > 80 ? 'hidden' : ''
  }

  showCompare(show) {
    this.comparing = show
    for (const node of [this.reference, this.left, this.right, this.divider]) node.hidden = !show
    this.owner.compareButton?.setAttribute('aria-pressed', String(show))
  }

  bindDivider() {
    const d = this.divider
    const drag = ev => {
      if (!d.hasPointerCapture(ev.pointerId)) return
      const box = this.frame.getBoundingClientRect()
      this.setSplit((ev.clientX - box.x) / box.width)
    }
    d.addEventListener('pointerdown', ev => {
      ev.stopPropagation()
      d.setPointerCapture(ev.pointerId)
      d.focus()
    })
    d.addEventListener('pointermove', drag)
    d.addEventListener('keydown', ev => {
      const step = ev.shiftKey ? .1 : .01
      if (ev.key === 'Home') this.setSplit(0)
      else if (ev.key === 'End') this.setSplit(1)
      else if (['ArrowLeft', 'ArrowDown'].includes(ev.key)) this.setSplit(this.split - step)
      else if (['ArrowRight', 'ArrowUp'].includes(ev.key)) this.setSplit(this.split + step)
      else return
      ev.preventDefault()
      ev.stopPropagation()
    })
  }

  bindImage() {
    const { options } = this.owner
    const frame = this.frame
    const fingers = new Map()
    const pair = () => {
      const [a,b] = [...fingers.values()]
      return Math.max(8, Math.hypot(a.x - b.x, a.y - b.y))
    }
    frame.classList.toggle('draggable', !!options.onMove)
    frame.addEventListener('pointerdown', ev => {
      if (ev.button !== 0 || this.owner.busy) return
      if (this.owner.picking) {
        const box = frame.getBoundingClientRect()
        this.pick((ev.clientX - box.x) / box.width, (ev.clientY - box.y) / box.height)
        return
      }
      frame.focus()
      if (!options.onMove || fingers.size >= 2) return
      frame.setPointerCapture(ev.pointerId)
      fingers.set(ev.pointerId, { x: ev.clientX, y: ev.clientY })
      frame.classList.add('dragging')
    })
    frame.addEventListener('pointermove', ev => {
      const origin = fingers.get(ev.pointerId)
      if (!origin || !frame.hasPointerCapture(ev.pointerId)) return
      const span = fingers.size === 2 ? pair() : 0
      fingers.set(ev.pointerId, { x: ev.clientX, y: ev.clientY })
      if (span) options.onMove(0, 0, 36 * Math.log(span / pair()))
      else options.onMove(ev.clientX - origin.x, ev.clientY - origin.y, 0)
      this.owner.requestFrame(this.comparing)
    })
    frame.addEventListener('lostpointercapture', ev => {
      if (!fingers.delete(ev.pointerId) || fingers.size) return
      frame.classList.remove('dragging')
      this.owner.requestFrame(true)
    })
    frame.addEventListener('wheel', ev => {
      if (!options.onMove || this.owner.busy) return
      ev.preventDefault()
      options.onMove(0, 0, Math.sign(ev.deltaY) * 3)
      this.owner.requestFrame(true)
    }, { passive: false })
    frame.addEventListener('keydown', ev => {
      if (this.owner.picking && ev.key === 'Enter') {
        this.pick(.5, .5)
        ev.preventDefault()
        return
      }
      if (!options.onMove) return
      const controls = { ArrowLeft: [24, 0, 0], ArrowRight: [-24, 0, 0],
        ArrowUp: [0, 24, 0], ArrowDown: [0, -24, 0], '+': [0, 0, -3], '-': [0, 0, 3] }
      if (Object.hasOwn(controls, ev.key)) {
        options.onMove(...controls[ev.key])
        this.owner.requestFrame(true)
        ev.preventDefault()
      }
    })
  }

  pick(u, v) {
    const { owner } = this
    const metres = owner.stage.finish.distanceAt(u, v)
    if (!metres) { this.notify(owner.words.focusError); return }
    owner.setPicking(false)
    this.reticle.hidden = false
    this.reticle.style.left = u * 100 + '%'
    this.reticle.style.top = v * 100 + '%'
    clearTimeout(this.reticleTimer)
    this.reticleTimer = setTimeout(() => { this.reticle.hidden = true }, 1100)
    const focus = Math.max(.15, Math.round(metres * 100) / 100)
    const config = owner.serialize()
    config.filters.focus = focus
    config.filters.aperture ||= 3.4
    owner.apply(config)
    owner.switchGroup('lens')
    this.notify(owner.words.focusValue + ' · ' + focus.toFixed(2) + ' m')
  }

  notify(text, persistent = false) {
    this.status.textContent = text
    clearTimeout(this.noticeTimer)
    if (!persistent) this.noticeTimer = setTimeout(() => { this.status.textContent = '' }, 2400)
  }

  explain() {
    const { owner } = this
    const t = owner.words
    const focusOff = owner.diagnostic === 'focus' && !owner.stage.finish.settings.aperture
    this.hint.textContent = owner.picking ? t.pickHint : focusOff ? t.focusOff : t[owner.diagnostic + 'Hint'] || ''
    this.frame.classList.toggle('picking', owner.picking)
  }

  present(reference = false) {
    if (reference) copyInto(this.reference, this.source)
    else if (this.live !== this.source) copyInto(this.live, this.source)
    const sample = !this.owner.playing || performance.now() - (this.lastSample || 0) > 100
    if (!reference && !this.meter.hidden && sample) this.histogram()
  }

  histogram() {
    const t = this.owner.words
    const { width: w, height: h } = this.sampler
    const ctx = this.sampler.getContext('2d', { willReadFrequently: true })
    ctx.drawImage(this.source, 0, 0, w, h)
    const bytes = ctx.getImageData(0, 0, w, h).data
    const bins = new Uint16Array(96)
    let under = 0, over = 0
    for (let i = 0; i < bytes.length; i += 4) {
      const y = bytes[i] * .2126 + bytes[i + 1] * .7152 + bytes[i + 2] * .0722
      if (y <= 5.1) under++
      if (y >= 249.9) over++
      bins[Math.floor(y * 96 / 256)]++
    }
    const brush = this.plot.getContext('2d')
    const height = this.plot.height, width = this.plot.width
    brush.clearRect(0, 0, width, height)
    const peak = Math.sqrt(Math.max(1, ...bins))
    for (let i = 0; i < bins.length; i++) {
      brush.fillStyle = i < 2 ? '#74acff' : i >= 94 ? '#f68651' : '#ebcd97'
      brush.fillRect(3 * i, height, 2.5, -height * Math.sqrt(bins[i]) / peak)
    }
    this.low.textContent = t.dark + ' ' + (100 * under / (w * h)).toFixed(1) + '%'
    this.high.textContent = t.bright + ' ' + (100 * over / (w * h)).toFixed(1) + '%'
    this.lastSample = performance.now()
  }

  saveFrame() {
    this.owner.render()
    const capture = el('canvas')
    copyInto(capture, this.source)
    capture.toBlob(blob => {
      if (!blob) return this.notify(this.owner.words.captureError)
      const camera = this.owner.camera || 'view'
      download(blob, ['Constantinople', camera, this.owner.stage.lighting.hour, this.owner.diagnostic].join('-') + '.png')
    }, 'image/png')
  }

  dispose() {
    this.observer.disconnect()
    clearTimeout(this.reticleTimer)
    clearTimeout(this.noticeTimer)
    if (this.owner.options.standalone) this.sourceHome?.insertBefore(this.source, this.sourceNext)
  }
}

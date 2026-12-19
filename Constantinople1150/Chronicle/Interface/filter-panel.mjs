import { filterViews } from '../Engine/finish.mjs'
import { hours } from '../Engine/lighting.mjs'
import { applyGrade, banks, gradeFor, groups, looks, parseGrade, readGrade } from './filter-state.mjs'
import { language, sign } from './filter-copy.mjs'
import { button, download, el, ImageView, select } from './filter-view.mjs'
import { weatherPanel } from './weather-panel.mjs'
import { icon } from './elements.mjs'

const savedKey = 'chronicle.grade.v1'
const clone = data => structuredClone(data)
const pressed = (node, state) => node?.setAttribute('aria-pressed', String(state))
const shortcut = (node, key) => {
  node.setAttribute('aria-keyshortcuts', key)
  node.title += '  ·  ' + key
}

export function savedGrade() {
  try { return parseGrade(localStorage.getItem(savedKey)) }
  catch { return null }
}

function field(key) {
  const bank = Object.keys(banks).find(name => Object.hasOwn(banks[name], key))
  return { bank, spec: banks[bank][key] }
}

class Grade {
  constructor(options) {
    this.options = options
    this.stage = options.stage
    if (!this.stage?.finish || !this.stage?.lighting || typeof options.redraw !== 'function') {
      throw Error('Mount after the district and lighting are loaded. Provide a synchronous redraw function.')
    }
    this.lang = options.getLanguage?.() === 'pt' ? 'pt' : 'en'
    this.group = 'sun'
    this.diagnostic = 'final'
    this.camera = options.camera || ''
    this.picking = false
    this.pending = 0
    this.busy = false
    this.standalone = !!options.standalone
    this.sampling = options.sampling
    this.host = el('div')
    this.host.setAttribute('data-chronicle-grade', '')
    const root = this.host.attachShadow({ mode: 'open' })
    const sheet = el('link')
    sheet.rel = 'stylesheet'
    sheet.href = new URL('./filter-panel.css', import.meta.url).href
    this.dialog = el('dialog')
    this.dialog.classList.toggle('standalone', this.standalone)
    this.dialog.style.visibility = 'hidden'
    sheet.addEventListener('load', () => {
      this.dialog.style.removeProperty('visibility')
      this.image?.resize()
    })
    sheet.addEventListener('error', () => {
      this.dialog.style.removeProperty('visibility')
      this.dialog.style.background = '#132329'
    })
    root.append(sheet, this.dialog)
    document.body.append(this.host)
    this.dialog.addEventListener('cancel', event => {
      event.preventDefault()
      if (this.picking) this.setPicking(false)
      else if (this.dialog.classList.contains('full')) this.toggleFull(false)
      else this.close()
    })
    this.dialog.addEventListener('keydown', event => this.keys(event))
    this.dialog.addEventListener('keyup', event => event.stopPropagation())
    this.image = new ImageView(this)
  }

  get words() { return language(this.lang) }
  get active() { return this.dialog.open }
  get hdr() { return this.stage.finish.enabled }
  serialize() { return readGrade(this.stage) }

  restore(data) {
    let next
    try { next = parseGrade(data) } catch { return false }
    if (this.active) this.apply(next)
    else {
      applyGrade(this.stage, next, this.options.setHour)
      this.setWeather(next.weather)
    }
    return true
  }

  setWeather(profile) {
    const rain = this.stage.rain
    if (!rain) return
    rain.set(profile).then(ok => {
      if (!this.active || (!ok && !rain.error)) return
      this.sky?.refresh(true)
      if (rain.error) this.image.notify(this.words.failed)
      this.requestFrame(true)
    })
  }

  open(group) {
    if (this.active) return
    if (group === 'sky' && this.stage.rain) this.group = group
    if (this.options.getLanguage) this.lang = this.options.getLanguage() === 'pt' ? 'pt' : 'en'
    const hour = this.options.getHour?.()
    if (hour && Object.hasOwn(hours, hour) &&
        (hour !== this.stage.lighting.hour || this.stage.lighting.transition)) this.stage.lighting.setHour(hour)
    this.entry = this.serialize()
    this.pinTime = this.stage.rain?.clock.elapsed
    if (this.stage.rain?.clock.transition) this.setWeather(this.entry.weather)
    this.pinned = clone(this.entry)
    this.history = [clone(this.entry)]
    this.index = 0
    this.look = 'entry'
    this.picking = false
    this.diagnostic = 'final'
    this.image.showCompare(false)
    this.image.setSplit(.5)
    this.image.notify('')
    this.options.onFocus?.(true)
    this.layout()
    this.dialog.showModal()
    this.image.resize()
    this.requestFrame(true)
  }

  close(commit = false) {
    if (!this.active) return
    this.stopPlayback()
    if (this.pending) cancelAnimationFrame(this.pending)
    this.pending = 0
    this.image.showCompare(false)
    this.dialog.classList.remove('full')
    this.stage.finish.preview()
    if (!commit) {
      applyGrade(this.stage, this.entry, this.options.setHour)
      this.setWeather(this.entry.weather)
    }
    this.dialog.close()
    if (commit) this.options.onChange?.(this.serialize())
    this.options.onFocus?.(false)
  }

  dispose() {
    this.close()
    this.image.dispose()
    this.host.remove()
  }

  setPicking(active) {
    this.picking = this.hdr && active
    pressed(this.pickButton, this.picking)
    if (this.picking) {
      this.leaveSamplingSplit()
      this.image.showCompare(false)
      this.image.frame.focus({ preventScroll: true })
    }
    this.image.explain()
  }

  toggleFull(value = !this.dialog.classList.contains('full')) {
    this.dialog.classList.toggle('full', value)
    this.fullButton.replaceChildren(sign(value ? 'collapse' : 'expand', 19))
    this.fullButton.title = value ? this.words.expand : this.words.collapse
    this.fullButton.setAttribute('aria-label', this.fullButton.title)
    shortcut(this.fullButton, 'U')
    this.image.resize()
  }

  switchGroup(group) {
    const sky = group === 'sky' && this.stage.rain
    if (!(sky || Object.hasOwn(groups, group)) || (!this.hdr && ['lens', 'color'].includes(group))) return
    this.group = group
    for (const b of this.tabs.children) pressed(b, b.dataset.group === group)
    this.sky = null
    if (sky) {
      this.sky = weatherPanel(this.stage,(en,pt) => this.lang === 'pt' ? pt : en,{
        studio:true, lang:this.lang, hour:() => this.stage.lighting.hour,
        repaint:() => this.requestFrame(), seek:() => this.stopPlayback(),
        changed:() => {
          this.look = this.presets.value = 'custom'
          this.pushHistory()
        }
      })
      this.fields.replaceChildren(this.sky.node)
    } else this.fields.replaceChildren(...groups[group].map(k => this.control(k)))
    if (group === 'lens' && this.sampling) this.fields.prepend(this.samplingControl())
    this.fields.scrollTop = 0
  }

  // Sampling is a local inspection option. Keep it out of saved grades,
  // undo history, and the ordinary pinned light and weather comparison.
  get samplingSplit() { return this.sampling?.startsWith('split-') }

  samplingControl() {
    const pt = this.lang === 'pt'
    const label = pt ? 'Amostragem' : 'Sampling'
    const row = el('div', 'control lens-method')
    const caption = el('label', '', label)
    const options = [
      ['off', pt ? 'Padrão' : 'Standard'],
      ['motion', pt ? 'Movimento' : 'Motion'],
      ['tripod', pt ? 'Tripé ×9' : 'Tripod ×9'],
      ['split-motion', pt ? 'A/B Móvel' : 'A/B Motion'],
      ['split-tripod', pt ? 'A/B Tripé' : 'A/B Tripod']
    ]
    const picker = select(label,options,this.sampling,v => this.setSampling(v))
    const input = this.samplingInput = picker.querySelector('select')
    caption.htmlFor = input.id = 'sampling-mode'
    row.classList.toggle('touched',this.sampling !== 'motion')
    const reset = button(this.words.restore + ' · ' + label,'reset',() => this.setSampling('motion'),true)
    row.append(caption,reset,picker)
    return row
  }

  samplingLabels() {
    if (!this.samplingSplit) return
    const pt = this.lang === 'pt'
    this.image.showCompare(true)
    this.image.left.textContent = pt ? 'A · Padrão' : 'A · Standard'
    this.image.right.textContent = this.sampling.endsWith('tripod')
      ? (pt ? 'B · Tripé' : 'B · Tripod') : (pt ? 'B · Movimento' : 'B · Motion')
  }

  setSampling(value) {
    if (value.endsWith('tripod')) this.stopPlayback()
    this.sampling = value
    this.stage.finish.resetTemporal('sampling')
    if (this.samplingInput) {
      this.samplingInput.value = value
      this.samplingInput.closest('.control')?.classList.toggle('touched',value !== 'motion')
    }
    this.image.showCompare(false)
    this.image.labels()
    if (this.diagnostic !== 'final') {
      this.diagnostic = 'final'
      this.layout()
    }
    this.samplingLabels()
    this.requestFrame()
  }

  leaveSamplingSplit() {
    if (!this.samplingSplit) return false
    this.setSampling(this.sampling.slice(6))
    return true
  }

  pushHistory() {
    const config = this.serialize()
    if (JSON.stringify(this.history[this.index]) === JSON.stringify(config)) return
    this.history.splice(this.index + 1)
    this.history.push(config)
    if (this.history.length > 50) this.history.shift()
    this.index = this.history.length - 1
    this.updateHistory()
  }

  updateHistory() {
    this.undo.disabled = this.index < 1
    this.redo.disabled = this.index >= this.history.length - 1
  }

  stepHistory(delta) {
    const next = this.index + delta
    if (!this.history[next]) return
    // Rebuilding a field group removes its focused node. Keep the next
    // keyboard shortcut inside this dialog, even when the storm timeline
    // disappeared as part of the edit.
    const focus = this.dialog.getRootNode().activeElement
    const key = focus?.dataset.key, weather = focus?.dataset.weather
    const top = this.fields.scrollTop
    this.index = next
    this.apply(this.history[this.index], 'custom', false)
    if (focus && !focus.isConnected) {
      const same = [...this.fields.querySelectorAll('input,select')].find(n =>
        n.clientHeight && ((key && n.dataset.key === key) || (weather && n.dataset.weather === weather)))
      this.fields.scrollTop = top
      const target = same ?? this.image.frame
      target.focus({preventScroll:true})
    }
  }

  apply(config, label = 'custom', record = true) {
    if (Object.hasOwn(looks,label) && label !== 'default') {
      config = { ...config, filters:{ ...config.filters, layered:this.stage.finish.settings.layered } }
    }
    applyGrade(this.stage, config, this.options.setHour)
    // A look changes the lens and light without cancelling the user's
    // weather. Explicit reset, imported studies and history restore both.
    if (!Object.hasOwn(looks,label) || label === 'default') this.setWeather(config.weather)
    this.look = label
    this.presets.value = label
    for (const b of this.hours.children) pressed(b, b.dataset.hour === config.hour)
    if (record) this.pushHistory()
    this.updateHistory()
    this.switchGroup(this.group)
    this.image.explain()
    this.requestFrame()
  }

  adjust(key, value) {
    const { bank } = field(key)
    if (bank === 'filters') this.stage.finish.tune({ [key]: value })
    if (bank === 'lighting') {
      this.stage.lighting.tune({ [key]: value })
      if (key === 'adaptation') this.stage.lighting.adapted = null
    }
    if (bank === 'sun') {
      const l = this.stage.lighting
      const direction = { azimuth: l.azimuth, altitude: l.altitude, [key]: value }
      l.setSun(direction.azimuth, direction.altitude)
    }
    this.look = this.presets.value = 'custom'
    this.image.explain()
    this.requestFrame()
  }

  control(key) {
    const { bank, spec } = field(key)
    const label = spec.name[this.lang]
    const row = el('div', 'control')
    const caption = el('label', '', label)
    if (key === 'layered') {
      row.classList.add('lens-method')
      const names = this.lang === 'pt' ? ['Clássico', 'Em camadas'] : ['Classic', 'Layered']
      const change = n => {
        this.adjust(key, +n)
        this.pushHistory()
        input.value = String(n)
        row.classList.toggle('touched', +n !== spec.value)
      }
      const current = this.stage.finish.settings.layered
      const picker = select(label, names.map((name,i) => [String(i),name]), String(current), change)
      const input = picker.querySelector('select')
      input.dataset.key = key
      caption.htmlFor = input.id = 'light-' + key
      row.classList.toggle('touched', current !== spec.value)
      const reset = button(this.words.restore + ' · ' + label, 'reset', () => change(spec.value), true)
      row.append(caption, reset, picker)
      return row
    }
    const range = el('input')
    range.id = 'light-' + key
    range.type = 'range'
    range.dataset.key = key
    caption.htmlFor = range.id
    const number = el('input')
    number.type = 'number'
    number.inputMode = 'decimal'
    number.setAttribute('aria-label', label)
    const defaults = () => gradeFor('default', this.stage.lighting.hour)[bank][key]
    const fmt = n => Number(n.toFixed(spec.step < .01 ? 3 : 2)).toString()
    const { min, max, step } = spec
    for (const input of [range, number]) Object.assign(input, { min, max, step })
    // Allocate more of the focus slider to arm's reach. A linear 100 m
    // control moves past a face in a single pixel at this panel width.
    const logScale = key === 'focus' ? Math.log(max / min) : 0
    if (logScale) {
      Object.assign(range, { min: 0, max: 1000, step: 1 })
      number.step = .01
    }
    const show = (n, fromRange = false) => {
      number.value = fmt(n)
      const progress = logScale ? Math.log(n / min) / logScale : (n - min) / (max - min)
      if (!fromRange) range.value = String(logScale ? Math.round(1000 * progress) : n)
      range.style.setProperty('--fill', (100 * progress) + '%')
      if (logScale) range.setAttribute('aria-valuetext', number.value + ' m')
      if (key === 'aperture') {
        caption.textContent = label + (n ? '  ·  ƒ/' + fmt(8 / n) : '')
        range.setAttribute('aria-valuetext', caption.textContent)
      }
      row.classList.toggle('touched', Math.abs(n - defaults()) > .00001)
    }
    const set = (n, fromRange = false) => {
      const value = Math.min(max, Math.max(min, n))
      show(value, fromRange)
      this.adjust(key, value)
    }
    range.addEventListener('input', () => {
      const n = range.valueAsNumber
      set(logScale ? Math.round(100 * min * Math.exp(logScale * n / 1000)) / 100 : n, true)
    })
    if (logScale) range.addEventListener('keydown', event => {
      const direction = { ArrowLeft: -1, ArrowDown: -1, ArrowRight: 1, ArrowUp: 1 }[event.key]
      if (!direction) return
      event.preventDefault()
      const cm = Math.round(100 * number.valueAsNumber) + direction * (event.shiftKey ? 10 : 1)
      set(cm / 100)
      this.pushHistory()
    })
    range.addEventListener('change', () => this.pushHistory())
    number.addEventListener('change', () => {
      if (Number.isFinite(number.valueAsNumber)) set(number.valueAsNumber)
      else show(this.serialize()[bank][key])
      this.pushHistory()
    })
    number.addEventListener('keydown', event => {
      if (event.key === 'Enter') number.blur()
    })
    const restore = button(this.words.restore + ' · ' + label, 'reset', () => {
      set(defaults())
      this.pushHistory()
    }, true)
    row.append(caption, restore, number, range)
    show(this.serialize()[bank][key])
    return row
  }

  requestFrame(reference = false) {
    this.needReference ||= reference
    if (!this.active || this.pending || this.busy) return
    this.pending = requestAnimationFrame(() => {
      this.pending = 0
      if (!this.active || this.busy) return
      this.render()
    })
  }

  render(dt = 0) {
    const { image, options, stage } = this
    if (this.needReference && image.comparing && !this.samplingSplit) {
      const current = this.serialize()
      stage.finish.preview()
      stage.finish.resetTemporal?.('pin')
      applyGrade(stage, this.pinned, options.setHour)
      try {
        if (stage.rain) stage.rain.preview(this.pinned.weather, this.pinTime, () => options.redraw(0))
        else options.redraw(0)
        image.present(true)
        this.needReference = false
      } finally {
        applyGrade(stage, current, options.setHour)
        stage.finish.resetTemporal?.('pin')
      }
    }
    stage.finish.preview(this.diagnostic)
    const review = this.samplingSplit ? {
      sampling:this.sampling.slice(6), baseline:() => image.present(true)
    } : this.sampling ? { sampling:this.sampling } : undefined
    options.redraw(dt,review)
    image.present()
    this.updateTimeline()
    this.sky?.refresh(dt === 0)
  }

  setDiagnostic(mode) {
    if (!this.hdr) return
    if (mode !== 'final') this.leaveSamplingSplit()
    this.diagnostic = mode
    this.image.explain()
    this.requestFrame()
  }

  toggleCompare() {
    if (this.leaveSamplingSplit()) return
    if (this.playing) this.stopPlayback()
    this.setPicking(false)
    this.image.showCompare(!this.image.comparing)
    this.requestFrame(true)
  }

  pin() {
    this.leaveSamplingSplit()
    this.pinned = this.serialize()
    this.pinTime = this.stage.rain?.clock.elapsed
    this.image.notify(this.words.pinned)
    this.requestFrame(true)
  }

  stopPlayback() {
    this.playing = false
    if (this.playFrame) cancelAnimationFrame(this.playFrame)
    this.playFrame = 0
    if (this.playButton) this.playLabel()
  }

  playLabel() {
    const mode = this.playing ? 'stop' : 'start'
    this.playButton.replaceChildren(sign(mode))
    this.playButton.title = this.words[mode]
    this.playButton.setAttribute('aria-label', this.words[mode])
    pressed(this.playButton, this.playing)
  }

  togglePlayback() {
    if (this.playing) return this.stopPlayback()
    if (this.sampling?.endsWith('tripod')) this.setSampling(this.sampling.replace('tripod','motion'))
    const track = this.options.track?.()
    if (track && track.frame === track.end) this.options.seek(0)
    if (!this.samplingSplit) this.image.showCompare(false)
    this.playing = true
    this.playLabel()
    let previous = performance.now()
    const update = now => {
      if (!this.active || !this.playing) return
      if (!this.busy && !document.hidden) this.render(Math.min(.09, (now - previous) / 1000))
      previous = now
      if (this.playing) this.playFrame = requestAnimationFrame(update)
    }
    this.playFrame = requestAnimationFrame(update)
  }

  async changeCamera(id) {
    if (this.busy || !this.options.onCamera) return
    this.stopPlayback()
    const previous = this.camera
    const filters = JSON.stringify(this.stage.finish.settings)
    this.camera = id
    this.busy = true
    this.dialog.setAttribute('aria-busy', 'true')
    this.image.notify(this.words.loading, true)
    try {
      await this.options.onCamera(id)
      if (filters !== JSON.stringify(this.stage.finish.settings)) {
        this.look = this.presets.value = 'custom'
        this.pushHistory()
      }
      this.image.notify('')
      this.switchGroup(this.group)
      this.image.explain()
    } catch (error) {
      this.camera = previous
      console.error(error)
      this.image.notify(this.words.failed)
    } finally {
      this.dialog.querySelector('.camera-tools select').value = this.camera
      this.busy = false
      this.dialog.removeAttribute('aria-busy')
      this.updateTimeline()
      this.requestFrame(true)
    }
  }

  keys(event) {
    event.stopPropagation()
    if (this.busy || event.target.type === 'number') return
    const key = event.key.toLowerCase()
    if (event.ctrlKey || event.metaKey) {
      if (key === 'z') this.stepHistory(event.shiftKey ? 1 : -1)
      else if (key === 'y') this.stepHistory(1)
      else return
    } else if (event.target.tagName === 'SELECT') return
    else if (key === ' ' && this.standalone && event.target === this.image.frame) this.togglePlayback()
    else if (key === 'c') this.toggleCompare()
    else if (key === 'f' && this.hdr) this.setPicking(!this.picking)
    else if (key === 'h') this.toggleMeter()
    else if (key === 'g' && !event.repeat && !event.altKey && this.stage.district &&
      !event.target.matches('input,textarea') && !event.target.isContentEditable) this.inspectDistrict()
    else if (key === 'u') this.toggleFull()
    else return
    event.preventDefault()
  }

  toggleMeter() {
    this.image.meter.hidden = !this.image.meter.hidden
    this.image.lastSample = 0
    pressed(this.meterButton, !this.image.meter.hidden)
    this.requestFrame()
  }

  toolbar() {
    const t = this.words
    const top = el('header')
    const identity = el('div', 'identity')
    const seal = el('img')
    seal.src = '/Interface/seal.svg'
    seal.alt = ''
    const name = el('div')
    name.append(el('small', '', t.year), el('h1', '', t.studio))
    identity.append(seal, name)
    top.append(identity)
    const tools = el('div', 'camera-tools')
    if (this.options.views) {
      const views = this.options.views.map(v => [v.id, v.name[this.lang]])
      const list = select(t.camera, views, this.camera, id => this.changeCamera(id))
      list.prepend(sign('camera', 20))
      tools.append(list, button(t.viewReset, 'reset', () => this.changeCamera(this.camera), true))
    } else tools.append(el('span', 'live-view', t.idle))
    const nav = el('div', 'window-tools')
    const locale = button(t.locale, null, () => {
      this.lang = this.lang === 'pt' ? 'en' : 'pt'
      this.options.onLanguage?.(this.lang)
      this.layout()
    })
    locale.title = t.language
    locale.className = 'locale'
    this.fullButton = button(t.collapse, 'expand', () => this.toggleFull(), true)
    shortcut(this.fullButton, 'U')
    const back = button(this.standalone ? t.back : t.discard, this.standalone ? 'back' : 'close', () => this.close(), true)
    nav.append(this.fullButton, locale, back)
    top.append(tools, nav)
    return top
  }

  async inspectDistrict() {
    this.stopPlayback()
    try {
      const { openProbe } = await import('./district-probe.mjs')
      await openProbe({
        stage:this.stage, lang:this.lang, active:()=>this.active && !this.busy, draw:()=>this.render()
      })
    } catch { this.image.notify(this.words.captureError) }
  }

  imageTools() {
    const t = this.words
    const bar = el('div', 'screen-tools')
    const pin = button(t.pin, 'pin', () => this.pin())
    pin.title = t.pinHint
    this.compareButton = button(t.compare, 'compare', () => this.toggleCompare())
    pressed(this.compareButton, this.image.comparing)
    this.pickButton = button(t.focusPick, 'focusPick', () => this.setPicking(!this.picking))
    pressed(this.pickButton, this.picking)
    this.pickButton.hidden = !this.hdr
    this.meterButton = button(t.scope, 'meter', () => this.toggleMeter(), true)
    shortcut(this.compareButton, 'C')
    shortcut(this.pickButton, 'F')
    shortcut(this.meterButton, 'H')
    pressed(this.meterButton, !this.image.meter.hidden)
    const shot = button(t.shot, 'camera', () => this.image.saveFrame(), true)
    const inspect = select(t.previewLabel, filterViews.map(k => [k, t[k]]), this.diagnostic,
      mode => this.setDiagnostic(mode))
    inspect.hidden = !this.hdr
    bar.append(pin, this.compareButton, this.pickButton, el('i', 'gap'), inspect, this.meterButton)
    if (this.stage.district) {
      const probe = button(this.lang === 'pt' ? 'Examinar bairro' : 'Inspect district', null,
        () => this.inspectDistrict(), true)
      probe.append(icon('compass',18))
      probe.dataset.action = 'probe'
      shortcut(probe, 'G')
      bar.append(probe)
    }
    bar.append(shot)
    if (this.standalone) {
      this.playButton = button(t.start, 'start', () => this.togglePlayback(), true)
      this.playLabel()
      bar.append(this.playButton)
    }
    return bar
  }

  timeline() {
    const t = this.words
    this.trackBar = el('div', 'timeline')
    this.trackBar.hidden = true
    if (!this.options.track) return this.trackBar
    const slider = this.trackSlider = el('input')
    slider.type = 'range'
    slider.min = 0
    slider.step = 1
    slider.setAttribute('aria-label', t.frame)
    const seek = frame => {
      this.stopPlayback()
      this.options.seek(frame)
      this.updateTimeline()
      this.requestFrame(true)
    }
    slider.addEventListener('input', () => seek(slider.valueAsNumber))
    this.trackTime = el('output')
    this.trackTime.setAttribute('aria-live', 'off')
    this.previousFrame = button(t.previous, 'previous', () => seek(slider.valueAsNumber - 1), true)
    this.nextFrame = button(t.next, 'next', () => seek(slider.valueAsNumber + 1), true)
    this.trackBar.append(this.previousFrame, this.nextFrame, slider, this.trackTime)
    this.updateTimeline()
    return this.trackBar
  }

  updateTimeline() {
    const track = this.options.track?.()
    if (!track) {
      if (this.trackBar) this.trackBar.hidden = true
      return
    }
    const { frame, end, fps } = track
    this.trackBar.hidden = false
    const slider = this.trackSlider
    slider.max = String(end)
    slider.value = String(frame)
    slider.style.setProperty('--fill', (100 * frame / end) + '%')
    const time = n => (n / fps).toFixed(2).replace('.', this.lang === 'pt' ? ',' : '.')
    this.trackTime.value = time(frame) + ' / ' + time(end) + ' s'
    slider.setAttribute('aria-valuetext', frame + ' · ' + this.trackTime.value)
    this.previousFrame.disabled = frame === 0
    this.nextFrame.disabled = frame === end
    if (frame === end && this.playing) this.stopPlayback()
  }

  presetMenu() {
    const t = this.words
    const rows = [['custom', t.custom], ['entry', t.entry]]
    const saved = savedGrade()
    if (saved) rows.push(['saved', t.saved])
    for (const [name, preset] of Object.entries(looks)) rows.push([name, preset.title[this.lang]])
    const box = select(t.look, rows, this.look, id => {
      if (id === 'entry') this.apply(this.entry, id)
      else if (id === 'saved' && saved) this.apply(saved, id)
      else if (Object.hasOwn(looks, id)) this.apply(gradeFor(id, this.stage.lighting.hour), id)
    })
    this.presets = box.querySelector('select')
    this.presets.options[0].disabled = true
    return box
  }

  rail() {
    const t = this.words
    const side = el('aside')
    const heading = el('div', 'heading')
    this.hours = el('div', 'hours')
    this.hours.setAttribute('role', 'group')
    this.hours.setAttribute('aria-label', t.hour)
    for (const name of Object.keys(hours)) {
      const b = button(t[name], name, () => {
        const next = this.serialize()
        next.hour = name
        next.sun = gradeFor('default', name).sun
        this.apply(next)
      })
      b.dataset.hour = name
      pressed(b, name === this.stage.lighting.hour)
      this.hours.append(b)
    }
    const row = el('div', 'preset-line')
    this.undo = button(t.undo, 'undo', () => this.stepHistory(-1), true)
    this.redo = button(t.redo, 'redo', () => this.stepHistory(1), true)
    shortcut(this.undo, 'Control+Z')
    shortcut(this.redo, 'Control+Y')
    row.append(this.presetMenu(), this.undo, this.redo)
    heading.append(this.hours, row)
    this.tabs = el('div', 'tabs')
    const tabs = Object.keys(groups)
    if (this.stage.rain) tabs.splice(2,0,'sky')
    for (const name of tabs) {
      const b = button(t[name], null, () => this.switchGroup(name))
      b.dataset.group = name
      b.disabled = !this.hdr && ['lens', 'color'].includes(name)
      this.tabs.append(b)
    }
    if (!this.hdr) heading.append(el('p', 'basic', t.basic))
    this.fields = el('div', 'fields')
    this.switchGroup(this.group)
    this.updateHistory()
    side.append(heading, this.tabs, this.fields, this.actions())
    return side
  }

  actions() {
    const t = this.words
    const footer = el('footer')
    const file = el('input')
    file.type = 'file'
    file.accept = 'application/json,.json'
    file.hidden = true
    file.addEventListener('change', async () => {
      const data = file.files[0]
      if (!data) return
      file.value = ''
      try {
        if (data.size > 16384 || !this.restore(await data.text())) throw Error('Invalid file')
        this.image.notify(t.loadOk)
      } catch { this.image.notify(t.loadError) }
    })
    const read = button(t.import, 'import', () => file.click())
    const write = button(t.export, 'export', () => {
      const data = this.serialize()
      download(new Blob([JSON.stringify(data, null, 2) + '\n'], { type: 'application/json' }),
        'Constantinople-' + data.hour + '-light.json')
    })
    const reset = button(t.reset, 'reset', () => this.apply(gradeFor('default', this.stage.lighting.hour), 'default'))
    const apply = button(this.standalone ? t.keep : t.apply, 'apply', () => {
      if (!this.standalone) return this.close(true)
      try {
        localStorage.setItem(savedKey, JSON.stringify(this.serialize()))
        this.look = 'saved'
        this.presets.parentElement.replaceWith(this.presetMenu())
        this.image.notify(t.saveOk)
      } catch { this.image.notify(t.saveError) }
    })
    apply.className = 'primary'
    const files = el('div', 'files')
    const final = el('div', 'confirm')
    files.append(file, read, write)
    final.append(reset, apply)
    footer.append(files, final)
    return footer
  }

  layout() {
    this.dialog.lang = this.lang === 'pt' ? 'pt-BR' : 'en'
    this.dialog.setAttribute('aria-label', this.words.studio)
    this.image.labels()
    this.samplingLabels()
    const screen = el('main')
    screen.append(this.image.wrap, this.timeline(), this.imageTools())
    this.dialog.replaceChildren(this.toolbar(), screen, this.rail())
    this.requestFrame()
  }
}

export function mountGrade(options) {
  return new Grade(options)
}

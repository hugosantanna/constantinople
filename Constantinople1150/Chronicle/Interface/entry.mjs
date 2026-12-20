import { catalog } from '../Systems/index.mjs'
import { storyData } from '../Story/index.mjs'
import { waterBeat } from '../Story/water-motion.mjs'
import { mountMargins } from '../Story/margins.mjs'
import { validateStory } from '../Story/validate.mjs'
import { Archive, draftKey, preferencesKey, read, write } from '../Engine/store.mjs'
import { Campaign, language } from '../Engine/campaign.mjs'
import { districtData } from '../Engine/assets.mjs'
import { Stage } from '../Engine/stage.mjs'
import { readWeather } from '../Engine/weather.mjs'
import { Display } from '../Engine/display.mjs'
import { Sound } from '../Engine/sound.mjs'
import { Controls } from './controls.mjs'
import { HUD } from './hud.mjs'
import { block, button, copy, el, key, label, line, title } from './elements.mjs'
import { home, loading, pause, backgrounds, settings, savingSlots, replace, credits, commands } from './menu.mjs'
import { mapPage } from './map.mjs'
import { bandPage,rollerPage } from './band.mjs'
import { developer, times } from './developer.mjs'
import { mountGrade } from './filter-panel.mjs'
import { wardrobe } from './wardrobe.mjs'
import { lessons } from './training.mjs'
import { readDirection } from '../Engine/delivery.mjs'
import { character, inventory, journal, offerBout, boutResult, talkPanel, marketPanel, ending, specimen } from './panels.mjs'

const query = new URLSearchParams(location.search)
const direction = readDirection(query)
const get = id => document.getElementById(id)
const titleScreens = new Set(['home', 'slots', 'replace', 'origin', 'loading', 'problem'])
const conversations = new Set(['talk', 'errand', 'offer'])
const pages = {
  home, origin: backgrounds, slots: savingSlots, replace, credits, loading, help: commands,
  pause, settings, map: mapPage, loom: bandPage, roller: rollerPage, dev: developer, pack: inventory, shop: inventory,
  character, wardrobe, lessons, journal, offer: offerBout, result: boutResult, talk: talkPanel, errand: marketPanel, ending, specimen
}
const initial = {
  lang: 'en', volume: .55, muted: false, profile: 'high', resolution: 1, fov: 61,
  sensitivity: 1, motion: matchMedia('(prefers-reduced-motion: reduce)').matches ? 0 : .72,
  guidance: true, touch: matchMedia('(pointer: coarse)').matches, invert: false, largeText: false
}

function preferences() {
  const record = read(preferencesKey) || {}
  const value = { ...initial }
  for (const [key, def] of Object.entries(value)) {
    if (typeof def === typeof record[key] && (typeof def !== 'number' || Number.isFinite(record[key]))) value[key] = record[key]
  }
  for (const [key, min, max] of [['volume', 0, 1], ['fov', 45, 80], ['resolution', .55, 1.25],
    ['motion', 0, 1], ['sensitivity', .25, 2.5]]) {
    if (value[key] < min || value[key] > max) value[key] = initial[key]
  }
  if (query.has('profile')) value.profile = query.get('profile')
  if (!['light', 'high', 'study'].includes(value.profile)) value.profile = 'high'
  value.lang = language(query.get('lang') || value.lang)
  return value
}

class Game {
  constructor() {
    this.ui = get('interface')
    this.canvas = get('district')
    this.screen = 'home'
    this.prefs = preferences()
    this.lang = this.prefs.lang
    this.t = (en, pt) => this.lang === 'pt' ? pt : en
    this.l = value => typeof value === 'string' ? value : value?.[this.lang] ?? value?.en ?? ''
    this.c = null
    this.stage = null
    this.sound = new Sound()
    this.cleanup = []
    this.script = storyData
    this.loomTrial = query.get('practice')==='loom'
    this.staffTrial = query.get('practice')==='staff'
    this.waterTrial = query.get('practice')==='water'
    this.practice = this.staffTrial || this.loomTrial || this.waterTrial || query.get('practice')==='letter'
    this.draft = !this.practice && query.get('draft') === '1'
    this.archive = this.practice ? new Archive(false,null) : new Archive(this.draft)
    this.controls = new Controls(this, this.canvas)
    this.hud = new HUD(this, get('hud'))
    this.build = 'runner'
    this.frames = []
    this.savedSeconds = 0
    this.guardPressed = false
    this.needsRender = true
    this.timeLast = 0
    this.idleTimer = 0
    this.frame = this.frame.bind(this)
    window.addEventListener('resize', () => {
      this.stage?.resize()
      this.needsRender = true
    })
    this.canvas.addEventListener('webglcontextlost', e => {
      e.preventDefault()
      this.persist()
      this.problem(this.t('Graphics paused', 'Gráficos em pausa'),
        this.t('The browser lost its graphics context. Reload to resume from the last save.', 'O navegador perdeu o contexto gráfico. Recarregue para voltar ao último salvamento.'),
        [button(this.t('Reload', 'Recarregar'), () => location.reload(), 'primary')])
    })
    if (this.draft) {
      const script = read(draftKey)
      const result = script && validateStory(script)
      if (result?.ok) this.script = script
      else {
        this.problem(this.t('Draft unavailable', 'Rascunho indisponível'),
          this.t('Check this draft at the story desk before entering the district.', 'Confira o rascunho na mesa de roteiros antes de entrar no bairro.'),
          [button(this.t('Open the desk', 'Abrir a mesa'), () => location.assign('/Story/editor.html'), 'primary'),
            button(this.t('Play the original', 'Jogar a versão original'), () => location.assign('/'), 'quiet')])
        return
      }
    }
    if (this.practice) {
      const wake=()=>this.sound.begin(this.level)
      window.addEventListener('pointerdown',wake,{once:true})
      window.addEventListener('keydown',wake,{once:true})
      this.begin({})
    } else this.open('home')
    requestAnimationFrame(this.frame)
  }

  modal() { return this.notes?.active || this.grade?.active || Boolean(document.querySelector('dialog[open]')) }
  get level() { return this.prefs.muted ? 0 : this.prefs.volume }

  preference(name, value) {
    this.prefs[name] = value
    if (name === 'volume' && value) this.prefs.muted = false
    if (!this.practice) write(preferencesKey, this.prefs)
    if (name === 'volume') this.updateAudio()
    if (name === 'largeText') document.body.classList.toggle('large', value)
    if (this.stage) {
      if (name === 'resolution') { this.stage.resolution = value; this.stage.resize() }
      if (name === 'motion' || name === 'fov') this.preferencesToStage()
      this.needsRender = true
    }
  }

  preferencesToStage() {
    this.stage.options.fov = this.prefs.fov
    this.stage.options.bob = this.prefs.motion
    this.stage.options.shake = this.prefs.motion * .76
  }

  defaults() {
    const lang = this.lang
    this.prefs = { ...initial, lang }
    this.preference('volume', this.prefs.volume)
    this.preference('resolution', this.prefs.resolution)
    if (this.stage) this.preferencesToStage()
    this.draw()
  }

  language() {
    this.lang = this.lang === 'pt' ? 'en' : 'pt'
    this.preference('lang', this.lang)
    this.hud.create()
    this.draw()
  }

  updateAudio() { this.sound.set(this.c && !document.hidden ? this.level : 0) }

  mute() {
    this.preference('muted', !this.prefs.muted)
    if (!this.prefs.volume && !this.prefs.muted) this.preference('volume', .55)
    this.updateAudio()
    this.draw()
  }

  message(text, length = 2600) {
    const out = get('announcer')
    out.textContent = text
    clearTimeout(this.messageTimer)
    if (text) this.messageTimer = setTimeout(() => { out.textContent = '' }, length)
  }

  error(text) {
    const node = get('alert')
    node.hidden = false
    node.textContent = text
    clearTimeout(this.errorTimer)
    this.errorTimer = setTimeout(() => { node.hidden = true }, 4800)
  }

  clean() {
    this.display?.hide()
    for (const cleanup of this.cleanup.splice(0)) cleanup()
    this.ui.replaceChildren()
    this.ui.scrollTop = 0
  }

  problem(head, text, actions) {
    this.notes?.close()
    this.screen = 'problem'
    this.clean()
    document.body.dataset.screen = 'problem'
    document.body.classList.add('title-screen')
    this.hud.root.hidden = true
    this.ui.append(block('loading', label('Constantinople 1150'), title(head), copy(text), block('row', actions)))
  }

  draw() {
    this.clean()
    this.weatherEditor = null
    document.documentElement.lang = this.lang === 'pt' ? 'pt-BR' : 'en'
    document.title = this.l(this.script.title) + ' · ' + this.t('Constantinople', 'Constantinopla') + ' 1150'
    document.body.classList.toggle('large', this.prefs.largeText)
    document.body.classList.toggle('title-screen', !this.c || titleScreens.has(this.screen))
    document.body.dataset.screen = this.screen
    this.hud.root.hidden = this.screen !== 'play'
    if (this.screen === 'play') {
      this.canvas.focus({ preventScroll: true })
      this.hud.update()
    } else if (pages[this.screen]) {
      this.ui.append(pages[this.screen](this))
    }
    this.needsRender = true
  }

  open(screen) {
    if (screen!=='talk') this.stopWater()
    this.controls.clear()
    if (this.c && this.screen === 'play' && screen !== 'play') {
      this.c.stop()
      this.persist()
    }
    if (screen === 'home') this.selectNew = false
    if (screen === 'lessons') this.lesson = null
    if (screen === 'wardrobe') {
      this.dressing = { back: this.screen, equipment: { ...this.c.game.equipment }, cloth: this.c.cloth, drawn: true }
    } else this.dressing = null
    if (screen === 'pack' && !['specimen', 'wardrobe'].includes(this.screen)) { this.bag = 'inventory'; this.item = null }
    if (screen !== 'play') this.hiddenHud = false
    this.screen = screen
    this.message('')
    this.draw()
  }

  play() {
    this.speaker = this.dialogue = null
    this.mapChoice = null
    this.result = null
    this.open('play')
    this.persist()
  }

  back() {
    switch (this.screen) {
      case 'home': case 'loading': case 'problem': return
      case 'play': return this.open('pause')
        case 'roller': return this.open('loom')
      case 'specimen': return this.open(this.previous || 'pack')
      case 'wardrobe': return this.open(this.dressing?.back || 'character')
      case 'lessons': return this.open('character')
      case 'result': return this.endBout()
      case 'replace': return this.open('slots')
      case 'offer': return this.open('talk')
      case 'help': case 'settings': if (this.c) return this.open('pause'); break
    }
    if (this.c) this.play()
    else this.open('home')
  }

  async leave() {
    if (!this.persist()) {
      const t = this.t
      this.problem(t('Progress is still in memory', 'O progresso ainda está na memória'),
        t('This browser could not write to the save slot. You can resume or return to the title without saving.',
          'O navegador não conseguiu gravar o progresso. Continue jogando ou volte ao início sem salvar.'),
        [button(t('Resume', 'Continuar'), () => this.play(), 'primary'),
          button(t('Leave unsaved', 'Sair sem salvar'), () => this.home(), 'quiet')])
    } else this.home()
  }

  home() {
    if (this.practice) return location.assign('/?lang='+this.lang)
    this.c = null
    this.notes?.dispose()
    this.notes = null
    this.grade?.dispose()
    this.grade = null
    this.dialogue = this.speaker = null
    this.updateAudio()
    this.open('home')
  }

  newJourney() {
    this.selectNew = true
    const free = this.archive.list().find(record => record.empty)
    if (free) {
      this.slot = free.slot
      this.open('origin')
    } else this.open('slots')
  }

  replay(url) {
    if (!this.practice || url.origin!==location.origin || url.pathname!==location.pathname) return
    history.replaceState(null,'',url)
    for (const k of [...query.keys()]) query.delete(k)
    for (const [k,v] of url.searchParams) query.set(k,v)
    this.begin({})
  }

  continue() {
    const slot = this.archive.contents(this.archive.latest) ? this.archive.latest : this.archive.list().find(r => !r.empty)?.slot
    if (slot !== undefined) this.begin({ slot, saved: this.archive.contents(slot) })
    else this.newJourney()
  }

  async begin({ slot, build, saved, recovered = false }) {
    if (this.screen === 'loading') return
    this.sound.knocks.silence()
    const t = this.t
    this.open('loading')
    this.slot = slot
    this.warning = false
    if (!this.practice) this.archive.open(slot)
    const update = progress => {
      const bar = this.ui.querySelector('progress')
      if (!bar) return
      bar.value = progress
      this.ui.querySelector('.load-note').textContent = (progress < .68 ?
        t('Preparing people and materials', 'Preparando pessoas e materiais') :
        t('Opening the streets', 'Abrindo as ruas')) + '  ·  ' + Math.round(100 * progress) + '%'
    }
    try {
      if (!this.practice) this.sound.begin(this.level)
      this.world ||= await districtData()
      let next
      try {
        const emit = event => this.event(event)
        if (this.waterTrial) {
          const {waterTrial}=await import('../Engine/water-practice.mjs')
          this.fieldDesk=(await import('./water-lab.mjs')).fieldDesk
          next=waterTrial(this.world,query,emit)
        } else if (this.staffTrial) {
          next=new Campaign({...this.world,emit})
          next.travel(next.opponent)
          next.view.first=query.get('first')==='1'
          if (Object.hasOwn(times(t),query.get('hour'))) next.hour=query.get('hour')
          if (!next.practise({match:query.get('match')==='1',tempo:Number(query.get('tempo')||1)}))
            throw Error('No clear paving for the lesson')
          this.fieldDesk=(await import('./staff-lab.mjs')).fieldDesk
        } else if (this.loomTrial) {
          const {bandTrial}=await import('../Engine/band-practice.mjs')
          next=bandTrial(this.world,query,emit)
          this.fieldDesk=app=>{
            const site=app.c.sites.loom
            if (app.c.nearby()===site || app.c.travel(site)) app.open('loom')
          }
        } else if (this.practice) {
          const {letterTrial}=await import('../Engine/letter-practice.mjs')
          this.fieldDesk=(await import('./letter-lab.mjs')).fieldDesk
          next=letterTrial(this.world,query,emit)
        } else next = new Campaign({ ...this.world, script: this.script, saved, build, emit })
      } catch (error) {
        if (!saved) throw error
        const backup = !recovered && this.archive.contents(slot, true)
        return this.problem(t('This save cannot open', 'Não foi possível abrir o jogo'),
          t('The script, position or inventory did not pass validation. The original is still in this browser.',
            'O roteiro, a posição ou o inventário não passaram na validação. O original foi preservado neste navegador.'),
          [backup && button(t('Try the previous save', 'Tentar salvamento anterior'), () => this.begin({ slot, saved: backup, recovered: true }), 'primary'),
            button(t('Back to title', 'Voltar ao início'), () => this.home(), 'secondary')])
      }
      if (this.stage && this.stage.profile !== this.prefs.profile) {
        this.display?.release()
        this.display = null
        this.stage.release()
        this.stage = null
      }
      if (!this.stage) {
        this.stage = new Stage(this.canvas, this.prefs)
        await this.stage.load(this.world, update)
        this.stage.lighting.setAtmosphere(query.get('atmosphere'))
        await this.stage.rain.set(readWeather(query))
        this.stage.portraits.read(query)
        this.stage.cast.onLanding = (speed, weapon) => this.sound.wood(speed > 4.2, weapon === 'sword')
      } else this.stage.resize()
      this.preferencesToStage()
      if (this.staffTrial && !this.stage.cast.staffReady) {
        return this.problem(t('Staff movements missing','Faltam os movimentos de bastão'),
          t('Run Develop.cmd PrepareRPG to update both partners and the first-person rig.',
            'Execute Develop.cmd PrepareRPG para atualizar os dois parceiros e os braços em primeira pessoa.'),
          [button(t('Back to title','Voltar ao início'),()=>this.home(),'primary')])
      }
      if (next.table.link) await this.stage.cast.exchange()
      await this.stage.enter(next, update)
      this.c = next
      this.notes?.dispose()
      this.notes = mountMargins({
        book: next.notebook,
        getLanguage: () => this.lang,
        getStory: () => next.story,
        onFocus: opened => {
          this.controls.clear()
          if (opened) {
            next.stop()
            this.message('')
          } else if (this.screen === 'play' && this.c === next) {
            this.canvas.focus({ preventScroll: true })
            this.hud.update()
          }
        },
        onMap: marker => {
          this.mapChoice = marker.id
          this.open('map')
        },
        onSave: state => {
          if (state.found.includes(next.observation?.id)) next.observation = null
          this.persist(true)
        }
      })
      this.grade?.dispose()
      this.grade = mountGrade({
        stage: this.stage,
        getLanguage: () => this.lang,
        getHour: () => this.c.hour,
        setHour: hour => { this.c.hour = hour },
        redraw: () => this.stage.paint(this.c, 0),
        onFocus: opened => {
          this.controls.clear()
          if (!opened && this.c) this.draw()
        },
        onChange: () => this.persist()
      })
      this.dialogue = this.speaker = this.result = null
      this.timeLast = performance.now()
      this.frames.length = 0
      this.open('play')
      this.updateAudio()
      if (this.practice && query.get('desk')==='1') this.fieldDesk(this)
      if (this.stage.rain.error) this.error(t('Weather unavailable. Run Develop.cmd PrepareRPG.',
        'Clima indisponível. Execute Develop.cmd PrepareRPG.'))
      this.persist(false, recovered)
      if (next.water.damaged) this.error(t('The water enquiry could not be read. Ask Zoe again.',
        'Não foi possível ler a investigação da água. Pergunte de novo a Zoé.'))
      else if (next.band.damaged) this.error(t('The loom draft could not be read. Your journey is intact.',
        'Não foi possível recuperar o desenho do tear. Sua jornada está intacta.'))
      else if (next.household.damaged) this.error(t('The evening visit could not be read. The repair is intact.',
        'Não foi possível recuperar a visita. O conserto foi preservado.'))
      if (next.notesDamaged) this.error(t('The city notes could not be restored. Your journey is intact.',
        'Não foi possível recuperar as notas da cidade. Sua jornada está intacta.'))
      if (next.fighting) this.message(t('Bout resumed. Hold X to guard.', 'Duelo retomado. Segure X para defender.'))
      else if (next.table.interrupted || next.knock.interrupted) this.message(this.l(next.lead.noticed),5200)
    } catch (error) {
      console.error(error)
      this.notes?.dispose()
      this.notes = null
      this.grade?.dispose()
      this.grade = null
      this.c = null
      this.updateAudio()
      this.stage?.release()
      this.stage = null
      this.problem(t('The district could not open', 'Não foi possível abrir o bairro'),
        t('Check WebGL 2 and run Develop.cmd PrepareRPG. ', 'Verifique o WebGL 2 e rode Develop.cmd PrepareRPG. ') + error.message,
        [button(t('Try Light detail', 'Tentar detalhes leves'), () => {
          this.preference('profile', 'light')
          this.begin({ slot, build, saved, recovered })
        }, 'primary'), button(t('Back to title', 'Voltar ao início'), () => this.home(), 'quiet')])
    }
  }

  persist(indicate = false, preserve = false) {
    if (this.practice) { this.savedSeconds=0; return true }
    if (!this.c || this.screen === 'loading') return true
    let ok = false
    try {
      ok = this.archive.put(this.c.encode(), preserve)
    } catch (error) { console.warn(error.message) }
    if (ok) {
      this.savedSeconds = 0
      if (indicate) this.hud.saved()
    } else if (!this.warning) {
      this.warning = true
      this.error(this.archive.conflict ? this.t('Another tab changed this journey. Saving paused.', 'Outra aba alterou a jornada. Salvamento pausado.') :
        this.t('This browser cannot save your progress.', 'O navegador não conseguiu salvar o progresso.'))
    }
    return ok
  }

  stageState() {
    const scene = this.screen === 'specimen' ? this.previous : this.screen
    const water=scene==='talk' && this.dialogue?.node?.startsWith('water.') ? this.waterState() : null
    return { playing: scene === 'play', lang: this.lang, direction, speaker: conversations.has(scene) ? this.speaker : null, conversation: this.dialogue,
      water,roller:scene==='roller' ? this.roller : null, result: scene === 'result' ? this.c.lastDuel : null }
  }

  frame(now) {
    const dt = Math.max(0, Math.min(.12, (now - this.timeLast) / 1000))
    this.timeLast = now
    if (this.stage && this.c && !document.hidden && !this.modal() && this.screen !== 'problem') {
      const active = this.screen === 'play'
      if (active) {
        const input = this.controls.poll(dt)
        if (this.screen === 'play') this.c.step(dt, input)
        this.savedSeconds += dt
        if (this.savedSeconds > 19 && !this.c.fighting) this.persist()
        if (dt > 0) {
          this.frames.push(dt * 1000)
          if (this.frames.length > 180) this.frames.shift()
        }
      }
      const animated = active || conversations.has(this.screen) || this.screen === 'result' ||
        this.screen === 'dev' || this.screen === 'roller'
      this.idleTimer += dt
      if (animated || this.needsRender || (this.stage.district.dirty && this.idleTimer > .12)) {
        this.stage.paint(this.c, animated ? dt : 0, this.stageState())
        this.idleTimer = 0
        this.needsRender = false
      }
      if (active && this.screen === 'play') this.hud.update()
      this.display?.paint(dt)
      this.weatherEditor?.refresh()
      this.sound.update(this.c, dt, !active, this.stage.rain.sound)
    }
    requestAnimationFrame(this.frame)
  }

  performanceText() {
    const sorted = this.frames.slice().sort((a, b) => a - b)
    const med = sorted[Math.floor(sorted.length / 2)]
    return med ? med.toFixed(1) + ' ms · ' + Math.round(1000 / med) + ' FPS' : '—'
  }

  command(action) {
    if (!this.c) return
    const managed = !this.c.fighting && action.type !== 'duel'
    const result = this.c.action(action)
    if (!result.ok) {
      if (result.reason !== 'busy') this.message(this.l(catalog.messages[result.reason]), 1200)
      return
    }
    if (managed) {
      if (action.type === 'rest') {
        this.play()
        this.message(this.t('Rested. Health and stamina restored.', 'Descansou. Vida e fôlego restaurados.'))
      } else {
        this.draw()
        this.persist(true)
      }
    }
  }

  event(event) {
    const { t, c } = this
    if (!c) return
    if (event.type==='staff' && c.lesson && this.stage) {
      const at=event.actor==='player'?c.player:c.opponent
      event.pan=c.view.first?0:Math.max(-1,Math.min(1,this.stage.project(at,1.25).x*2-1))
    }
    if (event.type==='staffRecord') this.persist()
    this.sound.event(event)
    this.stage?.impact(event)
    this.hud.flash(event)
    switch (event.type) {
      case 'duelStart':
        this.dialogue = this.speaker = null
        this.play()
        this.message(t('Guard with X as the staff falls. Dodge with Space.', 'Defenda com X ao cair o golpe. Esquive-se com Espaço.'))
        break
      case 'duelEnd':
        this.open('result')
        this.persist()
        break
      case 'arrive':
        this.message(this.l(c.target?.place), 1600)
        break
      case 'knock':
      case 'table':
        this.controls.clear()
        this.persist(true)
        this.message(this.l(event.text),4100)
        break
      case 'basket':
      case 'quay':
        this.persist()
        this.message(this.l(event.text), 6200)
        break
      case 'blocked':
        this.message(t('The path narrows. Move around the obstacle.', 'O caminho estreitou. Contorne o obstáculo.'))
        break
      case 'levelUp': this.message(t('New level · Spend a point with K', 'Novo nível · Melhore uma habilidade com K')); break
      case 'coins': this.message((event.delta > 0 ? '+' : '') + event.delta +
        (Math.abs(event.delta)===1 ? t(' coin',' moeda') : t(' coins',' moedas')), 1200); break
      case 'inventory': this.message((event.delta > 0 ? '+ ' : '− ') + this.l(catalog.items[event.id]?.name), 1400); break
      case 'journal': this.hud.saved(); break
    }
  }

  guard(held) {
    if (this.c?.encounter) return this.c.encounter.guard(held)
    if (!this.c?.fighting || this.c.game.duel.guarding === held) return
    this.command({ type: 'guard', held })
  }

  borrow(match=false) {
    if (this.stage.cast.staffReady && this.c.practise({match})) this.play()
    else this.error(this.t('The paving must be clear and both staffs ready.', 'O chão deve estar livre e os bastões prontos.'))
  }

  returnStaff() {
    if (!this.c.lesson) return
    if (this.staffTrial) return this.home()
    this.c.leaveIntervention()
    this.play()
  }

  study() {
    if (!this.notes || this.c.fighting || this.c.intervening || this.modal()) return
    const mark = this.screen === 'play' && this.notes.nearest(this.c.player)
    if (!mark) return this.notes.openJournal()
    if (mark.found && this.c.observation?.id === mark.id) this.c.observation = null
    return this.notes.open(mark.id)
  }

  interact() {
    if (this.c.encounter) return this.c.encounter.call()
    if (this.c.quay.active) return this.open('journal')
    const site = this.c.nearby()
    if (!site) {
      if (this.c.target) this.message(this.t('Walk closer or press F to follow the route.', 'Chegue mais perto ou pressione F para seguir a rota.'))
      return
    }
    this.c.visited.add(site.id)
    if (site.kind==='loom') return this.open('loom')
    this.speaker = site
    this.dialogue = null
    if (site.kind === 'trade') return this.shop(site)
    if (site.kind === 'errand') {
      this.dialogue = this.c.basket.talk(site.id,this.c.player)
      if (!this.dialogue) return this.pottery()
    } else this.dialogue = this.c.speak(site.id)
    if (this.dialogue?.cue) this.replayWater()
    this.open('talk')
  }

  stopWater() {
    this.sound.water.silence()
    this.waterStart=null
    this.bottom=false
  }

  replayWater() {
    this.stopWater()
    const cue=this.dialogue?.cue
    if (!cue) return
    this.waterStart=performance.now()
    this.sound.water.play(cue)
  }

  waterState() {
    const {cue,phase,choice}=this.dialogue
    const time=this.waterStart==null ? 0 : (performance.now()-this.waterStart)/1000
    const beat=waterBeat(cue,time)
    const caption=get('water-caption')
    const words=this.l(beat.caption)
    if (caption && caption.textContent!==words) caption.textContent=words
    return {cue,time,beat,phase,choice,bottom:this.bottom}
  }

  pottery() {
    this.dialogue = this.lastLoad = null
    this.packing = 0
    this.open('errand')
  }

  reply(node, id) {
    const c = this.c
    const prior = c.status.stage
    const previous = c.game.level
    const third = c.knock?.letters.length === 2 && node.startsWith('knock.reply.')
    const result = c.choose(node, id)
    if (!result.ok) { this.error(this.l(result.reason)); return }
    if (third && c.knock.repeat) this.sound.knocks.play(c.knock.outcome.id)
    if (id === 'round' && node.startsWith('knock.done.')) this.sound.knocks.play('neighbour')
    this.persist(true)
    if (c.fighting) return
    if (result.basket && c.table.link) this.stage.cast.exchange().catch(() => {
      this.error(this.t('Refresh the cast with Develop.cmd PrepareRPG.', 'Atualize o elenco com Develop.cmd PrepareRPG.'))
    })
    if (c.status.complete && !result.quay && !result.basket && !result.table && !result.knock && !result.household && !result.water) {
      this.open('ending')
      return
    }
    if (result.dialogue) {
      this.dialogue=result.dialogue
      if (result.water) this.replayWater()
      this.draw()
    }
    else this.play()
    if (c.game.level > previous) this.message(this.t('New level · Train with K', 'Novo nível · Treine com K'))
    else if ((result.basket || result.table) && !result.dialogue && !c.basket.active && !c.encounter)
      this.message(this.l(c.lead.objective), 4100)
    else if (result.quay && !result.dialogue && c.lead?.evidence) this.message(this.l(c.lead.evidence), 5400)
    else if (prior !== c.status.stage && !result.dialogue) this.message(this.l(c.status.objective), 3200)
  }

  carry(choice, old) {
    const result = this.c.carry(this.speaker.id, choice, this.packing)
    if (!result.ok) return this.error(this.l(catalog.messages[result.reason]))
    this.packing = result.packing
    this.lastLoad = old
    if (result.events.length) {
      const job = this.c.commission(this.speaker.id, this.lang)
      if (job.next) {
        this.play()
        this.message(job.objective, 3900)
        return
      }
      this.persist(true)
    }
    this.draw()
  }

  shop(site) {
    this.dialogue = null
    this.bag = 'buy'
    this.item = null
    this.speaker = site
    this.open('shop')
  }

  readyBout(id) { this.boutId = id; this.open('offer') }

  endBout() {
    const c = this.c
    c.returnToMark()
    if (c.afterBout) {
      this.speaker = c.opponent
      this.dialogue = c.afterBout
      c.afterBout = null
      this.open('talk')
    } else this.play()
  }

  jump(site) {
    if (!this.c.travel(site)) return this.error(this.t('No safe landing here.', 'Não há um ponto seguro.'))
    this.play()
    this.message(this.l(site.place || site.name))
  }

  follow() {
    if (this.c.fighting || this.c.encounter) return
    if (this.c.quay.active) { this.c.faceClerk(); return }
    if (this.c.guide) { this.c.stop(); return }
    if (this.c.nearby() === this.c.target && this.c.target) { this.interact(); return }
    if (!this.c.follow()) this.open('map')
  }

  view() {
    this.c.view.first = !this.c.view.first
    this.needsRender = true
  }

  drawWeapon() {
    if (this.c.intervening) return
    this.c.weaponDrawn = !this.c.weaponDrawn
    this.message(this.c.weaponDrawn ? this.l(catalog.items[this.c.game.equipment.weapon].name) :
      this.t('Weapon put away', 'Arma guardada'), 1100)
  }

  cycleHour() {
    const names = times(this.t), order = Object.keys(names)
    this.c.hour = order[(order.indexOf(this.c.hour) + 1) % order.length]
    this.message(names[this.c.hour], 1600)
  }

  examine(id, name) {
    this.prop = id
    this.propLabel = name
    this.previous = this.screen
    this.open('specimen')
  }

  garment(id) {
    return ['armor', 'accessory'].includes(catalog.items[id]?.slot)
  }

  hasPreview(id) {
    return !!this.stage?.cast?.library.loaded.has(this.garment(id) ? 'player' : id)
  }

  preview(where, id) {
    const stage = this.stage
    if (!this.hasPreview(id)) return
    this.display ||= new Display()
    if (this.garment(id)) {
      const item = catalog.items[id]
      const equipment = { ...this.c.game.equipment, [item.slot]: id, weapon: null }
      this.display.showPlayer(where, stage.cast.library, this.l(item.name), equipment, this.c.cloth, this.prefs.motion > 0)
      return
    }
    this.display.show(where, stage.cast.library, id, this.l(stage.cast.library.assets[id]?.name), this.screen !== 'specimen' && this.prefs.motion > 0)
  }
}

const game = new Game()
if (query.has('inspect')) window.chronicle = game

import { block, button, el, icon, key, line, symbol } from './elements.mjs'
import { angleGap, bearing, clamp, distance } from '../Engine/ground.mjs'
import { chapterId } from '../Engine/campaign.mjs'
import { catalog } from '../Systems/index.mjs'
import { QuayMeter } from './quay.mjs'
import { BasketWatch } from './basket.mjs'
import { ExchangeMeter } from './exchange.mjs'
import { LetterMeter } from './courier.mjs'
import { StaffLesson } from './measure.mjs'

const set = (node, text) => { if (node.textContent !== String(text)) node.textContent = text }

function gauge(name, style) {
  const bar = line('fill'), amount = line('amount')
  const row = block('gauge ' + style, line('track', bar), amount)
  row.setAttribute('role', 'meter')
  row.setAttribute('aria-label', name)
  let last = ''
  function update(current, max) {
    const value = Math.max(0, Math.ceil(current))
    const state = value + '/' + max
    if (last === state) return
    last = state
    bar.style.transform = 'scaleX(' + clamp(current / max, 0, 1) + ')'
    row.setAttribute('aria-valuenow', value)
    row.setAttribute('aria-valuemax', max)
    set(amount, value)
  }
  return { row, update }
}

export class HUD {
  constructor(app, root) {
    this.app = app
    this.root = root
    this.create()
  }

  create() {
    const app = this.app, { t } = app
    this.chapter = line('chapter')
    this.current = line('current')
    this.quest = button(block('quest-body', this.chapter, this.current), () => app.open('journal'), 'quest-link', {
      glyph: 'journal', id: 'journal'
    })
    this.follow = button(t('Follow', 'Seguir'), () => app.follow(), 'follow-link', { hint: 'F', id: 'follow' })
    this.trail = new QuayMeter(app)
    this.basket = new BasketWatch(app)
    this.exchange = new ExchangeMeter(app)
    this.letter = new LetterMeter(app)
    this.lesson = new StaffLesson(app)
    this.practice = app.practice ? button(t('Rehearsal · no save','Ensaio · sem salvar'),
      ()=>app.fieldDesk?.(app),'practice-flag',{id:'practice',hint:'F4'}) : null
    this.objective = block('objective', this.quest, this.trail.node, this.basket.node, this.exchange.bowl, this.follow)
    this.arrow = line('arrow-distance')
    this.waypoint = button(this.arrow, () => app.follow(), 'waypoint', { id: 'waypoint' })
    this.waypoint.prepend(icon('pin', 29))
    this.hp = gauge(t('Health', 'Vida'), 'health')
    this.stamina = gauge(t('Stamina', 'Fôlego'), 'breath')
    this.level = line('level-mark')
    this.resource = block('vitals', this.level, block('gauges', this.hp.row, this.stamina.row))
    this.nav = block('game-nav',
      button(t('Pack', 'Bolsa'), () => app.open('pack'), 'nav-command', { glyph: 'pack', hint: 'I', id: 'pack' }),
      button(t('Map', 'Mapa'), () => app.open('map'), 'nav-command', { glyph: 'map', hint: 'M', id: 'map' }),
      symbol('eye', t('View · V', 'Visão · V'), () => app.view()))
    this.pause = symbol('pause', t('Pause', 'Pausa'), () => app.open('pause'), 'game-pause')
    this.action = button('', () => app.interact(), 'interact', { hint: 'E', id: 'interact' })
    this.study = button('', () => app.study(), 'interact study', { hint: 'R', id: 'study' })
    this.study.setAttribute('aria-keyshortcuts', 'R')
    this.help = button(t('Controls', 'Controles'), () => app.open('help'), 'help-call', { hint: 'H' })
    this.reticle = line('reticle')
    this.enemy = gauge(t('Opponent', 'Oponente'), 'enemy')
    this.move = line('move-state')
    this.foeName = line('opponent-name')
    this.timing = line('timing-inner')
    this.enemyBar = block('enemy-bar', this.foeName, this.enemy.row, block('timing', this.timing), this.move)
    this.feedback = block('hit-text')
    this.hit = block('hit')
    this.duelActions = block('combat-actions')
    for (const [id, name, shortcut] of [
      ['attack', t('Strike', 'Golpe'), 'Z'], ['guard', t('Guard', 'Defesa'), 'X'],
      ['heavy', t('Heavy', 'Forte'), 'C'], ['dodge', t('Dodge', 'Esquiva'), 'Space']
    ]) {
      const hold = id === 'guard'
      const cmd = button(name, hold ? null : () => app.command({ type: id }), 'nav-command', { hint: shortcut, id })
      if (hold) {
        cmd.onpointerdown = e => { cmd.setPointerCapture(e.pointerId); app.guard(true) }
        cmd.onlostpointercapture = () => app.guard(false)
      }
      this.duelActions.append(cmd)
    }
    this.touch = block('thumb-controls')
    const stick = block('stick', line())
    const adjust = e => {
      if (!stick.hasPointerCapture(e.pointerId)) return
      const b = stick.getBoundingClientRect()
      const x = (e.clientX - b.x - b.width / 2) / (b.width * .33)
      const y = (e.clientY - b.y - b.height / 2) / (b.height * .33)
      const length = Math.max(1, Math.hypot(x, y))
      app.controls.joy = { ahead: -y / length, right: x / length, sprint: length > 1.26 }
      stick.firstChild.style.transform = `translate(${x / length * 35}px,${y / length * 35}px)`
    }
    stick.onpointerdown = e => { stick.setPointerCapture(e.pointerId); adjust(e) }
    stick.onpointermove = adjust
    stick.onlostpointercapture = () => { app.controls.joy = {}; stick.firstChild.style.transform = '' }
    this.touch.append(stick)
    this.save = line('saving', icon('check', 15), t('Saved', 'Salvo'))
    this.root.replaceChildren(this.hit, this.objective, this.waypoint, this.reticle, this.resource, this.touch,
      block('interactions', this.action, this.study), this.help, this.nav, this.pause, this.enemyBar, this.duelActions,
      this.exchange.indicator, this.exchange.commands, this.letter.node, this.lesson.node, this.feedback, this.save)
    this.save.hidden = this.feedback.hidden = this.hit.hidden = true
    if (this.practice) {
      if (app.loomTrial || app.waterTrial) this.practice.classList.add('loom-flag')
      this.root.append(this.practice)
    }
  }

  saved() {
    this.save.hidden = false
    clearTimeout(this.saveTimer)
    this.saveTimer = setTimeout(() => { this.save.hidden = true }, 1500)
  }

  flash(event) {
    const t = this.app.t
    if (!['hit', 'block', 'miss', 'parry'].includes(event.type)) return
    if (event.type === 'hit' && event.target === 'player') {
      this.hit.hidden = false
      clearTimeout(this.hitTimer)
      this.hitTimer = setTimeout(() => { this.hit.hidden = true }, 190)
    }
    const text = event.type === 'hit' ? (event.counter ? t('Counter ', 'Contra-ataque ') : '') + '−' + event.damage :
      event.type === 'block' ? t('Blocked', 'Defesa') : event.type === 'parry' ? t('Parried', 'Aparou') :
        event.reason === 'evaded' ? t('Dodged', 'Esquivou') : t('Miss', 'Errou')
    set(this.feedback, text)
    this.feedback.classList.toggle('ouch', event.target === 'player' && event.type === 'hit')
    this.feedback.hidden = false
    clearTimeout(this.flashTimer)
    this.flashTimer = setTimeout(() => { this.feedback.hidden = true }, 720)
  }

  update() {
    const a = this.app, { t, l, c } = a
    const stats = c.stats, fighting = c.fighting
    this.root.hidden = a.screen !== 'play' || a.hiddenHud
    if (this.root.hidden) return
    const minimal = !a.prefs.guidance
    const busy = fighting || !!c.encounter
    const passing=!!c.encounter?.pass
    if (this.practice) this.practice.hidden=a.waterTrial ? busy : a.loomTrial ? !c.band.ready || busy : passing || !c.encounter
    this.resource.hidden=passing || !!c.lesson
    this.lesson.update()
    this.root.classList.toggle('in-combat', busy)
    this.exchange.update()
    this.letter.update()
    this.hp.update(c.game.hp, stats.maxHp)
    this.stamina.update(c.game.stamina, stats.maxStamina)
    this.level.textContent = c.game.level
    this.touch.hidden = !a.prefs.touch || passing || !!c.lesson
    this.objective.hidden = busy || (minimal && !c.mustWalk) ||
      (c.basket.complete && !c.target)
    this.nav.hidden = busy
    this.reticle.hidden = !a.stage.first || !!c.encounter?.hand || !!c.lesson
    this.help.hidden = busy || minimal || c.time > 65
    this.duelActions.hidden = this.enemyBar.hidden = !fighting
    if (c.encounter) {
      this.waypoint.hidden = this.action.hidden = this.study.hidden = true
      if (c.encounter.type==='chase' && !c.encounter.pending && !minimal) {
        this.point(c.encounter.maria,2.03,'')
        this.waypoint.hidden = false
      }
      return
    }
    if (fighting) {
      this.waypoint.hidden = this.action.hidden = this.study.hidden = true
      this.enemy.update(stats.enemy.hp, stats.enemy.maxHp)
      const e = stats.enemy
      set(this.foeName, l(catalog.encounters[e.id].name))
      const cue = e.action === 'guard' ? t('Guard up · break with C', 'Defesa · rompa com C') :
        e.phase === 'windup' ? (e.action === 'heavy' ? t('Heavy swing', 'Golpe forte') : t('Strike', 'Golpe')) :
        stats.player.counter ? t('Counter now', 'Contra-ataque') :
        stats.player.parrying ? t('Ready to parry', 'Pronto para aparar') : ''
      set(this.move, cue)
      this.move.classList.toggle('opening', !!stats.player.counter)
      this.timing.style.transform = `scaleX(${e.phase === 'windup' ? clamp(e.elapsed / e.contact, 0, 1) : 0})`
      return
    }
    const chase = c.quay.observe(c.player)
    this.trail.update(chase)
    this.basket.update(c.basket.observe(c.player))
    const goal = chase?.clerk || c.target, nearest = c.nearby()
    const job = goal?.kind === 'errand' ? c.commission(goal.id, a.lang) : null
    const note = !chase && !c.intervening && a.notes?.nearest(c.player)
    const arrived = chase ? !chase.visible : c.observation ? !c.guide && note?.id === goal.id : goal === nearest
    const lead = c.lead && (chase || c.goals.includes(goal?.id))
    const loom=goal?.kind==='loom'
    const visit=c.lamp
    const water=c.waterLead?.target && c.waterLead.target===goal?.id ? c.waterLead : null
    const side=water && water.phase!=='offer' ? water : visit?.target && visit.target===goal?.id ? visit : water
    set(this.chapter, side ? l(side.title) : loom ? l(goal.title) : lead ? l(c.lead.title) : c.observation ? l(goal.title) :
      job ? job.title : chapterId(c.status.chapter) + '  ·  ' + l(c.status.title))
    set(this.current, side ? l(side.objective) : loom ? l(goal.objective) : chase ? t('Keep 8–14 m behind.', 'Fique de 8 a 14 m atrás.') : lead ? l(c.lead.objective) :
      c.observation ? l(goal.place) : job ? job.objective : c.tracked && goal ? l(goal.place || goal.name) : l(c.status.objective))
    this.action.hidden = !nearest
    if (nearest) set(this.action.querySelector('.action-label'), l(nearest.action) + (nearest.kind === 'errand' ? ' · ' + l(nearest.name) : ''))
    // Completed studies remain available with R. Leave the street quiet
    // after the first reading unless the player chose to revisit on the map.
    this.study.hidden = !note || !!c.guide || (note.found && c.observation?.id !== note.id) ||
      (minimal && !a.prefs.touch && !c.observation)
    if (!this.study.hidden) set(this.study.querySelector('.action-label'), l(note.action))
    this.follow.hidden = !goal || arrived
    set(this.follow.querySelector('.action-label'), chase ? t('Face the clerk', 'Olhar para o escrivão') :
      c.guide ? t('Stop walking', 'Parar') : t('Follow', 'Seguir'))
    this.waypoint.hidden = minimal || !goal || arrived
    if (!this.waypoint.hidden) this.point(goal,chase || goal.kind==='person'?2.06:1.64,
      Math.ceil(distance(c.player, goal)) + ' m')
  }

  point(goal,height,label) {
    const { c,stage } = this.app
    const pos = stage.project(goal,height)
    const behind = pos.behind
    const direction = Math.sign(angleGap(c.view.a, bearing(c.player, goal)))
    const px = behind ? (direction > 0 ? .955 : .045) : clamp(pos.x, .047, .953)
    const py = behind ? .45 : clamp(pos.y, .19, .75)
    this.waypoint.style.left = px * 100 + '%'
    this.waypoint.style.top = py * 100 + '%'
    this.waypoint.classList.toggle('behind', behind || Math.abs(px - pos.x) > .01)
    this.waypoint.style.setProperty('--turn', px > .5 ? '-90deg' : '90deg')
    set(this.arrow,label)
  }
}

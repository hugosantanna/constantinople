import { act, advance, apply, catalog, createGame, inspect, load, retune, save } from '../Systems/index.mjs'
import { choose, createStory, describe, resolveDuel, restoreStory, storyData, talk } from '../Story/index.mjs'
import { MarginBook } from '../Story/margin-book.mjs'
import { Quay } from '../Story/quay.mjs'
import { Basket } from '../Story/basket.mjs'
import { marketSites, marketAct, marketView } from '../Systems/market.mjs'
import { angleGap, approach, bearing, clamp, distance, offset, turn } from './ground.mjs'
import { Streets } from './streets.mjs'
import { cloth } from './outfit.mjs'
import { exchangeSites } from './exchange-sites.mjs'

const t = (en, pt) => ({ en, pt })
const commissions = new WeakMap()
export const services = {
  counter: {
    route: 'Bread', stop: 'Sale', kind: 'trade', name: t('Bread counter', 'Balcão de pães'),
    place: t('Bakery', 'Padaria'), action: t('Buy provisions', 'Comprar provisões'),
    stock: ['bread', 'figs']
  },
  market: {
    route: 'Exchange', stop: 'Stalls', kind: 'trade', name: t('Market stall', 'Banca do mercado'),
    place: t('The exchange', 'Mercado'), action: t('Trade equipment', 'Negociar equipamento'),
    stock: ['baton', 'staff', 'sword', 'wraps', 'sash', 'quilted', 'linen', 'figs', 'bread']
  }
}
const readPoint = (g, p, fallback = null) => {
  if (![p?.x, p?.y, p?.a].every(Number.isFinite) || Math.abs(p.a) > 1e4) return fallback
  const result = g.nearest(p.x, p.y, 1)
  return result ? { ...result, a: p.a } : fallback
}
export const language = value => value === 'pt' ? 'pt' : 'en'
export const chapterId = value => value === 'throw' ? 'II' : 'I'

export class Campaign {
  constructor({ data, ground, script = storyData, build = 'runner', saved, tuning, emit = () => {} }) {
    this.data = data
    this.ground = ground
    this.script = script
    this.emit = emit
    this.sites = {}
    for (const [id, desc] of Object.entries({ ...script.speakers, ...services })) {
      const mark = ground.stop(data.routes, desc.route, desc.stop)
      this.sites[id] = { ...desc, ...mark, id, home: { ...mark }, a: mark.a + Math.PI }
    }
    // The seller and Leon have distinct interaction radii on the colonnade.
    const stall = this.sites.market
    const relocated = this.openSpot(stall, 3.9, stall.home.a + Math.PI / 2)
    if (relocated) Object.assign(stall, relocated, { home: relocated })
    if (!commissions.has(data)) commissions.set(data, marketSites(data, ground))
    this.errand = commissions.get(data)
    for (const s of Object.values(this.errand || {})) {
      this.sites[s.id] = { ...s, kind: 'errand', home: s, place: s.name,
        action: t('Examine', 'Examinar') }
    }
    this.sites.leon.radius = .68
    this.people = Object.values(this.sites).filter(s => s.kind === 'person')
    Object.assign(this.sites,exchangeSites(data,ground,this.sites.leon.home))
    const start = ground.stop(data.routes, 'WalkFilm', 'Road')
    this.game = createGame(build, tuning)
    this.story = createStory()
    this.player = { ...start, a: bearing(start, this.sites.anna), radius: .71 }
    this.view = { a: this.player.a, pitch: -.12, first: false }
    this.visited = new Set()
    this.velocity = { x: 0, y: 0 }
    this.speed = 0
    this.time = 0
    this.hour = 'dawn'
    this.weaponDrawn = false
    this.cloth = 'original'
    this.guide = null
    this.tracked = null
    this.dodge = null
    this.afterBout = null
    this.lastDuel = null
    this.notebook = new MarginBook({ ground, routes: data.routes })
    this.observation = null
    const previous = saved ? this.restore(saved) : null
    if (data.residents) {
      this.street = new Streets(data.residents, ground)
      this.street.advance(0, this)
    }
    this.quay = new Quay({ story: this.story, game: this.game, ground, routes: data.routes,
      street: this.street, saved: previous?.quay })
    if (this.fighting && this.quay.active) throw Error('A bout cannot overlap the clerk’s walk')
    this.basket = new Basket({ quay:this.quay, sites:this.sites, street:this.street, ground, saved:previous?.basket })
    this.refresh()
  }

  get context() {
    return { game: this.game, data: this.script, apply }
  }

  get fighting() { return !!this.game.duel }
  get opponent() { return this.sites.leon }
  get notes() { return this.notebook.serialize() }
  set notes(saved) { this.notesDamaged = !this.notebook.restore(saved) }
  // A detour should never compete with a speaker, trade or job for the E key.
  get target() { return this.observation || this.goal }

  refresh() {
    this.status = describe(this.story, this.context)
    // The two opening chapters keep their own ending and history. A lead
    // from the quay can offer a new destination without reopening them.
    this.lead = this.basket.describe() ?? this.quay.describe()
    this.goals = this.lead?.targets ?? this.status.markers.map(m => m.id)
    this.stats = inspect(this.game)
    if (!this.sites[this.tracked]) this.tracked = null
    this.goal = this.sites[this.tracked || this.goals[0]] || null
  }

  encode() {
    return JSON.stringify({
      version: 1, savedAt: Date.now(), source: this.data.source, script: this.script.id,
      game: JSON.parse(save(this.game)), story: this.story, quay: this.quay.serialize(),
      basket: this.basket.serialize(),
      player: this.player, opponent: this.fighting ? { x: this.opponent.x, y: this.opponent.y, a: this.opponent.a } : null,
      view: this.view, visited: [...this.visited], hour: this.hour, time: this.time, tracked: this.tracked,
      notes: this.notes, observation: this.observation?.id ?? null, weaponDrawn: this.weaponDrawn, cloth: this.cloth
    })
  }

  restore(raw) {
    const saved = typeof raw === 'string' ? JSON.parse(raw) : raw
    if (saved?.version !== 1 || saved.script !== this.script.id) throw Error('Unknown campaign')
    this.game = load(saved.game)
    this.story = restoreStory(saved.story, this.context)
    if ((this.story.duel || null) !== (this.game.duel?.id === this.script.duel.id ? this.game.duel.id : null)) {
      throw Error('The duel does not match the story')
    }
    const player = readPoint(this.ground, saved.player)
    if (!player) throw Error('Invalid position')
    Object.assign(this.player, player)
    if (this.fighting) {
      const opponent = readPoint(this.ground, saved.opponent)
      if (!opponent || distance(opponent, player) > 18 || distance(opponent, this.opponent.home) > 16) {
        throw Error('Invalid arena')
      }
      Object.assign(this.opponent, opponent)
      // Physical guard input cannot be assumed to remain held after loading.
      if (this.game.duel.guarding) act(this.game, { type: 'guard', held: false })
    }
    if (Number.isFinite(saved.view?.a) && Math.abs(saved.view.a) < 1e4 && Number.isFinite(saved.view.pitch)) {
      this.view = { a: saved.view.a, pitch: clamp(saved.view.pitch, -1.1, 1.15), first: saved.view.first === true }
    }
    if (Array.isArray(saved.visited)) this.visited = new Set(saved.visited.filter(id => Object.hasOwn(this.sites, id)))
    if (['dawn', 'day', 'dusk', 'night'].includes(saved.hour)) this.hour = saved.hour
    if (Number.isFinite(saved.time)) this.time = clamp(saved.time, 0, 1e8)
    if (typeof saved.tracked === 'string' && Object.hasOwn(this.sites, saved.tracked)) this.tracked = saved.tracked
    this.notes = saved.notes ?? null
    this.observation = this.notebook.markers.find(site => site.id === saved.observation) ?? null
    this.weaponDrawn = saved.weaponDrawn === true
    this.cloth = cloth(saved.cloth)
    return saved
  }

  openSpot(p, radius = 1.55, a = p.a) {
    for (let i = 0; i < 24; i++) {
      const delta = Math.ceil(i / 2) * (i % 2 ? -1 : 1) * Math.PI / 12
      const q = offset(p, a + delta, radius)
      const pos = this.ground.nearest(q.x, q.y, .21)
      if (pos && this.ground.trace(p, pos) === 1) return { ...pos, a: bearing(pos, p) }
    }
    return null
  }

  // Assistance follows a surveyed path. It never skips a transaction,
  // chooses dialogue or advances a quest. Manual motion cancels it.
  plan(site = this.target) {
    if (!site || this.fighting || this.quay.active) return null
    const a = { x: this.player.x, y: this.player.y, z: this.player.z }
    return this.ground.path(a, { x: site.x, y: site.y, z: site.z })
  }

  follow(site = this.target) {
    if (this.fighting || !site) return false
    const points = this.plan(site)
    if (!points) return false
    if (site.kind === 'margin') this.observation = site
    else {
      this.observation = null
      this.tracked = site.id
      this.goal = site
    }
    this.guide = { points, index: 1, site, stalled: 0 }
    return true
  }

  travel(site) {
    if (this.fighting || this.quay.active || this.basket.active || !site) return false
    if (site.kind === 'margin') {
      // The survey position is a viewing spot, already on the walkable grid.
      // Offsetting it as for an actor can put the loom behind a wall.
      const mark = this.notebook.markers.find(m => m.id === site.id)
      if (!mark) return false
      this.observation = mark
      this.stop()
      Object.assign(this.player, mark.home)
      Object.assign(this.view, { a: mark.a, pitch: mark.pitch })
      this.emit({ type: 'travel', id: mark.id })
      return true
    }
    const p = this.openSpot(site, 1.65, site.home?.a + Math.PI || site.a || 0) || this.openSpot(site, .9)
    if (!p) return false
    this.stop()
    Object.assign(this.player, p)
    Object.assign(this.view, { a: p.a, pitch: -.08 })
    this.visited.add(site.id)
    this.observation = null
    this.tracked = null
    this.refresh()
    this.emit({ type: 'travel', id: site.id })
    return true
  }

  stop() {
    this.guide = null
    this.velocity.x = this.velocity.y = this.speed = 0
    if (this.game.duel?.guarding) this.action({ type: 'guard', held: false })
  }

  nearby(radius = 2.38) {
    if (this.fighting || this.quay.active) return null
    const p = this.player
    let best = null, score = Infinity
    for (const s of Object.values(this.sites)) {
      if (s.offstage) continue
      const d = distance(p, s)
      if (d > radius || this.ground.trace(p, s) < 1) continue
      const bias = 1 - Math.cos(bearing(p, s) - this.view.a)
      const rank = d + bias * .6 - (this.goal === s ? .57 : 0)
      if (rank < score) { best = s; score = rank }
    }
    return best
  }

  speak(id) {
    return this.basket.talk(id, this.player) ?? this.quay.talk(id) ?? talk(this.story, id, this.context)
  }

  commission(id, lang, packing = 0) {
    return marketView(this.game, id, lang, packing)
  }

  carry(id, choice, packing) {
    const result = marketAct(this.game, id, choice, packing)
    if (result.ok) {
      this.handle(result.events)
      if (result.events.some(e => e.type === 'market')) {
        this.observation = null
        this.tracked = this.commission(id, 'en').next
      }
      this.refresh()
    }
    return result
  }

  choose(node, choice) {
    const sequel = typeof node === 'string' && node.startsWith('quay.')
    const basket = typeof node === 'string' && node.startsWith('basket.')
    const result = basket ? this.basket.choose(node, choice, this.player) :
      sequel ? this.quay.choose(node, choice) : choose(this.story, node, choice, this.context)
    if (!result.ok) return result
    this.observation = this.tracked = null
    if (basket && this.basket.active) this.weaponDrawn = false
    if (sequel && this.quay.active) {
      this.stop()
      this.faceClerk()
    }
    this.handle(result.events)
    for (const effect of result.effects) {
      if (effect.type === 'duel') {
        if (!this.bout(effect.id).ok) throw Error('The agreed bout could not begin')
      } else this.emit(effect)
    }
    this.refresh()
    if (basket) return { ...result, basket:true }
    return sequel ? { ...result, quay: true } : result
  }

  faceClerk() {
    const watch = this.quay.observe(this.player)
    if (!watch?.visible) return false
    this.view.a = bearing(this.player, watch.clerk)
    this.view.pitch = -.08
    return true
  }

  leaveTrail() {
    const result = this.quay.breakOff()
    if (!result) return false
    this.stop()
    this.refresh()
    this.emit(result)
    return true
  }

  bout(id) {
    if (id === this.script.duel.id && this.story.duel !== id) return { ok: false, reason: 'invalid' }
    if (this.fighting || this.quay.active) return { ok: false, reason: 'combat' }
    const p = this.player, q = this.opponent
    const spot = this.openSpot(q.home, 2.55, bearing(q, p)) || this.openSpot(q.home, 1.9)
    if (!spot) return { ok: false, reason: 'invalid' }
    const result = act(this.game, { type: 'duel', id })
    if (!result.ok) return result
    this.stop()
    Object.assign(p, spot)
    Object.assign(q, q.home, { a: bearing(q.home, p) })
    this.view.a = p.a
    this.view.pitch = -.12
    this.dodge = null
    this.afterBout = null
    this.lastDuel = null
    this.refresh()
    this.handle(result.events)
    return result
  }

  action(command) {
    if (command.type === 'duel') return this.bout(command.id)
    const result = command.type === 'tune' ? retune(this.game, command.patch) : act(this.game, command)
    if (result.ok) {
      this.handle(result.events)
      this.stats = inspect(this.game)
    }
    return result
  }

  handle(events) {
    for (const event of events) {
      if (event.type === 'duelEnd') {
        this.lastDuel = { ...event, opponentWeapon: catalog.encounters[event.id].weapon }
        this.dodge = null
        this.opponent.speed = 0
        if (this.story.duel) {
          const result = resolveDuel(this.story, event.outcome, this.context)
          if (!result.ok) throw Error('Could not close the story bout')
          this.afterBout = result.dialogue
        }
        this.refresh()
      }
      this.emit(event)
    }
  }

  returnToMark() {
    const q = this.opponent
    if (distance(q, q.home) > .1) {
      Object.assign(q, q.home)
      if (distance(this.player, q) < .8) this.travel(q)
      q.a = bearing(q, this.player)
    }
  }

  moveGuide(dt) {
    const path = this.guide, p = this.player
    const { site, points } = path
    const detail = site.kind === 'margin'
    if (distance(p, site) < (detail ? .075 : 1.65) && this.ground.trace(p, site) === 1) {
      this.stop()
      p.a = this.view.a = detail ? site.a : bearing(p, site)
      this.view.pitch = detail ? site.pitch : -.085
      this.emit({ type: 'arrive', id: site.id })
      return
    }
    while (path.index < points.length - 1 && distance(p, points[path.index]) < .002) path.index++
    const goal = points[path.index]
    const dir = bearing(p, goal)
    const length = Math.min(this.stats.speed * dt, distance(p, goal))
    p.a = turn(p.a, dir, 14, dt)
    this.view.a = turn(this.view.a, dir, 5.3, dt)
    this.view.pitch = approach(this.view.pitch, -.115, 3, dt)
    const moved = this.ground.move(p, Math.cos(dir) * length, Math.sin(dir) * length)
    this.speed = moved / dt
    path.stalled = moved > .0001 ? 0 : path.stalled + dt
    if (path.stalled > .6) {
      this.stop()
      this.emit({ type: 'blocked' })
    }
  }

  movePlayer(dt, input) {
    const p = this.player, v = this.velocity, q = this.opponent
    const right = input.right || 0, ahead = input.ahead || 0
    if (right || ahead) this.guide = null
    if (this.guide) { this.moveGuide(dt); return false }
    const now = this.stats
    const da = Math.atan2(right, ahead)
    const a = this.view.a + da
    const magnitude = Math.min(1, Math.hypot(ahead, right))
    const sprint = !!(magnitude && input.sprint && now.canSprint)
    const speed = (sprint ? now.sprintSpeed : now.speed) * now.player.moveScale
    if (now.player.action === 'dodge') {
      this.dodge ??= magnitude ? a : p.a + Math.PI
      const thrust = 1.9 + 2.4 * Math.sin(now.player.progress * Math.PI)
      v.x = Math.cos(this.dodge) * thrust
      v.y = Math.sin(this.dodge) * thrust
    } else {
      if (this.dodge != null) v.x = v.y = 0
      this.dodge = null
      const rate = magnitude ? 13 : 23
      v.x = approach(v.x, Math.cos(a) * speed * magnitude, rate, dt)
      v.y = approach(v.y, Math.sin(a) * speed * magnitude, rate, dt)
    }
    const step = Math.hypot(v.x, v.y)
    const avoid = step >= .018 && this.street ? this.street.around(p, this.people) : this.people
    this.speed = step < .018 ? 0 : this.ground.move(p, v.x * dt, v.y * dt, avoid) / dt
    if (this.fighting) {
      const heading = bearing(p, q)
      this.view.a = turn(this.view.a, heading, 9, dt)
      p.a = turn(p.a, heading, now.player.phase === 'windup' ? 8 : 22, dt)
    } else if (magnitude || this.view.first) {
      p.a = this.view.first ? this.view.a : turn(p.a, a, 13, dt)
    }
    return sprint && this.speed > .05
  }

  moveOpponent(dt) {
    const p = this.player, q = this.opponent, enemy = this.stats.enemy
    const dir = bearing(q, p), gap = distance(p, q)
    q.a = turn(q.a, dir, enemy.phase === 'windup' ? 2.4 : enemy.phase === 'recovery' ? 1 : 9, dt)
    const velocity = gap > enemy.desiredDistance + .08 ? enemy.approachSpeed :
      gap < enemy.desiredDistance - .22 ? -enemy.retreatSpeed : 0
    q.speed = velocity ? this.ground.move(q, Math.cos(dir) * velocity * dt, Math.sin(dir) * velocity * dt, [p]) / dt : 0
    q.reverse = velocity < 0
    if (distance(q.home, p) > 8.8) this.action({ type: 'yield' })
  }

  step(dt, input = {}) {
    if (!(dt > 0) || !Number.isFinite(dt)) return
    if (dt > .04) {
      const n = Math.ceil(Math.min(dt, 1) * 50)
      for (let i = 0; i < n; i++) {
        const was = this.fighting
        this.step(Math.min(dt, 1) / n, input)
        if (was && !this.fighting) break
      }
      return
    }
    this.time += dt
    const p = this.player, q = this.opponent
    const observed = this.quay.advance(dt, p) ?? this.basket.advance(dt, p)
    if (observed) {
      this.refresh()
      this.emit(observed)
    }
    this.street?.advance(dt, this)
    const sprinting = this.movePlayer(dt, input)
    if (this.fighting) this.moveOpponent(dt)
    const facing = bearing(p, q)
    const ctx = this.fighting ? {
      distance: distance(p, q), facing: Math.abs(angleGap(p.a, facing)) < .93,
      enemyFacing: Math.abs(angleGap(q.a, facing + Math.PI)) < .78,
      lineOfSight: this.ground.trace(p, q) === 1
    } : {}
    const result = advance(this.game, dt, { ...ctx, sprinting, moving: this.speed > .05 })
    this.handle(result.events)
    this.stats = inspect(this.game)
    for (const s of Object.values(this.sites)) {
      if (s.offstage) continue
      const d = distance(p, s)
      if (d < 3.75 && !this.visited.has(s.id) && this.ground.trace(p, s) === 1) {
        this.visited.add(s.id)
        this.emit({ type: 'discover', id: s.id })
      }
      if (!this.fighting && s.kind === 'person') {
        s.a = turn(s.a, d < 4 ? bearing(s, p) : s.home.a + Math.PI, 3.7, dt)
      }
    }
  }
}

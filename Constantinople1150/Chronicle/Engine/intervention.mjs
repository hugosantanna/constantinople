import { brace, HZ } from '../Systems/index.mjs'
import { angleGap, bearing, clamp, distance, offset, turn } from './ground.mjs'
import { inLane } from './exchange-sites.mjs'

// Seconds, metres and radians. The charge is one planted stride. The two
// palms touch at .34 s, with the other .44 s reserved for weight transfer.
// See Characters/charge.py and the paired contact sheet for these measures.
export const shove = Object.freeze({
  spacing:.94, porter:.959, windup:1.05, lock:.743, contact:.34, duration:.78,
  stride:2.628042, speed:4.068176, reachAcross:.54, angle:.53, lateralSpeed:1.32, lateralStride:.68
})
export const chase = Object.freeze({ ready:.86, delay:.36, speed:3.7, catch:.98, call:1.72, help:.38 })
const tick = 1/HZ
const ease = t => t*t*(3 - 2*t)
const dot = (p,q,a) => (p.x-q.x)*Math.cos(a) + (p.y-q.y)*Math.sin(a)
const at = (point, dest, a) => Object.assign(point,{x:dest.x, y:dest.y, z:dest.z, a})
const mark = (action,elapsed,duration,contact=0) => ({action,elapsed,duration,contact})

function floor(ground,p) {
  const z = ground.height(p.x,p.y)
  if (z == null) throw Error('The exchange needs continuous paving')
  return {x:p.x,y:p.y,z}
}

function checkedRun(ground,points) {
  if (points.some(p=>!p)) throw Error('No route through the exchange')
  const path = [points[0]]
  for (const q of points.slice(1)) {
    const p = path.at(-1)
    if (ground.trace(p,q) === 1) path.push(q)
    else {
      const link = ground.path(p,q)
      if (!link) throw Error('No route to the alley')
      path.push(...link.slice(1))
    }
  }
  return path
}

// The messenger has to skirt the fabric stalls. The traveller can save
// distance by taking a diagonal across the square. The last turn is blind.
export function chaseLine(ground,sites,routes) {
  const origin = sites.leon.home
  const north = ground.stop(routes,'Exchange','North')
  const alley = ground.stop(routes,'Exchange','Houses')
  const a = bearing(origin,north)
  const run = distance(origin,alley)
  const points = [[9.02,-1.98],[11.93,-2.95],[14.3,-.82],[17.6,1.46],[run-.12,.79],[run+2.62,-.86]]
    .map(([x,y])=>inLane(ground,origin,a,x,y))
  return {a,points:checkedRun(ground,points)}
}

export class Intervention {
  constructor({ground,sites,player,game,view,routes,challenge}) {
    this.ground = ground
    this.player = player
    this.view = view
    this.game = game
    this.type = challenge.kind
    this.challenge = challenge
    this.petros = sites.petros
    this.maria = sites.maria
    this.leon = sites.leon
    this.origin = sites.leon.home
    this.elapsed = this.fraction = 0
    this.tick = this.frame = this.defenses = this.steps = 0
    this.press = this.pending = this.outcome = null
    this.held = false
    this.guardReady = this.playerSpeed = this.runnerSpeed = this.guardSpeed = this.lateral = 0
    this.events = []
    this.onset = null
    if (this.type === 'rush') {
      this.axis = bearing(this.origin,sites.changer)
      this.attacking = this.axis
      this.radius = 2.4
      this.sign = ['pair','water'].includes(challenge.favor) ? -1 : 1
      this.arc = 0
      this.target = this.leon
      at(player,this.radial(this.axis,this.radius),this.axis)
      at(this.petros,this.radial(this.axis,this.launch),this.axis+Math.PI)
      at(this.leon,this.origin,this.axis)
      this.view.a = player.a
      this.phase = 'ready'
    } else if (this.type === 'chase') {
      const {a,points} = chaseLine(ground,sites,routes)
      this.axis = a
      this.path = points
      this.index = 1
      this.total = points.slice(1).reduce((s,p,i)=>s+distance(points[i],p),0)
      this.covered = 0
      this.target = this.maria
      at(this.maria,points[0],bearing(points[0],points[1]))
      const start = inLane(ground,this.origin,a,1.12,-.5)
      if (!start) throw Error('No room for the pursuit')
      at(player,start,bearing(start,this.maria))
      this.view.a = player.a
      this.phase = 'ready'
    } else throw Error('Unknown intervention')
    this.view.pitch = this.type === 'rush' ? -.1 : -.16
  }

  get time() { return this.frame*tick }
  get launch() { return this.radius + shove.spacing + shove.stride }
  get warning() { return shove.windup + this.challenge.warning }
  get delay() { return chase.delay + this.challenge.lead }
  get gap() { return distance(this.player,this.type==='rush' ? this.petros : this.maria) }
  get running() { return this.type==='chase' && this.phase!=='ready' && !this.pending }

  radial(a,d) { return floor(this.ground,offset(this.origin,a,d)) }

  transition(phase) {
    this.phase = phase
    this.frame = 0
  }

  guard(held) {
    if (this.type !== 'rush' || this.held === held || this.outcome) return
    this.held = held
    if (!held) this.press = null
    else if (this.elapsed>=this.guardReady) {
      this.press = this.elapsed
      this.guardReady = this.elapsed + .36 + this.parryWindow
    } else this.press = -1
  }

  get parryWindow() { return this.stats?.parryWindow ?? this.game.tuning.parryWindow }

  // Called before ordinary movement, using the same stamina and sprint
  // settings as the street. Help with aiming still requires moving to catch up.
  steer(input,dt) {
    if (!this.running) return input
    if (input.catch) this.call()
    if (input.help && !this.pending) {
      const future = offset(this.maria,this.maria.a,Math.min(this.gap*.37,chase.help*this.runnerSpeed))
      this.view.a = turn(this.view.a,bearing(this.player,future),12,dt)
    }
    return input
  }

  call() {
    if (!this.running || this.gap > chase.call ||
        Math.abs(angleGap(this.view.a,bearing(this.player,this.maria)))>1.1 ||
        this.ground.trace(this.player,this.maria)<1) return false
    this.endRun('caught')
    return true
  }

  advance(dt, input, stats) {
    if (this.outcome || !Number.isFinite(dt) || dt<=0) return
    this.stats = stats
    if (typeof input.guard === 'boolean') this.guard(input.guard)
    this.fraction += dt
    while (!this.outcome && this.fraction + 1e-9 >= tick) {
      this.fraction -= tick
      this.elapsed = ++this.tick*tick
      this.frame++
      if (this.type === 'rush') this.interpose(input)
      else this.pursue()
    }
  }

  // A short arc keeps the player facing the guard. Its centre is Leon,
  // so the distance covered still depends on carried weight and agility.
  sidestep(input) {
    const before = this.arc, limit = .92
    const drive = clamp((input.right || 0),-1,1)
    const speed = shove.lateralSpeed * clamp(this.stats.speed/1.8,.75,1.23)
    this.arc = clamp(before + drive*speed*tick/this.radius,-limit,limit)
    this.playerSpeed = Math.abs(this.arc-before)*this.radius/tick
    if (this.playerSpeed>.001) {
      if (Math.sign(drive)!==this.stepping) this.lateral = 0
      this.stepping = Math.sign(drive)
      this.lateral += this.playerSpeed*tick
    }
    const a = this.axis+this.arc
    at(this.player,this.radial(a,this.radius),a)
  }

  interpose(input) {
    const p = this.player, q = this.petros
    const t = this.time
    this.guardSpeed = this.playerSpeed = 0
    // Once the guard reaches the traveller's arc, commit to that lane.
    // Sliding into the boresight from behind mustn't create a second hit.
    if (['ready','warning','recover'].includes(this.phase) ||
        this.phase==='rush' && !this.passed && distance(q,this.origin)>this.radius+shove.spacing)
      this.sidestep(input)
    if (this.phase === 'ready') {
      if (t >= .9) this.transition('warning')
    } else if (this.phase === 'warning') {
      q.a = this.attacking + Math.PI
      if (t >= this.warning) this.transition('rush')
    } else if (this.phase === 'rush') {
      this.rush()
    } else if (this.phase === 'shove') {
      if (this.frame===Math.round(shove.contact*HZ)) this.contact()
      if (t >= shove.duration) {
        if (this.passed && this.target===p) {
          this.target = this.leon
          this.steps = 0
          this.transition('rush')
        } else if (this.pending) this.transition(this.result==='turned' ? 'stagger' : 'stand_down')
        else this.recover()
      }
    } else if (this.phase === 'recover') {
      const u = ease(Math.min(1,t/.84))
      const dest = this.radial(this.attacking,this.launch)
      const pos = floor(this.ground,{x:this.returnFrom.x*(1-u)+dest.x*u,y:this.returnFrom.y*(1-u)+dest.y*u})
      this.guardSpeed = distance(q,pos)/tick
      at(q,pos,turn(q.a,bearing(q,this.origin),8,tick))
      if (t>=.84) this.transition('warning')
    } else if (this.phase === 'stagger') {
      if (t>=.9) this.transition('stand_down')
    } else if (this.phase === 'stand_down' && t>=1.02) this.outcome = this.pending
    if (this.recoil) this.rebound()
    if (this.spill) this.clearLane()
    if (this.phase !== 'shove' || this.target!==p) p.a = turn(p.a,bearing(p,q),10,tick)
    this.view.a = turn(this.view.a,p.a,10,tick)
    this.leon.a = turn(this.leon.a,bearing(this.leon,q),8,tick)
  }

  rush() {
    const q = this.petros, p = this.player, a = this.attacking
    const range = distance(q,this.origin), side = dot(p,this.origin,a + Math.PI/2)
    const ahead = dot(p,this.origin,a)
    const clear = !this.passed && Math.abs(side) <= shove.reachAcross
    const contact = clear ? ahead + Math.sqrt(shove.spacing**2 - side**2) : -1
    const to = range - shove.speed*tick
    const meets = range >= contact - 1e-7 && to<=contact
    const next = meets ? contact : Math.max(shove.porter,to)
    this.guardSpeed = (range-next)/tick
    this.steps += range-next
    at(q,this.radial(a,next),a+Math.PI)
    if (!meets && next > shove.porter) return
    this.target = meets ? p : this.leon
    q.a = bearing(q,this.target)
    this.target.a = bearing(this.target,q)
    this.transition('shove')
  }

  contact() {
    const defended = this.target === this.player && this.held
    const duration = !defended ? null : this.press<0 ? 100 : this.elapsed - this.press
    const result = brace(this.game,duration)
    this.result = result.kind
    const failed = result.kind==='broken'
    this.onset = this.elapsed
    if (!failed) this.defenses++
    if (failed && this.target===this.player) {
      // A missed brace first displaces the traveller. Petros has to finish
      // crossing the square and actually reach Leon before the scene ends.
      this.passed = true
      this.spill = {time:this.elapsed+.3}
    } else if (failed || this.defenses===2 || result.kind==='turned') {
      this.pending = failed ? 'broken' : 'held'
    }
    const who = this.target
    this.struck = who
    const power = failed ? .53 : result.kind==='turned' ? .085 : .245
    this.recoil = { who, from:{x:who.x,y:who.y}, a:this.petros.a, power }
    this.events.push({type:'interpose',result:result.kind,cost:result.cost,
      target:who===this.leon?'leon':'player',time:this.elapsed,defenses:this.defenses})
  }

  clearLane() {
    const {time} = this.spill, p = this.player
    if (this.elapsed<time || this.recoil) return
    const right = this.attacking + Math.PI/2
    if (!this.spill.from) {
      const d = dot(p,this.origin,right)
      this.spill.from = {...p}
      this.spill.shift = (Math.abs(d)<.01 ? this.sign : Math.sign(d)) * Math.max(0,1.13-Math.abs(d))
    }
    const u = Math.min((this.elapsed-time)/.55,1)
    const dest = offset(this.spill.from,right,this.spill.shift*ease(u))
    at(p,floor(this.ground,dest),p.a)
    if (u>=1) this.spill = null
  }

  rebound() {
    const {who, from, a, power} = this.recoil
    const t = this.elapsed-this.onset
    const u = clamp(t/.3,0,1)
    const point = offset(from,a,power*(1-(1-u)**3))
    at(who,floor(this.ground,point),who.a)
    if (u>=1) {
      if (who===this.player) {
        this.radius = distance(this.player,this.origin)
        this.arc = angleGap(this.axis,bearing(this.origin,this.player))
      }
      this.recoil = null
    }
  }

  recover() {
    this.returnFrom = {...this.petros}
    this.attacking = this.axis + this.sign*shove.angle
    this.target = this.leon
    this.steps = 0
    this.transition('recover')
  }

  pursue() {
    const r = this.maria
    if (this.pending) {
      r.a = turn(r.a,bearing(r,this.player),8,tick)
      if (this.time>=.53) this.outcome = this.pending
      return
    }
    if (this.phase==='ready') {
      if (this.time>=chase.ready) this.transition('start')
    } else if (this.phase==='start') {
      if (this.time>=this.delay) this.transition('run')
    } else {
      const waypoint = this.path[this.index]
      const dir = bearing(r,waypoint)
      const distanceLeft = distance(r,waypoint)
      const step = Math.min(distanceLeft,Math.min(chase.speed,this.runnerSpeed + 13*tick)*tick)
      r.a = turn(r.a,dir,14,tick)
      const moved = this.ground.move(r,Math.cos(dir)*step,Math.sin(dir)*step)
      this.runnerSpeed = moved/tick
      this.covered += moved
      if (distanceLeft-moved<.003) this.index++
    }
    if (this.gap<=chase.catch && this.ground.trace(this.player,r)===1) this.endRun('caught')
    else if (this.index>=this.path.length || this.time>this.total/chase.speed+2.2) this.endRun('lost')
  }

  endRun(result) {
    this.pending = result
    this.runnerSpeed = 0
    this.events.push({type:'pursuit',result,time:this.elapsed})
    this.transition('halt')
  }

  observed() {
    if (this.type==='chase') return {phase:this.phase, gap:this.gap, help:chase.help,
      near:this.gap<=chase.call, remaining:this.total-this.covered, fraction:this.covered/this.total}
    const offset = (angleGap(this.axis,this.attacking)-this.arc)*this.radius
    const close = this.phase === 'shove' && this.target === this.player && this.time < shove.contact
    const pulse = close && shove.contact - this.time <= this.parryWindow + 1e-8
    const remaining = this.phase==='warning' ? this.warning-this.time + shove.stride/shove.speed + shove.contact :
      this.phase==='rush' ? Math.max(0,shove.stride-this.steps)/shove.speed + shove.contact :
        close ? shove.contact-this.time : null
    return {phase:this.phase,offset,side:Math.abs(offset)<.08 ? 0 : Math.sign(offset),
      covered:Math.abs(Math.sin(offset/this.radius)*this.radius)<=shove.reachAcross,
      pulse,close,guard:this.held,defenses:this.defenses,lock:this.time>=shove.lock+this.challenge.warning,
      warning:this.phase==='warning' ? this.time/this.warning : this.phase==='rush'||close?1:0,
      remaining, result:this.result,onset:this.onset}
  }

  motion(id) {
    const after = this.onset==null ? Infinity : this.elapsed-this.onset
    if (id==='leon') {
      if (this.struck===this.leon && this.result==='broken' && after<1.12)
        return {motion:mark('save_bowl',after,1.12),prop:'coin_bowl'}
      return {pose:'hold_bowl',prop:'coin_bowl'}
    }
    if (this.type==='chase') return id==='maria' ? {speed:this.runnerSpeed} : {}
    if (id==='petros') {
      const t = this.time
      switch (this.phase) {
        case 'ready': return {pose:'ready'}
        case 'warning': return {motion:mark('warning',Math.max(0,t-this.challenge.warning),shove.windup)}
        case 'rush': return {motion:mark('rush',this.steps%shove.stride,shove.stride)}
        case 'shove': return {motion:mark('shove',t,shove.duration,shove.contact)}
        case 'recover': return {speed:this.guardSpeed,reverse:true}
        case 'stagger': return {motion:mark('stagger',t,1)}
        case 'stand_down': return {motion:mark('stand_down',t,1.75)}
      }
    }
    if (id==='player') {
      const reaction = {blocked:'absorbed',turned:'deflect',broken:'unbraced'}[this.result]
      if (after<.9 && this.struck===this.player && (this.pending || this.passed || after<.44))
        return {motion:mark(reaction,after,reaction==='deflect'?.85:.9)}
      if (this.playerSpeed>.12) return {motion:mark(this.stepping<0?'sidestep_l':'sidestep_r',
        this.lateral%shove.lateralStride,shove.lateralStride)}
      return {pose:this.held?'brace':'idle'}
    }
    return {}
  }
}

import { brace, HZ } from '../Systems/index.mjs'
import { angleGap, bearing, clamp, distance, turn } from './ground.mjs'
import { posts, LetterRoad, stepAround } from './letter-road.mjs'
import { advancePacket, castPacket, release } from './packet-flight.mjs'
import { offer, performance, stepPass } from './letter-pass.mjs'
import { gallery,offerLift,stepLift,liftPose } from './letter-lift.mjs'
import { witnesses } from './witnesses.mjs'

// Seconds, metres and metres per second. Gameplay and the street rehearsal
// use the same clips and markers. The hand first meets the forearm at .42 s.
export const delivery = Object.freeze({
  reach:.82, contact:.42, grab:.90, signal:1.10, warn:.55, throw:1.08,
  check:2, doorstep:1.53, notice:8.6,
  ear:9.25, chase:4.58, remember:1.20, abandon:5.15, decoy:8.8, read:3.9, cone:1.08
})
const tick = 1/HZ
const pursuing = n => n.mode==='signal' || n.mode==='chase' || n.mode==='reach'
const mark = (action, elapsed, duration, contact=0) => ({action,elapsed,duration,contact})
const recover = {
  turned:['catch_deflect',.70],blocked:['catch_absorbed',.75],broken:['catch_unbraced',.90]
}
const change = (n,mode) => { n.mode=mode; n.age=n.stall=0; n.side=0 }
const wait = (n,mode,duration) => { change(n,mode); n.wait=duration }
const seek = (n,mode,q) => { change(n,mode); n.dest=q }
const arrived = new Set(['clean','crowd','guard'])

// Test the space between the eyes and the carried knot, excluding anybody
// standing beyond it or on a different storey. A seated neighbour cannot
// conceal a standing visitor. A gap between two heads remains a gap.
export function screenBetween(n,p,bodies) {
  const dx=p.x-n.x, dy=p.y-n.y, gap=Math.hypot(dx,dy)
  if (gap < 1.03) return 0
  let cover=0
  for (const b of bodies) {
    if (b===n || b===p || b.enabled===false || b.seated || Math.abs(b.z-p.z)>.62) continue
    const x=b.x-n.x, y=b.y-n.y
    const along=(x*dx+y*dy)/gap
    if (along<.33 || along>gap-.28) continue
    const across=Math.abs(x*dy-y*dx)/gap
    cover = Math.max(cover,clamp((.41-across)/.21,0,1))
    if (cover===1) break
  }
  return cover
}

export class Courier {
  constructor({ ground, sites, player, game, view, street, challenge, people=[], hour='day' }) {
    this.type='courier'
    this.rules=delivery
    Object.assign(this,{ground,sites,player,game,view,street,challenge,hour})
    this.destination=sites[challenge.to]
    this.gallery=challenge.to==='well' ? gallery(ground,this.destination) : null
    this.road=new LetterRoad(ground,player,this.destination)
    if (!this.road.target) throw Error('The letter has no road')
    const {path,length,patrol}=posts(ground,sites,challenge)
    this.path=this.gallery ? [...path,this.gallery.goal] : path
    this.length=length
    this.watchers=patrol
    this.fixed=people.concat(patrol)
    this.bodies=people.concat(street?.people ?? [])
    this.avoid=this.bodies.concat(patrol)
    this.flow=this.avoid.concat([player])
    this.others=this.fixed.concat([player])
    this.assist={}
    this.phase='courier'
    this.tick=this.elapsed=this.fraction=this.speed=this.ready=0
    this.held=this.followed=this.defended=false
    this.press=this.grab=this.hand=this.outcome=this.reaction=this.pending=null
    this.events=[]
    this.drops=[]
    this.decoys=challenge.decoys
    this.view.a=bearing(player,this.road.target)
    this.view.pitch=-.135
    this.pass=offer(ground,player,sites.irene,true,this.bodies)
    if (this.pass) this.phase='collect'
  }

  get running() { return !this.pass && !this.grab && !this.hand && !this.pending && !this.outcome }
  get contactActor() {
    // The failed attempt holds on both faces while the traveller recoils.
    // Successful attempts hand control back as soon as the cuffs part.
    if (this.grab) return this.grab
    return this.pending==='lost' ? this.watchers.find(n=>n.id===this.reaction?.watch) : null
  }
  get recovering() {
    if (!this.reaction || this.pass || this.hand) return false
    if (this.grab && this.reaction.watch!==this.grab.id) return false
    return this.speed<.12 && this.elapsed-this.reaction.time<recover[this.reaction.kind][1]
  }
  get parryWindow() { return this.stats?.parryWindow ?? this.game.tuning.parryWindow }

  guard(held) {
    if (this.held===held || this.outcome || this.pending) return
    this.held=held
    if (!held) this.press=null
    else {
      this.press=this.elapsed >= this.ready ? this.elapsed : -1
      if (this.press>=0) this.ready=this.elapsed + .36 + this.parryWindow
      if (this.hand?.action==='check_letter') this.hand=null
    }
  }

  call() {
    if (!this.running || !this.decoys || this.held) return false
    this.hand=mark('drop_decoy',0,delivery.throw,release)
    this.hand.a=this.view.a
    this.player.a=this.hand.a
    return true
  }

  check() {
    if (this.hand?.action==='check_letter') { this.hand.wait=0; return true }
    if (!this.running || this.held) return false
    this.hand=mark('check_letter',0,delivery.check)
    this.hand.wait=3.45
    this.cue('read')
    this.player.a=this.view.a
    return true
  }

  steer(input,dt) {
    if (typeof input.guard==='boolean') this.guard(input.guard)
    if (this.hand?.action==='check_letter' && (input.ahead || input.right)) {
      this.hand.wait=0
      if (this.hand.elapsed>.28) this.hand=null
    }
    if (input.catch) this.call()
    if (!this.running) return input
    const p=this.player, q=this.road.aim(p,dt)
    let direction
    if (input.help && q) {
      const pace=input.sprint ? this.stats?.sprintSpeed ?? 4.4 : this.stats?.speed ?? 1.8
      direction=stepAround(this.ground,p,q,this.avoid,pace,this.assist)
      this.view.a=turn(this.view.a,direction,9,dt)
    }
    if (!this.held && direction===undefined) return input
    const scale=this.held ? .51 : 1
    return { ...input, ahead:(input.ahead||0)*scale, right:(input.right||0)*scale,
      sprint:!this.held && input.sprint, direction }
  }

  cue(result,n,extra={}) {
    this.events.push({type:'dispatch',result,watch:n?.id,time:this.elapsed,
      pan:n ? Math.sin(bearing(this.player,n)-this.view.a) : 0,...extra})
  }

  advance(dt,input,stats,speed=0) {
    if (this.outcome || !Number.isFinite(dt) || dt<=0) return
    this.stats=stats
    this.speed=speed
    this.fraction+=dt
    while (!this.outcome && this.fraction+1e-9>=tick) {
      this.fraction-=tick
      this.elapsed=++this.tick*tick
      this.update()
      if (this.record && (this.tick%10===0 || this.outcome)) this.record(this)
    }
  }

  update() {
    const p=this.player
    if (this.pass) {
      const beat=this.pass
      const avoid=this.street?.around(p,this.fixed) ?? this.fixed
      const done=beat.gallery ? stepLift(beat,p,this.ground,tick,avoid) : stepPass(beat,p,this.ground,tick,avoid)
      if (beat.gallery && beat.walking) {
        this.view.a=turn(this.view.a,p.a,7,tick)
        this.view.pitch=turn(this.view.pitch,.074,4,tick)
        this.speed=beat.speed
      }
      if (!beat.heard && beat.time>=1) {beat.heard=true;this.cue('pass')}
      if (!done) return
      this.pass=null
      if (!beat.collect) {this.outcome=this.pending; return}
      this.road.rebuild(p)
      this.phase='courier'
      this.view.a=bearing(p,this.road.target)
    }
    if (this.hand) {
      const h=this.hand
      if (h.wait>0 && h.elapsed>=1) h.wait-=tick
      else h.elapsed+=tick
      if (h.action==='drop_decoy' && !h.released && h.elapsed+1e-8>=release) {
        h.released=true
        this.decoys--
        this.drops.push(castPacket(this.ground,p,this.launch))
        this.cue('throw')
      }
      if (h.elapsed+1e-8>=h.duration) this.hand=null
    }
    for (const drop of this.drops) if (advancePacket(this.ground,drop,tick)) this.distract(drop)
    if (this.pending) {
      // The decision has been made but the reaching hand still needs to
      // open and withdraw before control returns to the street.
      if (this.pending==='lost' && this.grab) {
        this.grab.age+=tick
        this.reach(this.grab)
      }
      if (this.elapsed-this.finish>=this.delay) this.outcome=this.pending
      return
    }
    for (const n of this.watchers) {
      n.age+=tick
      n.speed=0
      n.gap=distance(p,n)
      if (n.mode==='reach') this.reach(n)
      else if (n.mode==='stagger') {
        if (this.grab===n && n.age+1e-8>=delivery.grab-delivery.contact) {
          this.grab=null
          n.hit=false
          n.attention=0
        }
        if (n.age>=1) wait(n,'rest',6)
      } else if (n.mode==='rest' || n.mode==='read') {
        if (n.age>=n.wait) seek(n,'back',n.stops[n.leg])
      } else if (n.mode==='investigate') {
        if (this.approach(n,n.dest,1.91,.56) || n.age>5.1) wait(n,'read',delivery.read)
      } else {
        this.notice(n)
        if (pursuing(n)) this.pursue(n)
        else this.patrol(n)
      }
      if (this.pending) break
    }
    // The player must reach the same side of a corner as the street marker.
    if (this.running && distance(p,this.destination)<=delivery.doorstep && this.ground.trace(p,this.destination)===1)
      this.end(this.defended ? 'guard' : this.followed ? 'crowd' : 'clean')
  }

  notice(n) {
    const p=this.player, gap=n.gap
    const dark=this.hour==='night'
    const range=this.rules.notice*(dark ? .76 : 1)
    n.visible=gap<Math.max(this.rules.ear,range) && this.ground.trace(n,p)===1
    n.cover=n.visible ? screenBetween(n,p,this.bodies) : 0
    if (pursuing(n)) return
    const face=Math.abs(angleGap(n.a,bearing(n,p)))
    const close=gap<1.42, loud=this.speed>2.68
    const sight=n.visible && gap<range && (face<this.rules.cone || close)
    const heard=n.visible && gap<this.rules.ear && (loud || (close && this.speed>.45))
    const show=this.hand?.action==='check_letter'
    const seen=sight && n.cover<.87
    let rise=0
    if (seen) {
      const clarity=1-.86*n.cover
      // Stopping to let a lookout cross burns off suspicion. At arm's
      // length they can recognise the stitching even on a still body.
      const pace=show ? 2.3 : loud ? 1.65 : this.held ? .66 :
        close ? .55 : this.speed<.22 ? 0 : clamp(this.speed/1.81,.48,1.3)*.34
      rise=(close ? 1.13 : .21+.53*(1-gap/range))*pace*clarity
    }
    if (heard) rise=Math.max(rise,loud ? .52+.55*(1-gap/this.rules.ear) : .28)
    // Time to recognise a visitor, separate from the subsequent warning.
    // The plain letter buys extra time before the hand signal begins.
    const grace=this.challenge.grace
    n.seen=seen
    n.heard=heard
    n.noticing=rise>0
    n.attention=clamp(n.attention+tick*(rise ? rise/(1.01+grace*.47) : -.62),0,1)
    if (n.attention>=1) {
      change(n,'signal')
      n.lost=0
      n.started=this.elapsed
      this.cue('signal',n)
    }
  }

  approach(n,q,speed,stop) {
    const gap=distance(n,q)
    if (gap<=stop+.005 && this.ground.trace(n,q)===1) return true
    // Short, swept steps. Patrols cannot pursue a visitor through a wall.
    const a=stepAround(this.ground,n,q,this.flow,speed,n)
    n.a=turn(n.a,a,13,tick)
    const stride=clamp(gap-stop,0,speed*tick)*clamp(1-Math.abs(angleGap(n.a,a))*.38,.1,1)
    const people=this.street?.around(n,this.others) ?? this.others
    const d=this.ground.move(n,Math.cos(a)*stride,Math.sin(a)*stride,people)
    n.speed=d/tick
    n.gait+=d
    n.stall=d<.001 ? n.stall+tick : 0
    // Catch on the tick the step arrives. At 100+ FPS the runner can
    // move before *every* simulation tick. Waiting one more tick made
    // an otherwise reachable player permanently immune to a pursuit.
    return q===this.player && distance(n,q)<=stop+.005 && this.ground.trace(n,q)===1
  }

  patrol(n) {
    if (n.mode==='search') {
      const motion=n.gate.rhythm==='cross' ? .52 : .38
      const look=n.attention>.19 && n.visible ? bearing(n,this.player) :
        n.home.axis + Math.PI + n.gate.side*motion*Math.sin(2.2*n.age+n.gate.phase*6.28)
      n.a=turn(n.a,look,5,tick)
      if (n.age>=n.wait) {
        n.leg=(n.leg+1)%n.stops.length
        seek(n,'patrol',n.stops[n.leg])
      }
    } else {
      const moving=n.gate.rhythm==='cross'
      if (this.approach(n,n.dest,moving ? 1.91 : 1.36,.035) || n.stall>.52 || n.age>6) {
        wait(n,'search',n.gate.rhythm==='pause' ? 3.65 : moving ? 1.05 : 1.76)
      }
    }
  }

  pursue(n) {
    const p=this.player
    if (n.mode==='signal') {
      n.a=turn(n.a,bearing(n,p),9,tick)
      if (n.age+1e-8<delivery.signal+this.challenge.grace*.53) return
      change(n,'chase')
      this.followed=true
      this.cue('chase',n)
    }
    n.lost=!n.visible || n.cover>.83 ? n.lost+tick : 0
    if (n.lost>this.rules.remember || this.elapsed-n.started>delivery.abandon || n.gap>Math.max(11.6,this.rules.notice+1)) {
      n.attention=0
      wait(n,'rest',4.2)
      this.cue('slipped',n)
      return
    }
    if (n.visible) n.last={x:p.x,y:p.y,z:p.z}
    if (this.grab || !n.visible) {
      if (!this.grab && n.last) this.approach(n,n.last,2.87,.29)
      return
    }
    if (this.approach(n,p,this.rules.chase,delivery.reach)) {
      this.grab=n
      n.speed=0
      n.a=bearing(n,p)
      p.a=bearing(p,n)
      this.hand=null
      change(n,'reach')
      this.cue('reach',n)
    }
  }

  reach(n) {
    // If a runner turned into the signalling hand, give the lookout a
    // planted half-step to recover the authored forearm distance.
    const p=this.player, gap=distance(n,p)
    if (!n.hit && Math.abs(gap-delivery.reach)>.00005) {
      const a=bearing(p,n),step=clamp(delivery.reach-gap,-tick*1.17,tick*1.17)
      this.ground.move(n,Math.cos(a)*step,Math.sin(a)*step,this.others)
      n.a=bearing(n,p)
      p.a=bearing(p,n)
    }
    if (!n.hit && n.age+1e-8>=delivery.contact) {
      n.hit=true
      const held=!this.held ? null : this.press<0 ? 100 : this.elapsed-this.press
      const {kind,cost}=brace(this.game,held)
      this.reaction={time:this.elapsed,kind,watch:n.id}
      this.cue(kind,n,{cost})
      if (kind==='broken') this.end('lost')
      else {
        this.defended=true
        if (kind==='turned') change(n,'stagger')
      }
    }
    if (n.age+1e-8>=delivery.grab) {
      this.grab=null
      n.attention=0
      n.hit=false
      wait(n,'rest',7)
    }
  }

  distract(drop) {
    const candidates=this.watchers.filter(n=>['search','back','patrol','signal','chase'].includes(n.mode)
      && (n.mode!=='chase' || n.gap>2.4) && distance(n,drop)<=this.rules.decoy && this.ground.trace(n,drop)===1)
    const weight=n=>distance(n,drop) - (pursuing(n) ? 2.1 : n.attention)
    const n=candidates.sort((a,b)=>weight(a)-weight(b))[0]
    if (n) {
      seek(n,'investigate',drop)
      n.attention=0
      drop.takenBy=n.id
    }
    this.cue(n ? 'bait' : 'miss',n)
  }

  end(result) {
    this.phase=arrived.has(result) ? 'arrival' : 'seized'
    this.pending=result
    this.finish=this.elapsed
    this.delay=this.phase==='arrival' ? .46 : .94
    if (this.phase==='arrival') {
      this.view.a=this.player.a=bearing(this.player,this.destination)
      if (this.gallery && this.supportsLift!==false) {
        this.pass=offerLift(this.ground,this.player,this.gallery,this.bodies)
        if (this.pass) this.view.a=this.player.a=bearing(this.player,this.pass.goal)
      } else if (this.destination.id==='milion') {
        this.pass=offer(this.ground,this.player,witnesses.milion,false,this.bodies)
        if (this.pass) this.view.a=this.pass.heading
      }
    }
    this.cue(result)
  }

  observed() {
    const n=this.grab ?? this.watchers.reduce((best,n)=>{
      const priority=w=>(pursuing(w)?2:0)+w.attention+1/(1+w.gap)
      return priority(n)>priority(best) ? n : best
    })
    const remaining=this.grab && !n.hit ? Math.max(0,delivery.contact-n.age) : null
    return {phase:this.phase, remaining:this.road.remaining, target:this.road.target, watcher:n,
      guard:this.held, close:remaining!==null, pulse:remaining!==null && remaining<=this.parryWindow+1e-8,
      contact:remaining, decoys:this.decoys, reaction:this.reaction, cover:n.cover,
      checking:this.hand?.action==='check_letter', showing:this.hand?.action==='drop_decoy'}
  }

  motion(id) {
    const staged=this.pass?.gallery ? liftPose(this.pass,id) : performance(this.pass,id)
    if (staged) return staged
    if (id==='player') {
      if (this.recovering) {
        const [hit,duration]=recover[this.reaction.kind]
        return {motion:mark(hit,this.elapsed-this.reaction.time,duration)}
      }
      if (this.hand) return {motion:this.hand, prop:this.hand.released ? null :
        this.hand.action==='check_letter' ? 'letter' : 'decoy'}
      if (this.grab) return {motion:mark('brace',0,3.2)}
      if (this.held && this.speed<.12) return {pose:'brace'}
      return {}
    }
    const n=this.watchers.find(w=>w.id===id)
    if (!n) return {}
    if (n.mode==='signal') return {motion:mark('signal',Math.min(n.age,delivery.signal),delivery.signal)}
    if (n.mode==='reach') return {motion:mark('reach',n.age,delivery.grab,delivery.contact)}
    if (n.mode==='stagger') return {motion:mark('stagger',n.age,1)}
    if (n.mode==='search') return {motion:mark('search',n.age%2.6,2.6)}
    if (n.speed>1.56 && n.speed<2.55) return {pose:'brisk',speed:n.speed}
    return {speed:n.speed}
  }
}

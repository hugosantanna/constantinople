// A practice round can be left at any time. The actors borrow staffs
// without touching inventory. Only a completed lesson or a win is kept.
import { clamp } from './ground.mjs'
import { atMark, blow, closeStep, intercept, lightMark, mark, pairAt, stance, stepDistance, stepTicks, stride } from './measure.mjs'

const wide=mark+stride
const order=['tap','bind','read']
const decks=[['read','tap','bind','read','bind'],['bind','read','tap','bind','tap'],['tap','bind','read','tap','read']]
const freeScore=()=>({player:0,leon:0})
const windowTicks={tap:146,bind:155,read:128,answer:108}
const end=3

export function staffRecord(raw) {
  if (!raw || raw.v!==1 || !Number.isSafeInteger(raw.wins) || raw.wins<0 || raw.wins>9999 ||
    (raw.wins===0 ? raw.best!==null : ![0,1,2].includes(raw.best))) return null
  return {v:1,wins:raw.wins,best:raw.best}
}

export class Lesson {
  type='lesson'
  running=false
  events=[]
  held=false
  step=null
  stroke=null
  carry=0
  time=0
  queued=false
  score=freeScore()
  round=0
  set=0
  hint=null
  hintUntil=0
  verdict=null
  late=false
  completed=false
  result=null

  constructor(c,home,{match=false,tempo=1}={}) {
    this.player=c.player
    this.leon=c.opponent
    this.view=c.view
    this.home=home
    this.lamp=c.ground && lightMark(c.ground,home)
    this.entry={player:{...c.player},view:{...c.view},leon:{x:c.opponent.x,y:c.opponent.y,z:c.opponent.z,a:c.opponent.a}}
    this.tempo=Number.isFinite(tempo)?clamp(tempo,.4,1.25):1
    Object.assign(this.leon,home)
    this.place(match?mark:wide)
    Object.assign(this.view,{a:this.player.a,pitch:-.105})
    if (match) this.playSet()
    else this.offer('tap')
  }

  get close() { return this.gap<=mark+.001 }
  get remaining() { return this.limit==null?null:Math.max(0,this.limit-this.clock) }
  get intermission() { return this.phase==='complete' || this.phase==='score' }
  get parry() {
    return this.phase==='swing' && this.stroke.actor==='leon' &&
      this.stroke.target==='linen' && this.clock<=this.stroke.decide
  }
  get feedback() { return this.time<this.hintUntil ? this.hint : null }

  place(gap) {
    this.gap=gap
    Object.assign(this.player,atMark(this.home,gap))
  }

  exit() {
    Object.assign(this.player,this.entry.player)
    Object.assign(this.leon,this.entry.leon)
    Object.assign(this.view,this.entry.view)
    this.events.length=0
  }

  note(hint,length=74) {
    this.hint=hint
    this.hintUntil=this.time+length
  }

  sound(kind,direction=0) {
    const s=this.stroke
    this.events.push({type:'staff',kind,direction,actor:s?.actor??'player',first:this.view.first,
      heavy:s?.weight==='heavy',gap:this.gap,wind:(kind==='step'?stepTicks:s?.contact??0)/100/this.tempo})
  }

  offer(cue) {
    this.cue=cue
    this.phase='lead'
    this.clock=0
    this.limit=cue==='read'||this.match ? windowTicks[cue] : null
    this.stroke=null
    this.verdict=null
    this.late=false
    if (this.queued) {
      this.queued=false
      if (cue==='answer') this.hit('light')
    }
  }

  playSet() {
    this.match=true
    this.score=freeScore()
    this.round=0
    this.result=null
    this.deck=decks[this.set++%decks.length]
    this.note(null)
    this.offer(this.deck[0])
  }

  call() {
    if (!this.intermission) return false
    this.playSet()
    return true
  }

  // Keyboard and controller edges share one action. A pressed guard before
  // the lift protects the sleeve but cannot earn an answering stroke.
  guard(held) {
    if (this.held===held) return false
    this.held=held
    if (!held || this.intermission || this.step) return false
    if (this.parry) {
      intercept(this.stroke,this.clock)
      this.stroke.parried=true
      return true
    }
    if (this.phase==='swing' && this.stroke.actor==='leon' &&
        this.stroke.target==='linen' && this.clock<this.stroke.contact) this.late=true
    return false
  }

  move(direction) {
    if (this.phase!=='lead' || this.step || ![1,-1].includes(direction)) return false
    if ((direction===1)===this.close) return false
    // Leave the last instant to the hands. Feet cannot teleport to a mark
    // after Leon has already started his swing.
    if (this.limit!=null && this.remaining<stepTicks) return false
    this.step={direction,elapsed:0}
    this.sound('step',direction)
    return true
  }

  hit(weight) {
    if (!['light','heavy'].includes(weight)) return false
    if (this.phase==='swing' && this.clock>=this.stroke.contact &&
        this.close && weight==='light' && this.next==='answer') {
      this.queued=true
      return true
    }
    if (this.phase!=='lead' || this.step) return false
    // Leon checks a slow tap and an attempt to steal the turn. After a
    // clean parry or a successful press he leaves the sleeve uncovered.
    const bind=this.cue==='bind' || this.cue==='read' || weight==='heavy'
    this.begin('player',weight,bind)
    return true
  }

  begin(actor,weight,guard) {
    this.phase='swing'
    this.clock=0
    this.limit=null
    this.verdict=this.next=null
    this.stroke=blow(actor,weight,this.gap,guard?0:null)
    this.sound('lift')
  }

  point(who) {
    if (!this.match) return
    this.score[who]++
    this.round++
    if (this.score[who]===end) {
      this.result=who
      this.events.push({type:'staffRecord',winner:who,against:this.score.leon})
    }
  }

  contact() {
    const {actor,target,weight,parried}=this.stroke
    this.sound(target)
    const enemy=actor==='leon'
    let next=this.cue, text
    if (target==='air') {
      text=enemy?'evaded':'short'
      if (enemy) next='answer'
      else if (this.match) next='read'
    } else if (enemy) {
      if (target==='linen') {
        text=this.late?'late':'marked'
        this.point('leon')
        if (this.match) next='next'
      } else if (parried) {
        text='caught'
        next='answer'
      } else text='early'
    } else if (target==='wood') {
      if (this.cue==='bind' && weight==='heavy') {
        text='pressed'
        next=this.match?'answer':'read'
      } else {
        text=this.cue==='bind'?'stronger':this.cue==='read'?'patience':'lighter'
        if (this.match) next='read'
      }
    } else {
      text=this.cue==='answer'?'returned':'touched'
      if (this.match) {
        this.point('player')
        next='next'
      } else if (this.cue==='answer') {
        this.completed=true
        this.events.push({type:'staffRecord',winner:null})
        next='complete'
      } else next=order[1]
    }
    this.verdict=text
    this.next=next
    this.note(text,104)
  }

  finish() {
    this.stroke=null
    if (this.result || this.next==='complete') {
      this.phase=this.result?'score':'complete'
      this.limit=null
      this.clock=0
    } else this.offer(this.next==='next'?this.deck[this.round]:this.next)
  }

  tick() {
    this.clock++
    this.time++
    if (this.phase==='lead') {
      if (this.step) {
        const {direction}=this.step
        const elapsed=++this.step.elapsed
        this.place(stepDistance(direction>0?elapsed:stepTicks-elapsed))
        if (elapsed>=stepTicks) this.step=null
      }
      if (this.remaining===0) {
        this.cue='read'
        this.begin('leon','heavy',this.held)
      }
    } else if (this.phase==='swing') {
      if (this.clock===this.stroke.contact) this.contact()
      if (this.clock>=this.stroke.end) this.finish()
    }
  }

  steer(input) {
    const dir=Math.abs(input.ahead??0)>.48?Math.sign(input.ahead):0
    if (dir && dir!==this.previous) this.move(dir)
    this.previous=dir
    return {}
  }

  advance(dt) {
    if (!(dt>0) || !Number.isFinite(dt)) return
    this.carry+=dt*100*this.tempo
    while (this.carry>=1-1e-9) {
      this.carry-=1
      this.tick()
    }
  }

  motion(who) {
    if (who!=='player' && who!=='leon') return null
    if (this.stroke) return pairAt(this.stroke,this.clock,who)
    if (this.step && who==='player')
      return closeStep(this.step.direction>0?this.step.elapsed:stepTicks-this.step.elapsed)
    return stance(this.time)
  }
}

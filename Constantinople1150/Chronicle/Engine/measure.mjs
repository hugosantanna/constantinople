// Both sides sample one 100 Hz clock in metres. The masked and open
// targets share a path up to "decide". Once a hand commits to a target,
// late input cannot pull the staff sideways or pass through the guard.
import { bearing, clamp, distance, offset } from './ground.mjs'

export const mark=1.54, stride=.40, stepTicks=44, liftTicks=12, answerTicks=54
export const timings=Object.freeze({
  light:{wood:'staff_check',linen:'staff_touch',decide:20,contact:32,end:72},
  heavy:{wood:'staff_press',linen:'staff_drive',decide:46,contact:60,end:123}
})

export function preparedStaff(clips,view=false) {
  if (!clips) return false
  const fits=(key,seconds)=>Math.abs((clips[key]?.seconds??0)-seconds)<.001 &&
    (!view || !!clips[key].eye)
  const closed={open:320,cover:180,raise:liftTicks,answer:answerTicks,tagged:answerTicks,close:stepTicks}
  return Object.entries(closed).every(([id,len])=>fits('staff_'+id,len/100)) &&
    Object.values(timings).every(({wood,linen,decide,contact,end})=>[wood,linen].every(id=>
      fits(id,end/100) && clips[id].contact===contact/100 && clips[id].decision===decide/100 &&
      clips[id].mark===mark))
}

// Leon stands on the market paving. Both feet of the traveller and both
// staff tips need the same level, even when the wide mark is occupied.
export function yard(ground,home,people=[]) {
  for (let i=0;i<24;i++) {
    const a=home.a+Math.PI+Math.ceil(i/2)*(i%2?-1:1)*Math.PI/12
    const p=offset(home,a,mark+stride)
    if (ground.trace(home,p)!==1) continue
    const flat=[mark,mark+.1,mark+.2,mark+.3,mark+stride].every(gap=>{
      const pos=offset(home,a,gap)
      const h=ground.height(pos.x,pos.y)
      return h!==null && Math.abs(home.z-h)<.0015 &&
        people.every(other=>other.id==='leon' || other.offstage || distance(pos,other)>1.35)
    })
    if (flat) return {...home,a}
  }
  return null
}

export function atMark(home,gap=mark) {
  const at=offset(home,home.a,gap)
  return {...at,z:home.z,a:bearing(at,home)}
}

export function lightMark(ground,home) {
  const center=offset(home,home.a,.74)
  for (const side of [-1,1]) {
    const pos=offset(center,home.a+side*Math.PI/2,1.88)
    const z=ground.height(pos.x,pos.y)
    if (z!==null && Math.abs(z-home.z)<.012 && ground.trace(center,pos)===1) return {...pos,z}
  }
  return null
}

export function stepDistance(tick) {
  const u=clamp(tick/stepTicks,0,1)
  return mark+stride*(1-u*u*(3-2*u))
}

function sample(action,tick,duration) {
  return {weapon:'staff',motion:{action,elapsed:clamp(tick,0,duration)/100,duration:duration/100,paired:true}}
}

export const stance=(tick=0)=>sample('staff_open',tick%320,320)
export const closeStep=tick=>sample('staff_close',tick,stepTicks)

export function blow(actor,weight,gap,guard=null) {
  const {contact,decide,end}=timings[weight]
  const strike={actor,weight,contact,decide,gap,guard:null,
    receiver:actor==='player'?'leon':'player',end:Math.max(end,contact+answerTicks),
    target:gap>mark+.001?'air':'linen'}
  if (guard!=null) intercept(strike,guard)
  return strike
}

export function intercept(strike,tick) {
  if (strike.target!=='linen' || tick>strike.decide || tick<0) return false
  strike.guard=tick
  strike.target='wood'
  strike.end=Math.max(strike.end,strike.contact+answerTicks+liftTicks)
  return true
}

export function pairAt(strike,tick,who) {
  const {actor,weight,target,contact,guard}=strike
  const rule=timings[weight]
  const bind=target==='wood'
  if (who===actor) return sample(bind?rule.wood:rule.linen,tick,rule.end)
  if (who!==strike.receiver) return null
  if (target==='air') return stance(tick)
  const delta=tick-contact
  if (delta<0) {
    if (!bind || tick<guard) return stance(tick)
    if (tick<guard+liftTicks) return sample('staff_raise',tick-guard,liftTicks)
    return sample('staff_cover',tick-guard-liftTicks,180)
  }
  if (delta<answerTicks) return sample(bind?'staff_answer':'staff_tagged',delta,answerTicks)
  if (bind && delta<answerTicks+liftTicks) return sample('staff_raise',liftTicks-(delta-answerTicks),liftTicks)
  return stance(delta-answerTicks-(bind?liftTicks:0))
}

export function contactPoint(actor,clip) {
  if (!clip?.impact?.local) return null
  const [side,height,forward]=clip.impact.local
  return {...offset(offset(actor,actor.a,forward),actor.a-Math.PI/2,side),z:actor.z+height}
}

// Keep both hands and most of the staffs in a phone viewport. A wider
// portrait needs more room across the screen than a shoulder view.
export function lessonYaw(aspect) {
  return 63+Math.round(5*clamp((1.22-aspect)/.77,0,1))
}
export function lessonShot(ground,p,q,aspect,{yaw=lessonYaw(aspect),elevation=1.49,scale=1,shoulder=1,steady=false,target}={}) {
  const narrow=clamp((1.22-aspect)/.77,0,1)
  const gap=distance(p,q)
  const axis=bearing(p,q)
  const origin=offset(q,axis+Math.PI,.88+narrow*.14)
  const focus={...origin,z:p.z+1.025+narrow*.09}
  const angle=axis+Math.PI-(shoulder<0?-1:1)*yaw*Math.PI/180
  const lens=clamp((43+15*narrow)/scale,14,80)
  const arm=3.78+narrow*1.92+(steady?0:Math.max(gap-mark,0)*.25)
  const destination=offset(focus,angle,arm)
  const eye=offset(focus,angle,arm*ground.trace(focus,destination)*.99)
  const goal=target??focus
  const z=p.z+elevation+.36*narrow, range=distance(goal,eye)
  return {...eye,z,yaw:bearing(eye,goal),pitch:Math.atan2(goal.z-z,range),
    fov:lens,depth:Math.hypot(range,z-goal.z)}
}

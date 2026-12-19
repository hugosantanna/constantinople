import { bearing, clamp, distance, offset, turn } from './ground.mjs'

// The two takes use different clocks. At the instant a finger reaches the
// far edge both sockets are 550 mm from their roots, facing one another.
export const pass = Object.freeze({ spacing:1.10, give:1.88, meet:1, receive:.2, show:2.4, hold:1.4 })
const ease = t => t*t*(3-2*t)

export function passPose(collect,time) {
  const span=collect ? 2 : 2.2
  const t=clamp(collect ? 2-time : time,0,span)
  const giving=t<pass.meet
  const take=giving ? t : 1 + Math.min(.88,(t-1)*.88)
  const wait=clamp(t-pass.meet+pass.receive,0,pass.hold)
  return {
    player:{motion:{action:'pass_letter',elapsed:take,duration:pass.give,contact:pass.meet},
      prop:giving ? 'letter' : null},
    reader:{motion:{action:'show_letter',elapsed:wait,duration:pass.show},prop:giving ? null : 'letter'}
  }
}

// Walk the final step from where play actually stopped. Never reposition the
// visitor through masonry. A crowded or obstructed spot uses the ordinary cut.
export function offer(ground, player, reader, collect, bodies) {
  const a=bearing(reader,player), goal=offset(reader,a,pass.spacing)
  const z=ground.height(goal.x,goal.y)
  if (z===null || Math.abs(z-reader.z)>.012 || ground.trace(reader,goal)<1 || ground.trace(player,goal)<1 ||
      distance(player,goal)>2.65 || bodies.some(n=>n!==reader && n.enabled!==false &&
        Math.abs(n.z-z)<1.22 && distance(n,goal)<(n.radius??.58))) return null
  return {reader:{...reader,a},goal:{...goal,z},collect,time:0,age:0,walking:true,speed:0,
    backwards:distance(reader,player)<pass.spacing,heading:a+Math.PI,span:collect ? 2 : 2.2}
}

export function stepPass(beat,p,ground,dt,bodies) {
  beat.age+=dt
  const q=beat.goal
  p.a=turn(p.a,beat.heading,14,dt)
  if (beat.walking) {
    const length=distance(p,q)
    if (length>.0005) {
      const d=Math.min(1.52*dt,length)
      const dx=(q.x-p.x)*d/length, dy=(q.y-p.y)*d/length
      beat.speed=ground.move(p,dx,dy,bodies)/dt
      if (beat.speed<.01 || beat.age>2.5) return true
      return false
    }
    beat.speed=0
    beat.walking=false
    p.a=beat.heading
  }
  beat.time+=dt
  return beat.time+1e-8>=beat.span
}

export function performance(beat,id) {
  if (!beat || (id!=='player' && id!==beat.reader.id)) return null
  if (beat.walking) return id==='player' ? {speed:beat.speed, reverse:beat.backwards} : {}
  const pose=passPose(beat.collect,beat.time)
  return id==='player' ? pose.player : pose.reader
}

// A clear side of the actual pavement wins over the preferred camera side.
function across(ground,middle,dir,arm,shoulder,angles) {
  const side=shoulder<0 ? -1 : 1
  let chosen=null
  for (const d of angles) {
    const a=dir+Math.PI/2 * side*d
    const goal=offset(middle,a,arm)
    const fraction=ground.trace(middle,goal)
    const length=fraction===1 ? arm : Math.max(.25,fraction*arm-.07)
    if (!chosen || length>chosen.length) chosen={...offset(middle,a,length),length}
    if (fraction===1) break
  }
  return chosen
}

// The lookout may arrive from directly behind. The runner faces the hand
// for 90 ticks, independently of the direction the player was looking.
export function reachShot(ground,p,q,aspect,shoulder) {
  const middle={x:(p.x+q.x)/2,y:(p.y+q.y)/2}
  const narrow=clamp((1.28-aspect)/.82,0,1)
  const arm=1.84+narrow*.99
  // Come round to the lookout's reaching side. Over the other arm the
  // traveller's raised palm can cover the gripping fingers completely.
  const chosen=across(ground,middle,bearing(p,q),arm,-shoulder,[1.14,.86,-1.14,-.86,1.39,-1.39,.63,-.63])
  const focus=(p.z+q.z)*.5+1.19, height=focus+.29
  return {x:chosen.x,y:chosen.y,z:height,depth:Math.hypot(.29,chosen.length),
    yaw:bearing(chosen,middle),pitch:Math.atan2(focus-height,chosen.length),
    fov:clamp(47+narrow*17+Math.max(0,arm-chosen.length)*18,45,84)}
}

// Frame the palms and the faces together, including in a portrait viewport.
export function profileShot(ground,p,q,aspect,shoulder,time,steady) {
  const middle={x:(p.x+q.x)/2, y:(p.y+q.y)/2}
  const narrow=clamp((1.28-aspect)/.82,0,1)
  const weight=steady ? 0 : ease(clamp(time,0,1))*ease(clamp(2-time,0,1))
  const arm=Math.max(1.72, distance(p,q)*.76+.96)+narrow*.84-.24*weight
  const chosen=across(ground,middle,bearing(p,q),arm,shoulder,[1.34,-1.34,1,-1,.7,-.7])
  const height=p.z+1.58+.07*weight
  const focus=(p.z+q.z)*.5+1.32-.042*weight
  return {x:chosen.x,y:chosen.y,z:height,
    yaw:bearing(chosen,middle),pitch:Math.atan2(focus-height,chosen.length),
    fov:clamp(46+narrow*20+Math.max(0,arm-chosen.length)*15,41,78)}
}

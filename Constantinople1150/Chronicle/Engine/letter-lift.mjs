import { angleGap, bearing, clamp, distance, turn } from './ground.mjs'
import { witnesses } from './witnesses.mjs'

// Zoe stands above the street. These transforms are exported with lift_letter
// in the GLB's local metres. The survey floor below her is a different height.
export const hoist = Object.freeze({
  receive:1,top:4.35,release:4.65,seconds:5.45,
  source:Object.freeze([-.134315,-3.301,1.102302]),
  transfer:Object.freeze([-.134315,-2.078,.552302])
})
const ramp=t=>{t=clamp(t,0,1);return t*t*(3-2*t)}
const mix=(a,b,k)=>a+(b-a)*k
const below=(r,[right,up,out])=>({
  x:r.x+Math.sin(r.a)*right+Math.cos(r.a)*out,
  y:r.y-Math.cos(r.a)*right+Math.sin(r.a)*out,
  z:r.z+up
})

export function gallery(ground,well) {
  if (well?.kind!=='object') return null
  const reader=witnesses.well
  const goal=below(reader,hoist.source)
  const anchor=below(reader,hoist.transfer)
  const z=ground.height(goal.x,goal.y)
  const street=ground.height(anchor.x,anchor.y)
  if (z===null || street===null || Math.abs(z-goal.z)>.001 || distance(well,goal)>11 ||
      ground.trace(well,goal)<1 || ground.trace(goal,anchor)<1) return null
  const heading=reader.a-Math.PI
  return {reader,heading,goal,anchor,mark:{x:anchor.x,y:anchor.y,z:street}}
}

// When reading a reply, the interaction point is directly below the gallery.
// Keep the original well stop for a save made at the old handoff or a cut.
export function locateReply(ground,well,state,p) {
  if (well?.kind!=='object') return
  const home=well.home
  if (state.phase==='reply' && state.to==='well' && distance(p,home)>2.6) {
    const place=gallery(ground,{...home,kind:well.kind})
    if (place) {
      Object.assign(well,place.mark,{gallery:true})
      return
    }
  }
  if (well.gallery) {
    const {x,y,z}=home
    Object.assign(well,{x,y,z})
    delete well.gallery
  }
}

export function offerLift(ground,p,place,others) {
  if (!place || ground.trace(p,place.goal)<1 || distance(p,place.goal)>10.25) return null
  if (others.some(n=>n.enabled!==false && !n.seated && Math.abs(n.z-p.z)<1.22 &&
    distance(n,place.goal)<(n.radius??.58))) return null
  return {...place, gallery:true, walking:true, backwards:false, collect:false,
    time:0,age:0,speed:0,wait:0,span:hoist.seconds}
}

// The lookout road ends at the well. A continuous walk takes the visitor
// the last few metres to the hanging thread. Obstructions yield to play.
// There is no teleport to either the pavement or the gallery deck.
export function stepLift(beat,p,ground,dt,bodies) {
  const goal=beat.goal
  beat.age+=dt
  if (beat.walking) {
    const length=distance(p,goal)
    if (length>.0005) {
      const dir=bearing(p,goal)
      const angle=dir+angleGap(dir,beat.heading)*ramp(1-length/.79)
      p.a=turn(p.a,angle,15,dt)
      const speed=Math.min(1.92,.65+beat.age*4,.27+3.4*length)
      const d=Math.min(speed*dt,length)
      beat.speed=ground.move(p,(goal.x-p.x)*d/length,(goal.y-p.y)*d/length,bodies)/dt
      beat.wait=beat.speed<.02 ? beat.wait+dt : 0
      if (beat.wait>.5 || beat.age>8) {
        beat.blocked=true
        return true
      }
      return false
    }
    p.a=beat.heading
    beat.speed=0
    beat.walking=false
  }
  beat.time+=dt
  if (Math.abs(beat.time-hoist.receive)<1e-8) beat.time=hoist.receive
  return beat.time+1e-8>=beat.span
}

export function liftPose(beat,id) {
  if (id===beat.reader.id) return {
    motion:{action:'lift_letter',elapsed:beat.time,duration:hoist.seconds},
    prop:beat.time>=hoist.receive ? 'letter' : null
  }
  if (id!=='player') return null
  if (beat.walking) return {speed:beat.speed}
  if (beat.time>=1.88) return {}
  return {motion:{action:'pass_letter',elapsed:beat.time,duration:1.88,contact:hoist.receive},
    prop:beat.time<hoist.receive ? 'letter' : null}
}

// Ease around the visitor's shoulder to a view across the balcony rail.
// The vertical pace follows the line, smoothing small turnarounds of the
// wrists. A fixed, wider view is available with camera movement at zero.
export function galleryShot(beat,aspect,shoulder,steady) {
  const {reader,time:t}=beat
  const narrow=clamp((1.16-aspect)/.73,0,1)
  const side=shoulder<0 ? -1 : 1
  if (steady) {
    const focus=below(reader,[-.12,-.38,.62])
    const lens=below(reader,[side*2.56,-.41,3.68])
    const depth=distance(lens,focus)
    return {...lens,yaw:bearing(lens,focus),pitch:Math.atan2(focus.z-lens.z,depth),depth,fov:68}
  }
  const high=ramp((t-2.25)/2.36)
  const release=ramp((t-3.83)/1.1)
  const up=clamp((t-1.11)/3.24,0,1)
  const rise=up*3.231+(ramp(up)-up)*.55
  const slide=ramp((t-.74)/3.7)
  const focus=below(reader,[mix(-.134,0,release),-2.006+rise+.092*release,mix(.593,.163,release)])
  // Let a left-shoulder shot cross the line once the visitor is out of
  // frame. A mirrored end position lays the cord directly over Zoe's eyes.
  const lateral=mix(1.172+narrow*.53,.59+narrow*.18,slide)
  const lens=below(reader,[lateral*mix(side,1,high),
    -1.768+rise*.93-.09*release,mix(1.28+narrow*.54,2.14+narrow*.68,slide)])
  const depth=distance(lens,focus)
  return {...lens,yaw:bearing(lens,focus),pitch:Math.atan2(focus.z-lens.z,depth),
    depth:Math.hypot(focus.z-lens.z,depth)-.08,fov:39+8*narrow-3*high}
}

import { distance, offset } from './ground.mjs'

// The generator also exports the measured launch in the cast manifest. The
// numeric default keeps the same simulation for a headless run or an old pack.
// The actor looks down local +Z. Local +X is the left hand in District axes.
export const release = .42
export const throwPose = Object.freeze({
  position:[-.1335182,1.1492455,.5607764], velocity:[.5340728,1.7703524,3.6890583], rotation:[0,0,0,1]
})
const turn = (a, [left, up, ahead]) => ({
  x:left*Math.sin(a) + ahead*Math.cos(a), y:-left*Math.cos(a) + ahead*Math.sin(a), z:up
})

function sweep(ground, a, b) {
  const f = ground.trace(a,b)
  if (f === 1 && ground.height(b.x,b.y) !== null) return b
  const t = Math.max(0, f - .012 / Math.max(.001,distance(a,b)))
  const x = a.x + (b.x-a.x)*t, y = a.y + (b.y-a.y)*t
  return ground.height(x,y) === null ? {x:a.x,y:a.y} : {x,y}
}

export function castPacket(ground, p, origin = throwPose) {
  const shift = turn(p.a,origin.position), velocity = turn(p.a,origin.velocity)
  const start = sweep(ground,p,{ x:p.x+shift.x, y:p.y+shift.y })
  const stopped = distance(p,start) + .001 < Math.hypot(shift.x,shift.y)
  const at={...start,z:p.z+shift.z}
  return { ...at,origin:at,age:0,a:p.a,velocity,rotation:origin.rotation,stopped,landed:false }
}

// Ground traces include lintels, street level changes and the body margin.
// If the forward arc meets stone, let the packet slide down that same face.
export function advancePacket(ground, drop, dt) {
  if (drop.landed) return false
  const v = drop.velocity
  if (!drop.stopped) {
    const dest = offset(drop,Math.atan2(v.y,v.x),Math.hypot(v.x,v.y)*dt)
    const next = sweep(ground,drop,dest)
    drop.stopped = next !== dest
    Object.assign(drop,next)
  }
  drop.z += v.z*dt - 4.905*dt*dt
  v.z -= 9.81*dt
  drop.age += dt
  const bed = ground.height(drop.x,drop.y) + .006
  if (drop.z > bed) return false
  drop.landed = true
  drop.z = bed
  return true
}

import { angleGap, bearing, clamp, distance, offset } from './ground.mjs'

export const watchers = ['watch_gate', 'watch_lane', 'watch_port']
const point = ({ x, y, z }) => ({ x, y, z })

// Find the actual line through the quarter before assigning a post. A straight
// chord to the Milion runs through a house. A note left at an unreachable post
// would have the same problem, so every side step is swept from its centre.
function mark(ground, path, at) {
  let left = at
  for (let i = 1; i < path.length; i++) {
    const a = path[i - 1], b = path[i], length = distance(a, b)
    if (left <= length || i === path.length - 1) {
      const axis = bearing(a, b)
      const p = offset(a, axis, Math.min(left, length))
      return { ...p, z:ground.height(p.x, p.y), axis }
    }
    left -= length
  }
}

function flank(ground, anchor, angle, reach) {
  let step = Math.max(0, ground.trace(anchor, offset(anchor, angle, reach)) * reach - .10)
  while (step > .04) {
    const p = offset(anchor, angle, step), z = ground.height(p.x, p.y)
    if (z !== null && Math.abs(z - anchor.z) < .24 && ground.trace(anchor, p) === 1) return { ...p, z }
    step -= .15
  }
  return point(anchor)
}

export function posts(ground, sites, challenge) {
  const path = ground.path(point(sites[challenge.from]), point(sites[challenge.to]))
  if (!path) throw Error('No road between the weaving yard and the recipient')
  const length = path.slice(1).reduce((n, q, i) => n + distance(path[i], q), 0)
  const patrol = challenge.gates.map((gate, i) => {
    const at = gate.at * length
    const home = mark(ground, path, at)
    const across = home.axis + gate.side * Math.PI / 2
    const radius = gate.rhythm === 'pause' ? 1.65 : 2.24
    let near = flank(ground, home, across, radius)
    let far = flank(ground, home, across + Math.PI, radius)
    if (distance(home,near) < .65) [near,far] = [far,near]
    const returnTo = gate.rhythm === 'echo' ? flank(ground, near, home.axis, 2.1) : near
    const stops = gate.rhythm === 'pause' ? [near,home] :
      gate.rhythm === 'echo' ? [returnTo,near,home,far,home,near] : [near,far]
    const leg = Math.floor(gate.phase * stops.length)
    const post = stops[leg]
    return { id:watchers[i], gate, home, at, stops, leg, ...point(post), radius:.58,
      a:home.axis + Math.PI, speed:0, mode:'search', wait:1.1 + gate.phase * 1.4,
      age:0, attention:0, gait:0, cover:0, gap:Infinity, visible:false, lost:0, stall:0 }
  })
  return { path, length, patrol }
}

// Target the furthest visible bend. Re-route when the visitor goes round a
// different block. Never alter the character position to get back on course.
export class LetterRoad {
  constructor(ground, start, target) {
    this.ground = ground
    this.to = point(target)
    this.rebuild(start)
  }

  rebuild(p) {
    const route = this.ground.path(point(p),this.to)
    if (!route) return false
    this.route = route
    let length = 0
    for (let i = route.length - 1; i >= 0; i--) {
      route[i].tail = length
      if (i) length += distance(route[i-1], route[i])
    }
    this.index = 1
    this.remaining = length
    this.target = route[1]
    return true
  }

  aim(p, dt) {
    this.cooldown = Math.max(0, (this.cooldown || 0) - dt)
    const r = this.route
    if (!r) return null
    for (let i = r.length - 1; i >= this.index; i--) {
      if (this.ground.trace(p,r[i]) < 1) continue
      this.index = i
      this.remaining = distance(p,r[i]) + r[i].tail
      return this.target = r[i]
    }
    if (!this.cooldown) {
      this.rebuild(p)
      this.cooldown = .25
    }
    return this.target
  }
}

const turns = [0, .34,-.34, .65,-.65, .94,-.94, 1.26,-1.26, 1.58,-1.58, 1.88,-1.88]

// Local look-ahead around walking bodies. Test the closest point *on* each
// candidate stride so two people close together cannot form a false gap.
// Persist a side for the duration of a pass to avoid oscillating in a crowd.
export function stepAround(ground, p, q, list, pace, memory) {
  const toward = bearing(p,q)
  const reach = Math.min(distance(p,q),clamp(pace*.40,.72,1.48))
  const near = list.filter(n => n !== p && n !== q && n.enabled !== false &&
    Math.abs(p.z-n.z)<1.22 && Math.abs(n.x-p.x)<reach+.78 && Math.abs(n.y-p.y)<reach+.78)
  let best = -Infinity, angle = toward
  for (const shift of turns) {
    const a = toward + shift
    const ux = Math.cos(a), uy = Math.sin(a)
    const end = offset(p,a,reach)
    const wall = ground.trace(p,end)
    let clearance = wall
    for (const n of near) {
      const x = n.x-p.x, y = n.y-p.y
      const along = x*ux + y*uy
      if (along <= 0) continue
      const radius = (n.radius ?? .58) + .055
      const across = Math.abs(x*uy - y*ux)
      if (across >= radius) continue
      const first = along - Math.sqrt(radius*radius - across*across)
      clearance = Math.min(clearance, Math.max(0,first)/Math.max(.01,reach))
    }
    if (!shift && clearance >= .9999) { memory.side = 0; break }
    const score = 3.6 * clearance + Math.cos(shift) - (memory.side && shift*memory.side<0 ? .43 : 0)
    if (score > best) { best = score; angle = a }
  }
  if (Math.abs(angleGap(toward,angle)) > .28) memory.side = Math.sign(angle-toward)
  return angle
}

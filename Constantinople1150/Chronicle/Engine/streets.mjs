import { angleGap, approach, bearing, clamp, distance, turn, offset } from './ground.mjs'

const wrap = n => n - Math.floor(n)
const step = 1 / 30
const site = ([x,y,z,wait,radius]) => ({ x,y,z,wait,radius })
const unobstructed = point => point.role !== 2 && !point.seated
const ringRadius = 4.85

// Cut from the money changer to the first confrontation. Put any arriving
// walkers on the last stop on their own surveyed route outside the ring.
// During the take, leave their route cursor in place until the rush is over.
function makeRoom(n,ring) {
  if (!n.way || !unobstructed(n) || distance(n.base,ring)>ringRadius) return
  for (let i=1;i<=n.stops.length;i++) {
    const k = (n.target+n.stops.length-i)%n.stops.length
    const p = n.stops[k]
    if (distance(p,ring)<=ringRadius) continue
    n.target = (k+1)%n.stops.length
    n.wait = 0
    Object.assign(n.base,p,{a:bearing(p,ring)})
    n.x = p.x; n.y = p.y; n.z = p.z; n.a = n.base.a
    n.blend = 0
    remember(n)
    break
  }
}

// On the cut to the alley, let cross traffic step out of the way. Use
// the original path as the return point. Never step through a stall or
// borrow a spot on the other side of a raised kerb.
function clearRun(n,run,ground) {
  const b = n.base
  if (!n.way || !unobstructed(n) || distance(b,run.origin)>29) return null
  const angle = angleGap(run.axis,bearing(run.origin,b))
  const radius = distance(run.origin,b)
  const along = radius*Math.cos(angle)
  const side = radius*Math.sin(angle)
  if (along<-.38 || along>25 || Math.abs(side)>3.8) return null
  const sign = Math.abs(side)>.65 ? Math.sign(side) : along<12.5 ? 1 : -1
  const dir = run.axis + sign*Math.PI/2
  for (let d=3.95-sign*side; d>.18; d-=.2) {
    const p = offset(b,dir,d)
    const z = ground.height(p.x,p.y)
    if (z!==null && Math.abs(z-b.z)<.2 && ground.trace(b,p)===1) return {...p,z}
  }
  return null
}

function resident(data, path, index) {
  const stops = path.stops.map(site)
  const rig = data.models[path.name]
  const way = stops.length > 1
  const base = { ...stops[0], a: path.a }
  const n = {
    ...base, id: index, name: path.name, rig, path, stops, base, way,
    target: way ? 1 : 0, total: 0, wait: path.wait,
    seated: !!(path.flags & 2), voice: path.flags >> 2, role: path.role, scale: path.scale,
    day: !!(path.flags & 1), enabled: true, rest: path.rest, gait: path.gait,
    blend: way && path.wait <= 0 ? 1 : 0, action: path.role === 1 ? 1 : 0,
    dx: 0, dy: 0, pace: rig.gait * path.tempo * path.scale / rig.tracks[2].seconds,
    radius: .48 * path.scale, previous: {}
  }
  remember(n)
  return n
}

function remember(n) {
  const p = n.previous
  p.x = n.x; p.y = n.y; p.z = n.z; p.a = n.a
  p.gait = n.gait; p.rest = n.rest; p.blend = n.blend
}

// Render between completed simulation ticks. Foot and rest cycles always
// advance across the wrap. Interpolating their raw phases can play a whole
// stride backwards in the last 1/30 second of a loop.
export function sample(n, t, out = {}) {
  const p = n.previous
  out.x = p.x + (n.x - p.x) * t
  out.y = p.y + (n.y - p.y) * t
  out.z = p.z + (n.z - p.z) * t
  out.a = p.a + angleGap(p.a, n.a) * t
  out.gait = wrap(p.gait + wrap(n.gait - p.gait) * t)
  out.rest = wrap(p.rest + wrap(n.rest - p.rest) * t)
  out.blend = p.blend + (n.blend - p.blend) * t
  out.action = n.action
  out.rig = n.rig
  return out
}

function routeStep(n, dt) {
  if (!n.way) return
  const b = n.base
  const stop = n.stops[n.target]
  if (n.wait > 0) {
    n.wait = Math.max(0, n.wait - dt)
    const task = n.path.home?.plan[(n.target+n.stops.length-1) % n.stops.length]
    if (task) b.a = turn(b.a, task[1], 3.9, dt)
    return
  }
  const d = distance(b, stop)
  const travel = n.pace * dt
  const alpha = Math.min(1, travel / Math.max(.00001, d))
  if (d > .00001) b.a = turn(b.a, bearing(b, stop), 10, dt)
  b.x += (stop.x - b.x) * alpha
  b.y += (stop.y - b.y) * alpha
  b.z += (stop.z - b.z) * alpha
  b.radius += (stop.radius - b.radius) * alpha
  if (d <= travel) {
    n.target = (n.target+1) % n.stops.length
    n.wait = stop.wait
  }
}

function pass(n, other, gap, weight, neighbour = null) {
  const b = n.base
  if (Math.abs(other.z - b.z) > 1.6) return
  const dx = b.x - other.x, dy = b.y - other.y
  if (Math.abs(dx) > gap + .76 || Math.abs(dy) > gap + .76) return
  const d = Math.sqrt(dx * dx + dy * dy)
  // Look a step ahead, then choose a stable side for the complete pass.
  if (n.way && n.wait <= 0) {
    const vx = Math.cos(b.a), vy = Math.sin(b.a)
    const ahead = -vx * dx - vy * dy
    const side = vx * dy - vy * dx
    const parallel = neighbour?.way && Math.cos(b.a-neighbour.base.a) > .7
    if (ahead < (parallel ? -.91 : -.26) || ahead > 1.32 || Math.abs(side) >= gap) return
    // Walkers overtaking along one centreline would both choose their right.
    // Reserve opposite sides of the lane until the other is past.
    const sideChoice = parallel && Math.abs(side) < .18
      ? Math.sign((n.pace - neighbour.pace) || (n.id - neighbour.id))
      : Math.abs(side) < .065 ? -1 : Math.sign(side)
    const amount = (gap - Math.abs(side)) * clamp(Math.min(1.32-ahead, .96+ahead) * 2.2, 0, 1) * weight
    const dir = sideChoice
    n.dx -= vy * amount * dir
    n.dy += vx * amount * dir
  } else if (d < gap) {
    const amount = (gap-d) * weight / Math.max(.001, d)
    n.dx += dx * amount
    n.dy += dy * amount
  }
}

export class Streets {
  constructor(data, ground) {
    this.data = data
    this.ground = ground
    this.reset()
  }

  reset() {
    this.people = this.data.paths.map((p, id) => resident(this.data, p, id))
    this.clock = 0
    this.accumulator = 0
    this.neighbours = []
  }

  get alpha() { return clamp(this.accumulator / step, 0, 1) }

  // Path point radius describes lateral room, not the body. Keep the
  // collision band narrow around a moving visitor and skip distant levels.
  around(p, actors) {
    const near = this.neighbours
    near.length = 0
    near.push(...actors)
    for (const n of this.people) {
      if (n.enabled && Math.abs(n.z - p.z) < 1.22 && Math.abs(n.x - p.x) < 1 &&
          Math.abs(n.y - p.y) < 1) near.push(n)
    }
    return near
  }

  advance(dt, { player, people, hour, fighting, opponent, encounter } = {}) {
    const night = hour === 'night'
    if (encounter?.type==='rush') {
      if (!this.ring || this.ring.origin!==encounter.origin) {
        this.ring = {...offset(encounter.origin,encounter.axis,2.85), origin:encounter.origin}
        for (const n of this.people) makeRoom(n,this.ring)
      }
    } else this.ring = null
    for (const n of this.people) n.enabled = !(night && n.day)
    this.accumulator += dt
    while (this.accumulator + 1.e-9 >= step) {
      this.accumulator -= step
      this.clock += step
      for (const n of this.people) {
        remember(n)
        const rest = n.rig.tracks[n.action]
        n.rest = wrap(n.rest + step * n.path.tempo / rest.seconds)
        const run = encounter?.type==='chase'
        if (run && !n.aside && n.way) n.aside = clearRun(n,encounter,this.ground)
        if (n.aside) {
          const end = run ? n.aside : n.base
          const gap = distance(n,end)
          const pace = run ? 1.94 : n.pace
          const f = Math.min(1,pace*step/Math.max(.0001,gap))
          const d = f*gap
          n.x += (end.x-n.x)*f
          n.y += (end.y-n.y)*f
          n.z = this.ground.height(n.x,n.y) ?? n.z
          const face = gap>.12 ? end : run ? encounter.maria : null
          n.a = turn(n.a,face ? bearing(n,face) : n.base.a,9,step)
          n.gait = wrap(n.gait+d/(n.rig.gait*n.scale))
          n.total += d
          n.blend = approach(n.blend,clamp(d/(.77*n.pace*step),0,1),13,step)
          if (!run && f>=1) n.aside = null
          continue
        }
        const watching = this.ring && n.way && distance(n.base,this.ring)<=ringRadius
        if (watching) n.base.a = turn(n.base.a,bearing(n.base,encounter.petros),5,step)
        else routeStep(n, step)
      }
      for (const n of this.people) {
        if (n.aside || !unobstructed(n)) continue
        const b = n.base
        n.dx = n.dy = 0
        const sparring=fighting || encounter?.type==='lesson'
        if (player) pass(n, player, sparring ? 1.64 : .84, 1)
        if (encounter?.lamp) pass(n,encounter.lamp,.69,1)
        if (people) for (const actor of people) pass(n, actor, sparring && actor === opponent ? 1.65 : .74, 1)
        if (encounter?.watchers) for (const lookout of encounter.watchers) pass(n,lookout,.78,1)
        if (n.way) {
          for (const other of this.people) {
            if (!other.enabled || other === n || Math.abs(other.base.x - b.x) > 1.5 ||
                Math.abs(other.base.y - b.y) > 1.5) continue
            pass(n, other.base, .63, other.way ? .59 : 1, other)
          }
        }
        let nextX = b.x, nextY = b.y, nextZ = b.z
        const magnitude = Math.hypot(n.dx, n.dy)
        if (magnitude > .001 && b.radius > .001) {
          const limit = Math.min(magnitude, b.radius, n.way ? 1.1 : .53) / magnitude
          const x = b.x + n.dx * limit, y = b.y + n.dy * limit
          const h = this.ground.height(x, y)
          if (h !== null && Math.abs(h - b.z) < .21 && this.ground.trace(b, { x, y }) === 1) {
            nextX = x; nextY = y; nextZ = h
          }
        }
        const x = approach(n.x, nextX, 10, step)
        const y = approach(n.y, nextY, 10, step)
        const z = approach(n.z, nextZ, 13, step)
        const travel = Math.hypot(x-n.x, y-n.y)
        const speed = travel / step
        let angle = b.a
        if (player && !n.way && n.enabled && distance(n, player) < 2.64 && n.role === 0) {
          const look = bearing(n, player) - b.a
          angle += clamp(Math.atan2(Math.sin(look), Math.cos(look)), -.42, .42) *
            (.62 + .38 * Math.cos((this.clock + n.id) * 1.71))
        }
        n.x = x; n.y = y; n.z = z
        n.a = turn(n.a, angle, 8, step)
        n.total += travel
        n.gait = wrap(n.gait + travel / (n.rig.gait * n.scale))
        n.blend = approach(n.blend, clamp(speed / (.77*n.pace), 0, 1), 13, step)
        if (n.blend < .003) n.blend = 0
        if (n.blend > .997) n.blend = 1
      }
    }
  }
}

// The same clip layout is used by the renderer and the CPU pose check.
// Each joint occupies three vec4s. Interpolate adjacent bone samples and
// cross-fade from a stationary pose over the first footfall.
export function writePose(out, offset, n, tracks) {
  const width = n.rig.joints * 12
  const rest = tracks[n.action], walk = tracks[2]
  const t = (n.rest % 1) * rest.frames, r = Math.floor(t), base = width*r
  const next = r + 1 < rest.frames ? base + width : 0
  const a = (t-r) * (1 - n.blend), b = 1 - n.blend - a
  const s = (n.gait % 1) * walk.frames, i = Math.floor(s), foot = width*i
  const other = i + 1 < walk.frames ? foot + width : 0
  const c = (s-i)*n.blend, d = n.blend - c
  const A = rest.buffer, B = walk.buffer
  if (!n.blend) {
    for (let k = 0; k < width; k++) out[offset+k] = A[base+k]*b + A[next+k]*a
  } else if (n.blend === 1) {
    for (let k = 0; k < width; k++) out[offset+k] = B[foot+k]*d + B[other+k]*c
  } else {
    for (let k = 0; k < width; k++) out[offset+k] =
      A[base+k]*b + A[next+k]*a + B[foot+k]*d + B[other+k]*c
  }
}

export function readTakes(buffer, descriptor) {
  const { name, joints, tracks } = descriptor
  const values = new Float32Array(buffer)
  let offset = 0
  const list = tracks.map(t => {
    const start = offset
    offset += 12 * joints * t.frames
    return { ...t, buffer: values.subarray(start, offset) }
  })
  if (values.length !== offset) throw Error('Damaged motion ' + (name || descriptor.motion))
  return list
}

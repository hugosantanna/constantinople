// Positions in game logic always use District metres. Three's vertical axis is
// applied only at the rendering boundary. The survey includes body clearance.
export const clamp = (n, min, max) => Math.max(min, Math.min(n, max))
export const distance = (p, q) => Math.hypot(q.x - p.x, q.y - p.y)
export const bearing = (p, q) => Math.atan2(q.y - p.y, q.x - p.x)
export const angleGap = (a, b) => Math.atan2(Math.sin(b - a), Math.cos(b - a))
export const approach = (a, b, speed, dt) => b + (a - b) * Math.exp(-speed * dt)
export const turn = (a, b, speed, dt) => a + angleGap(a, b) * (1 - Math.exp(-speed * dt))
export const offset = (p, a, d) => ({ x: p.x + d * Math.cos(a), y: p.y + d * Math.sin(a) })

class Frontier {
  queue = []

  put(i, cost) {
    const q = this.queue
    let k = q.length
    while (k > 0) {
      const parent = (k - 1) >> 1
      if (q[parent].cost <= cost) break
      q[k] = q[parent]
      k = parent
    }
    q[k] = { i, cost }
  }

  take() {
    const q = this.queue
    const first = q[0], last = q.pop()
    if (q.length) {
      let k = 0
      while (2 * k + 1 < q.length) {
        let child = 2 * k + 1
        if (child + 1 < q.length && q[child + 1].cost < q[child].cost) child++
        if (q[child].cost >= last.cost) break
        q[k] = q[child]
        k = child
      }
      q[k] = last
    }
    return first.i
  }
}

export class Ground {
  constructor(params, buffer) {
    this.config = params
    this.field = new Int16Array(buffer)
    this.w = params.width
    this.h = params.height
    this.step = params.step
    if (this.field.length !== this.w * this.h || !(this.step > 0)) throw Error('Invalid ground survey')
  }

  sample(i, j) {
    if (i < 0 || j < 0 || i >= this.w || j >= this.h) return this.config.blocked
    return this.field[j * this.w + i]
  }

  height(x, y) {
    const u = (x - this.config.x) / this.step, v = (y - this.config.y) / this.step
    const first = this.sample(Math.round(u), Math.round(v))
    if (first === this.config.blocked || first === undefined) return null
    const i = Math.floor(u), j = Math.floor(v)
    let z = 0, w = 0
    for (let b = j; b <= j + 1; b++) for (let a = i; a <= i + 1; a++) {
      const value = this.sample(a, b)
      if (value === this.config.blocked || Math.abs(first - value) > 298) continue
      const weight = (1 - Math.abs(u - a)) * (1 - Math.abs(v - b))
      z += weight * value
      w += weight
    }
    return z / (1000 * w)
  }

  nearest(x, y, radius = 2) {
    if (!Number.isFinite(x + y + radius) || radius < 0) return null
    const z = this.height(x, y)
    if (z !== null) return { x, y, z }
    const u = Math.round((x - this.config.x) / this.step)
    const v = Math.round((y - this.config.y) / this.step)
    const r = Math.ceil(radius / this.step)
    if (u < -r || v < -r || u >= this.w + r || v >= this.h + r) return null
    let best = null, bestD = radius ** 2
    for (let j = Math.max(0, v - r); j <= Math.min(this.h - 1, v + r); j++) {
      for (let i = Math.max(0, u - r); i <= Math.min(this.w - 1, u + r); i++) {
        const h = this.sample(i, j)
        if (h === this.config.blocked) continue
        const a = this.config.x + this.step * i, b = this.config.y + this.step * j
        const d = (x - a) ** 2 + (y - b) ** 2
        if (d <= bestD) {
          bestD = d
          best = { x: a, y: b, z: h / 1000 }
        }
      }
    }
    return best
  }

  stop(routes, route, key) {
    const [x, y, , pitch, yaw] = routes[route][key]
    const pos = this.nearest(x, y)
    if (!pos) throw Error('Unreachable stop ' + route + '.' + key)
    return { ...pos, a: yaw * Math.PI / 180, pitch: pitch * Math.PI / 180 }
  }

  // Trace every crossed grid square, including a check against squeezing
  // through two touching corners. Return the clear fraction for camera collision.
  trace(a, b) {
    const x = (a.x - this.config.x) / this.step + .5, y = (a.y - this.config.y) / this.step + .5
    const dx = (b.x - a.x) / this.step, dy = (b.y - a.y) / this.step
    if (!Number.isFinite(x + y + dx + dy)) return 0
    let i = Math.floor(x), j = Math.floor(y), h = this.sample(i, j)
    const blocked = this.config.blocked
    if (h === blocked) return 0
    const sx = Math.sign(dx), sy = Math.sign(dy)
    const tx = dx ? Math.abs(1 / dx) : Infinity, ty = dy ? Math.abs(1 / dy) : Infinity
    let cx = sx ? (sx < 0 ? x - i : i + 1 - x) * tx : Infinity
    let cy = sy ? (sy < 0 ? y - j : j + 1 - y) * ty : Infinity
    while (cx < 1 || cy < 1) {
      const at = Math.min(cx, cy)
      if (Math.abs(cx - cy) < 1e-8) {
        if (this.sample(i + sx, j) === blocked && this.sample(i, j + sy) === blocked) return at
        i += sx
        j += sy
        cx += tx
        cy += ty
      } else if (cx < cy) {
        cx += tx
        i += sx
      } else {
        cy += ty
        j += sy
      }
      const n = this.sample(i, j)
      if (n === blocked || Math.abs(n - h) > 324) return at
      h = n
    }
    return 1
  }

  move(p, dx, dy, avoid = []) {
    const sx = p.x, sy = p.y
    const n = Math.ceil(Math.hypot(dx, dy) / (this.step * .48))
    if (!n || !Number.isFinite(n)) return 0
    dx /= n
    dy /= n
    const attempt = (x, y) => {
      const z = this.height(x, y)
      if (z === null || Math.abs(z - p.z) > .324 || this.trace(p, { x, y }) < 1) return false
      for (const q of avoid) {
        const d = (x - q.x) ** 2 + (y - q.y) ** 2
        if (d < (q.radius ?? .58) ** 2 && d < (p.x - q.x) ** 2 + (p.y - q.y) ** 2) return false
      }
      p.x = x
      p.y = y
      p.z = z
      return true
    }
    for (let k = 0; k < n; k++) {
      if (attempt(p.x + dx, p.y + dy)) continue
      if (Math.abs(dx) >= Math.abs(dy)) {
        if (dx && attempt(p.x + dx, p.y)) continue
        if (dy && attempt(p.x, p.y + dy)) continue
      } else {
        if (dy && attempt(p.x, p.y + dy)) continue
        if (dx && attempt(p.x + dx, p.y)) continue
      }
      break
    }
    return Math.hypot(p.x - sx, p.y - sy)
  }

  // Search on a sparse grid, but test each edge against the full survey. Try
  // narrower spacing when a shop entrance falls between two coarse samples.
  path(a, b) {
    if (!a || !b || this.height(a.x, a.y) === null || this.height(b.x, b.y) === null) return null
    if (this.trace(a, b) === 1) return [a, b]
    for (const stride of [4, 2, 1]) {
      const found = this.search(a, b, stride)
      if (found) return found
    }
    return null
  }

  search(a, b, stride) {
    const step = stride * this.step
    const origin = this.config
    const frontier = new Frontier()
    const visited = new Map()
    const endX = (b.x - origin.x) / step, endY = (b.y - origin.y) / step
    const blocked = this.config.blocked
    const width = Math.ceil(this.w / stride)
    const push = (i, j, parent, initial) => {
      if (this.sample(i * stride, j * stride) === blocked) return
      const key = j * width + i
      const previous = visited.get(key)
      if (previous?.closed) return
      const x = origin.x + i * step, y = origin.y + j * step
      const cost = parent ? parent.cost + (i === parent.i || j === parent.j ? 1 : Math.SQRT2)
        : Math.hypot(x - a.x, y - a.y) / step
      if (previous && cost >= previous.cost) return
      const node = { i, j, x, y, cost, parent }
      if (this.trace(initial || parent, node) < 1) return
      visited.set(key, node)
      const dx = Math.abs(endX - i), dy = Math.abs(endY - j)
      const h = Math.max(dx, dy) + (Math.SQRT2 - 1) * Math.min(dx, dy)
      frontier.put(key, cost + h * 1.08)
    }
    const si = Math.round((a.x - origin.x) / step), sj = Math.round((a.y - origin.y) / step)
    for (let i = -2; i <= 2; i++) for (let j = -2; j <= 2; j++) push(si + i, sj + j, null, a)
    while (frontier.queue.length && visited.size < 155000) {
      const p = visited.get(frontier.take())
      if (p.closed) continue
      p.closed = true
      if (Math.abs(p.i - endX) < 3 && Math.abs(p.j - endY) < 3 && this.trace(p, b) === 1) {
        const backwards = [b]
        for (let q = p; q; q = q.parent) backwards.push({ x: q.x, y: q.y, z: this.height(q.x, q.y) })
        const path = [a]
        let n = backwards.length
        while (n > 0) {
          let take = n - 1
          while (take > 0 && this.trace(path.at(-1), backwards[take - 1]) === 1) take--
          path.push(backwards[take])
          n = take
        }
        return path
      }
      for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) {
        if (i || j) push(p.i + i, p.j + j, p)
      }
    }
    return null
  }
}

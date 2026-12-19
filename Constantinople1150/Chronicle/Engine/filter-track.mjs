import { angleGap, approach, clamp, distance } from './ground.mjs'

// A reversible camera study on the surveyed WalkFilm marks. Each pose has
// the same location and aim when reached by playback, stepping or a seek.
// The campaign never advances, and no character is moved between saves.
const marks = ['Road', 'Gutter', 'Shade', 'Lintel', 'Portico', 'Inside', 'Worktop', 'Hearth']
const fps = 30
const smooth = t => t * t * (3 - 2 * t)

export class ReviewTrack {
  constructor({ data, ground }) {
    this.fps = fps
    this.frames = []
    this.stops = []
    let travelled = 0
    let prev = ground.stop(data.routes, 'WalkFilm', marks[0])
    let height = prev.z
    this.frames.push({ ...prev })
    this.stops.push({ mark: marks[0], frame: 0 })
    for (const mark of marks.slice(1)) {
      const next = ground.stop(data.routes, 'WalkFilm', mark)
      const path = ground.path(prev, next)
      if (!path) throw Error('No surveyed path to WalkFilm.' + mark)
      const lengths = path.slice(1).map((p, i) => distance(path[i], p))
      const span = lengths.reduce((a, b) => a + b, 0)
      const pace = 1.29 + .66 * smooth(clamp((span - 1.6) / 4.66, 0, 1))
      const count = Math.max(1, Math.ceil(fps * span / pace))
      let leg = 0, passed = 0
      for (let i = 1; i <= count; i++) {
        const step = i / count, along = step * span
        while (leg < lengths.length - 1 && along > passed + lengths[leg]) {
          passed += lengths[leg++]
        }
        const start = path[leg], end = path[leg + 1]
        const k = (along - passed) / Math.max(1e-6, lengths[leg])
        const x = start.x + k * (end.x - start.x)
        const y = start.y + k * (end.y - start.y)
        const z = ground.height(x, y)
        if (z === null) throw Error('WalkFilm left the surveyed ground at ' + mark)
        height = approach(height, z, 21, 1 / fps)
        const phase = (travelled + along) * 9.2
        const bob = .011 * Math.sin(phase)
        const t = smooth(step)
        const a = prev.a + angleGap(prev.a, next.a) * t
        const pitch = prev.pitch + (next.pitch - prev.pitch) * t + .0012 * Math.sin(phase)
        this.frames.push({ x, y, z: height + bob, a, pitch })
      }
      this.stops.push({ mark, frame: this.frames.length - 1 })
      travelled += span
      prev = next
    }
    this.distance = travelled
    this.end = this.frames.length - 1
    this.seek(0)
  }

  seek(frame) {
    this.position = clamp(frame, 0, this.end)
    this.frame = Math.round(this.position)
    return this.frames[this.frame]
  }

  advance(dt) {
    return this.seek(this.position + dt * this.fps)
  }
}

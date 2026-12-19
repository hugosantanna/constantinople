// Original willow, cloth and cord study. Metres, +Y up, +Z towards the
// index finger. The basket hangs from (0,0,0), not from its centre of mass.
import * as THREE from 'three'

const { sin, cos, PI, sqrt } = Math
const TAU = 2 * PI
const vec = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z)
const xAxis = vec(1), yAxis = vec(0, 1), zAxis = vec(0, 0, 1)
const samples = (n, at) => Array.from({ length: n + 1 }, (_, i) => at(i / n, i))
const circle = n => samples(n, u => [cos(TAU * u), sin(TAU * u)])
const tape = [[1,0],[.88,1],[-.88,1],[-1,0],[-.88,-1],[.88,-1],[1,0]]
const twine = circle(5)
const willow = 0xbe8f56, shade = 0x91643d, pale = 0xe2bd80
const indigo = 0x295873, piping = 0x518ba0, red = 0xbf482a, silk = 0xffdb98

// Narrow flecks along each split cane. Wrap at both ends without a seam.
// Local generation keeps the source texture, UV density and seed together.
function fibres(cloth = false) {
  const size = 128
  const data = new Uint8Array(size * size * 4)
  let seed = 1743
  function noise() {
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0
    return seed / 4294967296
  }
  for (let i = 0; i < size; i++) {
    const tone = 177 + noise() * 55
    const phase = noise() * TAU
    for (let j = 0; j < size; j++) {
      const weft = ((i >> 1) + (j >> 1)) % 2
      const twist = (weft ? i : j) % 2
      const v = cloth ? 125 + 91 * twist + 36 * noise() :
        tone + 25 * noise() + 19 * sin(j * TAU / size + phase) - (noise() > .989 ? 43 : 0)
      const c = Math.min(255, v)
      data.set([c, c, c, 255], (i * size + j) * 4)
    }
  }
  const map = new THREE.DataTexture(data, size, size, THREE.RGBAFormat)
  map.magFilter = THREE.LinearFilter
  map.minFilter = THREE.LinearMipmapLinearFilter
  map.anisotropy = 4
  map.wrapS = map.wrapT = THREE.RepeatWrapping
  map.generateMipmaps = map.needsUpdate = true
  return map
}

// Sweep a flat or round cross-section. Bake contact darkening at each
// crossing into the fibre colour. Each complete rigid part is one draw.
class Reeds {
  positions = []
  normals = []
  colors = []
  uv = []
  indices = []

  strand(path, axis, w, h, dye, cross = twine, tint = () => 1) {
    const start = this.positions.length / 3
    const base = new THREE.Color(dye)
    let length = 0
    const count = cross.length
    for (let i = 0; i < path.length; i++) {
      const p = path[i]
      if (i) length += p.distanceTo(path[i - 1])
      const t = vec().subVectors(path[i + 1] ?? p, path[i - 1] ?? p).normalize()
      const guide = typeof axis === 'function' ? axis(i) : axis
      const v = vec().crossVectors(t, guide).normalize()
      const u = vec().crossVectors(v, t)
      const factor = tint(i)
      for (let j = 0; j < count; j++) {
        const [a, b] = cross[j]
        const q = p.clone().addScaledVector(u, a * w).addScaledVector(v, b * h)
        const n = vec().addScaledVector(u, a * h).addScaledVector(v, b * w).normalize()
        this.positions.push(q.x, q.y, q.z)
        this.normals.push(n.x, n.y, n.z)
        this.uv.push(length * 9, j / (count - 1))
        const k = factor * (cross === tape && !b ? .78 : 1)
        this.colors.push(base.r * k, base.g * k, base.b * k)
        if (i && j) {
          const last = start + i * count + j
          this.indices.push(last - count - 1, last - count, last - 1, last - 1, last - count, last)
        }
      }
    }
    if (path[0].distanceToSquared(path.at(-1)) < 1e-10) return
    // Cap the exposed ends. Keep straight sides and end grain separate.
    for (const i of [0, path.length - 1]) {
      const p = path[i], n = p.clone().sub(path[i ? i - 1 : 1]).normalize()
      const cap = this.positions.length / 3
      this.positions.push(p.x, p.y, p.z)
      this.normals.push(n.x, n.y, n.z)
      this.uv.push(.5, .5)
      this.colors.push(base.r * .65, base.g * .65, base.b * .65)
      for (let j = 0; j < count; j++) {
        const at = 3 * (start + i * count + j)
        this.positions.push(this.positions[at], this.positions[at + 1], this.positions[at + 2])
        this.normals.push(n.x, n.y, n.z)
        this.uv.push(.5 + cross[j][0] / 2, .5 + cross[j][1] / 2)
        this.colors.push(base.r * .81, base.g * .81, base.b * .81)
        if (j) this.indices.push(cap, cap + j + (i ? 0 : 1), cap + j + (i ? 1 : 0))
      }
    }
  }

  mesh(material, name) {
    const g = new THREE.BufferGeometry()
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.positions, 3))
    g.setAttribute('normal', new THREE.Float32BufferAttribute(this.normals, 3))
    g.setAttribute('color', new THREE.Float32BufferAttribute(this.colors, 3))
    g.setAttribute('uv', new THREE.Float32BufferAttribute(this.uv, 2))
    g.setIndex(this.indices)
    g.computeBoundingBox()
    g.computeBoundingSphere()
    const mesh = new THREE.Mesh(g, material)
    mesh.name = name
    mesh.castShadow = mesh.receiveShadow = true
    return mesh
  }
}

function bowl(b) {
  const ribs = 32, rows = 12
  const ellipse = (a, y, r = 0) => {
    const arc = y * (1 - y)
    return vec((.098 + .035 * y + .022 * arc + r) * sin(a),
      -.330 + .159 * y + .0012 * sin(3 * a + y) * y,
      (.133 + .044 * y + .028 * arc + r) * cos(a))
  }
  for (let i = 0; i < ribs; i++) {
    const a = TAU * i / ribs
    b.strand(samples(rows, y => ellipse(a, y)), vec(cos(a), 0, -sin(a)),
      .0042, .0018, i % 3 ? shade : willow, tape, j => .86 + .1 * cos(j + i))
  }
  for (let i = 0; i < rows; i++) {
    const weave = j => cos(PI * (i + j / 2))
    b.strand(samples(2 * ribs, (u, j) => ellipse(TAU * u,
      (i + .5 + .065 * sin(7 * u * TAU + .9 * i)) / rows, .0041 * weave(j))),
      yAxis, .00625, .0013, [willow, 0xc59a65, 0xd4a766, 0xb58353][i % 4],
      tape, j => (.85 + .17 * weave(j)) * (.85 + .15 * i / rows))
  }
  // Crossing floor reeds sit on a coiled foot, with the first and last
  // crossings buried in that coil. The inside stays legible when empty.
  for (let pass = 0; pass < 2; pass++) {
    const a = pass ? .133 : .098, d = pass ? .098 : .133
    const n = pass ? 8 : 6, m = pass ? 6 : 8
    for (let i = -n; i <= n; i++) {
      const across = a * i / (n + .45)
      const reach = d * sqrt(1 - (across / a) ** 2)
      const path = samples(2 * m + 2, u => {
        const p = reach * (2 * u - 1)
        const y = -.330 + .00155 * cos(PI * (i + p / d * (m + .45) + pass))
        return pass ? vec(p, y, across) : vec(across, y, p)
      })
      b.strand(path, pass ? zAxis : xAxis, .0075, .0013, pass ? willow : shade, tape)
    }
  }
  for (const y of [0, 1]) {
    b.strand(samples(48, u => ellipse(TAU * u, y)), yAxis, .0056, .006, shade, circle(7))
    // Opposing turns of willow secure the upper edge and foot.
    for (const direction of [-1, 1]) {
      const line = samples(128, u => {
        const a = TAU * u
        const p = ellipse(a, y, direction * .0051 * sin(22 * a))
        p.y += direction * .0051 * cos(22 * a)
        return p
      })
      b.strand(line, yAxis, .0023, .0023, direction > 0 ? pale : willow)
    }
  }
}

// Straight at the grip, arched around the loaves, tucked into the sides.
// Six fine rods surround a thicker central reed, as in the workshop plate.
function handle(b) {
  const arc = samples(14, u => {
    const a = PI * u / 2
    return vec(0, .169 * (cos(a) - 1), .061 + .112 * sin(a))
  })
  arc.push(vec(0, -.195, .166))
  const path = [...arc.map(p => vec(0, p.y, -p.z)).reverse(), ...arc]
  b.strand(path, xAxis, .0061, .0061, shade, circle(8))
  for (let j = 0; j < 6; j++) {
    const line = path.map((p, i) => {
      const t = vec().subVectors(path[i + 1] ?? p, path[i - 1] ?? p).normalize()
      const a = TAU * j / 6 + .65 * t.y
      return p.clone().addScaledVector(xAxis, .0084 * cos(a))
        .addScaledVector(vec().crossVectors(t, xAxis), .0084 * sin(a))
    })
    b.strand(line, xAxis, .00421, .00421, j % 2 ? willow : 0xd4a566, circle(6))
  }
  for (const sign of [-1, 1]) {
    for (let j = 0; j < 5; j++) {
      const y = -.132 - .007 * j
      const t = Math.acos(1 + y / .169)
      const p = samples(12, u => vec(.013 * cos(TAU * u), y + .002 * cos(TAU * u),
        sign * (.061 + .112 * sin(t)) + .013 * sin(TAU * u)))
      b.strand(p, yAxis, .0034, .0025, j === 2 ? shade : pale)
    }
    // Each leg passes through the rim and under its binding.
    for (const side of [-1, 1]) {
      const p = samples(16, u => vec(side * (.016 + .004 * sin(TAU * u)),
        -.172 + .012 * cos(TAU * u), sign * (.176 + .011 * sin(TAU * u))))
      b.strand(p, xAxis, .004, .002, willow, tape)
    }
  }
}

function sleeve(b) {
  b.strand(samples(20, u => vec(0, 0, .12 * (u - .5))), xAxis, .0157, .0157,
    indigo, circle(16), i => .86 + .16 * cos(i * 2.7))
  for (const sign of [-1, 1]) {
    for (const [width, pos, col] of [[.003, .059, piping], [.00095, .055, silk]]) {
      const p = samples(20, u => vec(.0155 * sin(u * TAU), .0155 * cos(u * TAU), sign * pos))
      b.strand(p, zAxis, width, width * .85, col, circle(6))
    }
  }
  b.strand([vec(0, .0156, -.058), vec(0, .0156, .058)], xAxis, .0042, .0023, red, circle(8))
  for (let j = 0; j < 6; j++) {
    const p = samples(6, u => vec((u - .5) * (j === 5 ? .019 : .012),
      .0147 + .0036 * sin(PI * u), -.046 + .018 * j + .004 * u))
    b.strand(p, zAxis, .0015, .0012, silk)
  }
}

function tie(b) {
  // The bright knot sits beyond the fingers on the front riser.
  for (let j = 0; j < 3; j++) {
    b.strand(samples(20, u => vec(.015 * cos(TAU * u), .016 * sin(TAU * u),
      (j - 1) * .006 + .002 * sin(TAU * u))), zAxis, .0033, .0034, red)
  }
  for (const k of [-1, 1]) {
    const loop = samples(20, u => vec(-.014 - .012 * sin(TAU * u),
      k * .015 * (1 - cos(TAU * u)), .009 * sin(TAU * u)))
    b.strand(loop, zAxis, .004, .0028, k > 0 ? red : 0xe16d43, tape)
    const end = samples(12, u => vec(-.016 + .009 * sin(TAU * u + k) - .006 * u,
      -(.053 + k * .012) * u, k * (.005 + .018 * u) + .018 * u))
    b.strand(end, zAxis, .0056, .0021, k > 0 ? 0xb83521 : 0xd5552c, tape)
    b.strand(end.map(p => p.clone().add(vec(-.002, 0, .002))), zAxis, .0009, .0008, pale)
  }
}

// Earlier libraries used planar UVs on the display loaf. For those only,
// project a local copy from beneath the bread to avoid streaks on the rim.
function roundCrust(source) {
  const surface = source.clone()
  const { position, uv } = surface.attributes
  for (let i = 0; i < position.count; i++) {
    const x = position.getX(i), y = position.getY(i), z = position.getZ(i)
    const r = Math.hypot(x, z)
    const scale = r > 1e-6 ? .326 * Math.atan2(r, y + .009) / r : 0
    uv.setXY(i, .5 + x * scale, .5 + z * scale)
  }
  if (surface.index) surface.computeTangents()
  else surface.deleteAttribute('tangent')
  return surface
}

export class BasketProp {
  constructor(library) {
    this.object = new THREE.Group()
    this.object.name = 'Zoe’s basket'
    const material = (map, bumpScale) => new THREE.MeshStandardMaterial({
      roughness: .93, map, vertexColors: true, bumpMap: map, bumpScale
    })
    this.material = material(fibres(), .00017)
    this.cloth = material(fibres(true), .00019)
    this.parts = []
    const part = (name, draw, surface = this.cloth) => {
      const batch = new Reeds()
      draw(batch)
      const mesh = batch.mesh(surface, name)
      this.object.add(mesh)
      this.parts.push(mesh)
      return mesh
    }
    this.reeds = part('Willow body', b => { bowl(b); handle(b) }, this.material)
    this.grip = part('Indigo sleeve', sleeve)
    this.edge = part('Loose edge', b => {
      b.strand(samples(8, u => vec(.018 * u, .0038 * sin(PI * u), u * .002)),
        zAxis, .0085, .0018, piping, tape)
    })
    this.grip.add(this.edge)
    this.edge.position.set(.003, .0157, .044)
    this.mark = part('Witness knot', tie)
    this.mark.position.set(0, -.006, .09)
    this.mark.rotation.x = .38
    this.bread = []
    if (library?.loaded.has('loaf')) {
      const mapped = library.loaded.get('loaf')?.descriptor?.crustUV === 1
      for (let i = 0; i < 3; i++) {
        const seat = new THREE.Group()
        const loaf = library.copy('loaf')
        const crust = loaf.getObjectByName('loaf_HotCrust')
        if (!mapped && crust?.geometry?.attributes.uv) {
          this.crust ??= roundCrust(crust.geometry)
          crust.geometry = this.crust
        }
        seat.name = 'Loaf ' + (i + 1)
        // Small rounds stand on edge, their stamped faces towards the ends.
        loaf.scale.setScalar(i === 1 ? .67 : .61)
        loaf.position.y = -.056 * loaf.scale.y
        seat.add(loaf)
        this.object.add(seat)
        this.bread.push(seat)
      }
    }
    this.set({ loaves: 0, seam: 0, tucked: true, marked: true })
  }

  // The destination is authoritative. The same pose can be reconstructed
  // from scratch or played backward by a workbench without a live campaign.
  set(state, move = '', progress = 1) {
    const t = THREE.MathUtils.smoothstep(progress, 0, 1)
    const { seam = 0, tucked, marked, loaves = 0 } = state
    this.grip.visible = !!(loaves || marked || (move === 'cut' && t < 1))
    this.grip.rotation.z = -PI / 2 * (seam - (move === 'roll' ? 1 - t : 0))
    const fold = tucked ? (move === 'tuck' ? t : 1) : 0
    this.edge.visible = fold < 1
    this.edge.rotation.z = -.24 - fold * 1.2
    const tied = move === 'tie' ? t : move === 'cut' ? 1 - t : marked ? 1 : 0
    this.mark.visible = tied > .001
    this.mark.scale.set(tied, tied, .45 + .55 * tied)
    for (let i = 0; i < this.bread.length; i++) {
      const seat = this.bread[i]
      seat.visible = i < loaves
      seat.position.set(0, i === 1 ? -.225 : -.234, (i - 1) * .079)
      seat.rotation.set((i ? 1 : -1) * PI / 2, i * .6, 0)
    }
    return this
  }

  release() {
    this.object.removeFromParent()
    for (const part of this.parts) part.geometry.dispose()
    this.crust?.dispose()
    this.material.map.dispose()
    this.material.dispose()
    this.cloth.map.dispose()
    this.cloth.dispose()
  }
}

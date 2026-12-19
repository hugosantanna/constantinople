import * as THREE from 'three'

// A lantern and a daylight aperture can share the same renderer slot. Do not
// teleport a lit source between them when their distance ranking changes.
const temperatures = [
  [1700, 0xff7629], [2050, 0xff8e42], [2400, 0xffa454], [3000, 0xffbd79],
  [4300, 0xffdaad], [5250, 0xfff0db], [6200, 0xfffaf1], [6800, 0xe2efff]
]
function tint(temperature) {
  const i = temperatures.findIndex(([k]) => temperature <= k)
  if (i === 0) return new THREE.Color(temperatures[0][1])
  if (i === -1) return new THREE.Color(temperatures.at(-1)[1])
  const [a, start] = temperatures[i - 1], [b, end] = temperatures[i]
  return new THREE.Color(start).lerp(new THREE.Color(end), (temperature - a) / (b - a))
}

export function lampSources(data) {
  const sources = data.lights.map(([x, y, z, kind, lumens, radius, temp], id) => ({
    position: new THREE.Vector3(x, z, y), id, kind, radius: radius / 100, color: tint(temp),
    intensity: lumens / (4 * Math.PI), score: 0, active: false
  }))
  for (const [x, y, z, yaw, , , , , tag] of data.models?.BurningBillets?.instances || []) {
    if (tag !== 'LiveHearth') continue
    const mouth = new THREE.Vector3(x, z, y)
    const angle = THREE.MathUtils.degToRad(yaw)
    const out = new THREE.Vector3(-Math.sin(angle), 0, Math.cos(angle))
    // bakehouse.py supplies one oil light over the coal bed and a second
    // warm spill at the lip. Extend the latter into the room to approximate
    // the wide opening rather than concentrating all energy in its masonry.
    for (const source of sources) {
      if (source.kind !== 'Oil' || source.position.distanceTo(mouth) > 1.5) continue
      const throat = new THREE.Vector3().subVectors(source.position, mouth).dot(out) < 0
      source.kind = throat ? 'Coals' : 'Hearth'
      source.radius = throat ? 2.36 : 4.4
      if (!throat) {
        source.position.addScaledVector(out, .39)
        source.position.y += .071
        source.color.setHex(0xff9850)
      }
    }
  }
  return sources
}

function strength(light, state) {
  switch (light.kind) {
    case 'Hearth': return 3.18 * state.fire
    case 'Coals': return 1.97 * state.fire
    case 'ShopDay': return 3.7 * state.window
    case 'SkyFill': return .54 * state.window
    case 'Vesper': return state.vesper
    default: return state.oil
  }
}

// Broad return light from the whole district. Samples represent diffuse
// energy, so a distant lamp stays warm even outside the small direct-light
// budget. One scalar per independently controlled circuit. The texture is
// generated once per load and never re-uploaded as the sun moves.
const fullPower = { oil: 1, vesper: 1, window: 1, fire: 1 }
export function lampVolume(sources, region, reduced) {
  if (!region) return null
  const span = region.width * region.pitch, reach = region.height * region.pitch
  const spacing = Math.max(reduced ? 2.5 : 1.3, span / 256, reach / 256)
  const w = Math.ceil(span / spacing), h = Math.ceil(reach / spacing), layers = 18
  const pixels = new Uint8Array(w * h * layers * 4)
  const dx = span / w, dy = reach / h
  for (const src of sources) {
    const { x, z, y } = src.position
    const oil = src.kind === 'Oil', evening = src.kind === 'Vesper'
    const aperture = src.kind === 'ShopDay' || src.kind === 'SkyFill'
    const component = oil ? 0 : evening ? 1 : aperture ? 2 : 3
    const range = src.radius * 1.18
    const radius2 = range * range
    const energy = strength(src, fullPower) * src.intensity * 127.5
    const beginX = Math.max(0, Math.floor((x - range - region.x) / dx))
    const beginZ = Math.max(0, Math.floor((z - range - region.y) / dy))
    const endX = Math.min(w, Math.ceil((x + range - region.x) / dx))
    const endZ = Math.min(h, Math.ceil((z + range - region.y) / dy))
    for (let i = 0; i < layers; i++) {
      // Finer near the floor and coarser up to the high windows of the nave.
      const elevation = 1.5 * 2 ** (i / 3) - 2.5
      const rise = (elevation - y) ** 2
      if (rise >= radius2) continue
      for (let v = beginZ; v < endZ; v++) {
        const row = (i * h + v) * w
        const side = rise + (region.y + (v + .5) * dy - z) ** 2
        for (let u = beginX; u < endX; u++) {
          const distance2 = side + (region.x + (u + .5) * dx - x) ** 2
          if (distance2 >= radius2) continue
          const falloff = 1 - (distance2 / radius2) ** 2
          const add = energy * falloff * falloff / (distance2 + 3.6)
          const p = (row + u) * 4 + component
          pixels[p] = Math.min(255, Math.round(pixels[p] + add))
        }
      }
    }
  }
  const map = new THREE.Data3DTexture(pixels, w, h, layers)
  map.minFilter = map.magFilter = THREE.LinearFilter
  map.needsUpdate = true
  return map
}

function flutter(source, time) {
  const phase = source.id * 1.41
  const kind = source.kind
  if (kind === 'ShopDay' || kind === 'SkyFill') return 1
  const hearth = kind === 'Coals' || kind === 'Hearth'
  const a = hearth ? 1.3 : phase
  const slow = Math.sin(time * 7.12 + a) * Math.cos(time * 1.93 + a * .2)
  const fast = Math.sin(time * 17.49 + phase) + .45 * Math.cos(time * 26.7 - phase)
  return 1 + (hearth ? .063 : .029) * slow + (hearth ? .026 : .013) * fast
}

const focus = new THREE.Vector3()
export function assignLamps(rig, eye, dt, immediate) {
  const { lamps, candidates, power, options } = rig
  // Camera cuts and named comparison shots must not inherit the priority
  // bonus of lights from another room.
  if (immediate) {
    for (const lamp of lamps) {
      const slot = lamp.userData
      if (slot.source !== undefined) candidates[slot.source].active = false
      slot.source = undefined
      slot.fade = 0
    }
  }
  rig.select -= dt
  if (rig.select <= 0 || immediate) {
    rig.select = .1
    const choices = []
    focus.copy(eye).addScaledVector(rig.look, 2.65)
    for (const source of candidates) {
      const d2 = source.position.distanceToSquared(eye)
      if (d2 > (source.radius + 10) ** 2 || source.intensity <= 0) continue
      const energy = strength(source, power) * source.intensity
      if (energy <= .0001) continue
      const view = source.position.distanceToSquared(focus)
      const priority = source.kind === 'Hearth' || source.kind === 'Coals' ? 1.93 : 1
      source.score = energy * (.64 / (d2 + 3) + .84 / (view + 4)) * priority * (source.active ? 1.18 : 1)
      choices.push(source)
    }
    choices.sort((a, b) => b.score - a.score || a.id - b.id)
    rig.selected = choices.slice(0, lamps.length)
  }
  const waiting = rig.selected.filter(source => !source.active)
  for (const lamp of lamps) {
    const slot = lamp.userData
    let source = candidates[slot.source]
    const keep = source && rig.selected.includes(source)
    if (source && !keep) {
      slot.fade = immediate ? 0 : Math.max(0, slot.fade - 5.7 * dt)
      if (slot.fade === 0) {
        source.active = false
        slot.source = undefined
        source = null
      }
    }
    if (!source && waiting.length) {
      source = waiting.shift()
      slot.source = source.id
      source.active = true
      slot.fade = immediate ? 1 : 0
      lamp.position.copy(source.position)
      lamp.color.copy(source.color)
      lamp.distance = source.radius
    }
    if (!source) {
      lamp.intensity = 0
      continue
    }
    if (keep) slot.fade = immediate ? 1 : Math.min(1, slot.fade + dt * 4.9)
    const fade = slot.fade * slot.fade * (3 - 2 * slot.fade)
    lamp.intensity = source.intensity * strength(source, power) * fade *
      options.lamps * flutter(source, rig.clock)
  }
}

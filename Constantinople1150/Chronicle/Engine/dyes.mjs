import { Color } from 'three'

// The workshop edits the generator's recipe. Its live preview approximates
// dyed regions from the vertex tints, leaving skin, teeth and hardware intact.
export const swatches = ['dye', 'trim', 'accent', 'hose', 'leather', 'hair', 'eyes']
export const bounds = {
  age: [20, 77, 1], height: [1.46, 1.94, .001], mass: [-.44, .55, .001],
  muscle: [.02, .55, .001], gait: [.7, 1.2, .001], gesture: [.35, 1.2, .001],
  boot: [.12, .38, .001], hem: [.1, .64, .001], portrait: [0, 7, 1]
}

function assert(valid, key) {
  if (!valid) throw new TypeError(key)
}

function fields(record, template, key) {
  assert(record && typeof record === 'object' && !Array.isArray(record) &&
    Object.keys(record).length === Object.keys(template).length &&
    Object.keys(template).every(name => Object.hasOwn(record, name)), key)
}

export function checkRecipe(data, source) {
  // The first public trials held exactly the four bakery roles. Keep an
  // incomplete or misspelled six-role file distinguishable from one of them.
  if (source.zoe && source.stranger && data && Object.keys(data).length === 4 &&
      ['anna', 'irene', 'leon', 'player'].every(id => Object.hasOwn(data, id))) {
    data = { ...data, zoe: source.zoe, stranger: source.stranger }
  }
  if (source.changer && source.maria && source.petros && data && Object.keys(data).length === 6 &&
      ['anna','irene','leon','player','zoe','stranger'].every(id=> Object.hasOwn(data,id))) {
    data = { ...data, petros:source.petros, changer:source.changer, maria:source.maria }
  }
  fields(data, source, 'cast')
  for (const [id, spec] of Object.entries(data)) {
    fields(spec, source[id], id)
    for (const key of swatches) {
      assert(typeof spec[key] === 'string' && /^#[0-9a-f]{6}$/i.test(spec[key]), id + '.' + key)
    }
    for (const [key, [min, max, step]] of Object.entries(bounds)) {
      const value = spec[key]
      assert(Number.isFinite(value) && value >= min && value <= max &&
        (step !== 1 || Number.isInteger(value)), id + '.' + key)
    }
    const unit = n => Number.isFinite(n) && n >= 0 && n <= 1
    assert(Array.isArray(spec.form) && spec.form.length === 3 && spec.form.every(unit) &&
      Math.abs(spec.form.reduce((a, b) => a + b, 0) - 1) <= .00001, id + '.form')
    fields(spec.features, source[id].features, id + '.features')
    for (const [feature, value] of Object.entries(spec.features)) assert(unit(value), id + '.' + feature)
    for (const key of ['name', 'trade']) {
      fields(spec[key], source[id][key], id + '.' + key)
      for (const text of Object.values(spec[key])) {
        assert(typeof text === 'string' && text.trim().length && text.length < 120, id + '.' + key)
      }
    }
  }
  return structuredClone(data)
}

export class Recipes {
  constructor(source) {
    this.source = source
    this.data = structuredClone(source)
    this.states = [JSON.stringify(source)]
    this.index = 0
  }
  record() {
    const snapshot = JSON.stringify(this.data)
    if (snapshot === this.states[this.index]) return false
    this.states.splice(this.index + 1, Infinity, snapshot)
    if (this.states.length > 60) this.states.shift()
    this.index = this.states.length - 1
    return true
  }
  load(data) {
    this.data = checkRecipe(data, this.source)
    this.record()
  }
  seek(offset) {
    if (!this.states[this.index + offset]) return false
    this.index += offset
    this.data = JSON.parse(this.states[this.index])
    return true
  }
}

const channels = {
  Homespun: ['dye', 'accent', 'hose', 'trim'], WovenBands: ['trim', 'accent', 'dye'],
  Brocade: ['trim', 'accent', 'dye'], Cobbler: ['leather'], MadderWool: ['accent', 'dye', 'hose'],
  Iris: ['eyes'], Lock: ['hair']
}
function swatchValues(source) {
  return Object.fromEntries(swatches.map(key => [key, new Color(source[key])]))
}

export class Dyes {
  constructor(root, source) {
    this.parts = []
    this.totals = {}
    if (!source) return
    const colors = swatchValues(source)
    root.traverse(part => {
      const keys = channels[part.material?.name]
      if (!keys || !part.isMesh || !part.geometry.attributes.color) return
      const geometry = part.geometry.clone()
      const src = part.geometry.attributes.color
      const paint = geometry.attributes.color
      const indices = new Map(keys.map(key => [key, []]))
      for (let i = 0; i < src.count; i++) {
        const x = src.getX(i), y = src.getY(i), z = src.getZ(i)
        const length = x*x + y*y + z*z
        if (length < .0005) continue
        let best, bestError = .036
        for (const key of keys) {
          const { r, g, b } = colors[key]
          const s = (r*x + g*y + b*z) / (r*r + g*g + b*b)
          if (s < .28 || s > 2.45) continue
          const error = ((x-s*r)**2 + (y-s*g)**2 + (z-s*b)**2) / length + Math.abs(Math.log(s)) * .004
          if (error < bestError) { best = key; bestError = error }
        }
        if (best) indices.get(best).push(i)
      }
      for (const [key, ids] of indices) this.totals[key] = (this.totals[key] || 0) + ids.length
      this.parts.push({ part, base: part.geometry, src, paint, indices, colors })
      part.geometry = geometry
    })
    this.source = source
  }

  apply(spec) {
    if (!this.parts.length) return
    const next = swatchValues(spec)
    const clamp = n => Math.min(1, Math.max(0, n))
    for (const { src, paint, indices, colors } of this.parts) {
      for (const [key, ids] of indices) {
        const { r, g, b } = colors[key]
        const a = next[key]
        const rr = a.r === r ? 1 : a.r / Math.max(r, .002)
        const gg = a.g === g ? 1 : a.g / Math.max(g, .002)
        const bb = a.b === b ? 1 : a.b / Math.max(b, .002)
        for (const i of ids) paint.setXYZ(i, clamp(src.getX(i)*rr), clamp(src.getY(i)*gg), clamp(src.getZ(i)*bb))
      }
      paint.needsUpdate = true
    }
  }

  release() {
    for (const { part, base } of this.parts) {
      part.geometry.dispose()
      part.geometry = base
    }
    this.parts = []
  }
}

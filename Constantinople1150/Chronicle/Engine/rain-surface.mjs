import * as THREE from 'three'

// Surface tables belong to a district load. Never carry a wet floor across
// worlds, even when an inspector compares two versions of the same walk.
const states = new WeakMap()
function surfaceState(surfaces) {
  if (states.has(surfaces)) return states.get(surfaces)
  const state = {
    materials: new Set(),
    cityRain: { value: new THREE.Vector2() },
    cityRainGrid: { value: new THREE.Vector4() },
    cityRainRoofs: { value: null }
  }
  states.set(surfaces, state)
  return state
}

// The caller owns the atlas and can share it with drop and splash placement.
// A late first bind recompiles the district once. The same program can dry
// completely and take another shower without a weather-dependent rebuild.
export function bindRainSurface(surfaces, roofs) {
  const state = surfaceState(surfaces)
  const texture = roofs?.texture ?? null
  if (texture) {
    const { x, y, z, w } = roofs.grid
    if (![x, y, z, w].every(Number.isFinite) || z <= 0 || w <= 0) throw Error('Invalid rain grid')
    state.cityRainGrid.value.copy(roofs.grid)
  }
  const previous = state.cityRainRoofs.value
  state.cityRainRoofs.value = texture
  if (!!previous !== !!texture) {
    for (const material of state.materials) material.needsUpdate = true
  }
}

const fraction = n => Number.isFinite(n) ? Math.min(1, Math.max(0, n)) : 0

// An exposed street can stay wet in sunlight. The first component only
// disturbs water that is already present. The second governs film and stain.
export function setRainSurface(surfaces, { rain = 0, wetness = 0 } = {}) {
  surfaceState(surfaces).cityRain.value.set(fraction(rain), fraction(wetness))
}

// The two ranks of free shafts sit beneath one roof. Their true positions
// come from the placed meshes, because arcade bays vary in width. Keep
// the general roof projection if the arrangement changes in a later bake.
export function colonnade(models) {
  const table = new Float32Array(16 * 4).fill(-1024)
  const rows = [[], []]
  for (const [name, model] of Object.entries(models || {})) {
    if (!name.startsWith('StoaSupport')) continue
    if (!Array.isArray(model?.instances)) return table
    for (const position of model.instances) {
      if (!Array.isArray(position)) return table
      const [x,y,z] = position
      if (![x,y,z].every(Number.isFinite)) return table
      const along = .96053679*(x+128) - .27815299*(y-116)
      const across = .27815299*(x+128) + .96053679*(y-116)
      if (along < -96.2 || along > -10.8 || Math.abs(Math.abs(across)-6.066) > .01 ||
          Math.abs(z+.448) > .01) return table
      const tint = name.endsWith('4') ? .08 : name.endsWith('5') ? .19 : .436
      rows[Number(across>0)].push([along,tint])
    }
  }
  if (rows.some(row => row.length !== 16)) return table
  rows.forEach((row, side) => {
    row.sort(([a],[b]) => a-b).forEach((p,i) => table.set(p, 4*i+2*side))
  })
  return table
}

export function rainBindings(surfaces, material, models) {
  const state = surfaceState(surfaces)
  state.materials.add(material)
  material.addEventListener('dispose', () => state.materials.delete(material))
  const { cityRain, cityRainGrid, cityRainRoofs } = state
  const bindings = { cityRain, cityRainGrid, cityRainRoofs }
  return () => {
    if (!cityRainRoofs.value) return null
    bindings.cityStoa ??= { value: colonnade(models) }
    return bindings
  }
}

// The low three flags continue to mean cutout, foliage and thin transmission.
// Reserve the next bits only on known ground finishes. Keep icon panels,
// roofs, clothing and church floors independent of these street materials.
const finishes = [
  ['RegiaVia', 'RegiaSilver', 'RegiaPaving', 'RegiaPatch'],
  ['Road', 'Causeway', 'PaleFlags', 'Setts', 'SlabLight', 'SlabGrey', 'SmallGrey', 'Flags', 'Steps', 'FadedStep'],
  ['Shady'],
  ['Slip', 'Gravel', 'ClayLoam', 'Rubble'],
  ['Bedrock', 'Limestone', 'MarbleCut', 'Blocks', 'StoaBase', 'StoaFoot', 'DoorStone']
]
const ground = new Map(finishes.flatMap((group, i) => group.map(name => [name, (i+1) << 3])))
export function rainFlags(name) {
  return ground.get(name) || 0
}

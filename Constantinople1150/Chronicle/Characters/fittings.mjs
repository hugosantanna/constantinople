// A fitting owns geometry and a rest rig for interchange. In play, clone
// only the renderable parts and bind them to the wearer's live skeleton.
// This leaves one mixer driving the body, clothing and carried equipment.
export const fittingIds = Object.freeze(['quilted', 'sash', 'sash_quilted', 'wraps', 'wraps_view'])

export function loadout(actor, equipment = {}) {
  const vest = equipment?.armor === 'quilted'
  const wraps = equipment?.accessory === 'wraps'
  if (actor === 'player_view') return wraps ? ['wraps_view'] : []
  if (actor !== 'player') return []
  const ids = vest ? ['quilted'] : []
  if (wraps) ids.push('wraps')
  if (equipment?.accessory === 'sash') ids.push(vest ? 'sash_quilted' : 'sash')
  return ids
}

const wearers = new WeakMap()

function sameRig(host, donor) {
  return host.bones.length === donor.bones.length && host.bones.every((bone, i) =>
    donor.bones[i].name === bone.name && host.boneInverses[i].equals(donor.boneInverses[i]))
}

function mount(actor, source, id) {
  const { descriptor, scene } = source
  if (descriptor.kind !== 'fitting' || descriptor.actor !== actor.id ||
      descriptor.appearance !== actor.actor.appearance) {
    throw new Error('Rebuild actor and fitting together: ' + id)
  }
  let rig
  actor.object.traverse(part => {
    if (!rig && part.isSkinnedMesh) rig = part.skeleton
  })
  if (!rig) throw new Error('Missing wearer skeleton: ' + actor.id)
  const parts = []
  scene.traverse(part => {
    if (!part.isSkinnedMesh) return
    if (!sameRig(rig, part.skeleton)) throw new Error('Incompatible fitting skeleton: ' + id)
    const garment = part.clone(false)
    // Supplying the existing bind matrix is essential. Omitting it would
    // recompute every inverse bind against the current animated pose.
    garment.bind(rig, part.bindMatrix)
    garment.frustumCulled = false
    garment.castShadow = garment.receiveShadow = descriptor.actor !== 'player_view'
    garment.userData.fitting = id
    parts.push(garment)
  })
  if (!parts.length) throw new Error('Empty fitting: ' + id)
  return parts
}

// Called on characters backed by Engine/actors.mjs or an equivalent review
// fixture. Missing entries in an older or partially loaded library are safe.
export function equip(actor, equipment) {
  if (!actor?.object || !actor?.library?.loaded) return []
  const state = wearers.get(actor.object) ?? new Map()
  const next = loadout(actor.id, equipment).filter(id => actor.library.loaded.has(id) &&
    (id !== 'sash_quilted' || actor.library.loaded.has('quilted')))
  if (!state.size && !next.length) return []
  for (const id of next) {
    if (!state.has(id)) state.set(id, mount(actor, actor.library.loaded.get(id), id))
  }
  for (const [id, parts] of state) {
    const selected = next.includes(id)
    for (const part of parts) {
      if (selected && part.parent !== actor.object) actor.object.add(part)
      if (!selected && part.parent) part.removeFromParent()
    }
  }
  wearers.set(actor.object, state)
  return next
}

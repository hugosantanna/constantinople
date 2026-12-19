import { Dyes } from './dyes.mjs'
import { cloth, cloths } from './outfit.mjs'
import { equip } from '../Characters/fittings.mjs'

// The first cast manifests only carry a hash. Keep their measured colours so
// a cached first edition can still be dressed after a source update.
const baseline = {
  accent: '#974835', dye: '#375e75', trim: '#d8ae6d', hose: '#4c3831',
  leather: '#553521', hair: '#332218', eyes: '#644028'
}

export function costume(actor, equipment, color) {
  if (!actor) return
  const shade = cloth(color)
  const key = [equipment.armor, equipment.accessory, shade].join('/')
  if (key === actor.costume) return
  actor.costume = key
  // Select dyeable panels before attaching a belt, weapon or padded coat.
  if (!actor.fabric && shade !== 'original') {
    const source = actor.actor.swatches || actor.library.assets.player.swatches || baseline
    equip(actor, {})
    actor.fabric = new Dyes(actor.object, source)
  }
  if (actor.fabric) {
    if (shade === 'original') {
      actor.fabric.release()
      actor.fabric = null
    } else {
      const [accent, dye, trim] = cloths[shade].colors
      actor.fabric.apply({ ...actor.fabric.source, accent, dye, trim })
    }
  }
  actor.wearing = equip(actor, equipment)
}

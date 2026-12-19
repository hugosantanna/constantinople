import { offset } from './ground.mjs'

// The player may spend several minutes looking back at the exchange.
// Leon keeps hold until the player really looks away or Menas screens
// the scene. The two outcomes share the same resting pose on the flags.
export function bowlPart(c, line, duelEnded = false) {
  if (c.fighting || duelEnded) return null
  if (c.encounter?.type==='rush' || c.encounter?.type==='chase') return 'coins'
  const phase = line?.node?.startsWith('table.') ? line.node.split('.')[1] :
    c.table?.link ? c.table.state.phase : null
  if (!phase || phase==='done') return null
  if (phase==='reckoning' && c.table?.state.screen) return 'covered'
  if (['truce','bargain','swap'].includes(phase)) return 'wages'
  return 'coins'
}

export class CoveredBowl {
  constructor(scene,library) {
    this.library=library
    this.scene=scene
  }

  update(c,part) {
    if (part!=='covered' || !this.library.loaded.has('coin_bowl')) {
      if (this.object) this.object.visible=false
      return
    }
    const home=c.sites.leon.home
    const position=offset(home,home.a+Math.PI-.84,.44)
    const floor=c.ground.height(position.x,position.y)
    if (floor==null) {
      if (this.object) this.object.visible=false
      return
    }
    if (!this.object) {
      this.object=this.library.copy('coin_bowl')
      this.object.getObjectByName('loose_coins').visible=false
      this.object.rotation.x=Math.PI
      this.scene.add(this.object)
    }
    this.object.visible=true
    this.object.position.set(position.x,floor+this.library.assets.coin_bowl.rim,position.y)
  }

  release() {
    this.object?.removeFromParent()
  }
}

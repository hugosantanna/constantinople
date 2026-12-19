import * as THREE from 'three'

// Concentrate drips on projecting edges above the street. The survey has
// no cloth tags, so reject high facades, thin poles and isolated ornaments.
// Positions are stable in the district grid as the listener turns or walks.
const directions = [[1,0],[0,1],[-1,0],[0,-1]]
const hash = (x,y) => {
  let h = Math.imul(x,375761393) + Math.imul(y,668265263)
  h = Math.imul(h ^ (h >>> 13),1274126177)
  return ((h ^ (h >>> 16)) >>> 0)/4294967296
}

export class Eaves {
  constructor(roofs, capacity = 420) {
    this.roofs = roofs
    this.attr = new THREE.InstancedBufferAttribute(new Float32Array(capacity*4),4)
    this.attr.setUsage(THREE.DynamicDrawUsage)
    this.capacity = capacity
    this.count = 0
    this.roof = {}
    this.test = {}
  }

  sample(x,y) {
    const { roofs, attr, test } = this
    const { pitch:p, grid } = roofs
    const u = Math.round((x-grid.x)/(p*5))*5
    const v = Math.round((y-grid.y)/(p*5))*5
    if (u === this.u && v === this.v) return this.count
    this.u = u
    this.v = v
    const h = Math.ceil(9.8/p)
    let n = 0
    for (let j=v-h; j<v+h; j++) for (let i=u-h; i<u+h; i++) {
      if (n === this.capacity || hash(i,j) > .53) continue
      const a = grid.x + (i+.5)*p, b = grid.y + (j+.5)*p
      const q = roofs.sample(a,b,this.roof)
      if (!q || q.top<1.64 || q.top>5.4 || q.top-q.under>.45) continue
      for (const [dx,dy] of directions) {
        if (!roofs.sample(a+dx*p,b+dy*p,test) || test.top>.5 || test.cover>.51) continue
        const bottom = test.top
        if (!roofs.sample(a-dx*p,b-dy*p,test) || Math.abs(q.top-test.top)>.33) continue
        // Start on the outer side of the cut, clear of the shaded floor.
        attr.setXYZW(n++,a+dx*p*.73,b+dy*p*.73,q.under-.014,bottom)
        break
      }
    }
    this.count = n
    if (n) attr.needsUpdate = true
    return n
  }
}

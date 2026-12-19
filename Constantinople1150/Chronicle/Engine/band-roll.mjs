import * as THREE from 'three'
import { matrixFor } from './assets.mjs'
import { loomPainter } from '../Story/loom-paint.mjs'
import { distance } from './ground.mjs'

// FrameLoom0 in District/Tools/weaving.py. Coordinates below are local
// Three space. +Z points out of the shop and the axle runs along X.
const axle=.931, front=2.137/2, radius=.117, width=.346
const contact=radius*Math.PI*.5
const turn=.125, end=.461
const TAU=Math.PI*2

// Distance along the cloth starts on the bed and follows a quarter of a
// circle onto the free surface. Folds open only after the tangent point.
export function rollPoint(u,s,phase=0) {
  const edge=Math.abs(u-.5)*2
  const x=(u-.5)*width-.094
  if (s<=0) return [x,axle+radius,front+s]
  if (s<=contact) return [x,axle+radius*Math.cos(s/radius),front+radius*Math.sin(s/radius)]
  const t=(s-contact)/end
  const weight=t*t*(3-2*t)
  const wave=Math.sin(4.7*TAU*u+.45*t)+.51*Math.cos(7*TAU*u-.8*t)
  const folds=.012*(1+wave)+.009*edge**4
  // Hem shortenings compensate for fabric gathered in the free flutes.
  return [x+.009*weight*(.5-u),
    axle-end*t+weight*(.007*wave+.005*edge+.008*u),
    front+radius+weight*(folds+.005*Math.sin(phase+u*2.6))]
}

function card(pitch) {
  const steps=54, rows=46
  const positions=[],ink=[],uv=[],indices=[]
  const span=.0001*pitch*24
  // Keep the actual repeat pitch. The two narrow borders sit outside
  // the repeat and can be read several metres down the lane.
  const vertex=(u,s,tint,fade=1)=>{
    positions.push(...rollPoint(u,s))
    uv.push(width*u/span,(s+turn)/span)
    ink.push(tint.r*fade,tint.g*fade,tint.b*fade)
  }
  const white=new THREE.Color(0xffffff), blue=new THREE.Color(0x445472),gold=new THREE.Color(0xe6b35c)
  const stripe=i=>i===0 || i===steps || i===3 || i===steps-3 ? blue : i===1 || i===steps-1 ? gold : white
  for(let j=0;j<=rows;j++) {
    const s=(turn+contact+end)*j/rows-turn
    for(let i=0;i<=steps;i++) {
      const a=positions.length/3
      vertex(i/steps,s,stripe(i),j<=2 ? .72+j*.11 : j===rows ? .78 : 1)
      if (i && j) indices.push(a-steps-2,a-1,a,a-steps-2,a,a-steps-1)
    }
  }
  // Folded warp ends. One mesh and one material for the cloth and tassels.
  for (let k=0;k<87;k++) {
    const u=(k+.5)/87, v=u+.0011*Math.sin(3*k)
    const height=.018+.009*(.5+.5*Math.cos(15.3*k))
    const index=positions.length/3, tint=stripe(Math.round(u*steps))
    vertex(u-.005,contact+end-.003,tint,.82)
    vertex(u+.005,contact+end-.003,tint,.83)
    vertex(v-.003,contact+end+height,tint)
    vertex(v+.003,contact+end+height,tint)
    indices.push(index,index+2,index+3,index,index+3,index+1)
  }
  const geo=new THREE.BufferGeometry()
  geo.setIndex(indices)
  geo.setAttribute('position',new THREE.Float32BufferAttribute(positions,3))
  geo.setAttribute('color',new THREE.Float32BufferAttribute(ink,3))
  geo.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2))
  geo.computeVertexNormals()
  geo.computeBoundingSphere()
  return geo
}

function map(bytes,size,srgb=false) {
  const pixel=new Uint8Array(size*size*4)
  for(let i=0,j=0;i<bytes.length;i+=3,j+=4) {
    pixel[j]=bytes[i]; pixel[j+1]=bytes[i+1]; pixel[j+2]=bytes[i+2]; pixel[j+3]=255
  }
  const m=new THREE.DataTexture(pixel,size,size)
  if (srgb) m.colorSpace=THREE.SRGBColorSpace
  m.wrapS=m.wrapT=THREE.RepeatWrapping
  m.magFilter=THREE.LinearFilter
  m.minFilter=THREE.LinearMipmapLinearFilter
  m.generateMipmaps=true
  m.anisotropy=4
  m.needsUpdate=true
  return m
}

export function rollSample(draft,maps,frame) {
  const geo=card(draft.pitch)
  const {size}=maps
  const orm=map(maps.orm,size)
  const material=new THREE.MeshStandardMaterial({
    map:map(maps.base,size,true),normalMap:map(maps.normal,size),
    normalScale:new THREE.Vector2(.58,-.58),roughnessMap:orm,aoMap:orm,aoMapIntensity:.82,
    vertexColors:true,side:THREE.DoubleSide
  })
  const mesh=new THREE.Mesh(geo,material)
  mesh.name='Street loom · sample'
  mesh.userData.draft=JSON.stringify(draft)
  mesh.matrixAutoUpdate=false
  mesh.matrix.copy(matrixFor(frame))
  mesh.matrixWorldNeedsUpdate=true
  mesh.receiveShadow=mesh.castShadow=true
  return mesh
}

// Stand just in front of the bench and look down at the falling edge.
// Zoom changes the lens rather than driving it through the two uprights.
export function rollerShot(frame,view,aspect) {
  const matrix=matrixFor(frame)
  const narrow=Math.max(0,Math.min(1,(1.22-aspect)/.78))
  const angle=view.yaw*Math.PI/180
  const target=new THREE.Vector3(-.094,.722-narrow*.087,front+.119)
  const eye=target.clone().add(new THREE.Vector3(1.13*Math.sin(angle),.312,1.13*Math.cos(angle)))
  target.applyMatrix4(matrix)
  eye.applyMatrix4(matrix)
  const aim=target.clone().sub(eye)
  const tangent=(.557+narrow*.075)/view.zoom
  return {eye,depth:aim.length(),yaw:Math.atan2(aim.z,aim.x),
    pitch:Math.atan2(aim.y,Math.hypot(aim.x,aim.z)),fov:360/Math.PI*Math.atan(tangent)}
}

export class BandRoll {
  constructor(scene) { this.scene=scene }

  update(c,view) {
    const b=c.band
    const near=b?.site && !b.site.offstage && distance(b.site,c.player)<19
    if (this.mesh) this.mesh.visible=!!near
    if (!near) {
      if (this.owner && this.owner!==b) this.release()
      return
    }
    const option=view?.draft
    if (this.owner===b && this.state===b.state && this.work===b.work && this.option===option) return
    const draft=option==='draft' ? b.state.draft : option==='band' ? b.result.draft : b.cloth
    if (!draft) return
    const key=JSON.stringify([b.site.frame,draft])
    this.owner=b
    this.option=option
    this.state=b.state
    this.work=b.work
    if (this.key===key) return
    this.key=key
    this.painter??=loomPainter()
    this.painter.render(draft,maps=>{
      if (this.key!==key) return
      const mesh=rollSample(draft,maps,b.site.frame)
      this.clear()
      this.mesh=mesh
      this.scene.add(mesh)
    })
  }

  clear() {
    if (!this.mesh) return
    const {material,geometry}=this.mesh
    this.mesh.removeFromParent()
    for(const tex of [material.map,material.normalMap,material.roughnessMap]) tex.dispose()
    material.dispose()
    geometry.dispose()
    this.mesh=null
  }

  release() {
    this.painter?.close()
    this.key=this.owner=this.painter=this.state=this.work=this.option=null
    this.clear()
  }
}

import * as THREE from 'three'
import { loadGeometry,matrixFor } from './assets.mjs'
const stone=new THREE.Color(0xffe9ce)
const cloud=new THREE.Color(0xb9d2f5)
const fire=new THREE.Color(0xffb464)

// This is a fresh copy of the mesh. Put the flame after the wax so one
// draw range can snuff it in colour and shadow, without a shader variant.
export function sortWick(geometry,surfaces) {
  const flame=surfaces.findIndex(m=>m.name==='Flame')
  const wick=surfaces.findIndex(m=>m.name==='Fit_Flame')
  const ids=geometry.attributes.aSurface.array, index=geometry.index.array
  const body=[],tip=[]
  for(let i=0;i<index.length;i+=3) {
    const part=ids[index[i]]===wick?tip:body
    part.push(index[i],index[i+1],index[i+2])
  }
  index.set(body)
  index.set(tip,body.length)
  if (flame>=0) for(const i of tip) ids[i]=flame
  return body.length
}

// Keep the light anchored to its bronze stand as the camera orbits. The
// church model includes a burning wick. On the street the wick shares the
// evening circuit with the lights under the colonnade.
export class PracticeLight {
  constructor(scene,district) {
    this.scene=scene
    this.district=district
  }

  load() {
    if (this.pending) return this.pending
    const {data,materials}=this.district
    const model=data.models.Fit_Candelabrum_Standing
    if (!model) return
    this.pending=loadGeometry(model,model.levels[0]).then(geometry=>{
      if (this.closed) return geometry.dispose()
      this.stand=sortWick(geometry,data.surfaces)
      materials.prepare(geometry,model)
      const lamp=this.model=new THREE.InstancedMesh(geometry,materials.lit,1)
      lamp.name='Market practice light'
      lamp.frustumCulled=false
      lamp.castShadow=lamp.receiveShadow=true
      lamp.customDepthMaterial=materials.depth
      lamp.visible=false
      this.scene.add(lamp)
    }).catch(error=>{this.error=error;console.warn('Practice light unavailable',error)})
    return this.pending
  }

  update(lesson,lighting,light,steady,rain=0) {
    if (!lesson?.lamp) {
      if (this.model) this.model.visible=false
      this.anchor=null
      return
    }
    const pos=lesson.lamp
    if (!this.model) this.load()
    else if (this.anchor!==pos) {
      this.anchor=pos
      this.model.setMatrixAt(0,matrixFor([pos.x,pos.y,pos.z,0,1,1,1]))
      this.model.instanceMatrix.needsUpdate=true
      this.model.visible=true
    }
    const dusk=lighting.current.vesper, o=lighting.options
    const t=lighting.clock
    const pulse=steady?1:1+.024*Math.sin(t*8.4)+.014*Math.sin(t*15.7)+.009*Math.cos(t*24)
    const wet=THREE.MathUtils.smoothstep(rain,.035,.28)
    const strength=dusk*o.lamps*o.flame*(1-wet)
    const returnLight=(.92*lighting.current.daylight+wet*dusk*1.54)*o.bounce
    const flame=3.85*strength*pulse
    if (this.model) this.model.geometry.setDrawRange(0,strength>.01?Infinity:this.stand)
    light.position.set(pos.x,pos.z+1.688+wet*.68,pos.y)
    light.distance=4.45
    light.intensity=returnLight+flame
    light.color.copy(stone).lerp(cloud,wet).lerp(fire,flame/(light.intensity||1))
  }

  release() {
    this.closed=true
    if (!this.model) return
    this.model.removeFromParent()
    this.model.geometry.dispose()
    this.model.dispose()
  }
}

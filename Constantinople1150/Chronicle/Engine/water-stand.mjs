import * as THREE from 'three'
import { waterBeat,drops } from '../Story/water-motion.mjs'
import { clamp,distance,offset } from './ground.mjs'
import { makeWare,disposeTree,exportWare,mesh } from './water-ware.mjs'
import { stand,wetTrack,finish } from './water-support.mjs'
import { jarFraction,beadRadius } from './water-level.mjs'
import { turn } from './water-vessels.mjs'

const v=(...params)=>new THREE.Vector3(...params)
const solution=waterBeat(null,0)
const axis=v(0,0,1)
const deg=Math.PI/180
const place=(group,x,y,z)=>{group.position.set(x,y,z);return group}
const group=(parent,...children)=>{
  const g=new THREE.Group()
  if (children.length) g.add(...children)
  parent.add(g)
  return g
}
const cubic=x=>clamp(x,0,1)**2*(3-2*clamp(x,0,1))
const raised=.108
const panFloor=.0164
const cupPoint=.354
const fallingRadius=beadRadius*.001

function makeDrops(parent) {
  const shiny=finish(0x92ccc1,.13,.53)
  shiny.envMapIntensity=2.4
  const streak=finish(0xb7e4dc,.14,.26)
  streak.transparent=true
  streak.opacity=.63
  const falling=new THREE.SphereGeometry(1,16,10)
  const ring=new THREE.TorusGeometry(1,.034,6,48)
  const plume=mesh(parent,'From the spout',new THREE.CylinderGeometry(.008,.006,1,18,24),streak)
  const beads=drops.map(()=>{
    const drop=mesh(parent,'Drop',falling,shiny)
    const wake=mesh(parent,'Ring',ring,streak)
    wake.rotation.x=-Math.PI/2
    const spray=Array.from({length:5},()=>mesh(parent,'Spray',falling,shiny))
    return {drop,wake,spray}
  })
  const puddle=mesh(parent,'Wet clay',new THREE.CircleGeometry(.031,32),finish(0x5a3525,.1,.33))
  puddle.rotation.x=-Math.PI/2
  return {beads,plume,puddle}
}

function pour(plume,beat,level,time) {
  plume.visible=beat.stream>.005
  if (!plume.visible) return
  const end=Math.max(.008,level*.001)
  const height=(.22-end)*Math.min(1,beat.stream*2)
  const diameter=Math.sqrt(beat.stream)
  plume.position.set(cupPoint,.22-height*.5,.024)
  plume.scale.set(diameter,height,diameter)
  plume.rotation.z=.009*Math.sin(time*31)
}

function fall({beads,puddle},cue,time,lip) {
  const on=cue?.leaks===true
  const hitArea=v(...lip).applyAxisAngle(axis,-.18)
  hitArea.y+=panFloor+raised
  const ground=.021
  const flight=Math.sqrt(2*(hitArea.y-ground)/9.81)
  const jump=.018
  puddle.visible=on && time>=drops[0]
  if (puddle.visible) {
    puddle.position.set(hitArea.x+jump,ground,hitArea.z)
    const size=.28+.65*cubic((time-drops[0])/.75)
    puddle.scale.set(size,size*.66,1)
  }
  for(let i=0;i<beads.length;i++) {
    const {drop,wake,spray}=beads[i]
    const past=time-drops[i]
    const age=flight+past
    drop.visible=on && past<0 && age>-.06
    wake.visible=on && past>=0 && past<.285
    if (drop.visible) {
      const t=Math.max(0,age)
      const r=fallingRadius*(.44+.56*cubic((age+.06)/.061))
      const stretch=1+.43*Math.exp(-t*13)
      drop.position.copy(hitArea)
      drop.position.x+=jump*t/flight
      drop.position.y-=4.905*t*t
      drop.scale.set(r/stretch,r*stretch*stretch,r/stretch)
    }
    if (wake.visible) {
      wake.position.set(hitArea.x+jump,ground+.0006,hitArea.z)
      const size=.005+.021*Math.sqrt(past/.285)
      wake.scale.set(size,size,.018*(1-past/.285))
    }
    for(const [j,mote] of spray.entries()) {
      const up=.36+.046*j,y=past*(up-4.905*past)
      mote.visible=on && y>0
      if (!mote.visible) continue
      const a=j*turn/5+i
      mote.position.set(hitArea.x+jump+.14*past*Math.cos(a),ground+y,hitArea.z+.14*past*Math.sin(a))
      mote.scale.setScalar(.0011)
    }
  }
}

function contact(parent,r) {
  const geom=new THREE.RingGeometry(.0001,r,48,13)
  const colors=[]
  const pos=geom.attributes.position
  for(let k=0;k<pos.count;k++) {
    const d=Math.hypot(pos.getX(k),pos.getY(k))/r
    colors.push(.00045,.00027,.00014,.68*(1-cubic((d-.32)/.68)))
  }
  geom.setAttribute('color',new THREE.Float32BufferAttribute(colors,4))
  const m=new THREE.MeshBasicMaterial({vertexColors:true,transparent:true,depthWrite:false})
  const s=mesh(parent,'Contact',geom,m)
  s.rotation.x=-Math.PI/2;s.castShadow=false
  return s
}

export function waterShot(root,kind,view,aspect,narrow=false,low=false) {
  const cup=kind==='cup'||kind==='pour',hanging=kind==='hanging'
  const desk=!!view
  const yaw=(view?.yaw??(cup?-14:15))*deg
  const pitch=(view?.pitch??(kind==='cup'?11:kind==='pour'?30:hanging?14:23))*deg
  const target=cup ? (kind==='cup'?v(.218,.211,.192):v(cupPoint,.115,.025)) : v(0,hanging?.277:.221,.015)
  const tall=desk && !low
  const x=tall||(!desk && narrow)?.5:.254
  const y=tall?(narrow?.358:.395):!desk&&narrow?.202:.478
  const horizontal=(tall||(!desk && narrow))?.79:.424
  const vertical=tall?(narrow?.374:.55):!desk&&narrow?.32:.79
  const activeWidth=kind==='cup'?.156:cup?.26:.473
  const activeHeight=kind==='cup'?.15:cup?.308:hanging?.55:.574
  const size=Math.max(activeHeight/vertical,activeWidth/(aspect*horizontal))/(view?.zoom??1)
  const range=kind==='cup'?.431:cup?.68:1.115
  const eye=v(Math.sin(yaw)*Math.cos(pitch),Math.sin(pitch),Math.cos(yaw)*Math.cos(pitch)).multiplyScalar(range).add(target)
  root.localToWorld(eye)
  root.localToWorld(target)
  const aim=target.sub(eye)
  const fov=2*Math.atan2(size,2*range)/deg
  return {eye,focus:range-(cup?.028:.074),yaw:Math.atan2(aim.z,aim.x),
    pitch:Math.atan2(aim.y,Math.hypot(aim.x,aim.z)),fov,x,y}
}

export class WaterStand {
  constructor(scene) {
    this.scene=scene
    this.root=new THREE.Group()
    this.root.name='Well road'
    scene.add(this.root)
  }
  init() {
    if (this.ware) return
    this.ware=makeWare()
    this.ready=this.ware.ready
    this.ready.catch(error=>console.warn('Water jar glaze',error))
    const {models:m,waters:w}=this.ware
    this.set=stand(this.root)
    this.jar=group(this.root,m.jar,w.jar.mesh)
    this.cup=group(this.root)
    this.centre=group(this.cup,m.cup,w.cup.mesh)
    this.centre.position.y=-.041
    this.root.add(m.pan)
    this.set.spout.add(w.pan.mesh)
    w.pan.mesh.visible=false
    this.wet=wetTrack(this.jar)
    this.drops=makeDrops(this.root)
    this.ringShadow=place(contact(this.root,.242),0,.0008,0)
    this.jarShadow=place(contact(this.root,.132),0,.0171,0)
    this.cupShadow=place(contact(this.root,.07),cupPoint,.001,.024)
    this.baseShadow=place(contact(this.root,.885),0,-.822,0)
    this.baseShadow.scale.y=.62
  }

  arrange(c,state,dt) {
    const {root}=this,active=state.water
    const phase=active?.phase || c.waterLead?.phase
    const hanging=phase==='clue'
    const showing=active?.choice==='buy' && (phase==='terms' || !!active.desk)
    const site=showing && !active.desk?c.sites.leon:hanging?c.sites.water_gap:c.sites.water_pan
    const near=!!(site && c.waterLead && (showing || (['clue','lift','terms','carry','delivery'].includes(phase) && distance(c.player,site)<13)))
    root.visible=near && !c.fighting && !c.encounter
    if (!root.visible) return null
    this.init()
    const {set,ware,jar,cup,wet,drops:fx}=this
    const b=active?.beat || solution
    const time=active?.time || 0
    const pouring=phase==='carry'
    const onTray=site.id==='water_pan'
    const inMarket=site.id==='leon'
    const angle=inMarket ? c.player.a : site.a
    const pos=inMarket?offset(c.player,angle,.87):offset(site,angle,1.57)
    const floor=c.ground.height(pos.x,pos.y)??site.z
    root.position.set(pos.x,floor+.825,pos.y)
    root.rotation.y=-Math.PI/2-angle
    set.hanger.visible=hanging
    set.spout.visible=onTray
    set.base.visible=!inMarket
    ware.models.pan.visible=this.ringShadow.visible=onTray
    this.baseShadow.visible=!inMarket
    jar.visible=!inMarket && !showing && !pouring
    cup.visible=(showing || onTray) && !c.carryingCup
    if (active?.cue?.kind==='pour') cup.visible=true
    const knock=b.tapLeft-b.tapRight
    jar.position.set(0,hanging?.112:panFloor+b.lift*raised,0)
    jar.rotation.z=b.tilt+knock*.016
    wet.trail.visible=!!(hanging || active?.cue?.leaks && time>.98 || active?.phase==='terms')
    wet.gloss.color.setHex(b.light>.42?0x412414:0x593421)
    wet.gloss.roughness=.28-b.light*.21
    this.jarShadow.visible=jar.visible && !hanging
    this.jarShadow.material.opacity=1-b.lift*.68
    const liquid=ware.waters
    if (jar.visible) liquid.jar.place(jarFraction(b.fill),b.tilt,Math.abs(knock)*.009+b.lift*.0028,time)
    liquid.cup.mesh.visible=b.cup>.01
    const level=liquid.cup.place(b.cup,0,b.stream*.010,time)
    if (showing) cup.position.set(.218,.211,.192)
    else cup.position.set(cupPoint,.041,.024)
    if (active?.desk || !dt || !showing) this.invert=active?.bottom?1:0
    else this.invert=THREE.MathUtils.damp(this.invert||0,active?.bottom?1:0,9,dt)
    cup.rotation.set(-Math.PI*.514*this.invert,0,0)
    this.cupShadow.visible=cup.visible && !showing
    pour(fx.plume,b,level,time)
    fall(fx,active?.cue,time,wet.lip)
    if (!active || phase==='arch' || (!showing && !hanging && !['lift','carry'].includes(phase))) return null
    return showing?'cup':pouring?'pour':hanging?'hanging':'lift'
  }

  light(light,hour) {
    // Reuse the portrait bounce. A low, warm lamp on the front left
    // gives the wet seam a readable edge in the shadow of the portico.
    const night=hour==='night'
    if (!night && hour!=='dusk' && hour!=='dawn') return
    const point=v(-.315,.554,.438)
    this.root.localToWorld(point)
    light.position.copy(point)
    light.color.setHex(night?0xffca82:0xffdfae)
    light.distance=1.91
    light.intensity=night?.54:hour==='dusk'?.27:.11
  }

  save(id) {return exportWare(this.ware,id)}
  release() {
    this.ware?.dispose()
    disposeTree(this.root)
  }
}

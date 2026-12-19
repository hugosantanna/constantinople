import * as THREE from 'three'
import { clamp } from './ground.mjs'
import { toWorld } from './assets.mjs'
import { watchers } from './letter-road.mjs'

const older = ['stranger','irene','leon']
const instead = { signal:'point', reach:'interact', search:'inspect', stagger:'hit' }
const rotate = new THREE.Quaternion(), start = new THREE.Quaternion()
const cameraGrip = new THREE.Vector3()
const axis = new THREE.Vector3(0,1,0)
const flip = new THREE.Quaternion().setFromAxisAngle(axis,Math.PI)
const rest = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1,0,0),-Math.PI/2)

export const postCast = [...watchers, 'letter','decoy']

// Keep a previous cache playable while the new rigs build. Separate clones,
// mixers and contact shadows leave every named character in their own place.
export function hire(library,actors,scene,Actor) {
  const extra={}
  watchers.forEach((id,i)=>{
    const key=library.loaded.has(id) ? id : older[i]
    if (!library.loaded.has(key)) return
    const a=new Actor(library,key)
    a.object.name=id
    a.object.visible=false
    scene.add(a.object)
    extra[id]=actors[id]=a
  })
  return extra
}

function walk(n,e,a,dt) {
  a.at(n)
  const take=e.motion(n.id)
  const k=take.motion?.action
  if (k && !a.clips[k]) take.motion={...take.motion,action:instead[k] || 'idle'}
  if (n.speed>.08 && a.clips.brisk && a.clips.walk) {
    const name=n.speed<1.56 ? 'walk' : n.speed<2.55 ? 'brisk' : 'run'
    const stride=a.clips[name]?.stride
    if (stride) {
      take.pose=null
      take.motion={action:name,elapsed:n.gait%stride,duration:stride}
    }
  }
  a.play(dt,take)
}

// Stitch the camera grip to the district trajectory over the first 105 ms.
// Both views then see the same packet on precisely the same paving stone.
function flight(item,d,clip,camera,first) {
  toWorld(d,item.position)
  const blend=clamp(d.age/.105,0,1)
  rotate.setFromAxisAngle(axis,Math.PI/2-d.a)
  start.fromArray(d.rotation).normalize()
  if (first && blend<1 && clip?.viewLaunch) {
    const q=rotate.clone().copy(camera.quaternion).multiply(flip)
    cameraGrip.fromArray(clip.viewLaunch.position).applyQuaternion(q).add(camera.position)
    cameraGrip.sub(toWorld(d.origin)).multiplyScalar((1-blend)**2)
    item.position.add(cameraGrip)
    start.premultiply(rotate).slerp(q.multiply(new THREE.Quaternion().fromArray(clip.viewLaunch.rotation)),1-blend)
  } else start.premultiply(rotate)
  const t=clamp(d.age/.71,0,1)
  item.quaternion.copy(start).slerp(rotate.multiply(rest),d.landed ? 1 : t*t*(3-2*t))
  if (!d.landed) item.rotateZ(.44*Math.sin(5*t)*(1-t))
}

export class PostStage {
  constructor(scene,library) {
    this.scene=scene
    this.library=library
    this.paper=[]
  }

  update(c,actors,camera,first,dt) {
    const e=c.encounter?.type==='courier' ? c.encounter : null
    const clip=actors.player?.clips.drop_decoy
    if (e && clip?.launch) e.launch=clip.launch
    if (e?.gallery) e.supportsLift=!!actors.zoe?.clips.lift_letter && this.library.loaded.has('letter')
    if (e?.pass?.gallery) e.pass.cloth=actors.zoe?.clips.lift_letter
    watchers.forEach((key,i)=>{
      const a=actors[key]
      if (!a) return
      const n=e?.watchers[i]
      a.object.visible=!!n && Math.hypot(n.x-c.player.x,n.y-c.player.y)<42
      if (a.object.visible) walk(n,e,a,dt)
    })
    for (const item of this.paper) item.visible=false
    if (e && this.library.loaded.has('decoy')) e.drops.forEach((d,i)=>{
      if (!this.paper[i]) {
        this.paper[i]=this.library.copy('decoy')
        this.scene.add(this.paper[i])
      }
      const item=this.paper[i]
      item.visible=true
      flight(item,d,clip,camera,first)
    })
  }

  release() {
    for (const item of this.paper) item.removeFromParent()
    this.paper=[]
  }
}

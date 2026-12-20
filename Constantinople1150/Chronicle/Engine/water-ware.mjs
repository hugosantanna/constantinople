import * as THREE from 'three'
import { ribbon,vessel } from './water-vessels.mjs'
import { liquid } from './water-level.mjs'

function tex(bytes,w,h,color=false) {
  const map=new THREE.DataTexture(new Uint8Array(bytes.buffer),w,h)
  map.colorSpace=color?THREE.SRGBColorSpace:THREE.NoColorSpace
  map.flipY=false
  map.wrapS=THREE.RepeatWrapping
  map.anisotropy=4
  map.generateMipmaps=true
  map.minFilter=THREE.LinearMipmapLinearFilter
  map.magFilter=THREE.LinearFilter
  map.needsUpdate=true
  return map
}
export function mesh(group,name,geometry,material,x=0,y=0,z=0) {
  const m=new THREE.Mesh(geometry,material)
  m.name=name
  m.castShadow=m.receiveShadow=true
  m.position.set(x,y,z)
  group.add(m)
  return m
}

function dress(m,{base,normal,orm,w,h}) {
  m.map=tex(base,w,h,true)
  m.normalMap=tex(normal,w,h)
  m.normalScale.set(.72,.72)
  m.roughnessMap=m.aoMap=tex(orm,w,h)
  m.color.setHex(0xffffff)
  m.roughness=1
  m.needsUpdate=true
}

export function makeWare() {
  const materials={},models={},waters={}
  const names={jar:'The second handle',cup:'Martha’s measure',pan:'Catch basin'}
  for(const [id,color] of Object.entries({jar:0xb46e40,cup:0xedc188,handle:0xb47b42,pan:0xaa7149})) {
    const m=materials[id]=new THREE.MeshStandardMaterial({color,roughness:.49})
    m.name='Glazed clay · '+id
  }
  for(const id of Object.keys(names)) {
    const body=models[id]=new THREE.Group()
    body.name=names[id]
    mesh(body,'Thrown body',vessel(id),materials[id])
    if (id!=='pan') mesh(body,'Right handle',ribbon(id),materials.handle)
    if (id==='jar') mesh(body,'Left handle',ribbon(id,-1),materials.handle)
    const fluid=liquid(id)
    const surface=new THREE.MeshStandardMaterial({color:0x74aca8,metalness:.32,roughness:.13,
      envMapIntensity:1.75,transparent:true,opacity:.74,depthWrite:false,side:THREE.DoubleSide})
    const top=new THREE.Mesh(fluid.geometry,surface)
    top.renderOrder=3
    top.name='Waterline'
    waters[id]={...fluid,mesh:top}
  }
  let worker,done
  const ready=new Promise((resolve,reject)=>{
    done=resolve
    function receive(data) {
      const {name}=data
      dress(materials[name],data)
      if (Object.values(materials).every(m=>m.map)) resolve()
    }
    worker=new Worker(new URL('./water-fire.mjs',import.meta.url),{type:'module'})
    worker.onmessage=e=>receive(e.data)
    worker.onerror=e=>reject(Error(e.message))
    worker.postMessage(['jar','handle','cup','pan'])
  })
  return {models,materials,waters,ready,dispose(){ worker.terminate();done() }}
}

export async function exportWare(ware,id) {
  if (!['jar','cup','pan'].includes(id)) throw Error('Missing vessel')
  await ware.ready
  const {GLTFExporter}=await import('three/addons/exporters/GLTFExporter.js')
  const item=ware.models[id].clone()
  item.position.set(0,0,0)
  item.quaternion.identity()
  item.scale.setScalar(1)
  item.visible=true
  item.userData={units:'metres',up:'+Y',version:1,id,source:'Constantinople 1150 · Chronicle · The Second Handle',
    evidence:'Fictional household pottery. See Docs/ChronicleVessels.md for historical comparisons and attribution.'}
  // R, G and B already contain occlusion, roughness and zero metal.
  // Keep one PNG and the same material on both handles.
  const copies=new Map()
  for(const part of item.children) {
    const m=part.material
    if (!copies.has(m)) copies.set(m,m.clone())
    part.material=copies.get(m)
    part.material.metalnessMap=m.roughnessMap
  }
  const bytes=await new GLTFExporter().parseAsync(item,{binary:true,onlyVisible:true})
  return new Blob([bytes],{type:'model/gltf-binary'})
}

export function disposeTree(root) {
  const geometries=new Set(),materials=new Set(),textures=new Set()
  root.traverse(item=>{
    if (item.geometry) geometries.add(item.geometry)
    if (item.material) materials.add(item.material)
  })
  for(const m of materials) {
    for(const key of ['map','aoMap','normalMap','roughnessMap','alphaMap']) if(m[key]) textures.add(m[key])
    m.dispose()
  }
  for(const t of textures) t.dispose()
  for(const g of geometries) g.dispose()
  root.removeFromParent()
}

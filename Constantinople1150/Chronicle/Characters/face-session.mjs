import { applyField,facePart,neutral,scaleValues,validateRecipe } from './face-field.mjs'
import { exportHead,tangents } from './face-export.mjs'

export class Draft {
  constructor(stock) {
    validateRecipe(stock,stock)
    this.stock=stock
    this.states=[structuredClone(stock.faces)]
    this.index=0
  }

  get values() { return this.states[this.index] }
  get canUndo() { return this.index>0 }
  get canRedo() { return this.index<this.states.length-1 }
  get changed() {
    return Object.keys(this.stock.faces).filter(id=>Object.keys(this.values[id]).some(k=>
      this.values[id][k]!==this.stock.faces[id][k]))
  }
  get recipe() {
    return {version:1,controls:this.stock.controls,faces:structuredClone(this.values)}
  }
  move(d) {
    const next=this.index+d
    if (!this.states[next]) return false
    this.index=next
    return true
  }
  record(changes) {
    const values={...this.values,...structuredClone(changes)}
    validateRecipe({version:1,controls:this.stock.controls,faces:values},this.stock)
    if (Object.keys(changes).every(id=>this.stock.controls.every(k=>values[id][k.id]===this.values[id][k.id]))) return false
    this.states.splice(this.index+1,Infinity,values)
    if (this.states.length>80) this.states.shift()
    this.index=this.states.length-1
    return true
  }
}

function coefficients(parts,profile,controls,progress) {
  return new Promise((resolve,reject)=>{
    const worker=new Worker(new URL('./face-worker.mjs',import.meta.url),{type:'module'})
    worker.onmessage=event=>{
      const data=event.data
      if (data.loaded) return progress(data.loaded/data.total)
      worker.terminate()
      if (data.error) reject(Error(data.error))
      else resolve(data.fields)
    }
    worker.onerror=error=>{ worker.terminate();reject(Error(error.message)) }
    const meshes=parts.map(({base})=>({
      position:base.attributes.position.array.slice(),
      normal:base.attributes.normal.array.slice()
    }))
    worker.postMessage({meshes,profile,controls},meshes.flatMap(m=>[m.position.buffer,m.normal.buffer]))
  })
}

function reshape(record,key,weights) {
  const {field}=record
  const g=record[key]??=record.base.clone()
  const {position,normal,tangent,uv}=g.attributes
  const m=applyField(field,position.array,normal.array,weights)
  position.needsUpdate=true
  normal.needsUpdate=true
  if (tangent) {
    tangents(position.array,normal.array,uv.array,g.index.array,tangent.array)
    tangent.needsUpdate=true
  }
  g.computeBoundingSphere()
  g.computeBoundingBox()
  return m
}

export class FaceSession {
  constructor(desk,stock) {
    this.desk=desk
    this.stock=stock
    this.profile=desk.meta.face
    this.parts=[]
    desk.model.traverse(mesh=>{
      if (!mesh.isMesh || !facePart(mesh.userData)) return
      this.parts.push({mesh,base:mesh.geometry,name:mesh.userData.name||mesh.name})
    })
    if (!this.parts.length || !this.profile) throw Error('missing')
  }

  async init(values,progress) {
    const parts=this.parts
    const fields=await coefficients(parts,this.profile,this.stock.controls,progress)
    const zero=scaleValues(this.stock.controls,neutral())
    for(let i=0;i<parts.length;i++) {
      parts[i].field=fields[i]
      reshape(parts[i],'plain',zero)
    }
    this.fit(values)
    this.show('edit')
    return this
  }

  fit(values) {
    const weights=scaleValues(this.stock.controls,values)
    const started=performance.now()
    let travel=0,determinant=1,count=0
    try {
      for(const part of this.parts) {
        const result=reshape(part,'edit',weights)
        travel=Math.max(travel,result.travel)
        determinant=Math.min(determinant,result.determinant)
        count+=result.count
      }
    } catch(error) {
      if (this.current) {
        const old=scaleValues(this.stock.controls,this.current)
        for(const part of this.parts) reshape(part,'edit',old)
      }
      throw error
    }
    this.stats={travel,determinant,count,ms:performance.now()-started}
    this.current={...values}
    this.desk.dirty=true
  }

  show(key) {
    for(const p of this.parts) p.mesh.geometry=p[key]
  }

  paint(dt,reference,split) {
    const desk=this.desk
    this.show('edit')
    // The atelier advances just one pose. Both halves use the same
    // skeleton, camera, illumination, exposure and sample time.
    desk.paint(dt)
    if (reference==='none') return
    const {renderer,scene,camera,canvas}=desk
    this.show(reference)
    try {
      renderer.setScissor(0,0,canvas.clientWidth*split,canvas.clientHeight)
      renderer.setScissorTest(true)
      renderer.render(scene,camera)
    } finally {
      renderer.setScissorTest(false)
      this.show('edit')
    }
  }

  async glb() {
    const {id,meta}=this.desk
    const url='/assets/characters/'+meta.file+'?build='+meta.sha256.slice(0,12)
    const bytes=await (await fetch(url)).arrayBuffer()
    const digest=await crypto.subtle.digest('SHA-256',bytes)
    const hash=Array.from(new Uint8Array(digest),n=>n.toString(16).padStart(2,'0')).join('')
    if (hash!==meta.sha256) throw Error('stale')
    const meshes=new Map(this.parts.map(part=>{
      const {position,normal,tangent}=part.edit.attributes
      return [part.name,{position:position.array,normal:normal.array,tangent:tangent?.array}]
    }))
    return exportHead(bytes,id,hash,meshes,{...this.profile,values:this.current})
  }

  release() {
    this.show('base')
    for(const part of this.parts) { part.plain?.dispose();part.edit?.dispose() }
    this.parts=[]
  }
}

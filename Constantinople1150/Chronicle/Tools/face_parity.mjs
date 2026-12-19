// Compare a fitted GLB against the same pose built without the facial
// field. Read bind attributes straight from the two files before rendering.
import { readFileSync } from 'node:fs'
import { resolve,join } from 'node:path'
import assert from 'node:assert/strict'
import { facePart,applyField,makeField,scaleValues,neutral } from '../Characters/face-field.mjs'

const spec=JSON.parse(readFileSync(new URL('../Characters/faces.json',import.meta.url)))
const source=process.argv[2],built=process.argv[3]
if (!source || !built) throw Error('Pass paths to the neutral and fitted cast folders, then actor IDs.')
const ids=process.argv.length>4?process.argv.slice(4):['anna','irene','leon']
const open=(folder,id)=>{
  const root=resolve(folder)
  const asset=JSON.parse(readFileSync(join(root,'manifest.json'))).assets[id]
  assert.match(asset.file,/^[a-z0-9_]+\.glb$/i)
  const file=readFileSync(join(root,asset.file))
  assert.equal(file.toString('ascii',0,4),'glTF')
  const end=file.readUInt32LE(12)+20
  const doc=JSON.parse(file.toString('utf8',20,end))
  function read(idx) {
    const a=doc.accessors[idx],v=doc.bufferViews[a.bufferView]
    assert.equal(a.type,'VEC3')
    assert.equal(a.componentType,5126)
    assert.ok(!v.byteStride || v.byteStride===12)
    return new Float32Array(file.buffer,file.byteOffset+end+8+(v.byteOffset||0)+(a.byteOffset||0),a.count*3)
  }
  const surfaces=new Map()
  for(const n of doc.nodes) {
    if (n.mesh==null) continue
    const a=doc.meshes[n.mesh].primitives[0].attributes
    const selected=facePart(n.extras)
    surfaces.set(n.name,{selected,position:read(a.POSITION),normal:read(a.NORMAL)})
  }
  return {profile:asset.face,surfaces}
}

function error(actual,expected) {
  let distance=0
  assert.equal(actual.length,expected.length)
  for(let i=0;i<actual.length;i+=3) {
    const x=actual[i]-expected[i],y=actual[i+1]-expected[i+1],z=actual[i+2]-expected[i+2]
    distance=Math.max(distance,Math.sqrt(x*x+y*y+z*z))
  }
  return distance
}

for(const id of ids) {
  const stock=open(built,id)
  const before=open(source,id)
  assert.ok(stock.profile?.anchors,id+' needs an authored face')
  const init=before.profile??{...stock.profile,values:neutral()}
  const real=stock.profile
  const targets=[scaleValues(spec.controls,real.values),scaleValues(spec.controls,init.values)]
  const result={id,vertices:0,maxMm:0,maxNormal:0,roundTripMm:0,minDet:1,peakMs:0}
  for(const [name,b] of stock.surfaces) {
    const a=before.surfaces.get(name)
    assert.equal(a.selected,b.selected)
    if (!a.selected) {
      assert.equal(error(a.position,b.position),0,id+' moved '+name)
      continue
    }
    for(const [index,[src,target,profile]] of [[a,b,init],[b,a,real]].entries()) {
      const start=performance.now()
      const model=makeField(src.position,src.normal,profile,spec.controls)
      const p=src.position.slice(),n=src.normal.slice()
      const first=performance.now()
      const {determinant,count}=applyField(model,p,n,targets[index])
      const duration=performance.now()-first
      result.peakMs=Math.max(result.peakMs,duration)
      result.minDet=Math.min(result.minDet,determinant)
      if (!index) result.vertices+=count
      const mm=error(p,target.position)*1000
      const deviation=error(n,target.normal)
      const key=index?'roundTripMm':'maxMm'
      result[key]=Math.max(result[key],mm)
      result.maxNormal=Math.max(result.maxNormal,deviation)
      if (process.env.FACE_DETAIL) console.log(name,index,mm,deviation,Math.round(first-start)+' ms')
    }
  }
  console.log(JSON.stringify(result))
  assert.ok(result.vertices>1000)
  assert.ok(result.maxMm<.002 && result.roundTripMm<.002 && result.maxNormal<.002)
}

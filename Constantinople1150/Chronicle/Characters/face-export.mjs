import { facePart } from './face-field.mjs'

// Rebuild the tangent frame for the normal map by averaging the two unit
// UV derivatives from incident triangles. Keep the handedness in component w.
export function tangents(position,normals,uv,index,out) {
  const u=new Float64Array(position.length)
  const v=new Float64Array(position.length)
  const add=(dst,i,j,k,x,y,z,sign)=>{
    const d=sign/(Math.sqrt(x*x+y*y+z*z)||1)
    x*=d;y*=d;z*=d
    dst[i]+=x;dst[i+1]+=y;dst[i+2]+=z
    dst[j]+=x;dst[j+1]+=y;dst[j+2]+=z
    dst[k]+=x;dst[k+1]+=y;dst[k+2]+=z
  }
  for(let i=0;i<index.length;i+=3) {
    const a=index[i],b=index[i+1],c=index[i+2]
    const j=a*3,k=b*3,l=c*3
    const s=uv[b*2]-uv[a*2],t=uv[b*2+1]-uv[a*2+1]
    const h=uv[c*2]-uv[a*2],r=uv[c*2+1]-uv[a*2+1]
    const sign=Math.sign(s*r-h*t)
    const x=position[k]-position[j],y=position[k+1]-position[j+1],z=position[k+2]-position[j+2]
    const p=position[l]-position[j],q=position[l+1]-position[j+1],w=position[l+2]-position[j+2]
    add(u,j,k,l,x*r-p*t,y*r-q*t,z*r-w*t,sign)
    add(v,j,k,l,p*s-x*h,q*s-y*h,w*s-z*h,sign)
  }
  for(let i=0,j=0;i<position.length;i+=3,j+=4) {
    const a=normals[i],b=normals[i+1],c=normals[i+2]
    const dot=a*u[i]+b*u[i+1]+c*u[i+2]
    let x=u[i]-a*dot,y=u[i+1]-b*dot,z=u[i+2]-c*dot
    let len=Math.sqrt(x*x+y*y+z*z)
    if (len<1e-6) {
      const smallest=Math.min(Math.abs(a),Math.abs(b),Math.abs(c))
      if (Math.abs(a)===smallest) {x=0;y=-c;z=b}
      else if (Math.abs(b)===smallest) {x=c;y=0;z=-a}
      else {x=-b;y=a;z=0}
      len=Math.sqrt(x*x+y*y+z*z)||1
    }
    out[j]=x/len
    out[j+1]=y/len
    out[j+2]=z/len
    out[j+3]=(b*z-c*y)*v[i]+(c*x-a*z)*v[i+1]+(a*y-b*x)*v[i+2]<0?-1:1
  }
  return out
}

function check(ok) {
  if (!ok) throw Error('export')
}
function bound(accessor,array) {
  const min=[Infinity,Infinity,Infinity],max=[-Infinity,-Infinity,-Infinity]
  for(let i=0;i<array.length;i++) {
    const v=array[i]
    check(Number.isFinite(v))
    min[i%3]=Math.min(min[i%3],v)
    max[i%3]=Math.max(max[i%3],v)
  }
  accessor.min=min
  accessor.max=max
}

// Only repack our own named, single-buffer GLB. Refuse other layouts.
// All clips, skin indices, skin weights, textures, extras and sockets survive.
export function exportHead(buffer,id,sha256,parts,profile) {
  const words=new DataView(buffer)
  const read=i=>words.getUint32(i,true)
  check(read(0)===0x46546c67 && read(4)===2 && read(8)===buffer.byteLength && read(16)===0x4E4F534A)
  const doc=JSON.parse(new TextDecoder().decode(new Uint8Array(buffer,20,read(12))))
  const offset=20+read(12)
  check(read(offset+4)===0x004E4942 && offset+8+read(offset)===buffer.byteLength)
  check(doc.buffers.length===1 && !doc.buffers[0].uri && doc.asset.extras.id===id && doc.asset.extras.face)
  const bytes=new Uint8Array(buffer,offset+8).slice()
  const names=new Set()
  for(const node of doc.nodes) {
    if (node.mesh==null || !facePart(node.extras)) continue
    const part=parts.get(node.name)
    check(part && !names.has(node.name))
    names.add(node.name)
    const mesh=doc.meshes[node.mesh]
    check(mesh.primitives.length===1)
    const attrs=mesh.primitives[0].attributes
    for(const [field,array] of [['POSITION',part.position],['NORMAL',part.normal],['TANGENT',part.tangent]]) {
      if (attrs[field]==null && field==='TANGENT' && !array) continue
      const accessor=doc.accessors[attrs[field]]
      const view=doc.bufferViews[accessor.bufferView],size=field==='TANGENT'?4:3
      const at=(view.byteOffset||0)+(accessor.byteOffset||0)
      check(view.buffer===0 && !view.byteStride && !accessor.sparse && accessor.componentType===5126 &&
        accessor.type==='VEC'+size && array instanceof Float32Array && array.length===accessor.count*size &&
        at%4===0 && (accessor.byteOffset||0)+array.byteLength<=view.byteLength && at+array.byteLength<=bytes.length)
      new Float32Array(bytes.buffer,at,array.length).set(array)
      if (field==='POSITION') bound(accessor,array)
    }
  }
  check(parts.size===names.size && names.size>0)
  const meta=doc.asset.extras
  meta.face=profile
  meta.study={version:1,sourceSha256:sha256,ambient:'source bake',
    credits:'Constantinople 1150, Chronicle character. Includes MakeHuman community geometry. See District/Art/PublicDomain/Body and CREDITS.md. No new licence granted.'}
  const json=new TextEncoder().encode(JSON.stringify(doc))
  const size=Math.ceil(json.length/4)*4
  const out=new Uint8Array(size+28+bytes.length)
  const header=new DataView(out.buffer)
  const write=(at,value)=>header.setUint32(at,value,true)
  write(0,0x46546c67);write(4,2);write(8,out.length)
  write(12,size);write(16,0x4E4F534A)
  out.fill(0x20,20,20+size)
  out.set(json,20)
  write(20+size,bytes.length);write(24+size,0x004E4942)
  out.set(bytes,28+size)
  return out
}

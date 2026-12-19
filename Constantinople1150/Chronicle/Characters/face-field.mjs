// Mirror face_shape.field in the unskinned, +Y up head. Coordinates are
// millimetres in the 1.731 m pattern, centred between the two eye sockets.
const smooth=t=>t<0?0:t>1?1:t*t*(3-2*t)
const brush=x=>Math.exp(-x*x)
export const active=(x,h,z)=>Math.abs(x)<81 && h>-127 && h<49 && z>-25
export const facePart=({view,finish}={})=>view==='head' && /^(Portrait\d+|Lock|Mouth)$/.test(finish)
export const controls=['bridge','tip','tilt','wings','drift','orbit','hood','cheek','fold','lips','width','slope','jaw','chin']
const count=controls.length
const width=count*3
export const neutral=()=>Object.fromEntries(controls.map(k=>[k,0]))
const valid=n=>Number.isFinite(n)&&Math.abs(n)<=1
export function validateFace(values) {
  if (values && Object.keys(values).length===count && controls.every(k=>valid(values[k]))) return values
  throw Error('values')
}
export function validateRecipe(doc,stock) {
  const entries=doc?.faces && Object.entries(doc.faces)
  const matches=(item,i)=>{
    const control=stock.controls[i]
    return item && Object.keys(item).length===Object.keys(control).length &&
      Object.keys(control).every(k=>Object.hasOwn(item,k) && item[k]===control[k])
  }
  if (doc?.version!==1 || !entries?.length || Array.isArray(doc.faces) ||
      !Array.isArray(doc.controls) || doc.controls.length!==stock.controls.length ||
      !doc.controls.every(matches)) throw Error('version')
  for(const [id,values] of entries) {
    if (!Object.hasOwn(stock.faces,id)) throw Error('actor')
    validateFace(values)
  }
  return doc.faces
}
export function scaleValues(spec,values) {
  validateFace(values)
  if (spec.length!==count || !spec.every((v,i)=>v.id===controls[i] && Number.isFinite(v.range) && v.range>0))
    throw Error('version')
  return Float64Array.from(spec,v=>values[v.id]*v.range)
}

// Each of the fourteen sculpting controls is linear at a fixed point.
// The sparse basis is in XYZ triples, in the order of faces.json.
export function basis(x,h,z,anchors,out=new Float64Array(width)) {
  const a=Math.abs(x)
  const front=smooth((z+25)/32)*smooth((81-a)/19)*smooth((h+127)/23)*smooth((49-h)/21)
  const patch=(u,v,w,b)=>brush((a-u)/w)*brush((h-v)/b)
  const {tip,wing,lip,spacing:s}=anchors
  const depth=smooth((z-5)/17)
  const corners=smooth((a-s+22)/7)*smooth((s+22-a)/7)
  const margin=corners*smooth((h+16)/4)*smooth((8-h)/4)
  const skin=front*(1-margin)
  out.fill(0)
  if (skin===0) return out

  const ridge=patch(0,.43*tip,9.8,19)*depth
  const dome=patch(0,tip,11,10)*smooth((z-17)/17)
  const wings=patch(14,wing,9.7,9)*depth
  out[2]=ridge
  out[5]=dome
  out[7]=dome+.22*wings
  out[9]=.01*x*wings
  out[11]=.031*(wings-patch(19,wing-2,3.2,7))*depth
  out[12]=.73*dome+.46*ridge

  const q=(a-s)/16
  const orbit=patch(s,15,26,12)
  const crease=brush(q)*brush((h-6.8+q*q*3.3)/2.9)
  const edge=h+14.4-4.7*q
  const bank=brush(q/.98)*(brush((edge-3.1)/3.7)-.8*brush((edge+2.1)/4.5))
  out[17]=orbit
  out[19]=-.89*orbit
  out[20]=.76*orbit-.74*crease+.76*bank

  const malar=patch(42,-26,20,19)
  const pad=patch(37,-48,22,22)
  const fold=a-(18.6+.349*(wing-h))
  const reach=smooth((wing+7-h)/11)*smooth((h-lip+16)/19)
  out[21]=.013*x*malar
  out[22]=.54*pad
  out[23]=malar+.48*pad
  out[25]=-.86*pad
  out[26]=reach*(.54*brush((fold-7)/6.7)-brush(fold/4.1))

  const mouth=patch(0,lip,38,17)*smooth((z+1)/17)
  out[28]=(h-lip)/7*patch(0,lip,23,11)
  out[29]=patch(0,lip,21,8)*smooth((z-7)/14)
  out[30]=.01*x*mouth
  out[34]=x/22*mouth
  out[36]=x/55*patch(54,-72,17,26)
  out[41]=patch(0,lip-29,26,14)
  // At the lip seam, both sides must move on the same plane so that
  // one long edge still meets the two shorter opposite edges.
  const strip=smooth((24-a)/7)*smooth((7.5-Math.abs(h-lip))/5)*smooth((z-12)/5)
  for(let i=0;i<width;i++) out[i]*=skin*(1-strip)
  out[30]+=.0091*x*strip
  out[34]+=.91*x/22*strip
  out[28]+=.84*(h-lip)/7*strip
  out[29]+=.87*strip
  return out
}

function sum(dst,start,src,offset,weights) {
  let x=0,y=0,z=0
  for(let k=0;k<count;k++) {
    const m=weights[k]
    x+=m*src[offset++]
    y+=m*src[offset++]
    z+=m*src[offset++]
  }
  dst[start]=x
  dst[start+1]=y
  dst[start+2]=z
}
export function field(xyz,anchors,weights) {
  const v=[0,0,0]
  sum(v,0,basis(...xyz,anchors),0,weights)
  return v
}

const unit=(dst,k,x,y,z)=>{
  const len=Math.sqrt(x*x+y*y+z*z)||1
  dst[k]=x/len;dst[k+1]=y/len;dst[k+2]=z/len
}

// The gradient matrix has each displaced unit axis along one row.
// Thus a baked normal maps to neutral by direct multiplication.
function gradient(matrix,data,offset,weights) {
  sum(matrix,0,data,offset+width,weights)
  sum(matrix,3,data,offset+2*width,weights)
  sum(matrix,6,data,offset+3*width,weights)
  matrix[0]++;matrix[4]++;matrix[8]++
}

function normal(m,n,i,dst,k) {
  const a=m[0],b=m[1],c=m[2], d=m[3],e=m[4],f=m[5], g=m[6],h=m[7],l=m[8]
  const x=e*l-f*h,y=f*g-d*l,z=d*h-e*g
  const det=a*x+b*y+c*z
  if (!(det>=.34)) throw Error('compression')
  const u=n[i],v=n[i+1],w=n[i+2]
  unit(dst,k,x*u+(h*c-l*b)*v+(b*f-c*e)*w,
    y*u+(l*a-g*c)*v+(c*d-a*f)*w,
    z*u+(g*b-h*a)*v+(a*e-b*d)*w)
  return det
}

export function makeField(position,normals,profile,spec) {
  const {origin,mm,anchors,values}=profile
  if (profile.version!==1 || profile.field!==2 || !Number.isFinite(mm) || mm<=0 || !origin?.every(Number.isFinite) ||
    !['wing','lip','tip','spacing'].every(k=>Number.isFinite(anchors?.[k]))) throw Error('version')
  const previous=scaleValues(spec,values)
  const ids=[]
  for(let i=0;i<position.length;i+=3) {
    if (active((position[i]-origin[0])/mm,(position[i+1]-origin[1])/mm,(position[i+2]-origin[2])/mm)) ids.push(i)
  }
  const points=new Float64Array(ids.length*3)
  const neutralNormals=new Float32Array(points.length)
  const terms=new Float32Array(ids.length*4*width)
  const mat=new Float64Array(9)
  const v=new Float64Array(3)
  const plus=new Float64Array(width),minus=new Float64Array(width)
  let residual=0
  for(let j=0;j<ids.length;j++) {
    const i=ids[j],o=j*width*4,k=j*3
    const px=(position[i]-origin[0])/mm,py=(position[i+1]-origin[1])/mm,pz=(position[i+2]-origin[2])/mm
    let x=px,y=py,z=pz
    // Solve from the bind pose every time the actor changes. Never sculpt
    // over a previous edit, which would accumulate drift on undo.
    for(let n=0;n<16;n++) {
      basis(x,y,z,anchors,plus)
      sum(v,0,plus,0,previous)
      const error=Math.max(Math.abs(x+v[0]-px),Math.abs(y+v[1]-py),Math.abs(z+v[2]-pz))
      if (error<1e-7 || n===15) {
        residual=Math.max(residual,error)
        break
      }
      x=px-v[0];y=py-v[1];z=pz-v[2]
    }
    points[k]=x;points[k+1]=y;points[k+2]=z
    terms.set(plus,o)
    for(let axis=0;axis<3;axis++) {
      const dx=axis===0?.2:0,dy=axis===1?.2:0,dz=axis===2?.2:0
      basis(x+dx,y+dy,z+dz,anchors,plus)
      basis(x-dx,y-dy,z-dz,anchors,minus)
      for(let p=0;p<width;p++) terms[o+(axis+1)*width+p]=(plus[p]-minus[p])/.4
    }
    gradient(mat,terms,o,previous)
    const a=normals[i],b=normals[i+1],c=normals[i+2]
    unit(neutralNormals,k,mat[0]*a+mat[1]*b+mat[2]*c,
      mat[3]*a+mat[4]*b+mat[5]*c,mat[6]*a+mat[7]*b+mat[8]*c)
  }
  if (residual>.001) throw Error('inverse')
  return {ids:Uint32Array.from(ids),terms,points,neutralNormals,mm,origin,residual}
}

export function applyField(field,position,normals,weights) {
  const {ids,terms,points,neutralNormals,origin,mm}=field
  const mat=new Float64Array(9),v=new Float64Array(3)
  let determinant=Infinity,travel=0
  for(let j=0;j<ids.length;j++) {
    const i=ids[j],o=j*width*4,k=j*3
    sum(v,0,terms,o,weights)
    for(let p=0;p<3;p++) position[i+p]=origin[p]+(points[k+p]+v[p])*mm
    travel=Math.max(travel,v[0]*v[0]+v[1]*v[1]+v[2]*v[2])
    gradient(mat,terms,o,weights)
    determinant=Math.min(determinant,normal(mat,neutralNormals,k,normals,i))
  }
  return {determinant,travel:Math.sqrt(travel)*mm*1000,count:ids.length}
}

import { BufferGeometry, BufferAttribute } from 'three'
import { forms,surface,turn } from './water-vessels.mjs'

const {sqrt,acos,abs,tan,PI}=Math
const areas=new WeakMap()
const dz=.25
function slices(form) {
  if (areas.has(form)) return areas.get(form)
  const {radius,bottom,rows,rim}=form
  const n=Math.floor((rows[rim*3].point.y-bottom)/dz)
  const r=Float64Array.from({length:n},(_,i)=>radius(bottom+(i+.5)*dz))
  const prefix=new Float64Array(n+1)
  let max=0
  for(let j=0;j<n;j++) {
    prefix[j+1]=prefix[j]+r[j]*r[j]*PI*dz
    max=Math.max(max,r[j])
  }
  const result={n,r,max,prefix}
  areas.set(form,result)
  return result
}

// The plane y = axis − x tan(tilt) is horizontal after the pot turns
// about Z. Integrate the enclosed circular segments in the turned profile.
// Distances in mm, volumes in mL. Ignore the sub-mm slip on the wall.
export function measure(name,axis,tilt=0) {
  const form=forms[name],{bottom}=form
  const {r,max,prefix,n}=slices(form)
  const slope=abs(tan(tilt))
  const centre=(axis-bottom)/dz
  if (slope<.003) {
    const i=Math.min(n-1,Math.max(0,Math.floor(centre)))
    return (prefix[i]+(prefix[i+1]-prefix[i])*Math.min(1,Math.max(0,centre-i)))*.001
  }
  const a=Math.min(n,Math.max(0,Math.floor(centre-max*slope/dz)))
  const b=Math.min(n,Math.ceil(centre+max*slope/dz))
  let volume=prefix[a]
  for(let i=a;i<b;i++) {
    const x=(centre-i-.5)*dz/(slope*r[i])
    if (x>=1) volume+=r[i]*r[i]*PI*dz
    else if (x>-1) volume+=r[i]*r[i]*(acos(-x)+x*sqrt(1-x*x))*dz
  }
  return volume*.001
}

export function equilibrium(name,fill=1,tilt=0) {
  const {bottom,mark}=forms[name]
  if (fill<=0) return bottom
  if (!tilt && fill===1) return mark
  let a=bottom,b=mark+abs(tan(tilt))*slices(forms[name]).max
  const target=measure(name,mark)*fill
  for(let i=0;i<21;i++) {
    const m=(a+b)*.5
    if (measure(name,m,tilt)>target) b=m
    else a=m
  }
  return (a+b)*.5
}

export const beadRadius=3.4
const beadVolume=4*PI*beadRadius**3/3000
// The cue tracks the final 82 mL at the neck. Each step of .002 is
// one bead, not a percentage of the entire household jar.
export const jarFraction=cueFill=>1-(1-cueFill)*beadVolume/(.002*measure('jar',forms.jar.mark))

export function liquid(name,segments=80,rings=10) {
  const g=new BufferGeometry()
  const positions=new BufferAttribute(new Float32Array((rings*segments+1)*3),3)
  const indices=[]
  for(let j=0;j<segments;j++) {
    const first=j+1,next=(j+1)%segments+1
    indices.push(0,first,next)
    for(let r=1;r<rings;r++) {
      const a=first+segments*r,b=next+segments*r
      indices.push(a-segments,a,b,b,b-segments,a-segments)
    }
  }
  g.setAttribute('position',positions)
  g.setIndex(indices)
  let previous=NaN,prior=NaN,level
  const place=(fraction,tilt=0,wave=0,time=0)=>{
    if (previous!==fraction || prior!==tilt) {
      level=equilibrium(name,fraction,tilt)
      previous=fraction;prior=tilt
    } else if (!wave && !g.userData.moving) return level
    g.userData.moving=!!wave
    const slope=tan(tilt)
    positions.setXYZ(0,0,level*.001,0)
    for(let j=0;j<segments;j++) {
      const angle=turn*j/segments
      let x,z,y=level
      for(let step=0;step<8;step++) {
        ;[x,,z]=surface(name,angle,forms[name].radius(y)+.52,y)
        y=level-slope*x*1000
      }
      for(let k=1;k<=rings;k++) {
        const r=k/rings
        const rise=.0009*r**14
        const pulse=wave*r*(1-r)*Math.sin(time*23-r*17+Math.sin(angle*2))
        positions.setXYZ(1+(k-1)*segments+j,x*r,level*.001-slope*x*r+rise+pulse,z*r)
      }
    }
    positions.needsUpdate=true
    g.computeVertexNormals()
    g.computeBoundingSphere()
    return level
  }
  place(1)
  return {geometry:g,place}
}

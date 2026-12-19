import { BufferGeometry, CatmullRomCurve3, Float32BufferAttribute, Vector3 } from 'three'

export const turn=2*Math.PI
const {cos,sin}=Math
const recipes={
  jar:{
    segments:128, rim:22, wall:27, mark:266,
    outside:[[0,5.8],[46,4],[58,5],[63,0],[73,0],[77,3],[77,8],[76,11],[80,18],
      [95,42],[116,88],[130,139],[134,175],[132,199],[122,221],[101,242],[79,253],
      [70,262],[68,277],[68,303],[73,308],[77,311],[77.5,317],[74.5,321],[68,322],[62,319],[60,314]],
    inside:[[59.5,305],[59.5,287],[60,268],[64,257],[72,249],[95,238],[115,217],[124,197],
      [126,175],[122,139],[108,88],[87,42],[72,21],[62,15],[48,14],[0,16]],
    handle:[[63,283],[78,289],[101,317],[123,326],[141,320],[157,296],[162,267],[157,239],[142,219],[117,208]],
    strap:[11.3,18.4]
  },
  cup:{
    segments:96,rim:12,wall:16,mark:74,
    outside:[[0,3.8],[19,3.7],[25,3.1],[27,0],[31,0],[33,2],[33,5],[31,7],
      [36,11],[43,22],[49,42],[53,70],[55,81],[54,84],[51.8,85],[49.4,84],[48.6,81]],
    inside:[[47.5,72],[43.8,43],[38,24],[31,15],[23,11],[0,10.5]],
    handle:[[50,74],[62,77],[75,70],[78,55],[73,40],[62,30],[42,26]],
    strap:[5.1,8.9]
  },
  pan:{
    segments:112,rim:10,wall:14,mark:26,
    outside:[[0,7],[123,7],[152,5],[162,0],[169,0],[175,4],[176,9],[182,16],[199,29],
      [213,48],[217,52],[219,57],[218,61],[213,64],[207,61]],
    inside:[[203,54],[193,37],[178,25],[164,17],[146,15],[114,13],[0,15]]
  }
}

// Keep lengths in millimetres until the final write to the scene. The
// texture advances along the section so the slip can roll over the lip.
function section(name) {
  const spec=recipes[name],points=[...spec.outside,...spec.inside]
  const path=new CatmullRomCurve3(points.map(([r,y])=>new Vector3(r,y,0)))
  const rows=[],knots=[]
  let length=0
  for(let j=0;j<points.length;j++) {
    const steps=j===points.length-1?1:3
    for(let k=0;k<steps;k++) {
      const v=path.getPoint((j+k/steps)/(points.length-1))
      if (rows.length) length+=v.distanceTo(rows.at(-1).point)
      if (!k) knots.push(length)
      rows.push({point:v,d:length})
    }
  }
  for(const p of rows) p.v=p.d/length
  const interior=rows.slice(spec.wall*3).filter(({point:p})=>p.x>0)
  const heights=[]
  for(const {point:p} of interior) if(!heights.length || p.y<heights.at(-1).y) heights.push(p)
  heights.reverse()
  const radius=y=>{
    let lo=0,hi=heights.length-1
    if (y<=heights[lo].y) return heights[lo].x
    if (y>=heights[hi].y) return heights[hi].x
    while(hi-lo>1) {
      const mid=(hi+lo)>>1
      if (heights[mid].y>y) hi=mid
      else lo=mid
    }
    const a=heights[lo],b=heights[hi]
    return a.x+(b.x-a.x)*(y-a.y)/(b.y-a.y)
  }
  const bottom=Math.ceil(Math.min(...heights.map(v=>v.y)))+2
  return {...spec,rows,knots:knots.map(d=>d/length),name,length,bottom,radius}
}
export const forms=Object.fromEntries(Object.keys(recipes).map(id=>[id,section(id)]))

// A slight twist of the throwing axis, low ridges below the shoulder
// and a pressed rim. All terms are periodic across the hidden rear seam.
export function surface(name,theta,radius,y) {
  const strength=name==='jar'?1:name==='cup'?.48:.74
  const t=theta+.005*y
  const radial=radius*(1+.0044*sin(3*t)+.0031*cos(2*t)+.0016*sin(7*theta-y*.01))
  const ridges=strength*Math.min(1,radius/45)*(.19*sin(y*1.31+.35*sin(t))+.31*sin(y*.71+.21*sin(t*2)))
  const r=radial+ridges
  const rim=Math.min(1,Math.max(0,y/forms[name].mark))
  const x=r*sin(theta)+strength*(1.35*sin(y/84)-.45)*rim
  const z=r*cos(theta)+strength*.62*sin(y/47)*rim
  const height=y+rim*strength*Math.min(1,radius/56)*(.72*sin(theta+.6)+.56*cos(3*theta))
  return [x*.001,height*.001,z*.001]
}

function skin(steps,segments,point,roundEnds=false) {
  const position=[],uv=[],index=[]
  for(let k=0;k<=steps;k++) {
    for(let j=0;j<=segments;j++) {
      const u=j/segments
      const [x,y,z,v]=point(k,u)
      position.push(x,y,z);uv.push(u,1-v)
      if (!j || !k) continue
      const b=k*(segments+1)+j,a=b-segments-1
      if (!roundEnds || k>1) index.push(a-1,a,b-1)
      if (!roundEnds || k<steps) index.push(a,b,b-1)
    }
  }
  const g=new BufferGeometry()
  g.setAttribute('position',new Float32BufferAttribute(position,3))
  g.setAttribute('uv',new Float32BufferAttribute(uv,2))
  g.setIndex(index)
  g.computeVertexNormals()
  const n=g.attributes.normal
  const normal=new Vector3()
  for(let k=0;k<=steps;k++) {
    const start=k*(segments+1),end=start+segments
    if (roundEnds && (k===0 || k===steps)) {
      for(let j=start;j<=end;j++) n.setXYZ(j,0,k===0?-1:1,0)
    } else {
      normal.fromBufferAttribute(n,start).add(new Vector3().fromBufferAttribute(n,end)).normalize()
      n.setXYZ(start,...normal)
      n.setXYZ(end,...normal)
    }
  }
  // Drift in an automatically estimated tangent at the UV seam becomes
  // a bright line in the gloss. Use the same centred chord on both copies.
  // At the two poles borrow the neighbouring ring, since the pole faces
  // have a collapsed edge. Increasing row number decreases texture V.
  const p=g.attributes.position,tangent=[]
  const along=new Vector3(),previous=new Vector3()
  for(let k=0;k<=steps;k++) {
    const row=roundEnds?Math.max(1,Math.min(steps-1,k)):k
    const start=row*(segments+1)
    for(let j=0;j<=segments;j++) {
      normal.fromBufferAttribute(n,k*(segments+1)+j)
      along.fromBufferAttribute(p,start+(j+1)%segments)
        .sub(previous.fromBufferAttribute(p,start+(j+segments-1)%segments))
        .projectOnPlane(normal).normalize()
      tangent.push(...along,-1)
    }
  }
  g.setAttribute('tangent',new Float32BufferAttribute(tangent,4))
  g.computeBoundingBox()
  g.computeBoundingSphere()
  return g
}

export function vessel(name) {
  const {rows,segments}=forms[name]
  return skin(rows.length-1,segments,(k,u)=>{
    const {point,v}=rows[k]
    return [...surface(name,turn*(u-.5),point.x,point.y),v]
  },true)
}

export function ribbon(name,sign=1) {
  const {handle,strap:[r,w]}=forms[name]
  const path=new CatmullRomCurve3(handle.map(([x,y],i)=>new Vector3(x*sign,y,1.5*sin(i*.8))))
  const steps=name==='jar'?52:36
  return skin(steps,32,(k,u)=>{
    const t=k/steps,p=path.getPointAt(t),dir=path.getTangentAt(t)
    const a=turn*u,outer=cos(a)
    const press=1+.31*Math.exp(-(((t-.925)/.09)**2))+.24*Math.exp(-(((t-.06)/.086)**2))
    // Twin finger flutes run down the outside of a flattened strap.
    const groove=1-.145*Math.exp(-(((Math.abs(sin(a))-.34)/.16)**2))
    const x=outer*r*press*(outer>0?groove:1)
    const z=w*sin(a)*press*(1+.034*sin(t*19))
    return [(p.x-dir.y*x*sign)*.001,(p.y+dir.x*x*sign)*.001,(p.z+sign*z)*.001,t]
  })
}

export const flawAngle=1.227
export const joint=surface('jar',flawAngle,68.7,271)
export const levelAtJoint=(tilt,height)=>height-(joint[1]+joint[0]*Math.tan(tilt))*1000

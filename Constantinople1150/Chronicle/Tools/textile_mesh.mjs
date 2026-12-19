// Market cloth for the Chronicle build. This works on copies of the
// streaming meshes only. The District source and collision stay independent.
import { gunzipSync } from 'node:zlib'
import { readFileSync } from 'node:fs'
import { join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'
import { MeshoptEncoder as encoder } from 'meshoptimizer'
import { unpack } from '../Engine/assets.mjs'
// Placement and stock from District/Tools/roadworks.trestles and house.counter.
// The frontage rotates with the street. Preserve the source rolls' centres,
// clearances, dyes and supporting crate and counter heights.
const { sin, cos, PI, min, max, abs, hypot } = Math
const tau = PI * 2
const street = -16.15 * PI / 180

export function stock() {
  const rolls = []
  function add(x,y,z,a,front,rear,radius,dye,spindle) {
    rolls.push({
      x:-128 + cos(street)*x - sin(street)*y,
      y:116 + sin(street)*x + cos(street)*y,
      z:z - .448, c:cos(street+a), s:sin(street+a),
      front, rear, radius, dye, spindle, phase:rolls.length * 2.39996 + .73
    })
  }
  const dyes = ['Indigo','Cinnabar','Saffron','Ivy','Flax']
  for (const [kind,u,v] of [[2,-48.489,6.512], [5,-86.241,-6.533]]) {
    const side = v>0 ? -1 : 1
    for (let i=0; i<3; i++) {
      const a = (side < 0 ? PI : 0) + (-3 + 7*i) * PI / 180
      for (let n=0; n<2; n++) {
        const dx = .123*(2*n-1)
        add(u + side*(i-1)*.576 + dx*cos(a), v + side*.097*sin(i*3.688) + dx*sin(a),
          .532, a, .25, -.236, .117, dyes[(kind+n+i)%5], false)
      }
    }
  }
  const bolts = ['Mulberry','Cinnabar','Saffron','Ivy','Lapis','Walnut','Turquoise','Indigo']
  for (let i=0; i<5; i++) for (let j=0; j<=(i===0 || i===2 || i===3 ? 1 : 0); j++) {
    add(-105.126 - (i-2)*.296 - .148*j, 7.179, 1.005+j*Math.sqrt(.272**2-.148**2), PI,
      .306+.039*sin(i*2.879+.114*j), -.318+.05*sin(i*1.64+j), .136, bolts[i+3*j], true)
  }
  return rolls
}

// Refuse to replace a revised prop layout. In particular, never infer a bolt
// from the linen material alone. It occurs on doors, curtains and residents.
function checkLayout(geometry, materials, rolls) {
  const { position, aSurface } = geometry.attributes
  const seen = new Uint8Array(rolls.length)
  const accepted = new Set(['Rope','Wood','Char', ...rolls.map(r => r.dye)].map(name => materials[name]))
  for (let i=0; i<position.count; i++) {
    const id = aSurface.getX(i)
    if (id === materials.Setts) continue
    if (!accepted.has(id)) return false
    const px = position.getX(i), py = position.getZ(i), pz = position.getY(i)
    let found = false
    for (let j=0; j<rolls.length; j++) {
      const r = rolls[j]
      const dx = px-r.x
      if (abs(dx) > .42) continue
      const dy = py-r.y, dz = pz-r.z
      const x = dx*r.c + dy*r.s, y = -dx*r.s + dy*r.c
      if (y > r.front+(r.spindle ? .046 : .002) || y < r.rear-.002) continue
      const d = x*x + dz*dz
      if (d > (r.radius+.006)**2) continue
      found = true
      if (id === materials[r.dye] && abs(d-r.radius*r.radius)<.0006) {
        if (abs(y-r.front) < .002) seen[j] |= 1
        if (abs(y-r.rear) < .002) seen[j] |= 2
      }
    }
    if (!found) return false
  }
  return seen.every(v => v === 3)
}

// On Light, the generic crate LOD can lose its lid under a roll. Match
// only these six crates by the midpoint, heading and scale of the stock.
function supports(crates, tables, rolls) {
  const first = rolls[12], last = rolls[19]
  const hasCounter = tables.some(([x,y,z,angle,sx,sy,sz]) =>
    abs(x-(first.x+last.x)*.5)<.001 && abs(y-(first.y+last.y)*.5)<.001 && abs(z+.448)<.001 &&
    abs(cos(angle*PI/180)-first.c)<.001 && abs(sin(angle*PI/180)-first.s)<.001 &&
    [sx,sy,sz].every(value => abs(value-1)<.001))
  if (!hasCounter) return []
  const found = new Set()
  for (let i=0; i<12; i+=2) {
    const a = rolls[i], b = rolls[i+1]
    const index = crates.findIndex(([x,y,z,angle,sx,sy,sz]) =>
      abs(x-(a.x+b.x)*.5)<.001 && abs(y-(a.y+b.y)*.5)<.001 && abs(z+.448)<.001 &&
      abs(cos(angle*PI/180)-a.c)<.001 && abs(sin(angle*PI/180)-a.s)<.001 &&
      [sx,sy,sz].every(value => abs(value-.866)<.001))
    if (index<0 || found.has(index)) return []
    found.add(index)
  }
  return [...found]
}

// Copy the scattered paving triangles independently of the three stalls.
function batch(geometry, materials, paving=false) {
  const { position, normal, color, uv, aSurface } = geometry.attributes
  const xyz=[], normals=[], colors=[], coords=[], surfaces=[], classes=[], indices=[]
  const source = paving ? geometry.index.array : []
  const reuse = new Map()
  for (const k of source) {
    const id = aSurface.getX(k)
    if (id !== materials.Setts) continue
    if (!reuse.has(k)) {
      reuse.set(k,surfaces.length)
      surfaces.push(id)
      classes.push(0)
      const b=k*3
      for (let j=b; j<b+3; j++) {
        xyz.push(position.array[j])
        normals.push(normal.array[j])
        colors.push(color.array[j])
      }
      coords.push(uv.getX(k),uv.getY(k))
    }
    indices.push(reuse.get(k))
  }

  function vertex(r, x,y,z, nx,ny,nz, u,v, tone, material, weave=0) {
    const i = surfaces.length, {c,s} = r
    xyz.push(r.x + x*c - y*s, r.z + z, r.y + x*s + y*c)
    const f = 127 / Math.sqrt(nx*nx+ny*ny+nz*nz)
    normals.push(Math.round((nx*c-ny*s)*f),Math.round(nz*f),Math.round((nx*s+ny*c)*f))
    coords.push(u,v)
    const shade=Math.round(255*min(1,max(0,tone)))
    colors.push(shade,shade,shade)
    surfaces.push(materials[material])
    classes.push(weave)
    return i
  }

  function bridge(a,b,reverse=false) {
    for (let i=1;i<a.length;i++) {
      if (reverse) indices.push(a[i-1],b[i-1],a[i],a[i],b[i-1],b[i])
      else indices.push(a[i-1],a[i],b[i-1],a[i],b[i],b[i-1])
    }
  }
  function finish() {
    const attr = position.constructor
    geometry.setAttribute('position',new attr(new Float32Array(xyz),3))
    geometry.setAttribute('normal',new attr(new Int8Array(normals),3,true))
    geometry.setAttribute('color',new attr(new Uint8Array(colors),3,true))
    geometry.setAttribute('uv',new attr(new Float32Array(coords),2))
    geometry.setAttribute('aSurface',new attr(new Uint16Array(surfaces),1))
    geometry.setAttribute('aLined',new attr(new Uint8Array(classes),1))
    geometry.setIndex(new attr(new Uint32Array(indices),1))
    return {vertices:surfaces.length,triangles:indices.length/3}
  }
  return { vertex, bridge, finish, indices }
}

// Local x is across the crate, y approaches the buyer, z is vertical.
export function bolt(mesh, r, tag, reduced) {
  const { phase:p, radius:R, dye, rear, front, spindle } = r
  const { vertex, bridge, indices } = mesh
  const count = reduced ? 14 : 30
  const span = front-rear
  const ties = spindle ? [.107,.891] : [.5+.047*sin(p)]
  const seam = tag%4===2 ? 1.425+.5*cos(p) : 1.09 + 1.835*sin(p)
  function sample(a, lip=0) {
    const x=cos(a), z=sin(a)
    return {
      x,z,lip,a,
      outer:R*(1 + .021*sin(2*a+p) + .013*sin(3*a-p) + .009*cos(7*a-2*p)),
      crease:.0016*cos(6*a+p) + .0011*sin(9*a-p),
      skew:.0039*sin(2*a+p) + .0015*sin(7*a-p) + .0011*sin(11*a+2*p),
      tilt:.0065*sin(p+a)+.0028*sin(2*a-p),
      twist:.0046*cos(a-p),
      drift:.0047*sin(3*a+p) + .0019*sin(7*a-p),
      light:.833+.048*sin(3*a+p)+.026*sin(11*a)+.075*cos(p) - .379*max(0,-z)**3
    }
  }
  const turn = Array.from({length:count+1},(_,i)=>{
    if (reduced) return sample(seam+tau*i/count)
    if (i===0 || i===count) return sample(seam,-.00138)
    if (i===1) return sample(seam+.021,.00246)
    if (i===2) return sample(seam+.095,.00147)
    return sample(seam+.095 + (i-2)*(tau-.095)/(count-2))
  })
  const shell = (t,o) => o.outer + o.crease*cos(4.7*t-p) + o.twist*(t-.5)
  const depth = (t,o) => rear + span*t + o.tilt*(1-abs(t*2-1)) + o.skew*(1-t) + o.drift*t
  function strip(previous,row,flip=false) {
    if (previous) bridge(previous,row,flip)
    return row
  }
  let sleeve
  // Roll the edge over at each end. Where a cord seats itself the rolls
  // compress, while adjacent cloth rises a little under the same load.
  const trim = ['Flax','Saffron','Walnut','Turquoise'].includes(dye) ? 'Lapis' : 'Flax'
  const trimStart=.021+.0048*cos(1.414*p), trimEnd=trimStart+.0086+.003*sin(p)
  const striped = spindle || tag%3!==1
  const rows = [[0,.957,-.64,.82],[trimStart,.999,-.08,.99],[trimEnd,1.002,0,1]]
  for (const t of ties) {
    rows.push([t-.052,1.005,0,1], [t-.021,.976,.17,.65], [t,.962,0,.54],
      [t+.021,.976,-.17,.65], [t+.052,1.005,0,1])
  }
  rows.push([1-trimEnd,1.002,0,1],[1-trimStart,.999,.08,.99],[1,.957,.64,.82])
  // Reuse each edge's contour on both sides of the trim. A second floating
  // strip catches gaps and sparkles when a grazing camera crosses the stall.
  function course([t,f,ny,value], thread) {
    return turn.map((o,i)=>{
      const pressure = f===.962 ? .083 : f===.976 ? .31 : 1
      const length = (shell(t,o)+o.lip*pressure)*f
      const crease = !reduced && (!i || i===count)
      const shade = value*o.light*(crease ? .38 : 1)*(thread===dye ? 1 : .534)
      return vertex(r,o.x*length,depth(t,o),max(-R,o.z*length),o.x,ny,o.z,
        .05+t*.9, (o.a-seam)/PI + p, shade,thread,24)
    })
  }
  let last=dye
  for(let i=0;i<rows.length;i++) {
    if (reduced && rows[i][1]===.976) continue
    const thread = striped && (i===2 || i===rows.length-2) ? trim : dye
    if(last!==thread) sleeve=course(rows[i-1],thread)
    sleeve=strip(sleeve,course(rows[i],thread))
    last=thread
  }

  for (const side of [-1,1]) {
    const t = side > 0 ? 1 : 0
    const end = t ? front : rear
    const core = spindle ? .033/R : .094+.0167*sin(3.78*p)
    const layers = reduced ? [[core,-.006,.485],[.67,.001,.806],[.957,0,.841]] :
      [[core,-.006,.483], [core+.066,.001,.824], [.571,.003,.912], [.813,.001,.91], [.957,0,.819]]
    let cap
    for (const [f,bias,value] of layers) {
      const band = turn.map((o,i)=>{
        const pinch = spindle ? 0 : max(0, 1.-2.2*f)
        const irregular = .241*cos(2.*o.a+p) + .119*sin(3.*o.a+4.*p)
        const radius = (shell(t,o) + o.lip*(f>.9 ? 1 : 0))*f*(1.+pinch*irregular)
        const y = end + (depth(t,o)-end)*(f/.957) + bias*side*.35
        const lean = f>.9 ? .26 : -.08
        return vertex(r,o.x*radius,y,max(-R,o.z*radius),o.x*lean,side,o.z*lean,
          .5+side*f*cos(o.a+p)/2.3,.5-f*sin(o.a+p)/2.3,value*o.light,dye,tag%2?27:25)
      })
      if (!cap) {
        const hub = vertex(r,0,end-side*.038,0,0,side,0,.5,.5,.066,dye,tag%2?27:25)
        for (let i=0;i<count;i++) {
          if (t) indices.push(hub,band[i],band[i+1])
          else indices.push(hub,band[i+1],band[i])
        }
      }
      cap=strip(cap,band,Boolean(t))
    }
    if (!spindle) continue
    const tip = t ? .033+.006*sin(p) : .011
    const profile = reduced ? [[.033,-.019,0,.48],[.033,tip,.4,.83],[.015,tip,1,.19]] :
      [[.032,-.019,.0,.47],[.033,tip-.004,.0,.84],
      [.029,tip,.71,.916],[.017,tip,1,.714],[.016,tip-.011,1,.136]]
    let wood
    for (const [w,d,ny,tone] of profile) {
      const band = turn.map((o,i)=>vertex(r,o.x*w,end+side*d,o.z*w,
        (1-ny)*o.x,side*ny,(1-ny)*o.z,.247+.314*tag+o.x*w/.32,.253+.246*tag-o.z*w/.7+d*.491,tone,'Wood'))
      wood=strip(wood,band,!t)
    }
    const hole=vertex(r,0,end,0,0,side,0,.247+.314*tag,.253+.246*tag,.193,'Wood')
    for (let i=0;i<count;i++) {
      if (t) indices.push(hole,wood[i],wood[i+1])
      else indices.push(hole,wood[i+1],wood[i])
    }
  }
  for (const t of ties) {
    const lace = spindle && dye !== 'Flax' ? 'Flax' : 'Rope'
    const cross = reduced ? [[-.009,.006,0,.81],[.009,.006,0,.81]] :
      [[-.009,.001,-1,.49],[-.008,.006,-.46,.873],[0,.007,0,1],[.008,.006,.46,.881],[.009,.001,1,.479]]
    let tie
    for (const [d,bias,n,tone] of cross) {
      const band = turn.map((o,i)=>{
        const length = shell(t,o)*.962 + bias
        return vertex(r,o.x*length,depth(t,o)+d,max(-R,o.z*length), o.x,n,o.z,
          d/.018+.5, 3*(o.a-seam)/PI, tone*o.light,lace,26)
      })
      tie = strip(tie,band)
    }
    if (!spindle && !reduced) lash(mesh,r,t,sample,shell,depth)
  }
  if (!spindle && !reduced) fringe(mesh,r,seam,sample,shell,depth)
}


// The local axis frame has the opposite winding to the renderer.
// Carry a frame along a thin cord so its cross section follows each turn.
function thread(mesh, r, points, radius, dye='Rope', facets=5, material=26) {
  const relaxed = [points[0]]
  for (let i=1;i<points.length-1;i++) {
    if (radius < .001) break
    const q = points[i]
    for (const v of [points[i-1],points[i+1]]) {
      relaxed.push(q.slice(0,3).map((x,j)=>x*.71+.29*v[j]).concat(q[3]))
    }
  }
  relaxed.push(points.at(-1))
  if (radius>=.001) points=relaxed
  const unit = v => {
    const n=hypot(...v)
    return v.map(x=>x/n)
  }
  const cross = ([a,b,c],[d,e,f]) => [b*f-c*e,c*d-a*f,a*e-b*d]
  let last, up=[0,0,1], travel=0
  for (let i=0;i<points.length;i++) {
    const [x,y,z,k=1] = points[i]
    const a=points[max(0,i-1)], b=points[min(points.length-1,i+1)]
    const direction = unit([b[0]-a[0],b[1]-a[1],b[2]-a[2]])
    // A strand cannot stay round on the inside of a tight bend.
    let width=radius*k
    if (i && i+1<points.length) {
      const left=[x-a[0],y-a[1],z-a[2]],right=[b[0]-x,b[1]-y,b[2]-z]
      const twiceArea=hypot(...cross(left,right))
      const span=hypot(b[0]-a[0],b[1]-a[1],b[2]-a[2])
      if (twiceArea>1e-9) width=min(width,.323*hypot(...left)*hypot(...right)*span/twiceArea)
    }
    const across=unit(cross(up,direction))
    up=cross(direction,across)
    const row=[]
    travel += hypot(x-a[0],y-a[1],z-a[2])
    for(let j=0; j<=facets; j++) {
      const u = cos(tau*j/facets), v = sin(tau*j/facets)
      const nx = u*across[0]+v*up[0]
      const ny = u*across[1]+v*up[1]
      const nz = u*across[2]+v*up[2]
      const w = width
      row.push(mesh.vertex(r,x+w*nx,y+w*ny,z+w*nz,nx,ny,nz,(1+j/facets)/3,travel*8.3,
        .734 + .156*nz,dye,material))
    }
    if(last) mesh.bridge(last,row,true)
    last=row
  }
}

function lash(mesh,r,t,sample,shell,depth) {
  const p = r.phase
  const head = PI*.5 + .693*sin(.616*p)
  const sign = cos(p*.825)>0 ? 1 : -1
  const spread = .89+.17*sin(2.35*p)
  function at([arc, axial, height, k]) {
    const o = sample(head + sign*arc*spread*.001/r.radius)
    const u = t+axial*.001/(r.front-r.rear)
    const pinch = .038*max(0,1-abs(axial)/31.)
    const reach = shell(u,o)*(1-pinch)+height*.001
    return [o.x*reach,depth(t,o)+axial*.001,o.z*reach,k]
  }
  // Two tucks in opposite directions, the ends lying loosely on the roll.
  const tail = 17*sin(p*1.3)
  thread(mesh,r,[[-26,-3,4,.55],[-13,-3,8],[-6,1,13],[2,6,14],[9,6,11],
    [9,0,8],[6,-9,8],[11,-17,5],[21,-24,4],[38,-30+tail*.263,3.8],
    [56,-44+tail,3.5,.94],[62,-49+tail,3,.53]].map(at),.00314)
  thread(mesh,r,[[27,3,4,.55],[13,1,8],[5,-5,13],[-4,-5,14],[-11,1,12],
    [-11,7,8],[-5,13,6],[2,22,4],[-3,35,3.1],[-21+tail,48,3.4,.89],
    [-29+tail,49,3,.46]].map(at),.00321)
  for (const off of [-2,1]) {
    thread(mesh,r,[[61,-48+tail,2.8],[68,-52+tail+off,1.37],[72-off,-56+tail+2*off,.93,.49]].map(at),
      .00082,off===1?'Flax':'Rope',3)
  }
}

function fringe(mesh,r,seam,sample,shell,depth) {
  const p=r.phase
  for(let i=0;i<7;i++) {
    const a=seam+.017
    const t=.036 + .923*((.943+.38191*i+.092*sin(p))%1)
    if(abs(t-.50)<.092) continue
    const u=sin(7.61*i+p),v=cos(3.136*i+.45*p)
    function at(angle,offset,height,w) {
      const o=sample(angle)
      const k=t+offset
      const radius=shell(k,o)+height
      return [o.x*radius,depth(k,o),o.z*radius,w]
    }
    thread(mesh,r,[at(a,.0,.00088,.97),at(a-.033,.004*v,.0033,.82),
      at(a-.063-.017*v,.007*u,.0021,.67),at(a-.107-.035*u,.012*u,.0015,.43)],
      .00071,r.dye,3,24)
  }
}

// Use one local quantisation box per counter. Quantising a cord across
// the full street can move a corner by more than the diameter of a yarn.
function bounds(meshes) {
  const lo=[Infinity,Infinity,Infinity],hi=[-Infinity,-Infinity,-Infinity]
  for (const m of meshes) {
    const {position} = m.attributes
    for(let i=0;i<position.count;i++) {
      const p=[position.getX(i),position.getZ(i),position.getY(i)]
      for(let j=0;j<3;j++) {
        lo[j]=min(lo[j],p[j])
        hi[j]=max(hi[j],p[j])
      }
    }
  }
  return [lo,hi]
}

function pack(g, model, finishes) {
  const {position,normal,color,uv,aSurface,aLined} = g.attributes
  const indices=g.index.array
  const n=position.count
  const bytes=new Uint8Array(n*24)
  const words=new Uint16Array(bytes.buffer)
  const floats=new Float32Array(bytes.buffer)
  const [lo,hi]=model.bounds
  const scale=lo.map((v,j)=>65535/(hi[j]-v))
  for(let i=0;i<n;i++) {
    const key=aSurface.getX(i)
    const material=aLined.getX(i)
    const id=material===0 ? key : finishes[material][key]
    if (id === undefined) throw Error('No textile material for '+key+'/'+material)
    let slot=model.materials.indexOf(id)
    if(slot<0) slot=model.materials.push(id)-1
    const p=[position.getX(i),position.getZ(i),position.getY(i)]
    for(let j=0;j<3;j++) {
      words[i*12+j]=Math.round((p[j]-lo[j])*scale[j])
      bytes[i*24+8+j]=normal.array[i*3+[0,2,1][j]]
      bytes[i*24+12+j]=color.array[i*3+j]
    }
    bytes[i*24+15]=255
    words[i*12+3]=slot
    floats[i*6+4]=Math.round(uv.getX(i)*65536)/65536
    floats[i*6+5]=Math.round(uv.getY(i)*65536)/65536
  }
  const vb=encoder.encodeVertexBuffer(bytes,n,24)
  const ib=encoder.encodeIndexBuffer(new Uint8Array(indices.buffer),indices.length,4)
  const header=new Uint32Array([0x31504752,n,indices.length,vb.length,ib.length])
  const content=Buffer.concat([Buffer.from(header.buffer),vb,ib]).toString('base64')
  return {vertices:n,triangles:indices.length/3,content}
}

export async function collection({folder, source, crates, tables, names, finishes}) {
  // These placements are in street coordinates. A new instance transform
  // would move the cloth away from the independently placed supports.
  if (source.instances.length !== 1 ||
      [0,0,0,0,1,1,1].some((v,i) => source.instances[0][i] !== v)) return null
  await encoder.ready
  const materials=Object.fromEntries(names.map((name,i)=>[name,i]))
  const rolls=stock()
  const boxes=supports(crates,tables,rolls)
  if (!boxes.length) return null
  const original=[]
  for(const level of source.levels) {
    if (!/^[a-f0-9]{24}$/.test(level.id)) throw Error('Invalid textile source level')
    const bytes=gunzipSync(readFileSync(join(folder,'models',level.id+'.bin.gz')))
    const g=await unpack(bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.length),source,level)
    if (!checkLayout(g,materials,rolls)) return null
    // Twelve bundles with a central tie and eight counter spindles.
    // A new batch sharing their materials must not be removed with them.
    if (!original.length) {
      const slots = g.attributes.aSurface.array
      const corners = g.index.array.reduce((sum,k)=>sum + Number(slots[k]!==materials.Setts),0)
      if (corners !== 9792*3) return null
    }
    original.push(g)
  }
  const result={}
  for (const [name,start,end] of [['MerchantStands',0,0],['MarketLinen',0,6],['MarketDyes',6,12],['MarketSpindles',12,20]]) {
    const paving = start===end
    const meshes=original.map((g,i)=>{
      const geo=g.clone()
      const mesh=batch(geo,materials,paving)
      for(let k=start;k<end;k++) bolt(mesh,rolls[k],k,i>0)
      mesh.finish()
      return geo
    })
    const record={...source,materials:[],bounds:paving?source.bounds:bounds(meshes)}
    // Never carry a roll farther than the furniture. Light's smallest
    // angled box culls at 42.86 m, the spindle counter at 64 m. Allow
    // for the distance between the two nearest points on their bounds.
    if (!paving) record.instances = source.instances.map(row => {
      const placed = [...row]
      placed[7] = Math.min(row[7] || Infinity, start===12 ? 63 : 41)
      return placed
    })
    record.levels=meshes.map(g=>pack(g,record,finishes))
    result[name]=record
  }
  return {models:result, boxes}
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  process.stdout.write(JSON.stringify(await collection(JSON.parse(readFileSync(0,'utf8')))))
}

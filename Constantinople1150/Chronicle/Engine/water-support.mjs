import * as THREE from 'three'
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js'
import { mesh } from './water-ware.mjs'
import { surface,turn } from './water-vessels.mjs'

// Separate the support, hanging gear, spout and leak from the exported
// earthenware. Metres in the local frame, zero at the board surface.
const v=(x,y,z)=>new THREE.Vector3(x,y,z)
export function tube(group,mat,points,r,segments=26,sides=8,name='Cord') {
  const path=new THREE.CatmullRomCurve3(points.map(p=>v(...p)))
  return mesh(group,name,new THREE.TubeGeometry(path,segments,r,sides,false),mat)
}
export function finish(color,roughness,metalness=0) {
  return new THREE.MeshStandardMaterial({color,roughness,metalness})
}
function board(group,name,size,p,mat,edge=.005) {
  const g=new RoundedBoxGeometry(...size,2,edge)
  return mesh(group,name,g,mat,...p)
}
function fibre(base,warm=true) {
  const n=256
  const data=new Uint8Array(n*n*4)
  let seed=warm?4131:309
  const rng=()=>{seed=(1664525*seed+1013904223)>>>0;return (seed>>>8)/16777216-.5}
  for(let y=0;y<n;y++) for(let x=0;x<n;x++) {
    const u=turn*x/n,v=turn*y/n
    const ring=Math.hypot((x-179)/2,y-135)
    const knot=Math.max(0,1-ring/27)
    const grain=v*19+1.3*Math.sin(u)+Math.sin(v*4+3*u)*.19+knot*ring
    const k=warm ? .82+.085*Math.sin(grain)+.062*Math.sin(2.8*grain+u)+.105*rng()-.34*knot+.054*Math.sin(v*5-u) :
      .84+.115*rng()+.066*Math.sin(u*4+Math.cos(v*3))+.05*Math.cos(u*3-v*5)
    const i=4*(y*n+x)
    data[i]=Math.min(255,253*k);data[i+1]=Math.min(255,249*k);data[i+2]=Math.min(255,242*k);data[i+3]=255
  }
  const map=new THREE.DataTexture(data,n,n)
  map.wrapS=map.wrapT=THREE.RepeatWrapping
  map.generateMipmaps=true
  map.minFilter=THREE.LinearMipmapLinearFilter
  map.magFilter=THREE.LinearFilter
  map.colorSpace=THREE.SRGBColorSpace
  map.needsUpdate=true
  const m=finish(base,warm?.59:.76)
  m.map=map
  return m
}

export function stand(root) {
  const stone=fibre(0xb6a18a,false),wood=fibre(0x8c5635),oak=fibre(0x663c21)
  const bronze=finish(0x92613b,.37,.72),verdigris=finish(0x416759,.63,.49)
  const iron=finish(0x2e2824,.46,.81),cord=finish(0xb18b55,.76)
  const dark=finish(0x170f0c,.85),fibreDark=finish(0x79512e,.69)
  const base=new THREE.Group(),hanger=new THREE.Group(),spout=new THREE.Group()
  root.add(base,hanger,spout)
  for(const side of [-1,1]) {
    const x=.427*side
    board(base,'Limestone trestle',[.131,.691,.42],[x,-.427,0],stone,.012)
    board(base,'Foot',[.176,.082,.482],[x,-.787,0],stone,.009)
    board(base,'Cap',[.174,.087,.464],[x,-.122,0],stone,.009)
    board(base,'Bead',[.156,.026,.44],[x,-.177,0],stone,.006)
    board(base,'Carved face',[.087,.477,.023],[x,-.451,.207],wood)
    for (const y of [-.29,-.626]) mesh(base,'Peg',new THREE.IcosahedronGeometry(.014,1),bronze,x,y,.222)
  }
  board(base,'Cross rail',[1.026,.047,.44],[0,-.075,0],oak)
  for(let j=0;j<4;j++) {
    const z=(j-1.5)*.142
    const plank=board(base,'Plank',[1.146,.056,.141],[0,-.028,z],j%2?wood:oak,.004)
    plank.rotation.y=.0008*Math.sin(j*9)
    for(const side of [-1,1]) mesh(base,'Peg',new THREE.CylinderGeometry(.007,.007,.003,9),iron,side*.437,.0002,z)
  }
  board(base,'Back rail',[1.11,.074,.04],[0,.011,-.264],oak)
  for(let j=0;j<3;j++) {
    const z=.283
    board(base,'Copper strip',[1.124,.004,.004],[0,-.012-j*.014,z],j===1?verdigris:bronze,.001)
  }

  for(const side of [-1,1]) {
    const x=.38*side
    board(hanger,'Yoke post',[.06,.654,.057],[x,.317,-.093],oak)
    board(hanger,'Brace',[.038,.22,.044],[x-side*.075,.555,-.093],wood).rotation.z=side*.75
    for(const y of [.058,.067,.076,.532,.544,.557]) board(hanger,'Tie',[.067,.007,.065],[x,y,-.093],cord,.003)
  }
  board(hanger,'Yoke',[.93,.059,.078],[0,.645,-.093],wood)
  board(hanger,'Hook rail',[.061,.049,.296],[0,.689,-.02],oak)
  for(const side of [-1,1]) {
    const x=.128*side
    const end=.436
    for(let j=0;j<2;j++) tube(hanger,j?cord:fibreDark,
      [[x,end,-.024],[x-side*.013,end+.028,-.006+j*.009],[side*.074,.552,j*.006],[side*.019,.642,j*.008],[side*.01,.708,.016+j*.01]],
      .0038,28)
    tube(hanger,cord,[[x,end,-.031],[x-side*.016,end-.028,-.017],[x-side*.011,end-.029,.018],
      [x,end,.027],[x-side*.026,end+.06,0]],.0048,30)
    for(let k=0;k<5;k++) {
      const wrap=mesh(hanger,'Turn',new THREE.TorusGeometry(.0224,.0038,6,19),k%2?cord:fibreDark,
        x-side*(k-2)*.0058,end+.0012*(k-2),0)
      wrap.rotation.y=Math.PI/2
      wrap.rotation.x=.22
    }
    tube(hanger,fibreDark,[[x,end,.022],[x+side*.013,end-.011,.03],[x+side*.025,end-.048,.022],
      [x+side*.017,end-.082,.027]],.003,21)
  }
  for(let k=0;k<6;k++) {
    const wrap=mesh(hanger,'Turn',new THREE.TorusGeometry(.039,.0035,7,22),k%2?cord:fibreDark,0,.687,k*.006)
    wrap.scale.y=.88
  }
  // A fresh draw comes from a separate outlet. The receiving basin
  // never supplies the drinking cup.
  const x=.354
  board(spout,'Outlet block',[.233,.417,.142],[x,.2,-.211],stone,.017)
  board(spout,'Coping',[.267,.073,.187],[x,.434,-.202],stone,.01)
  board(spout,'Lip',[.252,.023,.172],[x,.393,-.202],stone,.004)
  tube(spout,bronze,[[x,.296,-.16],[x,.297,-.092],[x,.294,-.047],[x,.272,.003],[x,.229,.024]],.022,32,20,'Spout')
  for(let i=0;i<3;i++) mesh(spout,'Collar',new THREE.TorusGeometry(.034+.018*i,.009,9,36),
    i===1?verdigris:bronze,x,.297,-.119-i*.009)
  for(const y of [.224,.234,.242]) mesh(spout,'Lip',new THREE.CylinderGeometry(.023,.023,.006,28),y===.234?verdigris:bronze,x,y,.024)
  mesh(spout,'Mouth',new THREE.CylinderGeometry(.014,.014,.0016,24),dark,x,.2207,.024)
  return {base,hanger,spout}
}

export function wetTrack(parent) {
  const gloss=finish(0x442511,.19,.31)
  const track=[[68.8,271],[69.6,263],[79.4,253],[101.5,242],[122.6,221],[132.4,199],[134.8,175],[134.5,162]]
  const path=track.map(([r,y],j)=>surface('jar',1.227-.043*Math.sin(j*2.2),r,y))
  const trail=tube(parent,gloss,path,.00175,48,8,'Water on clay')
  return {trail,gloss,lip:path.at(-1)}
}

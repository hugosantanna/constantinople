"use strict";
const T=THREE, scene=new T.Scene(),cam=new T.PerspectiveCamera(43,1,1,38000);
const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});
document.body.appendChild(renderer.domElement);
scene.background=new T.Color(0xb7dae4);
scene.fog=new T.FogExp2(0xe7dcca,.00016);
const sun=new T.DirectionalLight(0xffe0ac,2.45);
sun.position.set(-4,4,2);
renderer.shadowMap.enabled=true;
renderer.shadowMap.type=T.PCFSoftShadowMap;
sun.castShadow=true;
sun.shadow.mapSize.set(2048,2048);
sun.shadow.bias=-.00025;
sun.shadow.normalBias=.45;
scene.add(sun.target);
scene.add(sun,new T.HemisphereLight(0xfffaff,0xb69b91,1.68));
let seed=1150;
function rand(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
const pi=Math.PI, sin=Math.sin,cos=Math.cos,dist=Math.hypot;
const cube=new T.BoxGeometry(), round=new T.CylinderGeometry(.5,.5,1,24),
cap=new T.SphereGeometry(.5,32,12,0,2*pi,0,pi/2), pine=new T.ConeGeometry(.5,1,6),
roof=new T.ConeGeometry(.7071,1,4).rotateY(pi/4);
const groups=new Map(),tmp=new T.Object3D(),mat=new T.MeshLambertMaterial();
function put(g,x,y,z,w,h,d,color,a=0){
 tmp.position.set(x,y+h/2,z);tmp.rotation.y=a;tmp.scale.set(w,h,d);tmp.updateMatrix();
 if(!groups.has(g))groups.set(g,[]);
 groups.get(g).push([tmp.matrix.clone(),new T.Color(color)])
}
function box(...args){put(cube,...args)}
const stone=0xd1b38a, brick=0xad6648, lead=0x58676e, cream=0xead6ae;
function line(x,z,u,v,y,w,h,c){
 box((x+u)/2,y,(z+v)/2,dist(u-x,v-z)+.2,h,w,c,Math.atan2(z-v,u-x))
}
// Local metres, east +x and south +z. Approximate outline.
const shore=[[-4300,-2150],[-3480,-1640],[-2670,-1120],[-1700,-790],[-880,-510],[-130,-560],[380,-670],[570,-380],[435,165],[130,560],[-550,800],[-1220,820],[-1780,1090],[-2360,1230],[-3070,1750],[-3640,1920],[-4090,800],[-4470,-520],[-4540,-1510]];
function inside(x,z){
 let yes=false;
 shore.forEach(([a,b],i)=>{const [c,d]=shore[(i+1)%shore.length];if((b>z)!=(d>z)&&x<(c-a)*(z-b)/(d-b)+a)yes=!yes});
 return yes
}
function height(x,z){
 const north=x<-1700?-790+(x+1700)*.52:-510+Math.min(0,x+880)*.34;
 const south=750-x*.28;
 return Math.max(0,Math.min(1,(z-north+100)/480,(south-z)/580,(500-x)/470))*
 (31+13*sin(x/340)*cos(z/400)+17*Math.min(1,Math.abs(x/2500)))
}
function ground(points,fn,color){
 const shape=new T.Shape(points.map(([x,z])=>new T.Vector2(x,-z)));
 const geom=new T.ShapeGeometry(shape).rotateX(-pi/2),p=geom.attributes.position;
 for(let i=0;i<p.count;i++)p.setY(i,fn(p.getX(i),p.getZ(i)));
 geom.computeVertexNormals();scene.add(new T.Mesh(geom,new T.MeshLambertMaterial({color,side:T.DoubleSide})))
}
ground([[-16000,-16000],[16000,-16000],[16000,16000],[-16000,16000]],()=>-2,0x337887);
ground([[-9000,-2300],[-4700,-2750],[-2500,-1730],[-900,-1220],[540,-1560],[2500,-3500],[-9000,-9000]],()=>8,0x788555);
ground([[1650,-2100],[1350,10],[2350,1600],[1700,3850],[9000,6500],[9000,-5000]],()=>5,0x828855);
ground([[-11000,-4800],[-4900,-2700],[-4280,-2130],[-4520,-1510],[-4450,-520],[-4070,800],[-3620,1910],[-5500,2450],[-11000,2400]],()=>0,0x879451);
for(let i=0;i<1800;i++){
 let x=-4640-rand()*2400,z=rand()*3900-2000;
 put(pine,x,0,z,12,22,12,0x496237)
}
const land=new T.PlaneGeometry(5300,4300,265,215).rotateX(-pi/2).translate(-2000,0,-100),p=land.attributes.position,idx=[];
for(let i=0;i<p.count;i++){
 const x=p.getX(i),z=p.getZ(i);p.setY(i,height(x,z));
 if(i%266<265&&i<266*215&&inside(x+10,z+10))idx.push(i,i+266,i+1,i+1,i+266,i+267)
}
land.setIndex(idx);land.computeVertexNormals();const terrain=new T.Mesh(land,new T.MeshLambertMaterial({color:0x959056}));
terrain.receiveShadow=true;scene.add(terrain);
function wall(x,z,u,v,thick){
 const n=Math.ceil(dist(x-u,z-v)/(thick?53:75));
 for(let j=0;j<n;j++){
 const dx=(u-x)/n,dz=(v-z)/n,a=x+j*dx,b=z+j*dz,y=height(a,b),h=thick?13:8;
 line(a,b,a+dx,b+dz,-3,thick?6:4,y+h+3,stone);
 box(a,-4,b,thick?15:9,y+h+10,thick?15:9,cream);
 for(let k=0;k<10;k++)box(a+dx*k/10,y+h,b+dz*k/10,2,1.6,2,cream)
 }}
shore.forEach(([x,z],i)=>wall(x,z,...shore[(i+1)%shore.length],i>=15));
const reserves=[];
function keep(x,z,w,d){reserves.push([x,z,w/2,d/2])}
function dome(x,y,z,w){
 put(round,x,y,z,w,w*.26,w,brick);
 for(let j=0;j<24;j++){let a=j*pi/12;box(x+sin(a)*w*.5,y+.04*w,z+cos(a)*w*.5,w*.055,w*.18,.8,0x302f32,a)}
 put(round,x,y+w*.245,z,w*1.08,w*.055,w*1.08,cream);
 put(cap,x,y+w*.30-w*.34,z,w*1.09,w*.68,w*1.09,lead);
 box(x,y+w*.64,z,.45,2.2,.45,0xe3b55c);box(x,y+w*.653+1,z,1.7,.4,.4,0xe3b55c)
}
function church(x,z,s,five=false){
 const y=height(x,z);keep(x,z,112*s,105*s);
 box(x,y-6,z,104*s,6,96*s,0xc2a47a);
 for(let i=-1;i<=1;i++){
 box(x,y,z+i*22*s,77*s,(i?17:27)*s,23*s,brick);
 box(x,y+(i?17:27)*s,z+i*22*s,79*s,1*s,24*s,lead);
 for(let j=-3;j<=3;j++)box(x+j*10*s,y,z+i*31*s,4*s,20*s,8*s,stone)
 }
 for(let side of [-1,1]){
 for(let j=-3;j<=3;j++){
 box(x+side*38*s,y+6*s,z+j*8*s,2*s,7*s,3*s,0x574139);
 box(x+side*39*s,y,z+j*8*s+4*s,3*s,17*s,2*s,stone)
 }
 for(let j=-3;j<=3;j++)box(x+side*19*s,y+28*s,z+j*4*s,1*s,4*s,2*s,0x53413b)
}
box(x,y,z,38*s,35*s,37*s,stone);
 for(let side of [-1,1]){
 dome(x+side*25*s,y+21*s,z,22*s);
 if(five)dome(x,y+20*s,z+side*24*s,19*s);
 for(let j=-4;j<=4;j++)box(x+j*7*s,y+9*s,z+side*33.6*s,3*s,5*s,1*s,0x473631);
 for(let j=-2;j<=2;j++)box(x+j*6*s,y+27*s,z+side*18.5*s,3*s,5*s,1*s,0x473631)
 }
 dome(x,y+35*s,z,31*s)
}
church(0,0,1);church(96,-167,.58);church(-2600,-640,.8,true);
church(-2050,-635,.49,true);church(-1985,-635,.4);church(-420,640,.38);
function palace(x,z,w,d){
 keep(x,z,w+20,d+20);
 const y=height(x,z);
 box(x,y-12,z,w,12,d,stone);
 for(let k=0;k<4;k++){
 const a=k*pi/2,xx=x+sin(a)*(w/2-12),zz=z+cos(a)*(d/2-12),l=k%2?d:w;
 box(xx,y,zz,l,14,24,cream,a);put(roof,xx,y+14,zz,l+3,8,27,brick,a);
 for(let i=12;i<l-10;i+=6)box(xx+(i-l/2)*cos(a),y+5,zz-(i-l/2)*sin(a),3,6,24.4,0x513f36,a)
 }}
palace(50,240,210,240);palace(-4070,-1780,245,180);
for(let k=0;k<10;k++){
 const x=-68+k*15;
 for(let z of [97,188]){box(x,height(50,240),z,11,19,11,stone);put(roof,x,height(50,240)+19,z,13,6,13,brick)}
}
const hy=height(-215,230);
keep(-215,240,145,450);
box(-215,hy-14,207,130,14,364,stone);
put(round,-215,hy-14,389,130,14,130,stone);
box(-215,hy,207,86,.4,364,0xcba579);
put(round,-215,hy,389,86,.4,86,0xcba579);
box(-215,hy,240,8,1,270,stone);
for(let k=0;k<6;k++){
 const radius=44+3*k;
 for(let side of [-1,1])box(-215+side*radius,hy,207,3.1,2+k*2,364,cream);
 for(let t=0;t<40;t++){
  const a=(t+.5)*pi/40;
  box(-215+radius*cos(a),hy,389+radius*sin(a),3.2,2+k*2,radius*pi/40+.25,cream,-a)
 }
}
for(let k=0;k<36;k++)for(let side of [-1,1])box(-215+side*60,hy+12,40+k*10,3,5,3,cream);
for(let k=0;k<12;k++)box(-270+k*10,hy,29,9,9,11,brick);
for(let k=0;k<3;k++)put(pine,-215,hy,180+k*55,8,k===1?9:26,8,cream);
for(const [x,z] of [[-127,18],[-795,88],[-1700,96],[-2580,-60]]){
 keep(x,z,65,65);let y=height(x,z);put(round,x,y,z,6,34,6,0x895859);box(x,y+34,z,8,3,8,cream)
}
for(let i=0;i<87;i++){
 let x=-2680+i*10,z=-345,y=height(x,z);
 keep(x,z,14,26);box(x,y-3,z,4,22,5,stone);
 for(let h of [9,18])box(x,y+h,z,11,3,5,stone)
}
function occupied(x,z){return reserves.some(([a,b,w,d])=>Math.abs(x-a)<w+10&&Math.abs(z-b)<d+10)}
for(let k=0;k<65;k++){
 const x=-4200+rand()*4300,z=-1700+rand()*3000;
 if(inside(x,z)&&!occupied(x,z)&&height(x,z)>12)church(x,z,.24+rand()*.14)
}
const tiles=[0x994832,0xc27445,0x9d563b,0xb76343,0x814333],plaster=[cream,stone,0xb88967,0xc59874];
const pick=arr=>arr[Math.floor(rand()*arr.length)];
// Mark a broad route through the eastern districts.
for(let x=-2620;x<-145;x+=10){
 let z=80+35*sin(x/400);
 if(!occupied(x,z))box(x,height(x,z)-.78,z,12,1.05,24,0xc7ab82)
}
let homes=0;
for(let i=0;i<237;i++)for(let j=0;j<206;j++){
 const x=-4500+i*21+12*sin(j*.19+i*.08)+rand()*5,z=-2140+j*20+13*cos(i*.15+j*.09)+rand()*5;
 if(!inside(x,z)||occupied(x,z))continue;
 const y=height(x,z),lane=Math.abs(z-80-35*sin(x/400))<19||i%12===0||j%11===0;
 const density=.8+x*.000115+.18*sin(x/130)*sin(z/145);
 if(lane||rand()>density){
 if(rand()<.44&&!lane)put(pine,x,y-1,z,6+rand()*5,8+rand()*12,8,pick([0x304729,0x4e6129,0x677332]));
 continue
 }
 let w=10+rand()*8,d=9+rand()*7,h=4+Math.floor(rand()*3)*3,a=rand()*.45-.225+.24*cos(i*.15+j*.09);
 box(x,y-3,z,w,h+3,d,pick(plaster),a);put(roof,x,y+h,z,w+1,3.7,d+1,pick(tiles),a);
 homes++;
 if(x>-900&&z>-510&&z<620){
 for(let t of [-.24,.24])box(x+w*t*cos(a),y+h-2.5,z-w*t*sin(a),1.5,1.9,d+.2,0x534138,a);
 box(x,y,z,1.9,3,d+.25,0x64483c,a)
 }
}
for(let i=0;i<120;i++){
 const x=-2900+rand()*3300,z=-670+Math.min(0,x+920)*.5-rand()*175;
 if(inside(x,z))continue;
 put(round,x,-3,z,7,4,23,0x624633);box(x,1,z,.4,17,.4,0x51392e);box(x,6,z,10,10,.3,cream,rand()*pi)
}
for(let j=0;j<3100;j++){
 const x=rand()*9000-6000,z=rand()*6600-3300;
 if(!inside(x,z))box(x,-1.96,z,rand()*27,.05,rand()*2,0x669798)
}
for(const [g,data] of groups){
 const mesh=new T.InstancedMesh(g,mat,data.length);
 data.forEach(([m,c],i)=>{mesh.setMatrixAt(i,m);mesh.setColorAt(i,c)});
 mesh.castShadow=true;mesh.receiveShadow=true;scene.add(mesh)
}
groups.clear();
const views=[
 ['Bosphorus',-220,40,1260,1.94,.36],
 ['Hagia Sophia',0,0,185,.84,.37],
 ['Hippodrome',-215,220,530,-.28,.54],
 ['Golden Horn',-1600,-490,1950,3.45,.32],
 ['Holy Apostles',-2600,-640,320,2.6,.34],
 ['Land walls',-4170,540,1250,-1.2,.28],
 ['Peninsula',-1980,-80,6800,0,1.44]];
let x,z,r,a,b;
function draw(){
 cam.position.set(x+r*cos(b)*sin(a),height(x,z)+15+r*sin(b),z+r*cos(b)*cos(a));
 const span=Math.min(3200,r*.65);
 sun.target.position.set(x,0,z);sun.position.set(x-4000,4000,z+2000);
 Object.assign(sun.shadow.camera,{left:-span,right:span,top:span,bottom:-span,near:500,far:11500});
 sun.shadow.camera.updateProjectionMatrix();
 cam.lookAt(x,height(x,z)+15,z);scene.fog.density=.00018/(1+r/5000);
 renderer.render(scene,cam)
}
function select(i){
 [,x,z,r,a,b]=views[i];
 document.querySelectorAll('button').forEach((btn,j)=>btn.classList.toggle('active',j===i));
 document.querySelector('#status').textContent=views[i][0]+'   /   '+homes.toLocaleString('en-US')+' illustrative houses across the city';
 draw()
}
views.forEach(([name],i)=>{const el=document.createElement('button');el.textContent=name;el.onclick=()=>select(i);document.querySelector('nav').append(el)});
const cv=renderer.domElement;
cv.oncontextmenu=e=>e.preventDefault();
cv.onpointerdown=e=>cv.setPointerCapture(e.pointerId);
cv.onpointermove=e=>{
 if(!e.buttons)return;
 if(e.buttons===2){x-=(cos(a)*e.movementX+sin(a)*e.movementY)*r*.001;z+=(sin(a)*e.movementX-cos(a)*e.movementY)*r*.001}
 else{a-=e.movementX*.005;b=Math.max(.045,Math.min(1.55,b+e.movementY*.005))}
 draw()
};
cv.onwheel=e=>{r=Math.max(65,Math.min(9700,r*Math.exp(e.deltaY*.001)));draw()};
onkeydown=e=>{
 if(+e.key>=1&&+e.key<=7)select(+e.key-1);
 if(e.key.toLowerCase()==='h')document.querySelectorAll('header,footer').forEach(el=>el.hidden=!el.hidden)
};
onresize=()=>{cam.aspect=innerWidth/innerHeight;cam.updateProjectionMatrix();renderer.setSize(innerWidth,innerHeight);if(r)draw()};
onresize();select(0)

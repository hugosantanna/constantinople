'use strict';
/* Original city renderer. Offline datasets, terrain, view-dependent instancing and
   two sun-shadow cascades. Draw only when the viewer changes unless in flight. */
window.buildCity=async function(canvas,onprogress=()=>{}){
const T=THREE,S=CityShaders,payload=window.CITY_DATA;
if(!payload)throw new Error("The city data file was unavailable.");
const V=T.Vector3, uniforms={};
const scene=new T.Scene(),cam=new T.PerspectiveCamera(46,1,.6,16500);
const renderer=new T.WebGLRenderer({canvas,alpha:false,antialias:false,preserveDrawingBuffer:false,powerPreference:'high-performance'});
renderer.setClearColor(0xb3c4c4,1);
renderer.info.autoReset=false;
let quality=renderer.capabilities.maxTextureSize>=8192?1:0;
if(!renderer.capabilities.isWebGL2)throw new Error("WebGL 2 is required.");
const depthTex=(n,h=n)=>{const t=new T.DepthTexture(n,h,T.UnsignedIntType);t.minFilter=t.magFilter=T.NearestFilter;return t};
function target(w,h,samples=0,type=T.UnsignedByteType){
 const rt=new T.WebGLRenderTarget(w,h,{depthBuffer:true,depthTexture:depthTex(w,h),stencilBuffer:false,type,samples});
 return rt;
}
const halfFloat=renderer.extensions.has('EXT_color_buffer_float');
const W=target(1,1,0,halfFloat?T.HalfFloatType:T.UnsignedByteType);
const A=target(2048,2048),B=target(2048,2048);
const shadowCam=new T.OrthographicCamera(-1,1,1,-1,.1,15384.);
const depthOnly=new T.MeshDepthMaterial({depthPacking:T.BasicDepthPacking,side:T.DoubleSide});
depthOnly.colorWrite=false;
const loader=new T.TextureLoader();
function params(x){for(let key in x)uniforms[key]={value:x[key]}}
function val(name){return uniforms[name].value}
const v3=(x,y,z)=>new V(x,y,z);
function texture(s){
 const data='data:image/jpeg;base64,'+payload[s];
 delete payload[s];
 return loader.loadAsync(data).then(t=>{
   t.flipY=false;t.anisotropy=4;
   return t;
 });
}
async function unpack(base){
 if(!('DecompressionStream' in window))throw new Error('Please open this offline study in a recent browser with gzip support.');
 const s=atob(base),u8=new Uint8Array(s.length);
 for(let i=0;i<u8.length;i++)u8[i]=s.charCodeAt(i);
 return await new Response(new Blob([u8]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
}
onprogress("Reading the terrain");
const [earthClass,stoneClass,grainClass,registry,buffer,...grids]=await Promise.all([
 texture('ground'),texture('stone'),texture('grain'),unpack(payload.geometry),pageTransform(),...payload.grids.map(g=>unpack(g[4]))
]);
function pageTransform(){return unpack(payload.transforms)}
const db=JSON.parse(new TextDecoder().decode(registry));
params({lightDir:v3(-.4,.74,.53).normalize(),solar:v3(1.55,1.32,1.01),ambient:v3(.31,.38,.47),
 zenith:v3(.139,.352,.65),mist:v3(.77,.819,.822),strength:1.,haze:.00032,clockTime:3.,
 palette:stoneClass,grain:grainClass,earth:earthClass,repeats:payload.scale,
 shadowNear:A.depthTexture,shadowWide:B.depthTexture,shadowA:new T.Matrix4(),shadowB:new T.Matrix4(),
 shadowRadius:new T.Vector2(210,1300),depthStep:new T.Vector2(1/2048,1/2048),penumbra:1.3,
 image:W.texture,depth:W.depthTexture,pixel:new T.Vector2(),planes:new T.Vector2(cam.near,cam.far),
 exposure:.87,aoStrength:1.});
function shader(vs,fs,opts={}){
 return new T.ShaderMaterial({uniforms,vertexShader:S[vs],fragmentShader:S[fs],...opts})
}
const artwork=shader('objectVS','objectFS',{side:T.DoubleSide});
const terrainShader=shader('groundVS','groundFS');
const ocean=new T.Mesh(new T.PlaneGeometry(40000,40000).rotateX(-Math.PI*.5),shader('groundVS','waterFS'));
ocean.name='Water';ocean.frustumCulled=false;
const sky=new T.Mesh(new T.BoxGeometry(2,2,2),shader('skyVS','skyFS',{depthWrite:false,side:T.BackSide}));
sky.frustumCulled=false;sky.renderOrder=55;
scene.add(ocean,sky);
const post=new T.Scene(),orth=new T.OrthographicCamera(-1,1,1,-1,0,1);
post.add(new T.Mesh(new T.PlaneGeometry(2,2),shader('postVS','postFS',{depthTest:false,depthWrite:false})));
const dawn={
 'morning':[[.92,.55,.46],[1.63,1.30,.91],[.29,.365,.49],[.108,.265,.53],[.855,.844,.758],.00030,.888],
 'noon':[[.21,1.05,.64],[1.44,1.33,1.18],[.33,.40,.49],[.09,.291,.578],[.64,.78,.86],.00023,.85],
 'evening':[[-.947,.316,.22],[2.34,1.33,.61],[.29,.34,.46],[.125,.244,.46],[.971,.705,.472],.00037,.95],
 'twilight':[[-.96,.11,-.22],[.54,.237,.092],[.123,.164,.29],[.021,.064,.161],[.447,.29,.285],.00038,1.06]
};
let force=true;
function time(key){
 const data=dawn[key];if(!data)return;
 ['lightDir','solar','ambient','zenith','mist'].forEach((k,i)=>val(k).set(...data[i]));
 val('lightDir').normalize();
 uniforms.haze.value=data[5];uniforms.exposure.value=data[6];force=true;
}
time('morning');
onprogress('Setting out streets and gardens');
const gridInfo=grids.map((buf,k)=>{
 const [x,z,step,n]=payload.grids[k],u=new Int16Array(buf);
 for(let r=0;r<n*n;r+=n)for(let i=r+1;i<r+n;i++)u[i]+=u[i-1];
 return {x,z,step,n,u};
});
function height(x,z){
 for(let g of gridInfo){
    let u=(x-g.x)/g.step,v=(z-g.z)/g.step;
    if(u<0||v<0||u>=g.n-1||v>=g.n-1)continue;
    let i=Math.floor(u),j=Math.floor(v),a=u-i,b=v-j,k=j*g.n+i;
    const d=g.u;
    return (d[k]+(d[k+g.n+1]-d[k])*Math.min(a,b)+(d[k+1]-d[k])*Math.max(a-b,0)+(d[k+g.n]-d[k])*Math.max(b-a,0))/100;
 }
 return 0;
}
const groundTiles=[];
function land(q,j,i,size,k){
 let positions=[],normals=[],idx=[];
 const n=q.n;
 const d=q.u;
 let max=-999;
 for(let row=0;row<=size;row++){
    const z=q.z+(j+row)*q.step;
    for(let col=0;col<=size;col++){
        const x=q.x+(i+col)*q.step;
        const ix=(j+row)*n+i+col;
        let y=d[ix]*.01;
        max=Math.max(max,y);
        positions.push(x,y,z);
        let x1=(d[i+col===0?ix:ix-1]-d[i+col===n-1?ix:ix+1])*.01;
        let z1=(d[j+row===0?ix:ix-n]-d[j+row===n-1?ix:ix+n])*.01;
        let normal=v3(x1,q.step*2,z1).normalize();
        normals.push(normal.x,normal.y,normal.z);
        if(row<size&&col<size){
            let l=row*(size+1)+col;
            idx.push(l,l+size+1,l+size+2,l,l+size+2,l+1);
        }
    }
 }
 if(max<-.01)return;
 const geo=new T.BufferGeometry();
 geo.setAttribute('position',new T.Float32BufferAttribute(positions,3));
 geo.setAttribute('normal',new T.Float32BufferAttribute(normals,3));
 geo.setIndex(idx);
 geo.computeBoundingSphere();
 const m=new T.Mesh(geo,terrainShader);
 m.name=k?'Horizon':'Land';scene.add(m);groundTiles.push(m);
}
for(let k=0;k<2;k++){
 let q=gridInfo[k],size=k?32:64;
 for(let j=0;j<q.n-1;j+=size)for(let i=0;i<q.n-1;i+=size){
    const ax=q.x+i*q.step,az=q.z+j*q.step;
    const half=q.step*size*.5;
    // Distant terrain has a rectangular aperture at the edge of the inner heightfield.
    if(k&&ax+half>=-6144&&ax+half<2048&&az+half>=-4672&&az+half<3520)continue;
    land(q,j,i,size,k);
 }
}
delete window.CITY_DATA;
const items=[],src=new Float32Array(buffer),colors=new Uint32Array(buffer);
let offset=0;
const white=new T.Color();
const lut=new Float32Array(256);
for(let i=0;i<256;i++)lut[i]=Math.pow(i/255,2.2);
function instanceList(name,lod,count,start){
 const [xyz,normals,idx]=db.shapes[name];
 const geo=new T.BufferGeometry();
 geo.setAttribute('position',new T.Float32BufferAttribute(xyz,3));geo.setIndex(idx);
 geo.setAttribute('normal',new T.Float32BufferAttribute(normals,3));
 const mesh=new T.InstancedMesh(geo,artwork,count);
 const paint=new T.InstancedBufferAttribute(new Float32Array(count*4),4);
 geo.setAttribute('paint',paint);
 mesh.frustumCulled=false;
 mesh.name=name;
 scene.add(mesh);
 const sourceMat=new Float32Array(count*16),sourcePaint=new Float32Array(count*4);
 const blocks=[];
 let key=null,lo=0,mx,mz;
 function commit(i){if(i>lo)blocks.push([lo,i,mx*112+56,mz*112+56]);lo=i}
 for(let k=0;k<count;k++){
   const j=start+k*8;
   let x=src[j],y=src[j+1],z=src[j+2],w=src[j+3],h=src[j+4],d=src[j+5],rot=src[j+6],c=colors[j+7];
   const bx=Math.floor(x/112),bz=Math.floor(z/112);
   const id=bx+bz*65536;
   if(key!==id){commit(k);mx=bx;mz=bz;key=id}
   const ca=Math.cos(rot),sa=Math.sin(rot);
   sourceMat.set([ca*w,0,sa*w,0,0,h,0,0,-sa*d,0,ca*d,0,x,y,z,1],k*16);
   sourcePaint.set([lut[(c>>16)&255],lut[(c>>8)&255],lut[c&255],c>>>24],k*4);
 }
 commit(count);
 mesh.instanceMatrix.setUsage(T.DynamicDrawUsage);
 paint.setUsage(T.DynamicDrawUsage);
 items.push({mesh,paint,blocks,sourceMat,sourcePaint,lod,count});
}
for(let [name,lod,count] of db.groups){instanceList(name,lod,count,offset);offset+=count*8}
if(offset!==src.length)throw Error("Truncated city dataset");
const bounds=new V(),prior=new V(Infinity,Infinity,Infinity);
function cull(camera){
 const p=camera.position;
 const distances=[19000,1280,434,166,66];
 for(let item of items){
    let {mesh,paint,blocks,sourceMat,sourcePaint,lod,count}=item;
    const radius=(distances[lod]||44)*(quality==2?1.38:quality===0?.72:1.);
    const dst=mesh.instanceMatrix.array,dye=paint.array;
    let used=0;
    if(!lod){
       if(!item.loaded){dst.set(sourceMat);dye.set(sourcePaint);item.loaded=true}
       else continue;
       used=count;
    }else if(p.y<radius+140){
       for(const [lo,hi,x,z] of blocks){
           if((x-p.x)**2+(z-p.z)**2+Math.max(0,p.y-72)**2>(radius+81)**2)continue;
           dst.set(sourceMat.subarray(lo*16,hi*16),used*16);
           dye.set(sourcePaint.subarray(lo*4,hi*4),used*4);
           used+=hi-lo;
       }
    }
    mesh.visible=used>0;mesh.count=used;
    if(used){
        mesh.instanceMatrix.needsUpdate=true;paint.needsUpdate=true;
    }
 }
}
function resize(width,height){
 const dp=Math.min(quality==0?1:quality==2?2:1.5,devicePixelRatio||1);
 const ratio=Math.min(dp,(quality==2?3240:quality===1?2370:1470)/width);
 renderer.setPixelRatio(ratio);
 renderer.setSize(width,height,false);
 cam.aspect=width/height;cam.updateProjectionMatrix();
 W.setSize(canvas.width,canvas.height);
 val('pixel').set(1/canvas.width,1/canvas.height);
 force=true;
}
function setQuality(v){
 quality=v;
 const size=[1024,2048,4096][v];
 A.setSize(size,size);B.setSize(size,size);
 W.samples=v==0?0:Math.min(v==1?2:4,renderer.capabilities.maxSamples);
 val('depthStep').set(1/size,1/size);
 uniforms.penumbra.value=[.89,1.18,1.56][v];
 uniforms.aoStrength.value=[.6,.94,1.][v];
 resize(canvas.clientWidth||innerWidth,canvas.clientHeight||innerHeight);
}
function shadow(rt,matrix,center,span){
 const sc=shadowCam;
 sc.left=sc.bottom=-span;sc.top=sc.right=span;
 sc.position.copy(center).addScaledVector(val('lightDir'),7480.);
 sc.lookAt(center);sc.updateMatrixWorld();sc.updateProjectionMatrix();
 matrix.multiplyMatrices(sc.projectionMatrix,sc.matrixWorldInverse);
 renderer.setRenderTarget(rt);renderer.clear();
 renderer.render(scene,sc);
}
const lastTarget=new V(Infinity,Infinity,Infinity);
let prevDist=-1;
function draw(eye,focus,fov=46,clock=0){
 renderer.info.reset();
 const dist=eye.distanceTo(focus);
 cam.position.copy(eye);cam.lookAt(focus);cam.fov=fov;
 cam.near=Math.max(.21,Math.min(22,dist*.002));
 cam.updateProjectionMatrix();cam.updateMatrixWorld();
 val('planes').set(cam.near,cam.far);
 uniforms.clockTime.value=clock;
 const span=Math.min(2610,Math.max(58,dist*.75));
 const farSpan=Math.max(640,Math.min(5350,dist*2.86));
 const needCulling=force||prior.distanceTo(eye)>Math.max(18,dist*.15);
 if(needCulling){cull(cam);prior.copy(eye)}
 if(force||lastTarget.distanceTo(focus)>Math.max(5,.092*span)||Math.abs(prevDist-dist)>span*.16||needCulling){
    val('shadowRadius').set(span,farSpan);
    sky.visible=ocean.visible=false;
    scene.overrideMaterial=depthOnly;
    for(let tile of groundTiles)tile.visible=false;
    shadow(A,val('shadowA'),focus,span);
    shadow(B,val('shadowB'),focus,farSpan);
    for(let tile of groundTiles)tile.visible=true;
    scene.overrideMaterial=null;sky.visible=ocean.visible=true;
    lastTarget.copy(focus);prevDist=dist;force=false;
 }
 renderer.setRenderTarget(W);renderer.render(scene,cam);
 renderer.setRenderTarget(null);renderer.render(post,orth);
}
setQuality(quality);
onprogress("Lighting the city");
return {renderer,cam,scene,draw,height,resize,time,setQuality,items,uniforms,gridInfo};
};

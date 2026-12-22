// Spring Lane, direction B, measured drawings issue 2.
// Run with Node. Coordinates are in metres. Entry points are at the end of this file.
'use strict';
const fs=require('node:fs'), path=require('node:path');
const read=name=>fs.readFileSync(path.join(__dirname,name),'utf8');
const P=JSON.parse(read('Setout.json')),baseline=JSON.parse(read('Baseline.json'));
const GROUND_DATA=Array(65*59).fill(null);
for(let row of read('../Ground.csv').trim().split(/\r?\n/).slice(1)){let [x,y,z]=row.split(',').map(Number);GROUND_DATA[Math.round(y*2)*65+Math.round(x*2)]=z}
if(GROUND_DATA.some(h=>h===null||!Number.isFinite(h)))throw Error('Source ground grid incomplete');
const names=["","01-Woodland-Arrival","02-Villa-and-Byre","03-Sections-and-Fabric","04-Spring-and-Lanes","05-Gables-at-the-Spring","06-Cottage-Setout"];
const svgDir=path.resolve(__dirname,'..');
const write=(name,body)=>fs.writeFileSync(path.join(svgDir,name),body,'utf8');
const W=3200,H=2320;
const out=[];const ink='#223d36',dark='#223738',teal='#1c6a5e',pale='#faf7ed',rose='#ac4d31', brass='#c39746', oak='#ad7852',cream='#ede2c9',muted='#466864',brown='#5a3b28',rust='#8b442d',tile='#d68f65';
const add=s=>out.push(s);
const n=x=>Math.round(x*100)/100;
const l=(x,y,a,b,c=ink,s=2,d='')=>add(`<line x1="${n(x)}" y1="${n(y)}" x2="${n(a)}" y2="${n(b)}" stroke="${c}" stroke-width="${s}" ${d?'stroke-dasharray="'+d+'"':''}/>`);
const r=(x,y,w,h,f='none',c=ink,s=2)=>add(`<rect x="${n(x)}" y="${n(y)}" width="${n(w)}" height="${n(h)}" fill="${f}" stroke="${c}" stroke-width="${s}"/>`);
const p=(d,f='none',c=ink,s=2)=>add(`<path d="${d}" fill="${f}" stroke="${c}" stroke-width="${s}" stroke-linejoin="round" stroke-linecap="round"/>`);
const poly=(points,f,c=ink,s=2)=>p('M'+points.map(x=>x.map(n).join(' ')).join(' L')+' Z',f,c,s);
const txt=(x,y,v,t=24,c=ink,align='start',weight=400,font='Arial',attrs='')=>add(`<text x="${n(x)}" y="${n(y)}" fill="${c}" text-anchor="${align}" font-family="${font}" font-weight="${weight}" font-size="${t}" ${attrs}>${v}</text>`);
const o=(x,y,a,f='none',c=ink,s=2)=>add(`<circle cx="${n(x)}" cy="${n(y)}" r="${a}" fill="${f}" stroke="${c}" stroke-width="${s}"/>`);
const g=(x,y,id='',s=1)=>add(`<g ${id?'id="'+id+'"':''} transform="translate(${n(x)} ${n(y)}) scale(${s})">`);
const end=()=>add('</g>');
const upper=(x,y,v,t=19,c=teal)=>txt(x,y,v,t,c,'start',700,'Arial','letter-spacing="3"');
const dimh=(a,b,y,basis,v,color=teal)=>{for(let x of [a,b]){l(x,basis,x,y+Math.sign(y-basis)*10,color,1.35);l(x-8,y+8,x+8,y-8,color,2.4)} l(a,y,b,y,color,1.5);let q=12+v.length*12.3;r((a+b-q)/2,y-16,q,32,pale,'none');txt((a+b)/2,y+7,v,22,color,'middle',700)};
const dimv=(x,a,b,basis,v,color=teal)=>{for(let y of [a,b]){l(basis,y,x+Math.sign(x-basis)*10,y,color,1.35);l(x-8,y+8,x+8,y-8,color,2.4)}l(x,a,x,b,color,1.5);add(`<g transform="translate(${n(x)} ${n((a+b)/2)}) rotate(-90)">`);let q=12+v.length*12.3;r(-q/2,-16,q,32,pale,'none');txt(0,7,v,21,color,'middle',700);end()};
const heading=(x,y,k,title,suffix)=>{r(x,y-31,52,40,teal,'none');txt(x+26,y-1,k,22,pale,'middle',700);txt(x+75,y,title,36,ink,'start',400,'Georgia');txt(x+75,y+34,suffix,21,muted)};

const moss='#6d7941',fog='#e5ebd6',jade='#276754',wine='#9e432a',gold='#ca934b',taupe='#afa88c',water='#80aaa2',terra='#d38659',sky='#e3ece8',wash='#f1e3c8',vine='#506937';
const lb=(x,y,v,w=22,f=ink,a='middle',j=700)=>txt(x,y,v,w,f,a,j);
const serif=(x,y,v,w=34,c=ink,a='start')=>txt(x,y,v,w,c,a,400,'Georgia');
const letter=(x,y,v,t=20,c=teal)=>txt(x,y,v,t,c,'start',700,'Arial','letter-spacing="3"');
const route=(d,c=jade,s=3,dash='')=>add(`<path d="${d}" fill="none" stroke="${c}" stroke-width="${s}" stroke-linejoin="round" stroke-linecap="round" stroke-dasharray="${dash}"/>`);
const note=(x,y,h,b)=>{serif(x,y,h,32,ink);b.forEach((q,i)=>txt(x,y+39+i*31,q,23,muted))};
const panel=(x,y,k,t,s='')=>{r(x,y-30,55,40,teal,'none');lb(x+27.5,y-1,k,23,pale);serif(x+72,y,t,36);if(s)txt(x+73,y+36,s,22,muted)};
const badge=(x,y,k,bg=teal,diam=34)=>{o(x,y,diam*.5,bg,pale,2.4);lb(x,y+diam*.182,k,diam*.54,pale)};
const swatch=(x,y,c)=>r(x,y-18,31,22,c,ink,1.2);
const tag=(x,y,v,sz=21,col=teal)=>{let w=v.length*sz*.56+22;r(x-w/2,y-sz*.91,w,sz*1.32,pale,'none');lb(x,y,v,sz,col)};
const arrow=(x,y,ang,col=teal,size=15)=>{add(`<g transform="translate(${n(x)} ${n(y)}) rotate(${ang})">`);poly([[0,0],[-size,-size*.45],[-size*.75,0],[-size,size*.45]],col,col,1.6);end()};
const dashrect=(x,y,w,h,s=1.7,col=teal,d='9 7')=>add(`<rect x="${n(x)}" y="${n(y)}" width="${n(w)}" height="${n(h)}" stroke="${col}" stroke-width="${s}" stroke-dasharray="${d}" fill="none"/>`);
const ellipse=(cx,cy,rx,ry,fill,stroke='none',s=1)=>add(`<ellipse cx="${n(cx)}" cy="${n(cy)}" rx="${n(rx)}" ry="${n(ry)}" fill="${fill}" stroke="${stroke}" stroke-width="${s}"/>`);
const ruler=(x,y,u,count,title)=>{letter(x,y,title,18,teal);for(let i=0;i<count;i++)r(x+i*u,y+22,u,13,i%2?cream:ink,ink,1.4);for(let i=0;i<=count;i++)lb(x+i*u,y+62,i,19,ink)};
const floor=(x,y,t,c=teal)=>{poly([[x,y],[x+8,y-13],[x+16,y]],c,c,1.1);l(x-10,y,x+100,y,c,1.3);lb(x+21,y-8,t,20,c,'start',700)};
const newpage=(idx,title,subtitle,unit,bars=5,scaleTitle="METRES")=>{
add(`<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" role="img" aria-labelledby="title description"><title id="title">Spring lane • ${title}</title><desc id="description">${subtitle}</desc>
${loadDefs}
`);r(0,0,W,H,pale,'none');r(29,29,W-58,H-58,'none','#cac2a8',1.8);r(66,59,8,100,teal,'none');
letter(104,85,'CONSTANTINOPLE    /    c. 1150      •      ABOVE GALATA     /     SPRING LANE',20,teal);
serif(101,159,title,66);ruler(2070,82,unit,bars,scaleTitle);letter(2716,87,'MEASURED STUDY    /    B',18,wine);serif(2716,151,'0'+idx+'   /   06',43,ink);lb(3098,147,'v2',24,wine,'end');
l(66,194,3133,194,teal,3);l(66,2214,3133,2214,teal,2.4);txt(73,2265,subtitle,23,muted);txt(3128,2265,'LOCAL Z  0.00    /    57.47 m ABOVE MODEL SEA',19,teal,'end',700,'Arial','letter-spacing="2"');
};
const finish=()=>{add('</svg>');return out.join('\n')};
const loadDefs=`<defs>
<pattern id="ashlar" width="131" height="52" patternUnits="userSpaceOnUse"><rect width="131" height="52" fill="#eee4ce"/><path d="M0 0H131 M0 26H131 M51 0V26 M109 0V26 M20 26V52 M84 26V52" fill="none" stroke="#af9d7e" stroke-width="1.5"/></pattern>
<pattern id="brick" width="68" height="12" patternUnits="userSpaceOnUse"><rect width="68" height="12" fill="#c97c60"/><path d="M0 0H68 M0 6H68 M20 0V6 M54 0V6 M3 6V12 M37 6V12" fill="none" stroke="#f4d7b2" stroke-width="1.4"/></pattern>
<pattern id="grain" width="28" height="138" patternUnits="userSpaceOnUse"><rect width="28" height="138" fill="#b77b4e"/><path d="M4 0C7 30 3 38 5 62S7 100 4 138 M9 0C15 32 7 62 9 73S11 93 9 138 M19 3C12 30 20 53 18 79S14 116 17 136 M23 0C20 68 26 99 23 138" fill="none" stroke="#895833" stroke-width="1.4"/></pattern>
<pattern id="cut" width="16" height="16" patternUnits="userSpaceOnUse"><rect width="16" height="16" fill="#c9c6ae"/><path d="M0 16L16 0 M-4 4L4 -4 M12 20L20 12" stroke="#57665b" stroke-width="1.7"/></pattern>
<pattern id="thatch" width="75" height="83" patternUnits="userSpaceOnUse"><rect width="75" height="83" fill="#efdfbd"/><path d="M7 8l9 5M39 10l-10 8M62 19l-9 -2M5 48l6 -16M23 31l8 7M63 63l11 -2M37 61l-5 11M50 54l12 -7M16 73l-10 -1" stroke="#cda466" stroke-width="1.8"/></pattern>
<pattern id="tile" width="32" height="16" patternUnits="userSpaceOnUse"><rect width="32" height="16" fill="#d98d66"/><path d="M0 0V16 M6 0V16 M0 15Q3 9 6 15L32 15" fill="none" stroke="#914a34" stroke-width="1.7"/><path d="M3 0V12" stroke="#f2b18b" stroke-width="2.5"/></pattern>
<pattern id="paving" width="144" height="78" patternUnits="userSpaceOnUse"><path d="M0 0H144 M0 39H144 M0 0V39 M70 0V39 M38 39V78 M108 39V78" fill="none" stroke="#ccd7c9" stroke-width="1.4"/></pattern>

<pattern id="rubble" width="132" height="76" patternUnits="userSpaceOnUse"><rect width="132" height="76" fill="#e2cfae"/><path d="M0 2H34L39 0H92L96 3H132V26H113L109 30H67L65 26H17L13 23H0ZM0 52H45L50 48H83L86 52H132M39 1L40 7L36 26M93 2L90 9V30M16 24V52M67 29L65 49M111 28L109 52M88 53L84 60L88 76M47 51L45 76" fill="none" stroke="#a68d6c" stroke-width="1.8"/><path d="M40 7H86L84 24H43Z M18 29H60L57 45L21 49Z" fill="#edddbf"/></pattern>
<pattern id="lime" width="140" height="111" patternUnits="userSpaceOnUse"><rect width="140" height="111" fill="#f4e8cd"/><path d="M12 19L16 15H28L30 20L22 22ZM96 78L109 75L119 84H109ZM43 58L56 61L48 64Z" fill="#e6d6b6"/></pattern>
<pattern id="soil" width="155" height="96" patternUnits="userSpaceOnUse"><rect width="155" height="96" fill="#ead8b3"/><path d="M4 19l13 -1m44 -6l5 1M33 45l20 2M100 59l8 -2M129 28l16 -1M84 78l12 -1M20 76l2 0" fill="none" stroke="#d2b48c" stroke-width="1.5"/></pattern>
<pattern id="field" width="100" height="83" patternUnits="userSpaceOnUse"><rect width="100" height="83" fill="#e6e8cb"/><path d="M2 4l3 7l2 -5M20 48l7 -6M80 49l-3 -5l8 4M56 70l3 -7M52 12l5 7" fill="none" stroke="#c5c899" stroke-width="1.6"/></pattern>
<pattern id="garden" width="41" height="37" patternUnits="userSpaceOnUse"><rect width="41" height="37" fill="#cda779"/><path d="M2 0V37M37 0V37" stroke="#9b784a" stroke-width="2"/><path d="M18 18Q-4 3 12 3Q21 5 20 14Q27 -3 33 7Q36 16 23 18Q40 29 27 31Q20 32 20 24Q10 36 8 25Q8 20 18 18Z" fill="#78864e" stroke="#53643c" stroke-width="1.5"/></pattern>
<pattern id="roof" width="25" height="14" patternUnits="userSpaceOnUse"><rect width="25" height="14" fill="#cb7e56"/><path d="M1 0V10Q4 5 7 10V0M6 11H25" fill="none" stroke="#914b32" stroke-width="1.3"/><path d="M4 0V7" stroke="#efac79" stroke-width="2"/></pattern>
<pattern id="battens" width="45" height="17" patternUnits="userSpaceOnUse"><rect width="45" height="17" fill="#ad7c56"/><path d="M0 3H45M23 2V17" stroke="#744527" stroke-width="1.4"/></pattern>
<pattern id="boards" width="77" height="16" patternUnits="userSpaceOnUse"><rect width="77" height="16" fill="#e6d4ae"/><path d="M0 0H77 M27 0V16" stroke="#b9a47f" stroke-width="1.2"/></pattern>
</defs>`;
const GROUND=GROUND_DATA;
const at=(x,y)=>{x=Math.min(63.99999,Math.max(0,x*2));y=Math.min(57.99999,Math.max(0,y*2));let u=Math.floor(x),v=Math.floor(y),i=v*65+u,a=x-u,b=y-v;return (1-b)*(GROUND[i]*(1-a)+GROUND[i+1]*a)+b*(GROUND[i+65]*(1-a)+GROUND[i+66]*a)};
const val=z=>(z<0?'−':'+')+Math.abs(z).toFixed(2);
const tree=(x,y,diam,seed=0,fade=1)=>{g(x,y,'',diam/160);add(`<g opacity="${fade}">`);ellipse(9,15,78,72,'#3e55301e');for(let j=0;j<13;j++){let t=2*Math.PI*j/13+seed,x1=48*Math.cos(t),y1=49*Math.sin(t),a=27+10*Math.sin(t*3+.1);o(x1,y1,a,j%3==1?'#b7b969':j%3?'#a0a868':'#c9c47e','#6a754a',1.7)}o(0,0,53,'#a4ae61','none');for(let j=0;j<8;j++){let t=2*Math.PI*j/8+seed,x1=51*Math.cos(t),y1=49*Math.sin(t);p(`M0 0Q${n(x1*.7)} ${n(y1*.46)} ${n(x1)} ${n(y1)}`,'none','#6c713a',2.7);o(.53*x1,.56*y1,21,'#c0c47888','none');}o(0,0,8,'#645938',cream,2);end();end()};
const shadow=(x,y,w,h)=>poly([[x,y],[x+w,y],[x+w+24,y+25],[x+w+24,y+h+25],[x+25,y+h+25],[x,y+h]],'#54422b29','none');
const hipPlan=(x,y,w,h)=>{let t=Math.min(w,h)*.5;shadow(x,y,w,h);r(x,y,w,h,'url(#roof)',brown,2.4);
for(let i of [0,1]){let u=x+i*w,a=x+i*w+(i?-1:1)*t,v=y+i*h,b=y+i*h+(i?-1:1)*t;poly([[u,y],[u,y+h],[a,y+h-t],[a,y+t]],i?'#8a45343f':'#ffd69455',rust,2);
for(let j=9;j<t;j+=11)l(u+j*(i?-1:1),y+j,u+j*(i?-1:1),y+h-j,'#8f4a3880',1.4)}
l(x+t,y+t,x+w-t,y+h-t,rust,5)};
const fig=(x,y,s=1)=>{g(x,y,'',s);for(let i=0;i<5;i++){let a=Math.PI*2*i/5+.12;add(`<g transform="rotate(${n(a*57.296)})">`);p('M0 0Q-28 -27 1 -45Q24 -31 0 0Z','#7c8a43','#485932',1.6);l(0,-6,0,-35,'#d1be73',2);end()}end()};
const entry=[[16,0],[15,9],[14.5,16],[13.5,24],[15,29]];
const key=(x,y,k,h,s)=>{badge(x,y-8,k,teal,37);lb(x+36,y,h,25,ink,'start');txt(x+36,y+32,s,22,muted)};

const round6=n=>Math.round(n*1e6)/1e6;
const point6=pt=>pt.map(round6);
const round4=n=>Math.round(n*1e4)/1e4;
const point4=pt=>pt.map(round4);
const rectCorner=([x,y,u,v])=>[[x,y],[u,y],[u,v],[x,v]];
const pplus=([x,y],[u,v])=>[x+u,y+v],pminus=([x,y],[u,v])=>[x-u,y-v],pmul=([a,b],k)=>[a*k,b*k];
const pdot=([x,y],[u,v])=>x*u+y*v,pcross=([x,y],[u,v])=>x*v-y*u;
const rotDeg=([x,y],degrees)=>{let t=degrees*Math.PI/180;return [x*Math.cos(t)-y*Math.sin(t),x*Math.sin(t)+y*Math.cos(t)]};
const headingXY=deg=>rotDeg([1,0],deg);
const pdist=(a,b)=>Math.hypot(...pminus(a,b));
const edgeDist=(p,a,b)=>{let ab=pminus(b,a),s=pdot(pminus(p,a),ab)/(pdot(ab,ab)||1);return pdist(p,pplus(a,pmul(ab,Math.max(0,Math.min(1,s)))))};
const ring=pl=>[...pl,pl[0]],segments=pl=>pl.slice(1).map((b,i)=>[pl[i],b]);
const insidePoly=(p,poly)=>{let t=segments(ring(poly)).map(([a,b])=>pcross(pminus(b,a),pminus(p,a)));return t.every(v=>v>=0)||t.every(v=>v<=0)};
const signedDistance=(p,poly)=>Math.min(...segments(ring(poly)).map(e=>edgeDist(p,...e)))*(insidePoly(p,poly)?-1:1);
const intersects=(a,b,c,d)=>{let ab=pminus(b,a),cd=pminus(d,c);return pcross(ab,pminus(c,a))*pcross(ab,pminus(d,a))<0&&pcross(cd,pminus(a,c))*pcross(cd,pminus(b,c))<0};
const lineDistance=(p,q)=>{if(segments(p).some(e=>segments(q).some(f=>intersects(...e,...f)))) return 0;
return Math.min(...p.map(a=>Math.min(...segments(q).map(b=>edgeDist(a,...b)))), ...q.map(a=>Math.min(...segments(p).map(b=>edgeDist(a,...b)))))};
const polyDistance=(p,q)=>Math.min(lineDistance(ring(p),ring(q)),...p.map(a=>signedDistance(a,q)),...q.map(a=>signedDistance(a,p)));
const sampleLine=(route,step=.02)=>{let out=[route[0]];for(let [a,b] of segments(route)){let m=Math.ceil(pdist(a,b)/step);for(let i=1;i<=m;i++)out.push(pplus(a,pmul(pminus(b,a),i/m)))}return out};
const xybound=poly=>{let u=poly.map(p=>p[0]),v=poly.map(p=>p[1]);return [Math.min(...u),Math.min(...v),Math.max(...u),Math.max(...v)]};
const makeCottages=(setout,base)=>setout.map(([cx,cy,yaw,z],j)=>{
const key='C'+(j+1),old=base.features[key],oldBox=old.xyxy,[length,width]=old.size,L=length/2,B=width/2,v1pivot=[oldBox[0]+L,oldBox[1]+B],centre=[cx,cy],dir=headingXY(yaw),local=(u,v)=>pplus(centre,rotDeg([u,v],yaw)),xf=pt=>local(...pminus(pt,v1pivot)),wall=rectCorner([-L,-B,L,B]).map(p=>local(...p)),roof=rectCorner([-L-.36,-B-.36,L+.36,B+.36]).map(p=>local(...p)),shade=rectCorner([L,-.83,L+.86,.83]).map(p=>local(...p)),dripAllowance=rectCorner([-L-.44,-B-.44,L+.44,B+.44]).map(p=>local(...p)),door=local(L,0),ridge=[local(-L-.36,0),local(L+.36,0)];
return {key,oldBox,v1pivot,length,width,L,B,centre,yaw,z,oldZ:old.base_Z,dir,local,xf,wall,roof,shade,dripAllowance,door,ridge,peak:base.cottages.ridge_above_floor[j]}});
// All numbers are metres. XY is the farm plan, with positive Y heading uphill.
// Generate the sites, door links and set-out checks before drawing each sheet.
const rr=round4,CC=makeCottages(P.placements,baseline);
const oldSetout=CC.map(c=>[...c.v1pivot,0,c.oldZ]),OLD=makeCottages(oldSetout,baseline);
const totalLength=pts=>segments(pts).reduce((a,[p,q])=>a+pdist(p,q),0);
const checked=(label,cond)=>{if(!cond)throw Error('Check failed: '+label)};
const oldCorners=baseline.features;
const plane=baseline.planting.plane_tree_XY, basin=rectCorner(oldCorners.trough.xyxy),wallMask=rectCorner(P.work_xyxy);
const addZ=p=>[...point6(p),rr(at(...p))];
const bearing=(O,p)=>Math.atan2(p[0]-O[0],p[1]-O[1])*180/Math.PI;
const pitch=(O,p,z)=>Math.atan2(z-O[2],pdist(O,p))*180/Math.PI;
const nearDist=(point,line)=>Math.min(...segments(line).map(e=>edgeDist(point,...e)));
const polyLineDist=(poly,line)=>Math.min(lineDistance(ring(poly),line),...line.map(p=>signedDistance(p,poly)));
const inkAngle=t=>(t>0?'+':t<0?'−':'')+Math.abs(t)+'°';
const minMax=q=>[Math.min(...q),Math.max(...q)];
const f2=q=>q.toFixed(2);
const sampleRing=(c)=>sampleLine(ring(c.wall),.01);
const views={...P.cams,foot:[...P.person_XY,rr(at(...P.person_XY)+1.62)]};
const geomView=(O,set)=>{
  const toTarget=(pt,Z)=>{
    let shots=[];
    for(let c of set){
      let eyeVector=pminus(O,c.centre),u=rotDeg(eyeVector,-c.yaw),v=rotDeg(pminus(pt,c.centre),-c.yaw);
      let du=v[0]-u[0],dv=v[1]-u[1];
      const cuts=[0,1];if(Math.abs(du)>1e-8)for(let x of [-c.L-.36,c.L+.36])cuts.push((x-u[0])/du);
      if(Math.abs(dv)>1e-8)for(let y of [-c.B-.36,0,c.B+.36])cuts.push((y-u[1])/dv);
      let margins=[];
      for(let t of cuts){
        if(t<0||t>1+1e-8)continue;let a=u[0]+t*du,b=u[1]+t*dv;if(Math.abs(a)>c.L+.360001||Math.abs(b)>c.B+.360001)continue;
        let traced=O[2]+t*(Z-O[2]),height=c.z+c.peak-Math.abs(b)*(c.peak-2.74)/(c.B+.36);
        margins.push(traced-height);
      }
      if(margins.length)shots.push({building:c.key,clear_above_roof:rr(Math.min(...margins))})
    }
    let trunk=rr(edgeDist(plane,O,pt)-.625);
    return {bearing_deg:rr(bearing(O,pt)),elevation_deg:rr(pitch(O,pt,Z)),plane_trunk_margin:trunk,intervening_roofs:shots}
  };
  return {eye_XYZ:O,threshold_gable_peaks:set.map((c,i)=>{let key=c.key,e=c.ridge[1],Z=c.z+c.peak;
    const clip=geomViewPeak(O,set.slice(0,i),e,Z);
    return {key,...clip,roof_angular_span_deg:point4(minMax(c.roof.map(p=>bearing(O,p))))}}),
    spring:toTarget([9.8,8.55],.78),arch:toTarget([21.45,18.5],2.66),centre_post:toTarget([29,18.5],2.91)};
  function geomViewPeak(O,prior,e,Z){
    let r=toTarget(e,Z);r.intervening_roofs=r.intervening_roofs.filter(a=>prior.some(c=>c.key===a.building));return r}
};
const riseSeries=pts=>{let samples=pts.map(addZ);return {source_XYZ:samples,run:rr(totalLength(pts)),drop:rr(samples[0][2]-samples.at(-1)[2]),
leg_falls_percent:segments(samples).map(([a,b])=>rr((a[2]-b[2])*100/pdist(a,b)))}};
function buildSchedule(){
const D=JSON.parse(JSON.stringify(baseline)),cs=D.circulation;D.title='Spring lane and hillside villa | Direction B | Drawing review v2';
D.status='Proposed game dimensions. The two saddle origins come from the shared woodland inspection. Coordinates describe a conjectural settlement.';
D.basis.conventions.cottages='The source box belongs to the issue 1 builder. Use each transformed polygon for the site and opening_world_XY for final openings. The opening index is preserved.';
D.basis.conventions.corner_order='A, B, C, D follow the original south-west, south-east, north-east, north-west in each house frame before rotation. B and C bound the door gable.';
D.terrain.source_corners_order=['lower left','lower right','upper right','upper left'];D.terrain.corner_note='A B C D in cottage source frames, transformed in that order. For fixed rectangles use site axes.';
D.cottages.gable_ridge_direction='See ridge_endpoints_XYZ for each rotated roof.';
D.cottages.inward_doors_face='Local +X before rotation. Use world_normal_XY for each outward face normal.';
D.cottages.landings='Inward doors have a 0.98 clear width. The firm approach is 1.20 wide and flush at the doorway. Short links fall from the sill at constant grade along the indicated centreline.';
D.cottages.set_out={
  direction:'Positive yaw is counterclockwise on the plan seen from above. Angles are in degrees from +X toward +Y.',
  pivot:'Centre of the original wall rectangle at the issue 1 floor. No scaling. Use a single rigid transform on each complete house.',
  mapping:'p2 = pivot_v2_XYZ + Rz(yaw) * (p1 - pivot_v1_XYZ). The translation delta moves the old pivot prior to turning about the new pivot. The separate affine offset applies only when multiplying original absolute XY by R about the plot origin.',
  generator:'Keep source_xyxy and source_base_Z for an unturned rebuild. Generate the original local entrances, shutters, hinges and pivoted leaves first, then rotate all contents and collision shapes together once. Keep the index order. Test final openings along the turned normals.',
  clamping:'Preserve the 0.36 nominal overhang on every cottage. Keep individual irregular tile tips within the local 0.44 envelope. Never flatten a rotated roof against a world axis. At the byre keep the final drip at or inside X 32.',
  foundation:'Keep the existing 0.52 wall depth below each floor. Check the stone face against the final mesh and follow local grade at all edges.',
  clearance:'C1 shade can overlap the foot lane. Keep its underside including braces at least 2.20 above finished ground. Raise the two low side stays on this assembly to start at floor +2.25. Keep the central clear approach 1.20 wide.',
  drainage:'The two long eaves shed towards local plus and minus Y. Catch runoff in shallow stone runs. Preserve the western soil outlet and keep the saddle route untouched.'
};
D.planting.secondary_trees_XY[3]=P.fruit;
D.planting.woodland='Do not move exterior woodland. Keep the plane trunk. Only lift or prune branches on the cottage side where necessary for at least 0.35 above roof tiles, 3.60 above mounted routes and 2.20 over footpaths.';
D.planting.interior_orchard='Move only the fourth small interior fruit tree from (2,15.6) to the low wedge and train its crown to radius 0.90 below the eaves.';
D.planting.pockets={lower_herbs_XY:P.shoreline,upper_herbs_XY:P.wedge,open_work_area_xyxy:P.work_xyxy,clear_use:'Leave 2.10 by 2.00 free for work in front of C2, shared with its threshold path. No parked props. The leaf beds are soft planting below 0.45 tall.'};
D.foreground={v1_cottage_and_spring_props:'Replace old cottage exterior and basin dressing coordinates. Keep the rose attached to the turned C1 corner and refit its roots to grade. Knees and jugs must stay off the path.',
bench_axis_XY:[P.seat,P.secondSeat],bench_depth_max:.36,bench_sundries:'Place the bowl on C1 bench. Allow no loose stool outside the wall at the water pinch.',
pot_positions_XY:P.amphora,pot_types:['C1 tall jar','C1 basket','C2 jar','C2 jug','C3 jar','C3 basket'],basin_accessories_XY:P.basinPots,
basin_order:['amphora','jug','basket','bucket'],maximum_radius:.19,footing:'Place each base at its own final ground sample after grading.'};
D.water_management={method:'Shallow stone-lined runs, 0.12 clear width and 0.03 below the adjacent grade. Use flush covers at loose objects. Outlet to planted soil inside the site. Maintain the listed positive falls after fitting the baked mesh.',
order:['C1 north drip','C2 southwest drip','C2 northeast drip and C3 lower boundary'],channels:P.channels.map(riseSeries)};
cs.foot_lane={width:1.60,clear_headroom:2.20,centre_XY:P.walk,trough_spur_XY:P.spur,trough_spur_width:1.0,source_profile:riseSeries(P.walk),edge_exit_XY:P.walk.at(-1),edge_rule:'Clip at Y = 29. Continue in the existing direction beyond the drawing only as defined by the woodland. Preserve all four terrain boundaries. Keep the village surface flush with the original ground at the forest seam.'};
D.spring.profile_XZ=[[4.65,.21],[6.0626,.21],[6.35,.17],[7.16,.129],[8.10,.12],...D.spring.profile_XZ.filter(tuple=>tuple[0]>8.1)];
D.sightlines.inspection_cameras=Object.fromEntries(Object.entries(views).map(([name,O])=>[name,geomView(O,CC)]));
D.sightlines.limits='Bearings relative to +Y. The line study uses plane trunk radius 0.625 and nominal tile surfaces. Branches, woodland foreground, fittings, individual tile bleed and moving characters require inspection later.';
D.sightlines.walking_view={from_XYZ:views.foot,eye_above_ground:1.62,yaw_from_positive_Y_toward_positive_X_deg:P.look_degrees_from_Y,horizontal_FOV_deg:P.fov};
D.circulation.threshold_links={};
const profile=[];
for(let [i,c] of CC.entries()){
  let R=c.yaw*Math.PI/180,ct=Math.cos(R),sn=Math.sin(R),dt=pminus(c.centre,c.v1pivot),shift=pminus(c.centre,rotDeg(c.v1pivot,c.yaw));
  let route=[c.door,...P.approaches[i],P.walk[P.junctions[i]]],L=totalLength(route),localZ=at(...route.at(-1)),slope=(c.z-localZ)/L;
  let points=route.map((p,j)=>[...point6(p),rr(c.z-slope*totalLength(route.slice(0,j+1)))]);
  cs.threshold_links[c.key]={finished_XYZ:points,source_XYZ:route.map(addZ),clear_width:1.20,run:rr(L),rise_to_sill:rr(c.z-localZ),percent:rr(slope*100),rule:'Meet the sill flush. Ease the end into the foot lane. Keep the fall continuous and feather laterally to the original grade outside the walking width.'};
  const rim=sampleRing(c),natural=rim.map(pt=>at(...pt)),low=Math.min(...natural),high=Math.max(...natural),margins=c.dripAllowance.map(([x,y])=>Math.min(x,y,32-x,29-y));
  const nearRoad=polyLineDist(c.wall,P.walk)-.8;
  let fp={source_xyxy:c.oldBox,source_base_Z:c.oldZ,size:[c.length,c.width],base_Z:c.z,centre_XY:c.centre,yaw_deg:c.yaw,world_normal_XY:point6(c.dir),door_XYZ:[...point6(c.door),c.z],pivot_v1_XYZ:point6([...c.v1pivot,c.oldZ]),pivot_v2_XYZ:[...c.centre,c.z],
  pivot_translation_XYZ:point6([...dt,c.z-c.oldZ]),rotation_XY:[[ct,-sn],[sn,ct]].map(row=>row.map(e=>+e.toFixed(10))),affine_offset_XY:point6(shift),
  wall_polygon_XY:c.wall.map(point6),wall_envelope_xyxy:point6(xybound(c.wall)),roof_polygon_XY:c.roof.map(point6),shade_polygon_XY:c.shade.map(point6),ridge_endpoints_XYZ:c.ridge.map(p=>[...point6(p),rr(c.z+c.peak)]),drip_Z:rr(c.z+2.74),roof_allowance_polygon_XY:c.dripAllowance.map(point6),min_edge_spare_after_allowance:rr(Math.min(...margins)),
  source_corners_Z:c.wall.map(pt=>rr(at(...pt))),floor_above_source_corners:c.wall.map(pt=>rr(c.z-at(...pt))),vertical_section:{source_wall_range_Z:point4([low,high]),footing_Z:rr(c.z-.52),minimum_embed_with_mesh_allowance:rr(low-c.z+.52-.044),min_floor_clearance_with_mesh_allowance:rr(c.z-high-.044)},site_margins:{to_foot_lane_wall:rr(nearRoad),to_foot_lane_drip:rr(polyLineDist(c.roof,P.walk)-.8),to_plane_trunk:rr(signedDistance(plane,c.wall)-.625),to_basin:rr(polyDistance(basin,c.wall))}};
  D.features[c.key]=fp;
  for(let o of D.openings.filter(o=>o.building===c.key)){
    o.source_XY=o.XY;o.source_face=o.face;o.XY=point6(c.xf(o.source_XY));o.opening_world_XY=o.XY;o.world_normal_XY=fp.world_normal_XY;o.face='E in source frame';o.yaw_deg=c.yaw;
    o.sill_Z=rr(c.z+o.sill);o.head_Z=rr(c.z+o.sill+o.height)
  }
  checked(c.key+' physical fit',fp.vertical_section.minimum_embed_with_mesh_allowance>=.15&&fp.vertical_section.min_floor_clearance_with_mesh_allowance>0&&fp.min_edge_spare_after_allowance>.05&&nearRoad>.1);
  checked(c.key+' sill grade',slope>0&&slope<.10);
  profile.push(fp)
}

const otherLinks={
  exterior_stair:[[16.55,12.1,rr(at(16.55,12.1))],[19,12.20,-.09],[19,15.20,.26],[19,16.40,.26]],
  gallery_door:[[19,21.50,3.32],[19,22.51,3.32],[20,22.51,3.32]],
  cool_store:[[15.75,23.68,0],[18,23.68,.26]],
  store_arch:[[27.85,17.45,.155],[27,17.45,.155],[27,17.45,.26],[25.40,17.45,.26],[21.45,17.45,.26],[21.45,18.50,.26]],
  service_door:[[25.40,17.45,.26],[25.40,18.50,.26]],
  horse_mouth:[[27.8935,15.5,-.04],[27.8283,18.5,.26],[27.80,19.80,.26]],
  hay_mouth:[[30.10,15.5,-.04],[30.10,18.5,.26],[30.10,19.80,.26]]
};
cs.retained_threshold_axes_XYZ=otherLinks;
cs.terrace_crossing={pedestrian_width:.92,at_XY:[27,17.45],ramp_Z:.155,terrace_Z:.26,rise:.105,vine_post_clearance:.08,bench_clearance:.19};
cs.threshold_note='For the two south doors, turn left from the byre ramp onto the terrace at Y 17.45. Keep the 0.92 m pedestrian route clear of goods. The narrow return beside the stair is not a passage. Use the 18 existing stair rises to connect the exterior stair to the gallery. Byre entrances are for a walking groom and a led horse.';
D.drawing_checks.foot_lane_edge_to_closest_objects=[...profile.map((fp,j)=>[fp.site_margins.to_foot_lane_wall,CC[j].key]),[rr(polyLineDist(basin,P.walk)-.80),'trough'],[rr(nearDist(plane,P.walk)-.625-.8),'plane trunk'],[rr(nearDist([10.1,27.3],P.walk)-.15-.80),'orchard trunk']].sort((a,b)=>a[0]-b[0]);
const pairs=[[0,1],[1,2]],gaps=pairs.map(([i,j])=>({houses:[CC[i].key,CC[j].key],clear_wall:rr(polyDistance(CC[i].wall,CC[j].wall)),drip_gap:rr(polyDistance(CC[i].roof,CC[j].roof)),worst_tile_gap:rr(polyDistance(CC[i].dripAllowance,CC[j].dripAllowance))}));
D.drawing_checks.revision_2={
  cottage_gaps:gaps,work_area_m2:rr((P.work_xyxy[2]-P.work_xyxy[0])*(P.work_xyxy[3]-P.work_xyxy[1])),work_area_to_foot_lane:rr(polyLineDist(wallMask,P.walk)-.80),
  work_area_to_walls:CC.map(c=>rr(polyDistance(c.wall,wallMask))),turn_to_new_cottages:CC.map(c=>rr(signedDistance(cs.turn.centre_XY,c.wall)-4.5)),
  trunk_to_rim:rr(signedDistance(plane,basin)-.625),foot_lane_at_Y8_6_X:7.16,
  lower_drip_above_foot_lane_minimum:rr(2.74-.24+profile[0].vertical_section.min_floor_clearance_with_mesh_allowance),
  smallest_prop_margin_to_lane:rr(Math.min(...[...P.basinPots,...P.amphora].map(q=>nearDist(q,P.walk)-.8-.19),...[P.seat,P.secondSeat].map(ab=>lineDistance(ab,P.walk)-.8-.18))),
  smallest_prop_margin_to_spur:rr(Math.min(...P.basinPots.map(q=>nearDist(q,P.spur)-.5-.19))),
  smallest_pot_to_wall_margin:rr(Math.min(...P.amphora.map(q=>Math.min(...CC.map(c=>signedDistance(q,c.wall)))-.19))),
  smallest_bed_margin_to_lane:rr(Math.min(...[P.shoreline,P.wedge].map(q=>polyLineDist(q,P.walk)-.80))),
  smallest_channel_margin_to_lane:rr(Math.min(...P.channels.map(q=>lineDistance(P.walk,q)-.8-.06)))
};
const QA=D.drawing_checks.revision_2;
checked('32 openings',D.openings.length===32);
checked('no building in lane',D.drawing_checks.foot_lane_edge_to_closest_objects[0][0]>.1);
checked('two free eave gaps',gaps.every(t=>t.worst_tile_gap>.42));
checked('work yard',QA.work_area_to_foot_lane>.09&&Math.min(...QA.work_area_to_walls)>.20);
checked('surface objects',Object.entries(QA).filter(([k,v])=>k.startsWith('smallest')).every(([k,v])=>v>0));
checked('outfall',D.water_management.channels.every(q=>q.leg_falls_percent.every(x=>x>0)));
for(let k of ['house','byre','gallery and cool store','vine shade','terrace','trough','garden'])checked('preserved '+k,JSON.stringify(D.features[k])===JSON.stringify(oldCorners[k]));
for(let k of ['through','water_stop','turn','branch_to_turn','lead_horse'])checked('keep '+k,JSON.stringify(cs[k])===JSON.stringify(baseline.circulation[k]));
checked('terrace crossing',Math.abs((-.04+.10*(17.45-15.5))-.155)<1e-8&&17.45-.46>16.91&&17.45+.46<18.10);
return D;
}
const issue=buildSchedule();

const fillM='url(#rubble)',fillU='url(#lime)',wood='url(#grain)',redRoof='url(#roof)',cut='url(#cut)';
const timber=(x,y,w,h)=>r(x,y,w,h,wood,brown,2);
const brace=(x,y,u,v,b=9)=>{l(x,y,u,v,brown,b+3);l(x,y,u,v,oak,b)};
const win=(x,bottom,w=84,h=118, shutters=true, bars=true)=>{
g(x,-bottom);r(-w/2-8,-h-7,w+16,h+13,cream,'#715637',2);
r(-w/2,-h,w,h,ink,brown,3);r(-w/2+7,-h+7,w-12,h-14,'#415047',brown,1.4);
for(let i=1;i<(bars?3:2);i++){let t=-w/2+w*i/(bars?3:2);l(t,-h+2,t,0,oak,3)}
for(let i=1;i<3;i++)l(-w/2,-h*i/3,w/2,-h*i/3,oak,3);
if(shutters)for(let s of [-1,1]){let u=s*(w/2+3)+(s<0?-w*.39:0);timber(u,-h,w*.39,h);
for(let y of [-h+14,-18])r(u-2,y,w*.39+4,6,'#754c33',brown,1.5);l(u+.05*w,-h+22,u+.33*w,-19,brown,2.1)}
r(-w/2-15,-h-12,w+30,11,oak,brown,2);r(-w/2-10,0,w+20,8,'#d2b48a',brown,1.6);end()};
const door=(x,w,h)=>{g(x,0);r(-w/2-10,-h-8,w+20,h+9,cream,brown,2);r(-w/2,-h,w,h,wood,brown,2.4);
for(let j=1;j<6;j++)l(-w/2+w*j/6,-h,-w/2+w*j/6,0,brown,1.7);
for(let z of [-h+28,-34]){r(-w/2,z,w*.66,8,ink,brown,1);for(let i=0;i<3;i++)o(-.40*w+i*16,z+4,2.5,brass,'none')}
o(w*.31,-100,7,'none',ink,3);r(-w/2-16,-h-12,w+32,12,oak,brown,2);end()};
const archdoor=x=>{g(x,0);
p('M-108 0V-150A108 108 0 0 1 108 -150V0Z','#dfc39d',brown,2.6);
for(let i=0;i<=13;i++){let a=i*Math.PI/13;l(90*Math.cos(a),-150-90*Math.sin(a),108*Math.cos(a),-150-108*Math.sin(a),brown,1.8)}
for(let s of [-1,1])for(let z=30;z<150;z+=30)l(s*90,-z,s*108,-z,brown,1.6);
p('M-90 0V-150A90 90 0 0 1 90 -150V0Z',ink,brown,2.6);
p('M-82 0V-145A82 82 0 0 1 82 -145V0Z',wood,brown,2);
for(let i=-4;i<=4;i++){let x=i*17;l(x,0,x,-145-Math.sqrt(82*82-x*x),brown,i===0?4:1.55)}
for(let z of [-29,-162])for(let s of [-1,1]){let u=s*80;r(s<0?u:u-60,z,60,7,ink,brown,1);for(let i=0;i<3;i++)o(u-i*22*s,z+3,2.2,brass,'none')}
for(let s of [-1,1])o(14*s,-104,7,'none',ink,3);end()};
const houseSurface=(w)=>{r(0,-578,w,578,fillU,ink,2.7);r(0,-306,w,306,fillM,ink,2.7);r(0,-306,w,15,'url(#brick)',rust,1.3);r(0,-288,w,12,'#ccaa78',brown,1.5);r(0,-21,w,21,'#c4b08d',brown,2.2);
for(let x of [0,w-23])for(let y of [332,410,488,550])r(x,-y,23,11,'url(#brick)','#c78e70',1);r(0,-574,w,24,'#8059333f','none')};
const frontWall=()=>{g(200,0);houseSurface(640);archdoor(145);win(374,105,60,96,false,false);door(540,102,208);win(269,402);win(506,402);win(68,422,50,75,false,false);end()};
const westWall=()=>{houseSurface(750);win(603,109,54,82,false,false);win(631,412,80,110);win(131,401,78,115);g(0,-306);door(349,110,207);end()};
const northWall=()=>{houseSurface(640);win(180,137,60,60,false,false);win(461,137,60,60,false,false);for(let x of [155,450])win(x,405,80,110);};
const eastWall=()=>{houseSurface(750);win(180,449,62,78,false,false);win(496,449,62,78,false,false);win(668,148,56,56,false,false)};
const galleryBase=()=>{r(0,-306,450,306,fillM,ink,2.7);r(0,-24,450,24,'#b8a380',brown,1.7);door(232,113,199);r(-4,-306,458,23,oak,brown,2)};
const galleryRail=(w,idx=3)=>{for(let i=0;i<=idx;i++) {let x=10+(w-20)*i/idx;timber(x-8,-518,16,212);if(i>0)brace(x,-469,x-43,-518,8);if(i<idx)brace(x,-469,x+43,-518,8)}
for(let x=21;x<w-10;x+=16)r(x-2,-397,5,90,oak,brown,1.25);r(0,-405,w,9,oak,brown,1.9);r(0,-321,w,9,oak,brown,1.4)};
const stairProfile=()=>{g(450,0);
poly([[0,-283],[480,-5],[496,0],[465,0],[0,-248]],oak,brown,2);
for(let i=0;i<17;i++){let x=i*30,y=-289+i*17;r(x,y,30,7,oak,brown,1.7);l(x,y,x,y-100,brown,4.7);l(x,y+7,x+30,y+23,brown,3)}
for(let i of [0,4,8,12,16]){let x=i*30,y=-289+i*17;timber(x-4,y-100,8,108)}
timber(505,-101,10,101);brace(0,-397,510,-101,8);l(0,-305,510,-16,brown,7);end()};
const gallerySide=()=>{galleryBase();g(0,0);galleryRail(450,3);end();r(-20,-539,490,21,oak,brown,2.3); for(let x=-20;x<456;x+=29)r(x,-537,10,25,oak,brown,1.7);r(-35,-572,520,39,redRoof,rust,2);stairProfile()};
const stairFront=()=>{for(let i=0;i<18;i++){let y=-17*(i+1);r(35,y,130,8,oak,brown,1.7)}
for(let t of [35,165]){timber(t-4,-399,8,399);r(t-7,-107,14,13,oak,ink,1.6)}l(35,-306,165,-306,brown,6);};
const frontGallery=()=>{r(0,-306,200,306,fillM,ink,2.8);r(0,-306,200,20,oak,brown,2);timber(2,-522,16,216);timber(182,-549,16,243);
poly([[-30,-536],[200,-572],[200,-548],[-30,-514]],oak,brown,2.8);l(-30,-536,200,-572,rust,5)};
const rearGallery=()=>{r(0,-306,200,306,fillM,ink,2.8);r(0,-306,200,20,oak,brown,2);galleryRail(200,1);timber(2,-549,16,32);timber(182,-522,16,5);poly([[0,-572],[230,-536],[230,-514],[0,-548]],oak,brown,2.3);l(0,-572,230,-536,rust,5)};
const flue=(x)=>{r(x-23,-801,46,104,fillM,ink,2.1);r(x-29,-810,58,14,cream,brown,2.5);r(x-19,-797,38,9,'url(#brick)',rust,1.4)};
const roofElev=(w,fx)=>{r(-38,-600,w+76,22,'#684431',brown,2);for(let j=-30;j<=w+30;j+=29)r(j,-586,12,15,oak,brown,1.6);
r(-50,-600,w+100,10,oak,brown,2);flue(fx);
poly([[-50,-600],[320,-760],[w-320,-760],[w+50,-600]],redRoof,rust,3.5);
for(let [a,b] of [[-50,320],[w+50,w-320]]){l(a,-600,b,-760,rust,10);l(a,-601,b,-761,'#efb07d',3.6)}if(w>640)r(320,-760,w-640,9,tile,rust,2)};
const byrePost=x=>{g(x,0);r(-20,-34,40,34,fillM,brown,2);timber(-11,-265,22,231);r(-12,-64,24,7,ink,brown,1.3);end()};
const byreFront=()=>{r(0,-270,520,270,fillM,ink,2.2);r(0,-270,520,270,'#23312ad7',ink,2);
for(let x of [20,260,500]){if(x>20)brace(x,-205,x-61,-265,11);if(x<500)brace(x,-205,x+61,-265,11);byrePost(x)}
r(-4,-284,528,19,oak,brown,2.2); for(let j=12;j<500;j+=46)timber(j,-385+105*j/560,9,101-105*j/560);
poly([[0,-405],[560,-300],[560,-277],[0,-382]],oak,brown,2.6);
l(0,-405,560,-300,rust,6);for(let i=0;i<19;i++)l(i*29,-405+i*29*.1875,i*29,-396+i*29*.1875,brown,2)};
const byreEnd=()=>{r(0,-277,600,277,fillM,ink,2.3);for(let x of [160,409])win(x,148,60,60,false,false);r(-35,-405,670,105,redRoof,rust,2.4);r(-35,-300,670,24,oak,brown,2);r(0,-24,600,24,'#b8a380',brown,1.7)};
const jar=(x,h=62)=>{g(x,0,'',h/62);p('M-13 0Q-32 -33 -14 -45L-9 -48V-57H-12V-62H12V-57H9V-48L14 -45Q32 -33 13 0Z',terra,rust,2);p('M-10 -44Q-33 -53 -19 -28M10 -44Q33 -53 19 -28','none',rust,3.4);l(-20,-30,20,-30,'#ebba76',2);end()};
const horse=(x,y,s=1,rider=false)=>{g(x,y,'',s);
p('M82 -134Q111 -147 120 -114Q133 -79 120 -20Q112 -34 109 -75Q105 -104 88 -105Z','#3a3025','#302a20',2);
p('M-50 -97L-37 -77L-39 -22L-34 -6L-54 -6L-47 -17L-51 -62L-61 -91Z M71 -105L93 -54L78 -18L83 -6L64 -6L73 -23L79 -53L55 -85Z','#6e482d',brown,2);
p('M-117 -142L-127 -150L-113 -180L-115 -198L-104 -186L-98 -196L-95 -183Q-79 -186 -65 -172L-31 -148Q-7 -140 31 -141Q70 -156 89 -133Q102 -112 88 -83L97 -53L89 -20L92 0H73L82 -15L85 -51L67 -78Q56 -88 54 -100Q18 -73 -45 -91L-61 -64L-61 -17L-57 0H-78L-70 -12L-72 -66L-77 -96Q-86 -114 -80 -134L-93 -155L-109 -142Z','#935b36',brown,2.1);
p('M-103 -184Q-80 -194 -48 -164L-20 -147Q-54 -143 -84 -170Z',ink,brown,1.6);
p('M-72 -52L-62 -46L-62 -13L-57 0H-78L-70 -11ZM85 -52L96 -48L89 -16L92 0H73L82 -16Z','#433326',brown,1.6);
o(-108,-171,2.4,ink,'none');p('M-101 -182L-108 -154L-123 -159 M-106 -155Q-78 -111 -33 -144','none','#3e2f26',3);o(-106,-155,3,'none',gold,1.5);
p('M-38 -146L38 -143L34 -111L-28 -114Z','#684a35',brown,2);l(-27,-117,32,-115,brass,2);
if(rider){p('M-21 -156Q-25 -176 -16 -205Q-5 -212 9 -204L20 -151L40 -138H-29Z',rust,brown,2.1);p('M-12 -205Q-25 -209 -20 -230Q-15 -242 0 -237Q11 -230 5 -214L0 -205Z','#c89359',brown,1.5);
p('M-22 -223Q-23 -246 -2 -242Q11 -241 9 -222Q-6 -224 -22 -223Z',dark,brown,1.7);
p('M-12 -196L-25 -165L-52 -163','none','#9c5537',12);l(-52,-163,-104,-155,brown,1.7);
p('M3 -144L-20 -129L-11 -91L-27 -90','none','#45352b',13);o(-50,-163,5,'#c89163',brown,1.3)}
end()};
const vinePost=(x)=>{timber(x-6,-246,12,246);brace(x,-193,x+39,-235,7)};
const pergola=()=>{vinePost(475);vinePost(675);r(450,-253,250,15,oak,brown,2);
for(let k=0;k<26;k++){let x=455+9.25*k,y=-252+Math.sin(k*2.1)*14;fig(x,y,.42+.1*Math.sin(k));if(k%4===0)o(x+6,y+22,6,'#754557',wine,1.3)}
p('M468 0Q490 -49 478 -118T465 -224L508 -246','none','#606638',5)};
const flight=(x0,y0)=>({x:x0,y:y0});

const oblique=()=>{
const q=(x,y,z=0)=>[2280+(x-18)*54-(y-18.5)*28,1050-(x-18)*11-(y-18.5)*25-z*61];
const face=(pts,f,c=ink,s=2.3)=>poly(pts.map(a=>q(...a)),f,c,s);
const stick=(a,b,c=ink,s=2)=>l(...q(...a),...q(...b),c,s);
const front=(x,y,z,fn)=>{let [a,b]=q(x,y,z);add(`<g transform="matrix(.54 -.11 0 .61 ${n(a)} ${n(b)})">`);fn();end()};
const west=(x,y,z,fn)=>{let [a,b]=q(x,y,z);add(`<g transform="matrix(.28 .25 0 .61 ${n(a)} ${n(b)})">`);fn();end()};
face([[17.5,15.2,-.35],[31.7,15.2,-.35],[31.7,26.9,-.35],[17.5,26.9,-.35]],'#d5c8a1','none');
face([[17.7,16.2,-.32],[31.6,16.2,-.32],[31.6,26.35,-.32],[17.7,26.35,-.32]],'#998366','none');
face([[17.7,16.2,0],[31.6,16.2,0],[31.6,26.35,0],[17.7,26.35,0]],'#eadcbe',taupe,2);for(let k=0;k<6;k++)stick([17.7,16.2+k*.42,0],[31.6,16.2+k*.42,0],taupe,1.4);for(let j=0;j<16;j++)stick([17.7+j*.9,16.2,0],[17.7+j*.9,18.5,0],taupe,1.4);
face([[17.7,16.2,0],[17.7,26.35,0],[17.7,26.35,-.35],[17.7,16.2,-.35]],'#b39975',brown,1.8);
front(18,18.5,0,frontWall);west(20,26,0,westWall);
front(18,21.5,0,frontGallery);
west(18,26,0,()=>{galleryBase();galleryRail(450,3)});
face([[17.7,21.15,5.36],[20,21.15,5.72],[20,26.35,5.72],[17.7,26.35,5.36]],tile,rust,2.1);
for(let j=0;j<=20;j++){let y=21.17+j*.255;stick([17.7,y,5.36],[20,y,5.72],rust,1.1)}
for(let j=18;j>0;j--){let y=16.4+(j-1)*.30,z=j*.17;face([[18.35,y,z],[19.65,y,z],[19.65,y+.30,z],[18.35,y+.30,z]],oak,brown,1.1);face([[18.35,y,z],[19.65,y,z],[19.65,y,z-.07],[18.35,y,z-.07]],'#906849',brown,1.2)}
for(let x of [18.35,19.65]){stick([x,16.4,0],[x,21.5,2.95],brown,5);stick([x,16.4,1.05],[x,21.5,4.04],brown,4);for(let j=0;j<=17;j+=1)stick([x,16.4+j*.30,.17*j],[x,16.4+j*.30,1.05+j*.175],brown,j%4===0?3.6:1.6)}
face([[19.5,18,6],[19.5,26.5,6],[23.2,22.8,7.6],[23.2,21.7,7.6]],'#c1774f',rust,2.5);
face([[19.5,18,6],[26.9,18,6],[23.2,21.7,7.6]],'#de8c58',rust,2.8);
face([[19.5,18,6],[26.9,18,6],[26.9,18,5.79],[19.5,18,5.79]],oak,brown,2);
face([[19.5,18,6],[19.5,26.5,6],[19.5,26.5,5.79],[19.5,18,5.79]],'#94613d',brown,2);
for(let i=0;i<=32;i++){let x=19.5+i*7.4/32,v=Math.min(x-19.5,26.9-x);stick([x,18,6],[x,18+v,6+1.6*v/3.7],rust,1.5)}
for(let i=0;i<=36;i++){let y=18+i*8.5/36,v=Math.min(y-18,26.5-y,3.7);stick([19.5,y,6],[19.5+v,y,6+1.6*v/3.7],'#934d39',1.4)}
for(let i=0;i<=9;i++){let d=i*.37,z=6+1.6*d/3.7;stick([19.5+d,18+d,z],[19.5+d,26.5-d,z],'#e7a277',1.4);stick([19.5+d,18+d,z],[26.9-d,18+d,z],'#efac79',1.6)}
stick([19.5,18,6],[23.2,21.7,7.6],rust,5);
face([[22.47,23.47,7.28],[22.93,23.47,7.28],[22.93,23.47,8.1],[22.47,23.47,8.1]],cream,brown,1.6);
face([[22.47,23.47,7.28],[22.47,23.93,7.28],[22.47,23.93,8.1],[22.47,23.47,8.1]],'#b08764',brown,1.6);
face([[22.41,23.41,8.1],[22.99,23.41,8.1],[22.99,23.99,8.1],[22.41,23.99,8.1]],oak,brown,1.6);
front(26.4,18.5,0,byreFront);
face([[26.4,18.15,4.05],[26.4,24.85,4.05],[32,24.85,3],[32,18.15,3]],tile,rust,2.5);
for(let i=0;i<=27;i++){let y=18.15+6.7*i/27;stick([26.4,y,4.05],[32,y,3],rust,1.5)}
for(let j=0;j<14;j++){let x=26.4+.4*j;stick([x,18.15,4.05-.075*j],[x,24.85,4.05-.075*j],'#f2ab74',1.5)}
front(18,16.85,0,pergola);for(let j=0;j<8;j++){let x=22.57+.30*j;stick([x,16.85,2.55],[x,18.5,2.55],brown,2.7)}
front(18,18.1,0,()=>{horse(1010,0,.975);jar(451,57);jar(816,78);jar(859,43)});
front(18,16.2,0,()=>{r(-30,0,930,34,fillM,brown,2);r(1280,0,80,34,fillM,brown,2)});
face([[18.1,15.2,0],[19.9,15.2,0],[19.9,16.2,0],[18.1,16.2,0]],cream,brown,1.45);face([[18.1,15.2,-.34],[19.9,15.2,-.34],[19.9,15.2,0],[18.1,15.2,0]],fillM,brown,1.5);face([[18.1,15.2,-.34],[18.1,16.2,-.34],[18.1,16.2,0],[18.1,15.2,0]],'#bba887',brown,1.5);
face([[18.1,15.2,0],[19.9,15.2,0],[19.9,14.6,-.07],[18.1,14.6,-.07]],'#d4c7a5',taupe,1.35);face([[27,15.5,-.3],[30.8,15.5,-.3],[30.8,18.5,0],[27,18.5,0]],'#dec299','#a58059',1.6);
};

const shift=(x,y,fn,s=1)=>{g(x,y,'',s);fn();end()};
const groundLine=(a,b,h=30)=>{r(a,0,b-a,h,fillM,brown,1.75);l(a,0,b,0,ink,3.5);l(a-16,h,b+16,h,ink,2)};
const splitRow=()=>l(75,1137,3127,1137,taupe,1.6);
const splitCol=()=>l(1625,229,1625,2178,taupe,1.45);
const south=()=>{groundLine(-30,1370,32);frontGallery();frontWall();shift(200,0,()=>roofElev(640,270));shift(840,0,byreFront);stairFront();pergola();horse(990,0,1);jar(449,64);jar(813,53);
r(900,0,380,32,'#ead8b3',brown,1.6);for(let i=908;i<1279;i+=20)l(i,4,i+4,24,'#d1b991',1.2)};
const west=()=>{groundLine(-30,1075,30);westWall();roofElev(750,230);gallerySide();timber(903,-246,12,246);r(750,-252,181,12,oak,brown,1.7);for(let j=0;j<12;j++)fig(754+j*15,-255+5*Math.sin(j),.51)};
const north=()=>{groundLine(-20,1370,26);r(0,-273,520,273,fillM,ink,2);r(0,-18,520,18,'#ac9875',brown,1.5);
poly([[-40,-300],[520,-405],[520,-382],[-40,-277]],oak,ink,2.6);l(-40,-300,520,-405,rust,5);
poly([[0,-284.5],[0,-271],[520,-271],[520,-382]],fillM,ink,2);
shift(520,0,northWall);shift(1160,0,rearGallery);shift(520,0,()=>roofElev(640,370))};
const east=()=>{groundLine(-185,797,32);eastWall();roofElev(750,520);byreEnd();timber(-171,-246,12,246);r(-180,-253,180,12,oak,brown,1.75);for(let j=0;j<10;j++)fig(-175+17*j,-251+9*Math.sin(j),.43)};
const floorplan=up=>{
let wall=up?28:45;
const part=(x,y,w,h)=>r(x,-y-h,w,h,cut,ink,2.6);
const horiz=(x,y,w,t,door=false)=>{r(x-w*.5,-y-t,w,t,pale,'none');for(let dx of [-w*.5,w*.5])l(x+dx,-y-t,x+dx,-y,brown,3);
if(door){let d=w*.5,u=x-d,v=-y-t;if(w>140){p(`M${x} ${v}A${d} ${d} 0 0 0 ${u} ${v-d}M${x} ${v}A${d} ${d} 0 0 1 ${u+w} ${v-d}`,'none',teal,1.9);r(u,v-d,6,d,oak,brown,1.8);r(u+w-6,v-d,6,d,oak,brown,1.8)}
else{p(`M${u+w} ${v}A${w} ${w} 0 0 0 ${u} ${v-w}`,'none',teal,1.8);r(u,v-w,6,w,oak,brown,1.6)}
l(u,v+5,u+w,v+5,brown,2,'7 5')}
else{for(let i of [.43,.57])l(x-w*.5,-y-t*i,x+w*.5,-y-t*i,teal,2.2)}};
const vert=(x,y,w,t,d=false)=>{r(x,-y-w*.5,t,w,pale,'none');for(let dy of [-w*.5,w*.5])l(x,-y+dy,x+t,-y+dy,brown,3);if(d){
let u=x+t,v=-y+w*.5;p(`M${u} ${v-w} A${w} ${w} 0 0 1 ${u+w} ${v}`,'none',teal,1.75);r(u,v-6,w,6,oak,brown,1.5);l(u-6,v-w,u-6,v,ink,2,'9 5')}
else for(let i of [.43,.57])l(x+t*i,-y-w*.5,x+t*i,-y+w*.5,teal,2.2)};
r(200,-960,640,750,up?'url(#boards)':'url(#paving)',ink,2.4);
part(200,210,640,wall);part(200,960-wall,640,wall);part(200,210+wall,wall,750-2*wall);part(840-wall,210+wall,wall,750-2*wall);
r(0,-960,200,450,up?'url(#boards)':cream,ink,2.5);
if(!up){
part(0,510,200,45);part(0,915,200,45);part(0,555,45,360);
vert(0,728,113,45,true);
horiz(345,210,180,45,true);horiz(574,210,60,45);horiz(740,210,102,45,true);vert(200,357,54,45);vert(795,878,56,45);horiz(660,915,60,45);horiz(379,915,60,45);
r(840,-810,520,600,'url(#thatch)',ink,2.7);part(1320,210,40,600);part(840,770,480,40);vert(1320,370,60,40);vert(1320,619,60,40);
for(let x of [860,1100,1340]){r(x-20,-250,40,40,cream,ink,2);r(x-11,-241,22,22,wood,brown,2)}
r(1094,-770,12,427,oak,brown,2);for(let y of [354,526,731])r(1090,-y-10,20,20,wood,brown,2);
for(let x of [896,1138]){r(x,-770,168,57,oak,brown,2);r(x+7,-763,154,43,'#d7aa62',brown,1.6)}
r(450,-210,250,165,'url(#battens)',brown,2);for(let x of [475,675])r(x-6,-51,12,12,wood,brown,2);
for(let i=0;i<8;i++)fig(473+30*i,-110+Math.sin(i)*36,.63);
r(500,-605,40,40,cream,ink,2);r(508,-597,24,24,wood,brown,2);l(508,-597,532,-573,brown,2);
r(430,-777,80,94,fillM,ink,2.2);
tag(493,-453,'STORE',25);tag(982,-495,'HORSE',23);tag(1210,-495,'HAY',23);
tag(586,-99,'VINES',22);
tag(1090,-122,'LEAD IN',22);
dimh(255,435,-104,-202,'1.80');dimh(880,1080,-188,-207,'2.00');
}else{
for(let i of [469,706])horiz(i,210,84,28);horiz(268,210,50,28);vert(200,611,110,28,true);
vert(200,329,80,28);vert(200,829,78,28);horiz(685,932,80,28);horiz(390,932,80,28);vert(812,390,62,28);vert(812,706,62,28);
r(430,-777,80,94,fillM,ink,2.2);r(447,-753,46,46,dark,ink,2);r(442,-683,56,29,tile,brown,1.8);
for(let y of [520,663.33,806.67,950])r(2,-y-8,16,16,oak,brown,1.9);
l(10,-520,10,-950,brown,7);l(10,-950,196,-950,brown,7);
r(635,-920,145,52,'url(#grain)',brown,1.8);
tag(507,-467,'FAMILY ROOM',25);tag(96,-729,'PORCH',23);
dimh(228,812,-353,-244,'5.84');
dimv(742,-378,-922,802,'6.94');
}
r(35,-510,130,510,'#e1bf93',brown,2.3);for(let j=0;j<=17;j++)l(35,-j*30,165,-j*30,brown,2.3);
l(100,-25,100,-468,teal,3);arrow(100,-471,-90,teal,19);tag(102,-226,'UP',23);dimh(35,165,42,7,'1.30');
};


// Site symbols shared between the overall plan, the paired crops and the enlarged set-out.
const roofMap=(c,F,S,mode='roof',tagged=true)=>{
  const [x,y]=F(c.centre),a=c.L*S,b=c.B*S,o0=.36*S,turn=-c.yaw;
  g(x,y);add('<g transform="rotate('+turn+')">');
  if(mode!=='wall'){
    shadow(-a-o0,-b-o0,(c.length+.72)*S,(c.width+.72)*S);
    r(-a-o0,-b-o0,2*(a+o0),2*(b+o0),'url(#roof)',brown,2.5);
    r(-a-o0,0,2*(a+o0),b+o0,'#46271f2c','none');
    l(-a-o0,0,a+o0,0,rust,7);l(-a-o0,-1,a+o0,-1,'#f5b483',1.9);
    dashrect(-a,-b,2*a,2*b,1.8,'#603c31','9 6');
    r(a,-.83*S,.86*S,1.66*S,'#d7b773',brown,2.1);
    for(let i=-3;i<=3;i++)l(a,-i*.2*S,a+.86*S,-i*.2*S,'#ad7648',1.1);
  }else{
    const t=.36*S;
    r(-a,-b,2*a,2*b,'url(#cut)',ink,2.7);r(-a+t,-b+t,2*(a-t),2*(b-t),'url(#paving)',ink,1.8);
    r(-a+t,-b+t,2*(a-t),2*(b-t),'#fff9e1e0',ink,2.3);
    for(let [v,w] of [[0,.98],[.62*b,.7],[-.62*b,.7]]){
      r(a-t-2,v-w*S*.5,t+4,w*S,v?'#abc3b8':cream,'none');
      for(let sg of [-1,1])l(a-t,v+w*S*.5*sg,a,v+w*S*.5*sg,brown,2.7);
      if(v)l(a-t*.5,v-w*S*.5,a-t*.5,v+w*S*.5,teal,2.5);
    }
    const rad=.98*S;
    route('M'+(a-t)+' '+(-rad*.5)+'A'+rad+' '+rad+' 0 0 0 '+(a-t-rad)+' '+rad*.5,teal,1.8,'6 4');
    r(a-t-rad,rad*.5-3,rad,6,oak,brown,1.2);
    r(a,-.83*S,.86*S,1.66*S,'#e7bf5e4d','none');
    dashrect(a,-.83*S,.86*S,1.66*S,1.8,brown);
    dashrect(-a-o0,-b-o0,2*(a+o0),2*(b+o0),2.3,wine,'11 6');
    l(-a-o0,0,a+o0,0,wine,1.9,'10 6 2 6');
    for(let [k,[u,v]] of ['A','B','C','D'].map((letter,j)=>[letter,[j===1||j===2?1:-1,j<2?1:-1]])){
      const atX=u*(a-t-.20*S),atY=v*(b-t-.17*S);
      g(atX,atY);add('<g transform="rotate('+c.yaw+')">');lb(0,7,k,18,wine);end();end();
    }
  }
  end();end();
  if(tagged)badge(...F(c.centre),c.key,wine,mode==='wall'?53:42);
};
const traceLine=(pts,F,c,s=2,d='')=>route('M'+pts.map(p=>F(p).map(n).join(' ')).join(' L'),c,s,d);
const routeLinks=(F,S,details=false)=>{
  const links=Object.values(issue.circulation.threshold_links);
  for(let link of links){let pts=link.finished_XYZ;traceLine(pts,F,'#e4cc9c',link.clear_width*S);traceLine(pts,F,'#f2e6c7',link.clear_width*S-4)}
  traceLine(P.spur,F,'#e2c69a',S);traceLine(P.spur,F,'#eddbb6',S-4);
  poly(wallMask.map(F),'#edd6a7','#c5a360',1.9);
  for(let y=13.60;y<=15.31;y+=.34)traceLine([[4.98,y],[6.97,y]],F,'#d0ae73',1.3);
  for(let bed of [P.shoreline,P.wedge]){
    poly(bed.map(F),'#bdac78',moss,2.2);
    let [x,y,X,Y]=xybound(bed);
    const contained=(pt,pl)=>segments(ring(pl)).filter(([[x1,y1],[x2,y2]])=>(y1>pt[1])!==(y2>pt[1])&&pt[0]<x1+(pt[1]-y1)*(x2-x1)/(y2-y1)).length%2;
    let j=0;for(let u=x+.13;u<X;u+=.32)for(let v=y+.14;v<Y;v+=.30){if(contained([u,v],bed)){let f=F([u,v]);fig(...f,S/238);if(j++%2)o(...f,2.7,cream,'none')}}
  }
  for(let d of P.channels){
    traceLine(d,F,'#dce3c9',S*.16);
    traceLine(d,F,'#528888',details?3.6:2.2);
    if(details){let a=F(d[1]),b=F(d[2]);arrow(...b,Math.atan2(b[1]-a[1],b[0]-a[0])*180/Math.PI,teal,15)}
  }
  for(let q of [P.seat,P.secondSeat]){
    traceLine(q,F,brown,.30*S);traceLine(q,F,oak,.23*S);
  }
  for(let pt of [...P.amphora,...P.basinPots]){
    o(...F(pt),.132*S,terra,brown,1.5);o(...F(pt),.064*S,brown,cream,1);
  }
};
const routeArrows=(F,S)=>{
  for(let link of Object.values(issue.circulation.threshold_links)){
    let pts=link.finished_XYZ.slice().reverse();
    traceLine(pts,F,wine,2.8,'6 5');
    let a=F(pts.at(-2)),b=F(pts.at(-1));arrow(...b,Math.atan2(b[1]-a[1],b[0]-a[0])*180/Math.PI,wine,Math.max(S*.24,14))
  }
  traceLine(P.spur,F,wine,2.7,'6 6')
};
const basinMap=(F,S)=>{
  const b=(x,y,w,h,c,t)=>r(...F([x,y+h]),w*S,h*S,c,t,2);
  b(8.2,8.1,3.3,1.0,cream,brown);b(8.32,8.22,2.65,.76,water,teal);b(11.10,8.40,.40,.60,fillM,brown);
  traceLine([[11.5,8.6],[11.64,8.6]],F,brown,3);o(...F([11.64,8.6]),4,oak,brown,1)
};
const patchPlot=(x,y,w,h,name)=>{add('<defs><clipPath id="'+name+'"><rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'"/></clipPath></defs><g clip-path="url(#'+name+')">')};


// Linear perspective for the cottage street. All marks are planar SVG paths.
// The same ridge endpoints, eaves and wall corners are used by plans and eye studies.
const streetView=(L,T,W,H,O,yaw,fov,stamp,detail=true)=>{
  patchPlot(L,T,W,H,stamp);
  const t=yaw*Math.PI/180,dir=[Math.sin(t),Math.cos(t)],side=[Math.cos(t),-Math.sin(t)];
  const focal=W/(2*Math.tan(fov*Math.PI/360)),horizon=T+H*(detail?.581:.627);
  const A=(xy,z=0)=>{let d=pminus(xy,O),distance=pdot(d,dir);return [L+W*.5+focal*pdot(d,side)/distance,horizon+focal*(O[2]-z)/distance]};
  const proj=p=>A(p,p[2]),floorPoint=xy=>A(xy,at(...xy)),depth=xy=>pdot(pminus(xy,O),dir);
  const quad=(pts,c,stroke=brown,s=1.5)=>poly(pts.map(proj),c,stroke,s);
  const rule=(a,b,c,s=1)=>l(...proj(a),...proj(b),c,s);
  const outline=detail?2.45:1.35;
  const mix=(a,b,q)=>a+(b-a)*q;
  const qrand=x=>{let a=Math.sin(x*1.475+1.725)*754123.248;return a-Math.floor(a)};
  r(L,T,W,H,'#e7ecdf','none');r(L,horizon,W,T+H-horizon,'#d7cfab','none');
  const grove=(x,y,w,h,c,edge='none')=>{
    let pts=[];for(let i=0;i<21;i++){let phi=i*6.283/21,k=.80+.24*qrand(i+x*.066);pts.push([x+w*Math.cos(phi)*k,y+h*Math.sin(phi)*k])}poly(pts,c,edge,1.3);
  };
  if(detail){
    for(let i=0;i<39;i++){let u=L+i*W/38,v=horizon-200+65*Math.cos(i*.6);grove(u,v,147,134,'#d7dec0');grove(u+12,v+82,122,119,'#ccd5aa')}
    for(let i=0;i<35;i++){
      let u=L+i*W/34,v=horizon-127+38*Math.cos(i*1.71),w=13+qrand(i)*7;
      poly([[u-9,horizon+51],[u+9,horizon+51],[u+w,v],[u-33,v-51],[u,v],[u-2*w,v+32],[u+3,v+14]],'#7f7959','none');
      for(let j=0;j<3;j++)grove(u-39+j*46,v-17+30*Math.sin(i+j),64,53,j%2?'#9ca86e':'#acb17e');
      grove(u,horizon+28,47,45,'#929f69');
    }
    for(let i=0;i<38;i++){let u=L+W*qrand(44+i),v=horizon+83+H*.25*qrand(i);
      p('M'+u+' '+v+'q-17 -14 -21 -3q18 -3 24 6q0 -18 6 -21q6 9 0 22q11 -10 23 -11q-6 6 -23 17Z','#859453','none')}
    // The worn earth strips use the widths of the measured routes.
    const pathPlane=(pts,w,color)=>{
      for(let [a,b] of segments(pts)){
        if(depth(a)<1.8||depth(b)<1.8)continue;
        let n=pmul(rotDeg(pminus(b,a),90),w*.5/pdist(a,b));
        let cc=[pplus(a,n),pplus(b,n),pminus(b,n),pminus(a,n)];
        if(cc.some(x=>depth(x)<.8))continue;
        poly(cc.map(floorPoint),color,color,1.7);
      }
    };
    pathPlane(P.walk,1.6,'#e8d8b7');pathPlane(P.spur,1.0,'#efdfbd');
    pathPlane([[13.65,3.80],[11.1,4.6],[8.50,5.40]],1.55,'#e8d8b7');
    pathPlane([[15.5,5],[15,9],[14.5,16],[13.5,24],[15,29]],4,'#e9d7ae');
    poly(rectCorner([8,6.65,13.48,10.79]).map(floorPoint),'#e9ddc3','#b3a179',1.8);
    for(let j=0;j<=11;j++)rule([8+j*.48,6.73,.11],[8+j*.48,10.64,.118],'#cfbd9c',1.5);
    for(let j=0;j<8;j++)rule([8.03,6.73+j*.5,.11],[13.41,6.73+j*.5,.118],'#cfbd9c',1.5);
    for(let j=0;j<180;j++){let x=L+W*qrand(167+j),y=horizon+65+(T+H-horizon-60)*qrand(526+j);l(x,y,x+5+qrand(j)*16,y+2,'#c4b389',1.6)}
  }else{r(L,T,W,horizon-T,'#ecf0e6','none')}
  // Develop a front and a visible return about each cottage's actual local axes.
  const cottageView=(c,j)=>{
    let {L:a,B:b,peak:h,z}=c,from=rotDeg(pminus(O,c.centre),-c.yaw);
    const Q=(u,v,w)=>[...c.local(u,v),z+w],lineQ=(A,B,col,sz)=>rule(Q(...A),Q(...B),col,sz);
    const face=(pts,col,st=brown,s=outline)=>quad(pts.map(p=>Q(...p)),col,st,s);
    const facade=(v0,w0,v1,w1,col,st=brown,s=1.1,u=a)=>face([[u,v0,w0],[u,v1,w0],[u,v1,w1],[u,v0,w1]],col,st,s);
    let roofRise=m=>h-(h-2.74)*Math.abs(m)/(b+.36);
    let eave=roofRise(b),sign=Math.sign(from[1]),outside=Math.abs(from[1])>b;
    const within=m=>Math.max(-b,Math.min(b,m));
    let s=sign*b,back=-a;
    if(detail){
      let q=c.wall.map(p=>floorPoint(p));poly([...q,[q[3][0]+92,q[3][1]+23],[q[1][0]+111,q[1][1]+27],[q[0][0]+54,q[0][1]+12]],'#84715030','none')
    }
    if(outside){
      let a0=at(...c.local(-a,s))-z,a1=at(...c.local(a,s))-z;
      face([[-a,s,a0],[a,s,a1],[a,s,eave-.12],[-a,s,eave-.12]],'#d6c3a2');
      face([[-a,s,a0],[a,s,a1],[a,s,1],[-a,s,1]],'#c4b394');
      face([[-a,s,1],[a,s,1],[a,s,1.12],[-a,s,1.12]],'#b17256',brown,1);
      if(detail){
        for(let n0=0;n0<5;n0++){
          let b0=.20*n0;lineQ([-a,s,b0],[a,s,b0],'#928067',1.3);
          for(let x=-a+.25+.27*(n0%2);x<a;x+=.57)lineQ([x,s,b0],[x,s,b0+.2],'#928067',1.2)
        }
        for(let h0 of [1.43,2.01,2.37])face([[a,s,h0],[a-.33,s,h0],[a-.33,s,h0+.09],[a,s,h0+.09]],'#b8795d','none');
      }
    }
    if(from[0]>a){
      let v0=at(...c.local(a,-b))-z,v1=at(...c.local(a,b))-z;
      face([[a,-b,v0],[a,b,v1],[a,b,eave-.12],[a,0,h-.13],[a,-b,eave-.12]],['#f2dfba','#ecd2a7','#f1dfbb'][j]);
      face([[a,-b,v0],[a,b,v1],[a,b,1],[a,-b,1]],'#d9c4a3',brown,1.4);
      facade(-b,1,b,1.12,'#c57958','#ad7355',1.2);
      facade(-b,2.58,b,2.70,'#815035',brown,1.4);
      if(detail){
        for(let k=0;k<5;k++){
          let h0=.20*k;lineQ([a,-b,h0],[a,b,h0],'#a99675',1.5);
          for(let v=-b+.1+.32*(k%2);v<b;v+=.47+.11*qrand(v))lineQ([a,v,h0],[a,v+.018,h0+.2],'#ae9775',1.45);
        }
        for(let v=-b;v<b;v+=.37)lineQ([a,v,1],[a,v,1.12],'#e2bc92',1.6);
        for(let k=0;k<24;k++){
          let v=-b+.10+qrand(k*17)*(2*b-.34),q=1.18+qrand(2*k)*1.26;
          facade(v,q,v+.03+.15*qrand(72+k),q+.026+.03*qrand(k),'#e4c89a','none');
        }
        for(let t of [-1,1])for(let y of [1.40,1.51,2.13,2.22])facade(t*b,y,t*(b-.23),y+.062,'#be7155','none');
      }
      const opening=(mid,width,lo,height,door=false,shutters=false)=>{
        let v=mid-width/2,V=v+width,w=lo+height;
        facade(v-.067,lo,V+.067,w+.085,'#b39571',brown,1.1);
        facade(v,lo,V,w,door?(j===1?'#724a30':'#965830'):'#283a35',brown,1.8);
        if(!detail)return;
        facade(v-.12,w,V+.12,w+.065,oak,brown,1.35,a+.05);
        if(door){
          for(let m=1;m<6;m++)lineQ([a,v+m*width/6,lo],[a,v+m*width/6,w],brown,1.5);
          for(let y of [.25,1.76]){facade(v,y,v+.49,y+.046,ink,brown,1);for(let m=0;m<3;m++)o(...proj(Q(a,v+.07+.15*m,y+.021)),1.85,brass,'none')}
          o(...proj(Q(a,V-.10,1.08)),3.9,brown,brass,1.1)
        }else{
          facade(v-.10,lo-.05,V+.10,lo,oak,brown,1.2);
          for(let q of [.33,.67])lineQ([a,v+width*q,lo],[a,v+width*q,w],'#d3a16b',1.9);
          lineQ([a,v,lo+height*.56],[a,V,lo+height*.56],'#d3a16b',1.7);
          if(shutters)for(let side of [-1,1]){
            let t=side<0?v-.09:V+.09,e=t+side*.29;
            facade(t,lo,e,w,j===0?'#7e573c':'#655542',brown,1.5,a+.03);
            for(let y of [lo+.11,w-.15])facade(t,y,e,y+.07,oak,brown,1);
            lineQ([a+.03,e,lo+.18],[a+.03,t,w-.15],'#dca472',2.3)
          }
        }
      };
      opening(0,.98,0,2.01,true);opening(0,.43,h-.87,.41);
      for(let sign of [-1,1])opening(sign*b*.62,.70,1.04,.90,false,true);
      face([[a,-.83,2.47],[a,.83,2.47],[a+.86,.83,2.35],[a+.86,-.83,2.35]],'#bf9e60',brown,1.8);
      face([[a+.86,-.83,2.35],[a+.86,.83,2.35],[a+.86,.83,2.26],[a+.86,-.83,2.26]],'#b78443',brown,1.1);
      if(detail)for(let k=0;k<23;k++)lineQ([a,-.83+k*.073,2.47],[a+.86,-.83+k*.073,2.26+qrand(k)*.08],k%2?'#9a7744':'#e6c87a',3)
    }
    for(let d of [-1,1]){
      let tip=d*(b+.36),A=-a-.36,B=a+.36;
      let slope=(h-2.74)/(b+.36);
      if(O[2]>c.z+h-slope*d*from[1]){
        face([[A,0,h],[B,0,h],[B,tip,2.74],[A,tip,2.74]],d<0?'#cb7950':'#a74c32',rust,outline);
        if(detail){
          for(let u=A+.05;u<B;u+=.185){
            lineQ([u,0,h],[u,tip,2.74],'#863b27',2.5);lineQ([u+.04,0,h],[u+.04,tip,2.74],'#f6bc78',1.95)
          }
          for(let i=1;i<9;i++)lineQ([A,tip*i/9,roofRise(tip*i/9)],[B,tip*i/9,roofRise(tip*i/9)],'#94462f',1.8)
        }
        face([[A,tip,2.74],[B,tip,2.74],[B,tip,2.56],[A,tip,2.56]],'#855033',brown,1.6)
      }
      if(from[0]>a)face([[B,0,h],[B,tip,2.74],[B,tip,2.56],[B,0,h-.18]],'#b56241',brown,1.5);
      if(from[0]>a)lineQ([B,0,h],[B,tip,2.74],'#eaa474',detail?4:1.5)
    }
  };

  // Draw the distant roofs first. The tree foreground interrupts their silhouette.
  for(let j of [2,1,0])cottageView(CC[j],j);
  let mid=A(plane,at(...plane)),tr=detail?focal/depth(plane):focal/depth(plane),cx0=mid[0],Y0=mid[1];
  const trunk=(u,v)=>[cx0+u*tr,Y0-v*tr];
  if(detail)ellipse(cx0+35,Y0,1.45*tr,.11*tr,'#75674436');
  poly([[-.93,0],[-.57,.35],[-.55,1.48],[-.65,2.44],[-.52,3.30],[-1.38,4.12],[-3.48,4.76],[-2.66,4.77],[-1.36,4.51],[-.67,4.09],[-.83,4.98],[-1.35,5.59],[-.55,5.89],[-.24,4.64],[.30,3.8],[1.72,4.56],[2.96,4.85],[1.77,4.87],[.34,4.32],[.98,5.92],[.91,5.38],[.04,4.55],[.62,4.11],[1.63,3.85],[3.12,4.33],[1.73,3.60],[.55,3.30],[.63,2.20],[.54,.32],[.85,0]].map(p=>trunk(...p)),'#998267','#64503c',outline);
  if(detail){
  for(let j=0;j<21;j++){let v=qrand(7*j)*3.05+.13,u=qrand(50+j)*.85-.43,w=.08+.09*qrand(28+j),dy=.10+.19*qrand(41+j);
    let f=(x,y)=>trunk(x,y).map(n).join(' ');
    p('M'+f(u,v)+' Q'+f(u+w,v+.05)+' '+f(u+w*.65,v+.18)+' T'+f(u+w*1.02,v+dy)+' L'+f(u+w*.45,v+dy+.11)+' Q'+f(u+w*.24,v+.23)+' '+f(u-.03,v)+'Z',j%3?'#aa9672':'#c8bb95','none');
  }
  for(let j=0;j<9;j++){let [x,y]=trunk(-.50+.12*j,.18);p('M'+x+' '+y+'q'+(20-5*j)+' -64 '+(-10+4*j)+' -113t'+(j*2-12)+' -69','none',j%2?'#897555':'#b5a07a',2.5)}
  }
  let leafColors=['#697544','#84924d','#bcc06b','#a1ac55','#53683b'];
  for(let i=0;i<(detail?106:24);i++){
    let u=qrand(i)*7.65-3.80,v=4.58+1.63*qrand(i*17)+.55*Math.cos(u*.77),[x,y]=trunk(u,v);
    if(y<T-1.55*tr)continue;
    grove(x,y,.69*tr,.58*tr,leafColors[(3*i+1)%5],'#606936');
    if(detail)for(let j=0;j<17;j++){let f=x+.64*tr*Math.sin(j*15+i),e=y+.45*tr*Math.cos(j*1.72);
      p('M'+f+' '+e+' q-4 -10 3 -12q11 5 -3 12Z',leafColors[(j+i)%5],'none')}
  }
  if(detail){
    // Trailing rose on the downhill corner. Its root belongs to C1.
    let home=CC[0],a=home.local(home.L+.055,-home.B+.10),point=A(a,at(...a));
    for(let j=0;j<4;j++){
      let x=point[0]+j*12,y=point[1],h=210+58*Math.sin(j+.85);
      p('M'+x+' '+y+' q-26 -70 5 -96t'+j*7+' '+(-h+96),'none','#596331',4);
      for(let k=0;k<26;k++){
        let xx=x+27*Math.sin(k*2.37+j),yy=y-qrand(k+21*j)*h;
        p('M'+xx+' '+yy+'q-18 -21 -24 -3q10 10 24 3Z',leafColors[k%5],moss,1.3);
        if(k%5===0)o(xx,yy,4.8,k%2?'#b8554d':'#e7a987','#a95940',1.0)
      }
    }
  }
  // The drinking edge, a short spout and a wooden cup.
  const frontStone=(x0,y0,x1,y1,B,U,P,Q)=>{
    quad([[x0,y0,B],[x1,y0,B],[x1,y0,U],[x0,y0,U]],P,brown,outline);
    quad([[x1,y0,B],[x1,y1,B],[x1,y1,U],[x1,y0,U]],Q,brown,outline);
    quad([[x0,y0,U],[x1,y0,U],[x1,y1,U],[x0,y1,U]],'#eeddb7',brown,outline);
  };
  frontStone(8.2,8.10,11.50,9.10,.12,.78,'#d7c39e','#baa47e');
  quad([[8.32,8.22,.781],[10.97,8.22,.781],[10.97,8.98,.781],[8.32,8.98,.781]],'#6da29f',teal,1.6);
  frontStone(11.1,8.40,11.5,9,.78,1.78,'#d8bd92','#ad9168');frontStone(11.05,8.35,11.55,9.05,1.78,1.87,'#eee0c0','#b8a683');
  if(detail){
    for(let z of [.26,.53,.70])rule([8.2,8.1,z],[11.50,8.1,z],brown,1.5);
    for(let x of [8.69,9.23,9.89,10.55,11.11]){
      rule([x,8.1,.26],[x,8.1,.53],brown,1.1);rule([x-.18,8.1,.53],[x-.19,8.1,.70],brown,1.1)
    }
    for(let x of [1.1,1.45])rule([11.10,8.40,x],[11.50,8.40,x],'#907650',1.65);
    rule([11.1,8.61,1.40],[10.8,8.61,1.40],brown,8);
    rule([10.8,8.61,1.4],[10.70,8.61,.79],'#609b9f',3);rule([10.86,8.61,1.37],[10.74,8.61,.79],'#c9efec',2);
    rule([11.5,8.6,1.68],[11.64,8.6,1.68],brown,6);
    rule([11.64,8.60,1.68],[11.64,8.60,1.45],brown,2);
    let [u,v]=A([11.64,8.60],1.45);p('M'+(u-9)+' '+v+'h18l-2 18h-13Z',oak,brown,1.8);
    for(let [i,pt] of P.basinPots.entries())if(i===3){let [u,v]=A(pt,.10);g(u,v,'',1.15);jar(0,46);end()}
    // A visitor filling a jug gives the basin a walking-height reference.
    let ft=A([9.41,7.46],.12),rate=focal/depth([9.41,7.46])*.01;
    g(ft[0],ft[1],'visitor',rate);
    ellipse(0,0,44,4.7,'#59472742');
    p('M-13 -29L-16 -4L-20 -1H-3L2 -27L11 -4L17 0H28L20 -7L14 -29Z',brown,brown,1.4);
    p('M-13 -132Q-24 -125 -20 -111L-16 -85L-33 -15Q-6 -6 25 -15L10 -88L16 -119L8 -134Z','#8e4f3a',brown,1.8);
    p('M-10 -85L-16 -24M-2 -78L-4 -16M6 -80L15 -17M-32 -21Q-7 -15 24 -21','none','#d79565',1.6);
    p('M-17 -94Q-1 -89 12 -94L13 -87Q-1 -83 -16 -87Z','#396563',ink,1.4);
    p('M3 -158Q23 -162 22 -145L26 -141L21 -140L20 -133L12 -132L7 -124L-8 -130Z','#c08658',brown,1.2);
    p('M-13 -130Q-21 -159 1 -168Q19 -171 24 -154Q8 -159 6 -149Q1 -134 14 -128L8 -117L-17 -119L-31 -103L-24 -124Z','#e4d4ad',brown,1.55);
    p('M-7 -156Q-10 -142 -20 -123M1 -157Q-11 -132 3 -126','none','#ad9767',1.6);
    p('M9 -125Q18 -116 21 -108L30 -94L42 -102','none',brown,12);
    p('M9 -125Q18 -116 21 -108L30 -94L42 -102','none','#ac6846',9);
    p('M-11 -125Q-19 -108 -8 -95L-4 -74','none',brown,13);
    p('M-11 -125Q-19 -108 -8 -95L-4 -74','none','#af6e52',10);
    o(-4,-71,4,'#be875b',brown,1.3);o(43,-103,3.5,'#be875b',brown,1.3);end();
    for(let [i,pt] of [[0,[9.66,5.80]],[1,[12.38,6.05]],[2,[10.32,5.54]],[3,[7.10,4.75]]]){
      let [u,v]=floorPoint(pt);
      for(let j=0;j<15;j++)p('M'+(u-35+qrand(j+i*11)*68)+' '+(v+8*Math.sin(j))+'q-6 -21 '+(5-21*Math.sin(j*4))+' -'+(10+qrand(j)*22)+'q16 12 4 31Z',leafColors[(j+i)%5],'none');
    }
  }
  end();r(L,T,W,H,'none',ink,2.5);
};

function plate1(){
newpage(1,'The woodland arrival','The ride starts at the low edge of the clearing. The left fork is a foot lane. The right fork serves the farm.',48,5,'SITE   /   METRES');
panel(78,255,'A','Spring lane and working yard','The lower left corner is (0,0). X increases to the right. Y runs up the lane to the fields.');
panel(1938,255,'B','The terrace from the spring','Oblique study of the store, stair, gallery, vine shade and byre.');
const a=194,b=1800,U=48;
const X=x=>a+U*x,Y=y=>b-U*y,xy=(x,y)=>[X(x),Y(y)],box=(x,y,w,h,f,c=ink,s=2)=>r(X(x),Y(y+h),U*w,U*h,f,c,s),line=(x,y,u,v,c=ink,s=2,d='')=>l(...xy(x,y),...xy(u,v),c,s,d);
const geo=(points,c,s,d='')=>route('M'+points.map(([x,y])=>xy(x,y).map(n).join(' ')).join(' L'),c,s,d);
const dot=(x,y,k,c=teal)=>badge(...xy(x,y),k,c,40);
const label=(x,y,t,c=teal,sz=20)=>tag(X(x),Y(y),t,sz,c);
const plateau=(x,y,w,h)=>{box(x,y,w,h,'url(#paving)',brown,1.5)};
const grid=(x,y,w,h)=>{for(let i=0;i<=w;i+=4)line(i,y,i,y+h,'#898c6359',1.2,'5 9');for(let i=0;i<=h;i+=4)line(x,i,x+w,i,'#898c6359',1.2,'5 9')};
g(0,0,'plot');box(0,0,32,29,'url(#field)',ink,2.5);
for(let h of [-.4,-.3,-.2,-.1,0,.1]){let str='';for(let y=0;y<58;y++)for(let x=0;x<64;x++){let pts=[[x,y],[x+1,y],[x+1,y+1],[x,y+1]],z=pts.map(([u,v])=>GROUND[v*65+u]),c=[];
for(let i=0;i<4;i++){let j=(i+1)%4;if((z[i]<h)!==(z[j]<h)){let t=(h-z[i])/(z[j]-z[i]);c.push(xy((pts[i][0]+t*(pts[j][0]-pts[i][0]))*.5,(pts[i][1]+t*(pts[j][1]-pts[i][1]))*.5).map(n))}}
for(let i=0;i+1<c.length;i+=2)str+='M'+c[i].join(' ')+'L'+c[i+1].join(' ')}
route(str,'#b9b687',1.35)}
grid(0,0,32,29);for(let k=0;k<=32;k+=4){lb(X(k),Y(0)+27,k,18,muted);line(k,0,k,-.15,ink,1.3)}for(let k=4;k<=28;k+=4){lb(X(0)-24,Y(k)+7,k,18,muted);line(0,k,-.16,k,ink,1.3)}
dimv(80,Y(0),Y(29),X(0)-5,'29.00');
g(0,0,'woodland');for(let [x,y,t] of [[2.5,29.4,143],[5.1,29.2,123],[7.4,29.2,128],[11.0,29.3,125],[18.6,29.4,121],[21.6,29.5,120],[23.4,28.9,127],[25.8,29.6,129],[27.9,29,107],[31,29.5,136],[32.5,25.8,120],[32.65,23,108],[32.5,20,100],[32.4,17,107],[32.3,13.3,127],[32.4,10.8,121],[32.3,8.1,123],[32.4,5.2,125],[-.45,27.4,93],[-.65,18.2,98],[-.28,11.4,109]])tree(...xy(x,y),t,x,.38);for(let [x,y,t] of [[2,2,135],[6.7,1.9,131],[9.6,3,122],[1.9,5.3,105],[28.5,27,123],[30.7,27.9,91],[10.1,27.3,121],[1.16,15.18,76]])tree(...xy(x,y),t,x*.05);
for(let [x,y,t] of [[1.5,-1.4,184],[5,-3,220],[8.9,-1.6,234],[11.1,-4.7,219],[8,-5.5,164],[4.2,-5.8,141],[19.9,-4.0,174],[23,-1.7,224],[26,-3.4,175],[30,-2.2,209],[29.2,-5.3,162]])tree(...xy(x,y),t,x,.91);
end();
const ride=[[15.887,-7.009],[16,0],...entry.slice(1),[15.3,29.32]];
const access=[[15.45,4.95],[19.18,7.1],[22.8,9.95],[24.9,11.4],[28.9,14.9],[28.9,17.4]];
const walk=P.walk;
geo([[15.9,-6.0],[16,0]],'#d3c196',194);geo([[15.9,-6.0],[16,0]],'url(#soil)',188);
const pathback=(pts,w)=>{geo(pts,'#c6b188',w*U+4);geo(pts,'url(#soil)',w*U)};
const flush=(pts,c,s)=>add(`<path d="M${pts.map(pt=>xy(...pt).map(n).join(' ')).join(' L')}" fill="none" stroke="${c}" stroke-width="${s}" stroke-linecap="butt" stroke-linejoin="round"/>`);patchPlot(X(0),Y(29),32*U,29*U,'site-border');flush(entry,'#c6b188',196);flush(entry,'url(#soil)',192);pathback(access,3.6);flush(walk,'#c6b188',81);flush(walk,'url(#soil)',77);geo([[15.78,2.4],[12.26,6.4],[12.26,10.85],[14.65,13.7]],'url(#soil)',58);
o(...xy(24.9,11.4),U*4.85,'url(#soil)','#ccb088',1.65);
box(8,6.65,5.48,4.14,'url(#paving)','none');
routeLinks(pt=>xy(...pt),U);end();
box(24,.8,7.5,5.4,'#d6be8a',brown,3);for(let j=0;j<4;j++)box(24.22+j*1.81,1.05,1.45,4.86,'url(#garden)',moss,1.4);
for(let y of [.80,6.20])for(let j=0;j<=6;j++)o(...xy(24+j*1.25,y),4.4,brown,cream,1);dot(27.8,3.4,'8');
box(17.7,16.2,13.9,10.15,cream,brown,3);plateau(17.7,16.2,13.9,2.3);
box(18.1,12.2,1.8,3,'url(#paving)',taupe,1.7);box(18.1,15.2,1.8,1.2,cream,brown,2);geo([[16.55,12.1],[19,12.2],[19,16.1]],wine,2.8,'8 7');arrow(...xy(19,16.1),-90,wine,14);
box(15.75,22.93,2.25,1.5,'url(#paving)',taupe,1.6);geo([[15.75,23.68],[17.90,23.68]],wine,2.8,'8 7');arrow(...xy(17.9,23.68),0,wine,14);
line(17.7,16.2,27,16.2,brown,7);line(30.8,16.2,31.6,16.2,brown,7);
box(27,15.5,3.8,3,'url(#soil)','none');for(let x of [27,30.8])line(x,16.2,x,18.5,brown,3.6);
for(let [x,y,w,h] of [[20,18.5,6.4,7.5],[26.4,18.5,5.2,6],[18,21.5,2,4.5]])box(x,y,w,h,'url(#cut)',ink,3.6);
box(18.35,16.4,1.3,5.1,'#d3ac7d',brown,2.2);for(let i=0;i<=17;i++)line(18.35,16.4+i*.30,19.65,16.4+i*.30,brown,1.6);
line(19,16.5,19,20.6,ink,2);arrow(...xy(19,20.6),-90,ink);
box(17.7,21.15,2.3,5.20,'url(#roof)',rust,2.5);
box(26.4,18.15,5.6,6.7,'#cf835b',rust,2.6);for(let i=0;i<26;i++)line(26.4,18.15+i*.255,32,18.15+i*.255,rust,1.45);
hipPlan(X(19.5),Y(26.5),7.4*U,8.5*U);box(22.47,23.47,.46,.46,cream,brown,2.2);
box(22.5,16.85,2.5,1.65,'url(#battens)',brown,2);
for(let i=0;i<6;i++)fig(...xy(22.62+i*.42,17.55+.36*Math.sin(i*1.8)),.52);
for(let [x,y,w,h] of [[20,18.5,6.4,7.50],[26.4,18.50,5.2,6],[18,21.5,2,4.5]])dashrect(X(x),Y(y+h),w*U,h*U,2.2,ink,'11 6');
geo([[27.85,17.45],[21.45,17.45],[21.45,18.50]],wine,2.8,'6 5');geo([[25.40,17.45],[25.40,18.50]],wine,2.8,'6 5');for(let x of [25.40,21.45])arrow(...xy(x,18.48),-90,wine,14);
dot(23.2,22.3,'1');dot(29.2,21.5,'2');dot(19.0,23.8,'3');
for(let c of CC)roofMap(c,p=>xy(...p),U);
tree(...xy(9.70,15),460,1,.30);o(...xy(9.7,15),30,oak,brown,2.5);dot(9.7,15,'4',moss);
box(8.2,8.1,3.3,1.0,cream,brown,3);box(8.32,8.22,2.65,.76,water,teal,1.7);box(11.1,8.40,.40,.60,fillM,brown,1.8);dot(9.49,8.6,'5');
geo(entry,teal,4.5,'16 9');geo(access.slice(0,4),teal,4.5,'16 9');geo([[24.9,11.4],[27.9,15.2],[27.80,19.8]],wine,3.8,'8 7');
geo([[15.887,-7.009],[16,0]],teal,4.5,'16 9');
geo([[15.78,2.4],[12.26,6.4],[12.26,10.85],[14.65,13.7]],teal,3.5,'7 7');
geo(walk,wine,3.4,'8 7');routeArrows(p=>xy(...p),U);
for(let [x,y,r] of [[15.3,6,-83],[13.63,23,-94],[14.6,27.6,-73],[21,8.53,-51],[12.26,10.92,-90]])arrow(...xy(x,y),r,teal,19);
for(let [x,y,ang] of [[7.94,14.45,-108],[8.84,26.48,-102],[27.80,19.8,-90]])arrow(...xy(x,y),ang,wine,16);
for(let [x,y] of [[16,0],[15,9],[14.5,16],[13.5,24],[15,29]])o(...xy(x,y),5,teal,pale,1.3);
add(`<circle cx="${X(24.9)}" cy="${Y(11.4)}" r="${4.5*U}" fill="none" stroke="${teal}" stroke-width="3.5" stroke-dasharray="14 7"/>`);
line(20.4,11.4,29.4,11.4,teal,2);dot(24.9,13.5,'6');dot(28.9,16.16,'7');
label(15,19,'FIELD LANE');label(27.6,1.7,'PLOTS',ink,18);
dimh(X(14),X(18),Y(-1.2),Y(.3),'4.00');dimh(X(27),X(30.8),Y(14.4),Y(16.2),'3.80');
line(0,0,32,0,ink,2,'12 7');line(0,29,32,29,ink,2,'12 7');
for(let [x,y] of [[9.80,8.55],[21.45,18.50],[29,18.5]])line(15.887,-7.009,x,y,'#9f4f34',2.5,'12 8 3 8');
dimh(X(0),X(32),346,Y(29)-4,'32.00'); label(24.9,11.24,'Ø 9.00  TURN');dot(15.887,-7.009,'R',wine);label(23.8,-6.5,'RIDER   /   +2.30 EYE',wine,19);
l(...xy(16.25,-6.97),...xy(20.84,-6.6),wine,1.8);
label(9.16,20.2,'FOOT',wine,17);label(14.53,26.05,'4.00',teal,18);
label(5,2.8,'FIGS',moss,17);label(23.46,27.71,'HOUSE   +0.26',ink,18);label(11.67,1.38,'−0.30',ink,18);
end();l(1845,244,1845,2160,'#b8bca2',1.8);
g(0,0,'oblique');oblique();end();
l(1927,1202,3127,1202,taupe,1.5);
const ks=[['1','Villa','Stone store beneath the living rooms.'],['2','Byre','Lead the horse in from the yard.'],['3','Gallery','The outside flight climbs beside the store.'],['4','Plane tree','Lift the canopy above the approach.'],['5','Spring','A saddle stop beside the footpath.'],['6','Turning yard','Keep the swept circle free of fixed objects.'],['7','Groom\u2019s ramp','Broad, unstepped access to the byre.'],['8','Kitchen garden','Woven fencing keeps hooves off the beds.']];
for(let j=0;j<8;j++)key(1960+(j%2)*601,1272+Math.floor(j/2)*103,...ks[j]);
l(1927,1676,3127,1676,taupe,1.6);
route('M1944 1734H2029',teal,4,'13 8');arrow(2030,1734,0,teal,17);lb(2054,1743,'Mounted route',22,ink,'start');
route('M2358 1734H2440',wine,3.6,'8 7');lb(2457,1743,'Foot lane',22,ink,'start');
route('M2752 1734H2831',wine,2.7,'12 8 3 8');lb(2848,1743,'View from R',22,ink,'start');
note(1943,1832,'From the trees to the fork',['The track emerges from the woods. Frame the store arch through the gap','between the plane tree and the kitchen beds. Keep branches above 3.60 m on','the mounted route. The cottage doors turn with the 1.60 m foot lane. See sheets 05 and 06.']);
note(1943,2025,'Set-out',['The plot centre is bank (217, −703). Contours follow the model at 0.10 m intervals.','The ridge rises 7.86 m above local zero. The slope under the house varies by only','a few centimetres. A stone base supplies the lift seen from the lane.']);
return finish();
}
function plate2(){
newpage(2,'Villa and byre','Plan and elevation use the same scale. Levels are relative to model datum. Local floor levels are +0.26 and +3.32.',84);
panel(72,259,'A','Yard elevation','Looking up the lane. Store arch, vine shade and two stock bays.');
panel(1722,259,'B','Lane elevation','The stair rises away from the yard to a covered timber gallery.');
panel(72,1204,'C','Ground floor','The divider stops short of the open bays. The dashed red line locates section S on sheet 03.');
panel(1722,1204,'D','Upper floor','The timber stair is the front approach. Section T follows its centre.');
splitRow();splitCol();
g(213,1000,'yard-elevation',.84);south();dimh(0,200,91,47,'2.00');dimh(200,840,91,47,'6.40');dimh(840,1360,91,47,'5.20');dimv(-104,0,-600,-37,'6.00');dimv(1502,0,-405,1411,'4.05');l(845,-405,1410,-405,teal,1.2,'11 9');
floor(897,-600,'+6.26');floor(736,-760,'+7.86');l(520,-760,737,-760,teal,1.5,'9 6');
end();
g(1880,1000,'lane-elevation',.84);west();dimh(0,450,91,46,'4.50  PORCH');dimh(450,960,91,47,'5.10  FLIGHT');dimv(-118,0,-306,-40,'3.06');dimv(-118,-306,-600,-40,'2.94');
dimv(1104,0,-760,1050,'7.60');l(433,-760,1052,-760,teal,1.45,'8 6');
floor(796,-306,'+3.32');l(750,-306,790,-306,teal,1.4,'7 6');end();
note(2867,497,'Roof',['Clay pans at','23.39° over','timber rafters.']);
note(2867,729,'Flight',['18 rises of 0.17','17 treads of 0.30','1.30 clear.']);
const cross=(x,y,angle,t)=>{l(x,y,x+Math.cos(angle)*47,y+Math.sin(angle)*47,wine,3);arrow(x+Math.cos(angle)*47,y+Math.sin(angle)*47,angle*180/Math.PI,wine,15);badge(x,y,t,wine,33)};
g(213,2086,'ground-plan',.84);floorplan(false);dimv(-107,-960,-510,-6,'4.50');dimv(-107,-510,0,24,'5.10');
dimv(1480,-810,-210,1370,'6.00');dimh(200,840,88,7,'6.40');dimh(840,1360,88,7,'5.20');
l(-45,-585,1413,-585,wine,2.5,'21 6 3 6');cross(-45,-585,-Math.PI/2,'S');cross(1413,-585,-Math.PI/2,'S');
end();
g(1880,2086,'upper-plan',.84);floorplan(true);dimv(-110,-960,-510,-5,'4.50');dimv(-110,-510,0,24,'5.10');
dimh(200,840,88,-190,'6.40');dimv(937,-960,-210,853,'7.50');l(100,-65,100,-959,wine,2,'15 9 3 9');cross(100,-957,0,'T');cross(100,-33,0,'T');
end();
note(2752,1354,'Covered porch',['2.00 deep. Open the door','from inside the room. Keep','the top landing clear.']);
note(2752,1548,'Living room',['Boarded floor. The small','masonry hearth stands on a','solid pier in the store below.']);
note(2752,1742,'Service wall',['0.45 rubble base below','0.28 plastered masonry.','Recess timber shutters','into the deep reveals.']);
note(2752,1962,'Horse bays',['2.00 free between plinths.','A groom leads the animal','inside after dismounting.']);
return finish();
}
function plate3(){
newpage(3,'Sections and construction','Hatching shows the elements cut by the section. The dashed line in each cut is the model ground before the low terrace is built.',84);
panel(72,259,'S','Cross section through the store','At Y 22.25, looking uphill. The central post and two masonry walls carry the floor.');
panel(1722,259,'T','Stair and gallery section','At X 19.00, looking into the house. The outside flight is open to the sky.');
panel(72,1204,'C','Rear elevation','The byre appears on the left from the fields. Retain the two high store vents.');
panel(1722,1204,'D','Garden elevation','Across the kitchen beds. Vent slots admit light over the hay.');
splitRow();splitCol();
const seat=(x,w,depth=60)=>{r(x,0,w,depth,cut,ink,2.3);r(x-9,depth-10,w+18,15,cut,ink,2.5)};
const roofShell=()=>{
poly([[150,-600],[520,-760],[890,-600],[890,-576],[520,-736],[150,-576]],cut,ink,3);
l(150,-600,520,-760,rust,6);l(520,-760,890,-600,rust,6);
r(200,-578,640,23,oak,brown,2.5);
for(let x of [211,829]){let m=x-11,M=x+11;poly([[m,-578],[m,-736+Math.abs(520-m)*160/370],[M,-736+Math.abs(520-M)*160/370],[M,-578]],wood,brown,2.4)}
for(let d of [-1,1])brace(520,-577,520+165*d,-659,12);
r(510,-717,20,159,wood,brown,2);r(507,-736,26,22,cut,ink,2.1)};
const natural=(fn,a,b)=>{let t=[];for(let i=a;i<=b;i+=20)t.push(i+' '+n(26-fn(i)*100));route('M'+t.join(' L'),wine,2.8,'12 7')};
g(213,987,'S-cross-section',.84);
r(-28,0,1430,25,'#d8c6a5','none');
r(0,-277,840,277,'#eadfc6','none');r(200,-553,640,248,'#f4ead3','none');r(840,-265,520,265,'#e3d1aa','none');
r(0,-277,45,277,cut,ink,2.7);r(200,-277,45,277,cut,ink,2.7);r(795,-277,45,277,cut,ink,2.7);r(1320,-284,40,284,cut,ink,2.5);
r(0,-306,840,29,cut,ink,2.5);r(0,-306,840,6,oak,brown,1.6);
r(430,-277,80,277,fillM,brown,2);r(430,-421,80,115,fillM,brown,2);r(447,-793,46,372,fillM,brown,2.4);r(441,-810,58,16,cream,brown,2.5);r(444,-378,52,69,ink,brown,2);
r(500,-36,40,36,fillM,ink,2);r(508,-277,24,241,wood,brown,2);brace(520,-221,464,-274,12);brace(520,-221,576,-274,12);
r(200,-555,28,42,cut,ink,2.4);r(812,-555,28,249,cut,ink,2.5);
r(0,-518,18,212,wood,brown,2);r(-15,-537,215,19,oak,brown,1.8);
poly([[-30,-536],[200,-572],[200,-548],[-30,-512]],cut,ink,2.3);l(-30,-536,200,-572,rust,5);
r(0,-405,24,10,oak,brown,1.5);
roofShell();
poly([[840,-405],[1400,-300],[1400,-277],[840,-382]],cut,ink,2.8);l(840,-405,1400,-300,rust,5);
r(840,-382,16,31,oak,brown,1.8);poly([[1320,-286],[1320,-292],[1360,-284.5],[1360,-275],[1320,-275]],oak,brown,2);
r(1094,-122,12,122,wood,brown,2);for(let i=0;i<2;i++)r(1089,-108+i*47,23,11,oak,brown,2);
for(let x of [872,1114]){r(x,-55,184,50,wood,brown,2);r(x-4,-63,192,10,oak,brown,1.6)}
for(let [x,w] of [[0,45],[200,45],[500,40],[795,45],[1320,40]])seat(x,w,36-at(18+(x+w*.5)/100,22.25)*100);
r(0,0,1360,13,cut,ink,2.2);l(-43,0,1404,0,ink,3.5);natural(i=>at(18+i/100,22.25),-36,1390);
dimv(-105,0,-306,-15,'3.06');dimv(-105,-306,-518,-30,'2.12');dimv(1470,0,-300,1410,'3.00');
dimh(200,840,108,72,'6.40');dimh(840,1360,108,72,'5.20');
tag(649,-420,'LIVING',25);tag(331,-111,'STORE',24);tag(1078,-192,'BYRE',24);
floor(920,-555,'+5.81');floor(891,-304,'+3.32');floor(912,-760,'+7.86');l(521,-760,904,-760,teal,1.5,'9 7');
end();
g(1880,987,'T-long-section',.84);
r(-26,0,1100,27,'#d5be98','none');r(0,-277,450,277,'#eadfc6','none');
r(0,-555,750,555,'#efe5cf','none');roofElev(750,230);r(0,-579,750,24,oak,brown,2.3);
win(603,109,54,82,false,false);win(631,412,80,110);win(131,401,78,115);shift(0,-306,()=>door(349,110,207));
r(0,-277,45,277,cut,ink,2.8);r(405,-277,45,277,cut,ink,2.7);
r(0,-306,450,29,cut,ink,2.5);r(0,-306,450,6,oak,brown,1.6);
r(-35,-556.35,520,24,cut,ink,2.6);r(-14,-532,480,14,oak,brown,2.4);l(-35,-556.35,485,-556.35,rust,6);
r(3,-518,16,212,wood,brown,2);r(0,-404,22,9,oak,brown,1.4);
stairProfile();for(let [x,w] of [[0,45],[405,45],[938,32]])seat(x,w,36-at(19,26-(x+w*.5)/100)*100);
r(0,0,1068,13,cut,ink,2.2);l(-42,0,1080,0,ink,3.5);natural(i=>at(19,26-i/100),-35,1080);
dimh(0,450,108,72,'4.50');dimh(450,960,108,72,'5.10');
dimv(-110,0,-306,-14,'3.06');dimv(-110,-306,-518,-36,'2.12');floor(796,-306,'+3.32');floor(972,0,'+0.26');floor(813,-600,'+6.26');
tag(230,-124,'COOL STORE',25);
end();
note(2825,472,'Landing',['The roof projects','0.35 past the lip.','Allow 2.12 under','the carrying beam.']);
note(2825,705,'At the foot',['Use a level apron.','The turn remains','clear of the stair.']);
g(213,2010,'rear-elevation',.84);
north();dimh(0,520,91,39,'5.20');dimh(520,1160,91,39,'6.40');dimh(1160,1360,91,39,'2.00');
dimv(-104,0,-300,-47,'3.00');dimv(1500,0,-600,1395,'6.00');l(1214,-600,1390,-600,teal,1.4,'9 7');
floor(335,-405,'+4.31');l(336,-405,517,-405,teal,1.3,'7 5');
end();
g(1977,2010,'outer-elevation',.84);east();
dimh(0,600,91,39,'6.00');dimh(600,750,91,39,'1.50');dimv(-277,0,-300,-181,'3.00');l(-180,-300,-41,-300,teal,1.4,'9 7');dimv(919,0,-600,806,'6.00');
floor(770,-405,'+4.31');l(635,-405,763,-405,teal,1.3,'7 5');end();
note(2844,1421,'Clay tiles',['Short overlapping','runs. The byre roof','falls 1.05 across','5.60 to its drip.']);
note(2844,1706,'Air and light',['High slits light','the stalls. Upper','windows sit above','the low roof.']);
return finish();
}
function plate4(){
newpage(4,'Water, neighbours and the ride','Dimensions are in metres. These are drawing clearances for review. Rider reach, turning and sightlines still require in-world checks.',125,3,'SECTIONS A + B   /   METRES');
panel(73,257,'A','The stopping place','Looking uphill at Y 8.60. The tree behind the trough is shown in projection.');
panel(2110,257,'B','Rider scale','Allow branches to pass above both the spring stop and the through lane.');
panel(73,1196,'C','The three door gables','Unfolded elevations facing each door squarely. The bearings are measured from +X. Use sheet 06 for their positions.');
panel(2110,1196,'D','Lower yard and byre','A gentle fall drains the working surface away from the byre entrance.');
splitRow();l(2030,225,2030,2174,taupe,1.6);
const scaleA=125,origin=207,y0=897,xx=x=>origin+(x-5)*scaleA,zz=z=>y0-z*scaleA;
const riderBack=()=>{p('M-23 -143Q-47 -117 -34 -88L-20 -62L-24 -17L-28 0H-13L-10 -22L-9 -57L-4 -86L10 -87L13 -60L10 -16L8 0H23L21 -52L30 -81Q47 -109 24 -145Z','#915832',brown,2.1);
p('M-18 -120Q-20 -141 -4 -187L-14 -202L-10 -211L-1 -199L12 -210L18 -192L18 -113Z','#89502e',brown,1.9);
p('M-1 -131Q17 -137 12 -100Q5 -57 14 -32L4 -16L-3 -24L-9 -13Q-10 -50 -15 -74Q-21 -111 -1 -131Z','#352d26',brown,1.9);
p('M-28 -146Q-42 -127 -42 -109L-42 -77L-33 -77L-26 -118L0 -142L28 -119L34 -80L45 -79L39 -119Q38 -148 20 -152Z','#654029',brown,1.8);
p('M-28 -203Q-36 -196 -28 -177L-32 -137Q-4 -124 34 -138Q20 -176 24 -202Q16 -211 0 -211Q-11 -212 -28 -203Z','#a04f32',brown,2.3);
p('M2 -232Q-12 -241 -15 -224L-9 -208Q4 -201 10 -215L12 -228Z','#cd9264',brown,1.7);
p('M-15 -221Q-19 -248 1 -242Q17 -243 15 -224L7 -214L-12 -213Z',ink,brown,2);
p('M-21 -194Q-43 -177 -45 -172L-60 -161','none',brown,14);p('M-21 -194Q-43 -177 -45 -172L-60 -161','none','#a04f32',10);
o(-62,-160,5,'#dbab73',brown,1.6);p('M18 -196Q43 -167 29 -152','none',rust,11);
p('M-12 -191L-22 -142M10 -190L21 -141M-22 -167Q-2 -158 25 -166','none','#d88c58',2.2)};
const walker=(x,y,s=1)=>{g(x,y,'',s);
p('M-10 -20L-7 -3L-20 0H-1L4 -23L9 -3L4 -1H20L15 -28Z',brown,brown,2);
p('M-13 -138Q-23 -130 -17 -104L-32 -18Q0 -7 31 -18L16 -103Q20 -134 13 -138L0 -145Z','#516b6b',ink,2.2);
p('M10 -131L28 -94L10 -85M-14 -131L-30 -99L-9 -91','none',ink,11);
o(1,-151,13,'#b97c46',brown,1.4);p('M-15 -132Q-21 -171 0 -170Q25 -170 19 -138L10 -156L-5 -158L-7 -146L5 -130Q-10 -126 -15 -132Z',cream,brown,1.5);
r(-16,-102,32,7,rust,brown,1.2);end()};
g(0,0,'spring-section');
let proj=(x,z)=>[xx(x),zz(z)];
add('<g opacity=".42">');
p(`M${xx(8.55)} ${zz(.09)}Q${xx(9.25)} ${zz(.55)} ${xx(9.12)} ${zz(2.3)}L${xx(8.86)} ${zz(3.55)}Q${xx(7.1)} ${zz(3.85)} ${xx(6.2)} ${zz(4.5)}L${xx(7)} ${zz(4.4)}L${xx(9.1)} ${zz(4.0)}L${xx(8.85)} ${zz(4.55)}L${xx(10.6)} ${zz(4.53)}L${xx(10.15)} ${zz(3.82)}L${xx(12.7)} ${zz(4.29)}L${xx(14.1)} ${zz(4.50)}L${xx(13)} ${zz(4.04)}L${xx(10.44)} ${zz(3.5)}Q${xx(10.25)} ${zz(1.2)} ${xx(10.69)} ${zz(.09)}Z`,'#b19363',brown,2);
for(let j=0;j<7;j++){let x=xx(9.32+j*.135);p('M'+x+' '+zz(.23)+' q'+(-16+6*j)+' -99 '+(-15+4*j)+' -263 t'+(-16+6*j)+' -166','none',j%2?cream:'#906648',j%2?7:5)}
for(let j=0;j<6;j++){let d=j%2?1:-1; p('M'+xx(9.65)+' '+zz(3.21+.14*j)+' q'+(d*(120+j*21))+' -'+(84-j*9)+' '+d*(406+j*17)+' -'+(85-j*6),'none','#946d3b',16-j)}
for(let i=0;i<21;i++){let x=5.02+i*.473,y=4.115+.08*Math.sin(i*1.7)+.04*Math.cos(i*3.7); for(let j=0;j<7;j++){let p=j*6.283/7;ellipse(xx(x)+34*Math.cos(p),zz(y)+25*Math.sin(p),25+8*Math.cos(j),26+9*Math.sin(j*3.7),j%2?'#96a35b':'#c1bd69','none',1)}ellipse(xx(x),zz(y),43,31,i%3?'#a2a755':'#bac17a','none');for(let j=0;j<13;j++){let u=xx(x)+41*Math.cos(j*1.87),v=zz(y)+32*Math.sin(j*.74);p('M'+u+' '+v+' q-4 -14 18 -13q-1 16 -18 13Z',j%3?'#77874d':'#d6c85c','none')}}
end();
const surf=issue.spring.profile_XZ;
poly([...surf.map(k=>proj(...k)),proj(18.4,-.36),proj(4.65,-.36)],'url(#cut)',ink,2);
let grd=[];for(let x=4.7;x<18.4;x+=.2)grd.push(proj(x,at(x,8.6)));
route('M'+grd.map(k=>k.map(n).join(' ')).join(' L'),wine,1.35,'8 5');
g(xx(8.2),zz(.12),'trough',1.25);
r(0,-66,330,66,fillM,brown,2);
r(12,-55,266,36,'#86b4b0',teal,1.8);
r(0,-66,330,10,cream,brown,2);r(0,-16,330,16,'#bbab86',brown,1.6);
r(290,-166,40,100,fillM,brown,2.2);r(285,-175,50,10,cream,brown,2.2);
p('M309 -128H263Q257 -128 257 -116','none',brown,7);
p('M257 -115Q243 -99 242 -65','none',water,4);
l(330,-156,344,-156,brown,5);p('M344 -154L339 -128Q326 -122 338 -113Q354 -108 353 -119Q351 -125 343 -127Z',oak,brown,1.8);end();
g(xx(12.26),zz(.06),'drinking-rider',1.25);riderBack();end();
const c1=CC[0],wallAt=extra=>c1.door[0]+(c1.door[1]-8.60)*Math.tan(c1.yaw*Math.PI/180)+extra/c1.dir[0];
const h1=q=>c1.z+c1.peak-Math.abs(rotDeg(pminus([q,8.6],c1.centre),-c1.yaw)[1])*(c1.peak-2.74)/(c1.B+.36);
let xf=wallAt(0),xr=wallAt(.36),xb=wallAt(-.36);
poly([proj(xb,-.31),proj(xf,-.31),proj(xf,h1(xf)-.22),proj(xb,h1(xb)-.22)],cut,ink,2.4);
poly([proj(4.65,h1(4.65)),proj(xr,h1(xr)),proj(xr,h1(xr)-.24),proj(4.65,h1(4.65)-.24)],terra,brown,2.5);
r(xx(4.65),zz(.21),xx(xb)-xx(4.65),17,cut,ink,2.1);
l(xx(xf),zz(2.71),xx(wallAt(.86)),zz(2.51),oak,12);l(xx(xf),zz(2.72),xx(wallAt(.86)),zz(2.53),brass,5);
lb(xx(5.15),zz(1.43),'C1',22,wine);walker(xx(7.16),zz(.129),1.25);
l(xx(13.04),zz(3.56),xx(17.04),zz(3.56),teal,2,'8 7');for(let x of [13.04,17.04])l(xx(x),zz(3.56),xx(x),zz(-.08),teal,2,'9 7');
dimv(xx(17.56),zz(-.04),zz(3.56),xx(17.04),'3.60  KEEP CLEAR');
tag(xx(15.04),zz(1.80),'THROUGH LANE',24);tag(xx(15.04),zz(1.44),'4.00 × 3.60',24);
dimh(xx(6.36),xx(7.96),1005,957,'1.60');dimh(xx(8.2),xx(11.50),1005,957,'3.30');
dimh(xx(13.04),xx(17.04),1005,957,'4.00');
dimh(xx(11.64),xx(12.26),513,zz(1.70),'0.62');
floor(xx(8.32),zz(.78),'+0.78');floor(xx(10.05),zz(1.68),'+1.68');l(xx(10.72),zz(1.68),xx(11.06),zz(1.68),teal,1.6);
lb(xx(7.16),1063,'On foot',24,ink);lb(xx(9.85),1063,'Limestone trough',24,ink);lb(xx(15.04),1063,'On horseback',24,ink);
end();
g(0,0,'mounted-profile');
const hx=2500,hy=898;
g(hx,hy,'horse-rider-profile',1.25);horse(0,0,1,true);end();
l(2195,hy,2761,hy,ink,3);dimv(2176,hy,hy-302.5,2212,'2.42');l(2210,hy-302.5,2485,hy-302.5,teal,1.4,'5 5');
dimv(2730,hy,hy-185,2680,'1.48');l(2463,hy-185,2680,hy-185,teal,1.4,'5 5');l(2268,hy-258,2359,hy-258,teal,1.75);l(2359,hy-258,2426,hy-287.5,teal,1.75);l(2426,hy-287.5,2492,hy-287.5,teal,1.75);lb(2268,hy-268,'EYE 2.30',20,teal,'start');
l(2194,hy-450,2775,hy-450,teal,2.2,'10 6');tag(2488,hy-450,'3.60  CANOPY',21);
note(2810,428,'At the spring',['Stand beside the','pier. The wooden','cup hangs on the','rider\u2019s left.']);
note(2810,655,'Reach',['The grip is 0.62','from the saddle','centreline. Check','the reach pose','on horseback.']);
lb(2150,992,'The trough serves a horse or a visitor on foot.',24,ink,'start');txt(2150,1032,'Keep the hanging cup outside the water. Leave the through lane open.',22,muted);end();
g(0,0,'cottages');
ruler(99,1305,82,4,'METRES   /   C');ruler(2145,1305,78,4,'METRES   /   D');
const cott=(y,w,z,idx,h)=>{const xo=215+(y-8.5)*82,yo=1810-z*82;g(xo,yo,'house-'+idx,.82);
r(0,-256,w,256,'url(#lime)',ink,2.7);r(0,-97,w,97,fillM,ink,2.3);
r(0,-110,w,12,'url(#brick)',rust,1.2);
r(-17,-274,w+34,22,oak,brown,2);poly([[-36,-274],[w/2,-h],[w+36,-274]],fillU,brown,2.4);
poly([[-36,-274],[w/2,-h],[w+36,-274],[w+36,-255],[w/2,-h+20],[-36,-255]],terra,brown,2.5);
l(-36,-274,w/2,-h,rust,5);l(w/2,-h,w+36,-274,rust,5);win(w/2,h-87,43,41,false,false);
door(w/2,98,201);win(w*.19,104,70,90,true,false);win(w*.81,104,70,90,true,false);
poly([[w/2-75,-242],[w/2+75,-242],[w/2+83,-226],[w/2-83,-226]],'#c49c5e',brown,2);
for(let i=0;i<15;i++)l(w/2-74+i*10,-239,w/2-78+i*10,-222+Math.sin(i*2)*3,'#ab7b40',3.2);
r(0,0,w,(1853-yo)/.82,fillM,brown,2.2);end();
let build=CC[idx-1],lo=xo-37,hi=xo+w*.82+37;
let lip=[];for(let x=lo;x<=hi;x+=4){let v=(x-xo)/82-build.B;const raw=at(...build.local(build.L,v));lip.push([x,1810-82*raw])}
poly([...lip,[hi,1854],[lo,1854]],cut,ink,2.2);
l(xo+w*.41-42,yo,xo+w*.41+42,yo,oak,6);
dimh(xo,xo+w*.82,1915,1855,(w/100).toFixed(2));lb(xo+.41*w,1965,'C'+idx+'   /   '+inkAngle(build.yaw)+'   /   FLOOR '+val(z),21,wine);
};
for(let [j,c] of CC.entries())cott([8.5,16.65,24.05][j],Math.round(c.width*100),c.z,j+1,Math.round(c.peak*100));
note(121,2044,'The cottage thresholds',['Each shaded doorway opens inwards. The section at Y 8.60 passes the corner of C1, where the walking route sits','beneath the roof edge. Raise the shade braces there. The hatched strips follow the model ground below each sill.']);
end();
g(0,0,'byre-ramp');
const ax=y=>2170+(y-6.9)*78,az=z=>1801-78*z;
let profile=[[6.9,-.20],[15.5,-.04],[18.5,.26]];
poly([...profile.map(([u,v])=>[ax(u),az(v)]),[ax(18.5),az(-.61)],[ax(6.9),az(-.61)]],cut,ink,2.7);
let pts=[];for(let y=6.9;y<18.52;y+=.2)pts.push([ax(y),az(at(28.9,y))]);route('M'+pts.map(q=>q.map(n).join(' ')).join(' L'),wine,2.7,'13 6');
dimh(ax(6.9),ax(15.50),1897,1853,'8.60');dimh(ax(15.50),ax(18.5),1897,1853,'3.00');
floor(ax(7),az(-.20),'−0.20');floor(ax(14.5),az(-.04),'−0.04');floor(ax(17),az(.26),'+0.26');
g(ax(11.2),az(-.12),'led-horse',.78);add('<g transform="rotate(-1.066)">');horse(0,0,1,false);end();end();walker(ax(9.12),az(-.16),.78);
r(ax(18.5),az(2.91),11,2.65*78,wood,brown,2.2);
r(ax(18.15),az(3.10),.5*78,.19*78,oak,brown,2.1);
dimv(2978,az(.26),az(2.91),ax(18.5),'2.65');
l(ax(14.1),az(.015),ax(12.95),az(.015),teal,2.4);arrow(ax(12.95),az(.015),180,teal,14);
p('M'+ax(13.59)+' '+az(.015)+'v-153l47 -38h168','none',teal,2);lb(ax(13.59)+50,az(.015)-202,'1.86% TO VERGE',21,teal,'start');
note(2142,2006,'From saddle to stable',['Dismount in the turning yard. Lead the animal along the 3.80 wide ramp,','which rises 0.30 in 3.00. The first bay is for the horse, the next for hay.','Keep the edge stones outside the turn and the ramp.']);
end();
return finish();
}
function plate5(){
newpage(5,'Three gables at the spring','Views follow the measured roofs and the two recorded saddle positions. Check the final branches and shutters in the assembled scene.',38,5,'PLANS   /   METRES');
panel(80,260,'A','Earlier plan','Three parallel door gables.');
panel(705,260,'B','Revised plan','Each door follows the way people arrive.');
panel(1377,260,'C','From the foot of the lane','Pedestrian eye 1.62 m above the track at X 15.60, Y 1.40. The spring lies just in front of C1.');
const scale=38;
const miniature=(x0,y0,before)=>{
 const F=([x,y])=>[x0+x*scale,y0+(29-y)*scale];
 patchPlot(x0,y0,15.5*scale,25.8*scale,before?'first-plan':'second-plan');
 r(x0,y0,15.5*scale,25.8*scale,'url(#field)',ink,2);
 let walk=before?baseline.circulation.foot_lane.centre_XY:P.walk;
 for(let [route,width] of [[entry,4],[walk,1.6],[issue.circulation.water_stop.centre_XY,1.2]]){
   traceLine(route,F,'#bfad86',width*scale+3);traceLine(route,F,'url(#soil)',width*scale);
 }
 for(let c of (before?OLD:CC)){
  if(before)traceLine([c.door,[c.door[0]+1.74,c.door[1]]],F,'#ead5ad',scale*1.2)
 }
 if(!before)routeLinks(F,scale);
 for(let c of (before?OLD:CC))roofMap(c,F,scale,"roof",false);
 basinMap(F,scale);
 for(let p of [[10.1,27.3],before?[2,15.6]:P.fruit,[1.9,5.3]])tree(...F(p),68,p[0],.9);
 tree(...F(plane),scale*9.58,1,.25);o(...F(plane),scale*.625,oak,brown,2);
 traceLine(walk,F,wine,3.5,'11 7');traceLine(entry,F,teal,3.7,'12 7');
 if(!before)routeArrows(F,scale);
 for(let c of before?OLD:CC){let a=F(c.centre),b=F(c.door);l(...a,...b,cream,2.6);badge(...a,c.key,wine,45);arrow(...b,-c.yaw,cream,17)}
 end();r(x0,y0,15.5*scale,25.8*scale,'none',ink,2);
};
miniature(80,354,true);miniature(705,354,false);
l(1334,236,1334,2173,taupe,1.6);
streetView(1377,354,1740,980,views.foot,P.look_degrees_from_Y,P.fov,'eye-walk');
panel(80,1440,'D','Why the houses turn','Each roof ridge follows its own doorway. The farm and spring stay in place.');
const turns=[
['C1','The water stop','The threshold faces the stone basin. Move the bench around the','corner to keep the 1.60 m walking route clear.'],
['C2','A sheltered work area','The doorway opens onto 2.10 × 2.00 m of firm ground shared with','the lower house. Narrow stone channels take roof water west.'],
['C3','The orchard bend','The last house turns towards the path as it passes the fruit tree.','A wedge of the old boundary is still wide enough for herbs.']
];
for(let i=0;i<3;i++){
 let y=1558+i*186;let [key,head,u,v]=turns[i];
 badge(127,y+20,key,wine,61);lb(204,y+27,inkAngle(CC[i].yaw),33,teal,'start');
 serif(350,y+10,head,34);txt(350,y+56,u,25,muted);txt(350,y+91,v,25,muted);
 if(i!==2)l(92,y+136,1245,y+136,taupe,1.2)
}
panel(1377,1440,'E','The reveal from horseback','The same gables from the two woodland cameras. The crops isolate the cottages and the plane tree.');
streetView(1377,1532,851,361,views.saddle522,-21,26,'far-saddle',false);
streetView(2267,1532,850,361,views.rideR,-28.75,38.5,'near-saddle',false);
note(1384,1972,'Beneath the trees',['The C2 gable clears the nearest roof by 0.47 m. The plane','trunk hides the far peak at this point in the ride.']);
note(2271,1972,'At the clearing',['The gap over the nearest roof grows to 0.72 m. The far','gable starts to clear the right side of the trunk.']);
return finish();
}
function plate6(){
newpage(6,'Cottage plots and doorways','Local metres. Thin red lines trace the roof drips. Left and right corners follow each house as it turns. The original woodland border is fixed.',76,5,'PLOT   /   METRES');
panel(77,256,'A','The lane at the spring','Door centres lead to the 1.60 m footpath. The green dashes mark the mounted lane.');
const left=154,top=365,U=76,pw=U*15.45,ph=U*23.25,site=([x,y])=>[left+x*U,top+(29-y)*U];
patchPlot(left,top,pw,ph,'local-plan');r(left,top,pw,ph,'url(#field)','none');
for(let x=0;x<16;x++)traceLine([[x,5.75],[x,29]],site,x%2===0?'#c1c5a1':'#d5d8b7',1.3,'8 7');
for(let y=6;y<=29;y++)traceLine([[0,y],[15.45,y]],site,y%2===0?'#c1c5a1':'#d5d8b7',1.3,'8 7');
for(let [line,width] of [[entry,4],[P.walk,1.6],[issue.circulation.water_stop.centre_XY,1.2]]){
  traceLine(line,site,'#bba986',width*U+3);traceLine(line,site,'url(#soil)',width*U)
}
routeLinks(site,U,true);
for(let x of [P.fruit,[10.1,27.3]])tree(...site(x),U*1.84,x[0],.92);
tree(...site(plane),U*9.58,1,.19);o(...site(plane),U*.625,oak,brown,2.6);o(...site(plane),U*.48,'none',cream,1.3);
basinMap(site,U);
for(let c of CC)roofMap(c,site,U,'wall');
traceLine(entry,site,teal,4.1,'13 9');traceLine(issue.circulation.water_stop.centre_XY,site,teal,3.7,'9 6');
traceLine(P.walk,site,wine,3.7,'11 6');routeArrows(site,U);
for(let j of [2,6,11,14,18]){let a=site(P.walk[j-1]),b=site(P.walk[j]);arrow(...b,Math.atan2(b[1]-a[1],b[0]-a[0])*180/Math.PI,wine,19)}
for(let c of CC)for(let x of c.wall)o(...site(x),4,brown,pale,1.2);
const label=(x,y,t,c=teal,sz=19)=>tag(...site([x,y]),t,sz,c);
label(11.85,26.9,'ORCHARD',moss);
label(11.92,22.44,'HERBS',moss);traceLine([[7.08,21.83],[9.92,22.52],[11.02,22.52]],site,moss,1.65);o(...site([7.08,21.83]),4,moss);
label(11.72,19.63,'1.60  FOOT',wine);traceLine([[9.25,19.7],[10.52,19.7]],site,wine,1.5);
label(11.93,16.17,'PLANE',brown);traceLine([[10.2,15],[10.67,16.24],[11.16,16.24]],site,brown,1.5);
label(5.89,13.80,'WORK',brown,17);
label(9.40,8.50,'SPRING',teal,18);label(12.57,6.86,'STOP');
label(14.72,13.75,'RIDE',teal,18);
end();r(left,top,pw,ph,'none',ink,2.3);
for(let x=0;x<=14;x+=2){let [u]=site([x,29]);lb(u,top-13,x,19,muted);l(u,top-9,u,top,muted,1.4)}
for(let y=6;y<=28;y+=2){let [,v]=site([0,y]);lb(left-26,v+7,y,19,muted);l(left-9,v,left,v,muted,1.4)}
l(1380,236,1380,2176,taupe,1.7);
const x0=1436,xe=3125;
const table=(top,cols,labels,rows,h=65)=>{
  let w=xe-x0;
  r(x0,top,w,49,'#e1e8cf','none');
  for(let [i,h0] of labels.entries())lb(x0+cols[i],top+31,h0,20,teal,'start');
  rows.forEach((row,k)=>{
    for(let [i,v] of row.entries())txt(x0+cols[i],top+44+(k+.69)*h,v,24,i===0?wine:ink,'start',i===0?700:400);
    l(x0,top+49+(k+1)*h,xe,top+49+(k+1)*h,taupe,1.15)
  })
};
const fmt=pt=>pt.map(v=>v.toFixed(2)).join(' , ');
let rows=CC.map(c=>[c.key,fmt(c.v1pivot),fmt(c.centre),inkAngle(c.yaw),val(c.z),fmt(c.door),val(c.z+c.peak)]);
panel(x0,256,'B','Transfer the three houses','Turn about the wall centre, seen from above. Positive angles turn from +X towards +Y.');
table(347,[18,144,463,768,914,1099,1496],['House','First centre','New centre','Yaw','Floor Z','Door X , Y','Ridge Z'],rows);
txt(x0+6,658,'Move each floor centre to the new coordinates. Rotate the walls, roof, door frames and contents as a single unit.',24,muted);
txt(x0+6,696,'Keep the local lengths and right angles. The full schedule includes the pivot coordinates and translation vectors.',24,muted);
l(x0,744,xe,744,taupe,1.5);
panel(x0,813,'C','Wall corners and grade','A–D give source ground levels. B and C flank the door. The line of the footpath stays at natural grade.');
let cuts=CC.map(c=>{let f=issue.features[c.key],s=f.vertical_section;return [c.key,...f.source_corners_Z.map(v=>(v>=0?'+':'−')+Math.abs(v).toFixed(3)),val(s.footing_Z),s.minimum_embed_with_mesh_allowance.toFixed(3),f.min_edge_spare_after_allowance.toFixed(3)]});
table(910,[18,157,337,517,697,878,1163,1424],['House','A','B','C','D','Footing Z','Min. embed','Roof to edge'],cuts);
txt(x0+6,1210,'The minimum embed allows 0.044 m for variation in the baked terrain. Keep the full 0.52 m wall depth below each sill.',24,muted);
txt(x0+6,1250,'Roof margins include an extra 0.08 m beyond the nominal 0.36 m overhang for individual tile tips.',24,muted);
l(x0,1301,xe,1301,taupe,1.5);
panel(x0,1371,'D','From each threshold to the lane','Each door opens inwards. Use a 1.20 m link with a 0.98 m clear door and 2.01 m clear height.');
let joints=CC.map(c=>{let k=issue.circulation.threshold_links[c.key],j=k.finished_XYZ.at(-1);return [c.key,fmt(j.slice(0,2)),val(j[2]),k.run.toFixed(3),k.rise_to_sill.toFixed(3),k.percent.toFixed(2)+'%',issue.features[c.key].site_margins.to_foot_lane_wall.toFixed(3)]});
table(1465,[18,159,489,702,939,1190,1416],['House','Lane X , Y','Lane Z','Run','Rise to sill','Grade','Lane to wall'],joints);
note(x0+5,1804,'Inside the bend',['Keep 2.10 × 2.00 m of hard ground open in front of C2.','The door path crosses this shared working space.','A low herb bed fills the wedge above the bench.']);
note(2290,1804,'Under the eaves',['C1 shades a part of the footway. Raise the two stays','for 2.20 m of headroom. Keep the 3.60 m mounted','clearance at the spring and along the field lane.']);
l(x0,1960,xe,1960,taupe,1.35);
for(let [j,line] of [[0,'Stone drains fall to the western verge.'],[1,'House walls are 0.36 m thick.'],[2,'Keep the eaves separate.']]){
 let x=x0+[10,674,1236][j];l(x,2020,x+63,2020,[teal,ink,wine][j],j===1?8:3.6,j===2?'8 6':'');txt(x+83,2029,line,22,muted)
}
txt(x0+8,2111,'Clear gaps between nominal roof drips are 0.78 m at C1–C2 and 0.71 m at C2–C3. Drain the two sides of C2 separately.',24,ink);
return finish();
}
const draw=[null,plate1,plate2,plate3,plate4,plate5,plate6],requested=process.argv.slice(2).map(Number);
for(let idx of (requested.length?requested:[1,2,3,4,5,6])){out.length=0;const xml=draw[idx]();if(xml.split('</svg>').length!==2||/(undefined|NaN|Infinity)/.test(xml))throw Error('Invalid image '+idx);write(names[idx]+'.svg',xml);console.log('Drawn',names[idx]);}
write('Dimensions.json',JSON.stringify(issue,null,2)+'\n');

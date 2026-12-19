"""Generate a searchable local atlas and a machine-readable site register."""
import json
from pathlib import Path
import sys

from landmark_sites import geography, reservations


def atlas():
    """No network, artist workstation paths, or editor dependencies."""
    geo = geography()
    sys.path.insert(0,str(geo.SRC))
    try:
        from relief import europe, asian
    finally:
        sys.path.pop(0)
    return dict(sites=reservations(),
                shores=[list(a.exterior.coords) for a in (europe,asian)],
                walls=list(geo.city.exterior.coords),roads=[r for _,r in geo.main_routes],
                yaw=geo.hs_axis)


PAGE = '''<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Constantinople · Landmark atlas · 1150</title>
<style>
*{box-sizing:border-box}
:root{font:15px/1.45 "Segoe UI",sans-serif;color:#2f3330;background:#f8f3e8;--rule:#d7cbb8;--green:#13484a;--ink:#193c3d}
body{margin:0;height:100dvh;display:flex;flex-direction:column}
h1,h2,h3,p{margin:0}
header{padding:16px 23px;display:flex;align-items:center;gap:18px;justify-content:space-between;color:#f9eacf;background:#193b3d}
h1,h2{font-family:Georgia,serif;font-weight:normal;letter-spacing:-.35px}
h1{font-size:26px;line-height:1.15}
h2{font-size:24px;color:var(--ink);line-height:1.12;margin:6px 0 7px}
h3,.cap{font-weight:650;letter-spacing:1.6px;text-transform:uppercase;font-size:11px}
header .cap{color:#e8bf83;margin-bottom:4px}
nav{display:flex;gap:6px;flex-wrap:wrap}
button,input,select{font:inherit;color:inherit}
button{cursor:pointer}
button:focus-visible,input:focus-visible,select:focus-visible{outline:3px solid #d99437;outline-offset:-2px}
button{border:1px solid #c4b497;background:#fcf9f0;padding:7px 11px;border-radius:4px}
nav button{font-size:14px;color:#fff1df;background:#ffffff07;border-color:#c3ccc050}
nav button:hover,nav button[aria-pressed=true]{background:#f1ddba;color:var(--ink)}
main{display:grid;grid-template-columns:minmax(0,1fr) 348px;flex:1;min-height:0}
#view{position:relative;overflow:hidden;isolation:isolate;background:#bcd2d3}
canvas{touch-action:none;display:block;height:100%;width:100%;cursor:grab}
canvas:active{cursor:grabbing}
#zoom{position:absolute;right:12px;top:14px;display:flex;gap:3px;flex-direction:column}
#zoom button{width:36px;height:36px;padding:0;color:var(--ink);font-size:20px}
#zoom button:hover{background:white}
#legend{display:flex;gap:7px 15px;flex-wrap:wrap;position:absolute;bottom:12px;left:12px;right:12px;width:fit-content;background:#fffaf0ec;border:1px solid #96836c77;border-radius:4px;padding:8px 11px;font-size:12px;box-shadow:0 2px 9px #1926160f;pointer-events:none}
#legend span{white-space:nowrap}
i{display:inline-block;width:9px;height:9px;border-radius:50%;background:var(--tone);margin-right:6px}
#hint{position:absolute;left:12px;top:12px;font-size:12px;padding:7px 10px;border-radius:4px;background:#fffaf0db;pointer-events:none}
#bar{border:solid #404741;border-width:0 1px 3px;text-align:center;font-size:11px;display:block}
aside{display:flex;flex-direction:column;min-height:0;background:#fffbf2;border-left:1px solid var(--rule)}
section#details{padding:17px 20px 15px;border-bottom:1px solid var(--rule);background:#faf2e2}
#status{font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:1.1px}
#period{font-size:13px;color:#6b5541}
#support{font-size:14px;margin:9px 0 10px}
#ratings{font-size:13px;font-weight:600;border-top:1px solid var(--rule);padding-top:9px}
#coordinates,#source{font:12px/1.5 Consolas,monospace;color:#5f5341;overflow-wrap:anywhere}
#controls{padding:12px 16px 8px}
input,select{width:100%;border:1px solid var(--rule);border-radius:4px;background:white;padding:6px 9px;margin-bottom:6px}
h3{letter-spacing:1.15px;color:#655b4b}
#list{min-height:0;flex:1;overflow:auto;padding:0 10px 5px}
#list button{display:flex;width:100%;text-align:left;align-items:center;border:0;border-radius:3px;background:none;padding:6px 9px;gap:4px;font-size:14px}
#list i{flex:0 0 9px}
#list button:hover{background:#eee8da}
#list button[aria-current=true]{color:#113b40;background:#dce9e3;font-weight:650}
#list small{margin-left:auto;color:#7f7463}
footer{padding:8px 18px;line-height:1.4;font-size:12px;border-top:1px solid var(--rule);color:#5b5348}
@media(max-width:900px){main{grid-template-columns:minmax(0,1fr) 300px}header{padding:12px}h1{font-size:22px}#support{font-size:13px}}
@media(max-width:690px){body{height:auto}header{display:block;padding:13px 15px}nav{margin-top:10px}nav button{padding:6px;font-size:13px}main{display:block}#view{height:51dvh;min-height:350px}#legend{font-size:11px;gap:3px 11px;left:6px;right:6px;bottom:6px}aside{height:auto}#list{max-height:44dvh;flex:auto}}
</style></head>
<body>
<header><div><div class="cap">Constantinople · c. 1150</div><h1>Landmark atlas</h1></div>
<nav><button data-preset="first">First district</button><button data-preset="horn">Golden Horn</button><button data-preset="town">Whole peninsula</button></nav></header>
<main>
<div id="view">
<canvas id="map" role="img" aria-label="North-up map of historical locations and protected land" tabindex="0"></canvas>
<div id="hint"><span id="bar"></span></div>
<div id="zoom"><button aria-label="Zoom in" id="plus">+</button><button aria-label="Zoom out" id="minus">−</button><button aria-label="Centre on selection" title="Centre on selection" id="focus">◎</button></div>
<div id="legend"></div>
</div>
<aside>
<section id="details" aria-live="polite">
<div id="status"></div><h2 id="name"></h2><p id="period"></p><p id="support"></p>
<div id="ratings"></div><div id="coordinates"></div><div id="source"></div></section>
<div id="controls"><input id="find" type="search" autocomplete="off" aria-label="Find a site" placeholder="Find a site or a source ID">
<select id="filter" aria-label="Filter by treatment"><option value="">All areas</option><option value="new">New scenic work</option></select>
<h3 id="count"></h3></div>
<div id="list"></div>
</aside></main>
<footer>Dots show map anchors. Outlines protect space for future work. The new scenery has no walking or climbing surfaces. Positions in metres use the game's church axes. A is direct evidence, B strongly supported, C analogy, D artistic and E speculative. City study and Wikidata (CC0).</footer>
<script id="registry" type="application/json">__REGISTRY__</script>
<script>
"use strict";
const data=JSON.parse(document.getElementById("registry").textContent);
const $=id=>document.getElementById(id);
const canvas=$("map"),ctx=canvas.getContext("2d");
const rad=data.yaw*Math.PI/180, ca=Math.cos(rad),sa=Math.sin(rad);
const north=([x,y])=>[ca*x-sa*y,sa*x+ca*y];
const styles={
 "scenic study":["#9d3427","Scenic study"],
 "scenic proxy":["#a36512","Scenic proxy"],
 "existing district":["#386852","In district"],
 "existing scenic":["#19617c","Existing scenery"],
 "later, toggleable":["#7d4e99","Later comparison"],
 "footprint only":["#796c59","Space held"]
};
for(const [key,[tone,title]] of Object.entries(styles)){
 const el=document.createElement("span");
 el.style.setProperty("--tone",tone);el.innerHTML="<i></i>"+title;$("legend").append(el);
 $("filter").add(new Option(title,key));
}
const rows=data.sites.map(d=>{
 const line=d.polygon.map(north),xy=north(d.centre);
 const area=(d.extent[2]-d.extent[0])*(d.extent[3]-d.extent[1]);
 return {...d,line,xy,area,tone:styles[d.representation][0]};
});
const byId=Object.fromEntries(rows.map(r=>[r.id,r]));
const featured=["sophia","hippodrome","eirene","constantine","palace","milion","senate","chalke","kastellion","galata-tower","valens","sergios","apostles","pantokrator","golden-gate","blachernae","mangana-gate","george","goths","theodosius","stoudios","chora","arcadius","boukoleon","myrelaion"];
const priority=r=>featured.includes(r.id)?featured.indexOf(r.id):r.meshes.length?40:r.representation==="footprint only"?70:50;
rows.sort((a,b)=>priority(a)-priority(b)||a.name.localeCompare(b.name,"en"));
let viewW=0,viewH=0,cx=0,cy=0,scale=1,shown=rows,chosen=byId.hippodrome,preset="first",pins=[],drag=null;
const XY=([u,v])=>[viewW/2+(u-cx)*scale,viewH/2+(v-cy)*scale];
function outline(pts,fill,line,width,closed=true){
 ctx.beginPath();
 for(let i=0;i<pts.length;i++){
   const [x,y]=XY(pts[i]); if(i)ctx.lineTo(x,y);else ctx.moveTo(x,y);
 }
 if(closed)ctx.closePath();
 if(fill){ctx.fillStyle=fill;ctx.fill()}
 if(line){ctx.lineWidth=width;ctx.strokeStyle=line;ctx.stroke()}
}
function dot(x,y,r,fill,border,w){
 ctx.beginPath();ctx.arc(x,y,r,0,2*Math.PI);ctx.fillStyle=fill;ctx.fill();
 if(border){ctx.strokeStyle=border;ctx.lineWidth=w;ctx.stroke()}
}
function draw(){
 ctx.fillStyle="#b9d2d4";ctx.fillRect(0,0,viewW,viewH);
 for(const shore of data.shores){
   outline(shore,"#e3ddc4","#c7dfdd",15);
   outline(shore,null,"#95b1b0",1.25);
 }
 outline(data.walls,"#f5e8cb","#957f60",1.2);
 for(const road of data.roads)outline(road,null,"#a26d43",Math.max(1.4,scale*4),false);
 const visible=shown.filter(r=>{
   const [x,y]=XY(r.xy);
   return x>-10&&x<viewW+10&&y>0&&y<viewH;
 });
 for(const r of [...shown].sort((a,b)=>b.area-a.area)){
   if(r===chosen)continue;
   const isRoute=r.shape==="corridor";
   outline(r.line,r.tone+(isRoute?"29":"25"),r.tone+(isRoute?"84":"a3"),isRoute ? .78 : 1);
 }
 if(shown.includes(chosen)) outline(chosen.line,chosen.tone+"50",chosen.tone,2.35);
 pins=[];
 const small=viewW<560;
 const blocks=[[0,0,124,52],[viewW-62,0,viewW,140],[0,viewH-(small?72:48),viewW,viewH]];
 const overlaps=b=>blocks.some(a=>b[0]<a[2]&&b[2]>a[0]&&b[1]<a[3]&&b[3]>a[1]);
 const order=visible.sort((a,b)=>(a===chosen?-5:priority(a))-(b===chosen?-5:priority(b)));
 const names=[];
 for(const r of order){
   const [x,y]=XY(r.xy),active=r===chosen;
   if(!active&&pins.some(p=>Math.hypot(p.x-x,p.y-y)<(scale<.24?10:7)))continue;
   const size=active?6:priority(r)<41?4.5:3.3;
   pins.push({x,y,r,size});blocks.push([x-size-2,y-size-2,x+size+2,y+size+2]);
 }
 for(const {x,y,r,size} of pins){
   const active=r===chosen;
   if(!active&&scale<.32&&priority(r)>42&&shown.length>25)continue;
   const font=(active?"bold ":"")+(small?"12px":"14px")+" Segoe UI, sans-serif";
   ctx.font=font;
   const width=ctx.measureText(r.name).width+11,h=small?19:22;
   const options=[[x+10,y-h/2],[x-width-10,y-h/2],[x-width/2,y-h-12],[x-width/2,y+12],[x+10,y+10],[x-width-10,y+10]];
   if(active||r.id==="sophia"||r.id==="palace"){
     for(const dist of [32,56,83,124]){
       for(const side of [-1,1]){
         options.push([x-width/2,y-h/2+side*dist],[x+dist,y-h/2+side*dist],[x-width-dist,y-h/2+side*dist]);
       }
     }
   }
   for(const [u,v] of options){
      const rect=[u-1,v-1,u+width+1,v+h+1];
      if(u<4||v<5||rect[2]>viewW-4||rect[3]>viewH-4||overlaps(rect))continue;
      const dx=Math.max(u,Math.min(x,u+width)),dy=Math.max(v,Math.min(y,v+h));
      if(Math.hypot(x-dx,y-dy)>18){
        ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(dx,dy);ctx.strokeStyle=r.tone;ctx.lineWidth=1;ctx.stroke();
      }
      blocks.push(rect);names.push({r,u,v,width,h,font,active});break;
   }
 }
 for(const {r,u,v,width,h,font,active} of names){
   ctx.fillStyle=active?r.tone:"#fffaf1db";ctx.fillRect(u,v,width,h);
   ctx.textBaseline="middle";ctx.font=font;ctx.fillStyle=active?"#fff":"#26382f";
   ctx.fillText(r.name,u+5,v+h/2);pins.find(p=>p.r===r).label=[u,v,u+width,v+h];
 }
 for(const {x,y,r,size} of pins.slice().reverse()){
   if(chosen===r)dot(x,y,10,"#fff8e9",r.tone,1.6);
   dot(x,y,size,r.tone,"#fff9f1",1.45);
 }
 ctx.fillStyle="#193b3d";ctx.fillRect(viewW-33,162,1.6,16);
 ctx.beginPath();ctx.moveTo(viewW-32,151);ctx.lineTo(viewW-38,165);ctx.lineTo(viewW-32,162);ctx.lineTo(viewW-26,165);ctx.fill();
 ctx.font="bold 12px Segoe UI";ctx.fillText("N",viewW-37,143);
 const metres=[1,2,5,10,20,25,50,100,200,500,1000,2000,5000].filter(v=>v*scale<=105).pop()||1;
 $("bar").textContent=metres<1000?metres+" m":metres/1000+" km";
 $("bar").style.width=(metres*scale)+"px";
 for(const el of document.querySelectorAll("nav button"))el.setAttribute("aria-pressed",String(preset===el.dataset.preset));
}
function setview(key){
 preset=key;
 const [x,y,w,h]={town:[-2050,-700,6700,6170],first:[-210,175,1250,1470],horn:[-370,-1170,2560,2330]}[key];
 cx=x;cy=y;scale=Math.min(viewW/w,viewH/h);draw();
}
function resize(){
 const ratio=Math.min(window.devicePixelRatio,2);
 viewW=canvas.clientWidth;viewH=canvas.clientHeight;
 canvas.width=Math.floor(viewW*ratio);canvas.height=Math.floor(viewH*ratio);
 ctx.setTransform(ratio,0,0,ratio,0,0);
 if(preset)setview(preset);else draw();
}
function details(r){
 $("status").textContent=styles[r.representation][1];$("status").style.color=r.tone;
 $("name").textContent=r.name;$("support").textContent=r.support;$("period").textContent=r.period;
 $("ratings").textContent="Site "+r.grade+(r.model_grade?"   ·   Appearance "+r.model_grade:"");
 $("coordinates").textContent="X "+r.centre[0].toFixed(1)+" m   Y "+r.centre[1].toFixed(1)+" m";
 $("source").textContent=r.id+"  ·  "+r.source;
}
function focus(r,zoom=true){
 chosen=r;details(r);
 if(zoom){
   [cx,cy]=r.xy;preset="";
   const radius=Math.max(...r.line.map(([x,y])=>Math.hypot(x-cx,y-cy)));
   scale=Math.min(viewW,viewH)/Math.max(250,radius*2.6);
 }
 for(const b of $("list").children)b.setAttribute("aria-current",String(b.dataset.id===chosen.id));
 draw();
}
function filter(){
 const q=$("find").value.trim().toLowerCase(),f=$("filter").value;
 shown=rows.filter(r=>(!f||(f==="new"?r.meshes.length:r.representation===f))&&
   (r.name+" "+r.id+" "+r.source).toLowerCase().includes(q));
 $("count").textContent=shown.length+" of "+rows.length+" places";$("list").replaceChildren();
 for(const r of shown){
    const b=document.createElement("button");b.dataset.id=r.id;b.style.setProperty("--tone",r.tone);
    b.append(document.createElement("i"),r.name);const grade=document.createElement("small");
    grade.textContent=r.grade;b.append(grade);b.onclick=()=>focus(r);$("list").append(b);
 }
 if(shown.length)focus(shown.includes(chosen)?chosen:shown[0],Boolean(q)&&shown.length===1);
 else {$("list").textContent="No places match. Clear the search or change the filter.";draw()}
}
function zoom(x,y,f){
 const before=scale;scale=Math.max(.021,Math.min(9,scale*f));
 cx+=(x-viewW/2)*(1/before-1/scale);cy+=(y-viewH/2)*(1/before-1/scale);preset="";draw();
}
function hit(x,y){
 return pins.find(p=>Math.hypot(p.x-x,p.y-y)<=9||(p.label&&x>=p.label[0]&&y>=p.label[1]&&x<=p.label[2]&&y<=p.label[3]));
}
canvas.addEventListener("wheel",e=>{e.preventDefault();zoom(e.offsetX,e.offsetY,e.deltaY<0?1.2:1/1.2)},{passive:false});
canvas.onpointerdown=e=>{drag=[e.offsetX,e.offsetY,cx,cy];canvas.setPointerCapture(e.pointerId)};
canvas.onpointermove=e=>{
 const x=e.offsetX,y=e.offsetY;
 if(!drag){const h=hit(x,y);canvas.style.cursor=h?"pointer":"grab";canvas.title=h?h.r.name:"Drag to pan, use wheel to zoom";return}
 cx=drag[2]+(drag[0]-x)/scale;cy=drag[3]+(drag[1]-y)/scale;preset="";draw();
};
canvas.onpointerup=e=>{
 if(drag&&Math.hypot(e.offsetX-drag[0],e.offsetY-drag[1])<5){
    const h=hit(e.offsetX,e.offsetY);if(h)focus(h.r,false);
 }
 drag=null;
};
canvas.onpointercancel=()=>{drag=null};
canvas.onkeydown=e=>{
 if(e.key==="+"||e.key==="="||e.key==="-"){zoom(viewW/2,viewH/2,e.key==="-" ? .7 : 1.4);return}
 const v={ArrowUp:[0,-1],ArrowDown:[0,1],ArrowRight:[1,0],ArrowLeft:[-1,0]}[e.key];
 if(v){e.preventDefault();cx+=v[0]*36/scale;cy+=v[1]*36/scale;preset="";draw()}
};
$("plus").onclick=()=>zoom(viewW/2,viewH/2,1.42);
$("minus").onclick=()=>zoom(viewW/2,viewH/2,1/1.42);
$("focus").onclick=()=>focus(chosen);
$("find").oninput=filter;$("filter").onchange=filter;
$("find").onkeydown=e=>{if(e.key==="Enter"&&shown.length)focus(shown[0])};
for(const b of document.querySelectorAll("nav button"))b.onclick=()=>setview(b.dataset.preset);
window.addEventListener("resize",resize);
resize();filter();
</script></body></html>'''


def write(folder):
    data=atlas()
    payload=json.dumps(data,ensure_ascii=False,separators=(',',':'))
    assert '</script' not in payload.lower()
    folder.mkdir(exist_ok=True,parents=True)
    file = folder/'LandmarkAtlas.html'
    file.write_text(PAGE.replace('__REGISTRY__',payload),encoding='utf8')
    (folder/'LandmarkRegister.json').write_text(json.dumps(data['sites'],ensure_ascii=False,
                                                          indent=1),encoding='utf8')
    print(file.name,len(data['sites']),'places,',file.stat().st_size,'bytes')


if __name__=='__main__':
    write(Path(__file__).resolve().parents[1]/'Checks')

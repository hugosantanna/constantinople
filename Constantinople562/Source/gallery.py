"""Create the offline tour and a site locator from the gazetteer."""
from pathlib import Path
import json
root=Path(__file__).resolve().parents[1]
html=(root.parent/'HagiaSophia'/'Hagia Sophia.html').read_text(encoding='utf-8-sig')
shots=[
['Procession','Across the Augustaion','Look north across the marble court. Beyond the colonnade, the dome of Hagia Sophia rises beside the imperial monument.'],
['Augustaion','The church and the square','This study places the courtyard south of the church. Its edges, levels and entrances remain open to revision.'],
['Column','The column of Justinian','Seven steps lead to a metal-clad shaft. The garlands follow Procopius’s account. The shaft height and proportions are estimates.'],
['Horseman','Facing east','Justinian holds a cross above a globe and extends his right arm. The horse raises its left forefoot. The lost bronze is interpreted here from written evidence.'],
['Senate','The Senate porch','Four freestanding columns and two at the wall support the vaulted porch. The figures above stand in for a lost sculptural group.'],
['Portico','Under the portico','The spacing of the piers follows one proposed plan. The stone inlays and painted details are conjectural.'],
['Narthex','Nine vaults in gold','In the entrance hall of Hagia Sophia, crosses and borders repeat overhead. The patterns are new designs in a sixth-century vocabulary.'],
['Capital','Carving the marble','Look for the deeply cut leaves and circular ornament under the arches. The sculpted details are original interpretations of the carving.'],
['Nave','Inside the Great Church','From the imperial entrance, the ambo and the sanctuary sit beneath the rebuilt dome. The furnishings are interpretive.'],
['Peninsula','The peninsula','Choose a site to locate it on the provisional terrain. Only the cathedral precinct has been modeled. North is up.']]
sites=[[p['name'],round(800+(p['east_m']+2750)*.16,2),round(500-((p['north_m']-780)*.85225+31*.523)*.16,2)] for p in (s['properties'] for s in json.loads((root/'Site references.geojson').read_text())['features'])]
html=html[:html.index('const shots=')]+'const shots='+json.dumps(shots,ensure_ascii=False)+';\nconst sites='+json.dumps(sites)+';\n'+html[html.index('const $='):]
html=html.replace('<h1>Hagia Sophia</h1>','<h1>The Augustaion &amp; Hagia Sophia</h1>').replace('Hagia Sophia · Constantinople','The Augustaion · Constantinople').replace("'0'+(current+1)+' / 09'","String(current+1).padStart(2,'0')+' / 10'").replace('if(/^[1-9]','if(e.key==="0")show(9);\n if(/^[1-9]')
html=html.replace('</figure>',"""<svg id="locator" viewBox="0 0 1600 1000" aria-hidden="true"><g id="pin" stroke="#161c19" stroke-width="3"><circle r="13" fill="#ffbd41"/><circle r="23" stroke="#fff6da" fill="none"/><path d="M0 -23V-57" stroke="#fff6da" stroke-width="4"/></g></svg>
<select id="sites" aria-label="Locate a site"></select></figure>""")
html=html.replace('</style>',"""#locator,#sites{display:none;position:absolute}
#locator{inset:0;width:100%;height:100%;pointer-events:none}
#sites{left:14px;top:14px;max-width:90%;padding:9px;background:#121d1d;color:#ffdf99;font:15px Georgia;border:1px solid var(--g)}
figure.map #sites,figure.map #locator{display:block}
</style>""")
html=html.replace('let current=0,down;',"""const selector=$('#sites');
sites.forEach(([name],i)=>selector.add(new Option(name,i)));
selector.onchange=()=>{
 const [name,x,y]=sites[selector.selectedIndex];
 $('#pin').setAttribute('transform','translate('+x+' '+y+')');
};
selector.onchange();
let current=0,down;""").replace("view.src='Preview/", "stage.classList.toggle('map',name==='Peninsula');\n view.src='Preview/").replace("if(e.key==='ArrowLeft')","if(e.target===selector)return;\n if(e.key==='ArrowLeft')")
html=html.replace('<aside>', '<aside><button id="jump">Enter Hagia Sophia</button>').replace('</style>',"""nav button::after{content:attr(data-key);position:absolute;left:0;bottom:0;background:#101615da;color:#ffe9bc;padding:1px 6px;letter-spacing:0}
@media(max-width:950px){#jump{display:none}}
</style>""").replace("btn.title=title;", "btn.setAttribute('data-key',(i+1)%10);btn.title=title;")
html=html.replace("view.src='Preview/","$('#jump').textContent=current>=6 && current<=8?'Return to the square':'Enter Hagia Sophia';\n view.src='Preview/").replace('show(0)\n</script>',"""$('#jump').onclick=()=>show(current>=6 && current<=8 ? 0 : 6);
show(Math.max(0,shots.findIndex(([n])=>n.toLowerCase()===location.hash.slice(1).toLowerCase())))
</script>""")
html=html.replace('</figure>',"""<img id="old" alt="" hidden>
<div id="line" hidden></div>
<div id="tools" hidden><button id="compare" aria-pressed="false">Compare</button>
<label id="scrub" hidden>Before <input id="slide" type="range" min="0" max="100" value="50" aria-label="Reveal previous detail"> After</label></div></figure>""")
html=html.replace('</style>',"""#tools{position:absolute;bottom:12px;left:50%;transform:translateX(-50%);white-space:nowrap;background:#111817ed;color:#f7dfab;border:1px solid #ebc08388;font:14px Georgia}
#old,#line{pointer-events:none}
#line{position:absolute;top:0;height:100%;border-left:2px solid #ffdc98;box-shadow:0 0 6px #111}
#scrub{padding:0 12px}
#slide{width:min(28vw,280px);accent-color:#ffdc98;vertical-align:middle;cursor:ew-resize}
@media(max-width:520px){#tools{font-size:12px}#tools button{padding:8px}#scrub{padding:0 6px}#slide{width:23vw}}
</style>""")
html=html.replace("let current=0,down;", """let current=0,down;
const old=$('#old'),slide=$('#slide'),line=$('#line'),toggle=$('#compare');
slide.oninput=()=>{
 line.style.left=slide.value+'%';
 old.style.clipPath='inset(0 '+(100-slide.value)+'% 0 0)';
};
function compare(active){
 old.hidden=line.hidden=$('#scrub').hidden=!active;
 toggle.textContent=active?'Done':'Compare';
 toggle.setAttribute('aria-pressed',active);
 if(active){
  old.src='Preview/'+shots[current][0]+'-before.png';
  slide.value=50;
  slide.oninput();
 }
}
toggle.onclick=()=>compare(old.hidden);""").replace("stage.classList.toggle('map'", """compare(false);
 $('#tools').hidden=!['Nave','Capital','Narthex'].includes(name);
 stage.classList.toggle('map'""").replace("if(e.target===selector)return;", """if(e.target===selector||e.target===slide)return;
 if(e.key.toLowerCase()==='b'&&!$('#tools').hidden)toggle.click();""")
html=html.replace('<aside>', '<aside><button id="fountain">Fountain film</button>').replace('</style>',"""dialog{background:#101615;color:#f8db9a;max-width:min(96vw,1320px);border:1px solid var(--line);padding:10px}
dialog::backdrop{background:#050808ee}
dialog video{display:block;width:100%;max-height:77svh}
dialog div{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:8px 2px 0}
dialog a{color:#f8db9a}dialog div{flex-wrap:wrap}#angle{background:#101615;color:#ffdf99;font:15px Georgia;padding:8px;border:1px solid var(--g)}
@media(max-width:760px){aside{gap:6px}aside button{padding:6px 7px;letter-spacing:.04em;font-size:10px}h1{font-size:19px}}
</style>""").replace('</main>',"""</main>
<dialog id="film" aria-label="The fountain in the atrium">
<video controls loop playsinline preload="none" poster="Preview/Fountain-Unreal.png" src="Preview/Fountain-Unreal.mp4"></video>
<div><span>Hagia Sophia · The atrium fountain</span><select id="angle" aria-label="Fountain view"><option value="Fountain-Unreal">Unreal · Fountain</option><option value="Fountain-Close">Unreal · Water level</option><option value="Fountain">Blender · Fountain</option></select><a id="openMovie" href="Preview/Fountain-Unreal.mp4">Open film</a><button id="closeFilm">Close</button></div>
</dialog>""")
html=html.replace('</script>',"""const film=$('#film'),movie=$('video');
$('#fountain').onclick=()=>{film.showModal();movie.volume=.48;movie.play().catch(()=>{});};
$('#angle').onchange=()=>{
 const file='Preview/'+$('#angle').value;
 movie.poster=file+'.png';movie.src=file+'.mp4';
 $('#openMovie').href=movie.src;
 movie.play().catch(()=>{});
};
$('#closeFilm').onclick=()=>film.close();
film.onclose=()=>movie.pause();
</script>""").replace("if(e.target===selector||e.target===slide)return;", "if(film.open||e.target===selector||e.target===slide)return;")
# Add a small set of in-game inspection views without renumbering the tour.
html=html.replace('<aside>','<aside><button id="details">Details</button>').replace('</style>',"""
#detail img{display:block;width:min(91vw,1280px);max-height:75svh;object-fit:contain}
#detail div{justify-content:flex-start}
#detail button:last-child{margin-left:auto}
#detail p{margin:8px 2px 0}
@media(max-width:1180px){#jump{display:none}}
@media(max-width:650px){header{flex-wrap:wrap;gap:8px}aside{flex-wrap:wrap}#detail div{gap:4px}#detail button{padding:6px}}
</style>""").replace('</main>',"""</main>
<dialog id="detail" aria-label="Hagia Sophia in Unreal">
<img alt="">
<div><button data-key="j">J · Canopy</button><button data-key="k">K · Vaults</button><button data-key="l">L · Tower</button><button data-key="m">M · Roof</button><button id="dismiss">Close</button></div>
<p aria-live="polite"></p></dialog>""")
html=html.replace('if(film.open||','if(detail.open||film.open||').replace('</script>',"""
const detail=$('#detail'), closeups={
 j:['Canopy','Gilded ribs follow the four slopes above the sanctuary arches.'],
 k:['Vault','The star band gives way to three smaller vaults beneath the half-dome.'],
 l:['Tower','Brick window surrounds and marble sills frame the narrow windows of the west tower.'],
 m:['Roof','A single diagonal cap joins the two tiled roofs at the atrium corner.']
};
function showDetail(key){
 const [photo,text]=closeups[key];
 $('#detail img').src='Preview/Detail-'+photo+'.png';
 $('#detail img').alt=text;
 $('#detail p').textContent=text+'  Press '+key.toUpperCase()+' in Unreal for this view.';
 for(const b of detail.querySelectorAll('[data-key]')) b.setAttribute('aria-current',b.dataset.key===key);
 if(!detail.open) detail.showModal();
}
$('#details').onclick=()=>showDetail('j');
$('#dismiss').onclick=()=>detail.close();
for(const b of detail.querySelectorAll('[data-key]')) b.onclick=()=>showDetail(b.dataset.key);
document.addEventListener('keydown',e=>{
 if(e.altKey||e.ctrlKey||e.metaKey||film.open||e.target?.tagName==='SELECT')return;
 let key=e.key.toLowerCase();
 if(detail.open && ['arrowleft','arrowright'].includes(key)){
  let index='jklm'.indexOf($('#detail [aria-current=true]').dataset.key);
  key='jklm'[(index+(key==='arrowleft'?3:1))%4];
 }
 if(Object.hasOwn(closeups,key)){e.preventDefault();showDetail(key)}
});
</script>""")
(root/'Constantinople.html').write_text(html,encoding='utf-8')
print('Views',len(shots),'sites',len(sites))
assert all(0<x<1600 and 0<y<1000 for name,x,y in sites)

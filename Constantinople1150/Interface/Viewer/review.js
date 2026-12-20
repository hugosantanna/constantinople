"use strict";
(() => {
const $ = id => document.getElementById(id);
const all = (s, root = document) => Array.from(root.querySelectorAll(s));
const esc = text => String(text ?? "").replace(/[&<>"']/g, ch => ({
    "&":"&amp;", "<":"&lt;", ">":"&gt;", '"':"&quot;", "'":"&#39;"
}[ch]));
const {system, rows, variants, size, expected, coverage, format, art, sourcebook, peers, generators = {}} = JSON.parse($("data").textContent);
const byId = new Map(rows.map((r,i) => [r.id, Object.assign(r, {n:i+1})]));
const byArea = Object.fromEntries(system.families.map(f => [f.id,f]));
const journeys = new Map((system.journeys||[]).map(t=>[t.id,t]));
const pages = ["screens","journeys","system","palette","library","notes"];
const glyphs = {
    search:"M18 18l4 4M19 10a8 8 0 1 1-16 0 8 8 0 1 1 16 0Z",
    grid:"M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z",
    list:"M3 5h2m4 0h12M3 12h2m4 0h12M3 19h2m4 0h12",
    play:"M5 3l15 9-15 9Z", keys:"M2 5h20v14H2zM5 9h1m3 0h1m3 0h1m3 0h1M5 12h1m3 0h1m3 0h1m3 0h1M8 15h8",
    back:"M20 12H4m7-7-7 7 7 7", left:"m15 5-7 7 7 7", right:"m9 5 7 7-7 7",
    forward:"M5 19 19 5M6 5h13v13", close:"M5 5l14 14M5 19 19 5",
    check:"m4 12 5 5L20 6", flag:"M5 22V4c6-6 8 5 15 0v10c-7 5-9-6-15 0",
    expand:"M3 9V3h6m6 0h6v6m0 6v6h-6M9 21H3v-6",
    all:"M12 3 2 8l10 5 10-5zM2 12l10 5 10-5M2 16l10 5 10-5",
    city:"M3 22V10l3-5 3 5v12m6 0V10l3-5 3 5v12M2 22h20M9 18a3 3 0 0 1 6 0M9 10c1-5 5-5 6 0M12 6V2M3 10h6m6 0h6",
    story:"M12 6Q7 3 2 5v14q5-2 10 1 5-3 10-1V5q-5-2-10 1v14M5 9h4M5 12h4m6-3h4m-4 3h4",
    options:"M3 5h3m4 0h11M3 12h11m4 0h3M3 19h5m4 0h9M6 3h4v4H6zM14 10h4v4h-4zM8 17h4v4H8z",
    armoury:"M7 4 2 7l2 6 3-1-1 8q6 3 12 0l-1-8 3 1 2-6-5-3M7 4c2 4 8 4 10 0M7 16h10M12 8v7",
    collection:"M12 2 4 5v6c0 5 4 9 8 11 4-2 8-6 8-11V5zM12 3v18M5 9h14",
    combat:"M3 3l4 1 12 12-3 3L4 7zM14 20l6-6m-2 4 4 4M3 21l7-7m-6 0 6 6m4-10 6-6 1 3-5 5",
    trade:"M3 10h18l-3-7H6zM5 12v9h14v-9M9 21v-6h6v6M9 4l-1 6m7-6 1 6",
    picture:"M3 4h18v16H3zM3 16l5-6 5 6 3-3 5 5M16 8a1 1 0 1 0 2 0 1 1 0 1 0-2 0Z",
    note:"M5 3h14v13l-5 5H5zM14 21v-5h5M8 8h8m-8 4h6",
    down:"M12 3v12m-5-5 5 5 5-5M3 16v5h18v-5",
    up:"M12 15V3M7 8l5-5 5 5M3 16v5h18v-5"
};
const icon = name => `<svg class="line" viewBox="0 0 24 24" aria-hidden="true" stroke="currentColor" stroke-width="1.55" stroke-linecap="round" stroke-linejoin="round" fill="none"><path d="${glyphs[name] || glyphs.grid}"/></svg>`;
all("[data-icon]").forEach(el => el.innerHTML = icon(el.dataset.icon));
const langs = ["en", "pt-BR"];
const variantNames = Object.keys(variants);
const other = value => variantNames.find(v => v !== value) || value;
const repo = "https://github.com/hugosantanna/constantinople";
const v = {page:"screens", area:"all", filter:"all", a:"regia", b:other("regia"), lang:"en", mode:"grid", compare:"single", cut:50,
    query:"", id:null, visible:rows, zoom:false, slot:"all", angle:0};
const angles=r=>r.piece?[0,90,180,270]:[0];
const hill=system.level==="FirstHill";
const level=hill ? "FirstHill" : "HagiaSophia";
const place=hill ? "First Hill" : "Full city";
const mapOption=hill ? "first-hill" : "district";
const key = "regia.interface.review.v1"+(hill?".first-hill":"");
$("mapName").textContent="Regia · "+place;
document.title=place+" · "+document.title;
const local = {ok:true};
const validNote = n => n && byId.has(n.id) && variantNames.includes(n.variant) && langs.includes(n.lang)
    && ["","good","issue"].includes(n.vote) && typeof n.note === "string" && n.note.length <= 5000
    && typeof n.image === "string" && /^(?:[a-f0-9]{64}|manual|missing)$/.test(n.image)
    && ReviewRegion.valid(n)
    && (n.commit==null || (typeof n.commit==="string" && /^[a-f0-9]{40}$/.test(n.commit)))
    && (n.angle==null || angles(byId.get(n.id)).includes(n.angle))
    && typeof n.when === "string" && !isNaN(Date.parse(n.when));
const noteKey = n => [n.id,n.variant,n.lang,n.image].join("/")+(n.angle?"/"+n.angle:"");
const notes = new Map();
try {
    const stored = JSON.parse(localStorage.getItem(key) || "[]");
    for (const record of stored) if (validNote(record)) notes.set(noteKey(record), record);
} catch { local.ok=false; }
function persist(){
    try { localStorage.setItem(key, JSON.stringify([...notes.values()])); local.ok=true; }
    catch { local.ok=false; }
    $("count").textContent=notes.size;
    $("saved").textContent=local.ok ? "Saved on this device" : "Export to keep your notes";
}
function notify(message){
    $("notice").textContent=message;
    $("notice").hidden=false;
    clearTimeout(notify.t);
    notify.t=setTimeout(()=>{ $("notice").hidden=true; },3200);
}
async function copy(text, detail=false){
    try { await navigator.clipboard.writeText(text); }
    catch {
        const t=document.createElement("textarea");
        (detail ? $("viewer") : document.body).append(t);
        t.value=text; t.select();
        const did=document.execCommand("copy"); t.remove();
        if(!did) { window.prompt("Copy the text below",text);return; }
    }
    if(detail) $("saved").textContent="Handoff copied";
    else notify("Copied to clipboard");
}
function picked(group, field, value){
    all("[data-"+field+"]",$(group)).forEach(el=>el.setAttribute("aria-pressed",String(el.dataset[field]===value)));
}
function choose(group, field, fn){
    $(group).addEventListener("click",e=>{
        const el=e.target.closest("[data-"+field+"]");
        if(el && !el.disabled) fn(el.dataset[field]);
    });
}
function options(id){
    $(id).innerHTML=variantNames.map(n=>`<option value="${esc(n)}">${esc(variants[n].title)}</option>`).join("");
}
options("variant"); options("a"); options("b");
document.documentElement.style.setProperty("--ratio",size[0]+"/"+size[1]);
$("resolution").textContent=size.join(" × ")+"  ·  "+format;
const activeAngle=r=>r.piece && v.id===r.id && $("viewer").open ? v.angle : 0;
const img = (r,variant=v.a,lang=v.lang,angle=activeAngle(r)) => r.views[variant+"/"+lang+(angle?"/"+angle:"")];
const manual = r => !r.shot && !r.stop;
const title = r => v.lang==="en"?r.title:r.pt;
const label = r => r.shot ? r.shot+" · "+(r.frame+activeAngle(r)/15)+(r.piece?" · "+activeAngle(r)+"°":"") :
    r.stop ? r.stop.route+" · "+r.stop[v.lang] : "Manual playtest";
const current = () => byId.get(v.id);
function identity(r,variant=v.a,lang=v.lang,angle=activeAngle(r)){
    const item=img(r,variant,lang,angle);
    return {id:r.id, variant, lang, image:item?.png || (manual(r) ? "manual" : "missing"),...(r.piece?{angle}:{})};
}
const review = (r,angle=activeAngle(r)) => notes.get(noteKey(identity(r,v.a,v.lang,angle)));
const info = r => manual(r) ? "manual" : angles(r).every(a=>img(r,v.a,v.lang,a)) ? "ready" : "gap";
function verdictFor(r){
    if(!r.piece)return review(r);
    const marks=angles(r).map(a=>review(r,a)).filter(Boolean);
    return marks.find(n=>n.vote==="issue") || (marks.length===4&&marks.every(n=>n.vote==="good")?
         marks[0] : marks.length ? {vote:""} : null);
}
const slotText=p=>v.lang==="en"?p.slot_title:p.slot_pt;
function family(name){
    return name==="all" ? "All screens" : byArea[name].title;
}
function placeholder(r,variant=v.a){
    const missing=manual(r) ? "Manual playtest" : "Capture pending";
    return `<div class="placeholder">${icon(manual(r) ? "keys":"picture")}<strong>${missing}</strong><small>${esc(variants[variant].title+" · "+label(r))}</small></div>`;
}
function card(r){
    const item=img(r), verdict=verdictFor(r);
    const source=item?`<img loading="lazy" decoding="async" src="${esc(item.file)}" alt="">`:placeholder(r);
    const status=verdict?`<span class="label ${verdict.vote}" title="${verdict.vote==='good'?'Looks good':verdict.vote==='issue'?'Needs work':'Has a note'}">${icon(verdict.vote==="good"?"check":verdict.vote==="issue"?"flag":"note")}</span>`:"";
    return `<button class="tile" data-id="${r.id}" aria-label="View ${esc(title(r))}">
      <span class="shot">${source}${r.piece?`<span class="viewcount">${esc(slotText(r.piece))} · ${angles(r).filter(a=>img(r,v.a,v.lang,a)).length}/4</span>`:""}${status}</span>
      <span class="caption"><span class="number">${String(r.n).padStart(2,"0")}</span>
      <strong>${esc(title(r))}</strong><span class="visit">${icon("forward")}</span></span>
      <span class="more">${esc(r.purpose)}</span></button>`;
}
const norm = value=>value.normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase();
const indexed = new Map(rows.map(r=>[r.id,norm([r.id,r.title,r.pt,r.open,r.check,r.purpose,r.shot,r.stop?.route,
    r.piece?.slot,r.piece?.slot_title,r.piece?.slot_pt,r.piece?.description,r.piece?.description_pt,...r.sources].join(" "))]));
const filters={ready:"Captured",gap:"Capture pending",manual:"Manual",issue:"Needs work",good:"Looks good"};
function fits(r,filter=v.filter){
    return filter==="all" || filter===info(r) || verdictFor(r)?.vote===filter;
}
function renderCards(){
    const words=norm(v.query).trim().split(/\s+/);
    const matches=rows.filter(r=>words.every(w=>indexed.get(r.id).includes(w)));
    const group=matches.filter(r=>(v.area==="all" || r.area===v.area) &&
        (v.area!=="collection"||v.slot==="all"||r.piece?.slot===v.slot));
    const items=group.filter(r=>fits(r));
    v.visible=items;
    $("areas").innerHTML=["all",...Object.keys(byArea)].map(name=>{
        const n=matches.filter(r=>(name==="all" || r.area===name) && fits(r)).length;
        return `<button data-area="${name}">${icon(name)}${esc(family(name))}<span>${n}</span></button>`;
    }).join("");
    $("filters").innerHTML=Object.entries(filters).map(([key,name])=>
        `<button data-filter="${key}"><i class="dot ${key}"></i>${name}<span>${group.filter(r=>fits(r,key)).length}</span></button>`).join("");
    picked("areas","area",v.area);picked("filters","filter",v.filter);picked("mode","mode",v.mode);
    const captured=group.filter(r=>info(r)==="ready").length;
    $("slots").hidden=v.area!=="collection";
    if(v.area==="collection"){
        const categories=new Map(rows.filter(r=>r.piece).map(r=>[r.piece.slot,slotText(r.piece)]));
        $("slots").innerHTML=[["all",v.lang==="en"?"All slots":"Todos"],...categories].map(([id,name])=>
            `<button data-slot="${esc(id)}">${esc(name)}</button>`).join("");
        picked("slots","slot",v.slot);
    }
    $("eyebrow").textContent=`${place}  ·  ${variants[v.a].title}  ·  ${v.lang==="en"?"English":"Português"}  ·  ${captured} of ${group.length} captured`;
    $("title").textContent=v.query ? "Search results" : v.area==="all" ? "Interface atlas" : family(v.area);
    $("description").textContent=v.query ? `${items.length} matching screens` : v.area==="all" ?
        "Explore the Unreal interface, compare designs and leave notes on individual screens." : byArea[v.area].detail;
    $("active").innerHTML=v.filter==="all"?"":`Showing ${filters[v.filter].toLowerCase()} only <button data-clear>Clear filter</button>`;
    $("start").disabled=!items.length;
    const sections=system.families.map(area=>{
        const subset=items.filter(r=>r.area===area.id);
        if(!subset.length)return "";
        const head=v.area!=="all"&&!v.query?"":`<div class="chapter">${icon(area.id)}<h2>${esc(area.title)}</h2><span class="total">${subset.length}</span></div>`;
        return `<section>${head}<div class="wall ${v.mode}">${subset.map(card).join("")}</div></section>`;
    });
    $("cards").innerHTML=sections.join("") || `<div class="empty"><h2>No matching screens</h2><p>Try a screen name, a control or a source file.</p><button data-clear class="outline">Show all screens</button></div>`;
}
function topBar(){
    $("variant").value=v.a;
    $("swatch").style.background="#"+variants[v.a].palette.Gold;
    picked("langs","lang",v.lang);
    $("count").textContent=notes.size;
    for(const a of all("#tabs a")){
        if(a.dataset.page===(v.page==="palette"?"system":v.page))a.setAttribute("aria-current","page");
        else a.removeAttribute("aria-current");
    }
    for(const page of pages)$(page).hidden=v.page!==page;
    $("layout").classList.toggle("full",v.page!=="screens");
}
function render(){
    topBar();
    if(v.page==="screens")renderCards();
    if(v.page==="journeys")renderJourneys();
    if(v.page==="system")renderSystem();
    if(v.page==="palette")window.mountPalette($("workbench"),{system,variants});
    if(v.page==="library")renderLibrary();
    if(v.page==="notes")renderNotes();
}
function setStyle(value){
    if(!variantNames.includes(value))return;
    if(value===v.b)v.b=v.a;
    v.a=value;
    if($("viewer").open)detail();else render();
}
function setLanguage(value){
    if(!langs.includes(value))return;
    v.lang=value;
    if($("viewer").open)detail();else render();
}
$("variant").onchange=e=>setStyle(e.target.value);
$("a").onchange=e=>setStyle(e.target.value);
$("b").onchange=e=>{
    v.b=e.target.value;
    if(v.b===v.a)v.a=other(v.b);
    detail();
};
choose("areas","area",area=>{v.area=area;v.slot="all";renderCards();window.scrollTo(0,0);});
choose("slots","slot",slot=>{v.slot=slot;renderCards();});
choose("filters","filter",f=>{v.filter=f===v.filter?"all":f;renderCards();window.scrollTo(0,0);});
choose("mode","mode",mode=>{v.mode=mode;renderCards();});
choose("langs","lang",setLanguage); choose("detailLang","lang",setLanguage);
$("search").oninput=e=>{v.query=e.target.value;renderCards();window.scrollTo(0,0);};
$("main").addEventListener("click",e=>{
    if(e.target.closest("[data-clear]")){
        if(!v.visible.length){v.area=v.slot="all";v.query=$("search").value="";}
        v.filter="all";renderCards();
    }
});

function store(region=review(current())?.region){
    const r=current();
    const vote=$("vote").dataset.value || "";
    const note=$("memo").value;
    const n=identity(r);
    if(note.trim() || vote || region)notes.set(noteKey(n),{...n,vote,note,...(region?{region}:{}),
        when:new Date().toISOString(),commit:img(r)?.commit || null});
    else notes.delete(noteKey(n));
    persist();
}
choose("vote","vote",value=>{
    const next=$("vote").dataset.value===value ? "" : value;
    $("vote").dataset.value=next;
    picked("vote","vote",next);store();
});
$("memo").oninput=()=>store();
const livePath=(r,variant=v.a)=>img(r,variant)?.commit;
const guideRecipes = ["guide.py","places.py","galata_guide.py"];
for(const file of ["grove_map.py","campaign_guide.py"])
    if(art.pages.some(p=>p.owner==="Tools/"+file))guideRecipes.push(file);
const recipes = r => r.sources.includes("Guide.cpp") ? guideRecipes : [];
function replay(n,r){
    const shape=size[0]===1600 && size[1]===900 ? "" : " --size "+size.join(" ");
    const options=`--windows $windows --map ${mapOption} --variant ${n.variant} --lang ${n.lang}`;
    return r.stop ? `python -B atlas.py walk ${options} --route ${r.stop.route}` :
        r.shot ? `python -B atlas.py capture ${options} --screen ${r.id}${shape}` : "";
}
function handoff(n,r){
    const reason=n.vote==="good"?"Looks good":n.vote==="issue"?"Needs work":"Review note";
    const build=n.commit ? "Regia "+n.commit : "No verified build attached";
    const capture=n.image.length===64 ? "PNG SHA-256 "+n.image : n.image==="manual"?"Manual playtest":"Capture pending";
    const angle=n.angle||0;
    const exact = img(r,n.variant,n.lang,angle)?.png===n.image;
    const location = r.stop ? r.stop.route+" · "+r.stop[n.lang] : r.shot ? r.shot+" · "+(r.frame+angle/15) : "";
    const generated=recipes(r);
    return [`${r.title} · ${r.id} · ${variants[n.variant].title} (${n.variant}) · ${n.lang}`,
        place+" · "+build, capture, [location,exact ? size.join(" × ") : ""].filter(Boolean).join(" · "),
        n.region ? ReviewRegion.describe(n.region,exact?size:null) : "",
        r.piece ? `${r.piece.slot_title} · ${angle}° from the item's starting angle` : "",
        `Open with ${r.open}`,`Check ${r.check}`,setup(r),
        reason, n.note.trim() ? n.note.trim().split(/\r?\n/).map(line=>"> "+line).join("\n") : "",
        r.rehearsal ? `Controls in Rehearsals/${r.rehearsal}.json` : "",
        "Edit in Constantinople1150/District/Source/Regia",...r.sources.filter(file=>!generators[file]),
        ...r.sources.filter(file=>generators[file]).map(file=>
            `Regenerate ${file} from Constantinople1150/District/Tools/${generators[file]}.`),
        r.map_fields ? `First Hill text in Constantinople1150/Interface/maps.json under hill_overrides.${r.id} (${r.map_fields.join(", ")}).` : "",
        generated.length ? "For printed elements see Implementation.md#change-a-printed-page and District/Tools/"+generated.join(", ") : "",
        `Review Variants/${n.variant}/style.json and Screens/${r.area}.json under Constantinople1150/Interface.`,
        exact ? "Replay from the Interface directory with $windows set to the same development package." :
            "Check the original capture and viewport before comparing to a current run.",
        replay(n,r), `index.html#screen/${r.id}/${n.variant}/${n.lang}${angle?"/"+angle:""}`
    ].filter(Boolean).join("\n");
}
$("copy").onclick=()=>{
    const r=current(), n=review(r)||{...identity(r),vote:"",note:"",commit:livePath(r)};
    copy(handoff(n,r),true);
};
function evidence(r,variant){
    const item=img(r,variant);
    if(!item)return `<p>${esc(variants[variant].title)} · ${manual(r)?"Use the manual instructions":"No verified capture for this selection"}</p>`;
    return `<p>${esc(variants[variant].title)} · ${esc(v.lang)} · <a href="${repo}/commit/${item.commit}" target="_blank" rel="noopener">${item.commit.slice(0,10)}</a></p>
      <p>${esc(item.group)}<br>${esc(item.captured)}</p>
      <p>Original PNG<br><code>${item.png}</code></p>
      <p>Shipping executable<br><code>${item.binary}</code></p>
      <p>Native result<br><code>${item.proof}</code></p>`;
}
function sizeCanvas(){
    if(!$("viewer").open)return;
    const box=$("canvas"), nodes=all(".capture",box);
    const inner=getComputedStyle(box);
    const w=box.clientWidth-parseFloat(inner.paddingLeft)-parseFloat(inner.paddingRight);
    const h=box.clientHeight;
    const gap=parseFloat(inner.columnGap)||0;
    const aspect=size[0]/size[1];
    const stacked=nodes.length===2 && w/(h||1)<aspect;
    box.style.flexDirection=stacked ? "column":"row";
    const width=Math.max(1,Math.min(!stacked&&nodes.length===2?(w-gap)/2:w,
        aspect*(stacked?(h-gap)/2:h)));
    for(const el of nodes){
        el.style.width=width+"px";el.style.height=width/aspect+"px";
    }
}
new ResizeObserver(sizeCanvas).observe($("canvas"));
let cancelRegion;
function paint(){
    const r=current(), one=img(r),two=img(r,v.b);
    const split=v.compare!=="single";
    const tag=name=>`<span class="tag ${name}">${esc(variants[v[name]].title)}</span>`;
    const figure=(item,name)=>item?`<img src="${esc(item.file)}" draggable="false" alt="${esc(title(r)+" in "+variants[name].title)}">`:placeholder(r,name);
    const frame=(item,name,withTag)=>`<div class="capture"><figure>${figure(item,v[name])}</figure>${withTag?tag(name):""}</div>`;
    $("paired").hidden=!split;
    picked("compare","compare",v.compare);
    $("canvas").className=v.compare;
    if(v.compare==="wipe" && one && two){
        $("canvas").innerHTML=`<div class="capture" style="--cut:${v.cut}%">
            <figure>${figure(two,v.b)}</figure><figure class="split">${figure(one,v.a)}</figure>
            ${tag("a")}${tag("b")}<span class="divider"><i>↔</i></span>
            <input type="range" min="0" max="100" value="${v.cut}" aria-label="Reveal the first variant"></div>`;
        $("canvas").querySelector("input").oninput=e=>{
            v.cut=e.target.value; e.target.parentNode.style.setProperty("--cut",v.cut+"%");
        };
    }else $("canvas").innerHTML=frame(one,"a",split)+(split?frame(two,"b",true):"");
    sizeCanvas();
    const firstFrame=one&&!split ? $("canvas").querySelector("figure") : null;
    cancelRegion=ReviewRegion.mount($("region"),firstFrame,size,review(r)?.region,store);
    const builds=[...new Set([one?.commit,split?two?.commit:null].filter(Boolean))];
    const badge=builds.length>1?"Different builds · ":"";
    const text=builds.length?builds.map(s=>s.slice(0,8)).join(" / "):"";
    $("sourceid").textContent=[label(r),size.join(" × "),badge+text].filter(Boolean).join("   ·   ");
    $("proof").innerHTML=evidence(r,v.a)+(split?evidence(r,v.b):"");
}
function setup(r){
    if(r.piece)return "Use atlas.py play with --entry gallery or run Develop.cmd Gallery in the full district to see all 44 pieces. In normal play F8 skips unearned rewards. Check fit and movement on the character in the game.";
    if(r.stop)return "The district inspection stages the camera at a named route stop. Repeat the interaction on foot.";
    if(r.rehearsal)return "Player input replay · "+r.shot+" at 30 Hz. The game checks every captured state before publication.";
    return system.fixtures?.[r.shot]||"";
}
function detail(){
    const r=current();
    const idx=v.visible.indexOf(r);
    const tour=v.page==="journeys" && journeys.get(v.tour);
    $("crumb").innerHTML=`<span>${esc(tour ? tour.title : family(r.area))}</span>${icon("right")}<strong>${esc(title(r))}</strong>`;
    $("journeyAction").hidden=!tour;
    if(tour){
        const end=idx===tour.steps.length-1;
        $("journeyAction").innerHTML=`<span class="smallhead">Step ${idx+1} · ${esc(tour.title)}</span>
          <p>${esc(tour.steps[idx].action)}</p>
          <button class="link">${end?"Finish journey":"Next step"} ${icon("right")}</button>`;
        $("journeyAction").querySelector("button").onclick=()=>end?leave():move(1);
    }
    $("cursor").textContent=`${idx+1} / ${v.visible.length}`;
    $("a").value=v.a;$("b").value=v.b;
    picked("detailLang","lang",v.lang);
    $("detailTitle").textContent=title(r);
    $("intro").textContent=r.purpose;
    $("angles").hidden=!r.piece;
    if(r.piece){
        const p=r.piece;
        $("intro").textContent=slotText(p)+" · "+(v.lang==="en"?p.description:p.description_pt);
        $("angles").innerHTML=`<h3>Turntable · ${v.angle}°</h3><div class="turns" role="group" aria-label="Rotation from starting view">`+
            angles(r).map(a=>{
                const image=img(r,v.a,v.lang,a), verdict=review(r,a);
                return `<button data-turn="${a}" aria-label="Rotate to ${a} degrees" title="${a}° · frame ${r.frame+a/15}">
                    ${image?`<img src="${esc(image.file)}" alt="">`:`<span class="absent">—</span>`}
                    <span>${a}°${verdict?`<i class="${verdict.vote}">●</i>`:""}</span></button>`;
            }).join("")+`</div><small>Use [ and ] to turn. Notes follow each view.</small>`;
        picked("angles","turn",String(v.angle));
    }
    $("how").innerHTML=`<h3>How to open</h3><p>${esc(r.open)}</p>`;
    $("test").innerHTML=`<h3>What to check</h3><p>${esc(r.check)}</p>`;
    $("setup").hidden=!setup(r);
    $("setup").innerHTML=`<h3>Test setup</h3><p>${esc(setup(r))}</p>`;
    const n=review(r);
    $("vote").dataset.value=n?.vote||"";
    picked("vote","vote",n?.vote||"");
    $("memoTitle").textContent=`Notes · ${variants[v.a].title} · ${v.lang}`+(r.piece?" · "+v.angle+"°":"");
    $("memo").value=n?.note||"";
    $("saved").textContent=local.ok?(n?"Saved on this device":"Stored locally"):"Export to keep your notes";
    const url=livePath(r);
    const owner=(file,folder)=>{
        const path="Constantinople1150/District/"+folder+"/"+encodeURIComponent(file);
        const local=sourcebook?`<a href="${sourcebook.folder}/source/${path}.txt" target="_blank" rel="noopener">${esc(file)}</a>`:esc(file);
        const remote=url?`<a href="${repo}/blob/${url}/${path}" target="_blank" rel="noopener">GitHub ↗</a>`:"";
        return `<div>${local}${remote}</div>`;
    };
    const generated=recipes(r);
    $("owners").innerHTML=(sourcebook?`<p>Local source book · ${esc(sourcebook.revision.slice(0,10))}</p>`:"")+
       r.sources.map(file=>owner(file,"Source/Regia")).join("")+
       (generated.length?"<p>Printed artwork</p>"+generated.map(file=>owner(file,"Tools")).join(""):"");
    $("inspector").scrollTop=0;
    paint();
    if((v.page==="screens" || tour) && $("viewer").open){
        const route=tour ? "journey/"+tour.id : "screen";
        try { history.replaceState(null,"",`#${route}/${r.id}/${v.a}/${v.lang}${v.angle?"/"+v.angle:""}`); } catch {}
    }
}
function openScreen(id,angle){
    const r=byId.get(id); if(!r)return;
    if(angle==null && v.filter==="issue" && r.piece)angle=verdictFor(r)?.angle;
    v.angle=angles(r).includes(angle)?angle:0;
    v.id=id;
    if(!v.visible.includes(r))v.visible=rows;
    if(!$("viewer").open)$("viewer").showModal();
    detail();
}
function zoom(value){
    cancelRegion?.();
    v.zoom=value;
    $("viewer").classList.toggle("zoom",value);
    $("zoom").innerHTML=icon("expand")+(value?"Restore":"Enlarge");
    sizeCanvas();
}
function leave(){
    zoom(false);$("viewer").close();
    if(/^#(screen|journey)\//.test(location.hash)){try{history.replaceState(null,"","#"+v.page);}catch{}}
    render();
    const tile=v.page==="journeys" ? all("[data-trip]").find(el=>el.dataset.trip===v.tour) :
        v.page==="screens" ? all(".tile").find(el=>el.dataset.id===v.id) : null;
    if(tile){ tile.focus({preventScroll:true}); tile.scrollIntoView({block:"nearest"}); }
}
function move(offset){
    const index=v.visible.indexOf(current());
    const n=v.visible.length;
    if(n)openScreen(v.visible[(index+n+offset)%n].id,v.filter==="issue"?undefined:v.angle);
}
function turn(angle){
    const r=current();
    if(!r?.piece||!angles(r).includes(angle))return;
    v.angle=angle;
    detail();
    $("angles").querySelector("[aria-pressed=true]")?.focus({preventScroll:true});
}
choose("angles","turn",angle=>turn(Number(angle)));
choose("cards","id",openScreen);
$("start").onclick=()=>{if(v.visible.length)openScreen((v.visible.find(r=>!review(r)&&img(r)) || v.visible[0]).id);};
$("prev").onclick=()=>move(-1);$("next").onclick=()=>move(1);
$("close").onclick=leave;
$("zoom").onclick=()=>zoom(!v.zoom);
$("viewer").addEventListener("cancel",e=>{
    e.preventDefault();
    if(cancelRegion?.())return;
    if(v.zoom)zoom(false);else leave();
});
choose("compare","compare",layout=>{v.compare=layout;paint();});
$("canvas").ondblclick=e=>{if(!e.target.closest("input"))zoom(!v.zoom);};
function renderSystem(){
    const st=variants[v.a],c=st.palette;
    const buttons=Object.values(variants).map(item=>
        `<button data-style="${item.id}" aria-pressed="${item.id===v.a}"><i style="background:#${item.palette.Gold}"></i>${esc(item.title)}</button>`).join("");
    const tokens=Object.entries(system.roles).map(([role,desc])=>
        `<button class="color" data-hex="#${c[role]}" title="Copy ${role}">
        <i style="background:#${c[role]}"></i><strong>${esc(role)}</strong><code>#${c[role].toUpperCase()}</code><small>${esc(desc)}</small></button>`).join("");
    const owners=system.families.map(area=>{
        const subset=rows.filter(r=>r.area===area.id);
        const files=[...new Set(subset.flatMap(r=>r.sources))];
        return `<details><summary>${esc(area.title)} · ${files.length} files</summary>
        <p class="systemnote"><code>Screens/${area.id}.json</code></p>
        <p class="systemnote">${files.map(esc).join(" · ")}</p>
        <button class="link" data-go="${area.id}">Review ${subset.length} screens</button></details>`;
    }).join("");
    const list=Object.keys(variants).map(key=>
        `<div class="reportline"><strong>${esc(variants[key].title)}</strong>
        ${langs.map(lang=>`<span>${lang} · ${coverage[key+"/"+lang]} / ${expected}</span>`).join("")}</div>`).join("");
    $("system").innerHTML=`<p class="overline">Regia · Native Canvas</p><h1>Design system</h1>
        <p class="lead">Choose a design to inspect the shared styles and the Unreal sources for each family.</p>
        <div class="systemhead">${buttons}
          <a class="primary" href="#palette">Palette workshop ${icon("right")}</a>
        </div>
        <h2 class="sectionhead">${esc(st.subtitle)}</h2><p class="systemnote">${esc(st.description)}</p>
        <p class="systemnote"><code>Variants/${v.a}/style.json</code> · Corners ${st.shape.corners}% · Borders ${st.shape.stroke}% · ${st.shape.flower?"Decorated":"Plain"} rules</p>
        <div class="palette">${tokens}</div>
        <p class="systemnote">Select a swatch to copy its sRGB value. ${esc(system.coverage[0])}</p>
        <h2 class="sectionhead">Typography</h2>
        <div class="samples">${system.type.map((item,i)=>`<div><div class="overline">${esc(item[0])}</div><h3 style="${i?'font-family:var(--sans);font-size:21px':''}">${esc(item[1])}</h3><p>${esc(item[2])}</p></div>`).join("")}</div>
        <h2 class="sectionhead">Interaction principles</h2>
        <div class="principles">${system.principles.map(([name,body])=>`<section><h3>${esc(name)}</h3><p>${esc(body)}</p></section>`).join("")}</div>
        <h2 class="sectionhead">Implementation</h2>
        <p class="systemnote">Open the corresponding sources in <code>Constantinople1150/District/Source/Regia</code>. Each captured screen links directly to its tested revision.</p>
        ${sourcebook?`<p class="systemnote">The <a class="link" target="_blank" rel="noopener" href="${sourcebook.folder}/INDEX.md">offline source book ↗</a> has ${sourcebook.files} files from this checkout at ${esc(sourcebook.revision.slice(0,10))}. Use the GitHub links for another branch’s captured revision.</p>`:
            '<p class="systemnote">Use <code>python -B atlas.py build --source</code> inside Interface to include local source snapshots.</p>'}
        ${peers.length?`<p class="systemnote">Compared from other worktrees · ${peers.map(esc).join(" · ")}</p>`:""}
        ${owners}
        <h2 class="sectionhead">Coverage</h2><p class="systemnote">${expected} scripted states · ${rows.length-expected} manual states · ${size.join(" × ")}. ${esc(system.coverage[1])}</p>${list}`;
}
choose("system","style",setStyle);
choose("system","hex",copy);
choose("system","go",area=>{v.area=area;v.query=$("search").value="";v.filter="all";location.hash="screens";});

function renderLibrary(){
    const list=art.pages.filter(p=>p.lang==="both"||p.lang===v.lang);
    const requested=location.hash.split("/")[1]||"PlanEN";
    const local=requested.replace(/(EN|PT)$/,v.lang==="pt-BR"?"PT":"EN");
    const page=list.find(p=>p.id===local)||list[0];
    const match=page&&list.find(p=>p.id===(page.id.startsWith("FH")?page.id.slice(2):"FH"+page.id));
    const switchMap=match?`<a class="link" data-map-pair href="#library/${esc(match.id)}">View ${esc(match.title)} →</a>`:"";
    const gallery=list.map(p=>`<a class="print" href="#library/${p.id}" ${p===page?'aria-current="true"':""}>
      <img loading="lazy" src="${esc(p.file)}" alt=""><span>${esc(p.title)}<small>${p.id} · ${p.width} × ${p.height}</small></span></a>`).join("");
    const slice=page?.slices?.filter(x=>x.lang===v.lang)||[];
    const notices=slice.length?`<ol class="savedlines">${slice.map(x=>`<li>
      <span class="overline">Row ${x.row+1}</span>${esc(x.text)}</li>`).join("")}</ol>`:"";
    const artboard=page?`<div class="shelf">
      <nav class="prints" aria-label="Guide sheets">${gallery}</nav>
      <div class="proof">
        <div class="detailrow"><h2>${esc(page.title)}</h2>
          <a href="${esc(page.file)}" target="_blank" rel="noopener" class="link">Open original ↗</a></div>
        <p class="systemnote">${esc(page.purpose)} ${switchMap}</p>
        <a class="printview" href="${esc(page.file)}" target="_blank" rel="noopener">
          <img src="${esc(page.file)}" alt="${esc(page.title)}" width="${page.width}" height="${page.height}"></a>
        <p class="systemnote"><code>${esc(page.source)}</code> · ${page.width} × ${page.height} · ${page.lang==="both"?"Shared":esc(page.lang)} · SHA-256 ${page.sha256.slice(0,12)}</p>
        <p class="systemnote">Guide recipe · <code>${esc(page.owner)}</code></p>
        ${notices}
      </div>
    </div>`:"";
    const missing=art.missing.length?`<details><summary>${art.missing.length} missing guide files</summary>
        <p class="systemnote">Generate these sheets in a prepared art checkout. ${art.missing.map(esc).join(" · ")}</p></details>`:"";
    const menu=art.launcher;
    const launcher=menu.lines?.length?`<div class="launchsheet"><pre>${esc(menu.lines.join("\n"))}</pre>
      <div><h3>Profiles and startup flags</h3>
      ${menu.entries.map(entry=>`<div class="startup"><kbd>${entry.key}</kbd><span>${esc(entry.slot)}
        <small>${esc(entry.flags.join(" ")||"Detect the current chapter")}</small></span></div>`).join("")}
      </div></div>`:"";
    $("library").innerHTML=`<p class="overline">Source material · ${art.pages.length} printed sheets</p><h1>Guide artwork</h1>
      <p class="lead">Check the original lettering, map and prompts. Change EN or PT to compare translations. The shared style selector affects live panels in the game.</p>
      ${artboard}${missing}
      <details><summary>How these pages reach the game</summary>
       <p class="systemnote">Edit the listed drawing recipe in District. <code>Tools/install.py</code> imports the sheets as UI textures. <code>Source/Regia/Guide.cpp</code> selects regions, adds interactive markings and maps pointer input. Review a fresh package after imports.</p>
       <p class="systemnote">The sheets show the art checkout at export time. Use Screens for dated captures from the executable.</p></details>
      <h2 class="sectionhead">Development launcher</h2>
      <p class="systemnote">The Windows menu comes from <code>District/Tools/ChapterMenu.cmd</code>. These lines are a read-only transcript. The launch choices below show which options share progress.</p>
      ${launcher}${menu.missing?.length?`<p class="systemnote">Missing launcher inputs · ${menu.missing.map(esc).join(" · ")}</p>`:""}`;
    const nav=$("library").querySelector(".prints");
    const current=nav?.querySelector("[aria-current]");
    if(current){
        nav.scrollTop=current.offsetTop-nav.clientHeight/2;
        nav.scrollLeft=current.offsetLeft-nav.clientWidth/2;
    }
}
function renderJourneys(){
    const cards=[...journeys.values()].map((tour,i)=>{
        const stack=tour.steps.map(step=>byId.get(step.screen));
        const cover=stack.find(r=>img(r)), viewed=stack.filter(r=>review(r)).length;
        const ready=stack.filter(r=>img(r)).length;
        const order=String(i+1).padStart(2,"0");
        return `<article class="tour">
            <button data-trip="${tour.id}" aria-label="Open ${esc(tour.title)}">
              <div class="tour-hero">${cover?`<img loading="lazy" alt="" src="${esc(img(cover).file)}">`:`<span>No images in this selection</span>`}
                <b>${order}</b><span class="go">${icon("play")}</span></div>
              <div class="tour-caption"><span class="smallhead">${tour.steps.length} steps · ${ready===stack.length?
                (viewed===stack.length?"Reviewed":viewed ? viewed+" reviewed" : "Ready") : ready+" captured"}</span>
                <h2>${esc(tour.title)}</h2><p>${esc(tour.purpose)}</p></div>
            </button>
            <details><summary>Jump to a step</summary><ol>${stack.map((r,index)=>`<li><button data-trip="${tour.id}" data-step="${r.id}">
               ${esc(title(r))}${review(r)?.vote==="issue"?" · Needs work":!img(r)?" · Pending":""}</button></li>`).join("")}</ol></details>
          </article>`;
    });
    $("journeys").innerHTML=`<p class="overline">${journeys.size} journeys · ${esc(variants[v.a].title)} · ${v.lang==="en"?"English":"Português"}</p>
      <h1>Player journeys</h1>
      <p class="lead">Follow an interaction from one screen to the next. Use the arrows to step through Unreal captures. Individual scenes can use different saves or staged encounters. Later journeys reveal the ending.</p>
      <div class="tours">${cards.join("")}</div>`;
}
function startJourney(id,step,angle=0){
    const route=journeys.get(id);
    if(!route)return;
    v.tour=id;
    v.visible=route.steps.map(item=>byId.get(item.screen));
    openScreen(v.visible.find(r=>r.id===step)?.id || v.visible[0].id,angle);
}
$("journeys").onclick=e=>{
    const el=e.target.closest("[data-trip]");
    if(el)startJourney(el.dataset.trip,el.dataset.step);
};
function renderNotes(){
    const entries=[...notes.values()].sort((a,b)=>b.when.localeCompare(a.when));
    const counts=entries.reduce((d,n)=>{d[n.vote || "memo"]++;return d;},{good:0,issue:0,memo:0});
    $("notes").innerHTML=`<p class="overline">Review log · This device</p><h1>Review</h1>
      <p class="lead">Decisions stay with the variant, language and original image. Export a file to share your notes or move them to another computer.</p>
      <div class="reportline">
        <button id="export" class="primary" ${entries.length?"":"disabled"}>${icon("down")}Export notes</button>
        <button id="upload" class="outline">${icon("up")}Import notes</button>
        <span class="good">${counts.good} approved</span><span class="issue">${counts.issue} need work</span><span>${counts.memo} notes</span>
      </div>` + (entries.length ? entries.map(n=>{
        const r=byId.get(n.id);
        const old=identity(r,n.variant,n.lang,n.angle||0).image!==n.image;
        const vote=n.vote==="issue"?"Needs work":n.vote==="good"?"Looks good":"Note";
        return `<div class="session">
          <div><div class="smallhead">${esc(variants[n.variant].title)} · ${n.lang} · <span class="${n.vote}">${vote}</span></div>
          <strong>${esc(n.lang==="en"?r.title:r.pt)}${r.piece?" · "+(n.angle||0)+"°":""}</strong>
          <p>${esc(r.id)} · ${new Date(n.when).toLocaleString()}${old?" · Previous capture":""}</p></div>
          <button class="outline" data-review="${esc(noteKey(n))}">${old?"View current screen":"Open screen"}</button>
          ${n.region ? `<p class="region-size">${esc(ReviewRegion.describe(n.region,old?null:size))}</p>`:""}
          ${n.note ? `<p class="note">${esc(n.note)}</p>`:""}
          <div class="reportline"><button class="link" data-copy="${esc(noteKey(n))}">Copy handoff</button>
          <button class="link" data-delete="${esc(noteKey(n))}">Remove</button></div></div>`;
      }).join("") : `<div class="empty"><h2>No decisions yet</h2><p>Open a screen to add a note or record a decision.</p><button class="outline" id="backToScreens">Explore screens</button></div>`);
    if($("backToScreens"))$("backToScreens").onclick=()=>location.hash="screens";
    $("upload").onclick=()=>$("import").click();
    $("export").onclick=()=>{
        const payload={schema:1,project:"Regia",level,exported:new Date().toISOString(),notes:entries};
        const url=URL.createObjectURL(new Blob([JSON.stringify(payload,null,2)],{type:"application/json"}));
        const a=document.createElement("a");a.href=url;
        a.download="Regia-"+level+"-Review-"+new Date().toISOString().slice(0,10)+".json";
        a.click();setTimeout(()=>URL.revokeObjectURL(url),5000);
    };
}
choose("notes","review",key=>{
    const n=notes.get(key); v.lang=n.lang; v.a=n.variant; v.b=other(v.a);
    if(n.region)v.compare="single";
    v.visible=rows;openScreen(n.id,n.angle||0);
});
choose("notes","copy",key=>{const n=notes.get(key);copy(handoff(n,byId.get(n.id)));});
choose("notes","delete",key=>{
    if(confirm("Remove this review entry from this device?")){notes.delete(key);persist();renderNotes();}
});
$("import").onchange=async e=>{
    const file=e.target.files[0];e.target.value="";if(!file)return;
    try{
        if(file.size>12*1024*1024)throw new Error("Review file is too large.");
        const data=JSON.parse(await file.text());
        if((data.level===undefined?"HagiaSophia":data.level)!==level)throw new Error("Choose review notes for "+place+".");
        if(data.schema!==1 || data.project!=="Regia" || !Array.isArray(data.notes) ||
           data.notes.length>5000 || !data.notes.every(validNote))throw new Error("Choose a Regia review made with these screen and variant IDs.");
        let added=0;
        for(const n of data.notes){
            if(!notes.has(noteKey(n))){notes.set(noteKey(n),n);added++;}
        }
        persist();renderNotes();
        notify(`Added ${added} reviews. Kept ${data.notes.length-added} existing entries unchanged.`);
    }catch(error){notify(error.message);}
};
function route(){
    const [page,id,variant,lang,next,last]=location.hash.slice(1).split("/");
    if($("viewer").open){zoom(false);$("viewer").close();}
    v.page=pages.includes(page)?page:"screens";
    if(page==="journey"&&journeys.has(id)){
        v.page="journeys";
        if(variantNames.includes(lang))v.a=lang;
        v.b=other(v.a);
        if(langs.includes(next))v.lang=next;
        render();startJourney(id,variant,Number(last));return;
    }
    if(page==="screen"&&byId.has(id)){
        if(variantNames.includes(variant))v.a=variant;
        v.b=other(v.a);
        if(langs.includes(lang))v.lang=lang;
        v.area="all";v.filter="all";v.query=$("search").value="";
        render();openScreen(id,Number(next));return;
    }
    render();window.scrollTo(0,0);
}
window.addEventListener("hashchange",route);
$("keys").onclick=()=>$("shortcuts").showModal();
$("closekeys").onclick=()=>$("shortcuts").close();
document.addEventListener("keydown",e=>{
    if(e.ctrlKey||e.altKey||e.metaKey||$("shortcuts").open ||
       e.target.closest("textarea,input,select,[contenteditable]"))return;
    const k=e.key.toLowerCase();
    if(k==="?"){$("keys").click();return;}
    if(k==="l"){setLanguage(v.lang==="en"?"pt-BR":"en");return;}
    if($("viewer").open){
        if(k==="["||k==="]"){e.preventDefault();turn((v.angle+(k==="]"?90:270))%360);return;}
        if(k==="arrowright" || k==="arrowleft"){
            e.preventDefault();move(k==="arrowright"?1:-1);return;
        }
        if(k==="1"||k==="2")all("[data-vote]",$("vote"))[Number(k)-1].click();
        if(k==="c"){v.compare=({single:"wipe",wipe:"pair",pair:"single"})[v.compare];paint();}
        if(k==="f")zoom(!v.zoom);
    }else if(k==="/"&&v.page==="screens"){e.preventDefault();$("search").focus();}
});
route();
})();

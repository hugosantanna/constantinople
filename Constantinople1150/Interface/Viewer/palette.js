// A self-contained study of the shared painter. The published styles and native frames stay read-only.
"use strict";
(() => {
const roles = "Ivory Gold Honey Brass Ink Slate Mist Smoke Edge Light Up Down Azure Rose".split(" ");
const pairs = ["Ink","Slate","Ivory","Mist","Gold","Honey","Brass","Edge","Light","Smoke","Up","Down","Azure","Rose"];
const textKeys = ["title","subtitle","description"];
const limits = {corners:[0,175], stroke:[65,180]};
const idPattern = /^[a-z][a-z0-9]*(?:-[a-z0-9]+)*$/;
const reserved = /^(con|prn|aux|nul|com[1-9]|lpt[1-9])$/;
const validID = s => typeof s === "string" && s.length <= 32 && idPattern.test(s) && !reserved.test(s);
const validText = s => typeof s === "string" && s.trim().length && [...s].length < 1000 &&
    !/[^\p{L}\p{M}\p{N}\p{P}\p{S} ]/u.test(s);
const hex = s => typeof s === "string" && /^[0-9a-f]{6}$/i.test(s);
const inRange = (k,v) => Number.isInteger(v) && v >= limits[k][0] && v <= limits[k][1];
const exact = (o, keys) => !!o && typeof o === "object" && !Array.isArray(o) &&
    Object.keys(o).length === keys.length && keys.every(k => Object.prototype.hasOwnProperty.call(o,k));

function unpack(style, embedded = false) {
    const keys = ["id",...textKeys,"shape","palette"];
    if (embedded && Object.prototype.hasOwnProperty.call(style || {}, "wire")) keys.push("wire");
    if (!exact(style, keys)) throw new Error("Choose one complete style.json with exactly the six variant fields.");
    if (typeof style.id === "string" && reserved.test(style.id)) throw new Error("That ID is reserved by Windows.");
    if (!validID(style.id)) throw new Error("Use a variant ID of up to 32 lowercase letters, digits and single hyphens, starting with a letter.");
    if (!textKeys.every(k => validText(style[k]))) throw new Error("Each text field needs a single line of 1–999 printable characters.");
    const {palette,shape} = style;
    if (!exact(palette,roles) || !roles.every(k => hex(palette[k])))
        throw new Error("Include all 14 colour roles as six hex digits each, without #.");
    if (!exact(shape,["corners","stroke","flower"]) || typeof shape.flower !== "boolean" ||
        !inRange("corners",shape.corners) || !inRange("stroke",shape.stroke))
        throw new Error("Use whole percentages for corners (0–175) and stroke (65–180), and true or false for flower.");
    if (keys.includes("wire")) {
        const controls=[shape.corners,shape.stroke,Number(shape.flower)].map(n=>n.toString(16).padStart(2,"0"));
        const wire=roles.map(k=>palette[k].toLowerCase()).concat(controls).join("");
        if(style.wire!==wire)throw new Error("The native palette payload differs from the style.");
    }
    const fields = {id:style.id, title:style.title, subtitle:style.subtitle, description:style.description,
        corners:String(shape.corners), stroke:String(shape.stroke), flower:shape.flower};
    for (const k of roles) fields[k] = palette[k].toUpperCase();
    return fields;
}

function pack(draft) {
    const {id,title,subtitle,description} = draft;
    const palette = Object.fromEntries(roles.map(k => [k,draft[k].toLowerCase()]));
    const shape = {corners:Number(draft.corners), stroke:Number(draft.stroke), flower:draft.flower};
    return {id,title,subtitle,description,shape,palette};
}

async function readStyle(file) {
    if (!/\.json$/i.test(file.name)) throw new Error("Choose a file with a .json extension.");
    if (!file.size || file.size > 65536) throw new Error("Choose a nonempty JSON file up to 64 KiB.");
    let source, parsed;
    try {
        source = new TextDecoder("utf-8",{fatal:true}).decode(await file.arrayBuffer());
        parsed = JSON.parse(source);
    } catch { throw new Error("Choose a readable UTF-8 JSON file."); }
    // JSON.parse loses repeated keys and treats 65.0 as an integer. The CLI
    // rejects both. No key is shared between objects in this schema.
    const seen = new Set();
    for (const token of source.matchAll(/("(?:[^"\\]|\\.)*")(\s*:)?|-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?/g)) {
        if (!token[1] && /[.eE]/.test(token[0])) throw new Error("Write percentages as plain integers.");
        if (!token[2]) continue;
        const key = JSON.parse(token[1]);
        if (seen.has(key)) throw new Error("Repeated JSON field. Each field must occur once.");
        seen.add(key);
    }
    return unpack(parsed);
}

function ratio(colours, fg, bg) {
    function lightness(rgb) {
        return [0.2126,0.7152,0.0722].reduce((sum,weight,i) => {
            const x = parseInt(rgb.slice(2*i,2*i+2),16) / 255;
            return sum + weight * (x <= .04045 ? x / 12.92 : ((x+.055)/1.055)**2.4);
        },0);
    }
    const a = lightness(colours[fg]), b = lightness(colours[bg]);
    return (Math.max(a,b)+.05)/(Math.min(a,b)+.05);
}

function el(tag, cls, ...children) {
    const node = document.createElement(tag);
    if (cls) node.className = "rp-"+cls;
    node.append(...children);
    return node;
}
function svg(tag, attrs, ...children) {
    const node = document.createElementNS("http://www.w3.org/2000/svg",tag);
    for (const [name,value] of Object.entries(attrs)) node.setAttribute(name,value);
    node.append(...children);
    return node;
}
function button(label, action, cls = "btn", glyph = "") {
    const b = el("button",cls);
    b.type = "button";
    if (glyph) {
        const paths = {
            save:"M12 3v12m-5-5 5 5 5-5M4 15v5h16v-5",
            open:"M12 15V3m-5 5 5-5 5 5M4 15v5h16v-5",
            undo:"M9 5 3 11l6 6M4 11h10a6 6 0 0 1 6 6",
            redo:"m15 5 6 6-6 6m5-6H10a6 6 0 0 0-6 6",
            revert:"M4 4v6h6M4 10a8 8 0 1 1 2 8"
        };
        b.append(svg("svg",{viewBox:"0 0 24 24",width:18,height:18,fill:"none",stroke:"currentColor",
            "stroke-width":1.7,"stroke-linecap":"round","stroke-linejoin":"round","aria-hidden":true},svg("path",{d:paths[glyph]})));
    }
    b.append(label);
    b.onclick=action;
    return b;
}
function pick(label, choices, current) {
    const select = el("select","select");
    select.setAttribute("aria-label",label);
    for (const [value,text] of choices) select.add(new Option(text,value));
    select.value=current;
    return select;
}
function input(type,label) {
    const box=el("input",type);
    box.type=type;
    box.setAttribute("aria-label",label);
    return box;
}

// The sample contains isolated letters, rules and colour chips only.
function specimen(c) {
    const scale = Number(c.stroke)/100, cut = Number(c.corners)*.16;
    const paint = k => "#"+c[k];
    const plate = (m,edge,opacity) => {
        const x=240-m, y=204-m, d=Math.max(0,cut-(m-10)*.55);
        const points=[[m+d,m],[x-d,m],[x,m+d],[x,y-d],[x-d,y],[m+d,y],[m,y-d],[m,m+d]];
        return svg("polygon",{points:points.map(p=>p.join(",")).join(" "),fill:edge==="Edge"?"none":paint("Slate"),
            stroke:paint(edge),"stroke-opacity":opacity,"stroke-width":scale*(edge==="Edge"?1:1.8)});
    };
    const sample=svg("svg",{viewBox:"0 0 240 204","aria-hidden":true,focusable:false},
        svg("rect",{width:240,height:204,fill:paint("Ink")}),plate(10,"Brass",1),plate(15,"Edge",.6),
        svg("text",{x:120,y:81,"text-anchor":"middle","font-family":"var(--serif,Georgia,serif)","font-size":76,
            "font-weight":600,fill:paint("Ivory")},"Aa"),
        svg("text",{x:123,y:112,"text-anchor":"middle","font-size":19,"letter-spacing":6,fill:paint("Mist")},"1150"),
        svg("path",{d:"M37 134H203",stroke:paint("Brass"),"stroke-width":scale*1.65}));
    if (c.flower) {
        const points = Array.from({length:16},(_,i)=>{
            const a=i*Math.PI/8, r=i%2 ? 4.5 : 11;
            return [120+r*Math.cos(a),134+r*Math.sin(a)].join(",");
        });
        sample.append(svg("path",{d:"M108 134l12-12 12 12-12 12z",fill:paint("Ink")}),
            svg("polygon",{points:points.join(" "),fill:paint("Gold")}),
            svg("circle",{cx:120,cy:134,r:2.2,fill:paint("Ink")}),
            svg("path",{d:"M100 134l3-3 3 3-3 3zM134 134l3-3 3 3-3 3z",fill:paint("Gold")}));
    }
    ["Light","Honey","Gold","Smoke","Up","Azure","Rose","Down"].forEach((key,i)=>{
        sample.append(svg("rect",{x:33+i*22,y:156,width:20,height:14,fill:paint(key)}));
    });
    return sample;
}

function contrastPanel() {
    const options=roles.map(k=>[k,k]);
    const fg=pick("Contrast foreground",options,"Azure"), bg=pick("Contrast background",options,"Ink");
    const fields=[];
    const body=el("tbody");
    const table=el("table","readings",
        el("thead","",el("tr","",...["Text / surface","Base","Draft","4.5∶1"].map(s=>el("th","",s)))),body);
    table.setAttribute("aria-label","Contrast ratios on solid pigments");
    for (const [a,b] of [["Ivory","Ink"],["Ivory","Slate"],["Mist","Slate"],["Gold","Ink"],["Ink","Honey"],["Rose","Slate"],[fg,bg]]) {
        const label=el("th","",a," / ",b);
        label.scope="row";
        const left=el("td"), right=el("td"), result=el("td");
        body.append(el("tr","",label,left,right,result));
        fields.push((base,draft)=>{
            const x=typeof a==="string"?a:a.value, y=typeof b==="string"?b:b.value;
            const value=ratio(draft,x,y);
            left.textContent=ratio(base,x,y).toFixed(2);
            right.textContent=value.toFixed(2);
            result.textContent=value>=4.5 ? "Meets" : "Low";
            result.className=value>=4.5 ? "rp-pass" : "rp-low";
        });
    }
    return {
        node:el("section","contrast",el("h2","","Text contrast"),table,
            el("p","hint","Target 4.5∶1 on solid colours. Check translucency and lighting in the game.")),
        sync(base,draft) {
            const update=()=>fields.forEach(draw=>draw(base,draft));
            fg.onchange=bg.onchange=update;
            update();
        }
    };
}

const mounts=new WeakMap();
let serial=0;
window.mountPalette=function mountPalette(container,data) {
    // A viewer render (for example, a language change) must not reset a draft.
    const previous=mounts.get(container);
    if(previous) {
        if(previous.parentElement!==container) container.replaceChildren(previous);
        return previous;
    }
    const available=new Map();
    const taken=new Set(Object.keys(data?.variants || {}));
    for(const [id,item] of Object.entries(data?.variants || {})) {
        try {
            const base=unpack(item,true);
            if(base.id===id) available.set(id,base);
        } catch { /* A malformed reference cannot be used in a study. */ }
    }
    if (!available.size) {
        const message=el("p","error","No complete style is available for this study.");
        message.setAttribute("role","alert");
        container.replaceChildren(message);
        return message;
    }
    const uid="rp"+(++serial)+"-";
    const root=el("div","studio");
    mounts.set(container,root);
    container.replaceChildren(root);
    const initial=document.getElementById("variant")?.value;
    let base=available.get(initial)||available.get("regia")||available.values().next().value;
    const choices=Array.from(available,([id,style])=>[id,style.title]);
    const baseSelect=pick("Comparison base",choices,base.id);
    const fields=new Map(), undo=[], redo=[];
    let draft=fork(base), group=null, sequence=0, pending=false;
    const status=el("div","status");
    status.setAttribute("role","status");
    const count=el("span","count");
    const command=el("code","command");
    const warning=el("p","warning");
    warning.setAttribute("aria-live","polite");
    const file=input("file","Import a style JSON file");
    file.hidden=true;
    file.accept="application/json,.json";
    const importButton=button("Import JSON",()=>file.click(),"btn","open");
    const download=button("Download JSON",save,"primary","save");
    const bottom=button("Download JSON",save,"primary","save");
    const undoButton=button("Undo",()=>move(undo,redo),"btn","undo");
    const redoButton=button("Redo",()=>move(redo,undo),"btn","redo");
    const useBase=button("Use as draft",()=> {
        replace(fork(base));
        announce("Copied "+base.title+" to the draft. Undo restores your last edit.");
    });
    useBase.title="Replace the draft with a new copy of this base";
    const preview=el("div","proofs");
    const contrast=contrastPanel();
    const chipGrid=el("div","chips");
    for (const key of pairs) chipGrid.append(pigment(key));
    const flower=input("checkbox","Flower on rules");
    flower.onchange=()=>edit("flower",flower.checked);
    const decoration=el("label","flower",flower,el("span","","Flower on rules"));
    const shapes=el("section","shapes",el("h2","","Corners & rules"),
        scaleRow("corners","Corner cut"),scaleRow("stroke","Stroke weight"),decoration);
    const title=metadata("title","Title");
    const id=metadata("id","New ID");
    const details=el("section","details",el("h2","","New variant"),
        el("div","meta",title,id,metadata("subtitle","Subtitle"),metadata("description","Description")),
        el("div","handoff",el("div","",el("p","hint","Download to keep your edits. From the Interface folder, run this command with the path to your file."),command),bottom));
    root.append(
        el("div","heading",el("div","",el("p","eyebrow","Design system"),el("h1","","Palette workshop"),
            el("p","intro","Compare colours and rules, then export a new Unreal variant.")),
            el("div","actions",file,importButton,download)),
        el("div","tools",
            el("label","base","Compare with",baseSelect),useBase,count,el("div","history",undoButton,redoButton)),
        status,warning,
        el("div","workspace",
            el("div","editor",el("section","pigments",el("div","subhead",el("h2","","Pigments"),
                el("span","hint","Select a swatch or enter six hex digits.")),chipGrid),shapes),
            el("div","study",el("section","specimens",el("h2","","Materials study"),preview,
                el("p","hint","These samples show pigment and line weight. Only native Unreal captures appear in Screens.")),contrast.node)
        ),details
    );

    function unused(id) {
        for(let i=1;;i++) {
            const suffix="-study"+(i===1?"":"-"+i);
            const name=id.slice(0,32-suffix.length).replace(/-+$/,"")+suffix;
            if(!taken.has(name))return name;
        }
    }
    function fork(style) {
        return {...style,id:unused(style.id),title:[...style.title].slice(0,985).join("")+" study",
            description:"Compare the shared pigments and rules with "+[...style.title].slice(0,160).join("")+" in native captures."};
    }
    function announce(message,problem=false) {
        status.classList.toggle("rp-error",problem);
        status.textContent=message;
    }
    function sync() {
        group=null;
        paint();
    }
    function replace(next, edited=null) {
        if (!edited || group!==edited) {
            undo.push(draft);
            if (undo.length>80)undo.shift();
        }
        group=edited;
        redo.length=0;
        draft=next;
        sequence++;
        announce("");
        paint(edited);
    }
    function edit(key,value,control=null) {
        if(draft[key]!==value) replace({...draft,[key]:value},control);
    }
    function move(source,destination) {
        if(!source.length)return;
        destination.push(draft);
        draft=source.pop();
        sequence++;
        announce("");
        sync();
    }
    root.addEventListener("keydown",event=>{
        if(!(event.ctrlKey||event.metaKey) || event.altKey ||
            event.target.closest("textarea,input[type=text],input[type=number]"))return;
        const k=event.key.toLowerCase();
        if(k!=="z" && k!=="y")return;
        event.preventDefault();
        if(k==="y"||event.shiftKey)move(redo,undo);
        else move(undo,redo);
    });
    baseSelect.onchange=()=>{
        base=available.get(baseSelect.value);
        sync();
        announce("Comparing with "+base.title+". The draft is unchanged.");
    };

    function attach(key,control,read,output) {
        const problem=el("small","error");
        problem.id=uid+key+"-error";
        problem.hidden=true;
        control.setAttribute("aria-describedby",problem.id);
        control.oninput=()=>edit(key,read(),control);
        control.onblur=sync;
        fields.set(key,{control,problem,output});
        return problem;
    }
    function revert(key,label) {
        const restore=button("",()=>edit(key,base[key]),"revert","revert");
        restore.setAttribute("aria-label","Restore "+label+" from base");
        restore.title="Restore "+label+" from base";
        return restore;
    }
    function pigment(key) {
        const description=data.system?.roles?.[key];
        const picker=input("color","Pick "+key);
        picker.oninput=()=>edit(key,picker.value.slice(1).toUpperCase(),picker);
        picker.onchange=sync;
        picker.onblur=sync;
        const swatch=el("span","swatch",picker);
        const reset=revert(key,key);
        const code=input("text",key+" hex");
        code.autocomplete="off";
        code.spellcheck=false;
        const label=el("span","role",el("strong","",key),
            el("small","",typeof description==="string"?description:""));
        const chip=el("div","chip",swatch,label,el("label","hex","#",code),reset);
        const error=attach(key,code,()=>code.value.trim().replace(/^#/,"").toUpperCase(),(safe,editing)=>{
            if(editing!==code)code.value=draft[key];
            if(editing!==picker)picker.value="#"+safe[key];
            const changed=base[key]!==draft[key];
            chip.classList.toggle("rp-changed",changed);
            reset.disabled=!changed;
            reset.title=key+" in base #"+base[key]+" · Restore";
            code.setAttribute("aria-description","Base #"+base[key]);
            swatch.style.background="linear-gradient(135deg,#"+base[key]+" 0 26%,#"+safe[key]+" 27% 100%)";
            swatch.title="Pick "+key+" · Base #"+base[key];
        });
        chip.append(error);
        return chip;
    }
    function scaleRow(key,name) {
        const slider=input("range",name+" slider");
        const number=input("number",name+" percent");
        const reset=revert(key,name);
        for(const box of [slider,number]) {
            [box.min,box.max]=limits[key];
            box.step="1";
        }
        slider.oninput=()=>edit(key,slider.value,slider);
        slider.onchange=sync;
        slider.onblur=sync;
        const reference=el("small");
        const error=attach(key,number,()=>number.value,(safe,editing)=>{
            if(editing!==number)number.value=draft[key];
            if(editing!==slider)slider.value=safe[key];
            slider.setAttribute("aria-valuetext",safe[key]+"%");
            reference.textContent="Base "+base[key]+"%";
            reset.disabled=base[key]===draft[key];
        });
        return el("div","scale",el("span","role",el("strong","",name),reference),
            slider,el("label","percent",number,"%"),reset,error);
    }
    function metadata(key,label) {
        const box=key==="description"?el("textarea","textarea"):input("text",label);
        box.autocomplete="off";
        box.id=uid+key;
        box.maxLength=key==="id"?64:1998;
        if(key==="id")box.spellcheck=false;
        if(key==="description")box.rows=2;
        const error=attach(key,box,()=>box.value,(_,editing)=>{
            if(editing!==box)box.value=draft[key];
        });
        const name=el("label","",label);
        name.htmlFor=box.id;
        return el("div",key==="description"||key==="subtitle"?"wide":"field",name,box,error);
    }
    function problem(key,value) {
        if(key==="id"){
            if(reserved.test(value))return "That name is reserved by Windows.";
            if(!validID(value))return "Start with a lowercase letter. Use up to 32 lowercase letters, digits and single hyphens.";
            if(taken.has(value))return "That ID already exists. Choose a new one.";
        } else if(textKeys.includes(key)){
            if(!validText(value))return "Enter one line of 1–999 printable characters.";
        } else if(roles.includes(key)) {
            if(!hex(value))return "Enter six hex digits (0–9, A–F).";
        } else if(!/^\d+$/.test(value) || !inRange(key,Number(value))) {
            return "Use a whole number from "+limits[key].join(" to ")+".";
        }
        return "";
    }

    function paint(editing=null) {
        const safe={...draft};
        const invalid=[];
        for(const [key,field] of fields) {
            const message=problem(key,draft[key]);
            field.problem.hidden=!message;
            field.problem.textContent=message;
            field.control.setAttribute("aria-invalid",String(!!message));
            if(message) {
                safe[key]=base[key];
                invalid.push(key);
            }
            field.output(safe,editing);
        }
        flower.checked=draft.flower;
        decoration.title="Base ornament "+(base.flower?"on":"off");
        const changed=[...roles,"corners","stroke","flower"].filter(k=>base[k]!==draft[k]).length;
        count.textContent=changed===0?"Matches base":changed+" change"+(changed===1?"":"s");
        count.title="Changes to the 14 colours and three shape controls";
        undoButton.disabled=!undo.length;
        redoButton.disabled=!redo.length;
        download.disabled=bottom.disabled=!!invalid.length||pending;
        importButton.disabled=pending;
        warning.textContent=invalid.length?"Check "+invalid.join(", ")+". Invalid study values use the base.":"";
        command.textContent="python -B atlas.py import-style "+(invalid.includes("id")?"<file>":draft.id+".json");
        function sample(label,style) {
            return el("figure","sheet",el("figcaption","",el("span","",label),el("strong","",style.id)),specimen(style));
        }
        preview.replaceChildren(sample("Base",base),sample("Draft",safe));
        contrast.sync(base,safe);
    }

    file.onchange=async ()=>{
        const selected=file.files[0];
        file.value="";
        if(!selected)return;
        const snapshot=sequence;
        pending=true;
        paint();
        try {
            const next=await readStyle(selected);
            if(snapshot!==sequence)throw new Error("The draft changed during import. Choose the file again.");
            const prior=next.id;
            if(taken.has(prior))next.id=unused(prior);
            replace(next);
            announce("Imported "+prior+(next.id!==prior?" as "+next.id:"")+". Undo restores the previous draft.");
        } catch(err) {
            announce(err.message+" Draft kept.",true);
        } finally {
            pending=false;
            paint();
        }
    };
    function save() {
        if(download.disabled)return;
        const style=pack(draft);
        unpack(style);
        const url=URL.createObjectURL(new Blob([JSON.stringify(style,null,2)+"\n"],{type:"application/json"}));
        const a=el("a");
        a.href=url;
        a.download=style.id+".json";
        a.hidden=true;
        root.append(a);
        a.click();
        a.remove();
        setTimeout(()=>URL.revokeObjectURL(url),5000);
        announce("Exported "+style.id+".json. Use the import command under New variant to install it.");
    }
    sync();
    return root;
};
})();

import { Library } from '../Engine/actors.mjs'
import { Atelier, studioLights } from '../Engine/atelier.mjs'
import { complexionMap } from '../Engine/crowd-material.mjs'
import { download } from '../Interface/elements.mjs'
import { controls,neutral,validateFace,validateRecipe } from './face-field.mjs'
import { Draft,FaceSession } from './face-session.mjs'
import { words } from './face-words.mjs'
import { pinsFor } from './face-pin.mjs'

const $=id=>document.getElementById(id)
const query=new URLSearchParams(location.search)
const choice=(key,options,otherwise)=>options.includes(query.get(key))?query.get(key):otherwise
function number(key,lo,hi,otherwise) {
  const value=Number(query.get(key))
  return query.has(key) && Number.isFinite(value) && value>=lo && value<=hi?value:otherwise
}
const keys=['idle','talk','point','inspect','walk','run','guard']
const lamps=Object.keys(studioLights)
const library=new Library()
const ui=new Map()
let lang=choice('lang',['en','pt'],'en')
let t=words(lang),stock,draft,desk,session,actor,motions,actors
let angle=number('turn',-180,180,27),mode=choice('light',lamps,'silk')
let timer,loading=true,pending=null,previous=0,frameId=0
let pins,pinned=false,feature='tip',drag=null
const fmt=(n,d=2)=>n.toFixed(d).replace('.',lang==='pt'?',':'.')
const text=(key,value)=>{ if ($(key).textContent!==value) $(key).textContent=value }
const press=(node,on)=>node.setAttribute('aria-pressed',String(on))
const firstName=id=>library.assets[id].name[lang]
const output=(message,error=false)=>{
  clearTimeout(timer)
  const id=$('dialog').open?'response':'status'
  text(id,message)
  $(id).classList.toggle('error',error)
  if (id==='status') timer=setTimeout(()=>{text('status',t.status);$('status').classList.remove('error')},4200)
}
function refresh() {
  text('name',firstName(actor))
  text('role',library.assets[actor].trade?.[lang]||'')
  $('cast').href='/workshop.html?'+new URLSearchParams({asset:actor,lang,frame:'face',clip:'talk'})
  for(const el of document.querySelectorAll('[data-t]')) el.textContent=t[el.dataset.t]
  for(const id of ['who','reference','split','motion','time','angle']) $(id).setAttribute('aria-label',t[id]||t.key)
  $('blink').title=t.nextBlink
  $('lang').textContent=t.lang
  document.documentElement.lang=lang==='pt'?'pt-BR':'en'
  document.title=t.title+' · '+firstName(actor)
  $('who').replaceChildren(...actors.map(id=>new Option(firstName(id),id)))
  $('who').value=actor
  $('motion').replaceChildren(...motions.map(k=>new Option(t[k],k)))
  $('motion').value=desk.clip
  text('play',desk.playing?t.pause:t.play)
  const ref=$('reference').value||choice('ref',['none','base','plain'],'none')
  $('reference').replaceChildren(...['none','base','plain'].map(k=>new Option(t[k],k)))
  $('reference').value=ref
  for(const button of document.querySelectorAll('[data-lamp]')) {
    const k=button.dataset.lamp
    button.setAttribute('aria-label',t[k])
    button.title=t[k]
    button.style.setProperty('--light',studioLights[k].key)
    button.style.setProperty('--shade',studioLights[k].floor)
  }
  document.querySelector('[data-angle="34"]').setAttribute('aria-label',t.side)
  sliders()
  sync()
  divider()
}
function divider() {
  const ref=$('reference').value
  $('split').disabled=$('cut').hidden=$('tags').hidden=ref==='none'
  $('cut').style.left=$('split').valueAsNumber/10+'%'
  text('before',t[ref])
  desk.dirty=true
}
function sliders() {
  const nodes=[]
  ui.clear()
  let last
  for(const part of stock.controls) {
    if (last!==part.group) {
      const h=document.createElement('h3')
      h.textContent=t[part.group]
      nodes.push(h)
      last=part.group
    }
    const label=document.createElement('label'),value=document.createElement('button')
    const field=document.createElement('input'),row=document.createElement('div')
    row.className='tool'
    field.type='range'
    field.id='f-'+part.id
    field.min=-1
    field.max=1
    field.step=.01
    label.htmlFor=field.id
    label.textContent=part[lang]
    value.title=t.clear
    value.setAttribute('aria-label',t.clear+' · '+label.textContent)
    const select=()=>{
      pending={...(pending||session.current),[part.id]:field.valueAsNumber}
      display(part,pending[part.id])
    }
    field.addEventListener('input',select)
    field.addEventListener('focus',()=>{ feature=part.id;placePin() })
    field.addEventListener('change',()=>{select();flush(true)})
    value.onclick=()=>edit({[actor]:{...session.current,[part.id]:0}})
    row.append(label,value,field)
    ui.set(part.id,{field,value})
    nodes.push(row)
  }
  $('sliders').replaceChildren(...nodes)
}
function display(part,n) {
  const {field,value}=ui.get(part.id)
  const visible=(n>0?'+':'')+fmt(n*part.range,part.unit==='%'?1:2)+' '+part.unit
  value.textContent=visible
  value.classList.toggle('changed',n!==session.profile.values[part.id])
  field.value=n
  field.setAttribute('aria-valuetext',visible)
}
function placePin() {
  const holder=$('feature'),thumb=$('pin')
  if (!pinned || !pins || loading) { holder.hidden=true;return }
  for(const [key,{field}] of ui) field.parentElement.classList.toggle('active',key===feature)
  const p=pins(feature,desk.camera,desk.canvas)
  if (!p) { holder.hidden=true;return }
  const w=desk.canvas.clientWidth,h=desk.canvas.clientHeight
  if (!drag && (p.x<19 || p.y<19 || p.x>w-19 || p.y>h-19)) { holder.hidden=true;return }
  const part=stock.controls.find(k=>k.id===feature)
  const {value,field}=ui.get(feature)
  if (holder.hidden) holder.hidden=false
  holder.style.transform='translate('+p.x+'px,'+p.y+'px)'
  text('pin-label',part[lang]+'  ·  '+value.textContent)
  const tag=$('pin-label'),margin=tag.offsetWidth/2+6
  // Keep the eyes in view while adjusting the bridge. At narrow widths
  // the caption fits in the gap above the camera buttons.
  const side=p.x>w/2?-1:1
  const span=Math.max(p.x,w-p.x)
  const beside=span>margin*2+45
  tag.style.left=(beside?side*(margin+29):w/2-p.x)+'px'
  tag.style.top=(beside?tag.offsetHeight/2:p.y>h*.66?106-p.y:h-68-p.y)+'px'
  thumb.setAttribute('aria-label',part[lang])
  thumb.setAttribute('aria-valuenow',field.value)
  thumb.setAttribute('aria-valuetext',value.textContent)
}
function pinValue(n,commit) {
  const value=Math.max(-1,Math.min(1,Math.round(n*100)/100))
  pending={...(pending||session.current),[feature]:value}
  display(stock.controls.find(k=>k.id===feature),value)
  if (commit) flush(true)
}
function sync() {
  for(const part of stock.controls) display(part,session.current[part.id])
  $('undo').disabled=!draft.canUndo
  $('redo').disabled=!draft.canRedo
  $('restore').disabled=controls.every(k=>session.current[k]===session.profile.values[k])
  $('zero').disabled=controls.every(k=>session.current[k]===0)
  text('status',t.status)
  $('status').classList.remove('error')
}
function flush(commit=false) {
  try {
    if (pending) {
      session.fit(pending)
      pending=null
    }
    if (commit) {
      draft.record({[actor]:session.current})
      sync()
    }
  } catch(error) {
    pending=null
    session.fit(draft.values[actor])
    sync()
    output(t[error.message]||t.values,true)
  }
}
function edit(changes) {
  if (loading) return
  pending=null
  if (changes[actor]) session.fit(changes[actor])
  draft.record(changes)
  sync()
}
function undo(amount) {
  if (loading || !draft.move(amount)) return
  pending=null
  try {
    session.fit(draft.values[actor])
    sync()
  } catch(error) {
    draft.move(-amount)
    output(t[error.message]||t.values,true)
  }
}
function light(key,turn=studioLights[key].angle) {
  mode=key
  desk.light={...studioLights[key],angle:turn}
  document.body.dataset.light=key
  $('angle').value=turn
  text('degrees',turn+'°')
  for(const el of document.querySelectorAll('[data-lamp]')) press(el,el.dataset.lamp===key)
  desk.illuminate()
}
function turnCamera(yaw,initial=false) {
  angle=yaw
  const r=yaw*Math.PI/180
  desk.frame('face')
  const {orbit,camera}=desk
  const aspect=camera.aspect
  const height=Math.max(.367,.284/aspect)
  const distance=height/(2*Math.tan(camera.fov*Math.PI/360))
  orbit.target.z-=.018
  orbit.target.y+=.004
  camera.position.set(Math.sin(r),.012,Math.cos(r)).normalize().multiplyScalar(distance).add(orbit.target)
  if (initial && query.has('camera')) {
    const pose=query.get('camera').split(',').map(Number)
    if (pose.length===6 && pose.every(n=>Number.isFinite(n)&&Math.abs(n)<5)) {
      orbit.target.fromArray(pose,3)
      camera.position.fromArray(pose)
    }
  }
  orbit.enableDamping=false
  orbit.update()
  orbit.enableDamping=true
  desk.moved=true
  desk.turning=false
  press($('turn'),false)
  desk.dirty=true
}
function motion(key,time=0) {
  desk.start(key,null,time)
  $('time').max=desk.action.seconds
  $('blink').disabled=!desk.action.blinks?.length
  $('motion').value=key
  clock()
}
function clock() {
  const time=desk.time
  if ($('time').valueAsNumber!==time) $('time').value=time
  text('timecode',fmt(time,3)+' s')
}
function playing(on) {
  desk.playing=on
  text('play',on?t.pause:t.play)
}
async function choose(id,first=false) {
  if (!first && id===actor) return
  loading=true
  $('loading').hidden=false
  $('who').disabled=$('files').disabled=true
  $('progress').value=0
  text('loadLabel',t.loading)
  $('sliders').inert=true
  $('feature').hidden=true
  drag=pins=null
  document.querySelector('aside').inert=true
  document.querySelector('.playback').inert=true
  session?.release()
  session=null
  pending=null
  const asset=library.assets[id]
  try {
    if (!asset?.face) throw Error('missing')
    const ok=await desk.choose(id)
    if (!ok) return
    $('progress').value=.4
    const face=new FaceSession(desk,stock)
    await face.init(draft.values[id],k=>{ $('progress').value=.4+.6*k })
    actor=id
    session=face
    pins=pinsFor(face)
    motions=keys.filter(k=>asset.clips[k])
    const clip=first?choice('motion',motions,'idle'):motions.includes($('motion').value)?$('motion').value:'idle'
    motion(clip,first?number('time',0,asset.clips[clip].seconds,.33):.33)
    playing(false)
    turnCamera(angle,first)
    light(mode,first?number('key',-180,180,studioLights[mode].angle):$('angle').valueAsNumber)
    refresh()
    $('sliders').scrollTop=0
    $('loading').hidden=true
    $('files').disabled=false
    loading=false
    document.querySelector('aside').inert=false
    document.querySelector('.playback').inert=false
    $('sliders').inert=false
  } catch(error) {
    console.error(error)
    actor=null
    text('loadLabel',t[error.message]||t.loadError)
    $('progress').value=0
  } finally {
    $('who').disabled=false
  }
}
function draw(delta=0) {
  if (loading || !session) return
  if (pending) flush()
  if (!desk.playing && !desk.turning && !desk.dirty) desk.orbit.update()
  if (!desk.dirty && !desk.playing && !desk.turning) return
  session.paint(delta,$('reference').value,$('split').valueAsNumber/1000)
  placePin()
  clock()
}
function loop(now) {
  const dt=Math.max(0,Math.min(.085,(now-previous)/1000))
  previous=now
  if (!document.hidden && !$('dialog').open && !$('details').open) draw(dt)
  frameId=requestAnimationFrame(loop)
}
function file(name,blob) {
  if (!blob) return output(t.export,true)
  const a=document.createElement('a')
  a.download=name
  a.href=URL.createObjectURL(blob)
  a.click()
  setTimeout(()=>URL.revokeObjectURL(a.href),1500)
}
function address() {
  const q=new URLSearchParams({actor,lang,light:mode,key:$('angle').value,
    motion:desk.clip,time:desk.time.toFixed(3),ref:$('reference').value,split:$('split').value,
    camera:[...desk.camera.position,...desk.orbit.target].map(v=>v.toFixed(6)).join(','),
    values:controls.map(k=>session.current[k]).join(',')})
  return location.origin+location.pathname+'?'+q
}
function details() {
  const s=session.stats
  const rows=[[t.model,s.count],[t.max,fmt(s.travel,3)+' mm'],[t.gradient,fmt(s.determinant,3)],
    [t.pose,desk.action.frames],[t.frame,fmt(desk.time,3)+' s'],['GLB',desk.meta.sha256.slice(0,12)]]
  $('numbers').replaceChildren(...rows.flatMap(([key,value])=>{
    const term=document.createElement('dt'),dd=document.createElement('dd')
    term.textContent=key;dd.textContent=value
    return [term,dd]
  }))
  $('details').showModal()
}
function menu() {
  text('explain',t.count+' · '+draft.changed.length+'. '+t.memory)
  text('response','')
  text('command','python -X utf8 Characters/build.py --courier --only '+actor+
    ' --faces ../../Work/faces.json --output ../../Work/Characters/Versions/FaceStudy')
  $('dialog').showModal()
}
function bind() {
  const thumb=$('pin')
  $('mark').onclick=()=>{
    if (loading) return
    pinned=!pinned
    press($('mark'),pinned)
    if (!pinned) for(const {field} of ui.values()) field.parentElement.classList.remove('active')
    else output(t.pinHint)
    placePin()
  }
  thumb.onpointerdown=event=>{
    if (drag || !event.isPrimary) return
    event.preventDefault()
    playing(false)
    desk.turning=false
    press($('turn'),false)
    thumb.setPointerCapture(event.pointerId)
    drag={id:event.pointerId,x:event.clientX,n:session.current[feature]}
  }
  thumb.onpointermove=event=>{
    if (drag?.id!==event.pointerId) return
    pinValue(drag.n+(event.clientX-drag.x)/Math.min(176,desk.canvas.clientWidth*.32),false)
  }
  thumb.onlostpointercapture=event=>{
    if (drag?.id!==event.pointerId) return
    drag=null
    flush(true)
  }
  thumb.onkeydown=event=>{
    const step=event.shiftKey?.1:.01
    const change={ArrowLeft:-step,ArrowRight:step,ArrowUp:step,ArrowDown:-step}[event.code]
    if (change==null && !['Home','End'].includes(event.code)) return
    event.preventDefault()
    pinValue(change!=null?session.current[feature]+change:event.code==='Home'?-1:1,true)
  }
  $('who').onchange=()=>choose($('who').value)
  $('lang').onclick=()=>{
    lang=lang==='en'?'pt':'en';t=words(lang)
    if (session) refresh()
  }
  $('zero').onclick=()=>edit({[actor]:neutral()})
  $('restore').onclick=()=>edit({[actor]:session.profile.values})
  $('undo').onclick=()=>undo(-1)
  $('redo').onclick=()=>undo(1)
  for(const b of document.querySelectorAll('[data-lamp]')) b.onclick=()=>light(b.dataset.lamp)
  for(const b of document.querySelectorAll('[data-angle]')) b.onclick=()=>turnCamera(Number(b.dataset.angle))
  $('angle').oninput=()=>light(mode,$('angle').valueAsNumber)
  $('reference').onchange=divider
  $('split').value=number('split',0,1000,485)
  $('split').oninput=divider
  $('flip').onclick=()=>{
    const current=desk.orbit.getAzimuthalAngle()*180/Math.PI
    turnCamera(Math.abs(current)<.1?-34:-current)
  }
  $('turn').onclick=()=>{
    desk.turning=!desk.turning
    press($('turn'),desk.turning)
  }
  desk.orbit.enablePan=false
  desk.orbit.addEventListener('start',()=>press($('turn'),false))
  $('motion').onchange=()=>motion($('motion').value)
  $('play').onclick=()=>playing(!desk.playing)
  $('time').oninput=()=>{ playing(false);desk.seek($('time').valueAsNumber);clock() }
  $('blink').onclick=()=>{
    const frames=desk.action.blinks
    const tick=frames.find(x=>x>desk.time+.001)??frames[0]
    playing(false);desk.seek(tick);clock()
  }
  $('photo').onclick=()=>{
    if (loading) return
    playing(false)
    desk.dirty=true
    draw()
    desk.canvas.toBlob(blob=>file('portrait-'+actor+'-'+desk.clip+'.png',blob))
  }
  $('files').onclick=menu
  $('summary').onclick=details
  $('dismiss').onclick=()=>$('dialog').close()
  $('done').onclick=()=>$('details').close()
  $('save').onclick=()=>download('faces.json',draft.recipe)
  $('read').onclick=()=>$('recipe').click()
  $('recipe').onchange=async e=>{
    const f=e.target.files?.[0]
    e.target.value=''
    if (!f) return
    try {
      if (f.size>65536) throw Error('file')
      const faces=validateRecipe(JSON.parse(await f.text()),stock)
      edit(faces)
      $('dialog').close()
      output(t.restored)
    } catch(error) {output(t[error.message]||t.file,true)}
  }
  $('copy').onclick=async()=>{
    const url=address()
    try { await navigator.clipboard.writeText(url);output(t.copied) }
    catch {history.replaceState(null,'',url);output(t.address)}
  }
  $('export').onclick=async()=>{
    $('export').disabled=true
    const current=session,key=actor
    try {
      const bytes=await current.glb()
      if (session!==current) throw Error('stale')
      file(key+'-study.glb',new Blob([bytes],{type:'model/gltf-binary'}))
      output(t.done)
    } catch(error) {output(t[error.message]||t.export,true)}
    finally { $('export').disabled=false }
  }
  window.addEventListener('keydown',event=>{
    if (loading || $('dialog').open || $('details').open || event.altKey) return
    if ((event.ctrlKey || event.metaKey) && ['KeyZ','KeyY'].includes(event.code)) {
      event.preventDefault();undo(event.shiftKey||event.code==='KeyY'?1:-1)
    } else if (event.code==='Space' && !event.target.matches('button,select,input')) {
      event.preventDefault();if (!event.repeat) playing(!desk.playing)
    }
  })
}
async function init() {
  const [res]=await Promise.all([fetch('./faces.json'),library.init()])
  stock=await res.json()
  actors=Object.keys(stock.faces).filter(k=>library.assets[k]?.face)
  if (!actors.length) throw Error('missing')
  const selected=choice('actor',actors,actors.includes('anna')?'anna':actors[0])
  draft=new Draft(stock)
  for(const id of actors) draft.values[id]=structuredClone(library.assets[id].face.values)
  if (query.has('values')) {
    const values=query.get('values').split(',')
    if (values.length===controls.length && values.every(n=>n.trim())) {
      try {
        const state=Object.fromEntries(controls.map((k,i)=>[k,Number(values[i])]))
        draft.record({[selected]:validateFace(state)})
      } catch { /* A malformed view link opens the published cast. */ }
    }
  }
  try {
    const r=await fetch('/assets/district/district.json')
    const data=r.ok && (await r.json()).residents?.complexion
    if (data) {
      const maps=await fetch('/assets/district/'+data.path)
      if (maps.ok) library.portraits.charts={value:complexionMap(await maps.arrayBuffer(),data.size)}
    }
  } catch { /* The cast can be inspected before a district bake. */ }
  desk=new Atelier($('head'),library)
  desk.flags.marks=false
  bind()
  await choose(selected,true)
  frameId=requestAnimationFrame(loop)
  window.addEventListener('pagehide',event=>{
    if (!event.persisted) {cancelAnimationFrame(frameId);session?.release();desk.release()}
  })
}
init().catch(error=>{
  console.error(error)
  text('loadLabel',t[error.message]||t.loadError)
  $('progress').hidden=true
})

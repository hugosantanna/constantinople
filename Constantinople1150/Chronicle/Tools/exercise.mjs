// Standalone, deterministic takes of the campaign controller. Nothing here
// opens an archive, buys gear, advances a chapter or writes a player save.
import { Campaign } from '../Engine/campaign.mjs'
import { Intervention } from '../Engine/intervention.mjs'
import { distance, clamp } from '../Engine/ground.mjs'
import { sample } from '../Engine/streets.mjs'
import { HZ } from '../Systems/index.mjs'
import { favors } from '../Story/table-data.mjs'

export const keys = ['KeyX','KeyA','KeyD','KeyW','KeyS','ShiftLeft','KeyF','KeyE','ArrowLeft','ArrowRight']
export const takes = {
  rush:['cover','turn','late','still','aside'],
  chase:['help','call','straight','walk','wait']
}
const owns = (object,id) => typeof id==='string' && Object.hasOwn(object,id)
const read = (query,id,list) => list.includes(query.get(id)) ? query.get(id) : list[0]
const limit = 16*HZ
const dt = 1/HZ
const num = (query,id,min,max,fallback) => {
  const s = query.get(id)
  return s && /^-?\d{1,4}(?:\.\d{1,4})?$/.test(s) ? clamp(+s,min,max) : fallback
}
const participants = ['player','petros','leon','maria','changer']
const snap = p => ({x:p.x,y:p.y,z:p.z,a:p.a})

export function settings(q) {
  const act = read(q,'act',Object.keys(takes))
  const recorded = decode(q.get('keys'))
  return {
    act, favor:owns(favors,q.get('favor')) ? q.get('favor') : 'pair',
    build:read(q,'build',['runner','porter','scribe']),
    hour:read(q,'hour',['day','dawn','dusk','night']),
    take:recorded ? 'own' : read(q,'take',takes[act]), recorded,
    parryWindow:num(q,'window',.06,.35,.16),
    reaction:num(q,'reaction',0,1.6,.17), lead:num(q,'lead',.01,.3,.08),
    stamina:num(q,'stamina',0,100,100), time:num(q,'t',0,16,act==='rush'?2.94:3.34)
  }
}

export function encode(entries) {
  return entries.map(([i,b])=>i.toString(36)+'-'+b.toString(36)).join('.')
}
export function decode(str) {
  if (!str || str.length>2400 || !/^[a-z0-9.-]+$/.test(str)) return null
  const list=str.split('.')
  if (list.length>300) return null
  const entries=[]
  for (const item of list) {
    if (!/^[a-z0-9]{1,3}-[a-z0-9]{1,2}$/.test(item)) return null
    const [index,mask]=item.split('-').map(s=>parseInt(s,36))
    if (index>=limit || mask>=1<<keys.length || (entries.length ? index<=entries.at(-1)[0] : index!==0)) return null
    entries.push([index,mask])
  }
  return entries
}

const bit = (mask,i) => (mask>>i)&1
export const controls = mask => ({
  guard:!!bit(mask,0), right:bit(mask,2)-bit(mask,1), ahead:bit(mask,3)-bit(mask,4),
  sprint:!!bit(mask,5), help:!!bit(mask,6), catch:!!bit(mask,7), look:bit(mask,9)-bit(mask,8)
})

function script(e,config) {
  const v=e.observed()
  const {take,reaction,lead}=config
  if (e.type==='chase') {
    if (!e.running || e.elapsed<reaction || take==='wait') return 0
    return 8 | (take==='walk'?0:32) | (take==='straight'?0:64) | (take==='call' && v.near?128:0)
  }
  if (take==='still') return 0
  if (take==='aside') return 4
  if (take==='turn') return v.close && v.remaining<=lead+1e-8 ? 1 : 0
  const step = take==='cover' && e.defenses && !e.pending && e.elapsed-e.onset>=reaction
  return (e.elapsed>=reaction?1:0) | (step && v.side ? (v.side<0?2:4):0)
}

function pose(track,clips,info,index) {
  let {pose:name,motion,speed,reverse} = info
  const action=motion?.action
  let fade=.16
  let exact
  if (action && clips[action]) {
    name=action
    const {seconds,contact}=clips[name]
    const {duration,elapsed}=motion
    exact = !contact || !motion.contact ? seconds*elapsed/duration : elapsed<=motion.contact ?
      contact*elapsed/motion.contact : contact+(seconds-contact)*(elapsed-motion.contact)/(duration-motion.contact)
    fade=action==='hit'?.042:.072
  } else if (action && ['unbraced','absorbed','deflect','save_bowl'].includes(action)) {
    name='hit'
    exact=clips.hit?.seconds*motion.elapsed/(action==='save_bowl'?.52:motion.duration)
    fade=.042
  } else if (name==='brace' && !clips.brace || action?.startsWith('sidestep_')) name='guard'
  else if (speed>.08) {
    name=speed>2.85?'run':'walk'
    const clip=clips[name]
    if (clip?.stride) {
      track.phase=(track.phase + speed*dt*(reverse?-1:1)/clip.stride+1)%1
      exact=track.phase*clip.seconds
      fade=.13
    }
  }
  if (!clips[name]) name='idle'
  const clip=clips[name]
  if (name!==track.name) {
    track.since=index
    track.before=track.name && {name:track.name,time:track.time}
    track.name=name
  }
  const since=(index-track.since)*dt
  const seconds=Number.isFinite(exact) ? exact : clip.loop ? since%clip.seconds : Math.min(since,clip.hold??clip.seconds)
  track.time=clamp(seconds,0,clip.seconds)
  return {name,time:track.time,since,fade,before:since<fade?track.before:null}
}

// Only the seven fields currently consumed by the body and shadow renderers.
// The rig graph, skin buffers and route never get duplicated into a replay.
const fields = ['x','y','z','a','rest','gait','blend']
function storeStreet(street) {
  if (!street) return null
  const saved=new Float32Array(street.people.length*fields.length)
  const row={}
  let i=0
  for(const n of street.people) {
    sample(n,street.alpha,row)
    for(const key of fields) saved[i++]=row[key]
  }
  return saved
}
function loadStreet(street,values) {
  if (!street) return
  let i=0
  for(const n of street.people) for(const key of fields) n[key]=n.previous[key]=values[i++]
}

export class Exercise {
  constructor(world,config,assets={}) {
    this.settings=config
    this.assets=assets
    this.input=[]
    this.frames=[]
    this.marks=[]
    this.tracks={}
    this.key=0
    this.bob=0
    const {act,build,favor,hour,parryWindow,stamina}=config
    const c=this.c=new Campaign({...world,build,tuning:{parryWindow}})
    c.hour=hour
    c.game.stamina=Math.round(c.stats.maxStamina*stamina/100)
    const {ground,sites,player,game,view}=c
    const {warning=0,lead=0}=favors[favor]
    const challenge={kind:act,favor,warning,lead}
    this.e=c.encounter=new Intervention({ground,sites,player,game,view,routes:c.data.routes,challenge})
    for(const id of ['changer','petros',...(act==='chase'?['maria']:[])]) {
      sites[id].offstage=false
      c.people.push(sites[id])
    }
    c.emit=event=>{
      if (['interpose','pursuit'].includes(event.type)) this.marks.push({...event,index:this.frames.length})
    }
    c.street?.advance(0,c)
    this.capture()
  }

  get duration() {return (this.frames.length-1)*dt}
  get done() {return this.finished || this.frames.length>limit}
  get saved() {return this.input.length<=300 ? encode(this.input) : null}

  record(mask) {
    if (this.done) return
    const index=this.frames.length-1
    const {recorded}=this.settings
    if (recorded) {
      if (recorded[this.key+1]?.[0]===index) this.key++
      mask=recorded[this.key][1]
    }
    mask ??= script(this.e,this.settings)
    const prior=this.input.at(-1)?.[1]
    if (mask!==prior) this.input.push([index,mask])
    const input=controls(mask)
    input.catch &&= !bit(prior,7)
    if (this.e.type==='chase') this.c.view.a+=input.look*2.25*dt
    this.c.step(dt,input)
    this.bob+=this.c.speed*dt*(this.c.speed>2.85?2.5:4.6)
    this.capture()
    this.finished=this.e.outcome
  }

  complete() {
    while (!this.done) this.record()
    if (!this.finished) throw Error('The exercise did not resolve')
    return this
  }

  capture() {
    const {c,e}=this
    const index=this.frames.length
    const previous=this.frames.at(-1)
    const v=e.observed()
    const samples={},points={}
    for (const id of participants) {
      const actor=id==='player'?c.player:c.sites[id]
      points[id]=snap(actor)
      const movement={speed:id==='player'?c.speed:0,...e.motion(id)}
      for(const part of id==='player'?['player','player_view']:[id]){
        const clips=this.assets[part]?.clips
        if(clips) samples[part]=pose(this.tracks[part]??={phase:0},clips,movement,index)
      }
    }
    if(previous?.v.phase!==v.phase) this.marks.push({index,phase:v.phase})
    const state={...e}
    delete state.events
    this.frames.push({state,v,points,samples,view:{...c.view},speed:c.speed,bob:this.bob,
      stamina:c.game.stamina,gap:e.gap,range:distance(c.player,e.leon),street:storeStreet(c.street)})
  }

  seek(seconds) {
    if(!this.done) throw Error('Finish recording before seeking')
    const index=clamp(Math.round((Number(seconds)||0)*HZ),0,this.frames.length-1)
    const frame=this.frames[index], {c,e}=this
    Object.assign(e,frame.state)
    Object.assign(c.view,frame.view)
    c.time=index*dt
    c.speed=frame.speed
    c.game.stamina=frame.stamina
    for(const id of participants) Object.assign(id==='player' ? c.player : c.sites[id],frame.points[id])
    loadStreet(c.street,frame.street)
    return frame
  }
}

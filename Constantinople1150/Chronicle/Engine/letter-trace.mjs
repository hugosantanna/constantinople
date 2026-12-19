import { delivery } from './courier.mjs'
import { bearing, distance, offset } from './ground.mjs'

// Only the rehearsal may override field rules. Pose timing, grip, gravity
// and reward amounts remain the same in every take.
export const dimensions=Object.freeze({
  notice:[3.5,13,.1,'m'],cone:[.45,1.55,.01,'rad'],ear:[3,14,.25,'m'],
  chase:[2.7,5.95,.01,'m/s'],remember:[.35,3,.05,'s'],decoy:[2,12,.1,'m']
})

export function trialRules(query) {
  const rules={...delivery}
  for (const [key,[lo,hi,step]] of Object.entries(dimensions)) {
    const entry=query.get(key)
    if (!entry || !/^[0-9]{1,2}(\.[0-9]{1,4})?$/.test(entry)) continue
    const value=Number(entry)
    if (value>=lo && value<=hi) rules[key]=Number((lo+Math.round((value-lo)/step)*step).toFixed(3))
  }
  return Object.freeze(rules)
}

const pos=p=>({x:p.x,y:p.y,z:p.z,a:p.a})
export function streetFrame(e) {
  return {
    t:e.elapsed, phase:e.phase, player:pos(e.player), speed:e.speed, stamina:e.game.stamina,
    decoys:e.decoys, guard:e.held, drops:e.drops.map(p=>({...pos(p),landed:p.landed})),
    watchers:e.watchers.map(n=>({
      ...pos(n),mode:n.mode,attention:n.attention,cover:n.cover,
      gap:distance(e.player,n),seen:n.visible && !!n.seen,heard:n.visible && !!n.heard,visible:!!n.visible
    })),
    neighbours:e.bodies.filter(n=>n.enabled!==false && !n.seated &&
      Math.abs(n.x-e.player.x)<12 && Math.abs(n.y-e.player.y)<12 && Math.abs(n.z-e.player.z)<.62).map(pos)
  }
}

export function traceTrial(e,config) {
  const frames=[streetFrame(e)]
  const trial={config,action:e,events:[],frames,clipped:false}
  e.record=()=>{
    if (frames.length===1201) {
      frames.splice(0,100)
      trial.clipped=true
    }
    frames.push(streetFrame(e))
  }
  trial.note=event=>{
    if (event.type!=='dispatch') return
    if (trial.events.length>=160) trial.events.shift()
    trial.events.push(event)
  }
  return trial
}

// A sampled field of view is deliberately clipped with the game trace. The
// eyes may look around while walking. Each fan follows the actor's heading.
export function sightFan(ground,w,rules,hour,steps=54) {
  const points=[w]
  const range=rules.notice*(hour==='night'?.76:1)
  for (let i=0;i<=steps;i++) {
    const a=w.a+(i*2/steps-1)*rules.cone
    const f=ground.trace(w,offset(w,a,range))
    points.push(offset(w,a,Math.max(0,range*f-.006)))
  }
  return points
}

// Rotate the table so both roads run left to right. This is an orthogonal
// map in metres, including the side streets. It never straightens a bend.
export function streetPlane(path) {
  const origin=path[0],a=bearing(origin,path.at(-1))
  const u=Math.cos(a),v=Math.sin(a)
  function project(p) {
    const x=p.x-origin.x,y=p.y-origin.y
    return {x:x*u+y*v,y:-x*v+y*u}
  }
  function world(x,y) {
    return {x:origin.x+x*u-y*v,y:origin.y+x*v+y*u}
  }
  const points=path.map(project),ys=points.map(p=>p.y)
  const y0=Math.min(...ys)-10,y1=Math.max(...ys)+10
  return {project,world,angle:a,x0:-4,y0,width:points.at(-1).x+8,height:y1-y0}
}

export function tryMove(e,way) {
  const view=e.observed(),n=view.watcher
  const lure=way==='lure' && e.running && view.decoys && n.gap>2.55 && n.gap<6.9 &&
    n.attention>.17 && n.mode!=='chase' && !e.reaction
  if (lure) e.call()
  return {ahead:1,help:true,sprint:way==='rush',guard:way!=='risk' && view.close && view.contact<=.128}
}

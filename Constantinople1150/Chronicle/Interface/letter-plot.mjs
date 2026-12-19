import { sightFan,streetPlane } from '../Engine/letter-trace.mjs'
import { clamp } from '../Engine/ground.mjs'

const paper='#edd3a1', jade='#8ddbc6', alarm='#fd976f'
const names=['I','II','III']
function circle(ctx,p,r,colour,edge=null) {
  ctx.beginPath()
  ctx.arc(p.x,p.y,r,0,2*Math.PI)
  ctx.fillStyle=colour
  ctx.fill()
  if (edge) {
    ctx.strokeStyle=edge
    ctx.lineWidth=.11
    ctx.stroke()
  }
}
function path(ctx,points,stroke,width,fill) {
  if (!points.length) return
  ctx.beginPath()
  ctx.moveTo(points[0].x,points[0].y)
  for (const p of points.slice(1)) ctx.lineTo(p.x,p.y)
  if (fill) {ctx.closePath();ctx.fillStyle=fill;ctx.fill()}
  if (stroke) {ctx.strokeStyle=stroke;ctx.lineWidth=width;ctx.stroke()}
}
const facing=(q,a,len)=>({x:q.x+Math.cos(a)*len,y:q.y+Math.sin(a)*len})

// Reuse the district height survey as the base plate. Draw it once per road.
// Sampling before projecting retains the shape of diagonal corners.
function basePlate(ground,plane,pathPoints) {
  const canvas=document.createElement('canvas'), k=16
  const {x0,y0,width,height,world,project}=plane
  canvas.width=Math.ceil(width*k)
  canvas.height=Math.ceil(height*k)
  const ctx=canvas.getContext('2d')
  const data=ctx.createImageData(canvas.width,canvas.height),rgba=data.data
  const stone=[46,69,68],voids=[18,37,40]
  let i=0
  for (let j=0;j<canvas.height;j++) for (let a=0;a<canvas.width;a++) {
    const p=world(x0+(a+.5)/k,y0+(j+.5)/k)
    const z=ground.height(p.x,p.y)
    const tone=z===null ? voids : stone
    const hatch=z===null ? ((j+a)%14<2 ? 4:0) : Math.round(clamp(8*(z+.49),-9,12))
    rgba[i++]=tone[0]+hatch
    rgba[i++]=tone[1]+hatch
    rgba[i++]=tone[2]+hatch
    rgba[i++]=255
  }
  ctx.putImageData(data,0,0)
  ctx.setTransform(k,0,0,k,-x0*k,-y0*k)
  for (let x=0;x<x0+width;x+=5) path(ctx,[{x,y:y0},{x,y:y0+height}],'#9dc2bf1a',.05)
  for (let y=0;y<height;y+=5) path(ctx,[{x:x0,y:y+y0},{x:x0+width,y:y+y0}],'#9dc2bf1a',.05)
  const road=pathPoints.map(project)
  ctx.lineJoin='round'
  path(ctx,road,'#192e30',.58)
  ctx.setLineDash([.56,.31])
  path(ctx,road,paper,.15)
  ctx.setLineDash([])
  circle(ctx,road[0],.46,paper,'#132627')
  const p=road.at(-1)
  path(ctx,[{x:p.x,y:p.y-.77},{x:p.x+.6,y:p.y},{x:p.x,y:p.y+.77},{x:p.x-.6,y:p.y}],paper,.14,'#142d2d')
  path(ctx,[{x:0,y:y0+height-2.25},{x:0,y:y0+height-1.85},{x:5,y:y0+height-1.85},{x:5,y:y0+height-2.25}],paper,.1)
  ctx.font='600 1px system-ui'
  ctx.fillStyle=paper
  ctx.fillText('5 m',1.45,y0+height-2.34)
  return canvas
}

export class LetterPlot {
  constructor(canvas,ground) {
    this.canvas=canvas
    this.ground=ground
    this.ctx=canvas.getContext('2d')
    this.plates=new Map()
  }

  show(trial,index) {
    const e=trial.action, {frames}=trial
    const t=frames[index], key=e.challenge.to
    if (!this.plates.has(key)) {
      const plane=streetPlane(e.path)
      this.plates.set(key,{plane,image:basePlate(this.ground,plane,e.path)})
    }
    const {plane,image}=this.plates.get(key)
    const {width,height,angle,project,x0,y0}=plane
    const ctx=this.ctx
    const pixels=1440
    const k=pixels/width
    this.canvas.width=pixels
    this.canvas.height=Math.round(height*k)
    ctx.drawImage(image,0,0,pixels,this.canvas.height)
    ctx.setTransform(k,0,0,k,-x0*k,-y0*k)
    ctx.lineJoin=ctx.lineCap='round'
    for (const n of t.neighbours) circle(ctx,project(n),.29,'#b4beba','#294040')
    for (const w of t.watchers) {
      if (!['search','patrol','signal','chase','reach','back'].includes(w.mode)) continue
      const fan=sightFan(this.ground,w,e.rules,e.hour).map(project)
      const colour=w.attention>.5 || ['signal','chase','reach'].includes(w.mode) ? alarm : '#ebbf78'
      path(ctx,fan,colour+'a3',.067,colour+'30')
    }
    path(ctx,frames.slice(0,index+1).map(f=>project(f.player)),jade,.235)
    for (const d of t.drops) {
      const p=project(d)
      ctx.strokeStyle='#ffe2a0'
      ctx.lineWidth=.18
      ctx.strokeRect(p.x-.28,p.y-.22,.58,.44)
    }
    t.watchers.forEach((w,i)=>{
      const p=project(w), hot=w.attention>.52 || ['signal','chase','reach'].includes(w.mode)
      const heading=w.a-angle
      const colour=hot ? alarm : paper
      const q=facing(p,heading,1.04)
      path(ctx,[facing(p,heading-.92,.41),q,facing(p,heading+.92,.41)],colour,.12,colour)
      circle(ctx,p,.495,colour,'#192628')
      if (w.attention>0) {
        ctx.beginPath()
        ctx.arc(p.x,p.y,.82,-Math.PI/2,2*Math.PI*w.attention-Math.PI/2)
        ctx.strokeStyle=alarm
        ctx.lineWidth=.17
        ctx.stroke()
      }
      ctx.textAlign='center'
      ctx.font='700 1.24px system-ui'
      ctx.strokeStyle='#102326'
      ctx.lineWidth=.29
      ctx.strokeText(names[i],p.x,p.y-1.12)
      ctx.fillStyle=colour
      ctx.fillText(names[i],p.x,p.y-1.12)
    })
    const v=project(t.player)
    circle(ctx,v,.79,'#0e272a',jade)
    circle(ctx,v,.47,jade)
    path(ctx,[v,facing(v,t.player.a-angle,1.28)],jade,.18)
  }
}

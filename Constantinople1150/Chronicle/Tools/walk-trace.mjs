import { seekTime } from './walk-data.mjs'

const gold='#f0c888',red='#ff8669',mint='#79dabe',grid='#1d3739',trace='#8cb4ac',dim='#516961'
const xy=(x,y)=>({x,y})

function clear(canvas) {
  const box=canvas.getBoundingClientRect()
  const w=Math.max(90,box.width),h=Math.max(68,box.height)
  const scale=Math.min(devicePixelRatio,2.5)
  const wp=Math.round(w*scale),hp=Math.round(h*scale)
  if (canvas.width!==wp || canvas.height!==hp) {
    canvas.width=wp
    canvas.height=hp
  }
  const c=canvas.getContext('2d')
  c.setTransform(scale,0,0,scale,0,0)
  c.clearRect(0,0,w,h)
  c.lineWidth=1
  c.lineJoin='round'
  return {c,w,h}
}

function disc(c,x,y,size,colour) {
  c.fillStyle=colour
  c.beginPath()
  c.arc(x,y,size,0,2*Math.PI)
  c.fill()
}
function line(c,x0,y0,x,y,colour) {
  c.strokeStyle=colour
  c.beginPath()
  c.moveTo(x0,y0)
  c.lineTo(x,y)
  c.stroke()
}

export function drawWalk(canvas,run,range,frame,threshold) {
  const {c,w,h}=clear(canvas)
  const {fields:f,bounds:b}=run
  const scale=Math.min((w-48)/Math.max(10,b.right-b.left),(h-44)/Math.max(10,b.top-b.bottom))
  const x0=w/2-(b.right+b.left)*scale/2,y0=h/2+(b.top+b.bottom)*scale/2
  const project=i=>xy(x0+scale*f.x[i],y0-scale*f.y[i])
  const gridMetres=Math.pow(10,Math.floor(Math.log10(110/scale)))
  const step=gridMetres*scale
  for(let x=(x0%step+step)%step;x<w;x+=step) line(c,x,0,x,h,grid)
  for(let y=(y0%step+step)%step;y<h;y+=step) line(c,0,y,w,y,grid)
  c.font='13px Source, sans-serif'
  c.fillStyle=trace
  c.fillText('+Y',10,18)
  c.fillText('+X',w-28,h-10)
  function path(part,colour) {
    c.beginPath()
    const origin=project(part.start)
    c.moveTo(origin.x,origin.y)
    let previous=origin
    for(let i=part.start+1;i<part.end;i++) {
      const p=project(i)
      const d=(p.x-previous.x)**2+(p.y-previous.y)**2
      if (d<.36 && i!==part.end-1) continue
      if (d>144*scale*scale) c.moveTo(p.x,p.y)
      else c.lineTo(p.x,p.y)
      previous=p
    }
    c.strokeStyle=colour
    c.stroke()
  }
  if (range!==run) path(run,dim)
  c.lineWidth=1.9
  path(range,trace)
  for(let i=range.start;i<range.end;i++) {
    const slow=f.frame_ms[i]>threshold
    if (!slow && !(f.arm_cm && i>run.start && f.arm_cm[i-1]-f.arm_cm[i]>16)) continue
    const p=project(i)
    disc(c,p.x,p.y,3.4,slow?red:mint)
  }
  const p=project(frame)
  const a=-f.yaw[frame]*Math.PI/180
  c.fillStyle='#f0c8884f'
  c.beginPath()
  c.moveTo(p.x,p.y)
  c.arc(p.x,p.y,24,a-.56,a+.56)
  c.closePath()
  c.fill()
  disc(c,p.x,p.y,8,'#102226')
  disc(c,p.x,p.y,5,gold)
  line(c,p.x,p.y,p.x+Math.cos(a)*24,p.y+Math.sin(a)*24,gold)
  return {gridMetres,find(x,y) {
    let index=range.start,closest=Infinity
    for(let i=range.start;i<range.end;i++) {
      const dx=x0+scale*f.x[i]-x,dy=y0-scale*f.y[i]-y
      const d=dx*dx+dy*dy
      if (d<closest) { index=i;closest=d }
    }
    return index
  }}
}

export function drawTrace(canvas,run,part,frame,key,threshold) {
  const {c,w,h}=clear(canvas)
  const {seconds:t,leg}=run.fields,series=run.fields[key]
  const left=48,right=w-12,top=10,bottom=h-12
  const start=t[part.start],span=t[part.end-1]-start||1
  const project=i=>left+(right-left)*(t[i]-start)/span
  const ms=key.endsWith('_ms')
  const zoom=ms?n=>Math.log2(1+Math.max(n,0)):n=>n
  let lower=0,upper=ms ? threshold : 1
  for(let i=part.start;i<part.end;i++) {
    if (series[i]>upper) upper=series[i]
    if (series[i]<lower) lower=series[i]
  }
  const y=n=>bottom-(bottom-top)*(zoom(n)-zoom(lower))/(zoom(upper)-zoom(lower))
  c.font='12px Source, sans-serif'
  for(let i=part.start+1;i<part.end;i++) {
    if (leg[i]!==leg[i-1]) line(c,project(i),top,project(i),bottom,grid)
  }
  const levels=ms?[0,8,threshold,upper]:[lower,(upper+lower)/2,upper]
  let last=Infinity
  for(const level of levels) {
    if (level>upper || Math.abs(last-y(level))<13) continue
    last=y(level)
    c.fillStyle=ms && level===threshold?red:trace
    c.fillText(level.toFixed(1),4,last+3)
    line(c,left,last,right,last,ms && level===threshold?'#7c493b':grid)
  }
  c.beginPath()
  for(let i=part.start;i<part.end;i++) {
    c.lineTo(project(i),y(series[i]))
  }
  c.strokeStyle=trace
  c.stroke()
  for(let i=part.start;i<part.end;i++) {
    if (key==='frame_ms' && series[i]>threshold) disc(c,project(i),y(series[i]),2.6,red)
    if (key==='arm_cm' && i>run.start && series[i-1]-series[i]>16) disc(c,project(i),y(series[i]),2.6,mint)
  }
  const x=project(frame)
  line(c,x,0,x,h,gold)
  disc(c,x,y(series[frame]),4,gold)
  return {find:x=>seekTime(run,start+span*(x-left)/(right-left),part)}
}

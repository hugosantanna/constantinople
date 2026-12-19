// Plain numeric Regia walk captures. Match measure.py's Full interval.
// The start and the last leg are settling time outside the timed walk.
export const maxBytes=48*1024*1024
const required='seconds frame_ms game_ms render_ms rhi_ms gpu_ms x y z yaw leg'.split(' ')
const extra='sim_ms draws prims resident_mib wanting pending_psos night walking arm_cm side_cm body focus view_pitch'.split(' ')
const known=[...required,...extra]
const numeric=/^-?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?$/
function check(ok,key='format') {
  if (!ok) throw Error(key)
}

export function parseWalk(source) {
  check(typeof source==='string' && source.length<maxBytes,'size')
  const lines=source.trim().split(/\r?\n/)
  const keys=lines.shift().split(',')
  const count=lines.length
  check(count>=3 && count<=320000,'size')
  check(keys.length<=64 && new Set(keys).size===keys.length && required.every(k=>keys.includes(k)))
  const fields=Object.fromEntries(keys.filter(k=>known.includes(k)).map(k=>[k,new Float64Array(count)]))
  const ordered=keys.map(k=>Object.hasOwn(fields,k)?fields[k]:null)
  for(let i=0;i<count;i++) {
    const row=lines[i].split(',')
    check(row.length===keys.length)
    for(let j=0;j<row.length;j++) {
      const s=row[j],n=Number(s)
      check(s.length<=28 && numeric.test(s) && Number.isFinite(n) && Math.abs(n)<=1e12)
      if (ordered[j]) ordered[j][i]=n
    }
    const {leg,seconds,frame_ms}=fields
    check(Number.isInteger(leg[i]) && leg[i]>=0 && seconds[i]>=0 && frame_ms[i]>=0)
    check(!i || (leg[i]>=leg[i-1] && seconds[i]>=seconds[i-1]),'sequence')
  }
  const last=fields.leg[count-1]
  const start=fields.leg.findIndex(n=>n>0)
  const end=fields.leg.indexOf(last)
  check(end>start && start>=0,'interval')
  const legs=new Map()
  const bounds={left:Infinity,right:-Infinity,bottom:Infinity,top:-Infinity}
  for(let i=start;i<end;i++) {
    const {x,y,leg}=fields
    if (!legs.has(leg[i])) legs.set(leg[i],{start:i,end:i+1})
    else legs.get(leg[i]).end=i+1
    bounds.left=Math.min(x[i],bounds.left)
    bounds.right=Math.max(x[i],bounds.right)
    bounds.bottom=Math.min(y[i],bounds.bottom)
    bounds.top=Math.max(y[i],bounds.top)
  }
  return {fields,bounds,start,end,legs,count}
}

function quantile(sorted,f) {
  const pos=f*(sorted.length-1)
  const lo=Math.floor(pos)
  return sorted[lo]+(pos-lo)*(sorted[Math.ceil(pos)]-sorted[lo])
}

export function inspectWalk(run,range=run,threshold=33.3334) {
  const {start,end}=range
  check(start>=run.start && start<end && end<=run.end && threshold>0)
  const f=run.fields
  const sorted=f.frame_ms.slice(start,end).sort()
  const length=end-start
  const total=sorted.reduce((a,b)=>a+b,0)
  check(total>0,'interval')
  const result={frames:length,seconds:total*.001,fps:1000*length/total,
    average:total/length,p95:quantile(sorted,.95),p99:quantile(sorted,.99),
    max:sorted[length-1],slow:0,worst:start,
    gpu:0,retract:null,shortest:null,bodyAway:null}
  if (f.arm_cm) {
    result.shortest=start
    result.retract={amount:0,index:start}
  }
  if (f.body) result.bodyAway=0
  for(let i=start;i<end;i++) {
    result.gpu+=f.gpu_ms[i]/length
    if (f.frame_ms[i]>threshold) result.slow++
    if (f.frame_ms[i]>f.frame_ms[result.worst]) result.worst=i
    if (f.body && !f.body[i]) result.bodyAway+=f.frame_ms[i]*.001
    if (f.arm_cm) {
      if (f.arm_cm[i]<f.arm_cm[result.shortest]) result.shortest=i
      // Keep the first frame of a selected leg comparable with the
      // preceding one. Never compare against the startup camera.
      if (i>run.start) {
        const change=f.arm_cm[i-1]-f.arm_cm[i]
        if (change>result.retract.amount) result.retract={amount:change,index:i}
      }
    }
  }
  return result
}

// Match on leg and local distance. The progress tie-break separates stops
// at the same position. Never line up frames only by their array offsets.
export function pairFrame(a,b,i) {
  const f=a.fields,g=b.fields,leg=f.leg[i]
  const other=b.legs.get(leg)
  if (!other) return null
  const own=a.legs.get(leg)
  const u=(i-own.start)/Math.max(1,own.end-own.start-1)
  let index=other.start,best=Infinity
  for(let j=index;j<other.end;j++) {
    const v=(j-other.start)/Math.max(1,other.end-other.start-1)
    const score=(f.x[i]-g.x[j])**2+(f.y[i]-g.y[j])**2+(f.z[i]-g.z[j])**2+(.12*(v-u))**2
    if (score<best) { index=j;best=score }
  }
  const distance=Math.hypot(f.x[i]-g.x[index],f.y[i]-g.y[index],f.z[i]-g.z[index])
  return {index,distance}
}

export function seekTime(run,time,range=run) {
  const t=run.fields.seconds
  let lo=range.start,hi=range.end-1
  while(lo<hi) {
    const mid=Math.floor((hi+lo)/2)
    if (t[mid]<time) lo=mid+1
    else hi=mid
  }
  return lo>range.start && time-t[lo-1]<t[lo]-time ? lo-1 : lo
}

export function stamp(run,i) {
  if (i<run.start || i>=run.end || !Number.isInteger(i)) throw Error('interval')
  const values=Object.fromEntries(Object.entries(run.fields).map(([key,value])=>[key,value[i]]))
  if (run.fields.arm_cm && i>run.start) values.previousArmCm=run.fields.arm_cm[i-1]
  return {row:i+2,...values}
}

export function walkReport(run,range,i,threshold,reference) {
  const summarize=(r,part,idx)=>({
    sample:stamp(r,idx),legStart:r.fields.leg[part.start],legEnd:r.fields.leg[part.end-1],
    ...inspectWalk(r,part,threshold)
  })
  const data={version:1,thresholdMs:threshold,selected:summarize(run,range,i)}
  if (reference) {
    const match=pairFrame(run,reference,i)
    const part=range===run ? reference : reference.legs.get(run.fields.leg[i])
    if (match && part) {
      data.distanceMetres=match.distance
      data.reference=summarize(reference,part,match.index)
    }
  }
  return data
}

import { bandTrial } from './band-practice.mjs'

// Rehearse from a paid, three-letter history. Every step below goes
// through the same speaker, receipt and transaction as normal play.
export function waterTrial(world,params,emit) {
  const c=bandTrial(world,params)
  const id=params.get('at')
  const takes={
    offer:[],arch:['ask'],clue:['ask','follow'],lift:['ask','follow','look'],
    terms:['ask','follow','tap','left'],carry:['ask','follow','tap','left','carry']
  }
  const sequence=Object.hasOwn(takes,id)?takes[id]:takes.offer
  const visit=()=>{
    const target=c.sites[c.water.target]
    if (!target || !c.travel(target) || c.nearby()!==target) throw Error('No clear approach to the water enquiry')
    return c.askWater(target)
  }
  for(const choice of sequence) {
    const line=visit()
    if (!line || !c.choose(line.node,choice).ok) throw Error('Cannot rehearse this decision')
  }
  visit()
  c.view.first=params.get('view')==='first'
  if (c.water.phase==='offer') {
    c.tracked='well'
    c.refresh()
  }
  if (emit) c.emit=emit
  return c
}

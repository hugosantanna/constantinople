import { catalog, save } from '../Systems/index.mjs'
import { example, readTable } from '../Story/table-rehearse.mjs'
import { settlements } from '../Story/table-data.mjs'
import { Knock } from '../Story/knock.mjs'
import { Campaign } from './campaign.mjs'
import { traceTrial,trialRules,tryMove } from './letter-trace.mjs'

export const practiceOptions={
  to:['milion','well'], plan:['decoy','plain','relay'], ending:['cords',...Object.keys(settlements).filter(k=>k!=='cords')],
  round:['1','2','3'], build:Object.keys(catalog.builds), hour:['day','dawn','dusk','night'], view:['third','first']
}
export function practiceSettings(params) {
  const result={}
  for (const [id,values] of Object.entries(practiceOptions)) {
    const input=params.get(id)
    result[id]=values.includes(input) ? input : values[0]
  }
  // The 'name' settlement leaves neither a messenger nor a free porter.
  if (result.ending==='name' && result.plan==='relay') result.plan='decoy'
  return result
}

export function letterTrial(world,params,emit) {
  const config=practiceSettings(params)
  const {table}=example(readTable({build:config.build}),config.ending)
  const {basket}=table, {quay}=basket
  // Rebuild a legal sequence of receipts for this rehearsal. All decisions
  // go through the chapter API. A link cannot inject a script or saved state.
  const letters=new Knock({table})
  function answer(id) {
    const line=letters.talk(letters.target)
    if (!line || !letters.choose(line.node,id).ok) throw Error('Unplayable rehearsal decision '+id)
  }
  for (let i=1;i<Number(config.round);i++) {
    answer(i===1 ? 'kin':'workers')
    answer('plain')
    if (!letters.resolve('clean').ok) throw Error('Missing earlier delivery')
    answer('keep')
  }
  const prior=JSON.parse(new Campaign(world).encode())
  const saved={ ...prior, hour:config.hour,story:quay.story, game:JSON.parse(save(table.game)),
    quay:quay.serialize(),basket:basket.serialize(),table:table.serialize(),knock:letters.serialize() }
  const c=new Campaign({...world,saved})
  c.placeVisitor(c.sites.irene)
  c.view.first=config.view==='first'
  const choose=id=>c.choose(c.speak('irene').node,id)
  choose(config.to==='well'?'workers':'kin')
  const decision=choose(config.plan)
  if (!decision.ok || !c.encounter) throw Error('No street rehearsal')
  c.encounter.rules=trialRules(params)
  c.trial=traceTrial(c.encounter,config)
  c.emit=event=>{
    c.trial.note(event)
    emit?.(event)
  }
  return c
}

// Slice the CPU preview so the author can still edit or cancel a long pass.
// A fresh campaign owns every piece of state except the read-only survey.
export async function predictRun(world,params,way,step=()=>{},cancelled=()=>false) {
  const c=letterTrial(world,params)
  for (let i=0;i<30*80 && c.encounter;i++) {
    if (cancelled()) return null
    c.step(1/30,tryMove(c.encounter,way))
    if (i%120===119) await step(c.trial.action.elapsed)
  }
  c.trial.policy=way
  return c.trial
}

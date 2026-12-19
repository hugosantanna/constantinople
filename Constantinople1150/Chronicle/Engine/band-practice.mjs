import { save } from '../Systems/index.mjs'
import { example, readTable } from '../Story/table-rehearse.mjs'
import { Knock } from '../Story/knock.mjs'
import { Campaign } from './campaign.mjs'

const replies={
  wake:'kin plain clean keep', supper:'kin decoy crowd share',
  mornings:'workers decoy guard keep', seven:'workers plain clean share',
  threshold:'public keep', chorus:'public share', third:'workers plain crowd knock'
}

// Enter through legitimate table and letter receipts. A URL can select a
// scene but cannot inject a position, an inventory or a custom save.
export function bandTrial(world,params,emit) {
  const {table}=example(readTable(), 'name')
  const {basket}=table,{quay}=basket
  const knock=new Knock({table})
  const ending=params.get('ending'), hour=params.get('hour')
  const reply=Object.hasOwn(replies,ending) ? ending : 'third'
  const steps='kin plain clean keep workers decoy guard share '+replies[reply]
  for (const id of steps.split(' ')) {
    const line=knock.talk(knock.target)
    const result=line ? knock.choose(line.node,id) : knock.resolve(id)
    if (!result.ok) throw Error('Rehearsal could not reach the loom')
  }
  const saved={...JSON.parse(new Campaign(world).encode()),story:quay.story,game:JSON.parse(save(table.game)),
    hour:['dawn','dusk','night'].includes(hour) ? hour : 'day', quay:quay.serialize(),
    basket:basket.serialize(),table:table.serialize(),knock:knock.serialize()}
  const c=new Campaign({...world,saved})
  if (!c.band.ready || !c.placeVisitor(c.sites.loom)) throw Error('Street loom is missing')
  c.view.first=params.get('view')!=='third'
  if (emit) c.emit=emit
  return c
}

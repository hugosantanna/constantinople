import { voices } from '../Story/table-data.mjs'
import { bearing, offset } from './ground.mjs'

const t = (en,pt) => ({en,pt})
const place = t('The exchange','Mercado')

export const exchangeCast = Object.freeze(['changer','petros','maria'])
export const exchangeProps = Object.freeze(['purse_light','purse_heavy'])

// Stand in local street coordinates rather than copying literal positions from
// one bake. Positive along heads from Leon to Menas. Across is positive
// to the traveller’s right in the district's east/south ground plane.
export function inLane(ground, origin, direction, along, across = 0) {
  const p = offset(offset(origin,direction,along),direction + Math.PI/2,across)
  return ground.nearest(p.x,p.y,.38)
}

export function exchangeSites(data,ground,stalls) {
  const route = data.routes.Exchange
  if (!route?.Wagon || !route?.North || !route?.Houses) return {}
  const wagon = ground.stop(data.routes,'Exchange','Wagon')
  const lane = bearing(stalls,wagon)
  const guard = inLane(ground,stalls,lane,8.54,-1.22)
  const runner = inLane(ground,stalls,lane,2.45,2.92)
  if (!(guard && runner)) return {}
  function site(id,name,role,action,p,a) {
    const home = { ...p, a:a + Math.PI }
    return { id, name, role, place, action, kind:'person', route:'Exchange', offstage:true,
      ...p, a, home, radius:.66 }
  }
  return {
    changer:site('changer',voices.menas,voices.changer,t('Speak to Menas','Falar com Menas'),wagon,bearing(wagon,stalls)),
    petros:site('petros',voices.petros,voices.guard,t('Face Petros','Encarar Pedro'),guard,bearing(guard,stalls)),
    maria:site('maria',voices.maria,voices.runner,t('Speak to Maria','Falar com Maria'),runner,bearing(runner,stalls))
  }
}

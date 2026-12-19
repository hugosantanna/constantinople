import { bandResult, beginBand, loomName, readLoomState, scenes, voices } from '../Story/loom-story.mjs'
import { binding, readDraft } from './loom.mjs'
import { repairDraft } from './loom-repair.mjs'
import { distance } from './ground.mjs'

const t=(en,pt)=>({en,pt})

// Only the ground-floor frame that the notebook can actually reach. The
// same model also appears on an upper floor, outside the walking mesh.
export function streetFrame(data,marker) {
  if (!marker) return null
  let best=null, nearest=4
  for (const row of data.models?.FrameLoom0?.instances || []) {
    const [x,y,z]=row
    if (Math.abs(z-marker.z)>.32) continue
    const gap=distance(marker,{x,y})
    if (gap<nearest) { best=row; nearest=gap }
  }
  return best
}

export function loomSite(data,markers) {
  const mark=markers.find(m=>m.id==='note_loom')
  const frame=streetFrame(data,mark)
  if (!frame) return null
  return {id:'loom',kind:'loom',name:mark.name,place:mark.place,
    title:loomName,action:t('Work at the loom','Trabalhar no tear'),
    ...mark.home,home:{...mark.home},frame,offstage:true}
}

// A household lends the band once. Finishing unlocks the street display.
// It leaves every receipt from the three letters untouched, including the
// lost wage. The editable pattern and the installed cloth are separate.
export class Band {
  constructor(knock,site,saved) {
    this.knock=knock
    this.site=site
    this.state=this.work=this.result=null
    this.damaged=false
    if (saved!=null) {
      try {
        if (!this.ending || saved.v!==1 || Object.keys(saved).length!==3)
          throw TypeError('Unknown loom entry')
        const state=readLoomState(saved.state,this.ending)
        const result=state.repair.phase==='finished' ? bandResult(this.ending,state.repair) : null
        Object.assign(this,{state,result})
        if (!result && saved.work!==null) throw TypeError('Unfinished repair')
        const work=saved.work===null ? null : readDraft(saved.work)
        if (work && !binding(work).bound) throw TypeError('Loose strands on roller')
        this.work=work
      } catch {
        // This optional study never grants currency or attributes. A bad
        // draft must not prevent the player opening a healthy journey.
        this.damaged=true
      }
    }
    this.refresh()
  }

  get ending() {
    if (!this.knock.repeat) return null
    // The first three signed receipts stay the same on neighbourhood runs.
    return this.receipt??=this.knock.outcome.id
  }
  get ready() { return !!this.site && this.knock.complete && Object.hasOwn(scenes,this.ending) }
  get offered() { return this.ready && !this.result }
  get scene() { return scenes[this.ending] }
  get owner() { return voices[this.scene?.voice] }
  get cloth() {
    if (!this.ending) return null
    return this.work || this.result?.draft || repairDraft(this.state?.repair || beginBand(this.ending))
  }

  refresh() {
    if (!this.site) return
    this.site.offstage=!this.ready
    this.site.objective=this.result ? t('Display your pattern at the street loom.','Mostre o seu desenho no tear da rua.') :
      this.state?.repair.phase && this.state.repair.phase!=='locate'
        ? t('Finish the band at the street loom.','Termine a fita no tear da rua.')
        : t('Find the slipped row at the street loom.','Ache o erro no tear da rua.')
  }

  update(input,display) {
    if (!this.ready) return false
    const state=readLoomState(input,this.ending)
    const {repair}=state
    if (this.result && (repair.phase!=='finished' || this.result.mark!==repair.mark)) return false
    if (display && (!this.result || !['draft','band'].includes(display))) return false
    if (display==='draft' && !binding(state.draft).bound) return false
    if (!this.result && repair.phase==='finished') this.result=bandResult(this.ending,repair)
    if (display) this.work=display==='draft' ? readDraft(state.draft) : null
    this.state=state
    this.damaged=false
    this.refresh()
    return true
  }

  serialize() { return this.state ? {v:1,state:this.state,work:this.work} : null }
}

import { block,button,line,label,range,select } from './elements.mjs'
import { binding } from '../Engine/loom.mjs'

// The campaign owns the save and the frame in the street. Closing a panel
// retires its callbacks, even if the texture worker is still finishing.
export function bandPage(app) {
  const {c,t}=app, job=c.band
  const host=block('loom-station'), desk=block('loom-bench')
  const bar=block('loom-rail')
  const notice=line('loom-receipt')
  notice.setAttribute('role','status')
  const preview=label(t('Preparing the threads…','Preparando os fios…'))
  host.append(bar,notice,preview,desk)
  let panel,closed=false
  const alive=()=>!closed && app.c===c && app.screen==='loom'
  const write=(state,display)=>{
    if (!alive() || !c.weave(state,display)) return false
    if (state.lang!==app.lang) {
      app.lang=state.lang
      app.preference('lang',app.lang)
      app.hud.create()
      app.hud.root.hidden=true
      document.documentElement.lang=app.lang==='pt' ? 'pt-BR' : 'en'
    }
    const ok=app.persist()
    notice.textContent=ok ? '' : t('The band has not been saved.','A fita não foi salva.')
    return ok
  }
  let identity
  const update=()=>{
    const bound=!!job.state && binding(job.state.draft).bound
    const key=[app.lang,job.result?.mark,job.state?.mode,!!job.work,bound].join('-')
    if (identity===key) return
    identity=key
    const show=job.result && job.state?.mode==='design'
    bar.hidden=!job.result && !app.practice
    bar.replaceChildren()
    if (app.practice) bar.append(label(t('Rehearsal · no save','Ensaio · sem salvar')))
    if (!job.result) return
    bar.append(line('loom-installed',job.work ? t('Your pattern is on the roller.','Seu desenho está no rolo.') :
      t('The band is finished. A sample hangs in the lane.','A fita está pronta. Há uma amostra na rua.')))
    const display=(id,caption)=>button(caption,()=>{
      if (write(panel.state(),id)) {
        app.play()
        app.message(t('The sample hangs from the front roller.','A amostra está no rolo da frente.'),3000)
      } else update()
    },'secondary',{id:'show-'+id})
    if (show && !bound) bar.append(line('loom-receipt',t('Bind the loose threads before hanging.','Prenda os fios soltos antes de pendurar.')))
    bar.append(button(t('View in the lane','Ver na rua'),()=>{
      app.roller={hour:c.hour,zoom:1,yaw:12,draft:show && bound ? 'draft' : 'band'}
      app.open('roller')
    },'secondary',{id:'inspect-roller',glyph:'eye'}))
    if (show && bound) bar.append(display('draft',t('Hang this pattern','Pendurar este desenho')))
    if (job.work) bar.append(display('band',t('Restore the band','Repor a fita')))
  }
  update()
  app.cleanup.push(()=>{closed=true;panel?.destroy();app.sound.loom?.silence()})
  import('../Story/loom.mjs').then(({mountLoom})=>{
    if (!alive()) return
    preview.remove()
    panel=mountLoom(desk,{
      ...job.state,ending:job.ending,lang:app.lang,drape:true,
      onGesture: event => app.sound.loom?.play(event),
      onSave(state) { write(state);update() },
      onFinish() { if (alive()) update() },
      onLeave() { if (alive()) app.play() }
    })
    panel.focus()
  }).catch(error=>{
    if (!alive()) return
    console.warn(error.message)
    preview.remove()
    host.append(line('loom-receipt',t('The loom could not open.','Não foi possível abrir o tear.')),
      button(t('Back','Voltar'),()=>app.play(),'secondary'))
  })
  return host
}

export function rollerPage(app) {
  const {c,t,roller}=app
  const change=key=>value=>{roller[key]=value}
  const choices={band:t('Household band','Fita da casa')}
  if (binding(c.band.state.draft).bound) choices.draft=t('Your draft','Seu desenho')
  if (c.band.work) choices.current=t('On display','Em exibição')
  const head=block('roller-heading',label(t('Street loom · Preview','Tear da rua · Prévia')),
    button(t('Back to the loom','Voltar ao tear'),()=>app.open('loom'),'secondary',
      {id:'back-loom',glyph:'back'}))
  const view=block('roller-controls',
    select(t('Cloth','Tecido'),roller.draft,choices,change('draft')),
    select(t('Light','Luz'),roller.hour,{
      dawn:t('Dawn','Amanhecer'),day:t('Day','Dia'),dusk:t('Dusk','Entardecer'),night:t('Night','Noite')
    },change('hour')),
    range(t('Turn','Giro'),roller.yaw,-42,42,1,change('yaw'),n=>n+'°'),
    range('Zoom',roller.zoom,1,6,.1,change('zoom'),n=>n.toFixed(1)+'×'))
  return block('roller-view',head,view)
}

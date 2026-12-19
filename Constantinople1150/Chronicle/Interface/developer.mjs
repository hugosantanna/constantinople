import { catalog, defaults, limits, validateTuning } from '../Systems/index.mjs'
import { portraitPanel } from './portrait-panel.mjs'
import { weatherPanel } from './weather-panel.mjs'
import { anchor, block, button, copy, download, el, label, line, pickFile, range, select, title, toggle as checkbox } from './elements.mjs'

export const times = t => ({
  dawn: t('Dawn', 'Amanhecer'), day: t('Day', 'Dia'), dusk: t('Dusk', 'Entardecer'), night: t('Night', 'Noite')
})

function tuning(app, target) {
  const { t, l, c } = app
  const redraw = () => {
    target.replaceChildren()
    for (const [key, rule] of Object.entries(limits)) target.append(
      range(l(rule.name), c.game.tuning[key], rule.min, rule.max, rule.step, n => c.action({ type: 'tune', patch: { [key]: n } })))
  }
  redraw()
  const controls = block('row',
    button(t('Export', 'Exportar'), () => download('chronicle-rules.json', c.game.tuning), 'quiet', { glyph: 'file' }),
    pickFile(t('Import', 'Importar'), 16384, data => {
      const checked = validateTuning(data)
      if (!checked.ok) throw Error()
      c.action({ type: 'tune', patch: checked.value })
      redraw()
    }, () => app.error(l(catalog.messages.tuning))),
    button(t('Reset', 'Restaurar'), () => { c.action({ type: 'tune', patch: defaults }); redraw() }, 'quiet'))
  return block('stack', copy(t('These values stay with this journey. Import a comparison from the sparring yard or adjust a single rule here.',
    'Estes valores acompanham esta jornada. Importe uma comparação do treino ou ajuste uma regra aqui.')), target, controls)
}

function camera(app) {
  const { c, t, stage } = app
  const options = stage.options
  const inspect = button(t('Inspect district', 'Examinar bairro'), async () => {
    try {
      const { openProbe } = await import('./district-probe.mjs')
      await openProbe({
        stage, lang:app.lang, active:()=>inspect.isConnected && app.screen === 'dev' && !app.modal(),
        draw:()=>stage.paint(c,0,app.stageState())
      })
    } catch { app.error(t('Could not inspect the district.', 'Não foi possível examinar o bairro.')) }
  }, 'quiet', { glyph:'compass', id:'probe', hint:'G' })
  inspect.setAttribute('aria-keyshortcuts','G')
  const knobs = [
    ['distance', t('Distance', 'Distância'), 1.25, 5.5, .05],
    ['height', t('Height', 'Altura'), .85, 1.85, .02],
    ['shoulder', t('Shoulder', 'Ombro'), -1.12, 1.12, .02],
    ['fov', t('Field of view', 'Campo de visão'), 45, 80, 1],
    ['bob', t('First-person sway', 'Oscilação da câmera'), 0, 1, .05],
    ['shake', t('Impact', 'Impacto'), 0, 1.5, .05]
  ]
  return block('stack',
    select(t('Light', 'Luz'), c.hour, times(t), hour => { c.hour = hour }),
    stage.crowd && checkbox(t('Show residents', 'Exibir moradores'), stage.crowd.on, value => {
      stage.crowd.on = value
    }),
    block('options stack', knobs.map(([key, text, min, max, step]) =>
      range(text, options[key], min, max, step, n => { options[key] = n }))),
    block('row',
      button(t('Change view', 'Mudar câmera'), () => app.view(), 'secondary', { glyph: 'eye' }),
      inspect,
      button(t('Capture settings', 'Salvar ajustes'), () => download('mese-camera.json', {
        version: 1, source: c.data.source, player: c.player, view: c.view, camera: stage.options, hour: c.hour,
        atmosphere: stage.lighting.atmosphere, light: stage.lighting.options, portrait: stage.portraits.settings,
        weather: stage.rain.requested
      }), 'quiet', { glyph: 'file' })))
}

function weather(app) {
  const { stage, t, lang, c } = app
  const panel = app.weatherEditor = weatherPanel(stage,t,{
    lang, hour: () => c.hour, repaint() {}, changed() {},
    seek: () => { stage.rain.clock.paused = true }
  })
  return block('stack',
    select(t('Hour','Hora'),c.hour,times(t), name => { c.hour = name }),
    panel.node,
    app.grade && button(t('Compare weather','Comparar clima'), () => {
      app.grade.open('sky')
    }, 'primary', { glyph:'lens', id:'compare-weather' }))
}

function lighting(app) {
  const { t, c, stage } = app
  const options = stage.lighting.options
  return block('stack', select(t('Hour', 'Hora'), c.hour, times(t), name => { c.hour = name }),
    select(t('Atmosphere', 'Atmosfera'), stage.lighting.atmosphere, {
      district: t('District', 'Bairro'), coastal: t('Coastal haze', 'Névoa do litoral')
    }, name => stage.lighting.setAtmosphere(name)),
    ...[['exposure', t('Exposure', 'Exposição')], ['ambient', t('Sky', 'Céu')], ['sunlight', t('Sun', 'Sol')],
      ['lamps', t('Lamps', 'Lamparinas')], ['fog', t('Haze', 'Névoa')]].map(([key, text]) =>
      range(text, options[key], .1, 2, .02, n => stage.lighting.tune({ [key]: n }))),
    ...(!stage.finish.enabled ? [copy(t('HDR controls need High detail and a compatible GPU.', 'O HDR requer detalhes altos e placa de vídeo compatível.'))] :
      [['bloom', t('Bloom', 'Difusão de luz'), .35], ['contact', t('Contact shade', 'Sombras de contato'), 2],
        ['grain', t('Grain', 'Granulação'), .04]].map(([key, text, max]) =>
        range(text, stage.finish.settings[key], 0, max, .001, n => stage.finish.tune({ [key]: n }), n => n.toFixed(3)))),
    portraitPanel(stage.portraits, t),
    app.grade && button(t('Compare lighting', 'Comparar iluminação'), () => app.grade.open(), 'primary', { glyph: 'lens', id: 'compare' }))
}

export function developer(app) {
  const { t, stage, c } = app
  const values = block('dev-measures')
  const add = (title, description) => values.append(line('', line('muted', title), el('b', '', description)))
  const stats = stage.district.stats, p = c.player
  add(t('Position', 'Posição'), [p.x, p.y, p.z].map(x => x.toFixed(2)).join(' · '))
  add(t('Geometry', 'Geometria'), (stats.triangles / 1e6).toFixed(2) + ' M · ' + stats.draws + ' ' + t('draws', 'desenhos'))
  if (stage.crowd) {
    const { visible, errors, loading } = stage.crowd.stats
    add(t('Residents', 'Moradores'), visible + ' / ' + c.street.people.length +
      (errors ? ' · ' + errors + t(' missing', ' ausentes') : loading ? ' · +' + loading : ''))
  }
  add(t('Cache', 'Memória'), stats.memory + ' MiB · ' + stats.loading + ' ' + t('loading', 'pendentes'))
  add(t('Frame median', 'Quadro mediano'), app.performanceText())
  const tabs = block('dev-tabs')
  const body = block('dev-body')
  const names = { camera: t('Camera', 'Câmera'), lighting: t('Light', 'Luz'), sky: t('Sky', 'Clima'), rules: t('Rules', 'Regras') }
  const toggle = key => {
    app.weatherEditor = null
    app.devTab = key
    for (const b of tabs.children) b.classList.toggle('chosen', b.dataset.action === key)
    body.replaceChildren(key === 'camera' ? camera(app) : key === 'lighting' ? lighting(app) :
      key === 'sky' ? weather(app) : tuning(app, block('stack knobs')))
  }
  for (const [id, name] of Object.entries(names)) tabs.append(button(name, () => toggle(id), 'tab', { id }))
  toggle(app.devTab || 'camera')
  const link = (name, href) => {
    const a = anchor(name, href + (href.includes('?')?'&':'?') + 'lang=' + app.lang, 'arrow', 'quiet')
    a.target = '_blank'
    a.rel = 'noopener'
    return a
  }
  return block('tools', block('tool-panel', label('Constantinople 1150'),
    block('row spread', title(t('Workshop', 'Oficina')), button(t('Return', 'Voltar'), () => app.play(), 'quiet', { hint: 'F3' })),
    values, tabs, body,
    block('row dev-links', link(t('Cast', 'Elenco'), '/workshop.html'),
      link(t('Rehearse', 'Ensaiar'), '/Tools/rehearsal.html'),
      link(t('Street', 'Rua'), '/Tools/exchange.html'),
      link(t('Lookouts', 'Vigias'), '/?practice=letter&desk=1'),
      link(t('Story', 'História'), '/Story/editor.html'), link(t('Duels', 'Duelos'), '/Systems/lab.html'))))
}

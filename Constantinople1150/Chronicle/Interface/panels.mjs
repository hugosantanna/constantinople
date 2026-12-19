import { act, available, catalog, quote } from '../Systems/index.mjs'
import { scaleFigure } from '../Systems/scale.mjs'
import { chapterId } from '../Engine/campaign.mjs'
import { add, badge, block, button, copy, el, icon, key, label, line, ornament, title } from './elements.mjs'
import { page, topbar } from './menu.mjs'
import { schoolLink } from './training.mjs'
import { quayCard } from './quay.mjs'
import { basketCard, basketPlate, previousAgreement } from './basket.mjs'
import { letterCard, letterReader, letterVoice, pastChapter } from './letters.mjs'

const objectId = id => ({ bread: 'loaf', blue_strip: 'selvedge_b', wax_tablet: 'tablet' }[id] || id)
const itemIcon = id => ({ food: 'loaf', quest: 'journal', weapon: 'hands', armor: 'stat', accessory: 'pack' }[catalog.items[id]?.kind] || 'pack')
const two = number => Number(number.toFixed(2))
const noun = (app, id) => app.l(catalog.items[id].name)
const money = (app, n) => app.t(n === 1 ? '1 coin' : n + ' coins', n === 1 ? '1 moeda' : n + ' moedas')
const purse = app => badge('coin', money(app, app.c.game.coins))
const encumbrance = c => badge('pack', `${two(c.stats.weight)} / ${two(c.stats.capacity)} kg`)

export function tabbar(app, which) {
  const { t } = app
  const nav = el('nav', 'tabs')
  for (const [id, text, hint, glyph] of [
    ['pack', t('Pack', 'Bolsa'), 'I', 'pack'], ['character', t('Skills', 'Habilidades'), 'K', 'stat'],
    ['journal', t('Journal', 'Diário'), 'J', 'journal'], ['map', t('Map', 'Mapa'), 'M', 'map']
  ]) {
    if (app.c.knock?.active && (id === 'pack' || id === 'character')) continue
    nav.append(button(text, () => app.open(id), 'quiet', { glyph, hint, active: which === id, id }))
  }
  return nav
}

function actionButton(app, action, text, cls = 'secondary') {
  const test = act(app.c.game, action, { dryRun: true })
  const tip = !test.ok ? app.l(catalog.messages[test.reason]) : ''
  const b = button(text, () => app.command(action), cls, { id: action.type, muted: !test.ok, tip })
  if (tip) b.append(line('subreason', tip))
  return b
}

function details(app, id, item) {
  const { c, l, t } = app
  const list = block('item-stats')
  const field = (name, value) => list.append(block('', line('muted', name), el('b', '', value)))
  field(t('Mass', 'Peso'), item.weight + ' kg')
  const equipped = c.game.equipment[item.slot] === id
  if (item.kind === 'weapon') {
    const current = catalog.items[c.game.equipment.weapon]
    const comparison = (number, ref) => number === ref ? number : `${number} (${number > ref ? '+' : ''}${two(number - ref)})`
    field(t('Reach', 'Alcance'), comparison(item.reach, current.reach) + ' m')
    field(t('Strike', 'Golpe'), comparison(item.attack.damage, current.attack.damage))
    field(t('Heavy', 'Forte'), comparison(item.heavy.damage, current.heavy.damage))
    field(t('Contact', 'Impacto'), item.attack.contact + ' s')
  } else if (item.kind === 'armor') field(t('Protection', 'Proteção'), item.protection)
  else if (item.kind === 'food') {
    field(t('Health', 'Vida'), '+' + item.heal)
    field(t('Stamina', 'Fôlego'), '+' + item.restore)
  }
  if (item.kind !== 'quest') field(t('Sale', 'Venda'), quote(c.game, id).sell)
  const prop = objectId(id)
  const portrait = block('item-art')
  if (app.hasPreview(prop)) {
    app.preview(portrait, prop)
  } else {
    portrait.append(line('item-seal', icon(itemIcon(id), 76)))
  }
  return block('item-body', portrait, block('row spread', el('h3', '', l(item.name)),
    equipped && badge('check', t('Equipped', 'Em uso'))), copy(l(item.description)), list)
}

export function inventory(app) {
  const { t, l, c, screen } = app
  const game = c.game
  const trade = screen === 'shop'
  const seller = trade ? app.speaker : null
  const choice = trade ? ['buy', 'sell'] : ['inventory', 'stash']
  if (!choice.includes(app.bag)) app.bag = choice[0]
  const bag = app.bag
  const source = bag === 'stash' ? game.stash : game.inventory
  const ids = bag === 'buy' ? seller.stock : Object.keys(source).filter(id =>
    source[id] > 0 && (bag !== 'sell' || quote(game, id).sell > 0))
  const selection = ids.includes(app.item) ? app.item : ids[0]
  const nav = el('nav', 'bag-tabs')
  for (const mode of choice) {
    const text = { inventory: t('Carried', 'Com você'), stash: t('Chest', 'Baú'), buy: t('Buy', 'Comprar'), sell: t('Sell', 'Vender') }
    nav.append(button(text[mode], () => { app.bag = mode; app.item = null; app.draw() }, 'tab', {
      id: 'bag-' + mode, active: bag === mode
    }))
  }
  const objects = block('item-list')
  for (const id of ids) {
    const item = catalog.items[id]
    const b = button(l(item.name), () => { app.item = id; app.draw() }, 'item-row', {
      glyph: itemIcon(id), active: selection === id, id: 'item-' + id
    })
    if (item.slot && game.equipment[item.slot] === id && bag !== 'buy') b.append(icon('check', 17))
    if (bag !== 'buy' && source[id] > 1) b.append(line('muted', '×' + source[id]))
    if (trade) b.append(badge('coin', quote(game, id)[bag]))
    else b.append(line('muted', item.weight + ' kg'))
    objects.append(b)
  }
  if (!ids.length) objects.append(copy(t('Nothing here yet.', 'Ainda não há nada aqui.')))
  const sheet = block('item-detail')
  if (selection) {
    const id = selection, item = catalog.items[id]
    const actions = block('row')
    const offer = (type, text) => actions.append(actionButton(app, { type, id }, text, actions.childElementCount ? 'secondary' : 'primary'))
    if (trade) {
      offer(bag, (bag === 'buy' ? t('Buy', 'Comprar') : t('Sell', 'Vender')) + '  ·  ' + money(app, quote(game, id)[bag]))
    } else if (bag === 'stash') offer('take', t('Take one', 'Retirar um'))
    else if (item.kind === 'quest') actions.append(badge('lock', t('Quest item', 'Item da missão')))
    else {
      if (item.kind === 'food') offer('use', t('Eat', 'Comer'))
      else if (game.equipment[item.slot] !== id) offer('equip', t('Equip', 'Equipar'))
      else if (item.slot !== 'weapon') offer('unequip', t('Remove', 'Tirar'))
      if (available(game, id) > 0) offer('stash', t('Store one', 'Guardar um'))
    }
    if (app.hasPreview(objectId(id))) actions.append(
      button(t('Inspect', 'Examinar'), () => app.examine(objectId(id), noun(app, id)), 'quiet', { glyph: 'eye', id: 'examine' }))
    add(sheet, details(app, id, item), actions)
  }
  const sidebar = block('item-sidebar', title(seller ? l(seller.name) : t('Pack', 'Bolsa')), nav, objects,
    block('row pack-totals', encumbrance(c), purse(app)), !trade && dressButton(app))
  return block('page inventory-page', topbar(app, () => app.play(), trade ? purse(app) : tabbar(app, 'pack')),
    block('inventory-layout', sidebar, sheet))
}

function dressButton(app) {
  return button(app.t('Try an outfit', 'Provar roupas'), () => app.open('wardrobe'), 'quiet', { glyph: 'eye', id: 'wardrobe' })
}

export function character(app) {
  const { c, t, l } = app, g = c.game, s = c.stats
  const stats = block('stat-list')
  for (const [id, rank] of Object.entries(g.stats)) {
    const skill = catalog.stats[id]
    const train = { type: 'train', id }
    const ready = act(g, train, { dryRun: true }).ok
    stats.append(block('skill', block('', label(l(skill.name)), copy(l(skill.description))),
      line('rank-no', rank), button('+', () => app.command(train), 'train', { muted: !ready, tip: l(skill.name), id: 'train-' + id })))
  }
  const equipped = block('equipment-list')
  for (const [id, stat] of [
    [t('Health', 'Vida'), g.hp + ' / ' + s.maxHp],
    [t('Stamina', 'Fôlego'), Math.round(g.stamina) + ' / ' + s.maxStamina],
    [t('Reach', 'Alcance'), s.weapon.reach + ' m'],
    [t('Protection', 'Proteção'), s.protection],
    [t('Quick strike', 'Golpe rápido'), s.weapon.attack.damage],
    [t('Heavy strike', 'Golpe forte'), s.weapon.heavy.damage],
    [t('Weight', 'Peso'), two(s.weight) + ' / ' + s.capacity + ' kg'],
    [t('Meal', 'Refeição'), g.meal ? noun(app, g.meal) : '—']
  ]) equipped.append(block('facts', line('muted', id), line('', stat)))
  return page(app, l(catalog.builds[g.build].name),
    block('skill-body', block('stack', block('row', badge('stat', t('Level ', 'Nível ') + g.level),
      badge('plus', g.points + t(' to spend', ' disponíveis')), line('muted', g.xp + (s.nextXp ? '/' + s.nextXp : '') + ' XP')),
    stats, block('row', button(t('Manage equipment', 'Gerenciar equipamento'), () => app.open('pack'), 'secondary', { glyph: 'pack' }),
      dressButton(app))),
      block('stack', schoolLink(app), equipped)),
    { eyebrow: t('Training', 'Treino'), tools: tabbar(app, 'character'), onBack: () => app.play() })
}

function targetButton(app, marker, caption) {
  const site = app.c.sites[marker.id]
  return button(caption ?? app.l(site.place || site.name), () => {
    app.mapChoice = marker.id
    app.open('map')
  }, 'secondary', { glyph: 'pin', id: 'map-' + marker.id })
}

export function journal(app) {
  const { c, t, l } = app
  const state = c.status
  const letters = c.lead?.chapter === 'knock'
  const entries = el('ol', 'ledger-list')
  if (letters) {
    entries.tabIndex = 0
    entries.setAttribute('aria-label', t('Earlier decisions', 'Decisões anteriores'))
    for (const chapter of [c.table, c.basket, c.quay]) entries.append(pastChapter(app, chapter))
  } else if (c.lead?.evidence) entries.append(el('li', 'quay-evidence', l(c.lead.evidence)))
  if (c.lead?.chapter === 'table') {
    const done = c.basket.describe()
    entries.append(el('li','',el('strong','',l(done.title)), ' · ', l(done.objective)))
  }
  if (['table','basket'].includes(c.lead?.chapter)) entries.append(previousAgreement(c,l))
  if (c.lead && state.ending) entries.append(el('li', '', el('strong', '', l(state.ending.title)), ' · ', l(state.ending.text)))
  if (!state.log.length) entries.append(el('li', '', l(app.script.hook)))
  for (const row of state.log.slice().reverse()) entries.append(el('li', '', l(row.text)))
  const story = block('stack', label(t('Chapter ', 'Capítulo ') + chapterId(state.chapter)),
    title(l(state.title)), copy(l(state.ending?.text || state.objective)),
    block('row', state.markers.map(m => targetButton(app, m))))
  const left = block('stack journal-quests', letters ? letterCard(app, targetButton) :
    ['basket','table'].includes(c.lead?.chapter) ? basketCard(app,targetButton) :
    c.lead ? quayCard(app, targetButton) : story)
  if (app.notes && !c.intervening) {
    const count = app.notes.found + ' / ' + app.notes.total
    left.append(button([t('City notes', 'Notas da cidade'), line('note-count', count)], () => app.study(),
      'secondary journal-notes', { id: 'notes', glyph: 'journal', hint: 'R' }))
  }
  if (c.errand && !c.knock?.active) {
    const job = c.commission('potter', app.lang)
    left.append(block('stack side-job', label(t('A favour', 'Um favor')), el('h3', '', job.title), copy(job.objective),
      job.next ? targetButton(app, { id: job.next }) : badge('check', t('Complete', 'Concluído'))))
  }
  const known = block('recent', label(t('What you know', 'O que você sabe')), entries)
  return block('page journal', topbar(app, () => app.play(), tabbar(app, 'journal')),
    block(letters ? 'journal-layout letter-layout' : 'journal-layout', left, letters ? letterReader(app, known) : known))
}

function replies(app, options) {
  const list = el('ol', 'replies')
  for (const [i, opt] of options.entries()) {
    const text = block('answer', opt.text, opt.reason && line('reason', opt.reason))
    const b = button(text, opt.run, 'reply', { muted: opt.disabled, id: opt.id })
    b.prepend(key(i + 1))
    b.dataset.reply = i + 1
    if (!opt.disabled && opt.glyph) b.append(icon(opt.glyph, 17))
    list.append(el('li', '', b))
  }
  return list
}

function conversation(app, { badge: overline, head, words, options, art, tools }) {
  const { t } = app
  const leave = button(t('Leave', 'Sair'), () => app.play(), 'quiet', { hint: 'Esc', id: 'leave' })
  return block('talk',
    block('talk-shade'),
    block('dialogue', label(overline), title(head), words && copy(words), art,
      replies(app, options), block('row talk-tools', tools, leave)))
}

export function talkPanel(app) {
  const { c, t, l, speaker: s, dialogue: lineNow } = app
  const options = []
  const end = c.status.complete
  let words = lineNow && l(lineNow.text)
  const enquiry=lineNow?.node?.startsWith('water.')
  const visiting=enquiry || lineNow?.node?.startsWith('household.')
  const lamp=c.lamp
  const option = (id, text, run, glyph) => options.push({ id, text, run, glyph })
  if (lineNow) for (const choice of lineNow.choices) {
    const glyph = choice.duel ? 'hands' : choice.stat ? 'stat' : choice.delta?.coins < 0 ? 'coin' : null
    const id = enquiry ? 'water-'+choice.id :
      choice.id === 'leave' && lineNow.node?.startsWith('knock.') ? 'knock-leave' : choice.id
    options.push({ id, text: l(choice.text), disabled: choice.disabled, reason: l(choice.reason), glyph,
      run: () => app.reply(lineNow.node, choice.id) })
  }
  if (!visiting && c.waterLead?.target===s.id) {
    option('water',l(c.waterLead.action),()=>{
      const question=c.askWater(s)
      if (!question) return app.play()
      app.dialogue=question
      app.draw()
    },'ask')
  }
  if (!visiting && lamp?.target===s.id && !lamp.available) {
    const evening=lamp.phase==='invite'
    option('wait-lamp',evening ? t('Wait until dusk','Esperar até o entardecer') :
      t('Wait until dawn','Esperar até o amanhecer'),()=>{
      c.hour=evening ? 'dusk' : 'dawn'
      c.refresh()
      app.persist(true)
      app.draw()
    },'sun')
  }
  if (!visiting && lamp?.target===s.id && lamp.available) {
    option('last-lamp',l(lamp.action),()=>{
      const visit=c.askHousehold(s)
      if (!visit) return app.play()
      app.dialogue=visit
      app.draw()
    },'sun')
  }
  if (!visiting && s.id === 'leon') {
    if (!lineNow) words = t('“The square is clear. Shall we practise? No iron, no grudges.”',
      '“A praça está livre. Vamos treinar? Sem ferro, sem rancor.”')
    if (!c.carryingCup && !c.intervening && !lineNow?.node?.startsWith('table.') && (!lineNow || options.length <= 4)) {
      option('spar', t('Ask for a lesson', 'Pedir uma lição'), () => app.readyBout('spar'), 'hands')
      if (c.game.claimed.includes('duel:spar')) {
        option('master', t('Try the harder drill', 'Tentar o treino avançado'), () => app.readyBout('master'), 'hands')
      }
      if (app.stage.cast.staffReady && !c.mustWalk && (!c.table.link || c.table.complete)) {
        option('borrow',t('Borrow a staff and learn to parry','Pegar um bastão e treinar a defesa'),()=>app.borrow(),'hands')
        if (c.staff) option('three',t('First to three touches','Três toques para vencer'),()=>app.borrow(true),'hands')
      }
    }
  }
  if (!visiting && s.id === 'anna') {
    if (!lineNow) words = end ? t('“A fresh batch, before the coals fade.”', '“Uma nova fornada antes que se apaguem as brasas.”') :
      t('“The oven is hot. What do you need?”', '“O forno está quente. Do que precisa?”')
    option('provisions', t('Buy provisions', 'Comprar provisões'), () => app.shop(c.sites.counter), 'loaf')
  }
  if (s.id === 'irene' && !lineNow) words = t('The shuttle slips through the warp. Irene counts under her breath.',
    'A lançadeira cruza a trama. Irene conta em voz baixa.')
  const echo = c.knock?.echo(s.id) ?? c.table.echo(s.id) ?? c.basket.echo(s.id) ?? c.quay.echo(s.id)
  if (!lineNow && c.carryingCup && ['irene','leon'].includes(s.id)) words=l(c.waterLead.objective)
  else if (!lineNow && echo) words = l(echo)
  if (!lineNow && !words && s.kind === 'trade') return inventory(app)
  if (!lineNow && !words) words = t('You listen. The street carries on around you.', 'Você escuta. A rua segue seu ritmo ao redor.')
  if (!lineNow) option('rest', t('Sit and catch your breath', 'Sentar e tomar fôlego'), () => app.command({ type: 'rest' }), 'sun')
  const prop = lineNow?.prop
  const details = prop && app.stage.cast.library.loaded.has(prop) &&
    button(t('Look closer', 'Ver de perto'), () => app.examine(prop), 'quiet', { glyph: 'eye', id: 'examine' })
  const pottery = s.kind === 'errand' && button(t('Ask about the pottery', 'Perguntar pela cerâmica'),
    () => app.pottery(), 'quiet', { id:'pottery', glyph:'pack' })
  const badge = enquiry ? l(c.waterLead?.title) : visiting ? l(lamp?.title) :
    letterVoice(app, lineNow) ?? (s.id === 'scale' ? t('The weigher', 'O pesador') : l(s.role || s.place))
  const repeat=enquiry && lineNow.cue && button(t('Replay','Repetir'),()=>app.replayWater(),'quiet',
    {glyph:'eye',id:'repeat-water'})
  const cup=enquiry && lineNow.phase==='terms' && lineNow.choice==='buy' &&
    button(t('Turn the cup','Virar a caneca'),()=>{
      app.bottom=!app.bottom
      app.draw()
    },'quiet',{glyph:'eye',id:'turn-cup',active:!!app.bottom})
  const caption=repeat && el('p','water-caption')
  if (caption) {
    caption.id='water-caption'
    caption.setAttribute('role','status')
  }
  return conversation(app, { badge, head: l(s.name), words, options,
    art:caption || basketPlate(lineNow,app.lang), tools: [details,pottery,repeat,cup] })
}

export function offerBout(app) {
  const { c, t, l } = app
  const id = app.boutId
  const next = catalog.encounters[id]
  return conversation(app, {
    badge: l(c.sites.leon.name), head: l(next.name), words: l(next.description),
    art: block('stack duel-keys',
      line('', key('Z'), t('Strike', 'Golpe'), key('X'), t('Guard', 'Defesa')),
      line('', key('C'), t('Heavy', 'Forte'), key('Space'), t('Dodge', 'Esquiva'))),
    options: [{ id: 'begin-bout', text: t('Begin', 'Começar'), run: () => app.command({ type: 'duel', id }), glyph: 'hands' }]
  })
}

export function boutResult(app) {
  const { c, t } = app, e = c.lastDuel
  const head = {
    won: t('You prevail', 'Vitória'), lost: t('A hard lesson', 'Uma lição difícil'),
    yielded: t('You yield', 'Você desistiu')
  }[e.outcome]
  const summary = e.rewarded ? '+' + catalog.encounters[e.id].reward.xp + ' XP  ·  ' +
    money(app, catalog.encounters[e.id].reward.coins) : t('A moment to catch your breath.', 'Um instante para tomar fôlego.')
  return block('result', label(app.l(catalog.encounters[e.id].name) + '  ·  ' + two(e.duration) + ' s'),
    title(head), copy(summary), button(t('Continue', 'Continuar'), () => app.endBout(), 'primary', { id: 'after', glyph: 'arrow' }))
}

export function marketPanel(app) {
  const { c, speaker, t, l } = app
  const data = c.commission(speaker.id, app.lang, app.packing)
  const options = data.actions.map(o => ({
    id: o.id, text: o.label, run: () => app.carry(o.id, data.load), disabled: !o.ok, reason: o.reason
  }))
  if (data.next && data.next !== speaker.id) options.push({
    id: 'next', text: data.objective, glyph: 'pin',
    run: () => { app.mapChoice = data.next; app.open('map') }
  })
  return conversation(app, {
    badge: data.title, head: l(speaker.name), words: data.text, options,
    art: data.load && block('scale', scaleFigure(data.load, app.lastLoad)),
    tools: data.done && badge('check', t('Complete', 'Concluído'))
  })
}

export function ending(app) {
  const { t, l, c } = app
  const end = c.status.ending
  return block('result final-page', label(t('End of the chronicle', 'Fim da crônica')), title(l(end.title)),
    ornament(), copy(l(end.text)), button(t('Stay in the city', 'Ficar na cidade'), () => app.play(), 'primary', { id: 'explore', glyph: 'compass' }),
    button(t('Read your journal', 'Ler o diário'), () => app.open('journal'), 'quiet', { glyph: 'journal' }))
}

export function specimen(app) {
  const { t } = app
  const canvas = block('inspection')
  app.preview(canvas, app.prop)
  const desc = app.stage.cast.library.assets[app.prop]
  return block('page inspect-page', topbar(app, () => app.back()),
    canvas, block('inspection-title', label(t('Drag to turn · scroll to zoom', 'Arraste para girar · role para ampliar')),
      title(app.propLabel || app.l(desc?.name) || t('Evidence', 'Pista'))))
}

import { badge, block, button, copy, el, icon, label, line, title } from './elements.mjs'

// Reading a letter is journal UI only. Do not leave a new field on the save
// or advance the story. Keep a selected page on a language switch.
const reading = new WeakMap()

const roman = ['', 'I', 'II', 'III']
const chapter = (t, round) => round > 3 ? t('Neighbourhood', 'Vizinhança') :
  t('Letter ', 'Carta ') + roman[round]

function fee(app, row) {
  const { t } = app
  const coins = row.coins ?? -(row.cost || 0)
  const money = Math.abs(coins) === 1 ? t(' coin', ' moeda') : t(' coins', ' moedas')
  return (row.xp ? '+' + row.xp + ' XP' : '') +
    (coins ? (row.xp ? '  ·  ' : '') + (coins > 0 ? '+' : '−') + Math.abs(coins) + money : '')
}

export function pastChapter(app, chapter) {
  const { l } = app
  const lead = chapter.describe()
  const amount = fee(app, lead.outcome)
  return el('li', 'letter-prior', el('strong', '', l(lead.title)), ' · ', l(lead.objective),
    amount && line('letter-prior-pay', amount))
}

export function pauseLetter(app) {
  return button(app.t('Bring the letter back', 'Trazer a carta de volta'), () => {
    app.play()
    app.c.leaveIntervention()
  }, 'secondary', { id: 'withdraw', glyph: 'back' })
}

function marks(t, proof) {
  const names = { kin: 'Milion', workers: t('Zoe', 'Zoé'), thread: t('Private word', 'Segredo') }
  const group = el('ul', 'letter-marks')
  group.setAttribute('aria-label', t('Who heard the first two letters', 'Quem ouviu as duas primeiras cartas'))
  for (const [id, name] of Object.entries(names)) {
    const seen = proof[id]
    const item = el('li', seen ? 'known' : '', line('', seen && icon('check', 14)), name)
    item.setAttribute('aria-label', name + ' · ' + (seen ? t('confirmed', 'confirmado') : t('pending', 'pendente')))
    group.append(item)
  }
  return group
}

export function letterCard(app, target) {
  const { c, t, l } = app, lead = c.lead
  const marker = id => target(app, { id }, id === 'irene' ? t('Find Irene', 'Procurar Irene') : null)
  const body = block('stack letter-card', label(chapter(t, lead.round) + '  ·  ' + l(lead.section)), title(l(lead.title)),
    copy(l(lead.objective)))
  if (lead.complete) {
    body.append(badge('check', t('Complete', 'Concluído') + '  ·  ' + fee(app, lead.outcome)),
      copy(l(lead.noticed)), block('row', marker('irene')))
    const job=c.band
    const lamp=c.lamp
    const water=c.waterLead
    if (water) {
      const clue=water.clues.length && el('ul','water-evidence',water.clues.map(item=>el('li','',l(item))))
      const log=water.done ? water.log.slice(0,-1) : water.log
      const card=block('stack letter-band',label(l(water.title)),
        water.done && badge('check',l(water.outcome.title)),copy(l(water.objective)),
        water.target && block('row',target(app,{id:water.target},l(water.action))),
        log.map(item=>line('letter-clue',l(item))),clue || null)
      body.append(card)
    }
    if (lamp) {
      const who=lamp.target && c.sites[lamp.target]
      const next=lamp.available || !who ? null : lamp.phase==='invite' ? 'dusk' : 'dawn'
      const change=next && button(next==='dusk' ? t('Wait until dusk','Esperar até o entardecer') :
        t('Wait until dawn','Esperar até o amanhecer'),()=>{
        c.hour=next
        c.refresh()
        app.persist(true)
        app.draw()
      },'secondary',{id:'visit-hour',glyph:'sun'})
      body.append(block('stack letter-band',label(l(lamp.title)+'  ·  '+l(lamp.section)),
        copy(l(lamp.objective)),line('letter-clue',l(lamp.evidence)),
        lamp.hint && !app.prefs.touch && line('letter-clue',l(lamp.hint)),
        who && block('row',button(who.id==='well' ? t('Find Zoe','Procurar Zoé') : l(who.name),()=>{
          app.mapChoice=who.id
          app.open('map')
        },'secondary',{id:'map-lamp',glyph:'pin'}),change)))
    }
    if (job?.ready) {
      body.append(block('stack letter-band',label(l(job.site.title)+'  ·  '+l(job.owner)),
        copy(l(job.result?.text ?? job.scene.opening)),
        line('letter-clue',l(job.site.objective)),
        block('row',target(app,{id:'loom'},l(job.site.name)))))
    }
  } else {
    if (lead.phase === 'plan' || lead.phase === 'retry' || lead.phase === 'reply')
      body.append(line('letter-sign', icon('eye', 18), l(lead.evidence)))
    if (!lead.repeat) body.append(marks(t, lead.proof))
    if (lead.noticed && !c.knock.active) body.append(line('letter-clue', l(lead.noticed)))
    const actions = c.knock.active ?
      [button(t('Resume', 'Continuar'), () => app.play(), 'primary', { id: 'knock-resume' }), pauseLetter(app)] :
      lead.targets.map(marker)
    body.append(block('row', actions))
  }
  return body
}

// A short blue edge with five intact stitches. Two holes remain where the
// long sixth stitch came out. Keep it decorative beside the written clue.
function seam() {
  const make = (tag, attrs) => {
    const node = document.createElementNS('http://www.w3.org/2000/svg', tag)
    for (const [key, value] of Object.entries(attrs)) node.setAttribute(key, value)
    return node
  }
  const svg = make('svg', { viewBox: '18 0 54 36', class: 'letter-seam', 'aria-hidden': true, fill: 'none' })
  svg.append(make('path', { d: 'M19 2Q37 1 49 2T71 1L70 34Q54 35 41 34T19 35Z', fill: '#cfba8a' }),
    make('path', { d: 'M19 5Q37 4 49 5T71 4M19 31Q38 30 48 31T70 31', stroke: '#254e67', 'stroke-width': 3.7 }),
    make('path', { d: 'M19 10L71 9M19 27L70 26M19 16L71 15M19 21L71 20', stroke: '#93764e', opacity: .3 }))
  for (const y of [32, 27.5, 23, 18.5, 14]) {
    const d = 'M' + (42 + .728 * (20 - y)) + ' ' + y + 'l2.18 -3'
    for (const [width, color] of [[2.65, '#795028'], [1.55, '#ffe59b']])
      svg.append(make('path', { d, stroke: color, 'stroke-linecap': 'round', 'stroke-width': width }))
  }
  for (const [cx, cy] of [[49.6, 9], [54, 3], [60, 9], [65, 9]])
    svg.append(make('circle', { cx, cy, r: 1.12, fill: '#49321f' }))
  for (const [width, color] of [[2, '#875323'], [1, '#ffd674']])
    svg.append(make('path', { d: 'M60 9Q63 8 65 12M65 9L60 12', stroke: color, 'stroke-width': width }))
  return svg
}

function sheet(app, row, current) {
  const { t, l } = app
  const type = current ? t('In hand', 'Em mãos') : t('Reply', 'Resposta')
  const face = block('letter-face',
    block('letter-top', line('', type + '  ·  ' + chapter(t, row.round)), seam()),
    el('h3', '', l(row.title)), el('blockquote', '', l(row.letter)))
  const result = el('article', 'letter-leaf', face)
  if (current && row.round === 1 && app.c.lead.phase === 'offer') {
    const previous = app.c.table.describe()
    result.append(block('letter-receipt', line('letter-in-hand',
      l(previous.title) + '  ·  ' + fee(app, previous.outcome)), copy(l(previous.objective))))
  }
  if (current) return result
  const speaker = {
    well: t('Zoe', 'Zoé'), milion: t('The traveller', 'O viajante'), irene: t('Public reading', 'Leitura no pátio')
  }[row.to]
  const route = {
    clean: t('Unseen', 'Sem chamar atenção'), guard: t('Guard', 'Defesa'),
    crowd: t('Escaped', 'Despiste'), public: t('Reader paid', 'Paga do leitor')
  }[row.result]
  const help = { maria: 'Maria', leon: t('Leon', 'Leão'), petros: t('Petros', 'Pedro') }[row.helper]
  const amount = fee(app, row)
  const relay = help && (t('Relayed by ', 'Recado por ') + help)
  const summary = [speaker, route, relay, amount].filter(Boolean).join('  ·  ')
  const consequence = row.round === 3 && app.c.lead.complete ?
    t('Your choice', 'Sua escolha') + '  ·  ' + l(row.choice) : l(row.text)
  result.append(block('letter-receipt', line('letter-in-hand', summary), copy(consequence)))
  return result
}

export function letterReader(app, earlier) {
  const { c, t, l } = app, lead = c.lead
  const group = el('nav', 'letter-tabs')
  group.setAttribute('aria-label', t('Letters and earlier entries', 'Cartas e registros anteriores'))
  const leaves = block('letter-leaves')
  const status = line('letter-status')
  status.setAttribute('role', 'status')
  const choices = []
  const stamp = [lead.round, lead.phase, lead.history.at(-1)?.id].join('.')
  function choose(id, announce = true) {
    reading.set(c.knock, { id, stamp })
    for (const leaf of choices) {
      const active = leaf.id === id
      leaf.page.hidden = !active
      leaf.tab.setAttribute('aria-pressed', String(active))
      if (active && announce) status.textContent = leaf.name
    }
  }
  function add(id, text, name, page, glyph) {
    const tab = button(text, () => choose(id), '', { id: 'letter-' + id, glyph })
    tab.setAttribute('aria-label', name)
    page.id = 'journal-letter-' + id
    tab.setAttribute('aria-controls', page.id)
    group.append(tab)
    leaves.append(page)
    choices.push({ id, tab, page, name })
  }
  for (const row of lead.history) {
    const mark = row.round <= 3 ? roman[row.round] : t('Last', 'Última')
    add(String(row.round), mark, chapter(t, row.round) + ' · ' + l(row.title), sheet(app, row, false))
  }
  if (!lead.complete) add('now', t('Now', 'Atual'), t('Current letter', 'Carta atual'),
    sheet(app, { round: lead.round, title: lead.section, letter: lead.letter }, true), 'news')
  const latest = choices.at(-1).id
  const previous = t('Earlier entries', 'Registros anteriores')
  add('past', t('Earlier', 'Antes'), previous, earlier, 'journal')
  const saved = reading.get(c.knock)
  choose(saved?.stamp === stamp && choices.some(c => c.id === saved.id) ? saved.id : latest, false)
  return block('letter-reader', group, leaves, status)
}

export function letterVoice(app, dialogue) {
  if (!dialogue?.node?.startsWith('knock.')) return null
  const { t, l, c } = app
  const phase = dialogue.node.split('.')[1]
  if (phase === 'close') return l(c.lead.title)
  if (phase === 'last' || phase === 'done') return t('A reply', 'Uma resposta')
  return chapter(t, c.lead.round) + '  ·  ' + l(c.lead.section)
}

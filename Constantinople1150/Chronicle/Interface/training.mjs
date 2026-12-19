import { apprenticeship } from '../Systems/index.mjs'
import { block, button, copy, el, icon, label, line, title } from './elements.mjs'
import { topbar } from './menu.mjs'

// Original dies for a walking boot, two paths, a shield, two practice
// strikes, scales, a loaf and the grip. The symbols are fictional.
const dies = {
  road: [
    'M17 10h21l-2 7-2 15 5 5 11 4 3 5-1 5H28l-5-4-2 4h-9v-9l6-9 2-13Z',
    'M17 16h20M19 21l15 6M18 30l17-9M18 32l15 6M14 42l14 1 4 3h19M30 40l6-6M38 37l-5 5M43 40l-3 3'
  ],
  relay: [
    'M8 23C20 23 31 14 54 12c-3 6-8 9-16 12l12-1c-3 6-8 9-19 11l12-1c-4 5-9 8-19 9l10-1c-4 6-10 8-20 9l4-12-10-8Z',
    'M14 28c8 4 17-9 32-10M17 32l14-6M20 36l7-3M13 43H7M11 49H5M20 43l3-5'
  ],
  slip: [
    'M49 9C31 11 20 21 19 34l10-6-9 13 4 4 13-4-3-2 8-4C49 29 53 17 49 9Z',
    'M12 53 44 16M21 43l13-10M38 23l-2-5M41 27l-7 1M13 31l-6 4 4 3M51 38l5 4-9 5'
  ],
  yard: [
    'M32 8C27 13 20 15 12 16c0 23 7 30 20 40 13-10 20-17 20-40-8-1-15-3-20-8Z',
    'M32 13c-3 3-10 5-15 7 1 16 4 22 15 30 11-8 14-14 15-30-5-2-12-4-15-7ZM32 20v23M22 31h20M32 23l7 8-7 8-7-8Z'
  ],
  riposte: [
    'M20 37 43 14l10-3-3 10-23 23-7-7ZM13 34l17 17M20 41l-9 9 3 3 9-9M9 49l6 6',
    'M24 40l21-21M10 28C14 14 22 10 31 9M25 6l7 3-4 7M32 47l15-7'
  ],
  drive: [
    'M30 13h7l1 31 6 1v4H23v-4l6-1ZM30 50l-1 6h9l-1-6',
    'M33 18v22M31 13l2-6 4 6M17 38C7 26 11 14 24 9M10 43l8-4 1-8M43 9c9 4 14 13 13 23M49 30l5 7 5-6'
  ],
  bench: [
    'M10 22q9 1 16-3l6-4 6 4q7 4 16 3M32 9v40M19 52h26M25 48h14M5 36q7 12 17 0ZM42 36q9 12 17 0Z',
    'M6 35l8-13 7 13M43 35l7-13 8 13M27 23l5 5 5-5M32 7l3 4-3 4-3-4Z'
  ],
  ration: [
    'M9 36c-3-11 10-20 22-20s25 8 24 19c-3 14-43 14-46 1Z',
    'M20 20q5 9 3 15M29 17q7 7 6 16M39 18q6 5 6 12M12 37c11 6 30 4 39-1M15 50h34'
  ],
  grip: [
    'M17 23v-4c0-6 8-7 8 0v-4c0-6 8-6 8 0v2c0-6 8-5 8 0v6c0-6 8-6 8 0v12l-6 10 1 8H23l1-7-10-11c-5-5-1-13 4-10l9 6',
    'M25 18v6c0 6 8 6 8 0v-7M33 22v6c0 6 8 6 8 0v-6M41 27v3c0 6 8 6 8 0M18 25l6 4 9 4c3 3-1 8-6 6l-7-3M24 46h17M27 50h2M34 50h5'
  ]
}

function die(id) {
  const ns = 'http://www.w3.org/2000/svg'
  const mark = document.createElementNS(ns, 'svg')
  mark.setAttribute('viewBox', '0 0 64 64')
  mark.setAttribute('aria-hidden', 'true')
  mark.classList.add('die')
  for (const d of dies[id]) {
    const shape = document.createElementNS(ns, 'path')
    shape.setAttribute('d',d)
    mark.append(shape)
  }
  return mark
}

export function schoolLink(app) {
  const { active, schools } = apprenticeship(app.c.game, app.lang)
  const candidates = schools.flatMap(s => [s, ...s.specialties])
  const name = candidates.find(s => s.id === active)?.name
  const entry = button(block('lesson-link-name', label(app.t('Apprenticeships','Aprendizado')),
    line('',name || app.t('Choose a school','Escolher escola'))), () => app.open('lessons'),
    'lesson-link', { id:'lessons' })
  entry.prepend(die(active || 'bench'))
  entry.append(icon('arrow',22))
  return entry
}

export function lessons(app) {
  const { c, lang, t } = app
  const book = apprenticeship(c.game, lang)
  const tree = block('teaching-tree')
  tree.setAttribute('role','group')
  tree.setAttribute('aria-label',t('Schools and specialities','Escolas e especialidades'))
  const details = el('section','lesson-detail')
  details.setAttribute('aria-live','polite')
  const records = new Map()
  const initial = app.lesson || book.active || book.schools.find(s => s.unlocked)?.id
  function node(skill, school, base) {
    const title = line('lesson-name', skill.name)
    const medallion = line('medallion',die(skill.id))
    const tag = !school.unlocked ? t('Locked','Bloqueado') : skill.active ? t('Learned','Aprendido') :
      skill.ok ? t('Available','Disponível') : skill.reason
    if (skill.active || !school.unlocked) medallion.append(line('skill-mark', icon(skill.active ? 'check' : 'lock', 15)))
    const b = button(title, () => show(skill.id), 'lesson-node ' + (base ? 'school' : 'specialty'), { id:'lesson-' + skill.id })
    b.prepend(medallion)
    b.dataset.state = skill.active ? 'active' : skill.ok ? 'available' : school.unlocked ? 'waiting' : 'locked'
    b.setAttribute('aria-label', skill.name + ' · ' + tag)
    records.set(skill.id, { b, skill, school, base })
    return b
  }
  for (const school of book.schools) {
    const root = node(school, school, true)
    const arms = school.specialties.map(s => node(s,school,false))
    tree.append(block('school-branch' + (school.active ? ' learning' : ''),root, block('branch-fork'), ...arms))
  }
  const perform = (type, id) => {
    const top = app.ui.scrollTop
    app.command({type,id})
    app.ui.scrollTop = top
    app.ui.querySelector(`[data-action=lesson-${app.lesson}]`)?.focus({ preventScroll:true })
  }
  function show(id) {
    app.lesson = id
    const { skill, school, base } = records.get(id)
    for (const [key, { b }] of records) {
      b.setAttribute('aria-pressed', String(key === id))
      b.tabIndex = key === id ? 0 : -1
    }
    const caption = base ? t('School','Escola') : school.name
    const learn = base ? t('Join this school','Entrar na escola') : t('Learn','Aprender')
    const hint = !school.unlocked ? school.unlock : skill.reason
    let action
    if (skill.active) action = block('lesson-confirmed',icon('check',19),t('Learned','Aprendido'))
    else if (skill.ok) action = button(learn, () => perform('learn', id), 'primary', {glyph:'plus',id:'learn'})
    else action = block('lesson-hint', icon('lock',16),copy(hint))
    const controls = block('stack lesson-actions', action)
    if (book.reset.ok) controls.append(button(t('Leave school','Sair da escola'), () => perform('unlearn'),
      'quiet', {id:'unlearn',glyph:'back'}))
    details.replaceChildren(label(caption),el('h3','',skill.name),copy(skill.description),controls)
  }
  // The same nine choices run left-to-right as branches on wide screens,
  // or top-to-bottom on narrow ones. Preserve ordinary Tab to the action.
  tree.addEventListener('keydown', e => {
    if (!['ArrowUp','ArrowDown','ArrowLeft','ArrowRight','Home','End'].includes(e.key)) return
    const order = [...records.keys()]
    const i = order.indexOf(app.lesson)
    const branch = Math.floor(i/3), child = i%3
    const wide = getComputedStyle(tree).flexDirection === 'row'
    const horizontal = ['ArrowLeft','ArrowRight'].includes(e.key)
    const step = ['ArrowRight','ArrowDown'].includes(e.key) ? 1 : -1
    const jump = horizontal === wide ? ((branch+3+step)%3)*3 + child : branch*3 + (child+3+step)%3
    const key = e.key === 'Home' ? order[0] : e.key === 'End' ? order.at(-1) : order[jump]
    e.preventDefault()
    show(key)
    records.get(key).b.focus()
  })
  show(records.has(initial) ? initial : book.schools[0].id)
  const heading = block('lesson-head', block('', label(t('Training','Treino')), title(t('Apprenticeships','Aprendizado'))),
    block('lesson-xp',line('', c.game.xp + ' XP'),
      line('muted',book.specialty ? t('Specialist','Especialista') :
        book.nextXp ? t('Specialise at ','Especialize-se com ') + book.nextXp + ' XP' :
        t('Specialisation available','Especialização disponível'))))
  const state = t('Choose one school and one speciality. Leave freely outside a bout. Your XP and stat points stay with you.',
    'Escolha uma escola e uma especialidade. Fora dos duelos, você pode deixar a escola sem perder XP nem pontos de atributo.')
  return block('page lesson-page', topbar(app,()=>app.back()),
    block('lesson-paper',heading,block('lesson-body',tree,details),copy(state)))
}

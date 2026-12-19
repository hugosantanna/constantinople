import { catalog, createGame, inspect } from '../Systems/index.mjs'
import { journeyLabel } from '../Story/journey-label.mjs'
import { anchor, badge, block, button, copy, el, elapsed, icon, key, label, line, ornament, range, select, symbol, title, toggle } from './elements.mjs'

export function seal(cls = '') {
  const image = el('img', 'seal ' + cls)
  image.src = '/Interface/seal.svg'
  image.alt = ''
  return image
}

export function topbar(app, exit, extra) {
  const t = app.t
  const back = exit && button(t('Back', 'Voltar'), exit, 'quiet reverse', { glyph: 'back', hint: 'Esc' })
  const sound = app.prefs.volume > 0 && !app.prefs.muted
  return el('header', 'topbar', back || line('wordmark', seal(), t('Constantinople', 'Constantinopla'), line('year', '1150')),
    block('row', extra,
      symbol(sound ? 'sound' : 'mute', sound ? t('Mute', 'Silenciar') : t('Sound on', 'Ativar som'), () => app.mute()),
      button(app.lang === 'en' ? 'PT' : 'EN', () => app.language(), 'language', {
        tip: t('Português do Brasil', 'English'), id: 'language'
      })))
}

function menuItem(text, run, id, featured = false) {
  const item = button(text, run, 'menu-item' + (featured ? ' featured' : ''), { id })
  item.prepend(line('diamond'))
  item.append(icon('arrow', 25))
  return item
}

export function home(app) {
  const { t, l, script } = app
  const hasSave = app.archive.list().some(s => !s.empty)
  const menu = el('nav', 'welcome-menu')
  if (hasSave) menu.append(menuItem(t('Continue', 'Continuar'), () => app.continue(), 'continue', true))
  menu.append(
    menuItem(t('New journey', 'Nova jornada'), () => app.newJourney(), 'new', !hasSave),
    hasSave ? menuItem(t('Load journey', 'Carregar jornada'), () => app.open('slots'), 'slots') :
      menuItem(t('How to play', 'Como jogar'), () => app.open('help'), 'help'),
    menuItem(t('Settings', 'Opções'), () => app.open('settings'), 'settings'))
  const subtitle = app.draft ? t('Story rehearsal', 'Ensaio da história') : t('A chronicle of the Mese', 'Uma crônica da Mese')
  return block('welcome',
    topbar(app, null, app.draft && badge('journal', t('Draft', 'Rascunho'))),
    block('welcome-content',
      label(subtitle),
      el('h1', '', l(script.title)),
      copy(l(script.hook)),
      ornament(),
      menu),
    el('footer', 'welcome-foot',
      anchor(t('Workshop', 'Oficina'), '/workshop.html?lang=' + app.lang, 'tool', 'foot-link'),
      button(t('Sources & credits', 'Fontes e créditos'), () => app.open('credits'), 'foot-link', { id: 'credits' }),
      line('edition', t('Development build', 'Em desenvolvimento'))))
}

export function page(app, head, content, opts = {}) {
  const exit = opts.onBack || (() => app.back())
  return block('page ' + (opts.className || ''),
    topbar(app, exit, opts.tools),
    el('section', 'paper',
      opts.eyebrow && label(opts.eyebrow), head && title(head), content, opts.footer))
}

export function savingSlots(app) {
  const { t, l } = app
  const isNew = app.selectNew
  const slots = block('slots')
  for (const record of app.archive.list()) {
    const { slot, empty, build, savedAt, time, level } = record
    const name = empty ? t('Empty', 'Vazio') : l(catalog.builds[build]?.name) || t('Unreadable', 'Ilegível')
    const desc = !empty && savedAt && new Date(savedAt).toLocaleString(app.lang === 'pt' ? 'pt-BR' : 'en-CA')
    const where = !empty && !app.draft && journeyLabel(app.archive.contents(slot),app.lang)
    const slotText = block('slot-text', line('slot-title', name), where && line('slot-story',where),
      desc && line('slot-detail', desc + '  ·  ' + elapsed(time) + '  ·  ' + t('Level ', 'Nível ') + level))
    const slotChoice = () => {
      if (isNew) {
        app.slot = slot
        if (empty) app.open('origin')
        else app.open('replace')
      } else if (!empty) app.begin({ slot, saved: app.archive.contents(slot) })
    }
    const b = button(slotText, slotChoice, 'slot-item', { muted: !isNew && empty, id: 'slot-' + slot })
    b.prepend(line('slot-number', ['I', 'II', 'III'][slot]))
    b.append(icon('arrow'))
    slots.append(b)
  }
  return page(app, isNew ? t('Choose a place to save', 'Onde salvar') : t('Journeys', 'Jornadas'), slots, {
    className: 'narrow-page',
    eyebrow: app.draft ? t('Rehearsals', 'Ensaios') : t('Saved on this browser', 'Salvo neste navegador')
  })
}

export function replace(app) {
  const { t } = app
  return page(app, t('Replace this journey?', 'Substituir a jornada?'),
    block('stack', copy(t('This place is already in use. Starting over replaces its progress when the new game begins.',
      'Este espaço já está ocupado. O progresso será substituído quando a nova jornada começar.')),
    button(t('Keep it', 'Manter'), () => app.back(), 'primary'),
    button(t('Start over here', 'Recomeçar aqui'), () => app.open('origin'), 'quiet')),
    { className: 'narrow-page' })
}

export function backgrounds(app) {
  const { t, l } = app
  const chosen = catalog.builds[app.build]
  const abilities = inspect(createGame(chosen.id))
  const builds = el('nav', 'origin-list')
  for (const row of Object.values(catalog.builds)) {
    const node = button(l(row.name), () => { app.build = row.id; app.draw() }, 'origin-choice',
      { active: chosen.id === row.id, id: row.id, glyph: { runner: 'compass', porter: 'bow', scribe: 'journal' }[row.id] })
    node.setAttribute('aria-pressed', String(chosen.id === row.id))
    builds.append(node)
  }
  const stats = block('ranks')
  for (const [stat, value] of Object.entries(chosen.stats)) {
    const signs = block('pips')
    for (let i = 1; i <= 6; i++) signs.append(line(i <= value ? 'full' : ''))
    const row = el('div', 'rank', line('', l(catalog.stats[stat].name)), signs, el('b', '', value))
    row.title = l(catalog.stats[stat].description)
    stats.append(row)
  }
  return page(app, t('Who are you?', 'Quem é você?'), block('origin-body', builds,
    block('origin-split',
      block('origin-info',
        el('h3', '', l(chosen.name)),
        copy(l(chosen.description)),
        block('starter', badge('hands', l(catalog.items[chosen.weapon].name)), badge('coin', t('3 coins', '3 moedas')))),
      block('origin-stats', stats,
        line('muted', `${abilities.maxHp} ${t('health', 'de vida')}  ·  ${abilities.maxStamina} ${t('stamina', 'de fôlego')}`))),
    block('row confirm', button(t('Enter the Mese', 'Entrar na Mese'), () => app.begin({ slot: app.slot, build: app.build }),
      'primary', { glyph: 'arrow', id: 'enter' }))), {
      eyebrow: t('Choose a background', 'Escolha sua origem'),
      className: 'backgrounds', onBack: () => app.open('home')
    })
}

export function loading(app) {
  const { t } = app
  return block('loading', seal(), label(t('The Mese at first light', 'A Mese ao amanhecer')),
    el('h2', '', app.l(app.script.title)),
    el('progress', ''), line('load-note', t('Preparing the district', 'Preparando o bairro')))
}

export function settings(app) {
  const { t, prefs: p } = app
  const set = (key, value) => app.preference(key, value)
  return page(app, t('Settings', 'Opções'),
    block('stack options', select(t('Language', 'Idioma'), app.lang, { en: 'English', pt: 'Português (Brasil)' }, () => app.language()),
      range(t('Sound', 'Som'), p.volume, 0, 1, .05, n => set('volume', n), n => Math.round(n * 100) + '%'),
      range(t('Look speed', 'Sensibilidade'), p.sensitivity, .25, 2.5, .05, n => set('sensitivity', n)),
      range(t('Field of view', 'Campo de visão'), p.fov, 45, 80, 1, n => set('fov', n), n => n + '°'),
      range(t('Motion', 'Movimento'), p.motion, 0, 1, .1, n => set('motion', n)),
      range(t('Render scale', 'Escala da imagem'), p.resolution, .55, 1.25, .05, n => set('resolution', n), n => Math.round(n * 100) + '%'),
      select(t('Detail', 'Detalhes'), p.profile, { light: t('Light', 'Leve'), high: t('High', 'Alto'), study: t('Study', 'Estudo') }, name => set('profile', name)),
      toggle(t('Show guidance', 'Mostrar orientação'), p.guidance, state => set('guidance', state)),
      toggle(t('Large text', 'Texto grande'), p.largeText, state => set('largeText', state)),
      toggle(t('Invert vertical look', 'Inverter eixo vertical'), p.invert, state => set('invert', state)),
      toggle(t('Show touch controls', 'Mostrar controles de toque'), p.touch, state => set('touch', state)),
      copy(t('Detail changes take effect when you enter the district. Press F3 in the street for live adjustments.',
        'Os detalhes mudam ao entrar no bairro. Pressione F3 na rua para fazer ajustes ao vivo.')),
      block('row', button(t('Done', 'Concluir'), () => app.back(), 'primary'),
        button(t('Reset', 'Restaurar'), () => app.defaults(), 'quiet'))),
    { className: 'narrow-page' })
}

export function commands(app) {
  const { t } = app
  if (app.c?.lesson) return page(app,t('The long measure','O alcance do bastão'),
    block('manual',copy(t('A touch on a sleeve is one point. The first to three wins. Both staffs are on loan and nobody loses health.',
      'Um toque na manga vale um ponto. Vence quem chegar a três. Os bastões são emprestados e ninguém perde vida.')),
      label(t('Find your reach','Acerte a distância')),
      copy(t('W steps in. S steps back. Z taps the sleeve. Press C into a high guard and follow with Z as the wood springs back.',
        'W avança. S recua. Z toca a manga. Pressione C contra a guarda alta e use Z quando a madeira voltar.')),
      label(t('Read his hands','Observe as mãos')),
      copy(t('Wait for Leon to lift his staff. Tap X as the gold line fills, then Z to answer. Holding early is safe but gives him the next turn.',
        'Espere Leão erguer o bastão. Aperte X enquanto a linha dourada se enche e depois Z para responder. Se defender cedo, a vez continua com ele.')),
      copy(t('Gamepad · Left stick to step, RT to tap, RB to press, LT to guard. A starts the next set. V switches camera.',
        'Controle · Analógico esquerdo para mover, RT para tocar, RB para pressionar, LT para defender. A inicia outra série. V troca a câmera.')),
      button(t('Got it','Entendi'),()=>app.play(),'primary')), {className:'help-page'})
  const courier = app.c?.lead?.chapter === 'knock'
  const controls = [
    ['W A S D', t('Walk. Hold Shift to run.', 'Ande. Segure Shift para correr.')],
    ['← → ↑ ↓', t('Look around or drag the mouse.', 'Olhe ao redor ou arraste o mouse.')],
    ['E', t('Speak, buy or examine.', 'Fale, compre ou examine.')],
    ['R', t('Study a nearby detail or open City notes.', 'Examine um detalhe próximo ou abra as Notas da cidade.')],
    ['F', t('Follow the trail. Move to take over.', 'Siga o caminho. Mova-se para assumir o controle.')],
    ['V · Q', t('Change view · draw or put away a weapon.', 'Mude a visão · empunhe ou guarde a arma.')],
    ['I · J · M', t('Pack, journal and map.', 'Bolsa, diário e mapa.')],
    ['L · H', t('Change the light · show this guide.', 'Mude a luz · mostre este guia.')],
    ['Esc', t('Pause, step back or leave a conversation.', 'Pause, volte ou saia da conversa.')],
    ['1 – 9', t('Choose a reply or action.', 'Escolha uma resposta ou ação.')],
    [t('Click · Z', 'Clique · Z'), t('Quick strike during an agreed bout.', 'Golpe rápido durante o duelo.')],
    [t('Right click · X', 'Clique direito · X'), t('Hold to guard. Time it for a parry.', 'Segure para defender. Acerte o tempo para aparar.')],
    ['C · Space', t('Heavy strike · dodge in the direction of movement.', 'Golpe forte · esquiva na direção do movimento.')],
    ['F3 · F6', t('Developer tools · hide the interface.', 'Ferramentas · ocultar a interface.')]
  ]
  const mission = [
    ['W + F', t('Hold both to follow the letter route.', 'Segure as duas teclas para seguir a rota da carta.')],
    ['E · Q', t('Throw a decoy if you have one · check the letter.', 'Jogue uma isca se tiver uma · confira a carta.')],
    ['X', t('Guard as a hand reaches for the letter.', 'Defenda quando a mão se esticar para pegar a carta.')],
    ['Shift · Esc', t('Sprint · pause to turn back.', 'Corra · pause para voltar.')]
  ]
  const guide = courier ? t('Keep the letter out of sight. Slip behind passers-by or turn a corner. Irene can arrange a public reading of the first three letters.',
    'Leve a carta sem chamar atenção. Passe atrás de outras pessoas ou dobre uma esquina. Irene pode pedir uma leitura das três primeiras cartas em voz alta.') :
    t('Find Anna under the bakery awning. Follow a gold marker or open your map to choose another destination.',
      'Procure Ana sob o toldo da padaria. Siga a marca dourada ou abra o mapa para escolher outro destino.')
  const bindings = list => block('bindings', list.map(([keys, what]) => block('binding', key(keys), line('', what))))
  return page(app, t('How to play', 'Como jogar'),
    block('manual', courier && label(t('Carrying a letter', 'Durante uma entrega')), copy(guide),
    courier && bindings(mission),
    courier && !app.c.knock?.active && label(t('Around the district', 'Pelo bairro')),
    !app.c?.knock?.active && bindings(controls),
    button(t('Got it', 'Entendi'), () => app.back(), 'primary')), { className: 'help-page' })
}

export function pause(app) {
  const { t } = app
  const c = app.c
  return page(app, t('Paused', 'Em pausa'),
    block('stack', menuItem(t('Resume', 'Continuar'), () => app.play(), 'resume', true),
      app.practice && !app.loomTrial && menuItem(app.waterTrial ? t('Study the jar','Examinar a talha') :
        app.staffTrial ? t('Study contact','Examinar contato') :
        t('Lookout map','Mapa dos vigias'),()=>app.fieldDesk?.(app),'field'),
      app.practice && menuItem(app.waterTrial ? t('Restart enquiry','Reiniciar investigação') :
        app.staffTrial ? t('Restart lesson','Reiniciar treino') : app.loomTrial ? t('Restart repair','Reiniciar conserto') :
        t('Restart delivery', 'Reiniciar entrega'),()=>app.begin({}),'restart'),
      c.lesson ? !app.staffTrial && menuItem(t('Return the staff','Devolver o bastão'),()=>app.returnStaff(),'withdraw') :
      c.encounter ? menuItem(c.knock?.active ? t('Bring the letter back', 'Trazer a carta de volta') : t('Step away', 'Sair de cena'), () => {
        app.play()
        c.leaveIntervention()
      }, 'withdraw') :
      c.fighting ? menuItem(t('Yield the bout', 'Desistir do duelo'), () => app.command({ type: 'yield' }), 'yield') :
        menuItem(t('Journal', 'Diário'), () => app.open('journal'), 'journal'),
      menuItem(t('How to play', 'Como jogar'), () => app.open('help'), 'help'),
      menuItem(t('Settings', 'Opções'), () => app.open('settings'), 'settings'),
      menuItem(t('Developer tools', 'Ferramentas'), () => app.open('dev'), 'dev'),
      menuItem(app.practice ? t('Leave rehearsal','Sair do ensaio') :
        t('Save and return to title', 'Salvar e voltar ao início'), () => app.leave(), 'leave')),
    { className: 'narrow-page pause-page', eyebrow: app.l(c.lead?.title ?? c.status.title) +
        (c.knock?.active ? '  ·  ' + app.l(c.lead.section) : '') + '  ·  ' + elapsed(c.time), onBack: () => app.play() })
}

export function credits(app) {
  const { t } = app
  const meta = [
    [t('The district', 'O bairro'), t('Built from the Constantinople 1150 project, its streets, architecture, sounds, review cameras and human studies.',
      'Com as ruas, construções, sons, câmeras de estudo e figuras humanas do projeto Constantinopla 1150.')],
    [t('The tale', 'A história'), t('The people, prices and dispute are fiction. The story draws on Byzantine silk production, the sack of Thebes in 1147 and a poem by Agathias about a throw of the dice.',
      'Os personagens, preços e a disputa são ficcionais. A história se inspira na seda bizantina, no saque de Tebas em 1147 e em um poema de Agátias sobre uma jogada de dados.')],
    [t('The workshop', 'A oficina'), 'Three.js  ·  meshoptimizer  ·  Cormorant Garamond  ·  Source Sans 3']
  ]
  const repo = 'https://github.com/hugosantanna/constantinople'
  return page(app, t('Sources & credits', 'Fontes e créditos'),
    block('stack', meta.map(([head, body]) => block('', label(head), copy(body))),
      anchor(t('Project and asset credits', 'Projeto e créditos dos recursos'), repo + '/blob/main/Constantinople1150/CREDITS.md', 'arrow', 'quiet'),
      anchor(t('Agathias · Greek Anthology IX.482', 'Agátias · Antologia Grega IX.482'),
        'https://anthologiagraeca.org/passages/urn%3Acts%3AgreekLit%3Atlg7000.tlg001.ag%3A9.482/', 'arrow', 'quiet')),
    { className: 'narrow-page' })
}

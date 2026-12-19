const names = {
  player_view: ['Hands', 'Mãos'], staff: ['Walking staff', 'Bordão'], sword: ['Sword', 'Espada'],
  baton: ['Cudgel', 'Bastão'], loaf: ['Round loaf', 'Pão redondo'], selvedge: ['Paired strips', 'Tiras juntas'],
  selvedge_a: ['First strip', 'Primeira tira'], selvedge_b: ['Second strip', 'Segunda tira'],
  tablet: ['Wax tablet', 'Tábua de cera'], coin: ['Copper coin', 'Moeda de cobre'], board: ['Tables', 'Tabuleiro'],
  figs: ['Dried figs', 'Figos secos'], idle: ['At rest', 'Em repouso'], walk: ['Walk', 'Andar'], run: ['Run', 'Correr'],
  talk: ['Speak', 'Falar'], interact: ['Reach', 'Alcançar'], point: ['Point', 'Apontar'], inspect: ['Inspect', 'Examinar'],
  ready: ['Ready', 'Em posição'], armed_walk: ['Walk armed', 'Andar com arma'], armed_run: ['Run armed', 'Correr com arma'],
  guard: ['Guard', 'Defesa'], attack: ['Strike', 'Golpe'], heavy: ['Heavy strike', 'Golpe forte'],
  dodge: ['Dodge', 'Esquiva'], hit: ['Take a blow', 'Receber golpe'], yield: ['Yield', 'Render-se'],
  show_tape: ['Match the cloth', 'Conferir as tiras'], show_board: ['Present the board', 'Mostrar o tabuleiro'],
  show_tablet: ['Read the account', 'Ler as contas'], show_loaf: ['Offer bread', 'Oferecer o pão'],
  lower_tablet: ['Lower the tablet', 'Baixar a tabuinha'], cough: ['Cough', 'Tossir'],
  actor: ['Character', 'Personagem'], weapon: ['Weapon', 'Arma'], food: ['Provisions', 'Provisões'],
  evidence: ['Evidence', 'Indício'], currency: ['Currency', 'Moeda'], game: ['Board game', 'Jogo de mesa'],
  view: ['First person', 'Primeira pessoa'], body: ['Whole', 'Inteiro'], bust: ['Portrait', 'Retrato'],
  face: ['Face', 'Rosto'], grip: ['Grip', 'Pegada'], feet: ['Feet', 'Pés'], side: ['Profile', 'Perfil'],
  back: ['Back', 'Costas'], eyes: ['Eyes', 'Olhos'], dye: ['Tunic', 'Túnica'], trim: ['Trim', 'Bordado'],
  hose: ['Hose', 'Calças'], leather: ['Leather', 'Couro'], accent: ['Accent', 'Detalhes'], hair: ['Hair', 'Cabelo'],
  age: ['Age', 'Idade'], mass: ['Build', 'Porte'], height: ['Height', 'Altura'], muscle: ['Muscle', 'Músculo'],
  gait: ['Cadence', 'Cadência'], gesture: ['Gesture', 'Gestos'], hem: ['Hem', 'Bainha'], boot: ['Boot', 'Bota'],
  silk: ['Window', 'Janela'], lamp: ['Lamplight', 'Lamparina'], market: ['Market', 'Mercado'], form: ['Sculpture', 'Escultura'],
  power: ['Key light', 'Luz principal'], fill: ['Sky fill', 'Luz do céu'], edge: ['Rim light', 'Contraluz'],
  angle: ['Direction', 'Direção'], pitch: ['Elevation', 'Elevação'], ev: ['Exposure', 'Exposição'],
  pose: ['Motion', 'Ação'], outfit: ['Wardrobe', 'Figurino'], rig: ['Rig', 'Rig'], light: ['Lighting', 'Luz']
}

export function localize(id, lang, library) {
  if (id.startsWith('staff_')) return localize(id.slice(6), lang, library) + ' · ' + (lang === 'pt' ? 'Duas mãos' : 'Two hands')
  return library.assets[id]?.name?.[lang] || names[id]?.[lang === 'pt' ? 1 : 0] || id.replaceAll('_', ' ')
}

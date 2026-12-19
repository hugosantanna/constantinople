const words = {
  en: {
    studio: 'Light & lens', year: 'Constantinople · 1150', locale: 'PT', language: 'Português',
    dawn: 'Dawn', day: 'Day', dusk: 'Dusk', night: 'Night', hour: 'Time of day', camera: 'Camera',
    look: 'Preset', custom: 'Custom settings', saved: 'Saved on this device', entry: 'Opening settings',
    pin: 'Pin frame', compare: 'Compare', focusPick: 'Pick focus', split: 'Comparison divider',
    right: 'Current', left: 'Pinned', scope: 'Meter', preview: 'View', previewLabel: 'Image inspection',
    final: 'Final image', contact: 'Contact shade', focus: 'Focus plane', bloom: 'Bloom only', limits: 'Exposure',
    sun: 'Light', air: 'Air & fire', sky: 'Sky', lens: 'Lens', color: 'Colour',
    contactHint: 'Dark marks show light lost at close surfaces.',
    focusHint: 'Amber is near. Blue is far. The sharp plane stays grey.',
    focusOff: 'Open the aperture or pick a point to see the focus plane.',
    bloomHint: 'Light spreading from the brightest parts of the scene.',
    limitsHint: 'Blue marks the bottom 2% of brightness. Red marks the top 2%.',
    pinHint: 'Pin the current image for comparison',
    pickHint: 'Select a surface. With a keyboard, press Enter to focus the centre.',
    focusError: 'Depth is unavailable in this frame.',
    focusValue: 'Focus distance', pinned: 'Current frame pinned', frameless: 'Cannot read this frame.',
    import: 'Import', export: 'Export', reset: 'Reset all', apply: 'Apply', keep: 'Save look',
    undo: 'Undo', redo: 'Redo', back: 'Return to game', close: 'Cancel', discard: 'Cancel edits',
    saveOk: 'Saved on this device', saveError: 'Storage unavailable. Export a file instead.',
    loadOk: 'Light settings loaded', loadError: 'Choose a valid lighting JSON file under 16 KiB.',
    basic: 'Light mode uses direct rendering. Choose High or Study for lens and colour tools.',
    loading: 'Setting camera…', failed: 'Could not load this view.', restore: 'Reset',
    dark: 'Shadows', bright: 'Highlights', meter: 'Brightness distribution',
    pan: 'Drag to look, scroll to zoom. Arrow keys also move the camera.',
    viewReset: 'Reset camera', collapse: 'Hide controls', expand: 'Show controls',
    frame: 'Camera frame', previous: 'Previous frame', next: 'Next frame',
    shot: 'Save frame', captureError: 'Could not capture the image.', full: 'Full view',
    stop: 'Pause scene', start: 'Play scene', motion: 'Play the scene to check light in motion.',
    touch: 'Focus on this point', idle: 'Live camera', editing: 'Visual study'
  },
  pt: {
    studio: 'Luz e lente', year: 'Constantinopla · 1150', locale: 'EN', language: 'English',
    dawn: 'Aurora', day: 'Dia', dusk: 'Ocaso', night: 'Noite', hour: 'Hora do dia', camera: 'Câmera',
    look: 'Predefinição', custom: 'Ajustes pessoais', saved: 'Salvo no dispositivo', entry: 'Ajustes iniciais',
    pin: 'Fixar cena', compare: 'Comparar', focusPick: 'Focar aqui', split: 'Divisória de comparação',
    right: 'Atual', left: 'Fixa', scope: 'Medidor', preview: 'Vista', previewLabel: 'Inspeção da imagem',
    final: 'Imagem final', contact: 'Contato', focus: 'Plano de foco', bloom: 'Brilho', limits: 'Exposição',
    sun: 'Luz', air: 'Ar e fogo', sky: 'Clima', lens: 'Lente', color: 'Cor',
    contactHint: 'As marcas escuras mostram a sombra entre superfícies próximas.',
    focusHint: 'Âmbar indica perto. Azul, longe. O plano nítido fica cinza.',
    focusOff: 'Aumente a abertura ou escolha um ponto para ver o plano de foco.',
    bloomHint: 'Luz espalhada pelas partes mais claras da cena.',
    limitsHint: 'Azul indica os 2% mais escuros da escala. Vermelho, os 2% mais claros.',
    pinHint: 'Fixar a cena atual para comparação',
    pickHint: 'Escolha uma superfície. Pressione Enter para focar o centro.',
    focusError: 'Profundidade indisponível nesta cena.',
    focusValue: 'Distância de foco', pinned: 'Cena atual fixada', frameless: 'Não foi possível ler a cena.',
    import: 'Importar', export: 'Exportar', reset: 'Restaurar', apply: 'Aplicar', keep: 'Salvar luz',
    undo: 'Desfazer', redo: 'Refazer', back: 'Voltar ao jogo', close: 'Cancelar', discard: 'Descartar ajustes',
    saveOk: 'Salvo no dispositivo', saveError: 'Armazenamento indisponível. Exporte um arquivo.',
    loadOk: 'Ajustes de luz carregados', loadError: 'Escolha um arquivo JSON de luz válido com até 16 KiB.',
    basic: 'O modo leve usa renderização direta. Escolha Alta ou Estudo para ajustar lente e cor.',
    loading: 'Posicionando a câmera…', failed: 'Não foi possível carregar a vista.', restore: 'Restaurar',
    dark: 'Sombras', bright: 'Realces', meter: 'Distribuição de brilho',
    pan: 'Arraste para olhar, use a roda para ampliar. As setas também movem a câmera.',
    viewReset: 'Restaurar câmera', collapse: 'Ocultar controles', expand: 'Mostrar controles',
    frame: 'Quadro da câmera', previous: 'Quadro anterior', next: 'Próximo quadro',
    shot: 'Salvar imagem', captureError: 'Não foi possível capturar a imagem.', full: 'Vista completa',
    stop: 'Pausar a cena', start: 'Animar a cena', motion: 'Anime a cena para verificar a luz em movimento.',
    touch: 'Focar neste ponto', idle: 'Câmera ao vivo', editing: 'Estudo visual'
  }
}
export const language = code => words[code === 'pt' ? 'pt' : 'en']

const icons = {
  dawn: 'M2 16h20M4 20h16M6 16a6 6 0 0112 0M12 11V2m-3 3 3-3 3 3M3 9l2 2m14 0 2-2',
  day: 'M12 6a6 6 0 110 12 6 6 0 010-12M12 1v2m0 18v2M1 12h2m18 0h2M4 4l1.5 1.5m13 13L20 20M4 20l1.5-1.5m13-13L20 4',
  dusk: 'M2 16h20M4 20h16M6 16a6 6 0 0112 0M12 2v8M9 7l3 3 3-3M3 9l2 2m14 0 2-2',
  night: 'M20.5 15.5A9.5 9.5 0 118.5 3.4 9 9 0 0020.5 15.5ZM18 3v6m-3-3h6',
  undo: 'M8 4l-5 5 5 5M3 9h11a6 6 0 010 12h-3',
  redo: 'M16 4l5 5-5 5m5-5H10a6 6 0 000 12h3',
  reset: 'M3 5v6h6M3 11a9 9 0 119 10 9 9 0 01-8-5',
  pin: 'M9 3h9m-7 0-4 8-4 2 8 6 1-5 7-6M7 16l-5 6M15 3l5 5',
  compare: 'M12 1v22M9 4H3v16h6M15 4h6v16h-6',
  split: 'M9 7l-5 5 5 5m6-10 5 5-5 5',
  meter: 'M2 20h20M4 17v-5m4 5V6m4 11V3m4 14V9m4 8v-3',
  focusPick: 'M9 3H3v6m12-6h6v6M3 15v6h6m12-6v6h-6M8 12h8m-4-4v8',
  camera: 'M3 7h5l1.5-3h5L16 7h5v13H3ZM12 9a4 4 0 110 8 4 4 0 010-8',
  import: 'M12 15V2M7 7l5-5 5 5M4 15v6h16v-6',
  export: 'M12 2v13m-5-5 5 5 5-5M4 15v6h16v-6',
  apply: 'M3 12l6 6 12-12',
  close: 'M5 5l14 14M19 5 5 19',
  back: 'M21 12H3m7-7-7 7 7 7',
  angle: 'M6 9l6 6 6-6',
  expand: 'M8 3H3v5m13-5h5v5M3 16v5h5m13-5v5h-5',
  collapse: 'M3 8h5V3m8 0v5h5M3 16h5v5m8 0v-5h5',
  start: 'M6 3l14 9-14 9Z',
  previous: 'M5 4v16M19 4l-11 8 11 8Z',
  next: 'M19 4v16M5 4l11 8-11 8Z',
  stop: 'M7 4v16m10-16v16'
}
export function sign(name, size = 18) {
  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg')
  const path = document.createElementNS(svg.namespaceURI, 'path')
  path.setAttribute('d', icons[name])
  svg.setAttribute('viewBox', '0 0 24 24')
  svg.setAttribute('width', size)
  svg.setAttribute('height', size)
  svg.setAttribute('aria-hidden', 'true')
  svg.append(path)
  return svg
}

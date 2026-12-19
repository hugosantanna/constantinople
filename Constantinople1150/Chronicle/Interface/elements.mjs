const signs = {
  arrow: 'M3 12h18m-6-6 6 6-6 6',
  back: 'M21 12H3m6-6-6 6 6 6',
  plus: 'M4 12h16M12 4v16',
  close: 'M5 5l14 14M5 19 19 5',
  pause: 'M8 5v14m8-14v14',
  compass: 'M12 2v3m0 14v3M2 12h3m14 0h3M12 12m-8.5 0a8.5 8.5 0 1 0 17 0 8.5 8.5 0 1 0-17 0M17 7l-3 7-7 3 3-7Z',
  journal: 'M4 4c4-1 7 1 8 2q4-3 8-2v15q-4-1-8 2-4-3-8-2ZM12 6v15M8 6v7l-1-1-1 1V5',
  map: 'M3 6l6-3 6 3 6-3v15l-6 3-6-3-6 3ZM9 3v15m6-12v15',
  pack: 'M8 6V4q4-3 8 0v2M4 10q0-4 4-4h8q4 0 4 4v9a2 2 0 0 1-2 2H6q-2 0-2-2ZM4 10q8 6 16 0M11 12h2v4h-2Z',
  coin: 'M12 2a10 10 0 1 1 0 20 10 10 0 1 1 0-20M12 5a7 7 0 1 1 0 14 7 7 0 1 1 0-14M12 7v10M9 10h6m-5 6h4',
  tool: 'm3 20 13-13m-4-4 8 8 2-2-8-8ZM4 3l3 1 6 8m3 3 5 5-1 1-5-5M3 18l3 3',
  hands: 'M7 16 19 4l2-1-1 4L9 18m-5-5 7 7M3 21l4-4m10-1L5 4 3 3l1 4 11 11m5-5-7 7m8 1-4-4',
  stat: 'm12 2 9 6-3 10-6 4-6-4L3 8Zm0 0v20M3 8h18M6 18l6-10 6 10',
  bow: 'M3 8h18m-9-4v16M5 8l-3 7h6Zm14 0-3 7h6ZM7 20h10',
  loaf: 'M3 17C-1 8 6 4 13 5c8 0 11 8 7 12Q12 22 3 17ZM8 6l2 5m3-6 2 5m2-4 2 4',
  lock: 'M6 10h12v10H6ZM8 10V7a4 4 0 1 1 8 0v3m-4 4v2',
  sign: 'M5 12l5 5 9-10',
  pin: 'M12 2 4 10l8 12 8-12ZM12 7l-3 3 3 4 3-4Z',
  sun: 'M12 2v3m0 14v3M2 12h3m14 0h3M5 5l2 2m10 10 2 2M5 19l2-2M17 7l2-2M12 7a5 5 0 1 1 0 10 5 5 0 1 1 0-10',
  sound: 'M3 9h4l5-5v16l-5-5H3Zm13-1q4 4 0 8m3-11q7 7 0 14',
  mute: 'M3 9h4l5-5v16l-5-5H3Zm13 0 6 6m-6 0 6-6',
  settings: 'M3 6h3m4 0h11M3 12h10m4 0h4M3 18h5m4 0h9M6 4h4v4H6Zm7 6h4v4h-4ZM8 16h4v4H8Z',
  lens: 'M3 7h5l1-3h6l1 3h5v13H3Zm9 2a4 4 0 1 1 0 8 4 4 0 1 1 0-8',
  eye: 'M2 12Q12-3 22 12 12 27 2 12ZM12 9a3 3 0 1 1 0 6 3 3 0 1 1 0-6',
  file: 'M12 2v13m-5-5 5 5 5-5M4 16v5h16v-5',
  check: 'm4 12 5 5 11-11',
  ask: 'M4 4h16v12H9l-5 4Zm4 4h8m-8 4h5',
  news: 'M5 4h13v17H6q-3 0-3-3V7h2M5 7v11m4-9h5m-5 4h5m-5 4h3'
}

export function icon(id, size = 20) {
  const ns = 'http://www.w3.org/2000/svg'
  const node = document.createElementNS(ns, 'svg')
  node.setAttribute('width', size)
  node.setAttribute('height', size)
  node.setAttribute('aria-hidden', 'true')
  node.setAttribute('viewBox', '0 0 24 24')
  node.classList.add('icon')
  const path = document.createElementNS(ns, 'path')
  path.setAttribute('d', signs[id] || signs.stat)
  node.append(path)
  return node
}

export function add(parent, ...children) {
  for (const child of children.flat(3)) {
    if (child !== undefined && child !== null && child !== false) parent.append(child)
  }
  return parent
}

export function el(tag, cls, ...children) {
  const node = document.createElement(tag)
  if (cls) node.className = cls
  return add(node, ...children)
}
export const block = (cls, ...children) => el('div', cls, ...children)
export const line = (cls, ...children) => el('span', cls, ...children)
export const key = text => el('kbd', '', text)
export const label = text => el('p', 'label', text)
export const title = text => el('h2', '', text)
export const copy = text => el('p', 'copy', text)
export const ornament = () => block('ornament', line())
export const badge = (id, text) => line('badge', icon(id, 16), text)

export function button(text, onClick, cls = '', { glyph, hint, muted, tip, active, id } = {}) {
  const node = el('button', cls, glyph && icon(glyph), line('action-label', text), hint && key(hint))
  node.type = 'button'
  if (id) node.dataset.action = id
  if (tip) node.title = tip
  if (active) node.classList.add('chosen')
  if (muted) node.disabled = true
  if (onClick) node.addEventListener('click', onClick)
  return node
}

export function symbol(id, tip, onClick, cls = '') {
  const b = el('button', 'symbol ' + cls, icon(id))
  b.type = 'button'
  b.title = tip
  b.setAttribute('aria-label', tip)
  b.addEventListener('click', onClick)
  return b
}

export function anchor(text, href, glyph, cls = '') {
  const a = el('a', cls, glyph && icon(glyph), line('action-label', text))
  a.href = href
  return a
}

export function range(text, value, min, max, step, onChange, display = n => n.toFixed(step >= 1 ? 0 : 2)) {
  const input = el('input')
  Object.assign(input, { type: 'range', min, max, step, value })
  const out = el('output', '', display(value))
  input.addEventListener('input', () => {
    const n = input.valueAsNumber
    out.textContent = display(n)
    onChange(n)
  })
  return el('label', 'range', line('', text), input, out)
}

export function select(text, selected, options, onChange) {
  const list = el('select')
  for (const [id, name] of Object.entries(options)) list.append(new Option(name, id, false, selected === id))
  list.addEventListener('change', () => onChange(list.value))
  return el('label', 'setting', line('', text), list)
}

export function toggle(text, value, onChange) {
  const input = el('input')
  Object.assign(input, { type: 'checkbox', checked: value })
  input.addEventListener('change', () => onChange(input.checked))
  return el('label', 'setting', line('', text), input)
}

export function download(name, contents) {
  const blob = new Blob([typeof contents === 'string' ? contents : JSON.stringify(contents, null, 2)], { type: 'application/json' })
  const a = el('a')
  a.download = name
  a.href = URL.createObjectURL(blob)
  a.click()
  setTimeout(() => URL.revokeObjectURL(a.href), 1000)
}

export function pickFile(labelText, maxSize, onData, onError) {
  const input = el('input')
  input.type = 'file'
  input.accept = '.json,application/json'
  input.addEventListener('change', async () => {
    const file = input.files[0]
    if (!file) return
    try {
      if (file.size > maxSize) throw Error('Size')
      await onData(JSON.parse(await file.text()))
    } catch { onError() }
    finally { input.value = '' }
  })
  return el('label', 'file', icon('file'), labelText, input)
}

export function elapsed(seconds) {
  const minutes = Math.floor((seconds || 0) / 60)
  return Math.floor(minutes / 60) + 'h ' + String(minutes % 60).padStart(2, '0') + 'm'
}

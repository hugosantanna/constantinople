// Drafts are untrusted. Insert text only through DOM text nodes and inputs.
export const el = (name, cls, ...children) => {
    const item = document.createElement(name);
    if (cls) item.className = cls;
    add(item, ...children);
    return item;
};
export function add(item, ...children) {
    for (const c of children.flat()) if (c != null && c !== false) item.append(c);
    return item;
}
export function set(item, ...children) {
    item.replaceChildren();
    return add(item, ...children);
}
export function svg(name, fields) {
    const element = document.createElementNS('http://www.w3.org/2000/svg', name);
    for (const [key, value] of Object.entries(fields)) element.setAttribute(key, value);
    return element;
}
const symbols = {
    book: 'M4 4h4q3 0 4 2 1-2 4-2h4v14h-4q-3 0-4 2-1-2-4-2H4ZM12 6v14',
    script: 'M5 3h13v15H5Zm3 4h7m-7 4h7m-7 4h4M8 21h13V6',
    feather: 'M3 21 16 8M6 18l2-9a8 8 0 0 1 6-5l7-1-1 7-4 2h3a8 8 0 0 1-5 5Z',
    undo: 'M9 5 3 11l6 6M3 11h10q8 0 8 8',
    redo: 'M15 5l6 6-6 6m6-6H11q-8 0-8 8',
    close: 'M6 6l12 12M6 18 18 6',
    back: 'M10 5 3 12l7 7M3 12h18',
    next: 'm9 5 7 7-7 7',
    more: 'm5 9 7 7 7-7',
    play: 'M6 4v16l13-8Z',
    check: 'm4 12 5 5L20 6',
    search: 'M17 10a7 7 0 1 1-14 0 7 7 0 0 1 14 0Zm-2 5 6 6',
    graph: 'M7 6h5v12H7m5-6h5M3 4h4v4H3Zm0 12h4v4H3Zm14-6h4v4h-4Z',
    import: 'M3 17v4h18v-4M12 16V3M6 9l6-6 6 6',
    export: 'M3 17v4h18v-4M12 3v13M6 10l6 6 6-6',
    tune: 'M3 6h5m4 0h9m-9-2H8v4h4Zm-9 8h12m4 0h2m-2-2h-4v4h4ZM3 18h2m4 0h12M9 16H5v4h4Z',
    add: 'M12 4v16M4 12h16',
    diamond: 'm12 2 9 10-9 10-9-10Zm0 6 3.5 4-3.5 4-3.5-4Z',
    talk: 'M3 4h18v13H10l-5 4v-4H3Zm4 5h10M7 13h7',
    outcome: 'M6 22V3m0 1h7l2 2h5v9h-5l-2-2H6',
    lock: 'M5 10h14v11H5Zm3 0V7a4 4 0 0 1 8 0v3m-4 4v3',
    refresh: 'M4 10a8 8 0 1 1 1 7M4 4v6h6',
    detail: 'M12 3a9 9 0 1 1 0 18 9 9 0 1 1 0-18ZM12 11v6m0-10v.1',
    coin: 'M12 3a9 9 0 1 1 0 18 9 9 0 1 1 0-18Zm0 4 4 5-4 5-4-5Z',
    alert: 'm12 3 10 17H2Zm0 6v5m0 3v.2',
    pause: 'M8 4v16m8-16v16',
    hand: 'M3 14h3l6-3 5 1v2l-5 1m5-1 4-2 1 2-9 5-7-1H3',
    pin: 'M5 10a7 7 0 0 1 14 0c0 5-7 11-7 11S5 15 5 10Zm7-3a3 3 0 1 1 0 6 3 3 0 0 1 0-6Z',
    points: 'm12 2 3 7 7 3-7 3-3 7-3-7-7-3 7-3Z',
    door: 'M12 3H4v18h8m4-14 5 5-5 5m5-5H9',
    settings: 'M4 5h16M4 12h16M4 19h16'
};
export function icon(name) {
    const g = svg('svg', {
        viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor', 'stroke-width': 1.6,
        'stroke-linejoin': 'round', 'stroke-linecap': 'round', 'aria-hidden': true, class: 'icon'
    });
    g.append(svg('path', { d: symbols[name] }));
    return g;
}
export function button(text, action, cls = '', glyph, tooltip) {
    const item = el('button', cls, glyph && icon(glyph), text);
    item.type = 'button';
    if (action) item.addEventListener('click', action);
    if (tooltip) {
        item.title = tooltip;
        if (!text || typeof text !== 'string') item.setAttribute('aria-label', tooltip);
    }
    return item;
}
export function select(value, entries, change, label) {
    const item = el('select');
    for (const [id, name] of entries) item.add(new Option(name, id));
    item.value = String(value);
    item.setAttribute('aria-label', label);
    item.addEventListener('change', () => change(item.value));
    return item;
}
export function quantity(value, min, max, change, label) {
    const item = el('input');
    Object.assign(item, { type: 'number', value, min, max, step: 1 });
    item.setAttribute('aria-label', label);
    item.addEventListener('change', () => {
        if (!item.value || !item.checkValidity()) item.value = value;
        else change(Number(item.value));
    });
    return item;
}
export const label = (text, child, cls = '') => el('label', 'field ' + cls, el('span', 'label', text), child);
export const link = (href, text, cls, symbol) => {
    const item = el('a', cls, symbol && icon(symbol), text);
    item.href = href;
    return item;
};
export const active = (button, on) => {
    button.classList.toggle('active', on);
    button.setAttribute('aria-pressed', String(on));
    return button;
};
export const identify = (item, id) => Object.assign(item, { id });

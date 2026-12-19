import { THREADS as n, binding, editThread, raised, rebind } from '../Engine/loom.mjs';
import { active, button, el, set, label, select } from './dom.mjs';
import { tagged } from './loom-paint.mjs';

function drawGrid(context, draft, end, row) {
    const c = context;
    const edge = c.canvas.width / n;
    for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
        const x = j * edge, y = (n - 1 - i) * edge;
        const over = raised(draft, j, i);
        const dye = draft.palette[over ? draft.warp[j] : draft.weft[i]];
        c.fillStyle = dye;
        c.fillRect(x, y, edge, edge);
        c.fillStyle = 'rgba(0,0,0,.23)';
        c.fillRect(x, y, 1.5, edge);
        c.fillRect(x, y, edge, 1.5);
        const luma = [1, 3, 5].reduce((p, k, z) =>
            p + parseInt(dye.slice(k, k + 2), 16) * [.2, .72, .08][z], 0);
        c.fillStyle = luma > 149 ? '#19150e9c' : '#fff8d988';
        if (over) c.fillRect(x + edge * .45, y + 3, edge * .12, edge - 6);
        else c.fillRect(x + 3, y + edge * .45, edge - 6, edge * .12);
    }
    const u = end * edge, v = (n - 1 - row) * edge;
    c.fillStyle = '#fff7cf38';
    c.fillRect(u, 0, edge, c.canvas.height);
    c.fillRect(0, v, c.canvas.width, edge);
    c.strokeStyle = '#23150c';
    c.lineWidth = 9; c.strokeRect(u, v, edge, edge);
    c.strokeStyle = '#fff1bd';
    c.lineWidth = 5; c.strokeRect(u, v, edge, edge);
}

export function draftGrid(api, edit) {
    const { t } = api;
    let x = 0, y = 0;
    const grid = tagged(el('canvas', 'loom-grid'), 'grid');
    grid.height = grid.width = 576;
    grid.tabIndex = 0;
    grid.setAttribute('role', 'img');
    const picker = t('Select a crossing with the arrow keys or the fields below.',
        'Escolha um cruzamento com as setas ou os campos abaixo.');
    grid.setAttribute('aria-label', picker);
    const c = grid.getContext('2d');
    const status = el('div', 'loom-cell');
    status.setAttribute('role', 'status');
    const numbers = Array.from({ length: n }, (_, i) => [i, i + 1]);
    const warp = t('Warp', 'Urdidura'), pick = t('Row', 'Carreira');
    const end = tagged(select(x, numbers, i => choose(Number(i), y), warp), 'warp');
    const row = tagged(select(y, numbers, i => choose(x, Number(i)), pick), 'pick');
    function choose(i, j) {
        x = (i + n) % n;
        y = (j + n) % n;
        update();
    }
    grid.addEventListener('click', e => {
        const r = grid.getBoundingClientRect();
        const at = u => Math.max(0, Math.min(n - 1, Math.floor(u * n)));
        choose(at((e.clientX - r.left) / r.width), n - 1 - at((e.clientY - r.top) / r.height));
    });
    grid.addEventListener('keydown', e => {
        const delta = { ArrowUp: [0, 1], ArrowDown: [0, -1], ArrowLeft: [-1, 0], ArrowRight: [1, 0] }[e.key];
        if (!delta || e.altKey || e.ctrlKey || e.metaKey) return;
        e.preventDefault();
        choose(x + delta[0], y + delta[1]);
    });
    const lines = {
        warp: t('Warp dye', 'Cor vertical'),
        weft: t('Weft dye', 'Cor horizontal'),
        groups: t('Warp group', 'Grupo do fio'),
        lifts: t('Lift groups', 'Erguer grupos')
    };
    const buttons = {};
    function line(key) {
        const group = buttons[key] = [0, 1, 2, 3].map(i => {
            const dye = ['warp', 'weft'].includes(key);
            const handle = () => {
                const d = api.draft;
                const index = ['weft', 'lifts'].includes(key) ? y : x;
                const v = key === 'lifts' ? parseInt(d.lifts[y], 16) ^ (1 << i) : i;
                edit(editThread(d, key, index, v));
            };
            const label = lines[key] + ' ' + (i + 1);
            const item = tagged(button(String(i + 1), handle, dye ? 'loom-skein' : '', null, label),
                key + '-' + (i + 1));
            item.setAttribute('aria-label', label);
            return item;
        });
        return el('div', 'loom-controls', el('span', '', lines[key]), ...group);
    }
    const diagnostic = el('span');
    diagnostic.setAttribute('role', 'status');
    const loop = tagged(button(t('Find', 'Achar'), () => {
        const info = binding(api.draft);
        const { axis, line, start = 0 } = info.free[0] || info.span;
        choose(axis === 'warp' ? line : start, axis === 'warp' ? start : line);
        grid.focus();
    }), 'find-span');
    const repair = tagged(button(t('Bind', 'Prender'), () => edit(rebind(api.draft)), '', null,
        t('Return to a plain weave, retaining the dyes', 'Voltar ao ponto tela sem mudar as cores')), 'bind');
    function update() {
        const d = api.draft;
        end.value = String(x);
        row.value = String(y);
        drawGrid(c, d, x, y);
        const over = raised(d, x, y);
        const face = over ? t('warp over', 'vertical por cima') : t('weft over', 'horizontal por cima');
        set(status, (x + 1) + ' × ' + (y + 1) + ' · ' + face);
        for (const [key, items] of Object.entries(buttons)) items.forEach((b, i) => {
            const j = ['weft', 'lifts'].includes(key) ? y : x;
            active(b, key === 'lifts' ? Boolean(parseInt(d.lifts[j], 16) & (1 << i)) : Number(d[key][j]) === i);
            b.style.setProperty('--dye', d.palette[i]);
        });
        const info = binding(d);
        const flag = !info.bound || info.longest > 4;
        set(diagnostic, info.bound ? t('Longest float · ', 'Maior salto · ') + info.longest :
            t('Loose threads · ', 'Fios soltos · ') + info.free.length);
        diagnostic.className = flag ? 'loom-alert' : '';
        repair.hidden = !flag;
        return info.bound;
    }
    const root = el('section', 'loom-box loom-grid-box',
        el('h2', '', t('Crossings', 'Cruzamentos')),
        grid, el('div', 'loom-pair', label(warp, end), label(pick, row)), status,
        line('warp'), line('weft'), line('groups'), line('lifts'),
        el('div', 'loom-diagnostic', diagnostic, loop, repair));
    return { root, update };
}

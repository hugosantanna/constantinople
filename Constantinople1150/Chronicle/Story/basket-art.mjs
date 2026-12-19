// Original pen drawings for the conversation art slot. All positions are
// local. Reopening a scene reads the committed state, not an animation time.
import { svg } from './dom.mjs';

const ink = '#0d2022', gold = '#e1b779', pale = '#faeac6', teal = '#6098a7', blue = '#24485b';
function put(parent, name, attrs) {
    const item = svg(name, attrs);
    parent.append(item);
    return item;
}
const stroke = (p, d, color = gold, width = 1.5, fill = 'none') =>
    put(p, 'path', { d, fill, stroke: color, 'stroke-width': width });
const ring = (p, cx, cy, r, fill, color = gold, width = 1.6) =>
    put(p, 'circle', { cx, cy, r, fill, stroke: color, 'stroke-width': width });
const label = (p, x, y, content, size, color = pale) => {
    const item = put(p, 'text', { x, y, fill: color, 'font-size': size, 'text-anchor': 'middle',
        'font-weight': 600, 'font-family': 'inherit' });
    item.textContent = content;
};
const motion = (p, type, from, to) => {
    if (!globalThis.matchMedia?.('(prefers-reduced-motion: reduce)').matches)
        put(p, 'animateTransform', { attributeName: 'transform', type, from, to, dur: '.22s', fill: 'freeze' });
};

function wicker(p, marked) {
    const g = put(p, 'g', { transform: 'translate(4 3)' });
    put(g, 'ellipse', { cx: 98, cy: 96, rx: 70, ry: 8, fill: '#071316' });
    stroke(g, 'M17 50 Q98 23 179 50 Q98 79 17 50Z', gold, 1.3, '#352a1f');
    for (let i = 0; i < 4; i++) {
        const a = 91 - i * 2;
        stroke(g, 'M41 53 C41 ' + (53 - a * .62) + ' 155 ' + (53 - a * .62) + ' 155 53',
            i % 2 ? gold : '#896242', i === 0 ? 7 : 2);
    }
    stroke(g, 'M17 49 Q98 74 179 49 L155 90 Q98 108 41 90 Z', gold, 1.7, '#735239');
    for (let i = -7; i <= 7; i++) {
        const u = i / 7;
        stroke(g, 'M' + (98 + u * 80) + ' ' + (61 - u * u * 12) +
            'L' + (98 + u * 57) + ' ' + (98 - u * u * 8), '#e7b67e', i % 2 ? 1.5 : 2.5);
    }
    for (let i = 0; i < 7; i++) {
        const y = 51 + 6 * i, x = 19 + 3.3 * i;
        const d = 'M' + x + ' ' + y + ' Q98 ' + (y + 25 - i * 1.4) + ' ' + (196 - x) + ' ' + y;
        stroke(g, d, '#60422c', 3.1);
        stroke(g, d, i % 2 ? '#d79f5c' : gold, 1.25);
    }
    stroke(g, 'M18 49Q98 76 178 49', gold, 3.4);
    stroke(g, 'M19 48Q98 75 177 48', pale, 1);
    stroke(g, 'M65 10 Q98 1 131 10 L128 21 Q98 14 68 21Z', teal, 1.6, blue);
    for (let i = 0; i < 6; i++) {
        const y = i === 5 ? 10 : 11 + (i - 2.5) ** 2 * .35;
        stroke(g, 'M' + (74 + i * 9) + ' ' + y + (i === 5 ? 'l4 7' : 'l2 3'), pale, 1.8);
    }
    if (marked) {
        stroke(g, 'M70 10Q59 9 63 18L70 19Q59 23 53 36M69 18Q71 10 75 15T69 18L67 39',
            '#ab4d31', 4);
        stroke(g, 'M70 10Q59 9 63 18L70 19Q59 23 53 36M69 18Q71 10 75 15T69 18L67 39',
            '#ffb079', 1.5);
    }
}

function grip(p, state) {
    const g = put(p, 'g', { transform: 'translate(104 49)' });
    stroke(g, 'M-72 28C-51 8 -41 43 -27 40L29 40C44 42 52 7 65 14Q76 19 63 34L47 48Q35 57 4 57L-37 57L-63 52',
        '#d9a471', 1.6, '#643c2f');
    stroke(g, 'M-30 48Q-7 43 19 49M35 47L51 34M-51 27L-40 41', '#e5b788', 1.1);
    const spin = state.seam * 90;
    const roll = put(g, 'g', { transform: 'rotate(' + spin + ')' });
    if (state.move === 'roll') motion(roll, 'rotate', spin - 90, spin);
    ring(roll, 0, 0, 33, blue, teal, 2);
    ring(roll, 0, 0, 24, '#352a20', gold, 1.3);
    for (let i = 0; i < 6; i++) {
        const a = Math.PI * i / 3;
        ring(roll, Math.cos(a) * 14.4, Math.sin(a) * 14.4, 6.6, '#9a7040', gold);
    }
    ring(roll, 0, 0, 7, '#bc8c58');
    stroke(roll, 'M-12 -29Q0 -47 12 -29', '#ffc377', 2, '#b95c37');
    stroke(roll, 'M-5 -31L-1 -39M2 -31L6 -37', pale, 1.4);
    if (!state.tucked) stroke(roll, 'M6 -30Q20 -36 30 -24L37 -26L36 -14L30 -17Q22 -25 14 -23',
        teal, 1.8, blue);
    else stroke(roll, 'M8 -29L17 -23L21 -26', pale, 1.7);
}

function board(p, state, t) {
    const { today, move } = state;
    stroke(p, 'M230 8V108', '#957953', 1.4);
    for (const now of [true, false]) {
        const x = now ? 115 : 345;
        const n = now ? today : 6 - today;
        label(p, x, 30, (now ? t('Today', 'Hoje') : t('Later', 'Depois')) + '  ·  ' + n, 23);
        stroke(p, 'M' + (x - 100) + ' 89h200', '#886948', 1.2);
        for (let i = 0; i < 6; i++) {
            const cx = x + (i - 2.5) * 32;
            if (i >= n) { ring(p, cx, 63, 11, '#192f32', '#6d7262', 1); continue; }
            const piece = put(p, 'g', {});
            const from = now && move === 'add' ? 345 + (6 - today - 2.5) * 32 :
                !now && move === 'back' ? 115 + (today - 2.5) * 32 : cx;
            if (i === n - 1 && from !== cx) motion(piece, 'translate', (from - cx) + ' 0', '0 0');
            ring(piece, cx, 66, 13, '#241f1b', '#392d22');
            ring(piece, cx, 63, 13, now ? gold : '#467a85', now ? pale : '#a5d4d8', 1.3);
            ring(piece, cx, 63, 8, 'none', now ? '#86613e' : '#a2c6cf', 1.2);
        }
    }
}

export function basketArt(line, lang = 'en') {
    const art = line?.art;
    if (!art || !line.node?.startsWith('basket.')) return null;
    const t = (en, pt) => lang === 'pt' ? pt : en;
    const p = svg('svg', { viewBox: '0 0 460 116', width: '100%', role: 'img',
        'stroke-linecap': 'round', 'stroke-linejoin': 'round', class: 'basket-plate' });
    Object.assign(p.style, { display: 'block', width: '100%', maxHeight: '19vh', margin: '.55em auto 0' });
    put(p, 'rect', { x: 1, y: 1, width: 458, height: 114, rx: 6, fill: ink, 'fill-opacity': .93,
        stroke: '#806b47', 'stroke-width': 1 });
    if (art.type === 'board') {
        board(p, art, t);
        p.setAttribute('aria-label', t('Today, ', 'Hoje, ') + art.today + t('. Later, ', '. Depois, ') + (6 - art.today));
        return p;
    }
    let title, subtitle;
    if (art.type === 'grip') {
        grip(p, art);
        title = t(['Seam on top', 'Seam on right', 'Seam below', 'Seam on left'],
            ['Costura no alto', 'Costura à direita', 'Costura embaixo', 'Costura à esquerda'])[art.seam];
        subtitle = art.tucked ? t('End tucked in', 'Ponta presa') : t('Loose end', 'Ponta solta');
    } else if (art === 'basket' || art === 'marked') {
        const marked = art === 'marked';
        wicker(p, marked);
        title = marked ? t('A bright knot', 'Um nó colorido') : t('Zoe’s new grip', 'A alça nova de Zoé');
        subtitle = marked ? t('Proof of the load', 'Prova da carga') : t('Five short, one long', 'Cinco curtos, um longo');
    } else return null;
    stroke(p, 'M204 19V97', '#736145', 1);
    label(p, 330, 52, title, 23);
    label(p, 330, 81, subtitle, 20, '#a7d6ca');
    p.setAttribute('aria-label', title + '. ' + subtitle);
    return p;
}

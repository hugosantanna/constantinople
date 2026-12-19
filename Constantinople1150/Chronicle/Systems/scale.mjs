// Visual only. The game supplies all counts, masses and localized alt text.
// A shared rotation carries both suspension points. Equal counter-rotations
// keep the cords plumb and each pan level while the beam settles.
function node(parent, tag, attributes, text) {
    const el = document.createElementNS('http://www.w3.org/2000/svg', tag);
    for (const [k, v] of Object.entries(attributes)) el.setAttribute(k, v);
    if (text !== undefined) el.textContent = text;
    if (parent) parent.append(el);
    return el;
}

const brass = 'var(--scale-brass, #c8a369)';
const bright = 'var(--scale-highlight, #f6dfa2)';
const patina = 'var(--scale-dark, #725235)';
const ink = 'var(--scale-ink, #102226)';
const clay = 'var(--scale-clay, #e78e6e)';
const glaze = 'var(--scale-glaze, #8dd5c3)';
const text = 'var(--scale-text, #f7edcf)';
const tilt = load => 12 * Math.tanh((load.right.grams - load.left.grams) / 810);
const path = (parent, d, fill, stroke = 'none', width = 1) =>
    node(parent, 'path', { d, fill, stroke, 'stroke-width': width, 'stroke-linejoin': 'round' });

function rotate(group, x, y, from, to) {
    const at = angle => [angle, x, y].join(' ');
    group.setAttribute('transform', 'rotate(' + at(to) + ')');
    if (from === to || globalThis.matchMedia?.('(prefers-reduced-motion: reduce)').matches) return;
    const values = [from, to + .09 * (to - from), to - .023 * (to - from), to];
    node(group, 'animateTransform', {
        attributeName: 'transform', type: 'rotate', dur: '.58s', values: values.map(at).join(';'),
        keyTimes: '0;.57;.83;1', calcMode: 'spline',
        keySplines: '.22 0 .4 1;.3 0 .65 1;.3 0 .65 1', fill: 'freeze',
    });
}

function tokens(parent, side) {
    const total = side.jugs + side.bowls + side.cups;
    let i = 0;
    function piece() {
        const x = (i++ - (total - 1) / 2) * Math.min(21, 100 / Math.max(1, total - 1));
        return node(parent, 'g', { transform: 'translate(' + x + ' 72)' });
    }
    for (let k = 0; k < side.jugs; k++) {
        const g = piece();
        path(g, 'M2 -20 Q13 -20 6 -9', 'none', clay, 2.5);
        path(g, 'M-4 -24 H4 L3 -16 C11 -10 7 -3 4 0 H-4 Q-12 -10 -3 -16Z', clay);
        path(g, 'M-7 -10 H7 M-6 -7 H6 M-4 -22 H4', 'none', ink, 1.5);
    }
    for (let k = 0; k < side.bowls; k++) {
        const g = piece();
        path(g, 'M-8 -10 H8 Q7 -3 3 -2 V0 H-3 V-2 Q-7 -3 -8 -10Z', glaze);
        path(g, 'M-7 -7 H7', 'none', ink, 1.4);
    }
    for (let k = 0; k < side.cups; k++) {
        const g = piece();
        path(g, 'M-5 -14 H5 L3 0 H-3Z', bright);
        path(g, 'M-5 -11 H5', 'none', patina, 2);
    }
}

export function scaleFigure(load, previousLoad = null) {
    const svg = node(null, 'svg', {
        viewBox: '0 0 400 195', width: '100%', class: 'market-scale',
        role: 'img', 'aria-label': load.alt, focusable: 'false',
    });
    node(svg, 'title', {}, load.alt);
    const to = tilt(load), from = previousLoad ? tilt(previousLoad) : 0;
    path(svg, 'M140 168 H260', 'none', patina);
    path(svg, 'M165 167 Q167 161 181 160 L190 152 L195 145 L197 38 H203 L205 145 L210 152 L219 160 Q233 161 235 167Z', patina, brass);
    path(svg, 'M200 47 V148 L192 158 H208 M165 166 H235 M190 151 H210 M194 56 H206', 'none', bright, 2);
    path(svg, 'M200 9 L204 16 L200 25 L196 16Z', load.balanced ? glaze : bright);
    const arm = node(svg, 'g', {});
    rotate(arm, 200, 42, from, to);
    path(arm, 'M61 42 L72 39 L191 37 L200 22 L209 37 L328 39 L339 42 L328 45 H72Z', brass, bright);
    for (let i = -10; i <= 10; i++) {
        const x = 200 + i * 11;
        path(arm, 'M' + x + ' 44 v-' + (i % 3 ? 2 : 5), 'none', patina);
    }
    for (const [x, side] of [[72, load.left], [328, load.right]]) {
        const suspension = node(arm, 'g', {});
        rotate(suspension, x, 42, -from, -to);
        const pan = node(suspension, 'g', { transform: 'translate(' + x + ' 42)' });
        path(pan, 'M-59 73 L0 4 L59 73 M0 4 V73', 'none', brass, 1.35);
        node(pan, 'circle', { cx: 0, cy: 0, r: 4, fill: ink, stroke: bright, 'stroke-width': 2 });
        tokens(pan, side);
        path(pan, 'M-60 73 H60 Q42 89 0 89 Q-42 89 -60 73Z', patina, brass, 1.5);
        path(pan, 'M-60 73 H60 M-39 80 Q0 90 39 80', 'none', bright, 2);
        node(svg, 'text', {
            x, y: 184, 'text-anchor': 'middle', 'font-size': 19, 'font-weight': 600,
            fill: load.balanced ? glaze : text,
        }, side.grams + ' g');
    }
    node(svg, 'circle', { cx: 200, cy: 42, r: 8, fill: patina, stroke: bright, 'stroke-width': 1.8 });
    node(svg, 'circle', { cx: 200, cy: 42, r: 3, fill: load.balanced ? glaze : bright });
    return svg;
}

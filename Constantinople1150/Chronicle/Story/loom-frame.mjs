import { THREADS as count, raised } from '../Engine/loom.mjs';
import { FIND_ROWS, fromLeft, liftFor } from '../Engine/loom-repair.mjs';

// Logical millimetres here describe an enlarged teaching model. Yarn pitch
// in an exported material comes from its draft, never from these screen units.
export const WIDTH = 760, HEIGHT = 558;
const left = 140, right = 620, pitch = 20;
const top = row => 205 + (count - row) * pitch;
const crossing = 151;
const blend = (a, b, t) => a * (1 - t) + b * t;
const ease = t => t * t * (3 - 2 * t);

function path(c, fill, ...points) {
    c.fillStyle = fill;
    c.beginPath();
    points.forEach(([x, y], i) => i ? c.lineTo(x, y) : c.moveTo(x, y));
    c.closePath();
    c.fill();
}

function colour(c, x0, y0, x1, y1, ramp) {
    const g = c.createLinearGradient(x0, y0, x1, y1);
    ramp.forEach((v, i) => g.addColorStop(i / (ramp.length - 1), v));
    return g;
}

function box(c, x, y, w, h, r, fill, edge = null, line = 1) {
    c.fillStyle = fill;
    c.beginPath();
    c.roundRect(x, y, w, h, r);
    c.fill();
    if (edge) {
        c.lineWidth = line;
        c.strokeStyle = edge;
        c.stroke();
    }
}

function wood(c, x, y, w, h, vertical = false) {
    c.save();
    c.translate(x, y);
    if (vertical) { c.rotate(Math.PI / 2); c.translate(0, -w); [w, h] = [h, w]; }
    const g = colour(c, 0, 0, 0, h, ['#ce9860', '#835131', '#805033', '#6b4227', '#462317', '#25150c']);
    box(c, 0, 0, w, h, 5, g, '#291b12', 2);
    c.clip();
    for (let i = 1; i < h * 1.4; i++) {
        const a = i * .71, k = i * 23.71;
        const b = w * ((Math.cos(k * .72) + 1) * .4 - .13);
        c.lineWidth = .4 + .67 * Math.abs(Math.cos(k));
        c.strokeStyle = i % 3 === 1 ? '#ffc78828' : '#1c100e38';
        c.beginPath();
        c.moveTo(b, a);
        c.bezierCurveTo(b + w * .2, a - Math.cos(k) * 4, b + w * .46, a + Math.sin(k) * 7, b + w * .69, a);
        c.stroke();
    }
    c.restore();
}

function spindle(c, x, y) {
    const g = c.createRadialGradient(x - 2, y - 3, 0, x, y, 10);
    g.addColorStop(0, '#dfaf66');
    g.addColorStop(.53, '#805632');
    g.addColorStop(1, '#281c13');
    c.fillStyle = g;
    c.beginPath(); c.arc(x, y, 10, 0, Math.PI * 2); c.fill();
    c.lineWidth = 1.5; c.strokeStyle = '#23190f'; c.stroke();
}

function frame(c) {
    const g = c.createRadialGradient(372, 178, 20, WIDTH / 2, HEIGHT / 2, 484);
    g.addColorStop(0, '#6b4c32');
    g.addColorStop(.62, '#352d23');
    g.addColorStop(1, '#0c191b');
    c.fillStyle = g;
    c.fillRect(0, 0, WIDTH, HEIGHT);
    c.fillStyle = '#f9dc9012';
    path(c, c.fillStyle, [0, 161], [229, 0], [458, 0], [0, 307]);
    path(c, '#f9dc900c', [0, 331], [517, 0], [662, 0], [0, 435]);
    for (const x of [34, 675]) {
        wood(c, x, 2, 51, HEIGHT - 4, true);
        for (const y of [29, 508]) box(c, x - 3, y - 9, 57, 44, 2, '#180f0a75');
    }
    wood(c, 13, 23, 734, 47);
    for (const x of [59, 700]) spindle(c, x, 45);
    for (let x = left; x < right; x += pitch) {
        box(c, x + 2, 21, 16, 50, 4, '#160c0880');
        box(c, x + 5, 22, 9, 46, 3, colour(c, x + 5, 0, x + 14, 0, ['#70543b','#d1b892','#98744c']));
    }
}

function comb(c, y) {
    c.save();
    c.translate(0, y);
    for (let x = left; x <= right; x += pitch) {
        box(c, x - 2.4, 14, 4.8, 19, 2, '#dab37f', '#765631');
    }
    wood(c, left - 19, -6, 518, 28);
    path(c, '#cba059', [371, 5], [380, -.5], [389, 5], [380, 11]);
    c.restore();
}

function shuttle(c, x, y, tint, direction) {
    c.save();
    c.translate(x, y);
    c.scale(direction, 1);
    const g = colour(c, 0, -17, 0, 18, ['#f3ca8c', '#b87436', '#d29452', '#794322', '#3a2416']);
    path(c, '#20140ebe', [-74, 4], [-43, -10], [40, -11], [79, 4], [52, 19], [-36, 19]);
    path(c, g, [-74, 0], [-45, -17], [40, -18], [79, 0], [48, 15], [-39, 15]);
    box(c, -43, -11, 86, 21, 9, '#322117', '#a56436');
    box(c, -35, -9, 66, 16, 5, tint);
    for (let i = -31; i < 31; i += 3) {
        box(c, i, -9, 1, 16, 0, i % 2 ? '#ffffff48' : '#1b110e54');
    }
    box(c, -56, -2, 6, 5, 2, '#211812');
    c.restore();
}

function warp(c, d, i, y, lift, raised) {
    const x = left + i * pitch + pitch * .5;
    const tint = d.palette[d.warp[i]];
    const r = (raised ? 4 + 2.2 * lift : 4 - 1.25 * lift);
    const shift = raised ? lift * .86 : -lift;
    c.save();
    c.translate(x + shift, 0);
    c.beginPath(); c.moveTo(-r * .62, 31); c.lineTo(-r, 131); c.lineTo(-6, y + 1);
    c.lineTo(6, y + 1); c.lineTo(r, 131); c.lineTo(r * .62, 31); c.closePath();
    c.fillStyle = tint; c.fill();
    c.clip();
    c.fillStyle = colour(c, -r, 0, r, 0, ['#18160b52', '#fffcd443', '#ffffff00', '#1a1a125f']);
    c.fillRect(-7, 20, 14, y);
    if (!raised && lift) { c.fillStyle = 'rgba(7,13,19,' + (.5 * lift) + ')'; c.fillRect(-7, 23, 14, y); }
    c.lineWidth = .79;
    c.strokeStyle = '#f7edcf38';
    c.beginPath();
    for (let k = 32 + i % 3; k < y; k += 7) { c.moveTo(-5, k + 4); c.lineTo(5, k); }
    c.stroke();
    c.restore();
}

function loose(c, d, state, x, y, flow, leftToRight) {
    const start = leftToRight ? left : right;
    const tint = d.palette[d.weft[state.row]];
    const tilt = (y - top(state.row)) * .22 * (1 - flow);
    c.beginPath();
    c.moveTo(start, top(state.row) + 2);
    c.quadraticCurveTo(start, y + tilt, blend(start, x, .4), y + 3);
    c.quadraticCurveTo(blend(start, x, .8), y + 4 - tilt, x, y);
    c.lineWidth = 6 + flow * 7;
    c.strokeStyle = '#291910'; c.stroke();
    c.lineWidth -= .8;
    c.strokeStyle = tint; c.stroke();
    c.lineWidth = 1.55;
    c.strokeStyle = '#f9ebba77'; c.stroke();
}

function simpleCloth(c, d) {
    for (let row = 0; row < count; row++) for (let x = 0; x < count; x++) {
        const dye = raised(d, x, row) ? d.warp[x] : d.weft[row];
        c.fillStyle = d.palette[dye];
        c.fillRect(left + x * pitch, top(row + 1), pitch - .5, pitch - .5);
    }
}

function cloth(c, d, y, cut) {
    c.save();
    c.beginPath(); c.rect(left, y, right - left, HEIGHT - y); c.clip();
    if (cut) c.drawImage(cut, left, top(count), right - left, count * pitch);
    else simpleCloth(c, d);
    c.fillStyle = colour(c, left, 0, right, 0, ['#130d0b33','#ffffff00','#fff8e31a','#ffffff00','#130d0b3c']);
    c.fillRect(left, y, right - left, HEIGHT - y);
    c.restore();
    for (let i = 0; i < 2; i++) {
        const x = i ? left : right;
        box(c, x - 1.1, y, 2.2, HEIGHT - y, 0, '#d8ba7ec2');
    }
}

function marks(c, state, d, highlight) {
    const locating = state.phase === 'locate';
    c.font = '600 17px YarnSans, sans-serif'; c.textAlign = 'center';
    for (const i of FIND_ROWS) {
        const y = top(i + 1);
        const current = locating ? i === highlight : i === state.row;
        if (!locating && !current && i >= state.row) continue;
        if (current) box(c, left - 3, y, right - left + 6, 20, 1, '#fbce5512', '#fce0a3', 2);
        box(c, 97, y + .5, 34, 19, 2, current ? '#ffe4a8' : '#172526', '#d3ab6c6b');
        c.fillStyle = current ? '#141e1c' : '#e9d4a4';
        c.fillText(String(i + 1), 114, y + 15.5);
        const first = parseInt(d.lifts[i], 16) & 1;
        for (let j = 0; j < 4; j++)
            box(c, right + 10 + j * 9, y + 3, 6, 14, 1, (j + first) % 2 ? '#f1d7a1' : '#172526', '#ffd78845');
    }
}

export function identify(x, y) {
    const row = count - 1 - Math.floor((y - top(count)) / pitch);
    return FIND_ROWS.includes(row) && x >= 94 && x <= 671 ? row : null;
}

export function dragAmount(s, x0, y0, x, y) {
    if (s.phase === 'pass' && Math.abs(y0 - crossing) < 65) {
        const start = fromLeft(s.row);
        if (start ? x0 < 190 : x0 > WIDTH - 190) return (x - x0) * (start ? 1 : -1) / 585;
    }
    if (s.phase === 'beat' && y0 >= 60 && y0 <= 176 && x0 >= 90 && x0 <= WIDTH - 90) {
        return (y - y0) / (top(s.row + 1) - 122);
    }
    return null;
}

// Rasterise fixed wood, grain and twists just once per board. Software
// canvas can otherwise spend hundreds of milliseconds clipping gradients
// on every pointer event. The moving thread stays between two sets of warps.
const cache = new WeakMap();
function plates(c, d) {
    const key = [c.canvas.width, c.canvas.height, d.warp, ...d.palette].join('-');
    let art = cache.get(c.canvas);
    if (art?.key === key) return art;
    const density = c.canvas.width / WIDTH;
    function plate(x, y, w, h, draw) {
        const image = document.createElement('canvas');
        image.width = Math.ceil(w * density);
        image.height = Math.ceil(h * density);
        const g = image.getContext('2d', { willReadFrequently: true });
        g.scale(image.width / w, image.height / h);
        g.translate(-x, -y);
        draw(g);
        return (dy = 0) => c.drawImage(image, x, y + dy, w, h);
    }
    const warpSets = new Map();
    function layer(odd, forward, high) {
        const id = Number(odd) + Number(forward) * 2 + Number(high) * 4;
        if (!warpSets.has(id)) warpSets.set(id, plate(138, 26, 484, 310, g => {
            for (let i = 0; i < count; i++) {
                const up = odd === (i % 2 === 0);
                if (up === forward) warp(g, d, i, 336, Number(high), forward);
            }
        }));
        return warpSets.get(id);
    }
    art = {
        key,
        frame: plate(0, 0, WIDTH, HEIGHT, frame),
        bar: plate(0, 491, WIDTH, 52, g => {
            wood(g, 11, 495, 738, 44);
            for (const i of [59, 700]) spindle(g, i, 515);
        }),
        comb: plate(110, 80, 540, 49, g => comb(g, 92)),
        threads(odd, forward, lift) {
            if (lift < 1) layer(odd, forward, false)();
            if (lift > 0) {
                c.globalAlpha = lift;
                layer(odd, forward, true)();
                c.globalAlpha = 1;
            }
        }
    };
    cache.set(c.canvas, art);
    return art;
}

// A beat finishes a horizontal pass. The shuttle remains on the far side
// until the next pick. Drawing a fresh state also reconstructs a saved shed.
export function drawFrame(c, s, d, cut, { action = '', t = 1, highlight = null } = {}) {
    const weight = ease(t);
    const beating = action === 'beat';
    const slipped = s.phase === 'locate';
    const finished = s.phase === 'finished';
    const active = !slipped && !finished;
    const leftToRight = fromLeft(s.row);
    let y = top(s.row);
    if (action === 'find') y = blend(top(count), y, weight);
    const lift = action === 'lift' ? weight : beating ? 1 - weight : ['pass', 'beat'].includes(s.phase) ? 1 : 0;
    const travel = action === 'pass' ? weight : s.phase === 'beat' ? 1 : 0;
    const push = beating ? weight : 0;
    const x = blend(86, WIDTH - 86, leftToRight ? travel : 1 - travel);
    const fillY = blend(crossing, y - pitch * .5, push);
    c.save();
    c.setTransform(c.canvas.width / WIDTH, 0, 0, c.canvas.height / HEIGHT, 0, 0);
    const art = plates(c, d);
    art.frame();
    const odd = liftFor(s.row) === '5';
    art.threads(odd, false, lift);
    if (active && (travel || beating)) loose(c, d, s, x, fillY, push, leftToRight);
    if (active) shuttle(c, x, crossing - 4 * Math.sin(travel * Math.PI), d.palette[d.weft[s.row]], leftToRight ? 1 : -1);
    art.threads(odd, true, lift);
    cloth(c, d, y, cut);
    art.comb(push * (y - pitch - 126));
    marks(c, s, d, highlight);
    art.bar();
    c.restore();
}

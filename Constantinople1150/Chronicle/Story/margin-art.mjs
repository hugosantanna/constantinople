// Original study drawings for the observation cards. Geometry follows the
// district models, with threads and die faces enlarged for a handheld screen.
import { svg } from './dom.mjs';

const ink = '#47362b', brown = '#7c462b', rust = '#a44f32', ochre = '#be8040';
const hide = '#d9a956', ivory = '#fae9bf', paper = '#efd79f', teal = '#315155';
const seam = '#9f6d38', none = 'none';
function mark(parent, tag, values) {
    const child = svg(tag, values);
    parent.append(child);
    return child;
}
const group = (p, transform) => mark(p, 'g', { transform });
const draw = (p, d, fill = none, stroke = ink, width = 1.6) =>
    mark(p, 'path', { d, fill, stroke, 'stroke-width': width });
const oval = (p, cx, cy, rx, ry, fill, stroke = ink, width = 1.4) =>
    mark(p, 'ellipse', { cx, cy, rx, ry, fill, stroke, 'stroke-width': width });
const box = (p, x, y, width, height, rx, fill, stroke = ink, w = 1.5) =>
    mark(p, 'rect', { x, y, width, height, rx, fill, stroke, 'stroke-width': w });
const rod = (p, x, y, x2, y2, stroke = ink, width = 1.4) =>
    draw(p, 'M' + x + ' ' + y + 'L' + x2 + ' ' + y2, none, stroke, width);
const repeat = (n, f) => { for (let i = 0; i < n; i++) f(i); };
const shadow = (p, x, y, rx, ry) =>
    oval(p, x, y, rx, ry, '#49342528', none);

function loaf(root) {
    shadow(root, 215, 222, 161, 39);
    const p = group(root, 'translate(204 151) rotate(-13) scale(1 .84)');
    draw(p, 'M-135 1C-132-88-74-116 0-119C67-120 136-65 137-3C143 84 88 133 1 134C-74 131-143 92-135 1Z', ochre, ink, 2.8);
    draw(p, 'M-135 3C-131-66-88-120-11-126C64-131 130-80 137-4C130 64 75 104 4 108C-70 114-128 76-135 3Z', hide, brown, 2.3);
    // Broken ridges along the outer baked crust.
    repeat(39, i => {
        const x = -114 + i * 6;
        const y = Math.sqrt(1 - (x / 134) ** 2);
        draw(p, 'M' + x + ' ' + (106 * y) + 'q-6 11 -16 ' + (18 * y), none, brown, i % 5 ? 1 : 1.8);
    });
    const scoring = 'M-115-12Q-78-5-52-9T-3-8Q-1-47-4-57T4-113Q15-67 8-48T10-11Q46-6 62-10T122-5Q76 4 48 0T10 3Q8 22 15 47T7 97Q-3 53 0 37T-3 2Q-38-5-63 0T-115-12Z';
    draw(p, scoring, paper, brown, 2);
    draw(p, 'M-104-11Q-73-8-46-5T3-6L4-94M5-5Q78-1 109-6M3-3Q9 46 8 76', none, brown, 1.2);
    repeat(94, i => {
        const a = i * 2.39996, r = 39 + (i * 7 % 67), x = r * Math.cos(a), y = r * Math.sin(a) - 9;
        if (Math.abs(x - 2) < 16 || Math.abs(y + 6) < 15) return;
        const q = group(p, 'translate(' + x + ' ' + y + ') rotate(' + (i * 53 % 180) + ')');
        if (i % 3) draw(q, 'M-4 1Q-1-3 4 0Q2 2-4 1Z', ivory, seam, .85);
        else oval(q, 0, 0, 1.3, 1.3, brown, none);
    });
    const grain = group(root, 'translate(340 232) rotate(24)');
    draw(grain, 'M0 24 Q-10-27 0-80', none, brown, 2);
    repeat(8, i => {
        const q = group(grain, 'translate(-4 ' + (-8 - i * 8) + ') scale(' + (i % 2 ? 1 : -1) + ' 1)');
        draw(q, 'M0 0Q24-7 17-24Q4-22 0 0M17-24L25-40', hide, brown, 1.2);
    });
}

function arch(canvas) {
    // A cutaway at the springing of the four arches. Use the footing
    // proportions in District/Tools/arcades.py, market_marker().
    const root = group(canvas, 'translate(16.8 12) scale(.92)');
    const floor = group(root, 'translate(210 157) matrix(.92 .46 -.92 .46 0 0)');
    box(floor, -116, -116, 232, 232, 1, '#eed394', seam, 2.4);
    box(floor, -108, -108, 216, 216, 0, none, seam, 1.6);
    for (let i = -4; i <= 4; ++i) {
        rod(floor, i * 22, -108, i * 22, 108, '#9a6e393d', 1.2);
        rod(floor, -108, i * 22, 108, i * 22, '#9a6e393d', 1.2);
    }
    draw(floor, 'M-111 -16H-16V-111H16V-16H111V16H16V111H-16V16H-111Z', '#fae9bf9e', seam, 1.1);
    for (const a of [0, 90, 180, 270]) {
        const arm = group(floor, 'rotate(' + a + ')');
        rod(arm, 29, 0, 102, 0, rust, 2.7);
        draw(arm, 'M94-6 106 0 94 6Z', rust, rust);
    }
    function pier(x, y) {
        const p = group(root, 'translate(' + x + ' ' + y + ')');
        const course = (h, bottom, top, light, dark) => {
            const k = h / 2;
            const strip = 'h0l' + h + ' ' + k + 'v' + (top - bottom) + 'l-' + h + ' -' + k + 'Z';
            draw(p, 'M-' + h + ' ' + bottom + strip, light);
            draw(p, 'M0 ' + (bottom + k) + 'l' + h + ' -' + k + 'v' + (top - bottom) + 'l-' + h + ' ' + k + 'Z', dark);
            draw(p, 'M-' + h + ' ' + top + 'l' + h + ' -' + k + ' ' + h + ' ' + k + ' -' + h + ' ' + k + 'Z', ivory);
        };
        course(39, 0, -6, hide, ochre);
        course(35, -6, -11, paper, brown);
        course(33, -11, -51, ivory, '#b78a55');
        for (let y = -40; y < -11; y += 12) {
            rod(p, -32, y, 0, y + 16, seam, 1);
            rod(p, 0, y + 16, 32, y, brown, 1);
        }
        course(37, -51, -58, hide, brown);
        course(40, -58, -65, paper, ochre);
    }
    for (const [u, v] of [[-65, -65], [-65, 65], [65, -65], [65, 65]]) {
        pier(210 + .92 * (u - v), 157 + .46 * (u + v));
    }
}

function scales(root) {
    shadow(root, 211, 255, 127, 15);
    draw(root, 'M155 251Q196 245 200 218L205 72H215L220 218Q225 245 265 251Z', hide, ink, 2.4);
    oval(root, 210, 252, 59, 7, ochre);
    oval(root, 210, 247, 49, 6, hide);
    box(root, 198, 85, 24, 7, 3, ochre);
    box(root, 198, 210, 24, 8, 3, ochre);
    draw(root, 'M70 61L194 54 210 30 226 54 350 61 350 69 70 69Z', hide, ink, 2.2);
    rod(root, 76, 66, 344, 66, brown);
    oval(root, 210, 62, 15, 15, ochre);
    oval(root, 210, 62, 8, 8, ivory);
    for (const x of [88, 332]) {
        const p = group(root, 'translate(' + x + ' 65)');
        oval(p, 0, 0, 8, 8, paper);
        box(p, -4, 5, 8, 14, 3, ochre);
        draw(p, 'M-61 109Q-47 166 0 165Q47 166 61 109Z', ochre, ink, 2.1);
        oval(p, 0, 111, 61, 15, hide, ink, 1.9);
        oval(p, 0, 111, 52, 11, '#b3753e', seam);
        rod(p, 0, 16, 0, 98, x === 88 ? rust : brown, 2.6);
        if (x === 88) draw(p, 'M0 62q9-6 8-17M0 66q-10-7-8-13M1 60l10-7', none, rust, 1.9);
        for (const sign of [-1, 1]) {
            rod(p, sign * 2, 16, sign * 50, 119, ink, 2.3);
            oval(p, sign * 50, 119, 3, 3, ivory);
        }
        draw(p, 'M-46 135 Q0 168 46 135', none, brown, 1.6);
    }
}

function dice(root) {
    // District/Tools/domestic.py, gaming(). Stack the extra counters on
    // point six. Show the same top faces as the portable evidence model.
    const board = group(root, 'translate(210 150)');
    box(board, -173, -123, 346, 246, 5, brown, ink, 2.3);
    box(board, -165, -115, 330, 230, 1, '#dab174', ink, 1.8);
    for (let y = -90; y <= 90; y += 21)
        draw(board, 'M-161 ' + y + 'q120-4 180-1t142-2', none, '#98663444', 1.1);
    const column = j => (j - 5.5) * 24 + (j < 6 ? -7 : 7);
    for (const side of [1, -1]) {
        const row = group(board, 'scale(1 ' + side + ')');
        repeat(12, j => {
            const x = column(j);
            draw(row, 'M' + (x - 9) + ' -109h18l-9 71Z', (j % 2 === 0) === (side > 0) ? teal : ivory, brown, 1);
        });
        repeat(26, j => rod(row, 12 * j - 150, -120, 12 * j - 150, -118, ivory, 2.3));
    }
    for (const r of [20, 15, 8]) oval(board, 0, 0, r, r, none, brown, 2);
    for (const [tone, points] of [
        [ivory, { 6: 7, 9: 1, 10: 2, 23: 2, 24: 2, 1: 1 }],
        [ink, { 8: 2, 11: 2, 12: 2, 13: 1, 14: 2, 15: 2, 18: 2, 20: 2 }]
    ]) {
        for (const [k, n] of Object.entries(points)) {
            const x = column(k <= 12 ? k - 1 : 24 - k), side = k <= 12 ? 1 : -1;
            repeat(n, i => {
                const y = (-103 + 14.8 * (i % 5)) * side - (i > 4 ? 3 : 0);
                oval(board, x, y, 8.9, 7.7, tone, ink, 1.3);
                oval(board, x, y, 4.1, 3.6, none, ochre, 1.1);
            });
        }
    }
    for (const [x, y, a, n] of [[-65, -3, -17, 2], [64, 13, -32, 6], [116, -17, 21, 5]]) {
        const die = group(board, 'translate(' + x + ' ' + y + ') rotate(' + a + ')');
        box(die, -16, -13, 32, 32, 4, hide, ink, 1.6);
        box(die, -16, -16, 32, 32, 4, ivory, ink, 1.6);
        for (const side of [-1, 1]) {
            oval(die, side * 8.5, side * -8.5, 2.4, 2.4, ink, none);
            if (n !== 2) oval(die, side * 8.5, side * 8.5, 2.4, 2.4, ink, none);
            if (n === 6) oval(die, side * 8.5, 0, 2.4, 2.4, ink, none);
        }
        if (n === 5) oval(die, 0, 0, 2.4, 2.4, ink, none);
    }
}

function loom(root) {
    shadow(root, 210, 244, 158, 14);
    const frame = group(root, 'translate(210 142)');
    for (const sign of [-1, 1]) {
        const p = group(frame, 'scale(' + sign + ' 1)');
        draw(p, 'M114 88 131 107H149L133 75Z', ochre);
        box(p, 107, -99, 18, 195, 2, ochre);
        box(p, 96, -106, 18, 200, 2, hide);
        box(p, 93, 73, 37, 11, 0, brown);
        draw(p, 'M108-57L141 5 132 14 103-39Z', hide);
        rod(p, 103, -80, 104, 69, seam);
    }
    // Four distinct treadles, with independent ties climbing to the heddles.
    repeat(4, i => {
        const x = (i - 1.5) * 25, tip = i % 2 ? 117 : 105;
        draw(frame, 'M' + (x - 5) + ' 17L' + (x * 1.32 - 9) + ' ' + tip + 'h17L' + (x + 5) + ' 17Z', ochre);
        rod(frame, x, 28, x * 1.32, tip - 8, ivory, 1.8);
        rod(frame, x * 1.13, 66, x, -37, brown, 2);
        oval(frame, x * 1.13, 66, 4, 3, ink);
    });
    repeat(50, i => {
        const x = (i - 24.5) * 3.6;
        rod(frame, x, -83, x * 1.19, 10, i % 5 === 0 ? teal : brown, 1);
    });
    for (const sign of [-1, 1]) {
        rod(frame, 72 * sign, -96, 80 * sign, -40, brown, 2);
        rod(frame, 66 * sign, -96, -42 * sign, -40, brown, 1.5);
    }
    box(frame, -128, -107, 256, 14, 2, hide);
    box(frame, -95, -44, 190, 10, 1, ochre);
    draw(frame, 'M-98-15 98-15 124 20 125 44H-125V20Z', teal);
    for (const y of [-8, 5, 32, 37]) rod(frame, -104, y, 104, y, hide, 2);
    repeat(13, i => {
        const p = group(frame, 'translate(' + (i - 6) * 16 + ' 17)');
        draw(p, 'M-7 0 0-6 7 0 0 6Z', hide, ivory, 1);
    });
    for (const sign of [-1, 1]) {
        const p = group(frame, 'scale(' + sign + ' 1)');
        box(p, 123, 7, 25, 43, 8, hide);
        oval(p, 145, 28, 13, 21, ochre);
        rod(p, 144, 18, 146, 38, brown, 2);
    }
}

function cords(root) {
    // Cropped detail of the raised pattern bar in weaving.py, FrameLoom1.
    const p = group(root, 'translate(14 18) rotate(-4 195 120)');
    for (const x of [35, 344]) {
        box(p, x, 37, 18, 194, 1, ochre);
        rod(p, x + 4, 46, x + 5, 214, brown);
    }
    for (const y of [33, 82]) {
        box(p, 22, y, 349, 14, 7, hide);
        rod(p, 33, y + 4, 356, y + 5, ivory);
    }
    repeat(35, i => {
        const x = 75 + i * 7;
        rod(p, x, 90, x + 10, 231, i % 6 === 0 ? teal : '#77593985', .95);
    });
    box(p, 56, 225, 288, 14, 1, teal);
    rod(p, 64, 229, 336, 229, hide, 1.8);
    repeat(13, i => {
        const x = 64 + i * 22, bottom = 200 - (i % 5) * 15;
        const thread = group(p, 'translate(' + x + ' 0)');
        draw(thread, 'M-3 80V40C-3 29 4 28 4 41V' + bottom, none, i % 5 ? brown : rust, 2.6);
        box(thread, -2, bottom - 13, 12, 27, 5, ivory, ink, 1.65);
        rod(thread, 1, bottom - 6, 1, bottom + 8, '#c19652', 1.45);
        rod(thread, -1, bottom - 8, 9, bottom - 8, seam);
        oval(thread, 4, bottom - 16, 3, 2.3, brown);
    });
}

const illustrations = {
    note_loaf: loaf, note_arch: arch, note_scales: scales,
    note_dice: dice, note_loom: loom, note_cords: cords
};

export function study(item, language, thumbnail = false) {
    const canvas = svg('svg', { viewBox: '0 0 420 300', fill: none, 'stroke-linecap': 'round',
        'stroke-linejoin': 'round', role: 'img', class: thumbnail ? 'thumbnail' : 'illustration' });
    if (thumbnail) canvas.setAttribute('aria-hidden', 'true');
    else canvas.setAttribute('aria-label', item.description[language]);
    illustrations[item.id](canvas);
    return canvas;
}

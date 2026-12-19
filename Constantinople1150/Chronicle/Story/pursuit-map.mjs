// A drawing of the navigation field. Empty streets, walls and the fan all
// come from the same local survey that the actor and player use for traces.
import { clamp } from '../Engine/ground.mjs';
import { clerkAt, visibility } from './quay-route.mjs';

const tau = Math.PI * 2;
const gold = '#f0c47d', ink = '#0b1a1d', sage = '#9ae3c7', risk = '#ff976a';

function plate(g) {
    const sheet = document.createElement('canvas');
    sheet.width = g.w;
    sheet.height = g.h;
    const ctx = sheet.getContext('2d');
    const field = ctx.createImageData(g.w, g.h);
    const wall = (i, j) => g.sample(i, j) === g.config.blocked;
    for (let j = 0, k = 0; j < g.h; j++) for (let i = 0; i < g.w; i++) {
        const solid = wall(i, j);
        const rim = solid && (!wall(i - 1, j) || !wall(i, j - 1) || !wall(i + 1, j) || !wall(i, j + 1));
        const shade = solid ? (i + j) % 11 === 0 ? 6 : 0 : clamp(g.sample(i, j) / 270, -6, 6);
        const grain = 3 * Math.sin((i + j ** 2) * (i - j + 5)) + shade;
        field.data[k++] = (rim ? 104 : solid ? 15 : 40) + grain;
        field.data[k++] = (rim ? 98 : solid ? 33 : 71) + grain;
        field.data[k++] = (rim ? 76 : solid ? 36 : 72) + grain;
        field.data[k++] = 255;
    }
    ctx.putImageData(field, 0, 0);
    return sheet;
}

function stroke(c, path, color, width, dash = []) {
    c.save();
    c.beginPath();
    path.forEach(([x, y], i) => i ? c.lineTo(x, y) : c.moveTo(x, y));
    c.lineWidth = width;
    c.strokeStyle = color;
    c.setLineDash(dash);
    c.stroke();
    c.restore();
}

function pin(c, [x, y], color, angle, size) {
    c.save();
    c.translate(x, y);
    c.rotate(angle);
    c.beginPath();
    c.moveTo(1.55 * size, 0);
    c.lineTo(-size, size);
    c.lineTo(-.57 * size, 0);
    c.lineTo(-size, -size);
    c.closePath();
    c.fillStyle = color;
    c.strokeStyle = ink;
    c.lineWidth = 2.3;
    c.fill();
    c.stroke();
    c.restore();
}

function paintFan(c, route, origin, point) {
    const { rules, ground } = route;
    // Cast both the peripheral contact disc and the forward cone against
    // blockers, including pillars near the well. Test pins use the full ray.
    const rays = [];
    for (let i = 0; i <= 240; i++) {
        const delta = tau * i / 240 - Math.PI;
        const r = Math.abs(delta) < rules.halfAngle ? rules.notice : rules.near;
        const a = origin.a + delta;
        const dx = r * Math.cos(a), dy = r * Math.sin(a);
        const t = ground.trace(origin, { x: origin.x + dx, y: origin.y + dy });
        rays.push(point({ x: origin.x + dx * t, y: origin.y + dy * t }));
    }
    c.beginPath();
    for (const [x, y] of rays) c.lineTo(x, y);
    c.closePath();
    c.fillStyle = '#e97a4a62';
    c.fill();
    c.strokeStyle = '#ff9e6dcd';
    c.lineWidth = 1.2;
    c.stroke();
}

export function drawMap(canvas, ground) {
    const bg = plate(ground);
    const c = canvas.getContext('2d', { alpha: false });
    let left, top, scale;
    const screen = p => [left + p.x * scale, top + p.y * scale];
    const position = (x, y) => ({ x: (x - left) / scale, y: (y - top) / scale });
    function render(route, state, probe, labels) {
        const box = canvas.getBoundingClientRect();
        const w = Math.round(box.width), h = Math.round(box.height);
        if (!w || !h) return;
        const dpr = Math.min(2, devicePixelRatio);
        if (canvas.width !== Math.round(w * dpr) || canvas.height !== Math.round(h * dpr)) {
            canvas.width = Math.round(w * dpr);
            canvas.height = Math.round(h * dpr);
        }
        const stops = [route.start, route.home, ...route.legs.map(l => l.to)];
        const range = k => [Math.min(...stops.map(p => p[k])), Math.max(...stops.map(p => p[k]))];
        const [x0, x1] = range('x'), [y0, y1] = range('y');
        scale = Math.min(w / (x1 - x0 + 17), h / (y1 - y0 + 17));
        left = (w - (x0 + x1) * scale) / 2;
        top = (h - (y0 + y1) * scale) / 2;
        c.setTransform(dpr, 0, 0, dpr, 0, 0);
        c.lineJoin = c.lineCap = 'round';
        c.fillStyle = '#0e2023';
        c.fillRect(0, 0, w, h);
        const [x, y] = screen(ground.config);
        const u = scale * ground.step;
        c.drawImage(bg, x - u / 2, y - u / 2, bg.width * u, bg.height * u);
        for (let i = left % (scale * 10); i < w; i += scale * 10)
            stroke(c, [[i, 0], [i, h]], '#efdeb311', 1);
        for (let j = top % (scale * 10); j < h; j += scale * 10)
            stroke(c, [[0, j], [w, j]], '#efdeb311', 1);
        const routeLine = [route.legs[0].from, ...route.legs.map(l => l.to)].map(screen);
        stroke(c, routeLine, '#102227b8', 5);
        stroke(c, routeLine, '#dbbe89ba', 1.6, [3, 6]);
        const { clerk, player } = state;
        stroke(c, [routeLine[0], ...route.legs.filter(l => l.end < clerk.travelled).map(l => screen(l.to)),
            screen(clerk)], gold, 2.2);
        c.textAlign = 'center';
        c.textBaseline = 'middle';
        c.font = '600 14px Source, sans-serif';
        for (const [p, caption, offset] of [[route.start, labels[0], -17], [route.legs.at(-1).to, labels[1], 18]]) {
            const [sx, sy] = screen(p);
            c.lineWidth = 4;
            c.strokeStyle = ink;
            c.strokeText(caption, sx, sy + offset);
            c.fillStyle = '#fff1cb';
            c.fillText(caption, sx, sy + offset);
        }
        route.looks.forEach((look, i) => {
            const [px, py] = screen(clerkAt(route, look.when));
            const dx = i === 1 ? -22 : 22;
            const dy = i === 0 ? -17 : -21;
            stroke(c, [[px, py], [px + dx, py + dy]], '#ffdd9e9e', 1.2);
            c.beginPath();
            c.arc(px + dx, py + dy, 10, 0, tau);
            c.fillStyle = ink;
            c.strokeStyle = gold;
            c.lineWidth = 1;
            c.fill();
            c.stroke();
            c.fillStyle = gold;
            c.fillText(i + 1, px + dx, py + dy);
        });
        paintFan(c, route, clerk, screen);
        const line = (p, info, strong) => {
            const tint = info.watched ? risk : info.visible ? sage : '#fff5df92';
            stroke(c, [screen(clerk), screen(p)], tint, strong ? 1.9 : 1.15, info.visible ? [] : [3, 4]);
            return tint;
        };
        line(player, state, true);
        if (probe) {
            const z = ground.height(probe.x, probe.y);
            const info = z === null ? null : visibility(route, clerk, { ...probe, z });
            const tint = info ? line(probe, info, false) : risk;
            const [px, py] = screen(probe);
            c.beginPath();
            c.arc(px, py, 7, 0, tau);
            c.strokeStyle = tint;
            c.lineWidth = 2;
            c.stroke();
            stroke(c, [[px - 11, py], [px + 11, py]], tint, 1.2);
            stroke(c, [[px, py - 11], [px, py + 11]], tint, 1.2);
        }
        pin(c, screen(clerk), gold, clerk.a, 9);
        pin(c, screen(player), state.watched ? risk : sage, player.a, 8);
        const bar = 5 * scale;
        const yBar = h - 16;
        stroke(c, [[17, yBar - 4], [17, yBar], [17 + bar, yBar], [17 + bar, yBar - 4]], gold, 1.4);
        c.fillStyle = '#f6eac8';
        c.font = '600 13px Source, sans-serif';
        c.fillText('5 m', 17 + bar / 2, yBar - 12);
    }
    return { render, position };
}

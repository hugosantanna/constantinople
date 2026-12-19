// Quiet overview of the same measured paths. Its cached background uses
// the walking grid for streets and the ear-height survey for the colour.
import { clamp } from '../Engine/ground.mjs';

const width = 1024, height = 620;
const disk = (ctx, p, r, color) => {
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.arc(p.x, p.y, r, 0, Math.PI * 2);
    ctx.fill();
};
const stroke = (ctx, points, color, thickness) => {
    ctx.lineWidth = thickness;
    ctx.strokeStyle = color;
    ctx.beginPath();
    for (const p of points) ctx.lineTo(p.x, p.y);
    ctx.stroke();
};
const gold = '#f0bc73', paper = '#fff1c9', blue = '#90f4df', ink = '#102226';

export function drawMap(canvas, world, path, site, radial) {
    const map = document.createElement('canvas');
    map.width = canvas.width = width;
    map.height = canvas.height = height;
    const ctx = map.getContext('2d', { alpha: false });
    const label = clamp(605 / (canvas.clientWidth || 600), 1, 2.1);
    const { ground, fields } = world;
    const field = fields?.[site.key];
    const points = [...path.points, site];
    function bounds(k) {
        const coords = points.map(p => p[k]);
        return [Math.min(...coords), Math.max(...coords)];
    }
    const [x0, x1] = bounds('x'), [y0, y1] = bounds('y');
    const scale = Math.min((width - 160) / (x1 - x0 + 1), (height - 136) / (y1 - y0 + 1));
    const ox = (x1+x0)/2 - width/(2*scale), oy = (y1+y0)/2 - height/(2*scale);
    const point = p => ({ x: (p.x - ox) * scale, y: (p.y - oy) * scale });
    const bg = ctx.createImageData(width, height);
    const groundX = ground.config.x, groundY = ground.config.y;
    const center = field ? (field.size - 1) / 2 : 0;
    for (let j = 0, n = 0; j < height; j++) {
        const y = j / scale + oy;
        const v = Math.round((y - groundY) / ground.step);
        const row = field ? center + Math.round((y - field.y) / field.pitch) : -1;
        for (let i = 0; i < width; i++, n += 4) {
            const x = i / scale + ox;
            const u = Math.round((x - groundX) / ground.step);
            const open = ground.sample(u, v) !== ground.config.blocked;
            const d = Math.sqrt((x - site.x) ** 2 + (y - site.y) ** 2);
            let amount = Math.max(0, 1 - d / site.radius);
            if (!radial && field && amount > 0) {
                const col = center + Math.round((x - field.x) / field.pitch);
                const k = 4 * (row * field.size + col);
                const extra = 4 * field.data[k+2] / 255;
                amount *= field.data[k] ? .19 + .81 * Math.exp(-1.12 * extra) : 0;
            }
            // Alternating quiet stripes distinguish the non-walkable mass
            // even under a strong source or in a single-colour screenshot.
            const stripe = open ? 0 : (i + j) % 16 < 2 ? 5 : 0;
            const glow = amount * amount * (open ? 1 : .28);
            bg.data[n] = (open ? 35 : 12) + stripe + 131 * glow;
            bg.data[n+1] = (open ? 66 : 29) + stripe + 58 * glow;
            bg.data[n+2] = (open ? 70 : 31) + stripe + 3 * glow;
            bg.data[n+3] = 255;
        }
    }
    ctx.putImageData(bg, 0, 0);
    ctx.lineJoin = ctx.lineCap = 'round';
    const trail = path.points.map(point);
    stroke(ctx, trail, '#102226dc', 9);
    stroke(ctx, trail, paper, 4);
    // A stop can coincide with the source or the listener. Keep the number
    // beside the line, clear of both, including on hand-held screens.
    const source = point(site);
    const labels = [];
    const gap = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
    const anchors = path.stops.map(point);
    path.stops.forEach((p, index) => {
        const q = point(p);
        let best = null, cost = Infinity;
        for (const r of [39, 54, 69]) for (let k = 0; k < 16; k++) {
            const angle = k * Math.PI / 8;
            const a = { x: q.x + Math.cos(angle) * r * label, y: q.y + Math.sin(angle) * r * label };
            if (Math.min(a.x, width - a.x, a.y, height - a.y) < 22 * label) continue;
            let score = (r - 39) * .24;
            for (let i = 1; i < trail.length; i++) {
                const b = trail[i - 1], dx = trail[i].x - b.x, dy = trail[i].y - b.y;
                const along = clamp(((a.x-b.x)*dx + (a.y-b.y)*dy) / Math.max(1, dx*dx+dy*dy), 0, 1);
                const d = gap(a, { x: b.x + along * dx, y: b.y + along * dy });
                score += Math.max(0, 28 - d / label) * 9;
            }
            for (const b of labels) score += Math.max(0, 41 - gap(a, b) / label) * 16;
            for (const b of anchors) score += Math.max(0, 39 - gap(a, b) / label) * 2;
            score += Math.max(0, 42 - gap(a, source) / label) * 12;
            if (a.y < 90 * label && a.x > width - 82 * label) score += 180;
            if (a.y > height - 90 * label && a.x < 85 + 5 * scale) score += 180;
            if (score < cost) { best = a; cost = score; }
        }
        const at = best ?? q;
        labels.push(at);
        stroke(ctx, [q, at], ink, 4 * label);
        stroke(ctx, [q, at], paper, 1.8 * label);
        disk(ctx, q, 5 * label, ink);
        disk(ctx, q, 3 * label, paper);
        disk(ctx, at, 17 * label, ink);
        disk(ctx, at, 14 * label, paper);
        ctx.fillStyle = ink;
        ctx.font = 'bold ' + 20 * label + 'px sans-serif';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText(index + 1, at.x, at.y + label);
    });
    disk(ctx, source, 14, ink);
    disk(ctx, source, 10, gold);
    for (const r of [20, 29]) {
        ctx.strokeStyle = gold;
        ctx.lineWidth = 3;
        ctx.beginPath();
        ctx.arc(source.x, source.y, r, -.84, .84);
        ctx.stroke();
        ctx.beginPath();
        ctx.arc(source.x, source.y, r, Math.PI - .84, Math.PI + .84);
        ctx.stroke();
    }
    ctx.font = 'bold ' + 21 * label + 'px sans-serif';
    ctx.fillStyle = paper;
    ctx.fillText('N', width - 45, 33);
    stroke(ctx, [{ x: width - 54, y: 76 }, { x: width - 45, y: 59 }, { x: width - 36, y: 76 }], paper, 3);
    const bar = scale < 20 ? 5 : 2;
    const rx = 38 + scale * bar;
    stroke(ctx, [{ x: 38, y: height - 49 }, { x: 38, y: height - 38 },
        { x: rx, y: height - 38 }, { x: rx, y: height - 49 }], paper, 3);
    ctx.fillText(bar + ' m', (rx + 38) * .5, height - 67);
    const view = canvas.getContext('2d', { alpha: false });
    return {
        seek(x, y) {
            const stop = labels.findIndex(p => gap(p, { x: x * width, y: y * height }) < 21 * label);
            if (stop >= 0) return path.stops[stop].at;
            return path.project({ x: ox + width * x / scale, y: oy + height * y / scale });
        },
        paint(sample) {
            view.drawImage(map, 0, 0);
            const q = point(sample.p), row = (radial ? sample.radial : sample.rows)[site.key];
            const move = (angle, radius) => ({ x: q.x + Math.cos(angle)*radius, y: q.y + Math.sin(angle)*radius });
            view.lineCap = 'round';
            view.beginPath();
            view.moveTo(q.x, q.y);
            view.arc(q.x, q.y, 55, sample.yaw - .43, sample.yaw + .43);
            view.fillStyle = '#91ffe480';
            view.fill();
            if (row.gain > .0001 && !row.closed && row.d > .65) {
                const direction = Math.atan2(row.y, row.x), radius = clamp(row.d * scale - 15, 29, 105);
                view.setLineDash([8, 9]);
                stroke(view, [q, move(direction, radius)], gold, 4);
                view.setLineDash([]);
                disk(view, move(direction, radius), 5, gold);
            }
            disk(view, q, 17, ink);
            disk(view, q, 12, blue);
            disk(view, q, 6, ink);
        }
    };
}

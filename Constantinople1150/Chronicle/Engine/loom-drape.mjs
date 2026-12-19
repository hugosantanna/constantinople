// Small position-based cloth model in metres. Rest constraints describe a
// flat rectangle. The pegs gather that width onto a shorter wooden rail.
// Tuning is for this study. Do not treat it as measured fabric data.
export const rail = Object.freeze({
    across: 36, down: 40, step: .009, wall: -.063,
    pegs: Object.freeze([0, 5, 12, 18, 23, 30, 36])
});
export const timestep = 1 / 90;
const { across, down, step, wall, pegs } = rail;
const stride = across + 1;
const size = stride * (down + 1);
const offset = (i, j) => (j * stride + i) * 3;
const clamp = (v, low, high) => Math.max(low, Math.min(high, v));
const fibres = {
    linen: { flex: .085, shear: .72, damping: 4.6, flutter: .83 },
    wool: { flex: .057, shear: .68, damping: 6.2, flutter: .66 },
    silk: { flex: .024, shear: .62, damping: 4.1, flutter: 1.08 }
};

// Bend the header into alternating arches without shortening a segment.
// Solving for this angle removes the large first-frame impulse that a flat
// sheet receives when its top is suddenly compressed between two pins.
function bow(width, ratio) {
    let low = 0, high = Math.PI * .47;
    for (let k = 0; k < 24; k++) {
        const mid = (low + high) * .5;
        let projected = 0;
        for (let i = 0; i < width; i++) projected += Math.cos(mid * Math.cos(Math.PI * (i + .5) / width));
        if (projected / width > ratio) low = mid;
        else high = mid;
    }
    return low;
}

function shape(p, ratio) {
    let x = -across * step * ratio * .5;
    for (let b = 0; b < pegs.length - 1; b++) {
        const from = pegs[b], span = pegs[b + 1] - from;
        const angle = bow(span, ratio);
        let z = 0;
        for (let k = 0; k <= span; k++) {
            const i = from + k;
            for (let j = 0; j <= down; j++) {
                const index = offset(i, j);
                const v = j / down;
                p[index] = x;
                p[index + 1] = -j * step - Math.sin(k * Math.PI / span) * .002 * (1 - v);
                p[index + 2] = z + .005 * v * Math.sin(i * .31 + v * 2);
            }
            if (k === span) continue;
            const theta = angle * Math.cos((k + .5) * Math.PI / span) * (b % 2 ? 1 : -1);
            z += step * Math.sin(theta);
            x += step * Math.cos(theta);
        }
    }
}

function network(fibre, locked) {
    const a = [], b = [], rest = [], gain = [];
    function join(i, j, u, v, strength, tether = false) {
        if (u < 0 || u > across || v > down) return;
        const one = offset(i, j), two = offset(u, v);
        const weight = 2 - locked[one / 3] - locked[two / 3];
        if (!weight) return;
        a.push(one);
        b.push(two);
        rest.push(step * Math.hypot(i - u, j - v) * (tether ? 1.012 : 1));
        gain.push(strength / weight);
    }
    const warpAndWeft = [];
    for (let j = 0; j <= down; j++) for (let i = 0; i <= across; i++) {
        if (i < across) warpAndWeft.push(a.length);
        join(i, j, i + 1, j, 1);
        if (j < down) warpAndWeft.push(a.length);
        join(i, j, i, j + 1, 1);
        join(i, j, i + 1, j + 1, fibre.shear);
        join(i, j, i - 1, j + 1, fibre.shear);
        join(i, j, i + 2, j, fibre.flex);
        join(i, j, i, j + 2, fibre.flex);
    }
    const local = a.length;
    // Limit the straight-line distance to either adjacent suspension point.
    // A tether resists extension only. It cannot push a fold open.
    for (let j = 2; j <= down; j++) for (let i = 0; i <= across; i++) {
        const bay = Math.max(1, pegs.findIndex(x => x >= i));
        join(i, j, pegs[bay - 1], 0, 1, true);
        join(i, j, pegs[bay], 0, 1, true);
    }
    return { a: new Uint16Array(a), b: new Uint16Array(b), rest: new Float32Array(rest),
        gain: new Float32Array(gain), local, warpAndWeft: new Uint16Array(warpAndWeft) };
}

function project(p, net, locked, reverse, tighten = false) {
    const { a, b, rest, gain, local } = net;
    const end = tighten ? net.warpAndWeft.length : a.length;
    for (let k = 0; k < end; k++) {
        const edge = tighten ? net.warpAndWeft[reverse ? end - 1 - k : k] : k < local && reverse ? local - 1 - k : k;
        const i = a[edge], j = b[edge];
        const x = p[j] - p[i], y = p[j + 1] - p[i + 1], z = p[j + 2] - p[i + 2];
        const length = Math.sqrt(x * x + y * y + z * z);
        if (length < 1e-10 || (edge >= local && length < rest[edge])) continue;
        const weight = gain[edge] * (1 - rest[edge] / length);
        if (!locked[i / 3]) {
            p[i] += weight * x;
            p[i + 1] += weight * y;
            p[i + 2] += weight * z;
        }
        if (!locked[j / 3]) {
            p[j] -= weight * x;
            p[j + 1] -= weight * y;
            p[j + 2] -= weight * z;
        }
    }
}

export class Drape {
    constructor(fibre = 'linen', gather = .23) {
        if (!Object.hasOwn(fibres, fibre) || !Number.isFinite(gather) || gather < 0 || gather > .38) {
            throw RangeError('Invalid cloth mounting');
        }
        this.fibre = fibres[fibre];
        this.gather = gather;
        this.locked = new Uint8Array(size);
        for (const i of pegs) this.locked[i] = 1;
        this.net = network(this.fibre, this.locked);
        this.positions = new Float32Array(size * 3);
        this.previous = new Float32Array(size * 3);
        this.reset();
    }

    reset() {
        shape(this.positions, 1 - this.gather);
        this.previous.set(this.positions);
        this.tick = 0;
        this.accumulator = 0;
        this.tug = null;
        this.speed = 0;
        return this;
    }

    // A brief pull at the lower border. Keep impacts bounded so repeated
    // input cannot build up an unbounded velocity or move a suspension peg.
    pull(side = 1) {
        if (![1, -1].includes(side)) throw RangeError('Pull from one side');
        this.tug = { side, tick: this.tick };
        this.speed = 1;
    }

    solve() {
        const { positions: p, previous: v, locked, fibre, tug } = this;
        const loss = Math.exp(-fibre.damping * timestep);
        const age = tug ? (this.tick - tug.tick) * timestep : Infinity;
        const pull = age < .15 ? Math.sin(age / .15 * Math.PI) * 10.2 * fibre.flutter : 0;
        for (let i = 0; i < p.length; i += 3) {
            if (locked[i / 3]) continue;
            const x = p[i], y = p[i + 1], z = p[i + 2];
            const dx = (x - v[i]) * loss, dy = (y - v[i + 1]) * loss, dz = (z - v[i + 2]) * loss;
            v[i] = x;
            v[i + 1] = y;
            v[i + 2] = z;
            p[i] = x + dx;
            p[i + 1] = y + dy - 9.81 * timestep * timestep;
            p[i + 2] = z + dz;
            if (pull) {
                const u = (i / 3) % stride / across, w = Math.floor(i / 3 / stride) / down;
                const force = pull * (tug.side === 1 ? u : 1 - u) ** 2 * w ** 2 * timestep * timestep;
                p[i] += .5 * tug.side * force;
                p[i + 1] += force * .24;
                p[i + 2] += force;
            }
        }
        for (let pass = 0; pass < 4; pass++) project(p, this.net, locked, Boolean(pass % 2));
        // Extend the correction all the way down the panel. Correcting
        // only the header creates an artificial line of high strain.
        for (let pass = 0; pass < 5; pass++) project(p, this.net, locked, Boolean(pass % 2), true);
        let speed = 0;
        for (let i = 0; i < p.length; i += 3) {
            if (locked[i / 3]) continue;
            if (p[i + 2] < wall) { p[i + 2] = wall; v[i + 2] = wall; }
            speed = Math.max(speed, Math.abs(p[i] - v[i]), Math.abs(p[i + 1] - v[i + 1]), Math.abs(p[i + 2] - v[i + 2]));
        }
        this.tick++;
        this.speed = speed / timestep;
        if (age > .15) this.tug = null;
    }

    settle(count = 96) {
        if (!Number.isInteger(count) || count < 0 || count > 480) throw RangeError('Invalid settling time');
        for (let i = 0; i < count; i++) this.solve();
        this.previous.set(this.positions);
        this.speed = 0;
        this.accumulator = 0;
        this.tug = null;
        return this;
    }

    // Fixed solver steps, independent of the refresh rate. A sleeping tab
    // cannot inject multiple seconds of stale motion into the next frame.
    advance(seconds) {
        if (!Number.isFinite(seconds) || seconds < 0) return 0;
        this.accumulator += clamp(seconds, 0, timestep * 8);
        let steps = 0;
        while (this.accumulator + 1e-10 >= timestep) {
            this.solve();
            this.accumulator -= timestep;
            steps++;
        }
        return steps;
    }
}

// Rest UVs keep the artist's physical yarn spacing as folds tighten. Centring
// the repeat keeps the middle of the swatch stable on retuning.
export function drapeMesh(period, smooth = false) {
    if (!Number.isFinite(period) || period <= 0) throw RangeError('Invalid textile repeat');
    const mult = smooth ? 2 : 1;
    const w = across * mult, h = down * mult;
    const uv = new Float32Array((w + 1) * (h + 1) * 2);
    const indices = new Uint16Array(w * h * 6);
    let k = 0;
    for (let j = 0; j <= h; j++) for (let i = 0; i <= w; i++) {
        const point = i + j * (w + 1);
        uv[point * 2] = .5 + step * (i / mult - across * .5) / period;
        uv[point * 2 + 1] = .5 - step * (j / mult - down * .5) / period;
        if (i === w || j === h) continue;
        indices.set([point, point + w + 1, point + 1, point + 1, point + w + 1, point + w + 2], k);
        k += 6;
    }
    const vertices = (w + 1) * (h + 1);
    return { uv, indices, w, h, positions: new Float32Array(vertices * 3),
        normals: new Float32Array(vertices * 3), tangents: new Float32Array(vertices * 4) };
}

// Catmull-Rom half steps smooth the silhouette while preserving every point
// from the constraint solver. Use the same vertices for an exported pose.
export function surface(p, out) {
    const width = across * 2 + 1, row = width * 3;
    const half = (a, b, c, d) => (9 * (b + c) - a - d) / 16;
    for (let j = 0; j <= down; j++) for (let i = 0; i <= across; i++) {
        const from = offset(i, j), to = (j * width + i) * 6;
        for (let k = 0; k < 3; k++) {
            const index = from + k;
            out[to + k] = p[index];
            if (i < across) out[to + k + 3] = half(
                p[i ? index - 3 : index], p[index], p[index + 3], p[i < across - 1 ? index + 6 : index + 3]);
        }
    }
    for (let j = 0; j < down; j++) for (let i = 0; i < row; i++) {
        const at = j * row * 2 + i;
        out[at + row] = half(out[j ? at - 2 * row : at], out[at], out[at + row * 2],
            out[j < down - 1 ? at + row * 4 : at + row * 2]);
    }
    return out;
}

// The surrounding weft gives the tangent. Cross it with the upward warp,
// accounting for the vertex rows running downward in object space.
export function pose(mesh, body) {
    const { positions: p, normals: n, tangents: t, w, h } = mesh;
    if (w === across) p.set(body.positions);
    else surface(body.positions, p);
    const row = (w + 1) * 3;
    for (let j = 0; j <= h; j++) for (let i = 0; i <= w; i++) {
        const point = j * (w + 1) + i, a = point * 3, b = point * 4;
        const left = i ? a - 3 : a, right = i < w ? a + 3 : a;
        const up = j ? a - row : a, down = j < h ? a + row : a;
        const x = p[right] - p[left], y = p[right + 1] - p[left + 1], z = p[right + 2] - p[left + 2];
        const vx = p[up] - p[down], vy = p[up + 1] - p[down + 1], vz = p[up + 2] - p[down + 2];
        const nx = y * vz - z * vy, ny = z * vx - x * vz, nz = x * vy - y * vx;
        const inv = 1 / Math.max(1e-10, Math.sqrt(nx * nx + ny * ny + nz * nz));
        const scale = 1 / Math.max(1e-10, Math.sqrt(x * x + y * y + z * z));
        n[a] = nx * inv;
        n[a + 1] = ny * inv;
        n[a + 2] = nz * inv;
        t[b] = x * scale;
        t[b + 1] = y * scale;
        t[b + 2] = z * scale;
        t[b + 3] = 1;
    }
    return mesh;
}

// Actual warp and weft stretches before subdivision. Ignore shear, which
// permits a panel to bias under load without lengthening individual yarns.
export function strain(p, values = new Float32Array(size)) {
    let low = 0, high = 0;
    values.fill(0);
    function segment(i, j) {
        const ratio = Math.hypot(p[i] - p[j], p[i + 1] - p[j + 1], p[i + 2] - p[j + 2]) / step - 1;
        low = Math.min(ratio, low);
        high = Math.max(ratio, high);
        if (Math.abs(values[i / 3]) < Math.abs(ratio)) values[i / 3] = ratio;
        if (Math.abs(values[j / 3]) < Math.abs(ratio)) values[j / 3] = ratio;
    }
    for (let j = 0; j <= down; j++) for (let i = 0; i <= across; i++) {
        const a = offset(i, j);
        if (i < across) segment(a, a + 3);
        if (j < down) segment(a, a + stride * 3);
    }
    return { low, high, values };
}

// Periodic, compact yarn model. A repeat contains 24 x 24 crossings.
// z, radii and offsets are measured in thread spacings. This is a visual
// model of crimp and twist, not a finite-element cloth simulation.
import { readDraft, raised, THREADS as n } from './loom.mjs';

const TAU = 2 * Math.PI;
const wrap = i => (i + n) % n;
const clamp = x => Math.min(1, Math.max(0, x));
const byte = x => Math.round(clamp(x) * 255);
const fibres = {
    linen: { coarse: .75, rough: .63, spin: 32, width: .459, depth: .221, fuzz: .8 },
    silk: { coarse: .23, rough: .35, spin: 30, width: .456, depth: .198, fuzz: .25 },
    wool: { coarse: 1, rough: .84, spin: 39, width: .475, depth: .223, fuzz: 1 }
};
const decode = Float64Array.from({ length: 256 }, (_, i) => {
    const x = i / 255;
    return x <= .04045 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4;
});
const encode = Uint8Array.from({ length: 4097 }, (_, i) => {
    const x = i / 4096;
    return byte(x <= .0031308 ? 12.92 * x : 1.055 * x ** (1 / 2.4) - .055);
});
const srgb = x => encode[Math.round(4096 * clamp(x))];

function yarns(d, size, warp) {
    const f = fibres[d.fibre];
    const strands = [];
    for (let line = 0; line < n; line++) {
        const id = line + (warp ? n : 0);
        const seed = (d.seed * .01237 + id * 35.347) % TAU;
        const slub = seed * 1.7;
        const sign = warp ? 1 : -1;
        const colours = warp ? d.warp : d.weft;
        const crossings = Array.from({ length: n }, (_, j) =>
            (warp ? raised(d, line, n - 1 - j) : !raised(d, j, n - 1 - line)) ? f.depth : -f.depth);
        const values = new Float32Array(size * 4);
        for (let i = 0; i < size; i++) {
            const t = (i + .5) / size;
            const p = t * n - .5;
            const before = Math.floor(p);
            const mu = (1 - Math.cos((p - before) * Math.PI)) * .5;
            const z = (1 - mu) * crossings[wrap(before)] + mu * crossings[wrap(before + 1)];
            const wave = TAU * t;
            const k = i * 4;
            const uneven = Math.sin(wave * 4 + slub) * .50 + Math.cos(wave * 13 + seed) * .22 +
                Math.cos(wave * 21 - seed) * .13 + Math.sin(wave * 2 - slub) * .15;
            values[k] = z + .011 * f.coarse * uneven;
            values[k + 1] = (.8 + f.coarse) * (.015 * Math.cos(wave * 3 + seed) + .014 * Math.sin(wave * 7 - slub));
            values[k + 2] = f.width + .034 * f.coarse * uneven;
            values[k + 3] = seed + sign * (wave * (f.spin + id % 9) + 1.35 * uneven);
        }
        strands.push({ values, dye: Number(colours[warp ? line : n - 1 - line]), seed });
    }
    return strands;
}

// One nearest strand and, near an edge, its neighbour. Adjacent threads can
// overlap. The higher surface wins, including a warp floating over two picks.
function strand(best, thread, k, dist, f, face) {
    const a = thread.values;
    const across = (dist - a[k + 1]) / a[k + 2];
    if (Math.abs(across) >= 1) return;
    const curve = (1 - across * across) ** .68;
    const phase = a[k + 3];
    const turn = Math.cos(phase + Math.asin(across) * 5.7);
    const filament = Math.sin(across * 54 + phase * 7 + thread.seed);
    const hair = Math.sin(across * 85 + phase * 13 + 1.7 * turn);
    const ridge = turn * .74 + filament * .17 + hair * .09;
    const z = a[k] + f.depth * 1.05 * curve + (.012 + .022 * f.fuzz) * ridge;
    if (z < best.z) {
        if (z > best.nextZ) {
            best.nextZ = z;
            best.nextDye = thread.dye;
        }
        return;
    }
    best.edge = (1 - Math.abs(across)) * a[k + 2];
    best.nextZ = best.z;
    best.nextDye = best.dye;
    best.z = z;
    best.dye = thread.dye;
    best.face = face;
    best.detail = .918 + f.fuzz * (.023 * ridge + .049 * hair) + .019 * Math.sin(thread.seed);
    best.rough = f.rough - .042 * ridge + .041 * hair * f.fuzz;
}

export function loomGeometry(input, size = 384) {
    if (!Number.isInteger(size) || size < 96 || size > 2048) throw RangeError('Invalid map size');
    const d = readDraft(input);
    const f = fibres[d.fibre];
    const warp = yarns(d, size, true), weft = yarns(d, size, false);
    const pixels = size * size;
    const height = new Float32Array(pixels);
    const dye = new Uint8Array(pixels * 3);
    const detail = new Uint8Array(pixels);
    const orm = new Uint8Array(pixels * 3);
    const grain = new Uint8Array(pixels);
    const best = { z: -1, dye: 0, detail: 0, rough: 0, face: 0, edge: 0, nextDye: 0, nextZ: -1 };
    for (let y = 0; y < size; y++) {
        const v = (y + .5) / size * n;
        const row = Math.floor(v);
        const dv = v - row - .5;
        const along = weft[row];
        for (let x = 0; x < size; x++) {
            const u = (x + .5) / size * n;
            const col = Math.floor(u);
            const du = u - col - .5;
            best.z = best.nextZ = -1;
            strand(best, warp[col], 4 * y, du, f, 255);
            strand(best, along, 4 * x, dv, f, 0);
            if (Math.abs(du) > .41) {
                const step = Math.sign(du);
                strand(best, warp[wrap(col + step)], 4 * y, du - step, f, 255);
            }
            if (Math.abs(dv) > .41) {
                const step = Math.sign(dv);
                strand(best, weft[wrap(row + step)], 4 * x, dv - step, f, 0);
            }
            const p = y * size + x;
            // Deep gaps are represented by a dyed underside. Every channel
            // is assigned explicitly to avoid leaking a previous pixel.
            const gap = best.z < -.24;
            const front = gap ? along.dye : best.dye;
            const back = best.nextZ < -.24 ? along.dye : best.nextDye;
            const lower = Math.max(-.18, best.nextZ);
            // Approximate partial coverage over the last half-texel.
            // Round only the front weight, so two weights always sum to 255.
            const overlap = Math.min(best.edge, (best.z - lower) * .75) * size / n;
            const cover = gap ? 0 : clamp(.5 + overlap);
            height[p] = best.z * cover + lower * (1 - cover);
            if (front !== 3) dye[p * 3 + front] = byte(cover);
            if (back !== 3) dye[p * 3 + back] += 255 - byte(cover);
            detail[p] = gap ? 192 : byte(best.detail);
            orm[p * 3 + 1] = gap ? 255 : byte(best.rough);
            grain[p] = gap ? 0 : best.face;
        }
    }

    const normal = new Uint8Array(pixels * 3);
    const relief = new Uint8Array(pixels);
    const strength = d.relief * .01;
    const scale = .5 * strength * size / n;
    const radius = Math.max(1, Math.round(size / n * .28));
    for (let y = 0; y < size; y++) {
        const top = ((y + size - 1) % size) * size;
        const bot = ((y + 1) % size) * size;
        const horizon0 = ((y + size - radius) % size) * size;
        const horizon1 = ((y + radius) % size) * size;
        const row = y * size;
        for (let x = 0; x < size; x++) {
            const p = row + x;
            const dx = (height[row + (x + size - 1) % size] - height[row + (x + 1) % size]) * scale;
            // Rows run downward in the image. +Y in the tangent map points up.
            const dy = (height[bot + x] - height[top + x]) * scale;
            const inv = 1 / Math.sqrt(1 + dx * dx + dy * dy);
            const i = p * 3;
            normal[i] = byte(.5 * (1 + inv * dx));
            normal[i + 1] = byte(.5 * (1 + inv * dy));
            normal[i + 2] = byte(.5 * (1 + inv));
            const z = height[p];
            const rim = Math.max(0, height[horizon0 + x] - z) + Math.max(0, height[horizon1 + x] - z) +
                Math.max(0, height[row + (x + radius) % size] - z) + Math.max(0, height[row + (x + size - radius) % size] - z);
            orm[i] = byte(Math.max(.24, 1 - rim * .98 * strength));
            relief[p] = byte((z + .20) / .70);
        }
    }
    return { size, normal, orm, dye, detail, relief, grain };
}

export function tint({ size, dye, detail }, palette) {
    if (!Array.isArray(palette) || palette.length !== 4 || !Array.from(palette).every(
        s => typeof s === 'string' && /^#[0-9a-f]{6}$/i.test(s))) throw TypeError('Expected four dyes');
    const colors = palette.map(hex => [1, 3, 5].map(i => decode[parseInt(hex.slice(i, i + 2), 16)]));
    const rgb = new Uint8Array(size * size * 3);
    for (let i = 0, p = 0; i < rgb.length; i += 3, p++) {
        const d = detail[p] / (255 * 255);
        const a = dye[i], b = dye[i + 1], c = dye[i + 2], e = 255 - a - b - c;
        for (let k = 0; k < 3; k++) {
            rgb[i + k] = srgb(d * (a * colors[0][k] + b * colors[1][k] + c * colors[2][k] + e * colors[3][k]));
        }
    }
    return rgb;
}

export function weave(input, size) {
    const d = readDraft(input);
    const g = loomGeometry(d, size);
    return { ...g, base: tint(g, d.palette) };
}

// Lightweight, deterministic inspection light. Only this view contains light.
// Keep colour independent of directional shading and ambient occlusion.
export function illuminate(maps, angle = 134) {
    const { size, normal, base, orm, grain } = maps;
    const rgb = new Uint8Array(size * size * 3);
    const a = angle * Math.PI / 180, x = Math.cos(a) * .78, y = Math.sin(a) * .78;
    const z = Math.sqrt(1 - x * x - y * y);
    const h = 1 / Math.sqrt(2 + 2 * z);
    for (let i = 0, p = 0; i < rgb.length; i += 3, p++) {
        const nx = normal[i] / 127.5 - 1, ny = normal[i + 1] / 127.5 - 1;
        const nz = normal[i + 2] / 127.5 - 1;
        const dot = x * nx + y * ny + z * nz;
        const rough = orm[i + 1] / 255;
        const diffuse = (.28 + .99 * clamp(dot)) * orm[i] / 255;
        const across = grain[p] ? x : y;
        const specular = (.027 + .22 * (1 - rough) ** 2) * (.6 + across * across) *
            clamp((dot + nz) * h) ** (4 + 38 * (1 - rough)) * orm[i] / 255;
        rgb[i] = srgb(decode[base[i]] * diffuse + specular);
        rgb[i + 1] = srgb(decode[base[i + 1]] * diffuse + specular);
        rgb[i + 2] = srgb(decode[base[i + 2]] * diffuse + specular * .95);
    }
    return rgb;
}

// Original loop anchors in district metres. The same positions index the
// small optional fields from Tools/street_sound.py. No rendering imports.
import { clamp, distance } from './ground.mjs';

export const streetSites = Object.freeze([
    ['LoopBreeze', 0, 0, 0, .34],
    ['LoopEvening', 0, 0, 0, .56],
    ['LoopOven', -140.15, 136.08, 11, .59],
    ['LoopVoices0', -216.9, 141.9, 32, .36],
    ['LoopVoices1', -131.5, 117.3, 28, .38],
    ['LoopSpout', -173.9, 155.6, 13, .46],
    ['LoopCourt', -75.595, 0, 27, .46]
].map(([key, x, y, radius, strength]) => Object.freeze({ key, x, y, radius, strength })));
const sources = streetSites.filter(s => s.radius);
const near = (start, end, d) => {
    const t = clamp((d - start) / (end - start), 0, 1);
    return t * t * (3 - 2 * t);
};
const fraction = n => Number.isFinite(n) ? clamp(n, 0, 1) : 0;

function valid(config) {
    if (config?.version !== 1 || !/^ears-[a-f0-9]{24}\.bin$/.test(config.path) ||
        !Number.isFinite(config.pitch) || config.pitch < .08 || config.pitch > .4 ||
        !Array.isArray(config.sites) || config.sites.length !== sources.length) return false;
    const g = config.cover;
    if (!g || ![g.pitch, g.x, g.y].every(Number.isFinite) || g.pitch < .12 || g.pitch > 4 ||
        ![g.width, g.height].every(n => Number.isInteger(n) && n > 1 && n <= 2048)) return false;
    return sources.every(({ key, x, y, radius }, i) => {
        const row = config.sites[i];
        return row?.key === key && row.x === x && row.y === y && row.radius === radius &&
            row.size === 2 * Math.ceil(radius / config.pitch) + 5;
    });
}

export function decodeStreet(config, buffer) {
    if (!valid(config) || !(buffer instanceof ArrayBuffer) ||
        config.sites.reduce((n, row) => n + row.size ** 2 * 4, 0) +
        config.cover.width * config.cover.height !== buffer.byteLength)
        throw Error('Unexpected street sound survey');
    const fields = {};
    let offset = 0;
    for (const row of config.sites) {
        const length = row.size ** 2 * 4;
        fields[row.key] = {
            key: row.key, x: row.x, y: row.y, size: row.size, pitch: config.pitch,
            data: new Uint8Array(buffer, offset, length)
        };
        offset += length;
    }
    fields.cover = { ...config.cover, data: new Uint8Array(buffer, offset) };
    return fields;
}

export async function loadStreet(config, request = fetch) {
    if (!config) return null;
    if (!valid(config)) throw Error('Unexpected street sound survey');
    const response = await request('/assets/district/' + config.path);
    if (!response.ok) throw Error('No street sound survey');
    return decodeStreet(config, await response.arrayBuffer());
}

// The high two bits carry the two open edges to the east and south. Do
// not blend across a wall even when a listener is less than one cell away.
export function hear(field, listener) {
    const { x, y, size, pitch, data } = field;
    const center = (size - 1) / 2;
    const a = (listener.x - x) / pitch + center, b = (listener.y - y) / pitch + center;
    if (!(a >= 0 && b >= 0 && a < size - 1 && b < size - 1)) return null;
    const i = Math.floor(a), j = Math.floor(b);
    const u = a - i, v = b - j, stride = size * 4, top = j * stride + i * 4;
    const at = top + (u >= .5 ? 4 : 0) + (v >= .5 ? stride : 0);
    if (!data[at]) return { x: 0, y: 0, extra: 16, room: 1, closed: true };
    const across = data[top+3] & 64, down = data[top+3] & 128;
    const below = data[top+stride+3] & 64, right = data[top+7] & 128;
    let sum = 0, east = 0, south = 0, shade = 0, enclosure = 0;
    for (let k = 0; k < 4; k++) {
        const row = k > 1, col = !!(k & 1);
        const n = top + (row ? stride : 0) + (col ? 4 : 0);
        if (!data[n]) continue;
        const moveX = col !== (u >= .5), moveY = row !== (v >= .5);
        if (moveX && !(row ? below : across)) continue;
        if (moveY && !(col ? right : down)) continue;
        if (moveX && moveY && !(across && down && below && right)) continue;
        const w = (row ? v : 1 - v) * (col ? u : 1 - u);
        east += (data[n] - 128) * w;
        south += (data[n+1] - 128) * w;
        shade += data[n+2] * w;
        enclosure += (data[n+3] & 63) * w;
        sum += w;
    }
    return { x: east / (127 * sum), y: south / (127 * sum),
        extra: 16 * (shade / (255 * sum)) ** 2, room: enclosure / (63 * sum), closed: false };
}

const door = { x: -141.62053, y: 128.71955 }, counter = { x: -139.69, y: 132.97 };

function shelterAt(g, p) {
    const u = (p.x - g.x) / g.pitch - .5, v = (p.y - g.y) / g.pitch - .5;
    const i = Math.floor(u), j = Math.floor(v);
    if (!(i >= 0 && j >= 0 && i < g.width - 1 && j < g.height - 1)) return 0;
    const x = u - i, y = v - j, k = j * g.width + i;
    const a = g.data[k] * (1 - x) + g.data[k + 1] * x;
    const b = g.data[k + g.width] * (1 - x) + g.data[k + g.width + 1] * x;
    return ((1 - y) * a + y * b) / 255;
}

// An earlier pack has no field. Use the baked Bread.Door orientation to
// let the ambience through smoothly as the listener passes its threshold.
function threshold(p) {
    const depth = .288 * (p.x - door.x) + .958 * (p.y - door.y);
    return near(-.55, 2.35, depth) * (1 - near(2.9, 6.5, distance(p, counter)));
}

function fallback(site, p, d, room) {
    const bend = site.key === 'LoopVoices1' ? room :
        site.key === 'LoopOven' ? near(7.4, 9.8, d) * (1 - room) : 0;
    const doorDistance = Math.max(.8, distance(p, door));
    return {
        x: (site.x - p.x) / Math.max(.01, d) * (1 - bend) + bend * (door.x - p.x) / doorDistance,
        y: (site.y - p.y) / Math.max(.01, d) * (1 - bend) + bend * (door.y - p.y) / doorDistance,
        extra: .55 * bend * bend, room: room * .38
    };
}

// Fold the local bearing toward the opening. A longer detour removes more
// treble than bass. This is a game mix, not a wall-material measurement.
export function streetMix(fields, p, yaw, { night = false, paused = false, shelter = 0, eave = 0,
    radial = false } = {}) {
    const fallbackRoom = threshold(p), cos = Math.cos(yaw), sin = Math.sin(yaw);
    const rows = {};
    let walls = 0, weights = 0;
    for (const site of sources) {
        const d = distance(p, site), range = Math.max(0, 1 - d / site.radius);
        if (range <= 0) {
            rows[site.key] = { d, pan: 0, shadow: 0, extra: 0, range: 0 };
            continue;
        }
        const field = fields?.[site.key];
        const path = !radial && field && hear(field, p);
        const ray = radial ? { x: (site.x - p.x) / Math.max(.01, d), y: (site.y - p.y) / Math.max(.01, d),
            room: 0, extra: 0 } : path || fallback(site, p, d, fallbackRoom);
        const weight = near(0, .17, range);
        walls += ray.room * weight;
        weights += weight;
        const extra = radial ? 0 : ray.extra;
        const shadow = 1 - Math.exp(-1.12 * Math.sqrt(extra));
        const broad = site.key.includes('Voices') ? 2.9 : site.key === 'LoopCourt' ? 3.5 : 1.15;
        const scale = radial ? 1 : near(0, broad, d);
        const side = ray.y * cos - ray.x * sin;
        rows[site.key] = { d, x: ray.x, y: ray.y, extra, shadow, room: ray.room,
            pan: clamp(.77 * side * scale, -.77, .77), closed: !!ray.closed,
            range: Math.max(0, 1 - (d + extra * .27) / site.radius) };
    }
    // The radiating ambience is quieter in a room. A portico without
    // nearby walls can still gather a little shelter from the weather map.
    const covered = .36 * fraction(shelter) * (1 - .52 * fraction(eave));
    const base = fields?.cover ? shelterAt(fields.cover, p) : fallbackRoom;
    const local = fields ? near(.038, .413, walls / Math.max(.0001, weights)) : base;
    const room = radial ? Number(distance(p, counter) < 3.6) :
        Math.max(covered, base + (local - base) * .36 * Math.min(1, weights));
    for (const { key, strength, radius } of streetSites) {
        const row = rows[key] ??= { pan: 0, d: 0, shadow: 0, extra: 0, range: radius ? 0 : 1 };
        const hour = key === 'LoopEvening' ? Number(night) : night && key.includes('Voices') ? .07 : 1;
        const inside = key === 'LoopOven' ? 0 : room;
        const shade = radial ? 0 : Math.max(row.shadow, inside * (radius ? .38 : .61));
        const loss = radial ? 1 - .76 * inside :
            (1 - .81 * row.shadow) * (1 - inside * (radius ? .46 : .73));
        row.gain = strength * row.range ** 1.36 * hour * loss * (paused ? .44 : 1);
        row.cutoff = 18500 * Math.exp(-3.93 * shade);
    }
    return { room, rows };
}

// The game and the listening desk share the same per-loop graph. Keep the
// district loops intact, with a non-resonant low-pass ahead of the panner.
export function streetChannel(ctx, master, site, sample) {
    const gain = ctx.createGain(), pan = ctx.createStereoPanner();
    const filter = ctx.createBiquadFilter(), sound = ctx.createBufferSource();
    sound.buffer = sample;
    sound.loop = true;
    gain.gain.value = 0;
    filter.type = 'lowpass';
    filter.frequency.value = Math.min(ctx.sampleRate * .47, 18500);
    filter.Q.value = -3.2;
    sound.connect(filter).connect(gain).connect(pan).connect(master);
    return { ...site, gain, pan, filter, sound, top: filter.frequency.value };
}

export function setStreet(channel, row, now, instant = false) {
    const cutoff = Math.min(channel.top, row.cutoff);
    if (instant) {
        channel.gain.gain.value = row.gain;
        channel.pan.pan.value = row.pan;
        channel.filter.frequency.value = cutoff;
    } else {
        // Do not keep scheduling three parameter changes in a quiet
        // street or when the listener is standing still.
        if (!row.gain && channel.lastGain === 0) return;
        if (row.gain !== channel.lastGain) channel.gain.gain.setTargetAtTime(row.gain, now, .18);
        if (row.pan !== channel.lastPan) channel.pan.pan.setTargetAtTime(row.pan, now, .12);
        if (cutoff !== channel.lastCutoff) channel.filter.frequency.setTargetAtTime(cutoff, now, .095);
    }
    channel.lastGain = row.gain;
    channel.lastPan = row.pan;
    channel.lastCutoff = cutoff;
}

export class StreetSound {
    constructor({ load = loadStreet } = {}) {
        this.load = load;
        this.config = this.fields = this.last = this.pending = this.error = null;
    }

    prepare(config) {
        if (this.config === config) return this.pending;
        this.config = config;
        this.error = this.fields = this.pending = null;
        if (!config) return;
        const job = this.load(config).then(fields => {
            if (this.pending === job) this.fields = fields;
        }).catch(error => {
            // Map data is optional. An older district still has a doorway.
            if (this.pending === job) this.error = error;
        }).finally(() => {
            if (this.pending === job) this.pending = null;
        });
        this.pending = job;
        return job;
    }

    update(sound, c, paused, weather) {
        if (!sound.volume || sound.ctx?.state !== 'running' || globalThis.document?.hidden) return;
        this.prepare(c.data?.acoustics ?? null);
        this.last = streetMix(this.fields, c.player, c.view.a, {
            night: c.hour === 'night', paused, shelter: weather?.shelter, eave: weather?.eave
        });
        for (const channel of sound.rooms)
            setStreet(channel, this.last.rows[channel.key], sound.ctx.currentTime);
    }
}

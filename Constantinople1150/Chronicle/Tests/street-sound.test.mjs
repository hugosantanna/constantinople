import test from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { gunzipSync } from 'node:zlib';
import { Ground, angleGap, bearing } from '../Engine/ground.mjs';
import { StreetSound, decodeStreet, hear, loadStreet, setStreet, streetChannel, streetMix, streetSites }
    from '../Engine/street-sound.mjs';
import { csv, route, walkBook } from '../Story/listening-path.mjs';

const site = key => streetSites.find(s => s.key === key);
const player = { x: -139.69, y: 132.97, z: -.4 };
const near = (a, b, tol = .000001) => assert.ok(Math.abs(a - b) <= tol, [a, b].join(' vs '));

test('Interpolation respects thin walls, directions, closed surfaces and survey bounds', () => {
    const field = { x: 0, y: 0, size: 2, pitch: 1, data: Uint8Array.of(
        255,128,0,128, 1,128,255,255, 255,128,0,128, 1,128,255,255
    ) };
    for (const x of [-.49, -.21, -.001]) {
        const sample = hear(field, { x, y: .03 });
        near(sample.extra, 0);
        near(sample.room, 0);
        near(sample.x, 1);
    }
    const other = hear(field, { x: .001, y: .03 });
    near(other.extra, 16);
    near(other.room, 1);
    near(other.x, -1);
    field.data[3] |= 64;
    field.data[11] |= 64;
    const middle = hear(field, { x: 0, y: 0 });
    near(middle.extra, 4);
    near(middle.x, 0);
    near(middle.room, .5);
    field.data[12] = 0;
    assert.equal(hear(field, { x: .23, y: .23 }).closed, true);
    assert.equal(hear(field, { x: 3, y: 0 }), null);
    assert.equal(hear(field, { x: NaN, y: 0 }), null);
});

test('Legacy geometry retains a smooth doorway, natural levels, fading, night and pause', () => {
    const day = streetMix(null, player, 0);
    const pause = streetMix(null, player, 0, { paused: true });
    const night = streetMix(null, player, 0, { night: true });
    const radial = streetMix(null, player, 0, { radial: true });
    const voices = 'LoopVoices1', oven = 'LoopOven';
    assert.ok(day.room > .9 && day.rows[voices].cutoff < 3500);
    near(day.rows[oven].cutoff, 18500);
    near(night.rows[voices].gain, .07 * day.rows[voices].gain);
    near(day.rows.LoopEvening.gain, 0);
    assert.ok(night.rows.LoopEvening.gain > 0);
    const p = site(oven);
    const d = Math.hypot(player.x - p.x, player.y - p.y);
    near(radial.rows[oven].gain, p.strength * (1 - d / p.radius) ** 1.36);
    near(radial.rows.LoopBreeze.gain, .34 * .24);
    for (const s of streetSites) {
        const value = day.rows[s.key];
        near(pause.rows[s.key].gain, value.gain * .44);
        assert.ok(value.gain >= 0 && value.gain <= s.strength);
        assert.ok(Math.abs(value.pan) <= .77);
    }
    const base = streetMix(null, { x: -200, y: 109 }, 0);
    const cover = streetMix(null, { x: -200, y: 109 }, 0, { shelter: 1 });
    assert.ok(cover.room > base.room && cover.room < .5);
    let last = null;
    for (let i = 0; i <= 100; i++) {
        const sample = streetMix(null, { x: -141.2, y: 127 + i * .06 }, 1.3);
        if (last) assert.ok(Math.abs(sample.room - last.room) < .04);
        last = sample;
    }
});

function fixture() {
    const config = {
        version: 1, path: 'ears-' + 'b'.repeat(24) + '.bin', pitch: .192,
        cover: { x: 0, y: 0, pitch: 1, width: 2, height: 2 },
        sites: streetSites.filter(s => s.radius).map(({ key, x, y, radius }) =>
            ({ key, x, y, radius, size: 2 * Math.ceil(radius / .192) + 5 }))
    };
    const buffer = new ArrayBuffer(config.sites.reduce((n, row) => n + 4 * row.size ** 2, 4));
    return { config, buffer };
}

test('Invalid metadata, remote paths, duplicate rows and broken field lengths fail safely', async () => {
    const { config, buffer } = fixture();
    const request = async path => {
        assert.equal(path, '/assets/district/' + config.path);
        return { ok: true, arrayBuffer: async () => buffer };
    };
    assert.equal(await loadStreet(null, request), null);
    const fields = await loadStreet(config, request);
    assert.equal(fields.LoopOven.data.length, config.sites[0].size ** 2 * 4);
    for (const edit of [c => c.sites.pop(), c => c.sites[2] = c.sites[0],
        c => c.path = 'https://example.invalid/a.bin', c => c.cover.width = 1e6,
        c => c.sites[0].size = -1, c => c.version++, c => c.pitch = 0]) {
        const value = structuredClone(config);
        edit(value);
        let calls = 0;
        await assert.rejects(() => loadStreet(value, () => calls++));
        assert.equal(calls, 0);
    }
    assert.throws(() => decodeStreet(config, buffer.slice(4)));
    await assert.rejects(() => loadStreet(config, async () => ({ ok: false })));
});

test('Game channel keeps the original loop and routes through a single low-pass and master', () => {
    const param = () => ({ calls: [], setTargetAtTime(...args) { this.calls.push(args); } });
    const node = props => ({ ...props, connect(other) { this.output = other; return other; } });
    const ctx = { sampleRate: 32000, createBufferSource: () => node(), createGain: () => node({ gain: param() }),
        createStereoPanner: () => node({ pan: param() }), createBiquadFilter: () => node({ frequency: param(), Q: param() }) };
    const master = node(), clip = {};
    const a = streetChannel(ctx, master, site('LoopOven'), clip);
    assert.equal(a.sound.buffer, clip);
    assert.equal(a.sound.loop, true);
    assert.equal(a.sound.output, a.filter);
    assert.equal(a.filter.output, a.gain);
    assert.equal(a.gain.output, a.pan);
    assert.equal(a.pan.output, master);
    assert.equal(a.gain.gain.value, 0);
    const row = { gain: .3, pan: -.46, cutoff: 18500 };
    setStreet(a, row, 0, true);
    near(a.filter.frequency.value, .47 * ctx.sampleRate);
    setStreet(a, row, .1);
    assert.deepEqual(a.gain.gain.calls, []);
    setStreet(a, { gain: .2, pan: .1, cutoff: 2500 }, .2);
    assert.deepEqual(a.filter.frequency.calls, [[2500, .2, .095]]);
    assert.deepEqual(a.gain.gain.calls, [[.2, .2, .18]]);
    assert.deepEqual(a.pan.pan.calls, [[.1, .2, .12]]);
    setStreet(a, { ...row, gain: 0 }, .3);
    setStreet(a, { ...row, gain: 0, pan: .22 }, .4);
    assert.equal(a.gain.gain.calls.length, 2);
    assert.equal(a.pan.pan.calls.length, 2);
});

test('No survey fetch until audible. Slow and failed packs cannot replace the current mix', async () => {
    const tasks = [];
    const emitter = new StreetSound({ load: () => new Promise((resolve, reject) => tasks.push({ resolve, reject })) });
    const sound = { ctx: { state: 'running' }, volume: 0, rooms: [] };
    const c = { data: { acoustics: {} }, view: { a: 0 }, player };
    const update = () => emitter.update(sound, c, false);
    update();
    sound.volume = .3;
    sound.ctx.state = 'suspended';
    update();
    assert.equal(tasks.length, 0);
    sound.ctx.state = 'running';
    update();
    update();
    assert.equal(tasks.length, 1);
    assert.ok(emitter.last.room > .9);
    const old = emitter.pending;
    c.data.acoustics = {};
    update();
    tasks[1].resolve({ current: true });
    await emitter.pending;
    tasks[0].resolve({ current: false });
    await old;
    assert.equal(emitter.fields.current, true);
    c.data.acoustics = {};
    update();
    tasks[2].reject(Error('No survey'));
    await emitter.pending;
    update();
    assert.equal(tasks.length, 3);
    assert.ok(emitter.error && emitter.last.rows.LoopOven.gain > 0);
    c.data.acoustics = null;
    update();
    assert.equal(emitter.error, null);
});

const district = fileURLToPath(new URL('../../../Work/Chronicle/District/', import.meta.url));
const pack = process.env.CHRONICLE_SOUND_PACK || district;
const read = (folder, file) => gunzipSync(readFileSync(resolve(folder, file + '.gz')));
const data = existsSync(resolve(pack, 'district.json.gz')) ? JSON.parse(read(pack, 'district.json')) : null;

test('Measured walks, headings, enclosure and source positions agree with the prepared district', {
    skip: !data?.acoustics && 'Run Tools/prepare.py with an acoustic survey.'
}, () => {
    const cfg = data.acoustics;
    const bytes = read(pack, cfg.path);
    const fields = decodeStreet(cfg, bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength));
    const floor = read(district, data.navigation.path);
    const ground = new Ground(data.navigation, floor.buffer.slice(floor.byteOffset, floor.byteOffset + floor.byteLength));
    const world = { fields, data, ground };
    const position = (set, name) => {
        const [x, y] = data.routes[set][name];
        return { x, y };
    };
    const mix = (set, name) => streetMix(fields, position(set, name), 0);
    const outside = mix('WalkFilm', 'Gutter'), inside = mix('Bread', 'Inside');
    const door = mix('Bread', 'Door'), sale = mix('Bread', 'Sale');
    assert.ok(outside.room < door.room && door.room < inside.room && inside.room < sale.room);
    assert.ok(sale.room > .7 && sale.rows.LoopOven.gain > 2 * door.rows.LoopOven.gain);
    assert.ok(sale.rows.LoopOven.extra < .03 && sale.rows.LoopOven.cutoff > 15000);
    assert.ok(sale.rows.LoopVoices1.gain < .6 * door.rows.LoopVoices1.gain);
    const distant = mix('Bread', 'Other').rows.LoopVoices1;
    const direct = bearing(position('Bread', 'Other'), site('LoopVoices1'));
    assert.ok(distant.extra > .5 && Math.abs(angleGap(direct, Math.atan2(distant.y, distant.x))) > .34);
    const west = mix('Exchange', 'ToWest');
    assert.ok(west.rows.LoopVoices0.extra > 1.8 && west.rows.LoopVoices0.cutoff < 1100);
    assert.ok(mix('Passage', 'Cup').rows.LoopCourt.extra < .05);
    assert.ok(mix('WellHouse', 'Inside').room > .65 && mix('WellHouse', 'Food').room > .65);
    for (const [key, plan] of Object.entries(walkBook)) {
        const path = route(world, key), samples = path.trace();
        assert.ok(samples.length >= 100);
        const lines = csv(samples, plan.site).trim().split('\r\n');
        assert.equal(lines.length, samples.length + 1);
        for (const [i, sample] of samples.entries()) {
            assert.ok(lines[i + 1].split(',').every(n => Number.isFinite(+n)));
            near(path.project(sample.p), sample.at, .002);
            if (!i) continue;
            const last = samples[i - 1];
            assert.equal(world.ground.trace(last.p, sample.p), 1);
            assert.ok(Math.abs(sample.room - last.room) < .11);
            for (const site of streetSites) {
                const a = sample.rows[site.key], b = last.rows[site.key];
                assert.ok(a.gain <= site.strength && Math.abs(a.gain - b.gain) < .025);
                if (Math.min(a.gain, b.gain) > .01) {
                    assert.equal(!!a.closed, false);
                    assert.ok(Math.abs(a.pan - b.pan) < .15);
                }
            }
        }
    }
});

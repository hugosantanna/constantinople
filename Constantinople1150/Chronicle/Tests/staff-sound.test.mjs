import test from 'node:test';
import assert from 'node:assert/strict';
import { StaffSound } from '../Engine/staff-sound.mjs';
import * as voice from '../Engine/staff-voice.mjs';
import { Sound } from '../Engine/sound.mjs';
import { blow, mark, pairAt, stride, timings } from '../Engine/measure.mjs';
import { perform, preset, readStaffTake, settings, staffPlan, wav } from '../Story/staff-score.mjs';
import { energy, levels, recording } from './foley-rig.mjs';

const { ashModes, contact, staffScore, staffTake } = voice;
const base = { type: 'staff', actor: 'player', kind: 'wood', gap: mark, heavy: false, pan: -.64 };
const lift = { ...base, kind: 'lift' };
const step = { ...base, kind: 'step', pan: 0 };

test('Five distinct gestures keep quiet ends, headroom and mono across game and authoring rates', () => {
    for (const rate of [8000, 44100, 48000, 96000]) for (const kind of ['lift', 'wood', 'linen', 'air', 'step']) {
        for (const first of [false, true]) for (const heavy of [false, true]) {
            const actor = first === heavy ? 'player' : 'leon';
            const take = staffTake({ ...base, actor, kind, first, heavy, pan: -1 }, rate);
            const { rms, peak, mono } = levels(take);
            assert.ok(peak < .277 && rms > .002 && rms < .05, [kind, rate, rms, peak].join(' '));
            assert.ok(mono > .87);
            for (const channel of [take.left, take.right]) {
                assert.ok(Math.abs(channel[0]) === 0 && Math.abs(channel.at(-1)) === 0);
                assert.ok(Math.abs(channel.reduce((a, b) => a + b, 0) / channel.length) < .001);
            }
        }
    }
    assert.deepEqual(staffTake(base), staffTake(base));
    assert.notDeepEqual(staffTake(base), staffTake(base, 48000, 1));
    for (const event of [{}, { ...base, kind: 'staffRecord' }, { ...base, actor: 'staff' }])
        assert.throws(() => staffTake(event), RangeError);
    assert.throws(() => staffTake(base, 200000), RangeError);
});

test('The second stock is slightly lower. Crossing near the ferrule retains upper modes', () => {
    assert.deepEqual(contact.light, [.493525, -.431091]);
    assert.deepEqual(contact.heavy, [.506141, -.451978]);
    const a = ashModes(contact.light[0], .00027, 'player');
    const b = ashModes(contact.heavy[1], .00019, 'leon');
    assert.deepEqual(a.slice(0, 5).map(m => Math.round(m.hz)), [48, 131, 257, 425, 634]);
    assert.ok(a.every(({ hz, decay }, i) => hz > b[i].hz && decay > .001 && decay < .11));
    const soft = ashModes(contact.heavy[1], .0036, 'leon');
    assert.ok(energy(b.slice(5).map(m => m.amplitude)) > 10 * energy(soft.slice(5).map(m => m.amplitude)));
    const tuned = ashModes(0, .5 / a[4].hz, 'player');
    assert.ok(Number.isFinite(tuned[4].amplitude));
    for (const point of [NaN, -.6, 1.2]) assert.throws(() => ashModes(point, .001, 'player'), RangeError);
});

test('A bind has sharper onset than linen. A miss reaches its crest later than either contact', () => {
    const edge = clip => {
        const x = clip.left.subarray(0, 4096);
        return energy(x.map((n, i) => i ? n - x[i - 1] : 0)) / energy(x);
    };
    for (let variant = 0; variant < 8; variant++) {
        const event = { ...base, actor: variant % 2 ? 'leon' : 'player', heavy: variant > 3 };
        const render = kind => staffTake({ ...event, kind }, 48000, variant);
        const wood = render('wood'), sleeve = render('linen'), miss = render('air');
        assert.ok(edge(wood) > 1.8 * edge(sleeve));
        assert.ok(levels(wood).time < .015 && levels(sleeve).time < .028);
        assert.ok(levels(miss).time > .012 && levels(miss).peak < levels(sleeve).peak);
    }
});

test('Heel plants trade sides on the way out and slow with the animation', () => {
    for (const direction of [1, -1]) for (const tempo of [.4, 1, 1.25]) {
        const wind = .44 / tempo;
        const take = staffTake({ ...step, direction, wind });
        for (const [land, side] of [[.487, 1], [.985, -1]]) {
            const at = Math.round(wind * land * take.rate);
            const [left, right] = [take.left, take.right].map(channel => energy(channel.slice(at, at + 1000)));
            assert.ok(Math.min(left, right) > .01);
            assert.ok(direction * side * (right - left) > .001);
        }
    }
    for (const wind of [.48, .60, 1.5, 6]) {
        const take = staffTake({ ...lift, heavy: true, wind });
        assert.equal(take.left.length, take.rate * wind);
        assert.ok(levels(take).time / wind > .81);
    }
});

test('The arm and sleeve sit on opposite sides. A first-person incoming tap reaches the nearer sleeve', () => {
    const sleeve = { ...base, kind: 'linen' };
    for (const pan of [-1, 1]) {
        assert.equal(Math.sign(staffScore({ ...lift, pan }).pan), pan);
        assert.equal(Math.sign(staffScore({ ...sleeve, pan }).pan), -pan);
    }
    const near = staffScore({ ...sleeve, first: true, actor: 'leon' });
    const far = staffScore({ ...sleeve, first: true });
    assert.ok(near.gain > far.gain && near.pan < 0 && far.pan > 0);
    assert.ok(staffScore({ ...lift, gap: mark + stride }).gain < staffScore(lift).gain);
    assert.equal(staffScore({ ...step, gap: NaN, wind: Infinity, pan: NaN }).wind, .44);
});

test('Muted, hidden, paused and unsupported events emit nothing. Leaving a lesson retires the tail', async () => {
    const rig = recording(), staff = new StaffSound(rig.sound, rig);
    const lesson = {};
    rig.sound.volume = 0;
    staff.update(lesson, false);
    assert.equal(await staff.play(base), false);
    assert.equal(staff.loading, null);
    rig.sound.volume = .2;
    staff.update(lesson, false);
    assert.equal(await staff.play({ ...base, kind: 'other' }), false);
    assert.equal(await staff.play(lift), true);
    const [a] = rig.started;
    assert.equal(a.output.output, rig.sound.master);
    staff.update(lesson, true);
    assert.equal(await staff.play(base), false);
    assert.equal(a.output, null);
    staff.update(lesson, false);
    assert.equal(await staff.play(step), true);
    assert.equal(staff.variant, 2);
    rig.hide();
    assert.equal(await staff.play(base), false);
    assert.equal(staff.sources.size, 0);
    rig.hide(false);
    assert.equal(rig.started.length, 2);
    assert.equal(await staff.play(base), true);
    staff.update(null, false);
    assert.equal(staff.variant, 0);
    assert.ok(rig.started.every(s => s.output === null && s.stopTime === rig.ctx.currentTime));
});

test('A late import, a replaced context or an interrupted lesson never releases a stale cue', async () => {
    for (const cause of ['late', 'replaced', 'left', 'hidden', 'closed']) {
        const rig = recording(), staff = new StaffSound(rig.sound, { ...rig, load: async () => voice });
        staff.update({}, false);
        const pending = staff.play(lift);
        if (cause === 'late') rig.ctx.currentTime += .1;
        else if (cause === 'replaced') rig.sound.ctx = recording().ctx;
        else if (cause === 'left') staff.update(null, false);
        else if (cause === 'hidden') rig.hide();
        else rig.ctx.state = 'closed';
        assert.equal(await pending, false);
        assert.equal(staff.pending.size, 0);
        assert.equal(rig.started.length, 0);
    }
});

test('Contact supersedes an unloaded lift, fades a playing lift, and caps simultaneous sources at three', async () => {
    const rig = recording(), staff = new StaffSound(rig.sound, rig);
    const first = staff.play(lift), hit = staff.play(base);
    assert.deepEqual(await Promise.all([first, hit]), [false, true]);
    assert.equal(await staff.play(lift), true);
    const active = rig.started[1];
    assert.equal(await staff.play(base), true);
    assert.equal(active.output.gain.target.target, 0);
    assert.ok(active.stopTime - rig.ctx.currentTime < .01);
    await staff.play(step);
    assert.equal(rig.started[0].output, null);
    assert.equal(staff.sources.size, 3);
    for (const s of rig.started) s.onended?.();
    assert.equal(staff.sources.size, 0);
});

test('A lesson sound exception is isolated. A later gesture can retry', async () => {
    const rig = recording();
    let failed = false;
    const staff = new StaffSound(rig.sound, { ...rig, load: async () => {
        if (!failed) { failed = true; throw Error('No voice yet'); }
        return voice;
    } });
    assert.equal(await staff.play(base), false);
    assert.ok(staff.error);
    assert.equal(await staff.play(step), true);
    assert.equal(staff.error, null);
    staff.silence();
});

test('The integrated take runs an actual lesson, with the same buffer for each Sound.event', async () => {
    const rig = recording(), sound = Object.assign(new Sound(), rig.sound);
    sound.staff = new StaffSound(sound, rig);
    sound.staff.update({}, false);
    const full = perform(preset('lesson'));
    assert.deepEqual(full.events.map(e => e.kind + ':' + e.tick),
        ['step:0', 'lift:44', 'linen:76', 'lift:130', 'wood:190', 'lift:384', 'wood:444', 'lift:510', 'linen:542']);
    assert.equal(full.seconds, 5.682);
    const mix = new Float32Array(full.left.length);
    for (const event of full.events) {
        assert.equal(await sound.event(event), true);
        const node = rig.started.at(-1);
        const start = Math.round(event.at * full.rate);
        for (let i = 0; i < node.buffer.frames; i++) mix[start + i] += node.buffer.channels[0][i];
        node.onended();
    }
    assert.deepEqual(mix, full.left);
    sound.event({ type: 'staffRecord' });
    assert.equal(rig.started.length, 9);
    assert.equal(await sound.event(base), true);
    sound.set(0);
    assert.equal(rig.started.at(-1).output, null);
    assert.equal(await sound.event(lift), false);
});

test('Playback rate stretches the movement and time to contact, never the impulse', () => {
    for (const kind of ['wood', 'linen', 'air']) for (const weight of ['light', 'heavy']) {
        const input = { ...preset(kind), weight };
        for (const speed of [.1, .4, 1.25]) {
            const [movement, contact] = staffPlan({ ...input, speed });
            assert.equal(contact.kind, kind);
            assert.equal(contact.at, timings[weight].contact / 100 / speed);
            assert.equal(movement.wind, contact.at);
            assert.equal(contact.gap, kind === 'air' ? mark + stride : mark);
        }
    }
    const a = perform({ ...preset('wood'), speed: .1, weight: 'heavy' });
    const b = perform({ ...preset('wood'), speed: 1, weight: 'heavy' });
    assert.deepEqual(a.left.slice(6 * a.rate), b.left.slice(.6 * b.rate));
    assert.equal(settings({ ...preset('lesson'), speed: .1 }).speed, .4);
    assert.equal(staffPlan(preset('retreat'))[0].direction, -1);
    assert.equal(staffPlan(preset('advance'))[0].direction, 1);
});

function takeFile(target, weight, actor, guard, first) {
    const config = { first, weight, actor, target, guard, speed: .35, yaw: 68 };
    const block = target === 'wood' ? guard === 'early' ? 0 : timings[weight].decide : null;
    const stroke = blow(actor, weight, mark + (target === 'air' ? stride : 0), block);
    const stamps = Array.from({ length: stroke.end + 1 }, (_, tick) => ({
        tick, player: pairAt(stroke, tick, 'player').motion, leon: pairAt(stroke, tick, 'leon').motion
    }));
    return { version: 1, hz: 100, frame: stroke.contact, config, stroke, stamps, pan: first ? 0 : -.57 };
}

test('All 48 F4 timing combinations accept complete stamps. Old files estimate projection, never fetch links', () => {
    for (const kind of ['wood', 'linen', 'air']) for (const actor of ['player', 'leon'])
        for (const weight of ['heavy', 'light']) for (const guard of ['early', 'late']) for (const first of [false, true]) {
            const data = takeFile(kind, weight, actor, guard, first);
            data.config.link = 'ignored';
            const { take, estimated, ticks } = readStaffTake(JSON.stringify(data));
            assert.deepEqual(take, { kind, actor, weight, first, speed: .35, pan: data.pan });
            assert.equal(estimated, false);
            assert.equal(ticks, data.stroke.end + 1);
            delete data.pan;
            const old = readStaffTake(JSON.stringify(data));
            assert.equal(old.estimated, !first);
            if (!first) assert.equal(Math.sign(old.take.pan), actor === 'player' ? -1 : 1);
        }
});

test('Broken stamps, forged targets and unbounded imports fail before synthesis', () => {
    for (const edit of [data => data.stamps.pop(), data => data.stamps[4].leon.elapsed += .01,
        data => data.stamps[11].player.action = 'other', data => data.config.target = 'linen',
        data => data.config.speed = -.1, data => data.config.guard = 'unknown',
        data => data.hz = 50, data => data.pan = 6, data => data.frame = 999,
        data => data.stroke.gap = 3]) {
        const data = takeFile('wood', 'heavy', 'leon', 'late', false);
        edit(data);
        assert.throws(() => readStaffTake(JSON.stringify(data)), RangeError);
    }
    assert.throws(() => readStaffTake(' '.repeat(131073)), RangeError);
    assert.throws(() => settings({ ...preset(), first: 'true' }), RangeError);
    assert.throws(() => settings({ ...preset(), speed: 0 }), RangeError);
});

test('Stereo export preserves the signed samples at their original gain', () => {
    const take = perform(preset('wood'));
    const bytes = wav(take), view = new DataView(bytes.buffer);
    assert.equal(Buffer.from(bytes.subarray(0, 4)).toString(), 'RIFF');
    assert.equal(Buffer.from(bytes.subarray(8, 16)).toString(), 'WAVEfmt ');
    assert.equal(view.getUint32(4, true), bytes.length - 8);
    assert.equal(view.getUint16(22, true), 2);
    assert.equal(view.getUint32(24, true), take.rate);
    assert.equal(view.getUint16(34, true), 16);
    assert.equal(view.getUint32(40, true), take.left.length * 4);
    for (let i = 0; i < take.left.length; i++) {
        assert.ok(Math.abs(view.getInt16(44 + 4 * i, true) / 32768 - take.left[i]) <= 1 / 65536);
        assert.ok(Math.abs(view.getInt16(46 + 4 * i, true) / 32768 - take.right[i]) <= 1 / 65536);
    }
});

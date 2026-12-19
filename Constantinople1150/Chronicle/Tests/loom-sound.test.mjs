import test from 'node:test';
import assert from 'node:assert/strict';
import { LoomSound, loomTimes } from '../Engine/loom-sound.mjs';
import { loomTake } from '../Engine/loom-voice.mjs';
import { energy, levels, recording } from './foley-rig.mjs';

const pass = { verb: 'pass', row: 20 };
const beat = { verb: 'beat', row: 20 };
const pick = { verb: 'find', row: 19 };

test('Loom takes stay finite, quiet at both ends and intelligible in mono', () => {
    for (const rate of [8000, 44100, 48000, 96000]) for (const still of [true, false]) {
        for (const verb of Object.keys(loomTimes)) for (const row of [19, 20, 21, 22, 23]) {
            const take = loomTake({ verb, row, still }, rate);
            const { rms, peak, mono } = levels(take);
            assert.ok(peak < .231 && rms > .005 && rms < .04);
            assert.ok(mono > .86);
            for (const channel of [take.left, take.right]) {
                assert.ok(Math.abs(channel[0]) === 0 && Math.abs(channel.at(-1)) === 0);
                assert.ok(Math.abs(channel.reduce((a, b) => a + b, 0) / channel.length) < .001);
            }
        }
    }
    assert.deepEqual(loomTake(pick), loomTake(pick));
    assert.notDeepEqual(loomTake(beat), loomTake({ ...beat, row: 23 }));
    for (const event of [{}, { verb: 'lift', row: 24 }, { ...beat, offset: NaN }, { ...pass, offset: -1 }])
        assert.throws(() => loomTake(event), RangeError);
    assert.throws(() => loomTake(pass, 200000), RangeError);
});

test('The moving shuttle reverses on alternate picks. A drag only renders the remaining stroke', () => {
    for (const row of [19, 20, 21, 22, 23]) {
        const { left, right } = loomTake({ ...pass, row });
        const [early, late] = row % 2 ? [right, left] : [left, right];
        assert.ok(energy(early, 0, .31) > 1.4 * energy(late, 0, .31));
        assert.ok(energy(late, .63, .88) > 1.5 * energy(early, .63, .88));
        for (const verb of ['pass', 'beat']) for (const offset of [0, .58, .84, 1]) {
            const take = loomTake({ verb, row, offset });
            const remaining = loomTimes[verb] / 1000 * (1 - offset);
            const { time, rms } = levels(take);
            assert.ok(Math.abs(time - remaining) < .022, [verb, row, offset, time]);
            assert.ok(take.left.length / take.rate > remaining);
            assert.ok(take.left.length / take.rate < remaining + .27);
            assert.ok(rms > .008);
        }
    }
});

test('Silence, hidden tabs and unready contexts never request the loom synthesizer', async () => {
    const rig = recording();
    const emitter = new LoomSound(rig.sound, { ...rig, load: () => assert.fail('Unexpected import') });
    rig.ctx.state = 'suspended';
    assert.equal(await emitter.play(pick), false);
    rig.ctx.state = 'running';
    rig.hide();
    assert.equal(await emitter.play(beat), false);
    rig.hide(false);
    rig.sound.volume = 0;
    assert.equal(await emitter.play(pass), false);
    rig.sound.volume = .2;
    assert.equal(await emitter.play({ verb: 'stop' }), false);
    assert.equal(emitter.error, null);
    assert.equal(rig.started.length, 0);
});

test('One active stroke, one short release and no catch-up when the loom is closed or muted', async () => {
    const rig = recording();
    const cue = new LoomSound(rig.sound, rig);
    assert.equal(await cue.play(pick), true);
    const first = rig.started[0];
    assert.equal(first.output.output, rig.sound.master);
    assert.equal(first.buffer.count, 2);
    assert.equal(first.buffer.rate, rig.ctx.sampleRate);
    assert.equal(await cue.play(pass), true);
    assert.equal(first.output.gain.target.target, 0);
    assert.ok(first.stopTime > rig.ctx.currentTime && first.stopTime <= rig.ctx.currentTime + .01);
    assert.equal(await cue.play(beat), true);
    assert.equal(first.output, null);
    rig.hide();
    assert.equal(cue.current, null);
    assert.equal(cue.retiring, null);
    assert.ok(rig.started.every(s => s.output === null));
    rig.hide(false);
    assert.equal(rig.started.length, 3);
    assert.equal(await cue.play(pass), true);
    rig.started.at(-1).onended();
    assert.equal(cue.current, null);
    assert.equal(rig.started.at(-1).output, null);
    assert.equal(await cue.play(beat), true);
    await cue.play({ verb: 'stop' });
    assert.equal(cue.current, null);
    assert.equal(cue.error, null);
});

test('Slow or failed imports leave the next gesture playable and never bleed into another step', async () => {
    const rig = recording(), deferred = [];
    const voice = await import('../Engine/loom-voice.mjs');
    const cue = new LoomSound(rig.sound, { ...rig, load: () => new Promise((ok, no) => deferred.push({ ok, no })) });
    const stopped = cue.play(beat);
    rig.hide();
    rig.hide(false);
    deferred.shift().ok(voice);
    assert.equal(await stopped, false);
    const stale = cue.play(pick);
    const late = cue.play(pass);
    rig.ctx.currentTime += .18;
    deferred.shift().ok(voice);
    deferred.shift().ok(voice);
    assert.equal(await stale, false);
    assert.equal(await late, false);
    const failed = cue.play(beat);
    deferred.shift().no(new Error('Unavailable'));
    assert.equal(await failed, false);
    assert.ok(cue.error);
    assert.equal(rig.started.length, 0);
    const recovered = cue.play(beat);
    deferred.shift().ok(voice);
    assert.equal(await recovered, true);
    assert.equal(cue.error, null);
    cue.silence();
});

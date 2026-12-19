import test from 'node:test';
import assert from 'node:assert/strict';
import { waterCue, waterBeat, taps, drops } from '../Story/water-motion.mjs';
import { waterTake } from '../Story/water-voice.mjs';
import { WaterSound } from '../Story/water-sound.mjs';
import { recording, levels, energy } from './foley-rig.mjs';

const tap = waterCue('tap');
const wet = waterCue('lift', 'left'), dry = waterCue('lift', 'right');
const window = (take, channel, start, seconds) => energy(take[channel].subarray(
    Math.round(start * take.rate), Math.round((start + seconds) * take.rate)));

test('Six original takes fit the visual duration and keep headroom on stereo or a single speaker', () => {
    for (const rate of [8000, 44100, 48000, 96000]) {
        for (const cue of [waterCue('arch'), tap, waterCue('look'), wet, dry, waterCue('pour')]) {
            const take = waterTake(cue, rate);
            const { peak, rms, mono } = levels(take);
            assert.ok(peak < .221 && rms > .005 && rms < .025 && mono > .88);
            for (const channel of [take.left, take.right]) {
                assert.equal(channel.length, Math.ceil(rate * cue.duration));
                assert.ok(!Math.abs(channel[0]) && !Math.abs(channel.at(-1)));
                assert.ok(Math.abs(channel.reduce((a, b) => a + b, 0) / channel.length) < .001);
            }
        }
    }
    assert.deepEqual(waterTake(tap), waterTake(tap));
    assert.throws(() => waterTake({ kind: 'lift', hand: 'none' }), RangeError);
    assert.throws(() => waterTake({ kind: 'constructor' }), RangeError);
    assert.throws(() => waterTake(tap, 194000), RangeError);
});

test('The long and dull impacts differ without panning. Only the signed lift yields three drops', () => {
    const hit = waterTake(tap);
    const [a, b] = taps;
    const long = window(hit, 'left', a, .07), short = window(hit, 'right', b, .07);
    assert.ok(long > 1.4 * window(hit, 'right', a, .07));
    assert.ok(short > 1.4 * window(hit, 'left', b, .07));
    for (const channel of ['left', 'right']) {
        assert.ok(window(hit, channel, a + .15, .21) > 11 * window(hit, channel, b + .15, .21));
    }
    assert.equal(waterBeat(tap, a).tapLeft, 1);
    assert.equal(waterBeat(tap, b).tapRight, 1);
    const dripping = waterTake(wet), quiet = waterTake(dry);
    for (const at of drops) {
        assert.equal(waterBeat(wet, at).leak, 1);
        assert.ok(window(dripping, 'right', at, .05) > .012);
        assert.equal(window(quiet, 'right', at, .05), 0);
        assert.ok(window(dripping, 'right', at, .05) > 1.3 * window(dripping, 'left', at, .05));
        assert.ok(window(dripping, 'right', at - .07, .05) < .001);
    }
});

test('No import when muted, paused audio, invalid input or hidden. Late work never resumes', async () => {
    const rig = recording();
    let loads = 0;
    const meter = new WaterSound(rig.sound, { ...rig, load: () => {
        loads++;
        return import('../Story/water-voice.mjs');
    } });
    rig.sound.volume = 0;
    assert.equal(await meter.play(tap), false);
    rig.sound.volume = .3;
    rig.hide();
    assert.equal(await meter.play(tap), false);
    rig.hide(false);
    rig.ctx.state = 'suspended';
    assert.equal(await meter.play(tap), false);
    rig.ctx.state = 'running';
    assert.equal(await meter.play(null), false);
    assert.equal(await meter.play({ kind: 'speech' }), false);
    assert.equal(loads, 0);
    const pending = meter.play(tap);
    rig.hide();
    rig.hide(false);
    assert.equal(await pending, false);
    const late = meter.play(tap);
    rig.ctx.currentTime += .5;
    assert.equal(await late, false);
    assert.equal(rig.started.length, 0);
    assert.equal(meter.pending, null);
    assert.equal(meter.current, null);
});

test('The latest active gesture owns the output, including during imports, closure and replay', async () => {
    const rig = recording();
    const meter = new WaterSound(rig.sound, rig);
    const a = meter.play(tap), b = meter.play(wet);
    assert.deepEqual(await Promise.all([a, b]), [false, true]);
    assert.equal(rig.started.length, 1);
    assert.equal(rig.started[0].output, rig.sound.master);
    assert.equal(rig.started[0].buffer.frames, 2.8 * rig.ctx.sampleRate);
    assert.equal(await meter.play(dry), true);
    assert.equal(rig.started[0].output, null);
    assert.equal(rig.started[0].stopTime, rig.ctx.currentTime);
    rig.hide();
    assert.equal(meter.current, null);
    assert.equal(rig.started[1].output, null);
    rig.hide(false);
    assert.equal(await meter.play(tap), true);
    rig.started[2].onended();
    assert.equal(meter.current, null);
    const replay = meter.play(wet);
    meter.silence();
    assert.equal(await replay, false);
    assert.equal(rig.started.length, 3);
});

test('A missing synthesis module does not prevent muted caption and proof paths', async () => {
    const rig = recording();
    const missing = new Error('offline');
    const meter = new WaterSound(rig.sound, { ...rig, load: async () => { throw missing; } });
    assert.equal(await meter.play(wet), false);
    assert.equal(meter.error, missing);
    assert.equal(meter.current, null);
    assert.equal(meter.pending, null);
    assert.match(waterBeat(wet, 1.79).caption.en, /Three drops/);
    assert.match(waterBeat(wet, 1.79).caption.pt, /Três gotas/);
});

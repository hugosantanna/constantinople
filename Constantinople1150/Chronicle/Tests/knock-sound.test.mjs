import { test } from 'node:test';
import assert from 'node:assert/strict';
import { knockTitles } from '../Story/chapter-titles.mjs';
import { KnockSound } from '../Engine/knock-sound.mjs';
import { score, phrasing, renderKnock, resonance, leaf, shutter } from '../Engine/knock-voice.mjs';

const cues = [...Object.keys(knockTitles), 'neighbour'];

function power(wave, rate, t, length) {
    const start = Math.round(t * rate), end = Math.round((t + length) * rate);
    let sum = 0;
    for (let i = start; i < end; ++i) sum += wave[i] ** 2;
    return Math.sqrt(sum / (end - start));
}

function energyAt({ channels, rate, hits }, strike, hz) {
    const first = Math.round(hits[strike].t * rate);
    let real = 0, imag = 0;
    for (let j = 0; j < rate * .1; ++j) {
        const phase = 2 * Math.PI * hz * j / rate;
        const v = channels[0][j + first] + channels[1][j + first];
        real += v * Math.cos(phase);
        imag += v * Math.sin(phase);
    }
    return Math.hypot(real, imag);
}

test('Every reply preserves the pair from outside and the single answer within', () => {
    assert.deepEqual(Object.keys(phrasing).sort(), cues.slice().sort());
    for (const id of cues) {
        const hits = score(id);
        assert.deepEqual(hits.slice(0, 3).map(s => s.kind), ['caller', 'caller', 'answer']);
        assert.equal(hits.length, id === 'chorus' ? 7 : 3);
        assert.ok(hits.slice(3).every(s => s.kind === 'shutter'));
        assert.ok(hits[1].t - hits[0].t < .30);
        assert.ok(hits[2].t - hits[1].t > .42);
        assert.ok(hits.every((s, i) => !i || s.t > hits[i - 1].t));
        assert.ok(hits.every(s => Math.abs(s.pan) < 1));
    }
    assert.ok(score('threshold')[2].t > score('third')[2].t);
    assert.ok(score('wake')[2].strength < score('supper')[2].strength);
    assert.ok(score('neighbour')[0].strength < score('third')[0].strength);
    assert.throws(() => score('constructor'), RangeError);
});

test('The district shutter is higher than the door and the spectrum follows the plate dimensions', () => {
    const fundamental = resonance(1, 1);
    assert.ok(Math.abs(fundamental - 112.438) < .002);
    assert.ok(Math.abs(resonance(1, 1, shutter) - 379.314) < .002);
    assert.ok(resonance(1, 2) > resonance(2, 1));
    assert.ok(Math.abs(resonance(1, 1, leaf, .0365) * 2 - fundamental) < 1e-7);
    const thin = renderKnock('third', 48000, { board: 54, space: 0 });
    const thick = renderKnock('third', 48000, { board: 89, space: 0 });
    for (const [voice, width, other] of [[thin, .054, .089], [thick, .089, .054]]) {
        assert.ok(energyAt(voice, 0, resonance(1, 1, leaf, width)) >
            3 * energyAt(voice, 0, resonance(1, 1, leaf, other)));
    }
    const close = renderKnock('third', 48000, { space: 0 });
    assert.ok(energyAt(close, 0, 1160) > energyAt(close, 2, 1160) * 2);
    const room = renderKnock('third', 48000);
    assert.ok(power(room.channels[0], room.rate, .19, .05) > 1.2 * power(close.channels[0], close.rate, .19, .05));
});

test('Stereo cues leave master headroom and avoid discontinuities at common sample rates', () => {
    for (const rate of [44100, 48000, 96000]) for (const id of cues) {
        const out = renderKnock(id, rate);
        assert.ok(out.peak > .085 && out.peak <= .30);
        let max = 0;
        for (const samples of out.channels) {
            assert.equal(samples.length, out.frames);
            assert.equal(samples[0], 0);
            assert.equal(samples.at(-1), 0);
            for (let i = 1; i < samples.length; ++i) {
                max = Math.max(max, Math.abs(samples[i]));
                if (Math.abs(samples[i] - samples[i - 1]) > .09) assert.fail(id + ' discontinuity');
            }
        }
        assert.ok(Math.abs(out.peak - max) < .00001);
        assert.notDeepEqual(...out.channels);
        for (const hit of out.hits) {
            const powerAtHit = Math.max(...out.channels.map(data => power(data, rate, hit.t, .078)));
            assert.ok(powerAtHit > .008, id + ' ' + hit.kind);
        }
    }
});

test('Tuning is bounded, repeatable and safe at both control limits', () => {
    const loud = renderKnock('chorus', 48000, { wait: .6, board: 89, damping: .6, space: 1.6 });
    assert.deepEqual(loud, renderKnock('chorus', 48000, { wait: -1, board: 911, damping: 0, space: 50 }));
    const slow = renderKnock('chorus', 48000, { wait: 1.6, board: 54, damping: 1.8, space: 0 });
    assert.ok(slow.frames > loud.frames && slow.frames < 48000 * 3);
    assert.deepEqual(score('third', { wait: NaN }), score('third'));
    assert.throws(() => renderKnock('third', 0), RangeError);
    assert.throws(() => renderKnock('third', 1e8), RangeError);
});

function fake(load) {
    const page = Object.assign(new EventTarget(), { hidden: false });
    const history = [];
    const mix = { volume: .4, master: {}, ctx: {
        sampleRate: 48000, state: 'running',
        createBuffer: (count, frames, rate) => ({ count, frames, rate, copyToChannel() {} }),
        createBufferSource() {
            return { connect(node) { this.output = node; }, disconnect() { this.output = null; },
                start() { history.push(this); }, stop() { this.stopped = true; } };
        }
    } };
    return { page, mix, history, emitter: new KnockSound(mix, { page, load }) };
}

test('Playback uses the existing master once and releases an ended, muted or hidden voice', async () => {
    const { page, mix, history, emitter } = fake();
    mix.volume = 0;
    assert.equal(await emitter.play('third'), false);
    mix.volume = .4;
    assert.equal(await emitter.play('third'), true);
    assert.equal(await emitter.play('neighbour'), false);
    const source = history[0];
    assert.equal(source.output, mix.master);
    assert.equal(source.buffer.count, 2);
    assert.equal(mix.volume, .4);
    source.onended();
    assert.equal(source.output, null);
    assert.equal(emitter.source, null);
    assert.equal(await emitter.play('threshold'), true);
    page.hidden = true;
    page.dispatchEvent(new Event('visibilitychange'));
    assert.equal(history[1].stopped, true);
    assert.equal(history[1].output, null);
    assert.equal(await emitter.play('third'), false);
    page.hidden = false;
    assert.equal(await emitter.play('chorus'), true);
    emitter.silence();
    assert.equal(history[2].output, null);
    assert.equal(history[2].stopped, true);
    assert.equal(await emitter.play('invalid'), false);
    assert.ok(emitter.error instanceof RangeError);
    assert.equal(await emitter.play('supper'), true);
    assert.equal(emitter.error, null);
    emitter.silence();
});

test('Hiding a tab while loading prevents a delayed answer after returning', async () => {
    let wake, count = 0;
    const { page, emitter, history } = fake(() => new Promise(resolve => { wake = resolve; count++; }));
    page.hidden = true;
    assert.equal(await emitter.play('seven'), false);
    assert.equal(count, 0);
    page.hidden = false;
    const pending = emitter.play('seven');
    assert.equal(await emitter.play('neighbour'), false);
    page.hidden = true;
    page.dispatchEvent(new Event('visibilitychange'));
    page.hidden = false;
    wake(await import('../Engine/knock-voice.mjs'));
    assert.equal(await pending, false);
    assert.equal(history.length, 0);
    assert.equal(count, 1);
});

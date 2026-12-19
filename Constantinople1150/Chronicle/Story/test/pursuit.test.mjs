import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import test from 'node:test';
import { gunzipSync } from 'node:zlib';
import { Campaign } from '../../Engine/campaign.mjs';
import { Ground } from '../../Engine/ground.mjs';
import { watch, watchRules } from '../quay-route.mjs';
import {
    drawing, exportRun, frame, hz, importRun, intervals, playbackRoute, presets, settings,
    simulate, survey, verifyStride
} from '../pursuit-run.mjs';

test('a proposed pursuit cannot overwrite the live rules, load a path or trust a claimed score', () => {
    const before = structuredClone(watch);
    const tuning = settings({ pace: 1.3, rules: watch });
    const proposal = { chapter: 'crooked-mast', version: 1, tuning, stride: presets.steady };
    const injected = { ...proposal, case: 'heard', survey: 'untrusted', cases: [{ result: 'heard' }] };
    assert.deepEqual(importRun(injected), { tuning, stride: presets.steady });
    assert.throws(() => importRun({ ...proposal, version: 2 }));
    assert.throws(() => importRun({ ...proposal, tuning: { pace: 1 } }));
    assert.throws(() => importRun(null));
    for (const bad of [null, [], { pace: 0 }, { pace: '1' }, { route: 'Other' }, { notice: NaN },
        { pause: Infinity }, { tell: -1 }, { lostSeconds: 0 }, { near: 6 }, { constructor: 2 }])
        assert.throws(() => watchRules(bad));
    for (const bad of [{}, null, { gap: 12, wait: '5' }, { gap: Infinity, wait: 4 }, { wait: -2, gap: 12 }])
        assert.throws(() => verifyStride(bad));
    assert.equal(watchRules({ notice: 6 }).notice, 6);
    assert.deepEqual(watch, before);
});

const cache = new URL('../../../../Work/Chronicle/District/', import.meta.url);
const index = new URL('district.json.gz', cache);
const local = { skip: !existsSync(index) && 'Prepare the district cache.' };
let world;

function attempt(stride, tuning) {
    if (!world) {
        const data = JSON.parse(gunzipSync(readFileSync(index)));
        const packed = gunzipSync(readFileSync(new URL(data.navigation.path + '.gz', cache)));
        const ground = new Ground(data.navigation, packed.buffer.slice(packed.byteOffset, packed.byteOffset + packed.byteLength));
        world = { data, ground };
    }
    const c = new Campaign(world);
    const route = survey(c, tuning);
    if (!route) return {};
    const run = simulate(c, route, stride);
    assert.ok(!c.story.ending && !c.quay.claims().length && !c.quay.active);
    return { route, run };
}

test('the posted 8–14 m band works at both ends, and the old corner loss is reproducible', local, t => {
    const { route } = attempt(presets.steady);
    if (!route) return t.skip('No eligible clerk in this pack.');
    const stride = gap => ({ wait: 16, gap });
    for (const gap of [8, 10.8, 13.6, 14]) assert.equal(attempt(stride(gap)).run.result, 'heard', gap);
    const prior = attempt(stride(14), { beyondCover: 14 });
    assert.equal(prior.run.result, 'lost');
    assert.ok(prior.run.end < hz * prior.route.looks[2].when);
    const distant = attempt(stride(14.4));
    assert.equal(distant.run.result, 'lost');
    assert.ok(distant.run.end > hz * distant.route.duration, 'Stall still requires closing to within earshot');
    const quick = attempt(presets.close, { pause: 1.05 });
    assert.equal(quick.run.result, 'heard');
    assert.notEqual(quick.route.key, route.key);
    const slow = attempt(presets.late, { pace: .98 });
    assert.equal(slow.run.result, 'heard');
    assert.ok(slow.route.duration > route.duration + 10);
    t.diagnostic('The old corner failure occurred at ' + prior.run.end / hz + ' s.');
});

test('the preview grid matches every line of sight and reproduces the comparison after import', local, t => {
    const { route, run } = attempt(presets.steady);
    if (!route) return t.skip('No eligible clerk in this pack.');
    const { config, field } = drawing(route);
    const localRoute = { ...playbackRoute(route), ground: new Ground(config, field) };
    assert.ok(!localRoute.actor);
    const runs = { test: run, steady: run, close: attempt(presets.close).run, late: attempt(presets.late).run };
    assert.equal(runs.close.result, 'caught');
    assert.equal(runs.late.result, 'lost');
    assert.equal(intervals(route, run).filter(b => b.phase === 'turn').length, 3);
    assert.equal(intervals(route, runs.close).at(-1).phase, 'seen');
    assert.equal(intervals(route, runs.late).at(-1).phase, 'lost');
    assert.deepEqual(importRun(exportRun(route, runs, 'close')).stride, presets.close);
    for (const trial of [runs.steady, runs.close, runs.late]) {
        const seen = new Set();
        for (let i = 0; i <= trial.end; i++) {
            const actual = frame(route, trial, i);
            const preview = frame(localRoute, trial, i);
            assert.ok(actual.cue);
            assert.equal(preview.visible, actual.visible);
            assert.equal(preview.watched, actual.watched);
            assert.equal(preview.slipping, actual.slipping);
            if (actual.clerk.stop) seen.add(actual.clerk.stop);
        }
        if (trial.result === 'heard') assert.deepEqual([...seen], watch.turns);
        assert.equal(frame(route, trial, -20).tick, 0);
        assert.equal(frame(route, trial, trial.end + 5).result, trial.result);
    }
    const saved = JSON.stringify(exportRun(route, runs));
    const { stride, tuning } = importRun(JSON.parse(saved));
    const replay = attempt(stride, tuning);
    assert.equal(replay.route.key, route.key);
    assert.deepEqual(replay.run, run);
    assert.deepEqual(settings(replay.route), tuning);
});

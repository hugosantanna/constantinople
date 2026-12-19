import test from 'node:test';
import assert from 'node:assert/strict';
import { catalog, defaults, inspect, limits, save } from '../index.mjs';
import { batch, outfit, scenario, strategies, trial } from '../simulation.mjs';

test('every level-one test kit is legal, saved normally and independent of the campaign purse', () => {
    for (const build of Object.keys(catalog.builds))
    for (const weapon of ['baton', 'sword', 'staff'])
    for (const armor of [null, 'linen', 'quilted'])
    for (const accessory of [null, 'wraps', 'sash'])
    for (const meal of [null, 'bread', 'figs']) {
        const s = outfit({ build, weapon, armor, accessory, meal });
        assert.deepEqual(s.equipment, { weapon, armor, accessory });
        assert.equal(s.meal, meal);
        assert.equal(s.coins, 3);
        assert.equal(inspect(s).weapon.id, weapon);
        assert.doesNotThrow(() => save(s));
    }
});

test('the lab rejects unknown fighters, mistyped slots, impossible timing and unbounded batches', () => {
    for (const invalid of [
        { strategy: 'toString' }, { encounter: ['leon'] }, { build: 'unknown' },
        { weapon: 'quilted' }, { meal: 'staff' }, { accessory: ['wraps'] }, { armor: 'blue_strip' },
        { seed: NaN }, { seed: 0 }, { seed: 1000000 }, { reaction: '300' },
        { reaction: 1 }, { reaction: 810 }, { jitter: -1 }, { jitter: 400.5 }, { unknown: 1 },
    ]) assert.throws(() => trial(invalid), RangeError);
    for (const count of [0, .5, '50', NaN, 1001]) assert.throws(() => batch({}, {}, count), RangeError);
    assert.throws(() => trial({}, { damage: 2.01 }), RangeError);
});

test('each seed can be replayed alone with exact contact damage, spending ticks and outcome', () => {
    const series = batch({ seed: 999999 }, defaults, 8);
    assert.deepEqual(series, batch({ seed: 999999 }, {}, 8));
    assert.equal(series.rows[1].seed, 7919);
    assert.equal(new Set(series.rows.map(r => r.seed)).size, 8);
    assert.ok(new Set(series.rows.map(r => r.duration)).size > 1);
    for (const [i, row] of series.rows.entries()) {
        const trace = trial({ seed: row.seed }, {}, true);
        const { samples, events, ...score } = trace;
        if (i === 0) assert.deepEqual(trace, row);
        else assert.deepEqual({ ...score, events: [], samples: [] }, row);
        assert.deepEqual(samples[0], [0, row.maxHp, row.enemyMax, row.maxStamina, 2.85]);
        assert.deepEqual(samples.at(-1).slice(0, 3), [row.duration, row.playerHp, row.enemyHp]);
        assert.ok(samples.every(([time], i) => !i || samples[i - 1][0] < time));
        assert.equal(Math.min(...samples.map(frame => frame[3])), row.staminaLow);
        const first = events.find(e => e.type === 'attack' && e.actor === 'player');
        const cost = inspect(outfit()).weapon[first.action].cost;
        assert.equal(samples.find(frame => frame[0] === first.time)[3], row.maxStamina - cost);
        for (const [actor, hp, max] of [['player', row.playerHp, row.maxHp], ['enemy', row.enemyHp, row.enemyMax]]) {
            const damage = events.filter(e => e.type === 'hit' && e.target === actor)
                .reduce((sum, e) => sum + e.damage, 0);
            assert.equal(hp, max - damage);
        }
        assert.equal(events.at(-1).outcome, row.outcome);
    }
});

test('starter balance permits distinct winning reactions and punishes ignoring the tell', () => {
    for (const build of Object.keys(catalog.builds)) {
        const simulate = (encounter, strategy) => batch({ build, encounter, strategy }, {}, 12);
        const lesson = simulate('spar', 'rush');
        const rush = simulate('leon', 'rush');
        const evade = simulate('leon', 'evade');
        const counter = simulate('leon', 'counter');
        const master = simulate('master', 'counter');
        for (const result of [lesson, rush, evade, counter, master]) {
            assert.equal(result.timeouts, 0);
            assert.equal(result.wins + result.losses, result.count);
            assert.ok(result.median >= 3 && result.median < 30, build);
            assert.ok(result.meanHp >= 0 && result.meanHp <= 1);
        }
        assert.ok(lesson.wins >= 10);
        assert.ok(counter.wins >= 9);
        assert.ok(evade.wins >= 6);
        assert.ok(rush.wins < evade.wins);
        assert.ok(master.wins > 0 && master.wins < counter.wins);
    }
});

test('a three-coin decision before Leon can improve sustained guard without changing the rules', () => {
    const config = { build: 'runner', strategy: 'guard' };
    const first = batch(config);
    const prepared = batch({ ...config, accessory: 'wraps', meal: 'bread' });
    assert.ok(prepared.wins > first.wins);
    assert.ok(prepared.meanHp > first.meanHp);
    assert.deepEqual(prepared.rows.map(r => r.seed), first.rows.map(r => r.seed));
});

test('extreme legal tuning yields finite metrics and explicit timeouts', () => {
    const min = Object.fromEntries(Object.entries(limits).map(([key, v]) => [key, v.min]));
    const max = Object.fromEntries(Object.entries(limits).map(([key, v]) => [key, v.max]));
    const slow = { ...min, enemyHealth: 2, staminaCost: 1.6 };
    let timeouts = 0;
    for (const strategy of Object.keys(strategies))
    for (const tuning of [min, max, slow]) {
        const result = batch({ ...scenario, strategy, armor: 'quilted', encounter: 'master' }, tuning, 2);
        timeouts += result.timeouts;
        for (const row of result.rows) {
            assert.ok(row.duration > 0 && row.duration <= 60);
            assert.ok(row.staminaLow >= 0 && row.staminaLow <= row.maxStamina);
            assert.ok(row.playerHp >= 0 && row.playerHp <= row.maxHp);
            assert.ok(row.enemyHp >= 0 && row.enemyHp <= row.enemyMax);
            if (row.outcome === 'timeout') assert.equal(row.duration, 60);
        }
    }
    assert.ok(timeouts > 0);
});

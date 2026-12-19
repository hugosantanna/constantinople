import test from 'node:test';
import assert from 'node:assert/strict';
import {
    createGame, catalog, defaults, limits, validateTuning, inspect, act, apply, advance,
    retune, available, quote, save, load, STAT_CAP, MAX_LEVEL,
} from '../index.mjs';

const doIt = (s, type, id, qty) => {
    const result = act(s, { type, id, qty });
    assert.equal(result.ok, true, type + ' failed (' + result.reason + ')');
    return result.events;
};
const guard = (s, held = true) => act(s, { type: 'guard', held });
const duel = (s, id = 'leon') => doIt(s, 'duel', id);
const grant = (s, delta) => assert.equal(apply(s, delta).ok, true);
const unchanged = (s, action, reason) => {
    const before = save(s);
    assert.deepEqual(action(), { ok: false, reason, events: [] });
    assert.equal(save(s), before);
};
const event = (result, type) => result.events.find(e => e.type === type);

test('all backgrounds start solvent and independent; text and errors are bilingual', () => {
    for (const table of [catalog.builds, catalog.stats, catalog.items, catalog.encounters]) {
        for (const [id, row] of Object.entries(table)) {
            assert.equal(row.id, id);
            for (const lang of ['en', 'pt']) {
                assert.ok(row.name[lang].trim());
                assert.ok(row.description[lang].trim());
            }
        }
    }
    for (const text of Object.values(catalog.messages)) assert.ok(text.en && text.pt);
    for (const id of Object.keys(catalog.builds)) {
        const s = createGame(id), fresh = createGame(id);
        assert.deepEqual(s, load(save(s)));
        assert.equal(s.coins, 3);
        assert.equal(s.inventory[s.equipment.weapon], 1);
        assert.equal(s.hp, inspect(s).maxHp);
        assert.equal(s.stamina, inspect(s).maxStamina);
        doIt(s, 'buy', 'bread');
        assert.equal(fresh.coins, 3);
        assert.equal(fresh.inventory.bread, undefined);
    }
    assert.throws(() => createGame('constructor'), RangeError);
    assert.throws(() => { catalog.items.bread.price = 100; }, TypeError);
});

test('three loaves exhaust the original purse; cancelled actions spend nothing', () => {
    const s = createGame();
    assert.equal(quote(s, 'bread').buy, 1);
    assert.ok(act(s, { type: 'buy', id: 'bread' }, { dryRun: true }).ok);
    assert.deepEqual(s, createGame());
    doIt(s, 'buy', 'bread', 3);
    assert.equal(s.coins, 0);
    assert.equal(available(s, 'bread'), 3);
    unchanged(s, () => act(s, { type: 'buy', id: 'bread' }), 'coins');
    doIt(s, 'use', 'bread');
    assert.equal(s.meal, 'bread');
    assert.equal(s.stamina, inspect(s).maxStamina);
    unchanged(s, () => act(s, { type: 'use', id: 'bread' }), 'fed');
    duel(s);
    advance(s, 1.5);
    doIt(s, 'yield');
    assert.equal(s.meal, null);
    assert.ok(s.stamina <= inspect(s).maxStamina);
    const injured = s.hp;
    doIt(s, 'use', 'bread');
    assert.equal(s.hp, Math.min(inspect(s).maxHp, injured + 32));
    assert.equal(available(s, 'bread'), 1);
});

test('story gates, receipt, expense, item replacement, XP and training commit once', () => {
    const s = createGame('scribe');
    doIt(s, 'buy', 'bread');
    const delta = { key: 'claim_checked', coins: -2, items: { bread: -1, blue_strip: 1 }, xp: 50 };
    const original = save(s);
    const preview = apply(s, delta, { dryRun: true });
    assert.equal(original, save(s));
    const result = apply(s, delta);
    assert.ok(result.ok);
    assert.deepEqual(result.events, preview.events);
    assert.equal(s.inventory.blue_strip, 1);
    assert.equal(s.coins, 0);
    assert.equal(s.inventory.bread, undefined);
    assert.equal(s.level, 2);
    assert.equal(s.points, 1);
    assert.equal(inspect(s).nextXp, 125);
    doIt(s, 'train', 'might');
    assert.equal(s.stats.might, 2);
    assert.equal(s.hp, inspect(s).maxHp);
    const resumed = load(save(s));
    unchanged(resumed, () => apply(resumed, delta), 'claimed');
    unchanged(resumed, () => act(resumed, { type: 'train', id: 'might' }), 'points');
    for (const type of ['stash', 'sell', 'use', 'equip']) {
        unchanged(resumed, () => act(resumed, { type, id: 'blue_strip' }), 'locked');
    }
    grant(resumed, { items: { blue_strip: -1, wax_tablet: 1 }, xp: 75 });
    assert.equal(resumed.points, 1);
    assert.equal(resumed.inventory.wax_tablet, 1);
    assert.equal(resumed.inventory.blue_strip, undefined);
});

test('failed transactions never leak payment, gear, XP or receipt keys', () => {
    const s = createGame();
    for (const [items, reason] of [
        [{ bread: 1, figs: -1 }, 'unavailable'], [{ x: 1 }, 'unknownItem'],
        [{ staff: -1 }, 'equipped'], [{ figs: 2.2 }, 'invalid'], [{ bread: 50 }, 'capacity'],
        [JSON.parse('{"__proto__": 1}'), 'unknownItem'], [{ constructor: 1 }, 'unknownItem'],
    ]) {
        unchanged(s, () => apply(s, { key: 'trial', items, coins: 1, xp: 125 }), reason);
    }
    for (const value of [NaN, Infinity, 2.1, '2', null, 1e21]) {
        unchanged(s, () => apply(s, { coins: value }), 'invalid');
        unchanged(s, () => act(s, { type: 'sell', id: 'figs', qty: value }), 'invalid');
    }
    unchanged(s, () => act(s, { type: 'pay', coins: -3 }), 'invalid');
    unchanged(s, () => act(s, { type: 'grant', items: { linen: -1 } }), 'invalid');
    unchanged(s, () => apply(s, { key: 'trial', coins: -4, items: { bread: 1 } }), 'coins');
    unchanged(s, () => apply(s, { xp: -1 }), 'invalid');
    unchanged(s, () => apply(s, { key: 'too long'.repeat(60) }), 'invalid');
    assert.ok(act(s, { type: 'pay', coins: 3, key: 'trial' }).ok);
    assert.equal(s.coins, 0);
});

test('equipment counts once, excess stock can move, and no gear swap overloads the bag', () => {
    const s = createGame();
    assert.equal(available(s, 'staff'), 0);
    unchanged(s, () => act(s, { type: 'stash', id: 'staff' }), 'equipped');
    unchanged(s, () => act(s, { type: 'unequip', id: 'staff' }), 'weapon');
    grant(s, { items: { staff: 1, sword: 1, sash: 1, wraps: 1 } });
    doIt(s, 'sell', 'staff');
    doIt(s, 'equip', 'sword');
    doIt(s, 'stash', 'staff');
    assert.equal(s.inventory.staff, undefined);
    assert.equal(s.stash.staff, 1);
    doIt(s, 'equip', 'sash');
    grant(s, { items: { bread: 16 } });
    assert.ok(inspect(s).weight > inspect(s).capacity - 3);
    unchanged(s, () => act(s, { type: 'unequip', id: 'sash' }), 'capacity');
    unchanged(s, () => act(s, { type: 'equip', id: 'wraps' }), 'capacity');
    grant(s, { items: { wax_tablet: 1, blue_strip: 1 } });
    doIt(s, 'stash', 'bread', 12);
    doIt(s, 'equip', 'wraps');
    assert.equal(inspect(s).guardCost, .75);
    doIt(s, 'take', 'staff');
    unchanged(s, () => act(s, { type: 'take', id: 'bread', qty: 12 }), 'capacity');
    assert.equal(s.stash.bread, 12);
    assert.deepEqual(load(save(s)), s);
});

test('maximum progression is finite, and haggling cannot create an arbitrage loop', () => {
    for (const build of Object.keys(catalog.builds)) {
        const s = createGame(build);
        grant(s, { xp: 10000 });
        assert.equal(s.level, MAX_LEVEL);
        assert.equal(inspect(s).nextXp, null);
        for (const id of Object.keys(catalog.stats)) {
            while (s.stats[id] < STAT_CAP) doIt(s, 'train', id);
            unchanged(s, () => act(s, { type: 'train', id }), 'maxStat');
        }
        assert.equal(s.points, 0);
        for (const id of Object.keys(catalog.items)) {
            const { buy, sell } = quote(s, id);
            if (buy) assert.ok(buy > sell);
        }
        assert.deepEqual(load(save(s)), s);
    }
});

test('sprinting changes stamina only when moving and uses a recovery threshold', () => {
    const s = createGame();
    advance(s, 1, { sprinting: true, moving: false });
    assert.equal(s.stamina, inspect(s).maxStamina);
    advance(s, 9.2, { sprinting: true });
    assert.equal(s.stamina, 0);
    assert.equal(inspect(s).canSprint, false);
    advance(s, 1);
    assert.ok(s.stamina > 0);
    assert.equal(inspect(s).canSprint, false);
    advance(s, 2);
    assert.equal(inspect(s).canSprint, true);
    advance(s, 10);
    assert.equal(s.stamina, inspect(s).maxStamina);
});

test('combat is an opt-in lock; surrender and defeat keep the player alive and solvent', () => {
    const s = createGame();
    unchanged(s, () => act(s, { type: 'attack' }), 'peaceful');
    duel(s);
    unchanged(s, () => act(s, { type: 'duel', id: 'master' }), 'combat');
    unchanged(s, () => apply(s, { coins: -1 }), 'combat');
    for (const type of ['buy', 'sell', 'equip', 'take', 'use', 'train', 'rest']) {
        unchanged(s, () => act(s, { type, id: 'bread' }), 'combat');
    }
    assert.equal(doIt(s, 'yield').at(-1).outcome, 'yielded');
    duel(s);
    assert.equal(event(advance(s, 30), 'duelEnd').outcome, 'lost');
    assert.equal(s.duel, null);
    assert.ok(s.hp > 0 && s.hp < inspect(s).maxHp);
    assert.equal(s.coins, 3);
    assert.equal(s.xp, 0);
    doIt(s, 'rest');
    assert.equal(s.hp, inspect(s).maxHp);
});

test('one contact per swing, adjudicated against range, visibility and facing at the apex', () => {
    for (const [context, reason] of [
        [{ distance: 1.951 }, 'distance'], [{ lineOfSight: false }, 'obstructed'],
        [{ facing: false }, 'facing'], [{ distance: 1.95 }, null],
    ]) {
        const s = createGame();
        duel(s);
        const [attack] = doIt(s, 'attack');
        assert.equal(attack.contact, .32);
        const start = s.duel.hp;
        advance(s, .31, { distance: 4 });
        assert.equal(s.duel.hp, start);
        assert.equal(inspect(s).player.phase, 'windup');
        const impact = advance(s, .01, context);
        assert.equal(inspect(s).player.phase, 'recovery');
        if (reason) assert.equal(event(impact, 'miss').reason, reason);
        else assert.equal(event(impact, 'hit').damage, 16);
        advance(s, .40);
        assert.equal(s.duel.hp, reason ? start : start - 16);
        assert.equal(inspect(s).player.action, 'idle');
    }
    const s = createGame();
    duel(s);
    advance(s, 1.38);
    const miss = advance(s, .01, { enemyFacing: false });
    assert.equal(event(miss, 'miss').reason, 'facing');
    assert.equal(s.hp, inspect(s).maxHp);
});

test('late guard creates a genuine counter window; holding and rapidly tapping do not', () => {
    for (const method of ['late', 'hold', 'tap']) {
        const s = createGame();
        duel(s);
        advance(s, 1.12);
        if (method !== 'late') guard(s);
        advance(s, .17);
        if (method === 'tap') guard(s, false);
        guard(s);
        const impact = advance(s, .10);
        assert.equal(impact.events[0].type, method === 'late' ? 'parry' : 'block');
        assert.equal(s.hp, inspect(s).maxHp);
        guard(s, false);
        if (method === 'late') {
            assert.equal(inspect(s).player.counter, .85);
            doIt(s, 'heavy');
            const hit = event(advance(s, .6), 'hit');
            assert.equal(hit.counter, true);
            assert.equal(hit.damage, 50);
            assert.equal(inspect(s).player.counter, 0);
        }
    }
});

test('dodging has exposed startup and recovery frames', () => {
    for (const [lead, avoided] of [[.04, false], [.05, true], [.35, true], [.36, false]]) {
        const s = createGame();
        duel(s);
        advance(s, 1.39 - lead);
        doIt(s, 'dodge');
        assert.equal(inspect(s).player.phase, 'dodge');
        const result = advance(s, lead);
        if (avoided) {
            assert.equal(event(result, 'miss').reason, 'evaded');
            assert.equal(event(result, 'miss').refund, 9);
            assert.equal(inspect(s).player.counter, .8);
            assert.deepEqual(load(save(s)), s);
        }
        else assert.equal(event(result, 'hit').damage, 21);
    }
});

test('a guard break drains the defender, and a heavy blow beats a planted staff', () => {
    const s = createGame();
    duel(s);
    guard(s);
    const exchange = advance(s, 25);
    assert.ok(exchange.events.some(e => e.type === 'hit' && e.guardBreak));
    for (const type of ['attack', 'heavy']) {
        const p = createGame();
        duel(p);
        advance(p, 4.22);
        assert.equal(inspect(p).enemy.action, 'guard');
        doIt(p, type);
        const result = advance(p, .60);
        if (type === 'attack') assert.ok(event(result, 'block'));
        else assert.equal(event(result, 'hit').guardBreak, true);
    }
});

test('a short input buffer chains a movement without duplicate spending or hits', () => {
    const s = createGame();
    duel(s, 'spar');
    doIt(s, 'attack');
    advance(s, .59);
    unchanged(s, () => act(s, { type: 'heavy' }), 'busy');
    advance(s, .01);
    const before = s.stamina;
    assert.equal(doIt(s, 'heavy')[0].type, 'buffer');
    assert.equal(s.stamina, before);
    unchanged(s, () => act(s, { type: 'dodge' }), 'busy');
    const copy = load(save(s));
    const result = advance(copy, .12);
    assert.equal(event(result, 'attack').action, 'heavy');
    assert.equal(copy.stamina, before - inspect(copy).weapon.heavy.cost);
    assert.equal(inspect(copy).player.buffered, null);
});

test('a first win pays once even across repeated saves, retries and yielding', () => {
    let s = createGame();
    for (let i = 0; i < 3; i++) {
        doIt(s, 'rest');
        duel(s, 'spar');
        let outcome;
        for (let t = 0; t < 1200 && s.duel; t++) {
            if (!s.duel.player) act(s, { type: 'attack' });
            const result = advance(s, .01);
            if (!s.duel) outcome = event(result, 'duelEnd');
        }
        assert.equal(outcome.outcome, 'won');
        assert.equal(outcome.rewarded, i === 0);
        assert.equal(s.xp, 12);
        assert.equal(s.coins, 4);
        s = load(save(s));
    }
});

test('replaying at 20, 30, 60 and 144 Hz agrees, even across an in-flight save', () => {
    function run(fps) {
        let s = createGame();
        duel(s);
        const events = [];
        for (let frame = 0; frame < 6 * fps; frame++) {
            if (frame === 0) doIt(s, 'heavy');
            if (frame === 2 * fps) doIt(s, 'attack');
            if (frame === 4 * fps) guard(s);
            if (frame === 11) s = load(save(s));
            events.push(...advance(s, 1 / fps).events);
        }
        return { s, events };
    }
    const reference = run(100);
    for (const fps of [20, 30, 60, 144]) assert.deepEqual(run(fps), reference);
});

test('a tuning edit is atomic and visible without rewriting a swing in flight', () => {
    const s = createGame();
    duel(s);
    doIt(s, 'attack');
    advance(s, .1);
    const before = save(s);
    assert.equal(retune(s, { damage: 2, enemyHealth: NaN }).ok, false);
    assert.equal(save(s), before);
    assert.equal(retune(s, { damage: 2, enemyHealth: .5, reach: .8 }).ok, true);
    assert.equal(s.duel.hp, 64);
    assert.equal(inspect(s).player.reach, 1.95);
    const hit = event(advance(s, .22, { distance: 1.90 }), 'hit');
    assert.equal(hit.damage, 16);
    assert.equal(inspect(s).weapon.attack.damage, 32);
    assert.equal(inspect(s).weapon.reach, 1.56);
    assert.deepEqual(load(save(s)), s);
    assert.deepEqual(validateTuning({}).value, defaults);
    for (const [key, range] of Object.entries(limits)) {
        assert.ok(validateTuning({ [key]: range.min }).ok);
        assert.ok(validateTuning({ [key]: range.max }).ok);
        assert.equal(validateTuning({ [key]: range.max + .1 }).ok, false);
    }
});

test('malformed saves and impossible time or position inputs fail without mutating a session', () => {
    const s = createGame();
    duel(s);
    doIt(s, 'heavy');
    for (const patch of [
        { version: 999 }, { hp: -1 }, { points: 1 }, { coins: 1.2 }, { level: 8 }, { stash: { blue_strip: 1 } },
        { inventory: {} }, { inventory: { staff: 1, linen: 1, bread: 99 } }, { extra: true },
        { claimed: ['same', 'same'] }, { tuning: { oops: 1 } }, { stats: { might: 5, agility: 6, insight: 1 } },
        { duel: { ...s.duel, hp: 9999 } }, { duel: { ...s.duel, player: { ...s.duel.player, age: 900 } } },
    ]) assert.throws(() => load(JSON.stringify({ ...s, ...patch })), RangeError);
    for (const dt of [NaN, Infinity, -1, 2e6]) unchanged(s, () => advance(s, dt), 'time');
    for (const ctx of [{ distance: -1 }, { facing: 1 }, { moving: true, sprinting: null }]) {
        unchanged(s, () => advance(s, 1, ctx), 'invalid');
    }
});

test('seeded inputs can be saved at any frame, including guard breaks and live tuning changes', () => {
    let seed = 1150;
    const pick = options => {
        seed = (Math.imul(1664525, seed) + 1013904223) >>> 0;
        return options[Math.floor(seed * options.length / 4294967296)];
    };
    for (const build of Object.keys(catalog.builds)) {
        let s = createGame(build);
        grant(s, { xp: 4000, coins: 500 });
        let fights = 0;
        for (let i = 0; i < 850; i++) {
            const action = s.duel
                ? { type: pick(['attack', 'heavy', 'dodge', 'guard', 'guard']), held: pick([true, false]) }
                : { type: pick(['buy', 'sell', 'use', 'stash', 'take', 'equip', 'unequip', 'train', 'rest', 'duel']) };
            if (!s.duel) {
                if (action.type === 'duel') {
                    action.id = pick(Object.keys(catalog.encounters));
                    fights++;
                } else {
                    const table = action.type === 'train' ? catalog.stats : catalog.items;
                    action.id = pick(Object.keys(table));
                }
            }
            const before = save(s);
            const preview = act(s, action, { dryRun: true });
            assert.equal(save(s), before);
            const result = act(s, action);
            assert.deepEqual(result, preview);
            if (!result.ok) assert.equal(save(s), before);
            if (i % 13 === 0) {
                const key = pick(Object.keys(limits));
                assert.ok(retune(s, { [key]: limits[key][pick(['min', 'value', 'max'])] }).ok);
            }
            const context = { distance: pick([1.1, 1.6, .95, 2.5]), sprinting: pick([true, false]) };
            const dt = pick([1 / 144, .01, .265, 1 / 24, .89]);
            const resumed = load(save(s));
            assert.deepEqual(advance(s, dt, context), advance(resumed, dt, context));
            assert.equal(save(s), save(resumed));
            s = resumed;
        }
        assert.ok(fights > 1);
    }
});

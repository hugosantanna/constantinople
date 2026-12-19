import test from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { act, advance, apply, apprenticeship, catalog, createGame, inspect, load, quote, retune, save } from '../index.mjs';
import { Campaign } from '../../Engine/campaign.mjs';
import { Ground } from '../../Engine/ground.mjs';
import { dress, fitting } from '../../Engine/outfit.mjs';
import { storyData } from '../../Story/index.mjs';
import { validateStory } from '../../Story/validate.mjs';
import { rehearse } from '../../Story/rehearse.mjs';

function command(s, type, id, extra = {}) {
    const check = act(s, { type, id, ...extra });
    assert.ok(check.ok, [type, id, check.reason].join(' '));
    return check.events;
}

function unchanged(s, action, code) {
    const before = save(s);
    assert.deepEqual(action(), { ok: false, reason: code, events: [] });
    assert.equal(save(s), before);
}

function trained(school, specialty, build = 'runner') {
    const s = createGame(build);
    for (const key of ['loaf_order', 'loaf_settlement', 'loaf_weaver']) assert.ok(apply(s, { key }).ok);
    assert.ok(apply(s, { xp: 50 }).ok);
    command(s, 'learn', school);
    if (specialty) command(s, 'learn', specialty);
    return s;
}

test('origin opens one invitation, with localized evidence, but selects no talent', () => {
    const expected = { runner: 'road', porter: 'yard', scribe: 'bench' };
    for (const [build, id] of Object.entries(expected)) {
        const s = createGame(build);
        const en = apprenticeship(s), pt = apprenticeship(s, 'pt');
        assert.equal(en.active, null);
        assert.equal(en.rank, 0);
        assert.equal(en.nextXp, 50);
        assert.equal(en.reset.ok, false);
        assert.deepEqual(en.schools.filter(row => row.unlocked).map(row => row.id), [id]);
        assert.deepEqual(en.schools.filter(row => row.ok).map(row => row.id), [id]);
        for (const [i, school] of en.schools.entries()) {
            assert.notEqual(school.name, pt.schools[i].name);
            assert.notEqual(school.unlock, pt.schools[i].unlock);
            assert.notEqual(school.description, pt.schools[i].description);
            assert.equal(school.specialties.length, 2);
            for (const [j, child] of school.specialties.entries()) {
                const local = pt.schools[i].specialties[j];
                assert.ok(!child.ok && child.reason && local.reason);
                for (const key of ['name', 'description', 'reason']) assert.notEqual(child[key], local[key]);
            }
        }
        assert.deepEqual(s, createGame(build));
    }
});

test('every peaceful ending admits all three schools and grants enough XP for a specialty', () => {
    const { paths } = validateStory(storyData);
    for (const id of Object.keys(storyData.endings)) {
        const path = paths['#' + id];
        assert.ok(path.every(step => !step.startsWith('@/')));
        for (const build of Object.keys(catalog.builds)) {
            const { game, blocked } = rehearse(path, { build });
            assert.equal(blocked, null);
            const points = game.points;
            for (const school of apprenticeship(game).schools) {
                assert.ok(school.ok);
                command(game, 'learn', school.id);
                command(game, 'learn', school.specialties[0].id);
                assert.equal(game.points, points);
                command(game, 'unlearn');
            }
        }
    }
    for (const [key, id] of [
        ['duel:spar', 'yard'], ['duel:master', 'yard'], ['duel:leon', 'yard'],
        ['market:fourth:accept', 'road'], ['market:fourth:fee', 'bench'],
        ['market:fourth:sash', 'bench'], ['market:fourth:lesson', 'bench'],
        ['district.quay.witness.oven.read.known', 'bench'],
        ['district.quay.thumb.shut.direct.quiet', 'bench'],
        ['district.quay.thread.round.heard.quiet', 'bench'],
    ]) {
        const s = createGame(id === 'road' ? 'scribe' : 'runner');
        unchanged(s, () => act(s, { type: 'learn', id }), 'schoolLocked');
        assert.ok(apply(s, { key }).ok);
        command(s, 'learn', id);
    }
});

test('branches, XP threshold, reset, combat and preview have a single authoritative decision', () => {
    const s = createGame();
    for (const id of [null, '', 0, 'constructor', 'toString', ['road'], {}]) {
        unchanged(s, () => act(s, { type: 'learn', id }), 'invalid');
    }
    unchanged(s, () => act(s, { type: 'learn', id: 'slip' }), 'schoolFirst');
    unchanged(s, () => act(s, { type: 'unlearn' }), 'noSchool');
    apply(s, { xp: 49, key: 'loaf_settlement' });
    command(s, 'learn', 'road');
    unchanged(s, () => act(s, { type: 'learn', id: 'road' }), 'learned');
    unchanged(s, () => act(s, { type: 'learn', id: 'slip' }), 'specialtyXp');
    unchanged(s, () => act(s, { type: 'learn', id: 'yard' }), 'leaveSchool');
    apply(s, { xp: 1 });
    const before = save(s);
    const preview = act(s, { type: 'learn', id: 'slip' }, { dryRun: true });
    assert.equal(save(s), before);
    assert.deepEqual(command(s, 'learn', 'slip'), preview.events);
    assert.equal(apprenticeship(s).rank, 2);
    assert.equal(apprenticeship(s).active, 'slip');
    assert.equal(apprenticeship(s).nextXp, null);
    assert.equal(s.points, 1);
    unchanged(s, () => act(s, { type: 'learn', id: 'relay' }), 'leaveSchool');
    command(s, 'duel', 'leon');
    assert.ok(apprenticeship(s).schools.every(row => !row.ok));
    for (const type of ['learn', 'unlearn']) unchanged(s, () => act(s, { type, id: 'relay' }), 'combat');
    command(s, 'yield');
    command(s, 'unlearn');
    command(s, 'learn', 'yard');
    command(s, 'learn', 'drive');
    assert.equal(s.points, 1);
    command(s, 'train', 'might');
    assert.equal(s.points, 0);
    assert.deepEqual(load(save(s)).talents, ['yard', 'drive']);
});

test('a single bench discount survives sales, retries, dress previews, changing schools and saving', () => {
    const s = trained('bench', 'grip');
    const accepted = { type: 'buy', id: 'sword', qty: 2 };
    const price = quote(s, 'sword').buy;
    assert.equal(price, 5);
    unchanged(s, () => act(s, accepted), 'coins');
    apply(s, { coins: 100, items: { bread: 14 } });
    unchanged(s, () => act(s, accepted), 'capacity');
    command(s, 'stash', 'bread', { qty: 14 });
    const prior = save(s), start = s.coins;
    const preview = act(s, accepted, { dryRun: true });
    assert.ok(preview.ok);
    assert.equal(save(s), prior);
    assert.deepEqual(act(s, accepted), preview);
    assert.equal(s.coins, start - 11);
    assert.equal(quote(s, 'sword').buy, 6);
    assert.equal(quote(s, 'quilted').buy, 5);
    const bought = save(s);
    const previewKit = fitting(s, { weapon: 'sword' });
    assert.ok(previewKit.ok);
    assert.equal(previewKit.game.equipment.weapon, 'sword');
    assert.equal(quote(previewKit.game, 'quilted').buy, 5);
    assert.equal(save(s), bought);
    const resumed = load(save(s));
    command(resumed, 'sell', 'sword', { qty: 2 });
    for (const id of ['yard', 'bench', 'road', 'bench']) {
        command(resumed, 'unlearn');
        command(resumed, 'learn', id);
        assert.equal(quote(resumed, 'sword').buy, 6);
        assert.equal(quote(resumed, 'quilted').buy, 5);
    }
    assert.equal(resumed.coins, start - 5);
    assert.equal(resumed.claimed.filter(k => k.startsWith('apprentice:')).length, 1);
});

test('only the first actual saving counts, including bulk purchases from a high-Insight background', () => {
    const s = trained('bench', null, 'scribe');
    apply(s, { coins: 50 });
    const earned = save(s), bench = game => apprenticeship(game).schools.find(school => school.id === 'bench');
    const before = bench(s).description;
    assert.equal(quote(s, 'baton').buy, 2);
    for (const id of ['baton', 'bread', 'wraps', 'linen']) {
        command(s, 'buy', id);
        assert.equal(bench(s).description, before);
    }
    assert.equal(quote(s, 'sword').buy, 4);
    const event = command(s, 'buy', 'sword', { qty: 2 }).at(-1);
    assert.deepEqual(event, { type: 'buy', id: 'sword', qty: 2, price: 4, total: 9 });
    assert.notEqual(bench(s).description, before);
    assert.equal(quote(s, 'sword').buy, 5);
    assert.equal(quote(s, 'quilted').buy, 4);
    const full = load(earned);
    full.claimed = Array.from({ length: 4096 }, (_, i) => 'example-' + i);
    unchanged(full, () => act(full, { type: 'buy', id: 'sword' }), 'full');
    assert.equal(quote(full, 'sword').buy, 4);
});

test('no background, Insight rank or school swap turns trade, food, stash or a fitting into a free gain', () => {
    for (const build of Object.keys(catalog.builds)) {
        const template = trained('bench', 'ration', build);
        apply(template, { coins: 80, xp: 10000 });
        command(template, 'buy', 'bread');
        command(template, 'use', 'bread');
        advance(template, 2, { sprinting: true });
        for (;;) {
            for (const item of Object.values(catalog.items)) {
                const s = load(save(template));
                const before = s.coins, pack = { ...s.inventory }, views = [s.hp, s.stamina, s.meal, s.points];
                const { buy, sell } = quote(s, item.id);
                if (!buy) continue;
                assert.ok(buy > sell && buy > 0);
                command(s, 'buy', item.id);
                command(s, 'stash', item.id);
                command(s, 'take', item.id);
                command(s, 'unlearn');
                command(s, 'learn', 'road');
                command(s, 'learn', 'slip');
                assert.deepEqual([s.hp, s.stamina, s.meal, s.points], views);
                assert.equal(quote(s, item.id).sell, sell);
                if (!sell) continue;
                command(s, 'sell', item.id);
                assert.deepEqual(s.inventory, pack);
                assert.equal(s.coins, before - buy + sell);
                assert.ok(s.coins < before);
            }
            if (template.stats.insight === 6) break;
            command(template, 'train', 'insight');
        }
    }
});

test('relay improves a laden journey, with a real recovery delay and unchanged capacity', () => {
    const s = trained('road', 'relay');
    apply(s, { items: { bread: 14 } });
    const plain = load(save(s));
    command(plain, 'unlearn');
    const base = inspect(plain), active = inspect(s);
    assert.ok(active.speed > base.speed && active.sprintSpeed > base.sprintSpeed);
    assert.ok(active.sprintCost < base.sprintCost && active.capacity === base.capacity);
    advance(s, 2, { sprinting: true });
    const after = s.stamina;
    advance(s, .76);
    assert.equal(s.stamina, after);
    advance(s, .01);
    assert.ok(s.stamina > after);
    const stock = save(s);
    command(s, 'unlearn');
    assert.equal(inspect(s).speed, base.speed);
    command(s, 'learn', 'road');
    command(s, 'learn', 'relay');
    assert.equal(save(s), stock);
});

test('a meal changes recovery, never a resource refill from switching lessons', () => {
    const s = trained('bench', 'ration');
    const basic = createGame();
    assert.equal(inspect(s).regen, inspect(basic).regen - 2);
    command(s, 'buy', 'figs');
    command(s, 'use', 'figs');
    assert.equal(inspect(s).regen, inspect(basic).regen + 8);
    command(s, 'duel', 'spar');
    command(s, 'attack');
    advance(s, .86);
    const before = s.stamina;
    advance(s, .1);
    assert.ok(Math.abs(s.stamina - before - 2.68) < .0001);
    command(s, 'yield');
    assert.equal(s.meal, null);
    assert.equal(inspect(s).regen, inspect(basic).regen - 2);
    assert.equal(s.inventory.figs, undefined);
});

test('timed defenses alter counters and refunds at contact only, including after a mid-parry save', () => {
    for (const [skill, quick, heavy] of [['riposte', 31, 40], ['drive', 19, 61]]) {
        for (const [type, damage] of [['attack', quick], ['heavy', heavy]]) {
            let s = trained('yard', skill);
            command(s, 'duel', 'leon');
            advance(s, 1.28);
            command(s, 'guard', null, { held: true });
            advance(s, .11);
            s = load(save(s));
            assert.equal(inspect(s).player.counter, .95);
            assert.equal(inspect(s).weapon[type].counterDamage, damage);
            command(s, 'guard', null, { held: false });
            command(s, type);
            assert.ok(retune(s, { damage: 2 }).ok);
            const events = advance(s, .60).events;
            assert.equal(events.find(e => e.type === 'hit').damage, damage);
        }
    }
    for (const distance of [1, 3]) {
        const s = trained('road', 'slip');
        command(s, 'duel', 'leon');
        advance(s, 1.19);
        command(s, 'dodge');
        const stamina = s.stamina;
        retune(s, { staminaCost: 1.55 });
        const miss = advance(s, .20, { distance }).events.find(e => e.type === 'miss');
        const refund = distance === 1 ? 17 : 0;
        assert.equal(miss.refund ?? 0, refund);
        assert.equal(s.stamina, stamina + refund);
    }
});

test('steady grip spends less on an early block and demands a more precise parry', () => {
    for (const [lead, expected] of [[.50, ['block', 'block']], [.14, ['parry', 'block']], [.09, ['parry', 'parry']]]) {
        const results = [null, 'grip'].map(child => {
            const s = trained('bench', child);
            command(s, 'duel', 'leon');
            advance(s, 1.39 - lead);
            command(s, 'guard', null, { held: true });
            return advance(s, lead).events[0];
        });
        assert.deepEqual(results.map(e => e.type), expected);
        if (lead === .50) assert.ok(results[1].cost < results[0].cost);
    }
});

// This recipe reconstructs the pre-apprenticeship field set without retaining
// a user's save. The enclosing campaign slot keeps its own version number.
function legacy(game) {
    const keys = [
        'build', 'stats', 'hp', 'stamina', 'coins', 'xp', 'level', 'points',
        'inventory', 'stash', 'equipment', 'meal', 'claimed', 'duel', 'tuning',
        'fraction', 'fatigue', 'winded',
    ];
    return { version: 1, ...Object.fromEntries(keys.map(k => [k, structuredClone(game[k])])) };
}

test('both save formats reject fabricated tiers, incompatible receipts, damaged stats and unknown keys', () => {
    const v2 = createGame(), v1 = legacy(v2);
    for (const value of [v1, JSON.stringify(v1), v2, JSON.stringify(v2)]) assert.deepEqual(load(value), v2);
    const original = structuredClone(v1);
    command(load(v1), 'learn', 'road');
    assert.deepEqual(v1, original);
    for (const talents of [
        null, 'road', ['unknown'], ['constructor'], ['yard'], ['bench'], ['relay'],
        ['road', 'relay'], ['road', 'drive'], ['road', 'road'], ['road', 'slip', 'relay'],
    ]) assert.throws(() => load({ ...v2, talents }), RangeError);
    for (const saved of [v1, v2]) for (const patch of [
        { version: 3 }, { hp: 0 }, { hp: NaN }, { equipment: {} }, { extra: true },
        { stats: { ...saved.stats, insight: 5 } }, { claimed: [null] },
    ]) assert.throws(() => load({ ...saved, ...patch }), RangeError);
    assert.throws(() => load({ ...v1, talents: [] }), RangeError);
    assert.throws(() => load({ ...v1, version: 2 }), RangeError);
    assert.throws(() => load({ ...trained('yard', 'drive'), claimed: [] }), RangeError);
    assert.throws(() => load({ ...trained('yard', 'drive'), talents: ['yard', 'slip'] }), RangeError);
    assert.throws(() => load({ ...trained('bench', 'grip'), claimed: ['district.quay.'] }), RangeError);
});

const root = new URL('../../../../Work/Chronicle/District/', import.meta.url);
const cached = key => gunzipSync(readFileSync(new URL(key + '.gz', root)));
test('a v1 campaign envelope resumes a live swing, then saves and reloads a dressed apprentice', {
    skip: !existsSync(new URL('district.json.gz', root)) && 'Prepare the district to test migration in play',
}, () => {
    const data = JSON.parse(cached('district.json')), nav = cached(data.navigation.path);
    const ground = new Ground(data.navigation, new Int16Array(nav.buffer, nav.byteOffset, nav.length / 2));
    const world = { data, ground };
    for (const build of Object.keys(catalog.builds)) {
        const c = new Campaign({ ...world, build });
        assert.ok(c.action({ type: 'duel', id: 'spar' }).ok);
        c.action({ type: 'heavy' });
        c.step(.213);
        const envelope = JSON.parse(c.encode());
        envelope.game = legacy(c.game);
        const restored = new Campaign({ ...world, saved: JSON.stringify(envelope) });
        assert.equal(restored.game.version, 2);
        assert.deepEqual(restored.game.talents, []);
        assert.deepEqual(restored.game.duel, c.game.duel);
        c.step(.1);
        restored.step(.1);
        assert.deepEqual(restored.game, c.game);
        restored.action({ type: 'yield' });
        apply(restored.game, { xp: 50 });
        const school = apprenticeship(restored.game).schools.find(row => row.unlocked);
        assert.ok(restored.action({ type: 'learn', id: school.id }).ok);
        assert.ok(restored.action({ type: 'learn', id: school.specialties[0].id }).ok);
        assert.ok(dress(restored, { armor: 'linen' }, 'cypress').ok);
        const updated = JSON.parse(restored.encode());
        assert.equal(updated.version, 1);
        assert.equal(updated.game.version, 2);
        const next = new Campaign({ ...world, saved: updated });
        assert.deepEqual(next.game, restored.game);
        assert.equal(next.cloth, 'cypress');
    }
});

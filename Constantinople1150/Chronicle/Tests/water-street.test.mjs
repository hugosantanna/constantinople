// Exercise actual route anchors, nearby ranking, earlier receipts and
// Campaign.encode. The isolated rehearsal and its audio have separate tests.
import test from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { Campaign } from '../Engine/campaign.mjs';
import { distance, Ground } from '../Engine/ground.mjs';
import { waterTrial } from '../Engine/water-practice.mjs';
import { waterSites } from '../Story/water.mjs';
import { journeyLabel } from '../Story/journey-label.mjs';
import { apply } from '../Systems/index.mjs';

const folder = new URL('../../../Work/Chronicle/District/', import.meta.url);
const read = key => gunzipSync(readFileSync(new URL(key + '.gz', folder)));
let world;
if (existsSync(new URL('district.json.gz', folder))) {
    const data = JSON.parse(read('district.json'));
    const grid = read(data.navigation.path);
    world = { data, ground: new Ground(data.navigation, new Int16Array(grid.buffer, grid.byteOffset, grid.length / 2)) };
}
const ready = { skip: !world && 'Prepare the district cache.' };
const record = c => JSON.parse(c.encode());
const trial = (at = 'offer', ending = 'third', emit) => waterTrial(world, new URLSearchParams({ at, ending }), emit);
const open = (saved, emit) => new Campaign({ ...world, saved, emit });
const paid = c => c.game.claimed.filter(key => key.startsWith('district.water.'));
function reducedPack(c) {
    const { data } = world;
    const routes = { ...data.routes, WellHouse: { ...data.routes.WellHouse, Colonnade: null } };
    return new Campaign({ ...world, data: { ...data, routes }, saved: record(c) });
}

function walk(c, site) {
    assert.ok(c.follow(site), 'No route to ' + site.id);
    for (let step = 0; c.guide && step < 2400; step++) c.step(.04);
    assert.equal(c.guide, null);
    assert.equal(c.nearby()?.id, site.id);
    assert.ok(distance(c.player, site) < (site.kind === 'water' ? .08 : 1.66));
}

function answer(c, id) {
    const site = c.sites[c.water.target];
    const line = c.askWater(site);
    assert.ok(line?.choices.some(v => v.id === id), c.water.phase + ' / ' + id);
    if (site.kind === 'water') assert.deepEqual(c.speak(site.id), line);
    const result = c.choose(line.node, id);
    assert.ok(result.ok && result.water, id);
    assert.equal(c.choose(line.node, id).ok, false);
    return result;
}

test('Street details stay hidden until the letters are settled. An older slot can ask at the well', ready, () => {
    const before = new Campaign(world);
    assert.equal(before.waterLead, null);
    for (const id of Object.keys(waterSites)) {
        const site = before.sites[id];
        assert.ok(site.offstage);
        assert.equal(before.plan(site), null);
        assert.equal(before.travel(site), false);
        assert.equal(before.speak(id), null);
    }
    const older = record(trial());
    delete older.water;
    const c = open(older);
    assert.equal(c.waterLead.target, 'well');
    const first = c.askWater(c.sites.well);
    assert.equal(first.phase, 'offer');
    assert.equal(c.askWater(c.sites.leon), null);
    assert.ok(c.travel(c.sites.leon));
    assert.equal(c.choose(first.node, 'ask').ok, false);
    assert.equal(c.water.serialize(), null);
    assert.ok(c.travel(c.sites.well));
    answer(c, 'wait');
    assert.equal(c.water.serialize(), null);
    answer(c, 'ask');
    assert.equal(c.waterLead.phase, 'arch');
    assert.equal(c.askWater(c.sites.water_arch), null);
    assert.equal(c.speak('water_arch'), null);
});

test('Every stop admits a close approach. Old actor actions stay separate from the inquiry', ready, () => {
    const stops = { offer: 'well', arch: 'water_arch', clue: 'water_gap', lift: 'water_pan',
        terms: 'leon', carry: 'water_pan' };
    for (const [phase, target] of Object.entries(stops)) {
        const c = trial(phase, 'mornings');
        assert.equal(c.waterLead.phase, phase);
        assert.equal(c.nearby()?.id, target);
        assert.equal(c.askWater(c.nearby()).node.split('.')[1], phase);
        for (const id of Object.keys(waterSites)) {
            assert.equal(c.sites[id].offstage, id !== target);
            if (id !== target) assert.equal(c.plan(c.sites[id]), null);
        }
        if (target === 'well' || target === 'leon')
            assert.ok(!c.speak(target)?.node.startsWith('water.'));
        if (phase === 'arch') assert.equal(c.speak(target).cue.kind, 'arch');
        if (phase === 'carry') assert.equal(c.carryingCup, false);
    }
});

test('Walk to every marker, retry after a dry lift and finish on foot with a reload after every choice', ready, () => {
    const events = [];
    const emit = event => events.push(event);
    let c = trial('offer', 'supper', emit);
    const original = record(c);
    for (const id of 'ask follow tap right leave test left carry fill give'.split(' ')) {
        const site = c.sites[c.water.target];
        if (id !== 'ask') assert.equal(c.goal?.id, site.id);
        const before = c.water.serialize();
        if (c.nearby() !== site) walk(c, site);
        assert.deepEqual(c.water.serialize(), before, 'The guide must never choose for the player');
        if (id === 'fill') c.weaponDrawn = true;
        const result = answer(c, id);
        if (id === 'right') assert.equal(result.cue.leaks, false);
        if (id === 'left') assert.equal(result.cue.leaks, true);
        if (id === 'fill') {
            assert.equal(result.cue.kind, 'pour');
            assert.equal(c.weaponDrawn, false);
        }
        const snapshot = record(c);
        c = open(snapshot, emit);
        assert.deepEqual(c.water.serialize(), snapshot.water);
        assert.equal(c.carryingCup, id === 'fill');
        if (id === 'fill') {
            assert.equal(c.mustWalk, true);
            assert.equal(c.travel(c.sites.well), false);
            assert.equal(c.practise(), false);
            assert.equal(c.bout('spar').ok, false);
            assert.equal(c.speak('irene'), null);
            assert.ok(!c.choose(c.knock.talk('irene').node, 'round').ok);
            assert.equal(c.knock.complete, true);
            assert.equal(c.movePlayer(.04, { ahead: 1, sprint: true }), false);
        }
    }
    assert.equal(c.waterLead.ending, 'carry');
    assert.equal(c.water.outcome.hand, 'both');
    assert.equal(c.mustWalk, false);
    assert.equal(c.travel(c.sites.loom), true);
    assert.equal(c.game.coins, original.game.coins);
    assert.deepEqual(paid(c), []);
    assert.deepEqual(record(c).knock, original.knock);
    assert.equal(events.filter(e => e.type === 'journal' && e.id === 'water.done').length, 1);
});

test('Payment survives a street reload once. The account can also close publicly or by Leon’s third walk', ready, () => {
    for (const id of ['buy', 'repair', 'return']) {
        const c = trial('terms', 'chorus');
        const start = c.game.coins, xp = c.game.xp;
        const bargain = answer(c, id);
        assert.equal(bargain.next, 'well');
        const saved = record(c);
        const loaded = open(saved);
        assert.equal(loaded.game.coins, start - Number(id === 'buy'));
        assert.equal(loaded.game.xp, xp);
        assert.deepEqual(paid(loaded), id === 'buy' ? ['district.water.cup'] : []);
        assert.ok(loaded.travel(loaded.sites.well));
        answer(loaded, 'account');
        assert.equal(open(record(loaded)).water.outcome.id, id);
        if (id === 'buy') {
            delete saved.water;
            assert.throws(() => open(saved), /water chapter or payment/);
        }
    }
    const empty = trial('terms');
    const original = empty.askWater(empty.sites.leon);
    assert.ok(apply(empty.game, { coins: -empty.game.coins }).ok);
    assert.equal(empty.choose(original.node, 'buy').ok, false);
    answer(empty, 'carry');
    assert.equal(empty.waterLead.target, 'water_pan');
});

test('A reduced route pack keeps earlier play available and a complete pack can restore the cup', ready, () => {
    const c = trial('carry');
    answer(c, 'fill');
    const reduced = reducedPack(c);
    assert.equal(reduced.waterLead, null);
    assert.equal(reduced.sites.water_pan, undefined);
    assert.equal(reduced.mustWalk, false);
    assert.ok(reduced.travel(reduced.sites.loom));
    const restored = open(record(reduced));
    assert.equal(restored.carryingCup, true);
    walk(restored, restored.sites.well);
    answer(restored, 'give');
    assert.equal(restored.water.outcome.id, 'carry');
});

test('A letter or a bout already started in a reduced pack can finish before resuming delivery', ready, () => {
    const c = trial('carry');
    answer(c, 'fill');
    for (const activity of ['bout', 'letter']) {
        const reduced = reducedPack(c);
        if (activity === 'bout') {
            assert.ok(reduced.travel(reduced.sites.leon));
            assert.ok(reduced.bout('spar').ok);
        } else {
            assert.ok(reduced.travel(reduced.sites.irene));
            assert.ok(reduced.choose(reduced.speak('irene').node, 'round').ok);
        }
        const resumed = open(record(reduced));
        assert.equal(resumed.carryingCup, false);
        assert.match(journeyLabel(record(resumed)), /^The Third Knock · /);
        assert.equal(resumed.askWater(resumed.sites.well), null);
        if (activity === 'bout') assert.ok(resumed.action({ type: 'yield' }).ok);
        else assert.ok(resumed.choose(resumed.speak('irene').node, 'enough').ok);
        assert.equal(resumed.carryingCup, true);
        assert.equal(journeyLabel(record(resumed), 'pt'), 'A segunda alça · Levando a caneca');
        assert.equal(resumed.waterLead.target, 'well');
        assert.equal(resumed.mustWalk, true);
    }
});

test('Only a validated open question replaces the last letter subtitle', ready, () => {
    const c = trial('offer', 'chorus');
    const prior = record(c);
    const title = journeyLabel(prior);
    assert.equal(title, 'The Third Knock · The square replies');
    for (const phase of ['arch', 'clue', 'lift', 'terms', 'carry']) {
        const row = record(trial(phase, 'chorus'));
        const raw = JSON.stringify(row);
        assert.match(journeyLabel(row), /^The Second Handle · /);
        assert.match(journeyLabel(raw, 'pt-BR'), /^A segunda alça · /);
        assert.equal(JSON.stringify(row), raw);
    }
    const terms = trial('terms', 'chorus');
    const water = record(terms).water;
    for (const bad of [{ receipt: 'other' }, { choice: 'buy' }, { letter: 'threshold' },
        { phase: 'carry', choice: 'repair' }, { phase: '<span>' }, { cue: 'tap' }]) {
        const saved = { ...prior, water: { ...water, ...bad } };
        assert.equal(journeyLabel(saved), title);
        const recovered = open(saved);
        assert.equal(recovered.water.damaged, true);
        assert.deepEqual(record(recovered).knock, prior.knock);
    }
    answer(terms, 'buy');
    const paid = record(terms);
    assert.equal(journeyLabel(paid), 'The Second Handle · A cup paid for');
    assert.equal(journeyLabel(paid, 'pt'), 'A segunda alça · Caneca comprada');
    for (const bad of [{ water: null }, { game: prior.game }, { knock: null }, { table: null },
        { water: { ...paid.water, receipt: 'other' } }, { water: { ...paid.water, choice: 'carry' } },
        { game: { ...paid.game, claimed: [...paid.game.claimed, 'district.water.spoof'] } }]) {
        const incompatible = { ...paid, ...bad };
        const raw = JSON.stringify(incompatible);
        assert.equal(journeyLabel(incompatible), null);
        assert.equal(journeyLabel(raw, 'pt-BR'), null);
        assert.throws(() => open(incompatible));
        assert.equal(JSON.stringify(incompatible), raw);
    }
    assert.ok(terms.travel(terms.sites.well));
    answer(terms, 'account');
    assert.equal(journeyLabel(record(terms)), title);
});

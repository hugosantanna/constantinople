import test from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { createGame, apply, act, save, load } from '../index.mjs';
import { marketAct, marketView, marketSites, vesselGrams } from '../market.mjs';
import { Ground, distance } from '../../Engine/ground.mjs';

test('all fifteen packing positions are reachable and exactly one balances the seven pieces', () => {
    const game = createGame('scribe');
    assert.ok(marketAct(game, 'potter', 'accept').ok);
    const queue = new Set([0]), original = save(game), solutions = [];
    for (const state of queue) {
        const view = marketView(game, 'scale', 'en', state);
        const pt = marketView(game, 'scale', 'pt', state);
        assert.notEqual(view.text, pt.text);
        const { left, right, balanced } = view.load;
        assert.equal(left.grams + right.grams, 2400);
        assert.equal(left.cups + right.cups, 4);
        assert.equal(left.bowls + right.bowls, 2);
        assert.equal(left.jugs, 1);
        if (balanced) solutions.push(state);
        for (const option of view.actions) {
            assert.ok(option.ok);
            if (['hire', 'pack'].includes(option.id)) continue;
            const result = marketAct(game, 'scale', option.id, state);
            assert.ok(result.ok);
            queue.add(result.packing);
        }
        assert.equal(save(game), original);
        assert.equal(marketAct(game, 'scale', 'pack', state, { dryRun: true }).ok, balanced);
    }
    assert.equal(queue.size, 15);
    assert.deepEqual(solutions, [12]);
    assert.equal(save(game), original);
});

test('agreements survive reloads, rewards exclude each other and no route requires money or space', () => {
    for (const option of ['fee', 'sash', 'lesson']) for (const method of ['pack', 'hire']) {
        let s = createGame();
        assert.ok(apply(s, { coins: method === 'pack' ? -3 : -2, items: { blue_strip: 1 } }).ok);
        assert.equal(marketAct(s, 'table', option).ok, false);
        assert.ok(marketAct(s, { id: 'potter' }, 'accept').ok);
        s = load(save(s));
        assert.equal(marketView(s, 'potter').next, 'scale');
        assert.equal(marketAct(s, 'scale', 'hire', 0, { dryRun: true }).ok, method === 'hire');
        assert.ok(marketAct(s, 'scale', method, method === 'pack' ? 12 : 0).ok);
        s = load(save(s));
        assert.equal(s.coins, 0);
        assert.ok(marketAct(s, 'table', option).ok);
        assert.equal(s.coins, option === 'fee' ? 2 : 0);
        assert.equal(s.inventory.sash ?? 0, option === 'sash' ? 1 : 0);
        assert.equal(s.inventory.blue_strip, 1);
        assert.equal(s.xp, (method === 'pack' ? 5 : 0) + (option === 'lesson' ? 30 : 15));
        const end = load(save(s));
        assert.ok(marketView(end, 'potter').done);
        for (const id of ['fee', 'sash', 'lesson']) assert.equal(marketAct(end, 'table', id).ok, false);
        assert.deepEqual(s, end);
    }
});

test('wrong site, incomplete work, full packs and combat do not spend coins or consume a receipt', () => {
    const s = createGame('scribe');
    assert.ok(apply(s, { items: { figs: 32 } }).ok);
    assert.ok(marketAct(s, 'potter', 'accept').ok);
    const before = save(s);
    for (const [site, action, pos] of [['scale', 'pack', 3], ['scale', 'hire', -1], ['table', 'fee', 0],
        ['invalid', 'accept', 0], ['scale', 'constructor', 0]]) {
        assert.equal(marketAct(s, site, action, pos).ok, false);
        assert.equal(save(s), before);
    }
    assert.ok(act(s, { type: 'duel', id: 'leon' }).ok);
    assert.equal(marketAct(s, 'scale', 'hire').reason, 'combat');
    assert.ok(act(s, { type: 'yield' }).ok);
    assert.ok(marketAct(s, 'scale', 'pack', 12).ok);
    assert.equal(marketAct(s, 'table', 'sash').reason, 'capacity');
    assert.ok(marketAct(s, 'table', 'lesson').ok);
    assert.throws(() => marketView({ ...s, claimed: s.claimed.slice(1) }, 'potter'), RangeError);
});

test('household display matching requires complete, distinct clusters and the original mass profiles', () => {
    const types = { CookingPot: {}, Balance: {}, Weight_Bronze: {}, Stool: {} };
    for (const [kind, g] of Object.entries(vesselGrams)) types[kind] = { kg: g / 1000 };
    const places = [];
    for (const [group, x, kinds] of [
        ['a', 5, ['CookingPot', 'Jug', 'Cup', 'Bowl']],
        ['b', 12, ['Balance', 'Weight_Bronze']],
        ['c', 18, ['Bowl', 'Cup', 'Stool']],
    ]) {
        for (const [i, kind] of kinds.entries()) places.push({
            id: group + '_' + i, group, kind, at: [x + i * .3, 5, kind === 'Stool' ? .07 : .72], yaw: 0,
        });
    }
    const world = { routes: { WalkFilm: { Road: [0, 0, 0] } }, wares: { version: 1, types, places } };
    const ground = { nearest: () => ({ x: 0, y: 0 }), height: () => 0, trace: () => 1, path: () => [{}] };
    const sites = marketSites(world, ground);
    assert.equal(sites.potter.source, 'wares');
    assert.equal(sites.scale.objects[0].kind, 'Balance');
    assert.equal(sites.table.objects[0].id, 'c_0');
    world.wares.places.reverse();
    assert.deepEqual(marketSites(world, ground), sites);
    const townsquare = {
        ...world, routes: { ...world.routes, WellHouse: { Food: [-173,169,.1] } },
        models: Object.fromEntries(Object.entries({
            DishUpCat: [-172.46,113.90,.50], Bowl: [-172.81,114.35,.50], Pitcher: [-172.68,113.56,.50],
            TrayBalance: [-167.62,137.86,.54], NestedWeights: [-168.19,137.95,.54],
            Jug: [-172.42,169.40,.32], DishBird: [-172.74,169.33,.32]
        }).map(([id, at]) => [id, {instances: [[...at, 0]]}]))
    };
    // The family table sits .32 above datum with the pavement below it.
    const surveyed = { ...ground, height: (x) => x < 0 ? -.45 : 0 };
    const known = marketSites(townsquare, surveyed);
    assert.deepEqual(Object.values(known).map(s => s.source), ['models','models','models']);
    assert.equal(known.scale.objects[0].kind, 'TrayBalance');
    assert.deepEqual(marketSites(townsquare, surveyed, {household:true}), sites);
    const unpaired = { ...townsquare, models: { ...townsquare.models, NestedWeights:null } };
    assert.equal(marketSites(unpaired, surveyed).scale.source, 'wares');
    types.Cup.kg = .18;
    assert.equal(marketSites(world, ground), null);
    assert.equal(marketSites(townsquare, surveyed, {household:true}), null);
    assert.deepEqual(marketSites(townsquare, surveyed), known);
});

const root = new URL('../../../../Work/Chronicle/District/', import.meta.url);
const cached = name => gunzipSync(readFileSync(new URL(name + '.gz', root)));
test('the three real stops can be walked without crossing a wall or mounting a counter', {
    skip: !existsSync(new URL('district.json.gz', root)) && 'Prepare the district to test actual placement',
}, t => {
    const world = JSON.parse(cached('district.json'));
    const raw = cached(world.navigation.path);
    const g = new Ground(world.navigation, new Int16Array(raw.buffer, raw.byteOffset, raw.length / 2));
    const sites = marketSites(world, g);
    assert.ok(sites);
    let current = g.stop(world.routes, 'WalkFilm', 'Road');
    for (const next of Object.values(sites)) {
        const trail = g.path(current, next);
        assert.ok(trail);
        const pos = { ...current };
        for (const step of trail.slice(1)) {
            g.move(pos, step.x - pos.x, step.y - pos.y);
            assert.ok(distance(pos, step) < .002, next.id);
        }
        assert.ok(distance(pos, next.target) < 1.75);
        t.diagnostic(next.id + ' · ' + next.source + ' · ' + next.objects[0].id);
        current = next;
    }
});

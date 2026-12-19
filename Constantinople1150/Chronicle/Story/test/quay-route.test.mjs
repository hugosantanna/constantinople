import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import test from 'node:test';
import { gunzipSync } from 'node:zlib';
import { Campaign } from '../../Engine/campaign.mjs';
import { bearing, distance, Ground } from '../../Engine/ground.mjs';
import { Streets } from '../../Engine/streets.mjs';
import { clerkAt, QuayWalk, surveyQuay, visibility, watch } from '../quay-route.mjs';

// A small straight survey keeps detection and recovery covered on a source-only checkout.
function fixture() {
    const ground = {
        nearest: (x, y) => ({ x, y, z: 0 }),
        path: (a, b) => [a, b],
        trace: () => 1
    };
    const routes = { Headway: { Mile: [0, 0, 0] }, Zeuxippos: {} };
    watch.stops.forEach((key, i) => { routes.Zeuxippos[key] = [10 + i * 10, 0, 0]; });
    const fixed = { x: -10, y: 0, z: 0, a: 0 };
    const clerk = { ...fixed, name: 'Clerk', role: 1, action: 1, base: { ...fixed }, stops: [{ ...fixed }],
        previous: { ...fixed }, pace: 1.36, path: { a: fixed.a } };
    const street = { people: [{ name: 'Seller' }, clerk] };
    return { ground, routes, street, clerk };
}

test('the optional walk requires a complete survey and an appropriate all-hours resident', () => {
    assert.equal(surveyQuay(), null);
    const scene = fixture();
    const route = surveyQuay(scene);
    assert.ok(route && route.actor === scene.clerk);
    scene.street.people.reverse();
    assert.equal(surveyQuay(scene).actor, scene.clerk);
    assert.equal(surveyQuay({ ...scene, street: {} }), null);
    for (const key of ['day', 'way', 'seated']) {
        scene.clerk[key] = true;
        assert.equal(surveyQuay(scene), null);
        scene.clerk[key] = false;
    }
    scene.routes.Zeuxippos.End[2] = 2.8;
    assert.equal(surveyQuay(scene), null);
    delete scene.routes.Zeuxippos.End;
    assert.equal(surveyQuay(scene), null);
});

test('a nearby wall and passing behind the clerk protect the player, running ahead does not', () => {
    const scene = fixture();
    const route = surveyQuay(scene);
    const now = clerkAt(route, 3);
    const left = { ...now, x: now.x - 5 };
    const right = { ...now, x: now.x + 5 };
    assert.ok(!visibility(route, now, left).watched);
    assert.ok(visibility(route, now, right).watched);
    assert.ok(visibility(route, now, { ...left, x: now.x - 1 }).watched);
    scene.ground.trace = () => .4;
    assert.ok(!visibility(route, now, right).watched);
    const cover = visibility(route, now, left);
    assert.ok(!cover.watched && !cover.slipping && !cover.visible);
    assert.ok(visibility(route, now, { ...right, x: now.x + 18 }).slipping);
    scene.ground.trace = () => 1;
    for (const look of route.looks) {
        const warned = clerkAt(route, look.when - .5);
        const watching = clerkAt(route, look.when + watch.pause / 2);
        assert.equal(warned.mode, 'warn');
        assert.equal(watching.mode, 'turn');
        assert.ok(visibility(route, watching, { ...watching, x: watching.x - 5 }).watched);
        assert.ok(!visibility(route, watching, { ...watching, x: watching.x - 9 }).watched);
    }
});

test('suspension, contact, separation, return to post and a fresh round are deterministic', () => {
    const scene = fixture();
    const walk = new QuayWalk(surveyQuay(scene));
    const original = JSON.stringify(scene.clerk.stops);
    walk.begin();
    for (const dt of [0, -1, NaN, Infinity]) assert.equal(walk.step(dt, walk.clerk), null);
    assert.equal(walk.live.time, 0);
    walk.step(3600, walk.clerk);
    assert.ok(walk.live && walk.live.time < .26);
    while (walk.live) {
        const result = walk.step(1 / 60, walk.clerk);
        if (result) assert.equal(result, 'caught');
    }
    const copy = new QuayWalk(surveyQuay(fixture()));
    assert.ok(copy.restore(walk.serialize(), false));
    assert.equal(copy.returning, walk.returning);
    for (const live of [walk, copy]) {
        live.step(45);
        assert.equal(live.returning, 0);
        assert.equal(live.route.actor.base.x, -10);
        assert.equal(live.route.actor.action, 1);
        assert.equal(live.serialize(), null);
    }
    walk.begin();
    let outcome;
    for (let tick = 0; tick < 1000 && !outcome; tick++) outcome = walk.step(.02, { x: 150, y: -9, z: 0 });
    assert.equal(outcome, 'lost');
    assert.ok(walk.returning > 0);
    walk.begin();
    assert.equal(walk.live.exposure + walk.live.lost + walk.live.time, 0);
    assert.equal(walk.returning, 0);
    assert.equal(JSON.stringify(scene.clerk.stops), original);
    assert.deepEqual(scene.clerk.path, { a: 0 });
    const state = walk.serialize();
    for (const bad of [{ key: 'new' }, { time: -1 }, { time: 3000 }, { exposure: 1 }, { lost: -1 }, { time: NaN }]) {
        assert.equal(walk.restore({ ...state, ...bad }, true), false);
        assert.deepEqual(walk.serialize(), state);
    }
});

const folder = new URL('../../../../Work/Chronicle/District/', import.meta.url);
const index = new URL('district.json.gz', folder);
test('a runner can trail the real clerk from the Milion using walking input and all three corners', {
    skip: !existsSync(index) && 'Prepare the district cache.'
}, t => {
    const data = JSON.parse(gunzipSync(readFileSync(index)));
    if (!data.residents) return t.skip('An older pack has no resident layer.');
    const input = JSON.stringify(data.residents.paths);
    const bytes = gunzipSync(readFileSync(new URL(data.navigation.path + '.gz', folder)));
    const ground = new Ground(data.navigation, bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength));
    const c = new Campaign({ data, ground });
    const scene = { ground, routes: data.routes, street: c.street };
    const route = surveyQuay(scene);
    assert.ok(route);
    assert.ok(c.travel(c.sites.milion));
    assert.ok(route.legs.length > watch.stops.length);
    for (const leg of route.legs) assert.equal(ground.trace(leg.from, leg.to), 1);
    const first = route.looks[0].length;
    const cart = route.legs.find(leg => leg.end === first).to;
    const path = [...ground.path(c.player, cart).slice(1), ...route.legs.filter(l => l.start >= first).map(l => l.to)];
    const walk = new QuayWalk(route);
    walk.begin();
    let outcome, head = 0, cover = false, copied = false;
    let turns = new Set();
    for (let tick = 0; tick < 3000 && !outcome; tick++) {
        const view = walk.view(c.player);
        if (view.cue === 'cover') cover = true;
        if (view.clerk.stop) turns.add(view.clerk.stop);
        if (distance(c.player, path[head]) < .23 && head < path.length - 1) head++;
        c.view.a = bearing(c.player, path[head]);
        // Wait at the arch while he crosses. Walk only when the gap opens.
        const ahead = walk.live.time > 16 && view.gap > 10.8 ? 1 : 0;
        c.step(1 / 30, { ahead });
        outcome = walk.step(1 / 30, c.player);
        assert.ok(distance(route.actor, route.actor.base) < .66);
        if (tick === 1150) {
            const other = new QuayWalk(surveyQuay({ ...scene, street: new Streets(data.residents, ground) }));
            assert.ok(other.restore(walk.serialize(), true));
            assert.deepEqual(other.view(c.player), walk.view(c.player));
            copied = true;
        }
    }
    assert.equal(outcome, 'heard');
    assert.equal(copied, true);
    assert.equal(cover, true);
    assert.deepEqual([...turns], watch.turns);
    assert.ok(walk.returning > 80);
    for (let i = 0; i < 2100; i++) {
        walk.step(1 / 30);
        c.street.advance(1 / 30, c);
    }
    assert.equal(walk.returning, 0);
    assert.ok(distance(route.actor, route.home) < .12);
    assert.equal(JSON.stringify(data.residents.paths), input);
    t.diagnostic(route.length.toFixed(1) + ' m, ' + route.duration.toFixed(1) + ' s, three looks and an uninterrupted return.');
});

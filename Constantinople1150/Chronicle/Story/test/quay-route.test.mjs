import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import test from 'node:test';
import { gunzipSync } from 'node:zlib';
import { Campaign } from '../../Engine/campaign.mjs';
import { dress } from '../../Engine/outfit.mjs';
import { bearing, distance, Ground } from '../../Engine/ground.mjs';
import { storyData } from '../index.mjs';
import { validateStory } from '../validate.mjs';
import { locate } from '../rehearse.mjs';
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
let paths;
function finish(ending, options) {
    paths ??= validateStory(storyData).paths;
    const route = paths['#' + ending];
    const c = new Campaign({ ...options, build: locate(route).settings.build });
    assert.equal(c.lead, null);
    for (const step of route) {
        const [node, choice] = step.split('/');
        const speaker = storyData.nodes[node].speaker;
        assert.ok(c.travel(c.sites[speaker]));
        assert.equal(c.speak(speaker).node, node);
        assert.ok(c.choose(node, choice).ok);
    }
    assert.equal(c.status.ending.id, ending);
    assert.equal(c.lead.phase, 'offer');
    assert.deepEqual(c.status.markers, []);
    return c;
}

function answer(c, id) {
    const line = c.speak(c.nearby().id);
    assert.ok(line.choices.some(row => row.id === id), id);
    const result = c.choose(line.node, id);
    assert.ok(result.ok && result.quay);
    return result;
}

test('a runner can trail the real clerk from the Milion using walking input and all three corners', {
    skip: !existsSync(index) && 'Prepare the district cache.'
}, t => {
    const data = JSON.parse(gunzipSync(readFileSync(index)));
    if (!data.residents) return t.skip('An older pack has no resident layer.');
    const input = JSON.stringify(data.residents.paths);
    const bytes = gunzipSync(readFileSync(new URL(data.navigation.path + '.gz', folder)));
    const ground = new Ground(data.navigation, bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength));
    const events = [];
    const options = { data, ground, emit: e => { if (e.type === 'quay') events.push(e.result); } };
    let c = finish('thread', options);
    const original = structuredClone(c.story);
    assert.equal(c.goal, c.sites.leon);
    answer(c, 'investigate');
    assert.equal(c.goal, c.sites.milion);
    assert.ok(c.travel(c.sites.milion));
    answer(c, 'shadow');
    assert.equal(c.nearby(), null);
    assert.equal(c.goal, null);
    assert.ok(c.faceClerk());
    assert.equal(c.follow(c.sites.leon), false);
    assert.equal(c.travel(c.sites.leon), false);
    assert.equal(c.bout('spar').ok, false);
    let { route } = c.quay.walk;
    assert.ok(route.legs.length > watch.stops.length);
    for (const leg of route.legs) assert.equal(ground.trace(leg.from, leg.to), 1);
    const first = route.looks[0].length;
    const cart = route.legs.find(leg => leg.end === first).to;
    const path = [...ground.path(c.player, cart).slice(1), ...route.legs.filter(l => l.start >= first).map(l => l.to)];
    let head = 0, cover = false, copied = false;
    let turns = new Set();
    for (let tick = 0; tick < 3000 && c.quay.active; tick++) {
        const view = c.quay.observe(c.player);
        if (view.cue === 'cover') {
            assert.equal(c.faceClerk(), false);
            cover = true;
        }
        if (view.clerk.stop) turns.add(view.clerk.stop);
        if (distance(c.player, path[head]) < .23 && head < path.length - 1) head++;
        c.view.a = bearing(c.player, path[head]);
        // Wait at the arch while he crosses. Walk only when the gap opens.
        const ahead = c.quay.walk.live.time > 16 && view.gap > 10.8 ? 1 : 0;
        c.step(1 / 30, { ahead });
        assert.ok(distance(route.actor, route.actor.base) < .66);
        if (tick === 1150) {
            const before = c.quay.observe(c.player);
            c = new Campaign({ ...options, saved: c.encode() });
            const after = c.quay.observe(c.player);
            assert.deepEqual(after.clerk, before.clerk);
            assert.equal(after.cue, before.cue);
            assert.ok(Math.abs(after.gap - before.gap) < .22);
            route = c.quay.walk.route;
            copied = true;
        }
    }
    assert.deepEqual(events, ['heard']);
    assert.equal(c.goal, c.sites.leon);
    assert.deepEqual(c.story, original);
    assert.equal(copied, true);
    assert.equal(cover, true);
    assert.deepEqual([...turns], watch.turns);
    assert.ok(c.quay.walk.returning > 80);
    assert.ok(c.follow());
    for (let i = 0; i < 2100; i++) c.step(1 / 30);
    assert.equal(c.quay.walk.returning, 0);
    assert.ok(distance(route.actor, route.home) < .12);
    assert.equal(JSON.stringify(data.residents.paths), input);
    for (let i = 0; i < 4200 && c.guide; i++) c.step(1 / 30);
    assert.equal(c.nearby()?.id, 'leon', 'guided arrival after the pursuit');
    const xp = c.game.xp;
    answer(c, 'round');
    c = new Campaign({ ...options, saved: c.encode() });
    assert.equal(c.quay.outcome.id, 'round');
    assert.equal(c.game.xp, xp + 28);
    assert.deepEqual(c.goals, ['well']);
    assert.equal(c.lead.chapter, 'basket');
    assert.deepEqual(c.story, original);
    t.diagnostic(route.length.toFixed(1) + ' m, ' + route.duration.toFixed(1) + ' s, three looks and an uninterrupted return.');
});

test('an older save may decline, retry or finish on paper after a change to the city', {
    skip: !existsSync(index) && 'Prepare the district cache.'
}, t => {
    const data = JSON.parse(gunzipSync(readFileSync(index)));
    const bytes = gunzipSync(readFileSync(new URL(data.navigation.path + '.gz', folder)));
    const ground = new Ground(data.navigation, bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength));
    const options = { data, ground };
    const old = JSON.parse(finish('witness', options).encode());
    delete old.quay;
    let c = new Campaign({ ...options, saved: old });
    assert.deepEqual(c.goals, ['anna']);
    answer(c, 'decide');
    assert.equal(c.lead.phase, 'decision');
    answer(c, 'investigate');
    assert.ok(c.travel(c.sites.milion));
    if (c.quay.available) {
        answer(c, 'shadow');
        for (let i = 0; i < 1500 && c.quay.active; i++) c.step(1 / 30);
        assert.equal(c.quay.state.failure, 'lost');
        assert.deepEqual(c.goals, ['milion', 'anna']);
        answer(c, 'repeat');
        assert.ok(c.leaveTrail());
        assert.equal(c.leaveTrail(), false);
        answer(c, 'repeat');
        c.step(.1);
        c = new Campaign({ data: { ...data, residents: null }, ground, saved: c.encode() });
        assert.equal(c.quay.state.failure, 'interrupted');
    } else t.diagnostic('No suitable resident. Exercising the paper route only.');
    const signal = c.speak('milion');
    assert.deepEqual(signal.choices.map(row => row.id), ['copy', 'back']);
    answer(c, 'copy');
    answer(c, 'letter');
    c = new Campaign({ ...options, saved: c.encode() });
    assert.ok(c.quay.state.hint);
    answer(c, 'wage');
    assert.ok(c.travel(c.sites.anna));
    const xp = c.game.xp;
    assert.ok(dress(c, {}, 'indigo').ok);
    assert.equal(c.quay.game, c.game, 'a new outfit keeps the clerk’s payment on this journey');
    assert.equal(answer(c, 'call').outcome.evidence, 'read');
    c = new Campaign({ ...options, saved: c.encode() });
    assert.equal(c.cloth, 'indigo');
    assert.equal(c.game.xp, xp + 24);
    assert.equal(c.quay.outcome.id, 'call');
    assert.equal(c.quay.atMilion, false);
    assert.equal(c.quay.claims().length, 1);
    assert.deepEqual(c.story, old.story);
    const bad = JSON.parse(c.encode());
    delete bad.quay;
    assert.throws(() => new Campaign({ ...options, saved: bad }), /receipt/);
});

import assert from 'node:assert/strict';
import test from 'node:test';
import { existsSync, readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { Campaign } from '../../Engine/campaign.mjs';
import { Ground, bearing, distance } from '../../Engine/ground.mjs';
import { act, apply, createGame, load, save } from '../../Systems/index.mjs';
import { createStory, restoreStory, storyData } from '../index.mjs';
import { leads } from '../quay-data.mjs';
import { Quay } from '../quay.mjs';
import { rehearse } from '../rehearse.mjs';
import { validateStory } from '../validate.mjs';
import { Basket } from '../basket.mjs';
import { basketWatch, observer, viewing } from '../basket-watch.mjs';
import * as copy from '../basket-data.mjs';

const paths = validateStory(storyData).paths;
const prior = Object.entries(leads).flatMap(([ending, lead]) => lead.choices.map(row => ({ ending, ...row })));

function begin(work, scene = {}) {
    const route = prior.find(row => row.work === work);
    const { story, game } = rehearse(paths['#' + route.ending], { bread: 1 });
    const quay = new Quay({ story, game });
    for (const id of ['investigate', 'copy', 'wage', route.id]) {
        const line = quay.talk(quay.describe().targets[0]);
        assert.ok(quay.choose(line.node, id).ok);
    }
    return new Basket({ quay, ...scene });
}

function restore(b, scene = {}, saved = structuredClone(b.serialize())) {
    const game = load(save(b.game));
    const story = restoreStory(b.quay.story, { game });
    const quay = new Quay({ story, game, saved: structuredClone(b.quay.serialize()) });
    return new Basket({ quay, saved, ...scene });
}

function speak(b, id, player) {
    const line = b.talk(b.describe().targets[0], player);
    assert.ok(line?.choices.some(c => c.id === id), id + ' not available in ' + b.state.phase);
    const result = b.choose(line.node, id, player);
    assert.equal(result.ok, true, line.node + '/' + id);
    if (result.outcome) {
        const ending = copy.bargains[id];
        assert.equal(result.dialogue.speaker, 'well');
        assert.equal(result.dialogue.text, ending.close);
        assert.equal(b.describe().objective, ending.result);
        assert.notDeepEqual(ending.close, ending.result);
        assert.notDeepEqual(ending.close, ending.well);
    }
    assert.equal(b.choose(line.node, id, player).ok, false, 'A stale reply was accepted');
    return result;
}
function say(b, chain, player) {
    for (const id of chain.split(' ')) speak(b, id, player);
    return b;
}

function street() {
    const point = x => ({ x, y: 0, z: 0 });
    const sites = { anna: point(0), scale: point(30), well: point(59) };
    const actors = Object.entries({ Seller: 5, Guest: 34, Spinner: 35, Cook: 55 }).map(([name, x]) =>
        ({ name, ...point(x), enabled: true, a: 0 }));
    return { sites, street: { people: actors }, ground: { trace: () => 1 }, point };
}
function spend(b, seconds, p) {
    const results = [];
    for (let i = 0; i < Math.round(seconds * 60); i++) {
        const event = b.advance(1 / 60, p);
        if (event) {
            assert.equal(event.type, 'basket');
            assert.ok(event.text.en && event.text.pt);
            assert.deepEqual(event.next, b.describe());
            results.push(event.result);
        }
    }
    return results;
}

test('both languages respect the dialogue budget and every earlier agreement has a distinct voice', t => {
    let total = 0;
    function scan(data, key) {
        if (!data || typeof data !== 'object') return;
        if (data.en || data.pt) {
            total++;
            for (const lang of ['en', 'pt']) {
                assert.ok(data[lang]?.trim(), key);
                const reply = /^(replies\.|ties\.\w+\.ask|bargains\.\w+\.text)/.test(key);
                assert.ok(data[lang].length <= (reply ? 65 : 150), key + ' ' + lang);
            }
        } else for (const [id, child] of Object.entries(data)) scan(child, key ? key + '.' + id : id);
    }
    scan(copy, '');
    assert.deepEqual(Object.keys(copy.ties).sort(), prior.map(r => r.work).sort());
    for (const lang of ['en', 'pt'])
        assert.equal(new Set(prior.map(r => copy.ties[r.work].opening[lang])).size, 9);
    t.diagnostic(total + ' bilingual lines.');
});

test('a kitchen closer to the well still leaves a quiet side and a watched near approach', () => {
    const { ground, point } = street();
    const actor = { ...point(0), a: 0 };
    const well = point(4);
    const far = viewing(ground, actor, point(5.1), well);
    assert.ok(far.visible && !far.watched);
    assert.ok(viewing(ground, actor, point(3.9), well).watched);
    assert.ok(viewing(ground, actor, { ...point(.9), y: 3.1 }, well).watched);
    assert.ok(!viewing(ground, actor, point(-3.7), well).watched);
    assert.ok(!viewing(ground, actor, point(8.01), point(10)).watched);
    assert.ok(!viewing({ trace: () => .2 }, actor, point(1), well).watched);
    assert.ok(viewing(ground, actor, point(5.1)).watched);
});

test('a chapter appears only after the quay, without changing its agreement or the first two scripts', () => {
    const quay = new Quay({ story: createStory(), game: createGame() });
    const closed = new Basket({ quay });
    assert.equal(closed.describe(), null);
    assert.equal(closed.talk('well'), null);
    assert.equal(closed.serialize(), null);
    assert.equal(closed.carry, null);
    assert.equal(closed.advance(.1), null);
    for (const row of prior) {
        let b = begin(row.work);
        const original = structuredClone(b.quay.story);
        const agreement = b.quay.serialize();
        while (b.game.coins) assert.ok(apply(b.game, { coins: -1 }).ok);
        assert.equal(b.serialize(), null);
        assert.equal(b.talk('well').text, copy.ties[row.work].opening);
        const before = b.game.xp;
        for (const id of 'terms board add add ask pair'.split(' ')) {
            speak(b, id);
            b = restore(b);
        }
        assert.deepEqual(b.quay.story, original);
        assert.deepEqual(b.quay.serialize(), agreement);
        assert.equal(b.game.coins, 0);
        assert.equal(b.game.xp, before + 20);
        assert.equal(b.outcome.id, 'pair');
        assert.equal(b.echo('well'), copy.bargains.pair.well);
        assert.equal(b.echo('anna'), copy.bargains.pair.anna);
        assert.equal(b.echo('leon'), null);
        assert.equal(b.game.claimed.filter(k => k.startsWith('district.basket.')).length, 1);
        assert.deepEqual(b.describe().targets, []);
    }
});

test('board counters, refusal, a second sample and switching to a physical trial are recoverable', () => {
    let b = say(begin('oven'), 'terms board ask');
    assert.equal(b.state.hint, 'free');
    for (let i = 1; i <= 6; i++) {
        b = restore(b);
        assert.equal(speak(b, 'add').dialogue.art.today, i);
    }
    assert.ok(!b.talk('well').choices.some(c => c.id === 'add'));
    speak(b, 'ask');
    assert.equal(b.state.hint, 'excess');
    b = restore(b);
    say(b, 'back back back back back ask');
    assert.deepEqual(b.talk('well').choices.map(c => c.id), ['trial', 'water']);
    assert.equal(speak(b, 'trial').outcome.grips, 1);
    b = say(begin('uncertain'), 'terms board add carry');
    assert.equal(b.state.today, 0);
    assert.equal(b.talk('well'), null);
    assert.ok(b.talk('anna').choices.some(r => r.id === 'quiet'));
    say(b, 'quiet roll roll test');
    assert.equal(b.state.hint, 'loose');
    b = restore(b);
    say(b, 'tuck test cut hand water');
    assert.equal(b.outcome.work, 'water_debt');
});

test('every orientation and loose end can be inspected, saved and corrected', () => {
    for (let turns = 0; turns < 4; turns++) for (const tucked of [true, false]) {
        let b = say(begin('oven'), 'terms carry help');
        assert.deepEqual(b.carry, { loaves: 3, seam: 2, tucked: false, marked: false });
        assert.equal(b.state.witness, 'ally');
        for (let i = 0; i < turns; i++) speak(b, 'roll');
        if (tucked) speak(b, 'tuck');
        b = restore(b);
        assert.equal(b.talk('scale').art.seam, (2 + turns) % 4);
        speak(b, 'test');
        if (!tucked || turns !== 2) {
            assert.equal(b.state.hint, turns === 2 ? 'loose' : 'raised');
            b = restore(b);
            speak(b, 'guide');
        }
        assert.equal(b.state.phase, 'tie');
        speak(b, 'keep');
        assert.deepEqual(b.carry, { loaves: 0, seam: 0, tucked: true, marked: true });
        const old = { coins: b.game.coins, xp: b.game.xp };
        say(b, 'hand six');
        b = restore(b);
        assert.equal(b.outcome.work, 'six_private');
        assert.equal(b.game.xp, old.xp + 24);
        assert.equal(b.game.coins, old.coins + 1);
        assert.equal(b.carry, null);
    }
    const rig = say(begin('porter_paid'), 'terms carry help');
    assert.equal(rig.carry.seam, 0);
    say(rig, 'tuck test');
    assert.equal(rig.state.phase, 'tie');
});

test('sight is directional, blocked by walls and floors, and independent of resident order', () => {
    const scene = street();
    const actors = basketWatch(scene.sites, scene.street);
    const { seller } = actors;
    assert.ok(viewing(scene.ground, seller, scene.point(11)).watched);
    assert.ok(!viewing(scene.ground, seller, scene.point(0)).watched);
    assert.ok(!viewing(scene.ground, seller, { ...scene.point(7), z: 3 }).visible);
    assert.ok(!viewing({ trace: () => .6 }, seller, scene.point(7)).watched);
    seller.enabled = false;
    assert.equal(viewing(scene.ground, seller, scene.point(11)), null);
    scene.street.people.reverse();
    assert.deepEqual(basketWatch(scene.sites, scene.street), actors);
    seller.seated = true;
    assert.equal(basketWatch(scene.sites, scene.street).seller, undefined);
    assert.deepEqual(basketWatch(), {});
});

test('preserve partial attention, lose it in cover and never count two people as one', () => {
    const scene = street(), { point } = scene;
    let b = say(begin('half_day_lost', scene), 'terms carry help');
    assert.deepEqual(spend(b, .6, point(11)), []);
    assert.ok(b.observe(point(11)).exposure > .5);
    b = restore(b, scene);
    assert.equal(b.advance(Infinity, point(11)), null);
    assert.equal(b.advance(0, point(11)), null);
    assert.deepEqual(spend(b, .5, point(11)), ['vouch']);
    assert.equal(b.observe(point(11)).mode, 'safe');
    say(b, 'test guide keep');
    b.actors.spinner.enabled = false;
    assert.deepEqual(spend(b, .95, point(38)), []);
    b.actors.spinner.enabled = true;
    b.actors.guest.enabled = false;
    assert.equal(observer(b, point(38)).id, 'spinner');
    assert.deepEqual(spend(b, .6, point(38)), []);
    assert.deepEqual(spend(b, .6, point(47)), []);
    assert.equal(b.state.eye, null);
    assert.equal(b.state.seen, null);
    b = restore(b, scene);
    speak(b, 'hand', point(65));
    assert.ok(b.talk('well').choices.some(c => c.id === 'pair'));
    assert.ok(b.talk('well').choices.some(c => c.id === 'six'));
});

test('a porter can deflect one onlooker and the player can choose a public bargain instead of a reset', () => {
    const scene = street(), { point } = scene;
    let b = say(begin('porters_warned', scene), 'terms carry help');
    assert.deepEqual(spend(b, 1.4, point(11)), ['vouch']);
    say(b, 'test guide keep');
    b.actors.spinner.enabled = false;
    assert.deepEqual(spend(b, 2.3, point(39)), ['divert']);
    b = restore(b, scene);
    assert.equal(b.state.diverted, 'guest');
    assert.deepEqual(spend(b, 2.3, point(58)), ['seen']);
    assert.equal(b.state.seen, 'cook');
    b = restore(b, scene);
    assert.equal(b.talk('well', point(58)).text, copy.speech.seen);
    say(b, 'hand circle', point(58));
    assert.equal(b.outcome.work, 'six_shared');
    assert.equal(b.outcome.noticed, 'cook');
    assert.equal(b.outcome.xp, 24);
    assert.equal(restore(b).outcome.noticed, 'cook');
});

test('the last approach offers moving aside, breaking the knot or speaking out', () => {
    const scene = street(), p = scene.point(58);
    const b = say(begin('oven', scene), 'terms carry help test guide keep');
    assert.deepEqual(b.talk('well', p).choices.map(c => c.id), ['hold', 'cut', 'public']);
    assert.equal(speak(b, 'hold', p).dialogue, null);
    assert.ok(b.active);
    const alternative = restore(b, scene);
    say(alternative, 'public circle', p);
    assert.equal(alternative.outcome.noticed, 'cook');
    say(b, 'cut hand trial', p);
    assert.equal(b.outcome.noticed, null);
    const helped = say(begin('porter_free', scene), 'terms carry help test guide keep');
    speak(helped, 'divert', p);
    assert.equal(restore(helped).state.diverted, 'cook');
});

test('a bout, stale choice, full ledger or incompatible receipt cannot pay twice', () => {
    const b = say(begin('one_day_rate'), 'terms board add ask');
    const line = b.talk('well');
    assert.ok(act(b.game, { type: 'duel', id: 'spar' }).ok);
    assert.equal(b.talk('well'), null);
    assert.equal(b.choose(line.node, 'trial').ok, false);
    assert.ok(act(b.game, { type: 'yield' }).ok);
    const tooFull = restore(b);
    assert.ok(apply(tooFull.game, { xp: 999999 - tooFull.game.xp }).ok);
    assert.equal(tooFull.talk('well').choices[0].disabled, true);
    assert.equal(tooFull.choose(tooFull.talk('well').node, 'trial').ok, false);
    assert.equal(tooFull.complete, false);
    speak(b, 'trial');
    assert.throws(() => restore(b, {}, null), /payment/);
    const saved = b.serialize();
    for (const change of [{ phase: 'price' }, { decision: 'water' }, { decision: 'pair' }, { today: 2 },
        { seen: 'cook' }, { eye: 'seller' }, { exposure: NaN }, { seal: 'keep' }, { witness: 'ally' }, { seam: -1 }]) {
        assert.throws(() => restore(b, {}, { ...saved, state: { ...saved.state, ...change } }), /payment/);
    }
});

const folder = new URL('../../../../Work/Chronicle/District/', import.meta.url);
const index = new URL('district.json.gz', folder);
test('on the real streets, manual approaches can protect a witness and a guided walk still has a public ending', {
    skip: !existsSync(index) && 'Prepare the district cache.'
}, t => {
    const data = JSON.parse(gunzipSync(readFileSync(index)));
    if (!data.residents) return t.skip('A reduced district can still play the board.');
    const packed = gunzipSync(readFileSync(new URL(data.navigation.path + '.gz', folder)));
    const ground = new Ground(data.navigation, packed.buffer.slice(packed.byteOffset, packed.byteOffset + packed.byteLength));

    function run({ work, hour, assist, discreet, knot }) {
        const c = new Campaign({ data, ground });
        c.hour = hour;
        c.street.advance(0, c);
        const b = begin(work, { sites: c.sites, street: c.street, ground });
        const heard = [];
        const step = (input) => {
            const event = b.advance(1 / 30, c.player);
            if (event) heard.push(event.result);
            c.step(1 / 30, input);
        };
        const walk = id => {
            assert.ok(c.follow(c.sites[id]));
            for (let i = 0; i < 4000 && c.guide; i++) step();
            assert.equal(c.nearby()?.id, id);
        };
        assert.ok(c.travel(c.sites.well));
        say(b, 'terms carry');
        walk('anna');
        speak(b, assist ? 'help' : b.talk('anna').choices[0].id, c.player);
        walk('scale');
        say(b, 'roll roll tuck test ' + knot, c.player);
        if (discreet) {
            const target = ground.nearest(c.sites.well.x + 1.4, c.sites.well.y - .7, .15);
            const path = ground.path(c.player, target);
            let i = 1;
            for (let tick = 0; tick < 960; tick++) {
                if (distance(c.player, path[i]) < .16) {
                    if (i === path.length - 1) break;
                    i++;
                }
                c.view.a = bearing(c.player, path[i]);
                step({ ahead: 1, sprint: !assist });
            }
            assert.ok(distance(c.player, target) < .16);
            assert.equal(c.nearby()?.id, 'well');
        } else walk('well');
        speak(b, 'hand', c.player);
        return { heard, ids: b.talk('well').choices.map(o => o.id), b };
    }
    const base = { work: 'joint_terms', hour: 'day', assist: false, discreet: false, knot: 'keep' };
    const guided = run(base);
    assert.deepEqual(guided.heard, ['vouch', 'seen']);
    assert.ok(guided.ids.includes('circle') && !guided.ids.includes('six'));
    const solo = run({ ...base, discreet: true });
    assert.deepEqual(solo.heard, ['vouch']);
    assert.ok(solo.ids.includes('six'));
    const help = run({ ...base, work: 'porters_warned', assist: true, discreet: true });
    assert.deepEqual(help.heard, ['vouch', 'divert']);
    assert.ok(help.ids.includes('six'));
    const shared = run({ ...base, assist: true, knot: 'cut' });
    assert.deepEqual(shared.heard, ['vouch']);
    assert.ok(shared.ids.includes('pair'));
    const night = run({ ...base, work: 'oven', assist: true, hour: 'night', discreet: true });
    assert.deepEqual(night.heard, []);
    assert.ok(night.ids.includes('six'));
});

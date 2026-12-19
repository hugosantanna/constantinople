import assert from 'node:assert/strict';
import test from 'node:test';
import { existsSync, readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { Ground, distance } from '../Engine/ground.mjs';
import { apply, createGame, load, save } from '../Systems/index.mjs';
import { MAX_TOTAL, RECEIPTS, receiptKey } from '../Systems/player.mjs';
import { createStory, restoreStory, storyData } from '../Story/index.mjs';
import { validateStory } from '../Story/validate.mjs';
import { rehearse } from '../Story/rehearse.mjs';
import { Quay } from '../Story/quay.mjs';
import { leads } from '../Story/quay-data.mjs';
import { Basket } from '../Story/basket.mjs';
import { Table } from '../Story/table.mjs';
import { example, readTable } from '../Story/table-rehearse.mjs';
import { Knock, makeDispatch } from '../Story/knock.mjs';
import { dispatches, neighbours } from '../Story/knock-letters.mjs';
import { copy, signs } from '../Story/knock-data.mjs';

const route = validateStory(storyData).paths;
const claim = key => key.startsWith('district.knock.');
const earlier = Object.entries(leads).flatMap(([end, lead]) => lead.choices.map(({ id }) => ({ end, id })));
const loaded = (id = 'cords') => new Knock({ table: example(readTable(), id).table });

function talk(knock) {
    return knock.talk(knock.complete ? 'irene' : knock.target);
}

function go(knock, id) {
    const old = knock.serialize();
    const line = talk(knock);
    const send = () => line ? knock.choose(line.node, id) : knock.resolve(id);
    const outcome = send();
    assert.ok(outcome.ok, JSON.stringify({ old, id, heading: line?.text.en }));
    assert.equal(outcome.next, knock.target);
    assert.deepEqual(outcome.challenge, knock.challenge);
    assert.deepEqual(outcome.outcome, knock.outcome);
    assert.equal(outcome.effects[0].id, 'knock.' + knock.state.phase);
    if (outcome.dialogue) assert.equal(outcome.dialogue.speaker, line.speaker);
    if (knock.active || !line) assert.equal(outcome.dialogue, null);
    assert.equal(send().ok, false, 'duplicate accepted for ' + id);
    return outcome;
}

function say(knock, path) {
    for (const id of path.split(' ')) go(knock, id);
    return knock;
}

function stage(prior, path) {
    for (const id of path.split(' ')) {
        const line = prior.talk(prior.describe().targets[0]);
        assert.ok(prior.choose(line.node, id).ok, id);
    }
}

function fromQuay({ end, id }) {
    const { story, game } = rehearse(route['#' + end], { bread: 1 });
    const quay = new Quay({ story, game });
    stage(quay, 'investigate copy wage ' + id);
    const basket = new Basket({ quay });
    stage(basket, 'terms board add ask trial');
    const table = new Table({ basket });
    stage(table, 'step');
    assert.ok(table.resolve('held').ok);
    stage(table, 'chase');
    assert.ok(table.resolve('caught').ok);
    stage(table, 'return name');
    return new Knock({ table });
}

function reload(knock, saved = structuredClone(knock.serialize())) {
    const old = knock.table, game = load(save(knock.game));
    const story = restoreStory(old.basket.quay.story, { game });
    const quay = new Quay({ story, game, saved: old.basket.quay.serialize() });
    const basket = new Basket({ quay, saved: old.basket.serialize() });
    const table = new Table({ basket, saved: old.serialize() });
    return new Knock({ table, saved });
}

function checkText(value, seen = new Set()) {
    if (!value || typeof value !== 'object') return seen;
    if ('en' in value || 'pt' in value) {
        assert.deepEqual(Object.keys(value), ['en', 'pt']);
        for (const line of Object.values(value)) {
            assert.ok(line.length && line.trim() === line && line.length <= 150, line);
            assert.doesNotMatch(line, /[<>\u0000-\u001f]|undefined|\bnull\b/);
        }
        assert.notEqual(value.pt, value.en);
        return seen.add(value.en);
    }
    for (const child of Object.values(value)) checkText(child, seen);
    return seen;
}

test('The Third Knock is silent until the table settles, then inherits all three leads and nine previous commissions', () => {
    const table = new Table({ basket: new Basket({ quay: new Quay({ game: createGame(), story: createStory() }) }) });
    const off = new Knock({ table });
    for (const item of [off.describe(), off.target, off.challenge, off.serialize(), off.talk('irene'), off.echo('well')])
        assert.equal(item, null);
    assert.equal(off.resolve('guard').ok, false);
    const wait = new Knock({ table: readTable().table });
    assert.equal(wait.link, null);
    stage(wait.table, 'hands offer turn cloak cords');
    assert.equal(wait.link.id, 'cords');
    assert.equal(wait.target, 'irene');
    assert.equal(wait.serialize(), null);
    assert.equal(reload(wait).link.helper, 'maria');
    assert.equal(earlier.length, 9);
    const seeds = new Set();
    for (const branch of earlier) {
        let k = fromQuay(branch);
        const prior = [k.table.serialize(), k.table.basket.serialize(), k.table.basket.quay.serialize()];
        assert.equal(k.link.quay, branch.id);
        seeds.add(k.link.seed);
        assert.equal(k.link.helper, branch.id === 'rest' ? 'leon' : null);
        go(k, 'kin');
        assert.equal(talk(k).choices.some(c => c.id === 'relay'), branch.id === 'rest');
        k = reload(say(k, 'back public keep public share public keep'));
        assert.equal(k.outcome.id, 'threshold');
        assert.equal(k.game.claimed.filter(claim).length, 3);
        assert.deepEqual([k.table.serialize(), k.table.basket.serialize(), k.table.basket.quay.serialize()], prior);
    }
    assert.equal(seeds.size, 9);
});

test('all prior table settlements change support, never recruit a dismissed messenger, and preserve the other actors', () => {
    for (const [id, helper] of Object.entries({ cords: 'maria', name: null, hired: 'petros', escort: 'petros',
        knots: 'leon', oven: 'maria', pail: 'maria' })) {
        const k = loaded(id);
        assert.equal(k.link.helper, helper);
        const prior = k.table.outcome;
        say(k, 'workers');
        assert.deepEqual(k.describe().evidence, signs[id]);
        if (helper) {
            go(k, 'relay');
            assert.equal(k.challenge.helper, helper);
            say(k, 'clean keep');
            assert.ok(k.describe().proof.together);
        } else {
            assert.equal(k.choose(talk(k).node, 'relay').ok, false);
            say(k, 'plain clean keep');
            assert.equal(k.describe().proof.together, false);
        }
        say(k, 'workers decoy guard keep kin plain crowd');
        if (helper) go(k, 'knock');
        else {
            assert.equal(k.choose(talk(k).node, 'knock').ok, false);
            go(k, 'keep');
        }
        assert.equal(k.outcome.id, helper ? 'third' : 'wake');
        assert.equal(k.target, null);
        assert.equal(k.challenge, null);
        assert.ok(k.talk('irene'));
        for (const id of ['milion', 'well']) {
            assert.ok(k.echo(id).pt);
            assert.equal(k.talk(id), null);
        }
        for (const id of ['leon', 'anna', 'changer', 'counter', 'maria']) {
            assert.equal(k.talk(id), null);
            assert.equal(k.echo(id), null);
        }
        assert.deepEqual(k.table.outcome, prior);
        assert.deepEqual(k.outcome, reload(k).outcome);
    }
});

test('all seven endings are reachable without a relay, with separate spoken, written and journal lines', () => {
    const endings = new Set();
    for (const [path, id] of [
        ['kin plain clean keep', 'wake'], ['kin decoy crowd share', 'supper'],
        ['workers decoy guard keep', 'mornings'], ['workers plain clean share', 'seven'],
        ['public keep', 'threshold'], ['public share', 'chorus'], ['workers plain crowd knock', 'third']
    ]) {
        const k = loaded('name');
        const before = { xp: k.game.xp, coins: k.game.coins };
        say(k, 'kin plain clean keep workers decoy guard share');
        assert.equal(k.outcome, null);
        assert.ok(k.describe().proof.together);
        const pieces = path.split(' ');
        const last = pieces.pop();
        say(k, pieces.join(' '));
        const out = go(k, last);
        const result = k.history[2];
        assert.deepEqual(result.close, out.dialogue.text);
        assert.deepEqual(k.describe().objective, result.text);
        assert.deepEqual(k.talk('irene').text, result.letter);
        for (const lang of ['pt', 'en']) assert.equal(new Set([result.close[lang], result.letter[lang], result.text[lang]]).size, 3);
        assert.equal(k.outcome.id, id);
        assert.equal(k.outcome.xp, k.game.xp - before.xp);
        assert.equal(k.outcome.coins, k.game.coins - before.coins);
        assert.ok(k.game.claimed.filter(claim).every(key => receiptKey.test(key)));
        endings.add(k.outcome.id);
    }
    assert.equal(endings.size, 7);
});

test('public readings use no coins, gear, check or timed move and pay the reader', () => {
    const k = loaded();
    assert.ok(apply(k.game, { coins: -k.game.coins }).ok);
    const bag = structuredClone(k.game.inventory);
    for (let round = 1; round <= 3; round++) {
        assert.equal(k.round, round);
        assert.deepEqual(go(k, 'read').dialogue.text, dispatches[round - 1].letter);
        if (round > 1) assert.deepEqual(go(k, 'last').dialogue.text, k.history.at(-1).letter);
        say(k, 'back public');
        assert.equal(k.target, 'irene');
        assert.equal(k.active, false);
        assert.deepEqual(talk(k).choices.map(c => c.id), ['keep', 'share']);
        go(k, 'share');
        assert.equal(k.game.coins, 0);
    }
    assert.deepEqual(k.game.inventory, bag);
    assert.equal(k.outcome.xp, 54);
    assert.equal(k.outcome.id, 'chorus');
    assert.equal(k.outcome.together, false);
});

test('every delivery, loss, retry and step away has a safe checkpoint and only a signed reply can pay', () => {
    for (const to of ['kin', 'workers']) for (const plan of ['decoy', 'relay', 'plain']) {
        let k = loaded();
        const before = save(k.game);
        const end = to === 'kin' ? 'milion' : 'well';
        say(k, to + ' ' + plan);
        assert.equal(k.active, true);
        assert.equal(k.target, null);
        assert.equal(k.challenge.to, end);
        assert.equal(k.resolve('nonsense').ok, false);
        assert.equal(k.talk('irene'), null);
        const challenge = k.challenge;
        k = reload(k);
        assert.equal(k.active, false);
        assert.equal(k.target, 'irene');
        assert.equal(k.interrupted, 'courier');
        assert.equal(k.resolve('clean').ok, false);
        assert.deepEqual(go(k, plan).challenge, challenge);
        for (const failure of ['lost', 'withdraw']) {
            go(k, failure);
            k = reload(k);
            assert.equal(k.target, 'irene');
            assert.equal(k.state.phase, 'retry');
            assert.equal(k.state.result, failure);
            const alternate = reload(k);
            say(alternate, 'public keep');
            assert.equal(alternate.history.length, 1);
            assert.equal(alternate.history[0].plan, 'public');
            say(k, 'retry ' + plan);
            assert.deepEqual(k.challenge, challenge);
            assert.equal(save(k.game), before);
        }
        for (const arrival of ['crowd', 'guard', 'clean']) {
            const alt = reload(k);
            say(alt, plan + ' ' + arrival);
            const other = reload(alt);
            assert.equal(save(other.game), before);
            assert.equal(other.target, end);
            assert.equal(other.talk('irene'), null);
            assert.equal(other.state.result, arrival);
            assert.equal(other.talk(to === 'kin' ? 'well' : 'milion'), null);
            go(other, 'keep');
            assert.equal(other.game.claimed.filter(claim).length, 1);
            assert.equal(other.history[0].xp, arrival === 'clean' ? 18 : 16);
            assert.equal(other.history[0].coins, 1);
            assert.equal(other.target, 'irene');
        }
    }
});

test('six rotating letters produce twelve replies and never overwrite the paid conclusion or enlarge the ledger', () => {
    let k = say(loaded(), 'workers relay clean keep public share workers plain guard knock');
    const ending = k.outcome, ledger = save(k.game);
    const replies = new Set();
    const runs = [];
    go(k, 'leave');
    say(k, 'round workers plain withdraw enough');
    assert.ok(k.complete);
    assert.equal(k.round, 3);
    for (let i = 0; i < 18; i++) {
        const to = i % 2 ? 'workers' : 'kin';
        const firstPass = i < 6;
        const pick = firstPass ? 'keep' : 'share';
        const old = k.history.at(-1);
        assert.deepEqual(talk(k).text, old.letter);
        go(k, 'round');
        assert.equal(k.complete, false);
        assert.equal(k.repeat, true);
        assert.equal(k.round, 4 + i % 6);
        assert.deepEqual(k.describe().section, neighbours[i % 6].title);
        assert.equal(talk(k).choices.some(c => c.id === 'public'), false);
        say(k, to + ' plain');
        runs.push(k.challenge.rhythm);
        k = reload(k);
        say(k, 'plain clean ' + pick);
        assert.equal(k.history.length, 4);
        replies.add(k.history.at(-1).id);
        assert.equal(k.complete, true);
        assert.equal(save(k.game), ledger);
        assert.deepEqual(k.outcome, ending);
        assert.ok(JSON.stringify(k.serialize()).length < 900);
        k = reload(k);
    }
    assert.equal(replies.size, 12);
    for (let i = 0; i <= runs.length - 3; i++) assert.equal(new Set(runs.slice(i, i + 3)).size, 3);
});

test('a missing receipt, altered branch, illegal helper or impossible combination fails closed', () => {
    const k = say(loaded('name'), 'kin decoy clean keep workers plain crowd share');
    const saved = k.serialize();
    const reject = saved => assert.throws(() => new Knock({ table: k.table, saved }), RangeError);
    const change = fn => { const bad = structuredClone(saved); fn(bad); reject(bad); };
    reject(null);
    for (const patch of [{ version: 2 }, { receipt: 'district.table.anything' }, { quay: 'seal' }, { state: null },
        { letters: [] }, { letters: null }, { letters: Array(4) }, { outcome: 'third' }, { post: {} }])
        reject({ ...saved, ...patch });
    for (const patch of [{ phase: 'done' }, { phase: 'courier' }, { phase: 'retry', result: 'guard' }, { to: 'irene' },
        { phase: 'courier', to: 'well', plan: 'relay' }, { phase: 'reply', to: 'well', plan: 'public', result: 'public' },
        { phase: 'reply', to: 'well', plan: 'plain', result: 'lost' }, { phase: 'constructor' }, { speaker: 'leon' }])
        change(bad => Object.assign(bad.state, patch));
    for (const patch of [{ decision: 'share' }, { decision: 'knock' }, { to: 'well' }, { result: 'guard' },
        { result: 'withdraw' }, { plan: 'relay' }, { id: 'forged' }, { choice: '<script>' }])
        change(bad => Object.assign(bad.letters[0], patch));
    change(bad => bad.letters.reverse());
    change(bad => bad.letters.splice(0, 1));
    const ledger = [...k.game.claimed];
    k.game.claimed.push('district.knock.foreign');
    reject(saved);
    k.game.claimed = ledger.slice(0, -1);
    reject(saved);
    k.game.claimed = ledger;
    const xp = k.game.xp;
    k.game.xp = 0;
    reject(saved);
    k.game.xp = xp;
    say(k, 'kin plain clean knock round workers plain crowd keep');
    const done = k.serialize();
    for (const index of [-1, .5, '1', null, 6, Infinity, NaN]) reject({ ...done, post: { ...done.post, index } });
    for (const patch of [{ plan: 'relay' }, { decision: 'knock' }, { decision: null }, { plan: 'public', to: 'irene', result: 'public' }])
        reject({ ...done, post: { ...done.post, row: { ...done.post.row, ...patch } } });
    const prior = done.letters[0].decision;
    done.letters[0].decision = 'share';
    done.post.row.result = null;
    assert.equal(k.history[0].decision, prior);
    assert.equal(k.history.at(-1).result, 'crowd');
});

test('full accounts and combat block the whole settlement including a stale reply', () => {
    for (const cap of ['coins', 'xp', 'claimed']) {
        const k = say(loaded(), 'kin decoy clean');
        const line = talk(k);
        if (cap === 'claimed') while (k.game.claimed.length < RECEIPTS) k.game.claimed.push('other.' + k.game.claimed.length);
        else k.game[cap] = MAX_TOTAL;
        const game = structuredClone(k.game), state = k.serialize();
        assert.ok(talk(k).choices.every(c => c.disabled && c.reason.pt));
        assert.equal(k.choose(line.node, 'keep').ok, false);
        assert.deepEqual(k.game, game);
        assert.deepEqual(k.serialize(), state);
    }
    const k = say(loaded(), 'workers');
    const line = talk(k);
    k.game.duel = {};
    assert.equal(talk(k), null);
    assert.equal(k.choose(line.node, 'plain').ok, false);
    k.game.duel = null;
    go(k, 'plain');
    k.game.duel = {};
    assert.equal(k.resolve('clean').ok, false);
    assert.throws(() => new Knock({ table: k.table, saved: k.serialize() }), RangeError);
});

test('all spoken choices, letters, cues and journal entries use original bounded bilingual lines', t => {
    const seen = checkText({ dispatches, neighbours, copy, signs });
    function listen(k) {
        const line = talk(k);
        checkText(k.describe(), seen);
        checkText(line, seen);
        if (!line) return;
        assert.ok(line.choices.length > 1 && line.choices.length <= 4);
        for (const c of line.choices) for (const word of Object.values(c.text)) assert.ok(word.length <= 70, word);
    }
    for (const path of [
        'read workers relay lost retry plain withdraw back kin relay guard keep read last back public keep kin decoy clean knock',
        'kin plain clean share workers plain crowd share workers plain clean share',
        'public keep public keep public share leave round workers plain lost enough',
        'workers plain clean share workers plain clean keep workers plain guard keep',
        'kin relay guard keep public share workers plain clean knock'
    ]) {
        const k = loaded();
        listen(k);
        for (const id of path.split(' ')) {
            go(k, id);
            listen(k);
        }
        checkText([k.echo('well'), k.echo('milion')], seen);
    }
    assert.ok(seen.size >= 200);
    t.diagnostic(seen.size + ' unique EN/PT pairs checked across dispatches, journal, replies and prompts');
});

test('a seeded rehearsal keeps its three patrols ordered and changes loadouts without moving the patrols', () => {
    assert.deepEqual(makeDispatch(), makeDispatch(1, 'milion', 'decoy', null, 1));
    for (const seed of [0, 1, 200, 0xffffffff]) for (const to of ['milion', 'well']) {
        const rhythms = new Set();
        for (let round = 1; round <= 3; round++) {
            const plain = makeDispatch(seed, to, 'plain', null, round);
            const decoy = makeDispatch(seed, to, 'decoy', null, round);
            const relay = makeDispatch(seed, to, 'relay', 'maria', round);
            assert.deepEqual(plain.gates, decoy.gates);
            assert.deepEqual(plain.gates, relay.gates);
            assert.deepEqual([plain.decoys, relay.decoys, decoy.decoys], [0, 1, 2]);
            assert.ok(plain.grace > relay.grace && relay.grace > decoy.grace);
            assert.equal(plain.kind, 'courier');
            assert.equal(plain.to, to);
            assert.equal(plain.from, 'irene');
            assert.equal(plain.rhythm, plain.gates[0].rhythm);
            rhythms.add(plain.rhythm);
            assert.deepEqual(new Set(plain.gates.map(g => g.rhythm)), new Set(['pause', 'cross', 'echo']));
            for (const [i, gate] of plain.gates.entries()) {
                assert.ok(gate.phase >= 0 && gate.phase < 1);
                assert.ok(Math.abs(gate.at - [.22, .50, .78][i]) < .031);
                assert.equal(Math.abs(gate.side), 1);
                if (i) assert.notEqual(plain.gates[i - 1].side, gate.side);
            }
            plain.gates[0].at = -1;
            assert.deepEqual(makeDispatch(seed, to, 'plain', null, round).gates, decoy.gates);
        }
        assert.equal(rhythms.size, 3);
    }
    for (const bad of [[-1], [NaN], [2 ** 32], ['2'], [3, 'maria'], [2, 'well', 'public'], [1, 'well', 'relay', {}],
        [1, 'well', 'relay', null, -2]]) assert.throws(() => makeDispatch(...bad), RangeError);
});

const folder = new URL('../../../Work/Chronicle/District/', import.meta.url);
const index = new URL('district.json.gz', folder);
test('all six street beats fit on the two actual district walks', {
    skip: !existsSync(index) && 'Prepare the district cache.'
}, t => {
    const d = JSON.parse(gunzipSync(readFileSync(index)));
    const bytes = gunzipSync(readFileSync(new URL(d.navigation.path + '.gz', folder)));
    const ground = new Ground(d.navigation, bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength));
    const stop = id => ground.stop(d.routes, storyData.speakers[id].route, storyData.speakers[id].stop);
    for (const to of ['milion', 'well']) {
        const path = ground.path(stop('irene'), stop(to));
        assert.ok(path.length >= 2);
        const length = path.slice(1).reduce((sum, q, i) => sum + distance(path[i], q), 0);
        for (let i = 0; i < 30; i++) {
            const score = makeDispatch(i, to);
            const parts = [0, ...score.gates.map(g => g.at * length), length];
            assert.ok(parts.slice(1).every((x, j) => x - parts[j] > 9), to + ' needs more room');
        }
        t.diagnostic(to + ' ' + length.toFixed(2) + ' m along ground path');
    }
});

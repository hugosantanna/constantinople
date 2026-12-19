import test from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { Ground } from '../../Engine/ground.mjs';
import { apply, createGame, load, save } from '../../Systems/index.mjs';
import { MAX_TOTAL, RECEIPTS } from '../../Systems/player.mjs';
import { createStory, restoreStory, storyData } from '../index.mjs';
import { rehearse } from '../rehearse.mjs';
import { validateStory } from '../validate.mjs';
import { leads } from '../quay-data.mjs';
import { Quay } from '../quay.mjs';
import { Basket } from '../basket.mjs';
import { Table, privacy } from '../table.mjs';
import * as data from '../table-data.mjs';

const routes = validateStory(storyData).paths;
const prior = Object.entries(leads).flatMap(([end, branch]) => branch.choices.map(c => ({ end, ...c })));
const leon = { x: 0, y: 0 }, changer = { x: 13, y: 0 };
const sites = { leon, changer };
const claim = s => s.startsWith('district.table.');

function choose(chapter, id) {
    const target = chapter.describe().targets[0];
    const line = chapter.talk(target);
    assert.ok(line?.choices.some(c => c.id === id), chapter.state.phase + ' missing ' + id);
    const result = chapter.choose(line.node, id);
    assert.equal(result.ok, true, line.node + ' refused ' + id);
    assert.equal(chapter.choose(line.node, id).ok, false, 'accepted duplicate reply ' + id);
    if (chapter instanceof Table) {
        assert.equal(result.next, chapter.target);
        assert.deepEqual(result.challenge, chapter.challenge);
        assert.deepEqual(result.outcome, chapter.outcome);
        if (result.dialogue) assert.equal(result.dialogue.speaker, target);
        if (result.outcome) {
            const settled = data.settlements[result.outcome.id];
            assert.deepEqual(result.dialogue.text, settled.close);
            assert.deepEqual(chapter.describe().objective, settled.result);
            assert.notDeepEqual(settled.close, settled.result);
            assert.equal(target, ['cords', 'name', 'hired'].includes(id) ? 'changer' : 'leon');
        }
    }
    return result;
}

function say(chapter, path) {
    for (const id of path.split(' ')) {
        if (id.startsWith('+')) {
            const result = chapter.resolve(id.slice(1));
            assert.equal(result.ok, true);
            assert.equal(result.dialogue, null);
            assert.equal(result.next, chapter.target);
            assert.equal(chapter.resolve(id.slice(1)).ok, false);
        } else choose(chapter, id);
    }
    return chapter;
}

function previous(favor, work = 'oven') {
    const { end, id } = prior.find(p => p.work === work);
    const { story, game } = rehearse(routes['#' + end], { bread: 1 });
    const quay = new Quay({ story, game });
    say(quay, 'investigate copy wage ' + id);
    const basket = new Basket({ quay });
    if (favor === 'pair') say(basket, 'terms board add add ask pair');
    else if (['trial', 'water'].includes(favor)) say(basket, 'terms board add ask ' + favor);
    else say(basket, 'terms carry help test guide keep hand ' + favor);
    return basket;
}

function start(favor = 'trial', work) {
    return new Table({ basket: previous(favor, work), sites });
}

function reload(t, saved = structuredClone(t.serialize())) {
    const game = load(save(t.game));
    const story = restoreStory(t.basket.quay.story, { game });
    const quay = new Quay({ story, game, saved: structuredClone(t.basket.quay.serialize()) });
    const basket = new Basket({ quay, saved: structuredClone(t.basket.serialize()) });
    return new Table({ basket, sites, saved });
}

test('all dialogue and outcomes have concise English and Brazilian Portuguese text', t => {
    let count = 0;
    function check(row) {
        if (!row || typeof row !== 'object') return;
        if ('en' in row || 'pt' in row) {
            for (const line of [row.en, row.pt]) {
                assert.ok(line && line.trim() === line && line.length <= 150, line);
                assert.doesNotMatch(line, /[<>\u0000-\u001f]/);
            }
            count++;
            return;
        }
        for (const item of Object.values(row)) check(item);
    }
    check(data);
    assert.ok(count >= 80);
    t.diagnostic(count + ' localised pairs');
});

test('a fresh visitor sees nothing, all nine agreements and three original endings survive the next incident', () => {
    const before = new Table({ basket: new Basket({ quay: new Quay({ game: createGame(), story: createStory() }) }) });
    assert.equal(before.describe(), null);
    assert.equal(before.target, null);
    assert.equal(before.serialize(), null);
    assert.equal(before.talk('changer'), null);
    assert.equal(before.resolve('caught').ok, false);
    assert.equal(before.advance(.1), null);
    const seen = new Set();
    for (const { work } of prior) {
        const t = start('trial', work);
        const b = structuredClone(t.basket.serialize());
        const q = structuredClone(t.basket.quay.serialize());
        const opening = structuredClone(t.basket.quay.story);
        assert.equal(t.serialize(), null);
        assert.equal(t.talk('leon'), null);
        assert.equal(t.talk('changer').speaker, 'changer');
        assert.equal(t.describe().chapter, 'table');
        const next = reload(say(t, 'hands offer turn cloak cords'));
        assert.deepEqual(next.basket.serialize(), b);
        assert.deepEqual(next.basket.quay.serialize(), q);
        assert.deepEqual(next.basket.quay.story, opening);
        seen.add(opening.ending);
    }
    assert.equal(seen.size, 3);
});

test('Zoe’s five bargains grant five distinct advantages, including two timed helps', () => {
    const links = new Set();
    for (const [favor, f] of Object.entries(data.favors)) {
        const t = start(favor);
        const line = choose(t, 'witness').dialogue;
        assert.deepEqual(line.text, f.voice);
        assert.equal(line.prop, 'purse_light');
        links.add(line.text.pt);
        const rush = choose(t, 'step').challenge;
        assert.equal(rush.favor, favor);
        assert.equal(rush.warning, favor === 'circle' ? .28 : 0);
        assert.equal(rush.kind, 'rush');
        assert.equal(t.active, true);
        assert.equal(t.resolve('caught').ok, false);
        assert.equal(t.talk('changer'), null);
        assert.equal(t.resolve('held').next, 'leon');
        const chase = choose(t, 'chase').challenge;
        assert.equal(chase.kind, 'chase');
        assert.equal(chase.lead, favor === 'trial' ? .85 : 0);
        assert.equal(t.resolve('held').ok, false);
        assert.equal(t.resolve('caught').next, 'maria');
        assert.equal(t.talk('maria').prop, 'purse_heavy');
        assert.equal(choose(t, 'listen').dialogue.gesture, 'return_purse');
        assert.equal(choose(t, 'return').next, 'changer');
        assert.equal(t.talk('changer').gesture, 'rub_coin');
        assert.ok(t.talk('changer').choices.some(c => c.id === 'name'));
    }
    assert.equal(links.size, 5);
});

test('every rush, withdrawal, missed alley, direct plea and caught route has a fair settlement', t => {
    const approaches = ['hands', 'step +withdraw', 'step +broken', 'step +held stay',
        'step +held chase +withdraw', 'step +held chase +lost'];
    const seen = new Set();
    let paths = 0;
    for (const [favor, link] of Object.entries(data.favors)) {
        for (const entry of [...approaches, 'step +held chase +caught return']) {
            const caught = entry.endsWith('return');
            const choices = caught ? ['name', 'cords'] :
                ['escort', 'offer turn cloak hired', 'offer turn cloak cords', ...(link.ally ? [link.ally] : [])];
            for (const choice of choices) {
                const run = reload(say(start(favor), entry));
                const before = { xp: run.game.xp, coins: run.game.coins };
                assert.equal(run.talk(run.target).choices.some(c => c.id === 'name'), caught);
                assert.equal(run.complete, false);
                say(run, choice);
                const { id, xp, coins, messenger } = run.outcome;
                assert.equal(run.complete, true);
                assert.equal(run.game.xp, before.xp + xp);
                assert.equal(run.game.coins, before.coins + coins);
                assert.equal(coins, id === 'name' ? 1 : id === 'escort' ? -1 : 0);
                assert.equal(messenger === 'named', id === 'name');
                assert.equal(run.game.claimed.filter(claim).length, 1);
                assert.deepEqual(run.describe().targets, []);
                assert.equal(run.challenge, null);
                assert.ok(run.echo('leon').pt && run.echo('changer').en);
                assert.equal(run.echo('well'), null);
                assert.equal(run.talk('changer'), null);
                assert.equal(run.talk('maria'), null);
                assert.deepEqual(reload(run).outcome, run.outcome);
                paths++;
                seen.add(id);
            }
        }
    }
    assert.deepEqual(seen, new Set(Object.keys(data.settlements)));
    t.diagnostic(paths + ' approaches and settlement choices');
});

test('empty hands stay viable. The cloak can screen the exchange without a camera or resident pack', () => {
    const t = start();
    assert.ok(apply(t.game, { coins: -t.game.coins }).ok);
    say(t, 'hands');
    const offer = t.talk('leon');
    assert.ok(offer.choices.find(c => c.id === 'escort').disabled);
    assert.equal(t.choose(offer.node, 'escort').ok, false);
    say(t, 'offer turn');
    assert.equal(t.blind, true);
    assert.equal(t.observe().hidden, false);
    assert.equal(t.advance(.25), null);
    const next = new Table({ basket: t.basket, saved: t.serialize() });
    say(next, 'cloak cords');
    assert.equal(next.outcome.screen, 'cloak');
    assert.equal(next.game.coins, 0);
    assert.equal(next.outcome.stand, null);
    assert.equal(next.outcome.chase, null);
});

test('a full purse still permits discretion. An exhausted ledger refuses every settlement atomically', () => {
    const t = say(start(), 'step +held chase +caught return');
    const stale = t.talk('changer');
    assert.ok(apply(t.game, { coins: MAX_TOTAL - t.game.coins }).ok);
    const before = structuredClone(t.serialize());
    const choices = t.talk('changer').choices;
    assert.ok(choices.find(c => c.id === 'name').disabled);
    assert.equal(choices.find(c => c.id === 'cords').disabled, false);
    assert.equal(t.choose(stale.node, 'name').ok, false);
    assert.equal(t.game.coins, MAX_TOTAL);
    assert.deepEqual(t.serialize(), before);
    choose(t, 'cords');
    assert.deepEqual(reload(t).outcome, t.outcome);

    const last = say(start('water'), 'hands');
    const line = last.talk('leon');
    const next = structuredClone(last.serialize());
    while (last.game.claimed.length < RECEIPTS) last.game.claimed.push('test.' + last.game.claimed.length);
    const full = structuredClone(last.game);
    assert.ok(last.talk('leon').choices.filter(c => c.delta).every(c => c.disabled));
    for (const id of ['escort', 'pail']) assert.equal(last.choose(line.node, id).ok, false);
    assert.deepEqual(last.game, full);
    assert.deepEqual(last.serialize(), next);
});

test('a glance back breaks privacy. A full turn gives one return cue and survives a mid-walk reload', () => {
    let t = say(start(), 'hands offer turn');
    const away = { a: 0 }, toward = { a: Math.PI };
    assert.equal(t.observe(leon, away).hidden, false);
    assert.equal(t.observe(changer, toward).hidden, false);
    assert.equal(t.observe(changer, away).hidden, true);
    assert.equal(t.advance(NaN, changer, away), null);
    assert.equal(t.advance(10, changer, away), null);
    assert.ok(t.state.progress < .4);
    t.advance(.03, changer, toward);
    assert.equal(t.state.progress, 0);
    const before = t.talk('changer');
    t.advance(.2, changer, away);
    const partial = t.state.progress;
    t = reload(t);
    assert.equal(t.state.progress, partial);
    const events = [];
    for (let i = 0; i < 120; i++) {
        const cue = t.advance(1 / 60, changer, away);
        if (cue) events.push(cue);
    }
    assert.equal(events.length, 1);
    assert.deepEqual(events[0].next, t.describe());
    assert.equal(events[0].result, 'returned');
    assert.equal(t.choose(before.node, 'cloak').ok, false);
    assert.equal(t.blind, false);
    assert.equal(t.state.progress, 0);
    assert.equal(t.observe(changer, away), null);
    choose(t, 'hired');
    assert.equal(reload(t).outcome.screen, 'turned');
});

test('interruption of each physical action restores its own choice and cannot skip a rush', () => {
    for (const path of ['step', 'step +held chase']) {
        const t = say(start(), path);
        const next = reload(t);
        assert.deepEqual(next.describe().noticed, data.chapter.interrupted);
        assert.equal(next.active, false);
        assert.equal(next.game.claimed.filter(claim).length, 0);
        assert.equal(next.resolve('caught').ok, false);
        const id = path.endsWith('chase') ? 'chase' : 'step';
        const replay = choose(next, id);
        assert.deepEqual(replay.challenge, t.challenge);
        assert.equal(next.resolve('withdraw').next, 'leon');
        say(next, 'offer turn cloak cords');
        assert.ok(next.complete);
    }
});

test('invalid table state, mixed chapter receipts, stale choices and combat never settle a claim', () => {
    const t = say(start('water'), 'hands offer turn');
    const record = t.serialize();
    for (const fields of [{ phase: 'unknown' }, { progress: 1 }, { progress: -1 }, { progress: NaN },
        { phase: 'chase' }, { stand: 'broken', chase: 'caught' }, { screen: 'turned' },
        { phase: 'done', decision: 'name' }, { phase: 'done', decision: 'knots' }, { phase: 'reckoning' }]) {
        const saved = structuredClone(record);
        Object.assign(saved.state, fields);
        assert.throws(() => reload(t, saved), RangeError);
    }
    for (const extra of [{ version: 2 }, { bargain: 'six' }, { receipt: 'unknown' }])
        assert.throws(() => reload(t, { ...record, ...extra }), RangeError);
    const blocked = t.talk('changer');
    t.game.duel = {};
    assert.equal(t.advance(.2, changer, { a: 0 }), null);
    assert.equal(t.state.progress, 0);
    assert.equal(t.choose(blocked.node, 'cloak').ok, false);
    t.game.duel = null;
    say(t, 'cloak cords');
    const paid = t.serialize();
    assert.throws(() => reload(t, null), RangeError);
    assert.throws(() => reload(t, record), RangeError);
    paid.state.decision = 'hired';
    assert.throws(() => reload(t, paid), RangeError);
    t.game.claimed = t.game.claimed.filter(k => !claim(k));
    assert.throws(() => reload(t), RangeError);
});

const folder = new URL('../../../../Work/Chronicle/District/', import.meta.url);
const index = new URL('district.json.gz', folder);
test('the actual Stalls to Wagon walk grants privacy on foot with a normal follow view', {
    skip: !existsSync(index) && 'Prepare the district cache.'
}, () => {
    const district = JSON.parse(gunzipSync(readFileSync(index)));
    const bytes = gunzipSync(readFileSync(new URL(district.navigation.path + '.gz', folder)));
    const ground = new Ground(district.navigation, bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength));
    const site = name => ground.stop(district.routes, 'Exchange', name);
    const start = site('Stalls'), finish = site('Wagon');
    const path = ground.path(start, finish);
    assert.ok(path?.length > 1);
    const t = say(new Table({ basket: previous('six'), sites: { leon: start, changer: finish } }), 'hands offer turn');
    let events = 0;
    for (let i = 1; i < path.length; i++) {
        const p = path[i - 1], q = path[i], dx = q.x - p.x, dy = q.y - p.y;
        const frames = Math.ceil(Math.hypot(dx, dy) / 2 * 60);
        const a = Math.atan2(dy, dx);
        for (let j = 1; j <= frames; j++)
            if (t.advance(1 / 60, { x: p.x + dx * j / frames, y: p.y + dy * j / frames }, { a })) events++;
    }
    assert.equal(events, 1);
    assert.equal(t.state.phase, 'reckoning');
    assert.ok(privacy.seconds < .95);
});

import test from 'node:test';
import assert from 'node:assert/strict';
import { Water, waterSites, waterTitle, waterBeat, waterCue } from '../Story/water.mjs';
import { scene, examples, rehearseWater, readWater, waterLink, script, readDraft, lineId } from '../Story/water-rehearse.mjs';
import { tableTitles, knockTitles } from '../Story/chapter-titles.mjs';
import { apply } from '../Systems/index.mjs';
import { Knock } from '../Story/knock.mjs';

function bilingual(t) {
    assert.equal(typeof t?.en, 'string');
    assert.equal(typeof t?.pt, 'string');
    assert.ok(t.en.trim() && t.pt.trim() && t.en.length <= 150 && t.pt.length <= 150, JSON.stringify(t));
}

function choose(w, id) {
    const line = w.talk(w.target);
    assert.ok(line?.node.startsWith('water.'), id);
    assert.ok(line.choices.length > 0 && line.choices.length <= 4);
    bilingual(line.text);
    for (const c of line.choices) bilingual(c.text);
    const result = w.choose(line.node, id);
    assert.ok(result.ok, id);
    bilingual(result.dialogue.text);
    assert.equal(result.next, w.target);
    assert.equal(result.cue, result.dialogue.cue);
    const before = w.serialize();
    assert.ok(!w.choose(line.node, id).ok);
    assert.deepEqual(w.serialize(), before);
    return result;
}

function follow(w, path) {
    for (const id of path.split(' ')) choose(w, id);
    return w;
}

test('Paid letter gates the offer. A neighbourhood round pauses the inquiry and preserves its proof', () => {
    const missing = new Water();
    assert.equal(missing.ready, false);
    assert.equal(missing.describe(), null);
    assert.equal(missing.talk('well'), null);
    const host = scene(), k = host.knock;
    const w = new Water(host);
    assert.equal(w.target, 'well');
    assert.equal(w.talk('leon'), null);
    assert.deepEqual(choose(w, 'wait').effects, []);
    assert.equal(w.serialize(), null);
    follow(w, examples.proof);
    const now = w.serialize();
    assert.ok(k.choose(k.talk('irene').node, 'round').ok);
    const interrupted = new Water({ ...host, saved: now });
    assert.equal(interrupted.damaged, false);
    assert.equal(interrupted.target, null);
    assert.equal(interrupted.describe(), null);
    assert.equal(interrupted.talk('leon'), null);
    assert.ok(k.choose(k.talk('irene').node, 'enough').ok);
    assert.equal(interrupted.target, 'leon');
    assert.equal(interrupted.describe().proof, true);
    k.game.duel = { opponent: 'leon' };
    assert.equal(interrupted.talk('leon'), null);
});

test('Every inherited settlement and third letter works. Naming Maria and paying the carrier reach Leon', () => {
    const lines = new Map();
    for (const ending of Object.keys(tableTitles)) for (const letter of Object.keys(knockTitles)) {
        const host = scene({ ending, letter });
        const w = follow(new Water(host), examples.proof);
        assert.equal(w.serialize().letter, letter);
        assert.equal(w.serialize().receipt, host.knock.receipt);
        lines.set(ending, lineId(w.talk('leon').text));
        follow(w, 'return account');
        assert.equal(w.outcome.id, 'return');
    }
    assert.equal(lines.get('pail'), 'lines.pail');
    assert.equal(lines.get('name'), 'lines.named');
    assert.equal(lines.get('knots'), 'lines.proven');
});

test('Four resolutions. Both clues and either lift order survive a save at every decision', () => {
    const endings = new Set();
    for (const clue of ['tap', 'look']) for (const hand of ['', 'right', 'left', 'right left']) {
        for (const choice of ['repair', 'return', 'buy', 'carry']) {
            const host = scene();
            const game = host.knock.game, xp = game.xp, inventory = { ...game.inventory };
            let w = new Water(host);
            const proof = hand.includes('left');
            const steps = ['ask', 'follow', clue, ...hand.split(' ').filter(Boolean)];
            if (!proof) steps.push('leave');
            if (!proof && choice === 'repair') steps.push('test', 'left');
            steps.push(choice, ...(choice === 'carry' ? ['fill', 'give'] : ['account']));
            for (const id of steps) {
                const page = w.describe();
                bilingual(page.action);
                for (const t of [page.title, page.objective, ...page.log, ...page.clues]) bilingual(t);
                assert.equal(w.complete, false);
                assert.equal(w.outcome, null);
                const result = choose(w, id);
                if (id === 'right') assert.equal(result.dialogue.node, w.talk('water_pan').node);
                const snapshot = w.serialize();
                assert.ok(JSON.stringify(snapshot).length < 210);
                const reloaded = new Water({ ...host, saved: JSON.parse(JSON.stringify(snapshot)) });
                assert.equal(reloaded.damaged, false);
                assert.deepEqual(w.describe(), reloaded.describe());
                assert.deepEqual(reloaded.serialize(), snapshot);
                w = reloaded;
            }
            assert.ok(w.complete && w.describe().done);
            assert.equal(w.target, null);
            assert.equal(w.talk(null), null);
            assert.equal(w.outcome.id, choice);
            assert.equal(w.outcome.clue, clue);
            assert.equal(w.outcome.proof, proof || choice === 'repair');
            assert.equal(w.outcome.cost, Number(choice === 'buy'));
            assert.equal(game.xp, xp);
            assert.deepEqual({ ...game.inventory }, inventory);
            assert.equal(game.coins, 1 - w.outcome.cost);
            assert.equal(game.claimed.filter(x => x === 'district.water.cup').length, w.outcome.cost);
            assert.doesNotThrow(() => new Knock({ table: host.knock.table, saved: host.knock.serialize() }));
            endings.add(w.outcome.text.en);
        }
    }
    assert.equal(endings.size, 4);
});

test('No false proof from a dry basin, unlimited retests, no accidental public choice', () => {
    const w = follow(new Water(scene()), examples.dry);
    assert.equal(w.phase, 'lift');
    assert.equal(w.describe().proof, false);
    const before = w.describe();
    for (let i = 0; i < 5; i++) follow(w, 'leave test right');
    assert.deepEqual(w.describe(), before);
    choose(w, 'leave');
    const line = w.talk('leon');
    assert.deepEqual(line.choices.map(c => c.id), ['test', 'return', 'buy', 'carry']);
    assert.equal(w.choose(line.node, 'repair').ok, false);
    follow(w, 'test left');
    assert.equal(w.describe().hand, 'both');
    assert.deepEqual(w.talk('leon').choices.map(c => c.id), ['repair', 'return', 'buy', 'carry']);
});

test('Coin purchase is atomic. No funds, a missing callback or a failed transaction still allows carrying', () => {
    for (const issue of ['empty', 'busy', 'none', 'vanished', 'funded']) {
        const host = scene({ coins: issue === 'empty' ? 0 : 1 });
        let attempts = 0;
        const take = host.apply;
        host.apply = issue === 'none' ? null : tx => {
            attempts++;
            assert.deepEqual(tx, { coins: -1, key: 'district.water.cup' });
            return issue === 'busy' ? { ok: false } : take(tx);
        };
        const w = follow(new Water(host), examples.proof);
        const line = w.talk('leon');
        const buy = line.choices.find(c => c.id === 'buy');
        if (issue === 'vanished') assert.ok(apply(host.knock.game, { coins: -1 }).ok);
        assert.equal(buy.disabled, issue === 'empty' || issue === 'none');
        if (buy.disabled) bilingual(buy.reason);
        if (issue !== 'funded') {
            const before = w.serialize();
            const result = w.choose(line.node, 'buy');
            assert.ok(!result.ok);
            bilingual(result.reason);
            assert.deepEqual(w.serialize(), before);
            assert.equal(result.events.length, 0);
        }
        assert.equal(attempts, issue === 'busy' ? 1 : 0);
        assert.ok(!line.choices.find(c => c.id === 'carry').disabled);
        follow(w, 'carry fill give');
        assert.equal(w.outcome.id, 'carry');
        assert.ok(!host.knock.game.claimed.includes('district.water.cup'));
    }
});

test('Reject impossible saves and stale nodes. A conflicting payment cannot silently restart', () => {
    const host = scene(), w = follow(new Water(host), examples.proof);
    const prior = w.serialize();
    for (const patch of [{ v: '1' }, { phase: 'repair' }, { extra: true }, { clue: undefined }, { hand: 'near' },
        { receipt: 'forged' }, { letter: 'wake' }, { phase: 'delivery', hand: 'right', choice: 'repair' },
        { phase: 'carry', choice: 'return' }, { phase: 'lift' }, { phase: 'arch' }, { choice: 'carry' }]) {
        const copy = new Water({ ...host, saved: { ...prior, ...patch } });
        assert.equal(copy.damaged, true, JSON.stringify(patch));
        assert.equal(copy.serialize(), null);
    }
    const wager = { ...prior, phase: 'done', choice: 'buy' };
    assert.throws(() => new Water({ ...host, saved: wager }), RangeError);
    for (const id of ['__proto__', 'toString', 1, ['buy'], 'give', null]) {
        assert.equal(w.choose(w.talk('leon').node, id).ok, false);
        assert.deepEqual(w.serialize(), prior);
    }
    const paid = choose(w, 'buy');
    assert.equal(paid.dialogue.text.en.includes('Turn it over'), true);
    for (const saved of [prior, null, { ...w.serialize(), letter: 'fake' }])
        assert.throws(() => new Water({ ...host, saved }), RangeError);
    const reload = new Water({ ...host, saved: w.serialize() });
    assert.equal(reload.target, 'well');
    choose(reload, 'account');
    assert.equal(reload.outcome.id, 'buy');
    assert.equal(host.knock.game.coins, 0);
});

test('Three investigation sites and the wet and dry motion stay consistent without audio', () => {
    bilingual(waterTitle);
    assert.deepEqual(Object.values(waterSites).map(v => v.stop), ['Colonnade', 'Gap', 'Turning']);
    for (const [key, point] of Object.entries(waterSites)) {
        assert.equal(key, point.id);
        assert.equal(point.route, 'WellHouse');
        bilingual(point.name);
        bilingual(point.action);
    }
    for (const kind of ['arch', 'look', 'tap', 'left', 'right', 'pour']) {
        const cue = ['left', 'right'].includes(kind) ? waterCue('lift', kind) : waterCue(kind);
        const phrases = new Set();
        let initial = waterBeat(cue, 0), leaking = false, count = 0;
        for (let n = 0; n <= cue.duration * 200; n++) {
            const b = waterBeat(cue, n / 200);
            for (const key of ['lift', 'fill', 'leak', 'cup', 'stream', 'light', 'tapLeft', 'tapRight'])
                assert.ok(b[key] >= 0 && b[key] <= 1);
            assert.ok(Math.abs(b.tilt) <= .18 && b.cup >= initial.cup && b.fill <= initial.fill);
            if (b.caption) {
                bilingual(b.caption);
                phrases.add(b.caption);
            }
            if (b.leak > 0 && !leaking) count++;
            leaking = b.leak > 0;
            initial = b;
        }
        assert.ok(phrases.size >= 2);
        assert.equal(count, kind === 'left' ? 3 : 0);
        assert.equal(waterBeat(cue, 1.42).tilt, kind === 'left' ? -.18 : kind === 'right' ? .18 : 0);
        const end = waterBeat(cue, cue.duration + 2);
        assert.ok(end.caption === null && !end.tilt && !end.lift && !end.leak);
        assert.equal(end.cup, kind === 'pour' ? 1 : 0);
    }
    assert.equal(waterCue('lift'), null);
    assert.equal(waterCue('tap', 'right'), null);
    assert.deepEqual(waterBeat(null, NaN), waterBeat({}, -1));
});

test('Author rehearsal links preserve causal decisions and bound all imported text', () => {
    for (const path of Object.values(examples)) {
        const run = rehearseWater({ path: path.split(' ') });
        assert.equal(run.blocked, null);
        const url = new URL(waterLink(run, 'pt'), 'http://localhost');
        const same = readWater(url.search);
        assert.deepEqual(same.page, run.page);
        assert.deepEqual(same.history, run.history);
        assert.equal(same.balance, run.balance);
    }
    const short = readWater('?coin=0&steps=ask.follow.look.left.buy.account');
    assert.equal(short.water.phase, 'terms');
    bilingual(short.blocked);
    for (const query of ['steps=' + 'ask.'.repeat(80), 'coin=x', 'steps=__proto__', 'ending=bad', 'letter=constructor'])
        assert.throws(() => readWater(query), RangeError);
    const input = { format: 'water.lines.1', lines: script };
    assert.deepEqual(readDraft(input), input);
    for (const [id, pair] of Object.entries(script)) {
        bilingual(pair);
        assert.equal(lineId(pair), id);
    }
    for (const en of [' ', 'a'.repeat(151), 'text\n', 'x\u202ey', 5, {}]) {
        const clone = structuredClone(input);
        clone.lines['lines.terms'].en = en;
        assert.throws(() => readDraft(clone), RangeError);
    }
    assert.throws(() => readDraft({ ...input, coins: 1 }), RangeError);
    assert.throws(() => readDraft({ ...input, lines: {} }), RangeError);
});

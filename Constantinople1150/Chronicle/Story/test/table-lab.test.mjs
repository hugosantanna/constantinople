import assert from 'node:assert/strict';
import test from 'node:test';
import { settlements, favors, speech } from '../table-data.mjs';
import { readTable, readLink, writeLink, example, retryPath, speakerCards } from '../table-rehearse.mjs';

const at = (steps, other = {}) => readTable({ ...other, path: steps.split(' ') });

test('every example and pinned comparison round-trips with a real prior ledger', () => {
    for (const favor in favors) {
        const original = readTable({ favor, empty: true });
        const before = structuredClone(original.table.game);
        const pinned = example(original, 'hired');
        for (const id of Object.keys(settlements)) {
            const run = example(original, id);
            assert.equal(run.table.outcome.id, id);
            assert.equal(run.table.basket.outcome.id, run.favor);
            assert.equal(run.history.length, run.path.length);
            assert.equal(run.blocked, null);
            assert.equal(run.empty, id !== 'escort');
            const params = writeLink({ lang: 'pt', run, pinned });
            assert.ok(params.toString().length < 200);
            const again = readLink(params);
            assert.equal(again.lang, 'pt');
            assert.equal(again.repaired, false);
            assert.deepEqual(again.run.table.outcome, run.table.outcome);
            assert.deepEqual(again.pinned.table.outcome, pinned.table.outcome);
            assert.deepEqual(again.run.table.game.claimed, run.table.game.claimed);
            assert.equal(again.run.line.text, settlements[id].close);
            assert.notDeepEqual(again.run.line.text, run.table.outcome.text);
            assert.ok(['leon', 'changer'].includes(run.line.speaker));
        }
        assert.deepEqual(original.table.game, before);
    }
});

test('every decision has a route to a settlement. Every speaker can be rehearsed', t => {
    const speakers = new Set(), ids = new Set(), phases = new Set();
    let complete = 0;
    function explore(run) {
        const { table, choices, line, path } = run;
        phases.add(table.state.phase);
        if (line) {
            speakers.add(line.speaker);
            assert.ok(speakerCards[line.speaker].name.pt);
        }
        if (table.complete) {
            complete++;
            ids.add(table.outcome.id);
            assert.equal(choices.length, 0);
            return;
        }
        const moves = choices.filter(c => !c.disabled && c.id !== 'reload');
        assert.ok(moves.length);
        for (const move of moves) {
            assert.ok(move.text.en && move.text.pt);
            const next = readTable({ ...run, path: [...path, move.id] });
            assert.equal(next.blocked, null);
            explore(next);
        }
    }
    for (const favor of Object.keys(favors)) explore(readTable({ favor }));
    assert.deepEqual(speakers, new Set(Object.keys(speakerCards)));
    assert.deepEqual(ids, new Set(Object.keys(settlements)));
    assert.deepEqual(phases, new Set('offer witness rush held chase caught promise truce bargain swap reckoning done'.split(' ')));
    t.diagnostic(complete + ' complete takes, excluding reload loops');
});

test('an interruption, loss or withdrawal reaches the right decision with no campaign writes', () => {
    assert.equal(at('step reload').line.text, speech.rushAgain);
    assert.equal(at('step held chase reload').line.text, speech.chaseAgain);
    const after = at('witness step held chase withdraw offer turn away cords');
    assert.equal(after.table.outcome.chase, 'withdraw');
    assert.equal(after.table.outcome.screen, 'turned');
    assert.deepEqual(retryPath(after), 'witness step held chase withdraw offer'.split(' '));
    assert.deepEqual(retryPath(at('step held chase lost')), ['step', 'held']);
    assert.deepEqual(retryPath(at('witness step broken')), ['witness']);
    assert.equal(retryPath(at('hands')), null);
    assert.ok(at('hands offer turn away').cue?.text.pt);
    let repeatedly = readTable();
    for (let i = 0; i < 6; i++) repeatedly = readTable({ path: [...repeatedly.path, 'step', 'reload'] });
    assert.equal(repeatedly.table.active, true);
    assert.ok(repeatedly.blocked);
    assert.ok(readTable({ path: [...repeatedly.path, 'held', 'chase', 'caught', 'listen', 'return', 'cords'] }).table.complete);
});

test('invalid links cannot inject lines, branches, costs or payment keys', () => {
    for (const params of ['path=' + 'step.'.repeat(25), 'path=<img>', 'favor=constructor', 'empty=x',
        'pin=water', 'pin=pair/0/hands/unknown', 'pin=pair/0/hands', 'path=caught',
        'path=step.held.chase.caught.listen.return.pail']) {
        const { repaired, pinned, run } = readLink(new URLSearchParams(params));
        assert.ok(repaired, params);
        assert.equal(pinned, null);
        assert.equal(run.table.complete, false);
        assert.equal(run.table.game.claimed.some(k => k.startsWith('district.table.')), false);
    }
    const limited = at('hands escort', { empty: true });
    assert.ok(limited.blocked.pt);
    assert.deepEqual(limited.path, ['hands']);
    const pair = at('hands knots', { favor: 'pair' });
    const water = readTable({ ...pair, favor: 'water' });
    assert.deepEqual(water.path, ['hands']);
    assert.equal(water.table.outcome, null);
    assert.throws(() => readTable({ favor: ['pair'] }), RangeError);
    assert.throws(() => example(pair, '__proto__'), RangeError);
    const raw = readLink(new URLSearchParams('lang=fr&text=Injected&coins=9999&key=bad'));
    assert.equal(raw.lang, 'en');
    assert.equal(raw.run.line.text, speech.offer);
    assert.notEqual(raw.run.table.game.coins, 9999);
});

test('a last permitted reload leaves space for the longest ending and its share link', () => {
    const last = at('step reload '.repeat(5).trim());
    assert.equal(last.line.text, speech.rushAgain);
    let run = last;
    for (const id of 'witness step held chase lost offer turn away hired'.split(' ')) {
        assert.ok(run.choices.some(c => c.id === id && !c.disabled));
        assert.ok(!run.choices.some(c => c.id === 'reload'));
        run = readTable({ ...run, path: [...run.path, id] });
        assert.equal(run.blocked, null);
    }
    assert.equal(run.table.outcome.id, 'hired');
    const again = readLink(writeLink({ lang: 'pt', run, pinned: run }));
    assert.equal(again.repaired, false);
    assert.deepEqual(again.run.path, run.path);
    assert.deepEqual(again.pinned.table.outcome, run.table.outcome);
});

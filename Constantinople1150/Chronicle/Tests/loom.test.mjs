import test from 'node:test';
import assert from 'node:assert/strict';
import { DYES, PATTERNS, THREADS, binding, editThread, raised, readDraft, rebind, sampleDraft } from '../Engine/loom.mjs';
import { FIND_ROWS, MARKS, fromLeft, parity, progress, readRepair, repairDraft, startRepair, undoPick } from '../Engine/loom-repair.mjs';
import { bandResult, beginBand, loomTitles, readLoomState, scenes } from '../Story/loom-story.mjs';

test('Each preset makes a bound, portable repeat in every palette', () => {
    for (const id of PATTERNS) for (const key in DYES) {
        const draft = sampleDraft(id, key);
        assert.deepEqual(readDraft(JSON.stringify(draft)), draft);
        assert(binding(draft).bound);
        assert(binding(draft).longest <= 3);
        assert(Object.isFrozen(draft));
        assert(Object.isFrozen(draft.palette));
        assert.deepEqual(draft.palette, DYES[key]);
        assert.throws(() => { draft.palette[0] = 'pink'; });
    }
});

test('A group moves every attached end. Toggling the row never edits a dye', () => {
    const ground = sampleDraft();
    const next = editThread(ground, 'lifts', 0, 4);
    for (let x = 0; x < THREADS; x++) {
        assert.equal(raised(next, x, 0), x % 4 === 2);
        assert.equal(raised(ground, x, 0), x % 2 === 0);
        assert.equal(raised(next, x, 1), x % 2 === 1);
    }
    const threaded = editThread(next, 'groups', 0, 2);
    assert.equal(raised(threaded, 0, 0), true);
    for (const k of ['warp', 'weft', 'palette']) assert.deepEqual(threaded[k], ground[k]);
    assert.deepEqual(rebind(threaded), ground);
});

test('Find loose strands and long floats across the repeat seam', () => {
    const d = sampleDraft();
    const freeRow = editThread(d, 'lifts', 0, 15);
    assert.deepEqual(binding(freeRow).free, [{ axis: 'weft', line: 0 }]);
    const freeEnd = readDraft({ ...d, lifts: '5b'.repeat(12) });
    assert.deepEqual(binding(freeEnd).free.map(k => k.line), [0, 4, 8, 12, 16, 20]);
    const missing = editThread(editThread(d, 'lifts', 23, 5), 'lifts', 1, 5);
    const result = binding(missing);
    assert.equal(result.longest, 5);
    assert.deepEqual(result.span, { axis: 'warp', line: 0, start: 22, length: 5, face: true });
    assert.equal(binding(readDraft({ ...d, groups: '0'.repeat(24) })).free.length, 24);
    assert.equal(binding(readDraft({ ...d, lifts: '0'.repeat(24) })).free.length, 48);
});

test('Do not treat a filename, malformed yarn, oversized JSON or injected CSS as a draft', () => {
    const good = sampleDraft();
    for (const change of [
        { v: 2 }, { warp: 0 }, { weft: '0'.repeat(25) }, { groups: 'x'.repeat(24) },
        { lifts: 'g'.repeat(24) }, { palette: ['url(x)', ...good.palette.slice(1)] },
        { palette: Array(4) }, { seed: 65536 }, { seed: .4 }, { fibre: 'prototype' },
        { pitch: 0 }, { pitch: NaN }, { relief: '50' }, { file: 'C:/data' }
    ]) assert.throws(() => readDraft({ ...good, ...change }));
    for (const bad of [{}, [], ' '.repeat(4097), null, 'not.json']) assert.throws(() => readDraft(bad));
    assert.throws(() => editThread(good, 'warp', 24, 3));
    assert.throws(() => editThread(good, 'groups', 1, 4));
    assert.throws(() => editThread(good, 'lifts', 3, -1));
    assert.throws(() => editThread(good, 'v', 0, 0));
    assert.throws(() => sampleDraft('__proto__'));
});

test('Seven old letters, three slipped picks, two new endings each. Undo and reload every step', () => {
    const seen = new Set(), faults = new Set();
    assert.deepEqual(Object.keys(loomTitles).sort(), Object.keys(scenes).sort());
    for (const ending of Object.keys(scenes)) for (const mark of MARKS) {
        let s = beginBand(ending);
        const take = (verb, id) => {
            const before = s;
            s = progress(s, verb, id);
            assert.notEqual(s, before, verb);
            assert.deepEqual(readRepair(JSON.stringify(s)), s);
            if (s.phase !== 'finished') assert.deepEqual(undoPick(s), before);
        };
        faults.add(s.fault);
        assert.equal(binding(repairDraft(s)).longest, 3);
        assert.throws(() => bandResult(ending, s));
        const damaged = repairDraft(s).lifts;
        const centres = FIND_ROWS.filter(i => damaged[i] === damaged[i - 1] && damaged[i] === damaged[i + 1]);
        assert.deepEqual(centres, [s.fault]);
        for (const i of FIND_ROWS) if (i !== s.fault) assert.equal(progress(s, 'find', i), s);
        assert.equal(undoPick(s), s);
        take('find', s.fault);
        for (let i = s.fault; i < THREADS; i++) {
            assert.equal(s.row, i);
            if (i === 23) {
                assert.equal(s.phase, 'choose');
                assert.equal(progress(s, 'mark', 'injected'), s);
                take('mark', mark);
            }
            assert.equal(fromLeft(i), !fromLeft(i - 1));
            assert.equal(progress(s, 'beat'), s);
            assert.equal(progress(s, 'lift', parity(i - 1)), s);
            take('lift', parity(i));
            take('pass');
            take('beat');
        }
        assert.equal(undoPick(s), s);
        assert.equal(progress(s, 'beat'), s);
        const out = bandResult(ending, s);
        assert.equal(out.mark, mark);
        assert.equal(out.draft.weft.at(-1), mark === 'sign' ? '3' : '0');
        assert.equal(binding(out.draft).longest, 1);
        for (const l of ['en', 'pt']) {
            assert(scenes[ending].opening[l].length > 34);
            assert(out.text[l].length > 30);
            seen.add(out.text[l]);
        }
    }
    assert.equal(seen.size, 28);
    assert.equal(faults.size, 3);
});

test('No skipped rows or late colour changes after restoring a repair', () => {
    const s = startRepair(21);
    for (const forged of [
        { v: 2 }, { row: 21 }, { fault: 23 }, { fault: 20.2 }, { phase: 'finished' }, { phase: 'lift', row: 19 },
        { phase: 'beat', row: 23 }, { phase: 'choose', row: 22 }, { mark: 'sign' },
        { phase: 'finished', mark: 'not-a-colour' }, { balance: 15 }
    ]) assert.throws(() => readRepair({ ...s, ...forged }));
    assert.throws(() => beginBand('toString'));
    assert.throws(() => readRepair(' '.repeat(513)));
    assert.throws(() => bandResult('third', { ...s, phase: 'finished', mark: 'sign' }));
});

test('Save the editor separately from the paid order and verify the letter even for an identical fault', () => {
    for (const ending of Object.keys(scenes)) for (const mark of MARKS) {
        const repair = { ...beginBand(ending), phase: 'finished', mark };
        const draft = editThread(sampleDraft('checks'), 'lifts', 1, 0);
        const saved = { v: 1, lang: 'pt', mode: 'design', ending, draft, repair };
        const json = JSON.stringify(saved);
        assert(Buffer.byteLength(json) < 512);
        const read = readLoomState(json, ending);
        assert.deepEqual(read, saved);
        assert(!binding(read.draft).bound);
        assert(binding(bandResult(read.ending, read.repair).draft).bound);
        for (const change of [{ mode: 'work' }, { lang: 'fr' }, { ending: 'other' },
            { v: 4 }, { draft: {} }, { coins: 20 }, { repair: null }]) {
            assert.throws(() => readLoomState({ ...saved, ...change }));
        }
    }
    const s = { v: 1, lang: 'en', mode: 'repair', ending: 'wake', repair: beginBand('wake'), draft: sampleDraft() };
    assert.throws(() => readLoomState(s, 'third'));
    assert.throws(() => readLoomState({ ...s, ending: 'seven' }, 'seven'));
    assert.throws(() => readLoomState(' '.repeat(4097)));
});

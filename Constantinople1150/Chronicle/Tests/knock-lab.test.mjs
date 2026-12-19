import { test } from 'node:test';
import assert from 'node:assert/strict';
import { tableTitles, knockTitles } from '../Story/chapter-titles.mjs';
import { compare, edit, findThird, practise, readLink, writeLink } from '../Story/knock-rehearse.mjs';
import { makeDispatch } from '../Story/knock.mjs';
import { settlements } from '../Story/table-data.mjs';

const values = page => page.branches.map(b => b.outcome.id);
const read = link => readLink(new URLSearchParams(link));
const enter = (page, i, change) => compare({ ...page, rows: page.rows.map((r, j) => i === j ? edit(r, change) : r) });

test('Each representative agreement leads to seven playable replies with the right fee', () => {
    assert.deepEqual(Object.keys(tableTitles).sort(), Object.keys(settlements).sort());
    const expected = { milion: ['wake', 'supper'], well: ['mornings', 'seven'], irene: ['threshold', 'chorus'] };
    for (const ending of Object.keys(tableTitles)) {
        const first = compare({ ending });
        const seen = new Set(values(first));
        assert.deepEqual(values(first), ['wake', 'third']);
        assert.deepEqual(first.proof, { kin: true, workers: true, thread: true, together: true });
        for (const [to, ids] of Object.entries(expected)) {
            const { rows } = first;
            const page = compare({ ending, rows: [rows[0], rows[1],
                edit(rows[2], { to, decision: 'keep' }), edit(rows[3], { to, decision: 'share' })] });
            assert.deepEqual(values(page), ids);
            for (const { outcome, reply, echoes } of page.branches) {
                seen.add(outcome.id);
                assert.equal(outcome.coins, to === 'irene' ? 2 : 4);
                assert.equal(outcome.xp, 56);
                assert.ok(reply.choices.some(o => o.id === outcome.decision && !o.disabled));
                for (const text of [outcome.text, outcome.close, outcome.letter, knockTitles[outcome.id], ...echoes]) {
                    assert.ok(text.en.length > 3 && text.pt.length > 3 && text.en !== text.pt);
                }
            }
        }
        assert.deepEqual([...seen].sort(), Object.keys(knockTitles).sort());
    }
});

test('An alternate ending uses a fresh ledger and preserves the original costs and wording', () => {
    const first = compare();
    const saved = JSON.stringify(first);
    let next = enter(first, 3, { to: 'irene' });
    assert.equal(next.branches[1].outcome.coins, 2);
    next = enter(next, 3, { to: 'well', result: 'clean', decision: 'share' });
    assert.equal(next.branches[1].outcome.xp, 58);
    assert.equal(next.branches[1].outcome.coins, 4);
    assert.deepEqual(next.branches[0], first.branches[0]);
    assert.equal(JSON.stringify(first), saved);
});

test('Reading the first two letters in public never earns a private witness', () => {
    const closed = read('i=irene.public.public.keep&ii=irene.public.public.share');
    assert.deepEqual(closed.proof, { kin: false, workers: false, thread: false, together: false });
    assert.deepEqual(closed.repaired, [3]);
    assert.deepEqual(values(closed), ['wake', 'mornings']);
    assert.equal(closed.branches[0].outcome.xp, 54);
    assert.equal(closed.branches[0].outcome.coins, 2);
    const solved = findThird(closed);
    assert.equal(solved.branches[1].outcome.id, 'third');
    assert.deepEqual(solved.rows[2], closed.rows[2]);
    assert.equal(solved.rows.filter(({ plan }) => plan === 'relay').length, 1);
    assert.equal(solved.rows.filter(({ plan }) => plan === 'public').length, 1);
});

test('Losing the messenger closes the relay. An independent proof remains available', () => {
    const withMaria = read('i=milion.relay.clean.keep&ii=irene.public.public.share');
    assert.equal(withMaria.link.helper, 'maria');
    assert.equal(withMaria.proof.together, true);
    const alone = compare({ ...withMaria, ending: 'name' });
    assert.deepEqual(alone.repaired, [0, 3]);
    assert.equal(alone.link.helper, null);
    assert.equal(alone.rows[0].plan, 'decoy');
    assert.equal(alone.branches[1].reply.choices.length, 2);
    const solved = findThird(alone);
    assert.deepEqual(solved.rows[0], alone.rows[0]);
    assert.equal(solved.rows[1].to, 'well');
    assert.deepEqual(values(solved), ['wake', 'third']);
    assert.ok(solved.rows.every(r => r.plan !== 'relay'));
    assert.deepEqual(findThird(solved), solved);
});

test('Change only the second decision when the two witnesses lack a private reply', () => {
    const before = read('i=milion.decoy.clean.share&ii=well.plain.crowd.share&alt=irene.public.public.keep');
    const after = findThird(before);
    assert.deepEqual(after.rows[0], before.rows[0]);
    assert.deepEqual(after.rows[1], { ...before.rows[1], decision: 'keep' });
    assert.equal(after.rows[3].to, 'well');
    assert.equal(after.rows[3].decision, 'knock');
});

test('Links preserve the chosen branches and regenerate the exact practice routes', () => {
    for (const lang of ['en', 'pt']) for (const ending of Object.keys(tableTitles)) {
        const page = read('lang=' + lang + '&ending=' + ending + '&ii=well.plain.clean.keep&iii=irene.public.public.share');
        assert.deepEqual(read(String(writeLink(page))), page);
        assert.equal(practise(page, 2), null);
        for (const index of [0, 1, 3]) {
            const route = new URL(practise(page, index), 'http://127.0.0.1');
            assert.equal(route.pathname, '/');
            const q = Object.fromEntries(route.searchParams);
            assert.deepEqual(q, { practice: 'letter', to: page.rows[index].to, plan: page.rows[index].plan,
                ending, round: String(Math.min(index + 1, 3)), lang });
            const score = makeDispatch(page.link.seed, q.to, q.plan, page.link.helper, Number(q.round));
            assert.deepEqual(score, page.scenes[index].challenge);
        }
    }
});

test('URLs carry no text, arbitrary props, campaign state, asset links or rewards', () => {
    const base = compare({ lang: 'pt' });
    for (const param of ['ending=constructor', 'i=irene.public.public.knock', 'ii=well.relay.guard.knock',
        'iii=milion.decoy.clean.keep.extra', 'alt=well.plain.lost.share', 'i=irene.plain.guard.keep',
        'ii=milion.public.public.keep', 'i=' + 'q'.repeat(8000)]) {
        const page = read('lang=pt&' + param);
        assert.equal(page.invalid, true, param);
        assert.equal(String(writeLink(page)), String(writeLink(base)));
    }
    assert.deepEqual(read('lang=pt&script=guest&coins=100&xp=50&packet=unknown'), base);
    assert.throws(() => compare({ rows: [] }), RangeError);
    assert.throws(() => compare({ ending: '__proto__' }), RangeError);
    assert.throws(() => compare({ rows: [0, 1, 2, 3] }), RangeError);
});

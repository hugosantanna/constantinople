import test from 'node:test';
import assert from 'node:assert/strict';
import { act, save } from '../Systems/index.mjs';
import { storyData } from '../Story/index.mjs';
import { Knock } from '../Story/knock.mjs';
import { journeyLabel } from '../Story/journey-label.mjs';
import { example, readTable } from '../Story/table-rehearse.mjs';

function first() {
    return new Knock({ table: example(readTable({ favor: 'trial' }), 'cords').table });
}

function record(k) {
    const b = k.table.basket, q = b.quay;
    return { version: 1, savedAt: 122, script: storyData.id, story: structuredClone(q.story),
        game: JSON.parse(save(q.game)), quay: q.serialize(), basket: b.serialize(),
        table: k.table.serialize(), knock: k.serialize() };
}

function check(k) {
    const state = record(k), text = JSON.stringify(state);
    const en = journeyLabel(state), pt = journeyLabel(text, 'pt-BR');
    assert.equal(en, journeyLabel(text));
    assert.equal(pt, journeyLabel(state, 'pt'));
    assert.ok(en?.startsWith('The Third Knock · '), en);
    assert.ok(pt?.startsWith('A terceira batida · '), pt);
    for (const label of [en, pt]) {
        assert.ok(label.length <= 52, label);
        assert.doesNotMatch(label, /undefined|[<>]/);
    }
    assert.equal(JSON.stringify(state), text);
    return { en, pt };
}

function walk(k, path) {
    let result;
    for (const id of path.split(' ')) {
        const out = k.active ? k.resolve(id) : k.choose(k.talk(k.target ?? 'irene').node, id);
        assert.ok(out.ok, id);
        result = check(k);
    }
    return result;
}

test('untouched courier saves keep the settlement label, active routes retain their destination', () => {
    const k = first(), state = record(k);
    assert.equal(journeyLabel(state), 'The Overturned Table · The red cord');
    delete state.knock;
    assert.equal(journeyLabel(state, 'pt'), 'A banca virada · O cordão vermelho');
    assert.equal(walk(k, 'read workers plain').pt, 'A terceira batida · I · A caminho do poço');
    assert.equal(walk(k, 'lost').en, 'The Third Knock · I · A torn note');
    assert.equal(walk(k, 'retry relay guard').pt, 'A terceira batida · I · Resposta de Zoé');
    assert.equal(walk(k, 'keep read last').en, 'The Third Knock · II · The last reply');
    assert.equal(walk(k, 'kin decoy').en, 'The Third Knock · II · To the Milion');
    assert.equal(walk(k, 'withdraw').pt, 'A terceira batida · II · De volta a Irene');
    assert.equal(walk(k, 'public share public').pt, 'A terceira batida · III · Leitura no pátio');
});

test('all seven final labels differ, and six local letters keep their own section titles', () => {
    const en = new Set(), pt = new Set();
    for (const end of ['public keep', 'public share', 'kin decoy guard keep', 'kin plain clean share',
        'workers relay crowd keep', 'workers plain clean share', 'kin plain clean knock']) {
        const result = walk(first(), 'workers plain clean keep kin decoy clean share ' + end);
        en.add(result.en);
        pt.add(result.pt);
    }
    assert.equal(en.size, 7);
    assert.equal(pt.size, 7);
    const k = first();
    walk(k, 'public keep public keep public share');
    for (let i = 0; i < 6; i++) {
        const next = walk(k, 'round kin relay crowd share');
        const title = k.describe().section;
        assert.ok(next.en.endsWith(title.en));
        assert.ok(next.pt.endsWith(title.pt));
        pt.add(next.pt);
    }
    assert.equal(pt.size, 13);
});

test('malformed letters and clashing duels never appear as a valid save label', () => {
    const k = first();
    walk(k, 'workers plain clean keep kin relay');
    const state = record(k);
    assert.ok(act(k.game, { type: 'duel', id: 'spar' }).ok);
    assert.equal(journeyLabel(record(k)), null);
    for (const knock of [undefined, null, { ...state.knock, receipt: 'bad' }, { ...state.knock, letters: [] },
        { ...state.knock, state: { ...state.knock.state, to: '<script>' } },
        { ...state.knock, post: { index: 2, row: state.knock.letters[0] } }])
        assert.equal(journeyLabel({ ...state, knock }), null);
});

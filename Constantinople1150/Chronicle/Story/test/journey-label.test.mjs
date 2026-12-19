import test from 'node:test';
import assert from 'node:assert/strict';
import { act, createGame, save } from '../../Systems/index.mjs';
import { createStory, storyData } from '../index.mjs';
import { validateStory } from '../validate.mjs';
import { rehearse } from '../rehearse.mjs';
import { Basket } from '../basket.mjs';
import { Quay } from '../quay.mjs';
import { journeyLabel } from '../journey-label.mjs';
import { readTable, example } from '../table-rehearse.mjs';
import { settlements } from '../table-data.mjs';

const paths = validateStory(storyData).paths;
const snapshot = (q, b, table) => ({
    version: 1, savedAt: 17, script: storyData.id, story: structuredClone(q.story),
    game: JSON.parse(save(q.game)), quay: q.serialize(), basket: b?.serialize() ?? null,
    ...(table && { table: table.serialize() })
});
function labels(q, b, table) {
    const record = snapshot(q, b, table);
    const json = JSON.stringify(record);
    const en = journeyLabel(record), pt = journeyLabel(json, 'pt');
    assert.ok(en && pt && en !== pt);
    assert.equal(en, journeyLabel(json, 'en'));
    assert.equal(pt, journeyLabel(record, 'pt-BR'));
    assert.equal(JSON.stringify(record), json);
    assert.ok(en.length <= 52 && pt.length <= 52);
    return [en, pt];
}
function say(task, id) {
    const actor = task.describe().targets[0];
    assert.ok(task.choose(task.talk(actor).node, id).ok);
}

test('readable journey labels use the actual script and agreement and preserve older saves', () => {
    const q = new Quay({ game: createGame(), story: createStory() });
    assert.deepEqual(labels(q), ['The Twelfth Loaf · At the oven', 'O décimo segundo pão · Junto ao forno']);
    const old = snapshot(q);
    delete old.quay;
    delete old.basket;
    assert.equal(journeyLabel(old), labels(q)[0]);
    const endings = new Set();
    for (const ending of Object.keys(storyData.endings)) {
        const path = paths['#' + ending];
        for (let i = 0; i <= path.length; i++) {
            const { story, game } = rehearse(path.slice(0, i), { bread: 1 });
            const pair = labels(new Quay({ story, game }));
            if (i === path.length) endings.add(pair[1]);
        }
    }
    assert.equal(endings.size, 3);
});

test('no ground, renderer or loaded resident is needed to label an ongoing clerk pursuit', () => {
    const { story, game } = rehearse(paths['#thumb'], { bread: 1 });
    const q = new Quay({ story, game });
    say(q, 'investigate');
    const live = snapshot(q);
    live.quay.state.phase = 'shadow';
    live.quay.state.rounds = 1;
    live.quay.trail = { key: 'previous-survey', time: 15, exposure: 0, lost: 0 };
    const before = structuredClone(live);
    assert.equal(journeyLabel(live), 'The Crooked Mast · Following the clerk');
    assert.equal(journeyLabel(live, 'pt'), 'O mastro torto · Seguindo o escrivão');
    assert.deepEqual(live, before);
    say(q, 'copy');
    assert.ok(labels(q)[0].endsWith('Reading the copy'));
    say(q, 'wage');
    assert.ok(labels(q)[0].endsWith('Naming a price'));
    say(q, 'seal');
    const b = new Basket({ quay: q });
    assert.ok(labels(q, b)[1].endsWith('Preço combinado'));
    const mentions = new Set();
    for (const id of ['terms', 'carry', 'help', 'roll', 'roll', 'tuck', 'test', 'cut', 'hand', 'pair']) {
        say(b, id);
        const [en, pt] = labels(q, b);
        assert.ok(en.startsWith('The Empty Basket') && pt.startsWith('A cesta vazia'));
        mentions.add(en);
    }
    assert.equal(mentions.size, 8);
    assert.ok(labels(q, b)[0].endsWith('Two paid hands'));
});

const incident = path => readTable({ path: path.split(' ') }).table;
const details = table => [table.basket.quay, table.basket, table];

test('the previous bargain stays on the slot until a reply. All Table decisions and endings are distinct', () => {
    const first = readTable({ favor: 'water' });
    const original = details(first.table);
    assert.deepEqual(labels(...original), labels(...original.slice(0, 2)));
    assert.equal(labels(...original)[1], 'A cesta vazia · Dívida paga');
    const en = new Set(), pt = new Set();
    function check(table) {
        const pair = labels(...details(table));
        assert.ok(pair[0].startsWith('The Overturned Table · '));
        assert.ok(pair[1].startsWith('A banca virada · '));
        en.add(pair[0]);
        pt.add(pair[1]);
    }
    for (const path of ['witness', 'step', 'step held', 'step held chase', 'step held chase caught',
        'step held chase caught listen', 'hands', 'hands offer', 'hands offer turn', 'hands offer turn cloak']) {
        check(incident(path));
    }
    for (const id of Object.keys(settlements)) check(example(first, id).table);
    assert.equal(en.size, 17);
    assert.equal(pt.size, 17);
});

test('Table slot labels keep active interventions and reject a second simultaneous action or missing receipt', () => {
    for (const [path, mark] of [['step', 'Holding Petros back'], ['step held chase', 'Before the alley'],
        ['hands offer turn', 'Leaving the bowl']]) {
        const table = incident(path);
        const parts = details(table);
        assert.ok(labels(...parts)[0].endsWith(mark));
        assert.ok(act(table.game, { type: 'duel', id: 'spar' }).ok);
        assert.equal(journeyLabel(snapshot(...parts)), null);
    }
    const finished = incident('hands escort');
    const parts = details(finished);
    assert.ok(act(finished.game, { type: 'duel', id: 'spar' }).ok);
    assert.ok(labels(...parts)[1].endsWith('A escolta paga'));
    const paid = snapshot(...parts);
    for (const table of [null, undefined, { ...paid.table, receipt: 'broken' },
        { ...paid.table, state: { ...paid.table.state, decision: '<svg>' } }]) {
        assert.equal(journeyLabel({ ...paid, table }), null);
    }
});

test('broken or unrelated records never supply text to the journey menu', () => {
    const row = snapshot(new Quay({ game: createGame(), story: createStory() }));
    for (const bad of [null, undefined, '{', {}, { ...row, script: 'unknown' },
        { ...row, game: null }, { ...row, savedAt: NaN }, { ...row, version: 2 },
        { ...row, story: { ...row.story, ending: 'witness' } },
        { ...row, story: { ...row.story, history: ['<svg>'] } },
        { ...row, basket: { version: 1, state: { phase: 'done' } } }]) {
        assert.equal(journeyLabel(bad), null);
    }
    assert.equal(journeyLabel({ ...row, label: '<svg>' }), journeyLabel(row));
});

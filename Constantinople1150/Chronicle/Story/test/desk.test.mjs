import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { storyData, restoreStory } from '../index.mjs';
import { validateStory, MAX_DRAFT_BYTES } from '../validate.mjs';
import { Draft, ask, insert, buildScenes, rankScene, search, parseScript, formatScript } from '../desk.mjs';
import { rehearse, locate } from '../rehearse.mjs';

const route = text => text.split(' ');
const original = JSON.stringify(storyData);
const question = { en: 'What holds the bundle?', pt: 'O que prende a trouxa?' };
const answer = { en: 'That little bit of blue.', pt: 'Aquele pedacinho azul.' };
const check = validateStory(storyData);

test('the desk covers every cue and previews each chapter and ending', () => {
    const scenes = buildScenes(storyData, check);
    assert.deepEqual(scenes.slice(0, 6).map(s => s.root), ['oven', 'loom', 'staff', 'counter', 'shutter', 'arch']);
    const nodes = new Set();
    const outcomes = new Set();
    for (const scene of scenes) {
        const map = rankScene(scene);
        const occupied = new Set();
        for (const id of scene.vertices) {
            const { x, y } = map.points.get(id);
            assert.ok(x >= 0 && y >= 0 && x < map.columns && y < map.rows);
            assert.ok(!occupied.has(x + '/' + y));
            occupied.add(x + '/' + y);
            if (id.startsWith('#')) outcomes.add(id.slice(1));
            else if (id !== '@') nodes.add(id);
        }
        for (const edge of scene.links) assert.ok(map.points.get(edge.from).x < map.points.get(edge.to).x);
    }
    assert.deepEqual(nodes, new Set(Object.keys(storyData.nodes)));
    assert.deepEqual(outcomes, new Set(Object.keys(storyData.endings)));
});

test('side questions are reversible even across another interview or a saved duel', () => {
    const data = structuredClone(storyData);
    const id = ask(data, 'loom', question, answer);
    const entry = 'loom/' + id;
    const ret = id + '/back';
    const report = validateStory(data);
    assert.deepEqual(report.errors, []);
    assert.equal(report.stats.nodes, check.stats.nodes + 1);
    assert.equal(report.stats.responses, check.stats.responses + 2);
    const initial = route('oven/claims strip/listen');
    const steps = route('staff/bout @/yielded yielded/aside price/fray mend/thanks');
    const mid = rehearse([...initial, entry, ...steps], { data });
    assert.equal(mid.blocked, null);
    assert.equal(mid.conversations[0].text.en, answer.en);
    assert.deepEqual(restoreStory(mid.story, mid), mid.story);
    const resumed = rehearse([...mid.story.history, ret], { data });
    const normal = rehearse([...initial, ...steps], { data });
    assert.deepEqual(resumed.story, normal.story);
    assert.deepEqual(resumed.game, normal.game);
    assert.deepEqual(restoreStory(resumed.story, resumed), normal.story);
    assert.throws(() => ask(data, 'loom', question, answer), RangeError);
    assert.equal(JSON.stringify(storyData), original);
});

test('inserting a beat preserves the prior payment and all later choices', () => {
    const data = structuredClone(storyData);
    const id = insert(data, 'second', 0, answer, question);
    const report = validateStory(data);
    assert.ok(report.ok, report.errors.join('\n'));
    const before = [...check.paths.second, 'second/coin'];
    const old = rehearse(before);
    const changed = rehearse([...before, id + '/continue'], { data });
    assert.equal(changed.blocked, null);
    assert.equal(changed.conversations[0].node, 'news');
    assert.deepEqual(old.game, changed.game);
    assert.equal(old.game.coins, 2);
    assert.deepEqual(old.info, changed.info);
    assert.throws(() => insert(data, 'strip', 0, question, answer), RangeError);
});

test('accent-insensitive search includes variant, response and ending text in either language', () => {
    assert.ok(search(storyData, 'Leao').some(hit => hit.id === 'staff'));
    assert.ok(search(storyData, 'cortina').some(hit => hit.id === '#witness' && hit.variant === 0));
    assert.ok(search(storyData, 'claimS.').some(hit => hit.id === 'debt' && hit.choice === 0));
    assert.deepEqual(search(storyData, '    '), []);
});

test('rehearsal finds a playable setup but never silently alters the real player', () => {
    const initial = { build: 'runner', coins: 0, bread: 0 };
    const purchase = locate([...check.paths.second, 'second/bread'], initial);
    assert.equal(purchase.result.blocked, null);
    assert.equal(purchase.settings.bread, 1);
    const inspect = locate(check.paths.light, initial);
    assert.equal(inspect.settings.build, 'scribe');
    const data = structuredClone(storyData);
    data.nodes.strip.choices[1].stat.min = 6;
    const blocked = locate(check.paths.light, { ...initial, data });
    assert.equal(blocked.result.blocked.step, 'strip/stitch');
    assert.deepEqual(initial, { build: 'runner', coins: 0, bread: 0 });
});

test('typing is one undo group and restoring the original is reversible', () => {
    const desk = new Draft();
    for (const text of ['A', 'An', 'Ana']) desk.edit(data => { data.nodes.oven.text.en = text; }, 'first');
    assert.equal(desk.changed, true);
    assert.equal(desk.undo.length, 1);
    desk.replace(storyData);
    assert.equal(desk.changed, false);
    assert.ok(desk.move());
    assert.equal(desk.data.nodes.oven.text.en, 'Ana');
    assert.ok(desk.move());
    assert.equal(desk.changed, false);
    assert.ok(desk.move(true));
    assert.equal(desk.data.nodes.oven.text.en, 'Ana');
    desk.edit(data => { data.nodes.oven.text.en = 'Elsewhere'; });
    assert.equal(desk.move(true), false);
    for (let i = 0; i < 70; i++) desk.edit(data => { data.nodes.oven.text.en += '!'; });
    assert.ok(desk.undo.length <= 48);
    assert.equal(JSON.stringify(storyData), original);
});

test('JSON round-trips without a formatting-only diff and rejects oversized or broken files', async () => {
    const source = await readFile(new URL('../story.json', import.meta.url), 'utf8');
    const { data } = parseScript('\uFEFF' + source);
    assert.equal(formatScript(data).trim(), source.replaceAll('\r', '').trim());
    assert.throws(() => parseScript('{'), SyntaxError);
    assert.throws(() => parseScript('[]'), RangeError);
    assert.throws(() => parseScript('Ç'.repeat(MAX_DRAFT_BYTES / 2 + 1)), RangeError);
});

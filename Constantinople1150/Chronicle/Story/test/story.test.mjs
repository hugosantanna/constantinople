import test from 'node:test';
import assert from 'node:assert/strict';
import { existsSync } from 'node:fs';
import { readFile } from 'node:fs/promises';
import { act, advance, apply, catalog, createGame, load, save } from '../../Systems/index.mjs';
import { choose, createStory, describe, resolveDuel, restoreStory, storyData as d, talk } from '../index.mjs';
import { validateStory } from '../validate.mjs';
import { locate, rehearse } from '../rehearse.mjs';

const path = text => text.split(' ');
const open = path('oven/claims strip/listen');
const weaver = path('loom/stitches needle/sister thebes/silence secret/pledge');
const porter = path('staff/hear price/fray mend/thanks');
const decide = [...open, ...weaver, ...porter];
const well = path('news/well shutter/bread message/read wax/count rope/receive');
const cross = [...decide, 'counter/divide', ...well];
const audit = validateStory(d);

function run(history, options) {
    const result = rehearse(history, options);
    assert.equal(result.blocked, null, JSON.stringify(result.blocked));
    const game = load(save(result.game));
    const copy = restoreStory(JSON.stringify(result.story), { data: result.data, game });
    assert.deepEqual(copy, result.story);
    return result;
}

test('all default lines, branches, responses, objectives, props and endings are playable', () => {
    assert.deepEqual(audit.errors, []);
    assert.deepEqual(audit.warnings, []);
    assert.equal(audit.stats.nodes, Object.keys(d.nodes).length);
    assert.equal(audit.stats.responses, Object.values(d.nodes).reduce((n, row) => n + row.choices.length, 0));
    assert.equal(audit.stats.stages, d.stages.length);
    assert.equal(audit.stats.endings, Object.keys(d.endings).length);
    assert.ok(audit.stats.longest < 128);
    for (const [node, row] of Object.entries(d.nodes)) {
        assert.ok(audit.paths[node], node);
        const lines = [row.text, ...row.variants?.map(v => v.text) ?? []];
        for (const [n, text] of lines.entries()) {
            const key = node + '.' + (n ? n - 1 : 'base');
            assert.ok(audit.examples[key], key);
            const { result } = locate(audit.examples[key]);
            assert.equal(result.blocked, null, key);
            assert.equal(result.conversations.find(c => c.node === node)?.text, text);
        }
        for (const choice of row.choices) {
            const key = node + '/' + choice.id;
            const route = [...audit.examples[key], key];
            const { result, settings } = locate(route);
            assert.equal(result.blocked, null, key);
            run(route, settings);
        }
    }
    for (const stage of d.stages) {
        const { result } = locate(audit.examples['stage:' + stage.id]);
        assert.equal(result.info.stage, stage.id);
    }
    for (const id of Object.keys(d.endings)) {
        const { result } = locate(audit.paths['#' + id]);
        assert.equal(result.info.ending.id, id);
    }
});

test('a player with no food, money or combat wins can reach every ending in every background', () => {
    for (const build of Object.keys(catalog.builds)) {
        for (const id of Object.keys(d.endings)) {
            const { info, story, game } = run(audit.paths['#' + id], { build, coins: 0, bread: 0 });
            assert.equal(info.ending.id, id);
            assert.equal(info.complete, true);
            assert.equal(info.log.at(-1).id, id);
            assert.equal(info.markers.length, 0);
            assert.equal(game.coins, id === 'thread' ? 1 : 2);
            assert.ok(game.xp >= 50 && game.xp < 125);
            assert.equal(game.points, 1);
            assert.equal(game.inventory.blue_strip, undefined);
            assert.equal(game.inventory.wax_tablet, undefined);
            assert.equal(story.duel, null);
            for (const speaker of Object.keys(d.speakers)) assert.equal(talk(story, speaker), null);
        }
    }
    const hard = run([...open, ...porter, ...weaver, 'counter/worker',
        ...path('news/well shutter/bread message/read wax/game zeno/sum rope/receive arch/twelve again/thirteen voice/leave silent_end/finish')]);
    assert.equal(hard.game.level, 2);
});

test('markers travel from the registered district sites to matching route stops', async t => {
    const root = new URL('../../../District/', import.meta.url);
    const places = await readFile(new URL('Tools/places.py', root), 'utf8');
    const available = [];
    for (const speaker of Object.values(d.speakers)) {
        const site = places.split('\n').find(line => line.includes("('" + speaker.site + "',("));
        assert.ok(site?.includes("'" + speaker.route + "','" + speaker.stop + "'"), speaker.site);
        assert.ok(site.includes(speaker.place.en) && site.includes(speaker.place.pt));
        const path = new URL('Saved/DistrictReview/' + speaker.route + '.json', root);
        if (!existsSync(path)) continue;
        const route = JSON.parse(await readFile(path, 'utf8'));
        assert.ok(route.stops.some(([stop, x, y, z]) => stop === speaker.stop && [x, y, z].every(Number.isFinite)));
        available.push(speaker.site);
    }
    t.diagnostic(available.length + ' optional generated routes checked against the authored stops');
});

test('you can walk away from either interview and come back to the same question', () => {
    const { story, game } = run([...open, 'loom/sick', 'staff/hear']);
    const ctx = { game, apply };
    assert.equal(talk(story, 'irene', ctx).node, 'skein');
    assert.equal(talk(story, 'leon', ctx).node, 'price');
    assert.equal(talk(story, 'anna', ctx), null);
    run([...story.history, 'skein/mend', 'price/blue', 'inside/flip', 'mend/thanks',
        'needle/edge', 'thebes/silence', 'secret/caution', 'counter/carrier']);
    const first = run([...open, ...porter]);
    assert.equal(first.info.stage, 'loom');
    assert.equal(first.conversations[0].text, d.nodes.loom.variants[0].text);
    assert.equal(run(decide).info.stage, run([...open, ...porter, ...weaver]).info.stage);
});

test('every bread settlement leaves a distinct memory in Zoe’s mouth and the ledger', () => {
    const outcomes = [
        ['counter/divide', 'shared', 3, 1],
        ['counter/worker', 'spinner', 3, 1],
        ['counter/carrier', 'porter', 3, 1],
        ['counter/extra second/coin', 'bought', 2, 1],
        ['counter/extra second/bread', 'given', 3, 0]
    ];
    const replies = new Set();
    for (const [response, entry, coins, bread] of outcomes) {
        const { info, conversations, game } = run([...decide, ...path(response), 'news/well'], { bread: 1 });
        assert.equal(info.log.at(-1).id, entry);
        assert.equal(game.coins, coins);
        assert.equal(game.inventory.bread ?? 0, bread);
        replies.add(conversations[0].text.en);
    }
    assert.equal(replies.size, outcomes.length);
});

test('an empty purse leaves a clear way back, with no partial charges or journal spam', () => {
    const base = run(decide, { coins: 0 });
    const { story, game } = run([...decide, 'counter/extra'], { coins: 0 });
    const ctx = { game, apply };
    for (let n = 0; n < 150; n++) {
        for (const id of ['coin', 'bread']) {
            const result = choose(story, 'second', id, ctx);
            assert.equal(result.ok, false);
            assert.ok(result.reason.en && result.reason.pt);
            assert.deepEqual(game, base.game);
        }
        assert.ok(choose(story, 'second', 'back', ctx).ok);
        assert.deepEqual(story, base.story);
        assert.ok(choose(story, 'counter', 'extra', ctx).ok);
    }
    const again = run(path('oven/stranger debt/show strip/later'));
    assert.deepEqual(again.story, createStory());
    assert.equal(again.conversations[0].node, 'oven');
});

test('stats and earlier choices control distinct ways to read the material evidence', () => {
    const options = [
        ['scribe', ['oven/claims'], 'strip/stitch', 'light'],
        ['porter', open, 'staff/lift', 'lift'],
        ['runner', cross.slice(0, -1), 'rope/catch', 'catch']
    ];
    for (const [build, start, choice, destination] of options) {
        const blocked = rehearse([...start, choice], { build: build === 'runner' ? 'porter' : 'runner' });
        assert.equal(blocked.blocked.step, choice);
        assert.equal(blocked.story.history.length, start.length);
        const { transcript } = run([...start, choice], { build });
        assert.equal(transcript.at(-1).result.dialogue.node, destination);
    }
    const inspection = run(path('oven/claims strip/stitch light/listen staff/hear price/light'), { build: 'scribe' });
    assert.ok(inspection.story.flags.includes('matched'));
    const blind = rehearse([...open, 'staff/hear', 'price/light']);
    assert.equal(blind.blocked.step, 'price/light');
    const hole = run([...cross.slice(0, -1), ...path('rope/catch catch/take arch/thirteen voice/proof proof/thread')]);
    assert.equal(hole.conversations[0].text, d.nodes.test.variants[0].text);
    assert.equal(d.nodes.strip.prop, 'selvedge_b'); // Zoe has the three short stitches.
    assert.equal(d.nodes.price.prop, 'selvedge_a'); // Leon has the long end stitch.
});

test('a broken promise and a message tested in private change the ending', () => {
    const expose = path('arch/thirteen voice/witness public/say public_end/finish');
    const broken = run([...cross, ...expose]);
    const free = run([...cross.map(step => step === 'secret/pledge' ? 'secret/caution' : step), ...expose]);
    assert.equal(broken.info.ending.text, d.endings.witness.variants[0].text);
    assert.equal(free.info.ending.text, d.endings.witness.text);
    const checked = run([...cross, ...path('arch/thirteen voice/proof proof/challenge test/reply reply_end/hire')]);
    assert.equal(checked.info.ending.text, d.endings.thread.variants[0].text);
    const withdrawn = run([...cross, ...path('arch/thirteen voice/proof proof/reply reply_end/carry silent_end/finish')]);
    assert.equal(withdrawn.info.ending.id, 'thumb');
});

test('only a completed bout resumes Leon, including a save during the fight', () => {
    const { story, game } = run([...open, 'loom/stitches']);
    const accepted = choose(story, 'staff', 'bout', { game, apply });
    assert.deepEqual(accepted.effects, [{ type: 'duel', id: 'leon' }]);
    assert.equal(talk(story, 'irene'), null);
    assert.ok(act(game, { type: 'duel', id: story.duel }).ok);
    advance(game, .25);
    const loaded = { game: load(save(game)), apply };
    const copy = restoreStory(story, loaded);
    assert.equal(copy.duel, 'leon');
    assert.equal(resolveDuel(copy, 'won', loaded).ok, false);
    const { events, ok } = act(loaded.game, { type: 'yield' });
    assert.ok(ok);
    const end = events.find(e => e.type === 'duelEnd');
    const result = resolveDuel(copy, end.outcome, loaded);
    assert.equal(result.dialogue.node, 'yielded');
    assert.equal(talk(copy, 'irene', loaded).node, 'needle');
    assert.equal(resolveDuel(copy, 'won', loaded).ok, false);
    assert.deepEqual(restoreStory(copy, loaded), copy);
    for (const outcome of ['won', 'lost', 'yielded']) {
        const sim = run([...open, 'staff/bout', '@/' + outcome]);
        assert.equal(sim.conversations.find(x => x.speaker === 'leon').node, outcome);
        assert.equal(sim.game.xp, 4 + (outcome === 'won' ? catalog.encounters.leon.reward.xp : 0));
    }
});

test('rejected interactions cannot move the cursor or pay out twice', () => {
    const { story, game } = run(['oven/claims']);
    const snapshot = structuredClone(story);
    const initial = structuredClone(game);
    const ctx = { game, apply };
    assert.equal(resolveDuel(story, 'won', ctx).ok, false);
    assert.equal(choose(story, 'strip', 'listen').ok, false);
    for (const bad of ['__proto__', 'constructor', 'missing', 'counter', ['strip'], null]) {
        assert.equal(choose(story, bad, 'listen', ctx).ok, false);
        assert.equal(talk(story, bad, ctx), null);
    }
    const race = { game, apply: (_s, _d, opts) => ({ ok: !!opts?.dryRun, reason: 'claimed' }) };
    assert.equal(choose(story, 'strip', 'listen', race).ok, false);
    assert.deepEqual(snapshot, story);
    assert.deepEqual(initial, game);
    assert.ok(choose(story, 'strip', 'listen', ctx).ok);
    const after = structuredClone(game);
    assert.equal(choose(story, 'strip', 'listen', ctx).ok, false);
    assert.deepEqual(game, after);
});

test('replay rebuilds trusted facts and rejects damaged history or a mismatched player', () => {
    const { story, game } = run(cross);
    const mismatches = [
        { ...game, xp: 0 },
        { ...game, claimed: [] },
        { ...game, claimed: [...game.claimed, 'loaf_dispatch'] },
        { ...game, inventory: { ...game.inventory, blue_strip: 2 } }
    ];
    for (const wrong of mismatches) assert.throws(() => restoreStory(story, { game: wrong }), RangeError);
    assert.deepEqual(restoreStory({ ...story, flags: ['won'], log: [], ending: 'thumb' }, { game }), story);
    const invalid = [
        '', '{', {}, { ...story, version: 0 }, { ...story, history: new Array(129).fill('oven/later') },
        ...['@/won', 'oven/claims/bad', 'oven/later', 'counter/worker', 'constructor/constructor', null]
            .map(entry => ({ ...story, history: [entry] }))
    ];
    for (const broken of invalid) assert.throws(() => restoreStory(broken), RangeError);
    const short = rehearse(['oven/claims', 'strip/stitch'], { build: 'scribe' });
    assert.throws(() => restoreStory(short.story, { game: createGame('runner') }), RangeError);
});

test('invalid localization, unsafe routes and expensive dead ends are rejected before preview', () => {
    const cases = [
        [d => { d.nodes.oven.text.pt = ' '; }, 'text.pt'],
        [d => { d.nodes.oven.text.en = 'bad\nline'; }, 'text.en'],
        [d => { d.nodes.oven.choices[1].id = 'claims'; }, 'duplicate'],
        [d => { d.speakers.anna.route = 'Another'; }, 'district actor'],
        [d => { d.nodes.loom.prop = 'ghost'; }, 'Unknown prop'],
        [d => { d.nodes.loom.gesture = 'ghost'; }, 'performance cue'],
        [d => { d.nodes.oven.choices[0].next = 'loom'; }, 'destination'],
        [d => { d.nodes.debt.choices[0].next = 'debt'; }, 'loop'],
        [d => { d.nodes.light.choices[0].delta.items = { bread: 1 }; }, 'underflow'],
        [d => { d.nodes.strip.choices[0].delta.key = 'loaf_weaver'; }, 'twice'],
        [d => { d.nodes.wax.choices[0].set = ['constructor']; }, 'flags'],
        [d => { d.nodes.news.choices[0].delta = { coins: -1, key: 'fare' }; }, 'empty purse'],
        [d => { d.nodes.silent_end.choices[0].delta.items = { wax_tablet: -1 }; }, 'Unresolved quest item'],
        [d => { d.nodes.shutter.variants.unshift({ all: ['sent'], text: { en: 'A', pt: 'B' } }); }, 'never shown'],
        [d => { d.nodes.light.choices[0].delta.xp = null; }, 'Invalid receipt'],
        [d => { d.nodes.oven.choices[2].log = 'order'; }, 'untouched']
    ];
    for (const [edit, pattern] of cases) {
        const draft = structuredClone(d);
        edit(draft);
        const checked = validateStory(draft);
        assert.equal(checked.ok, false, pattern);
        assert.ok(checked.errors.some(line => line.includes(pattern)), checked.errors.join('\n'));
    }
});

test('a local script can change bilingual dialogue without mutating or replacing the game', () => {
    const draft = structuredClone(d);
    draft.nodes.oven.text = { en: 'Listen to the crust.', pt: 'Escute a casca.' };
    draft.nodes.debt.text.en = 'A'.repeat(151);
    const status = validateStory(draft);
    assert.equal(status.ok, true);
    assert.equal(status.warnings.length, 1);
    const { conversations } = run([], { data: draft });
    assert.equal(conversations[0].text.pt, 'Escute a casca.');
    assert.notDeepEqual(d.nodes.oven.text, conversations[0].text);
});

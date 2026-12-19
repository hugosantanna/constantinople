import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import test from 'node:test';
import { gunzipSync } from 'node:zlib';
import { Campaign } from '../../Engine/campaign.mjs';
import { Ground, distance } from '../../Engine/ground.mjs';
import { storyData } from '../index.mjs';
import { MarginBook, reach } from '../margin-book.mjs';
import { codas, objects, pairs, references } from '../margin-data.mjs';
import { rehearse } from '../rehearse.mjs';
import { validateStory } from '../validate.mjs';

const ids = objects.map(item => item.id);
const all = { version: 1, found: ids };
const linked = book => pairs.filter(pair => book.connection(pair.members[0])).length;

test('every bilingual observation has one partner, a recovery hint and a fixed source', () => {
    const translated = text => {
        for (const language of ['en', 'pt']) {
            assert.equal(typeof text[language], 'string');
            assert.ok(text[language].trim() && text[language].length <= 220);
        }
    };
    const book = new MarginBook();
    assert.equal(objects.length, 6);
    assert.equal(new Set(ids).size, objects.length);
    assert.equal(pairs.length, 3);
    assert.deepEqual(pairs.flatMap(pair => pair.members).sort(), [...ids].sort());
    for (const item of objects) {
        assert.ok(!Object.hasOwn(storyData.speakers, item.id));
        assert.equal(book.partner(book.partner(item.id)), item.id);
        for (const key of ['name', 'title', 'place', 'action', 'clue', 'prompt', 'description',
            'hint', 'finding', 'fact', 'limit']) translated(item[key]);
        assert.ok(item.options[item.correct]);
        assert.equal(item.options.length, 3);
        item.options.forEach(translated);
        assert.ok(item.sources.length);
        for (const key of item.sources) {
            const source = references[key];
            translated(source.title);
            const url = new URL(source.link);
            assert.equal(url.protocol, 'https:');
            assert.ok(['www.cambridge.org', 'assets.cambridge.org', 'www.metmuseum.org', 'www.persee.fr',
                'www.thebyzantinelegacy.com', 'anthologiagraeca.org', 'www.mthv.gr', 'telota.bbaw.de',
                'istanbul-su.rich.ru.nl'].includes(url.hostname));
        }
    }
    for (const pair of pairs) {
        translated(pair.title);
        translated(pair.default);
        for (const [, line] of pair.lines) translated(line);
    }
    for (const line of Object.values(codas)) translated(line);
});

test('all 720 orders permit retries, saving and exactly three completed pairs', () => {
    let orders = 0;
    function visit(saved, remaining) {
        for (const id of remaining) {
            const book = new MarginBook();
            assert.equal(book.restore(saved), true);
            const clue = book.item(id);
            for (const guess of [null, String(clue.correct), -1, 3, (clue.correct + 1) % 3]) {
                assert.equal(book.answer(id, guess), false);
                assert.deepEqual(book.serialize(), saved);
            }
            const before = linked(book);
            const partner = book.knows(book.partner(id));
            assert.equal(book.answer(id, clue.correct), true);
            assert.equal(book.answer(id, clue.correct), false);
            assert.equal(book.found, saved.found.length + 1);
            assert.equal(linked(book), before + Number(partner));
            if (book.complete) {
                orders++;
                assert.equal(linked(book), 3);
            } else visit(book.serialize(), remaining.filter(key => key !== id));
        }
    }
    visit({ version: 1, found: [] }, ids);
    assert.equal(orders, 720);
});

test('missing and stale saves are isolated from the player and checked before restore', () => {
    const book = new MarginBook();
    assert.ok(book.restore(all));
    const independent = book.serialize();
    independent.found.length = 0;
    assert.equal(book.complete, true);
    for (const save of [{}, { ...all, version: 2 }, { ...all, found: 6 }, { ...all, found: [ids[0], ids[0]] },
        { ...all, found: [...ids, 'bad'] }, { ...all, found: ['constructor'] }, { ...all, found: [null] }]) {
        assert.equal(book.restore(save), false);
        assert.equal(book.complete, true);
    }
    assert.ok(book.restore(null)); // A journey from before the notebook existed.
    assert.equal(book.found, 0);
    assert.equal(book.connection('ghost'), null);
    assert.equal(book.answer('ghost', 0), false);
});

test('a real settlement changes both notes and keeps its claims and inventories intact', () => {
    const book = new MarginBook();
    book.restore(all);
    const routes = validateStory(storyData);
    for (const pair of pairs) {
        const [first, second] = pair.members;
        assert.equal(book.connection(first).text, pair.default);
        // Use reachable dialogue histories, including optional paid paths.
        const variants = new Set([pair.default]);
        for (const path of Object.values({ ...routes.paths, ...routes.examples })) {
            const { story, game, blocked } = rehearse(path, { bread: 1 });
            if (blocked) continue;
            const before = JSON.stringify([story, game]);
            const note = book.connection(first, story);
            assert.deepEqual(note, book.connection(second, story));
            variants.add(note.text);
            assert.equal(JSON.stringify([story, game]), before);
        }
        for (const [flag, line] of pair.lines)
            assert.ok(variants.has(line), 'A real campaign could not show ' + flag);
    }
});

test('the sixth study adds an ending-specific note and follows later settlements', () => {
    const book = new MarginBook();
    assert.equal(book.coda(), null);
    assert.ok(book.restore({ ...all, found: ids.slice(1) }));
    assert.equal(book.coda({ ending: 'witness' }), null);
    assert.ok(book.answer(ids[0], objects[0].correct));
    assert.equal(book.coda(), codas.default);
    for (const ending of ['unfamiliar', 'constructor', 'toString'])
        assert.equal(book.coda({ ending }), codas.default);
    const endings = Object.keys(storyData.endings);
    assert.deepEqual(Object.keys(codas).sort(), [...endings, 'default'].sort());
    for (const lang of ['en', 'pt']) {
        const lines = new Set([book.coda()[lang]]);
        for (const ending of endings) lines.add(book.coda({ ending })[lang]);
        assert.equal(lines.size, endings.length + 1);
    }
});

test('nearby checks reject missing stops, wrong floors, invalid positions and walls', () => {
    const home = objects[0];
    const routes = { [home.route]: { [home.stop]: [3, 4, -.4, 4, 90] } };
    const ground = { nearest: (x, y) => ({ x, y, z: -.4 }), trace: () => 1 };
    const book = new MarginBook({ ground, routes });
    assert.equal(book.markers.length, 1);
    const mark = book.markers[0];
    assert.equal(mark.a, (home.offset?.yaw ?? 90) * Math.PI / 180);
    assert.equal(mark.pitch, (home.offset?.pitch ?? 4) * Math.PI / 180);
    assert.equal(book.nearest(mark).id, home.id);
    assert.equal(book.nearest(null), null);
    assert.equal(book.nearest({ x: NaN, y: 4 }), null);
    assert.equal(book.nearest({ ...mark, z: 2.6 }), null);
    assert.equal(book.nearest({ ...mark, x: mark.x + reach + .01 }), null);
    assert.equal(mark.found, false);
    book.answer(home.id, home.correct);
    assert.equal(mark.found, true);
    ground.trace = () => .4;
    assert.equal(book.nearest(mark), null);
    routes[home.route][home.stop][2] = 2.6;
    assert.equal(new MarginBook({ ground, routes }).markers.length, 0);
});

const base = new URL('../../../../Work/Chronicle/District/', import.meta.url);
const json = new URL('district.json.gz', base);
test('the baked district can walk and travel to every drawing at the correct height', {
    skip: !existsSync(json) && 'Run Tools/prepare.py to build the district cache.'
}, t => {
    const data = JSON.parse(gunzipSync(readFileSync(json)));
    const bytes = gunzipSync(readFileSync(new URL(data.navigation.path + '.gz', base)));
    const ground = new Ground(data.navigation, bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength));
    const campaign = new Campaign({ data, ground });
    const book = campaign.notebook;
    assert.deepEqual(book.markers.map(mark => mark.id), ids);
    assert.equal(book.markers.length, objects.length);
    const targetModels = ['BreadBatch0', 'Milion', 'TrayBalance', 'ZenoBoard', 'FrameLoom0', 'FrameLoom1'];
    const limits = [3.4, 5, 3.5, 8, 3, 4.1];
    for (const [i, mark] of book.markers.entries()) {
        const model = data.models[targetModels[i]];
        // The monument is a single structural mesh built in world coordinates.
        const positions = i === 1 ? [data.routes.Headway.Mile] : model.instances;
        const closest = Math.min(...positions.map(([x, y]) => distance(mark, { x, y })));
        assert.ok(closest < limits[i], mark.id + ' lost sight of its source position');
        assert.ok(ground.height(mark.x, mark.y) !== null);
        assert.ok(campaign.follow(mark));
        assert.equal(campaign.target, mark);
        assert.equal(campaign.goal, campaign.sites.anna);
        let tick = 0;
        while (campaign.guide && ++tick < 18000) campaign.moveGuide(1 / 60);
        assert.ok(tick < 18000);
        assert.equal(book.nearest(campaign.player)?.id, mark.id);
        assert.equal(ground.trace(campaign.player, mark), 1);
        assert.ok(distance(campaign.player, mark) < .08);
        assert.equal(campaign.view.a, mark.a);
        assert.equal(campaign.view.pitch, mark.pitch);
        assert.ok(!Object.hasOwn(campaign.sites, mark.id));
        assert.notEqual(campaign.nearby()?.kind, 'margin');
        t.diagnostic(mark.id + ' · arrived within ' + distance(campaign.player, mark).toFixed(2) + ' m');
    }
    for (const mark of book.markers) {
        assert.equal(campaign.travel(mark), true);
        assert.equal(book.nearest(campaign.player)?.id, mark.id);
        assert.equal(distance(campaign.player, mark), 0);
        assert.equal(campaign.view.a, mark.a);
        assert.equal(campaign.view.pitch, mark.pitch);
        assert.equal(book.knows(mark.id), false);
        if (mark.id === 'note_scales') assert.equal(campaign.nearby()?.id, 'scale');
        assert.equal(book.answer(mark.id, book.item(mark.id).correct), true);
        const loaded = new Campaign({ data, ground, saved: JSON.parse(campaign.encode()) });
        assert.deepEqual(loaded.notes, campaign.notes);
        assert.equal(loaded.target.id, mark.id);
        assert.equal(loaded.goal.id, 'anna');
        assert.equal(loaded.target.found, true);
    }
    assert.equal(book.complete, true);
    assert.equal(campaign.story.history.length, 0);
    assert.equal(campaign.game.xp, 0);
    // Selecting a regular destination takes precedence over a detour.
    assert.ok(campaign.follow(campaign.sites.irene));
    assert.equal(campaign.observation, null);
    assert.ok(campaign.follow(book.markers[0]));
    const snapshot = JSON.parse(campaign.encode());
    const resume = saved => new Campaign({ data, ground, saved });
    const detour = resume(snapshot);
    assert.equal(detour.goal.id, 'irene');
    assert.equal(detour.target.id, 'note_loaf');
    assert.ok(detour.travel(detour.sites.anna));
    assert.equal(detour.observation, null);
    const legacy = resume({ ...snapshot, notes: undefined, observation: undefined });
    assert.equal(legacy.target.id, 'irene');
    assert.equal(legacy.notebook.found, 0);
    assert.equal(legacy.notesDamaged, false);
    const damaged = resume({ ...snapshot, notes: { version: 1, found: ['ghost'] }, observation: 'toString' });
    assert.equal(damaged.notesDamaged, true);
    assert.equal(damaged.goal.id, 'irene');
    assert.equal(damaged.target, damaged.goal);
    assert.equal(damaged.notebook.found, 0);
    assert.deepEqual(damaged.story, campaign.story);
    assert.equal(damaged.game.coins, campaign.game.coins);
});

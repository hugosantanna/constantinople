import test from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { Band } from '../Engine/band.mjs';
import { writePart } from '../Engine/delivery.mjs';
import { parity, progress } from '../Engine/loom-repair.mjs';
import { sampleDraft } from '../Engine/loom.mjs';
import { beginBand, scenes } from '../Story/loom-story.mjs';
import { householdBlocking, householdScenes, householdTitle, Households } from '../Story/households.mjs';

const endings = Object.keys(scenes);
const lamps = ['dusk', 'night'];
const sun = ['dawn', 'day'];
const marks = ['sign', 'match'];
const displays = ['band', 'draft'];
const settle = object => JSON.parse(JSON.stringify(object));
const gate = ending => ({ repeat: true, complete: true, outcome: { id: ending } });

// Use the actual repair states, including a custom draft that has only
// been edited. Hanging it is a separate decision in the workshop.
function finished(ending = 'third', mark = 'sign', display = 'band') {
    const band = new Band(gate(ending), {});
    let repair = beginBand(ending);
    for (let step = 0; step < 20 && repair.phase !== 'finished'; step++) {
        switch (repair.phase) {
            case 'locate': repair = progress(repair, 'find', repair.fault); break;
            case 'lift': repair = progress(repair, 'lift', parity(repair.row)); break;
            case 'choose': repair = progress(repair, 'mark', mark); break;
            default: repair = progress(repair, repair.phase);
        }
    }
    const state = { v: 1, mode: 'design', lang: 'pt', ending, draft: sampleDraft('quay'), repair };
    assert.ok(band.update(state));
    assert.ok(band.update(state, display));
    assert.equal(band.result.mark, mark);
    return band;
}

function localized(data, limit = 150) {
    assert.deepEqual(Object.keys(data).sort(), ['en', 'pt']);
    for (const s of Object.values(data)) {
        assert.equal(s, s.trim());
        assert.ok(s && s.length <= limit, s);
        assert.doesNotMatch(s, /undefined|\[object Object\]|�|[<>]/);
    }
    assert.notEqual(data.en, data.pt);
}

function checkLine(line, count = 2) {
    const actor = householdBlocking[line.speaker].actor;
    assert.match(line.node, /^household\.[a-z.0-9]+$/);
    assert.equal(line.blocking.actor, actor);
    assert.equal(line.choices.length, count);
    assert.equal(new Set(line.choices.map(c => c.id)).size, count);
    localized(line.text);
    for (const option of line.choices) localized(option.text, 62);
    for (const lang of ['en', 'pt']) {
        const part = writePart(actor, line, lang);
        assert.equal(part.text, line.text[lang]);
        assert.ok(part.end > part.lead && part.end < 14, part.end + ' ' + line.node);
        assert.ok(part.syllables.length);
    }
}

test('A lamp only lights for a household with a finished band and an accessible frame', () => {
    assert.deepEqual(Object.keys(householdScenes).sort(), endings.sort());
    localized(householdTitle);
    const missing = new Band(gate('third'), null);
    const band = new Band(gate('third'), {});
    const h = new Households(band);
    assert.equal(new Households(missing).describe('dusk'), null);
    assert.equal(h.describe('dusk'), null);
    assert.equal(h.talk('well', 'dusk'), null);
    assert.equal(h.serialize(), null);
    assert.equal(h.choose(null, 'show', 'dusk').ok, false);
    const state = finished().state;
    assert.ok(band.update({ ...state, repair: beginBand('third') }));
    assert.equal(h.describe('night'), null);
    assert.ok(band.update(state));
    assert.equal(h.describe('dusk').target, 'well');
    assert.equal(h.describe('dusk').display, 'band');
    assert.equal(h.talk('zoe', 'dusk'), null);
    assert.equal(h.describe('midnight').available, false);
});

test('Seven households, twenty-eight distinct reports, fifty-six ways to return a favour', () => {
    const reports = { en: new Set(), pt: new Set() };
    const favours = new Set();
    let paths = 0;
    for (const ending of endings) for (const mark of marks) for (const display of displays) {
        const source = householdScenes[ending];
        const owner = scenes[ending].voice === 'zoe' ? 'well' : 'irene';
        const street = source.neighbour;
        const band = finished(ending, mark, display);
        const before = settle(band.serialize());
        const h = new Households(band);
        const open = h.describe('dusk');
        assert.deepEqual([open.phase, open.target, open.available, open.complete], ['invite', owner, true, false]);
        for (const field of ['title', 'section', 'objective', 'evidence', 'action']) localized(open[field]);
        for (const hour of sun) {
            assert.equal(h.talk(owner, hour), null);
            localized(h.describe(hour).hint);
        }
        for (const hour of lamps) {
            const line = h.talk(owner, hour);
            checkLine(line);
            assert.equal(h.describe(hour).hint, null);
            assert.equal(h.talk(street, hour), null);
            assert.deepEqual(line.text, source.invite[mark]);
            assert.equal(h.choose(line.node, 'show', 'day').ok, false);
            const later = h.choose(line.node, 'wait', hour);
            checkLine(later.dialogue, 0);
            assert.deepEqual(later.effects, []);
            assert.equal(h.serialize(), null);
            assert.equal(h.choose(line.node, 'show', hour).ok, false);
        }
        const line = h.talk(owner, 'night');
        const shown = h.choose(line.node, 'show', 'night');
        checkLine(shown.dialogue, 0);
        assert.equal(shown.household, true);
        assert.equal(h.choose(line.node, 'show', 'night').ok, false);
        assert.deepEqual(shown.effects, [{ type: 'journal', id: 'household.morning' }]);
        assert.deepEqual(shown.events, []);
        assert.deepEqual(band.serialize(), before);
        assert.equal(h.talk(street, 'night'), null);
        const saved = settle(h.serialize());
        assert.deepEqual(saved, { v: 1, ending, mark, display, choice: null });
        assert.ok(band.update(band.state, display === 'draft' ? 'band' : 'draft'));
        const swapped = settle(band.serialize());
        for (const [i, hour] of sun.entries()) {
            const b = new Band(band.knock, {}, settle(swapped));
            const next = new Households(b, settle(saved));
            assert.equal(next.damaged, false);
            assert.equal(next.talk(owner, hour), null);
            const page = next.describe(hour);
            assert.deepEqual([page.phase, page.target, page.display], ['morning', street, display]);
            for (const key of ['objective', 'action', 'evidence']) localized(page[key]);
            const report = next.talk(street, hour);
            checkLine(report);
            assert.deepEqual(report.text, source[display][mark]);
            for (const lang of ['en', 'pt']) reports[lang].add(report.text[lang]);
            const option = report.choices[i];
            favours.add(option.id);
            assert.equal(next.choose(report.node, 'show', hour).ok, false);
            const end = next.choose(report.node, option.id, hour);
            assert.ok(end.ok);
            checkLine(end.dialogue, 0);
            assert.equal(end.outcome.id, option.id);
            assert.equal(end.outcome.ending, ending);
            assert.deepEqual(end.effects, [{ type: 'journal', id: 'household.done' }]);
            assert.deepEqual(end.events, []);
            assert.equal(next.choose(report.node, option.id, hour).ok, false);
            const record = settle(next.serialize());
            assert.ok(JSON.stringify(record).length < 100);
            const after = new Households(b, record);
            assert.deepEqual(after.outcome, end.outcome);
            for (const period of [...sun, ...lamps]) {
                const done = after.describe(period);
                assert.equal(done.complete, true);
                assert.equal(done.phase, 'done');
                assert.equal(done.available, false);
                assert.equal(done.target, null);
                assert.equal(done.action, null);
                assert.equal(after.talk(street, period), null);
                assert.equal(after.talk(owner, period), null);
                assert.deepEqual(done.objective, source.favours[i].journal);
                localized(done.objective);
                localized(done.evidence);
            }
            assert.deepEqual(swapped, b.serialize());
            paths++;
        }
    }
    assert.equal(paths, 56);
    assert.equal(favours.size, 14);
    assert.equal(reports.en.size, 28);
    assert.equal(reports.pt.size, 28);
});

test('Changed samples, old replies and temporary post runs leave the visit intact', () => {
    const band = finished();
    const h = new Households(band);
    const old = h.talk('well', 'dusk');
    assert.ok(band.update(band.state, 'draft'));
    assert.equal(h.choose(old.node, 'show', 'dusk').ok, false);
    assert.equal(h.serialize(), null);
    const line = h.talk('well', 'dusk');
    assert.ok(h.choose(line.node, 'show', 'dusk').ok);
    const seen = h.serialize();
    band.knock.complete = false;
    const paused = new Households(band, seen);
    assert.equal(paused.damaged, false);
    assert.deepEqual(paused.serialize(), seen);
    assert.equal(paused.describe('day'), null);
    assert.equal(paused.talk('leon', 'day'), null);
    band.knock.complete = true;
    assert.equal(paused.describe('day').display, 'draft');
    assert.equal(paused.describe('day').target, 'leon');
    assert.equal(paused.talk('leon', 'day').choices.length, 2);
    seen.choice = 'measure';
    assert.equal(paused.outcome, null);
    const copy = paused.serialize();
    copy.choice = 'measure';
    assert.equal(paused.outcome, null);
});

test('Foreign endings and malformed optional receipts never replace a healthy band', () => {
    const band = finished();
    const before = settle(band.serialize());
    const valid = { v: 1, ending: 'third', mark: 'sign', display: 'draft', choice: 'measure' };
    const invalid = [false, '', [], 'visit', {}, { ...valid, extra: true },
        { ...valid, v: '1' }, { ...valid, ending: 'wake' }, { ...valid, mark: 'match' },
        { ...valid, display: 'loom' }, { ...valid, choice: 'watch' }, { ...valid, choice: '' },
        { ...valid, choice: ['measure'] }, { ...valid, choice: undefined }];
    for (const saved of invalid) {
        const h = new Households(band, saved);
        assert.equal(h.damaged, true, JSON.stringify(saved));
        assert.equal(h.outcome, null);
        assert.equal(h.serialize(), null);
        assert.equal(h.describe('dusk').phase, 'invite');
        assert.deepEqual(band.serialize(), before);
        assert.ok(h.choose(h.talk('well', 'dusk').node, 'show', 'dusk').ok);
        assert.equal(h.damaged, false);
    }
    const noBand = new Households(new Band(gate('third'), {}), valid);
    assert.equal(noBand.damaged, true);
    assert.equal(noBand.serialize(), null);
});

const castFile = new URL('../../../Work/Characters/manifest.json', import.meta.url);

test('Every speaking gesture and prop exists on the prepared cast', {
    skip: !existsSync(castFile) && 'Prepare the local cast to check the takes'
}, () => {
    const { assets } = JSON.parse(readFileSync(castFile, 'utf8'));
    const check = (site, gesture, prop) => {
        const { actor } = householdBlocking[site];
        assert.ok(assets[actor]?.clips[gesture], actor + ' ' + gesture);
        if (prop) assert.ok(assets[prop]);
    };
    for (const [site, { gesture }] of Object.entries(householdBlocking)) {
        check(site, gesture);
        check(site, 'talk');
    }
    for (const { neighbour, favours } of Object.values(householdScenes))
        for (const { gesture, prop } of favours) check(neighbour, gesture, prop);
});

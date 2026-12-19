import assert from 'node:assert/strict';
import test from 'node:test';
import { apply, createGame, load, save } from '../../Systems/index.mjs';
import { createStory, restoreStory, storyData } from '../index.mjs';
import { chapter, cues, leads, meeting } from '../quay-data.mjs';
import { Quay } from '../quay.mjs';
import { clerkAt, watch } from '../quay-route.mjs';
import { rehearse } from '../rehearse.mjs';
import { validateStory } from '../validate.mjs';

const graph = validateStory(storyData);
const endings = Object.keys(storyData.endings);

function play(ending, extra = {}, path = graph.paths['#' + ending]) {
    const { story, game, blocked } = rehearse(path, { bread: 1 });
    assert.ok(!blocked);
    assert.equal(story.ending, ending);
    return new Quay({ game, story, ...extra });
}

function say(q, id, speaker = q.describe().targets[0]) {
    const line = q.talk(speaker);
    assert.ok(line?.choices.some(row => row.id === id), speaker + ' cannot offer ' + id);
    const result = q.choose(line.node, id);
    assert.equal(result.ok, true);
    assert.equal(q.choose(line.node, id).ok, false, 'A stale reply was accepted twice.');
    return result;
}

function resume(q, extra = {}, saved = q.serialize()) {
    const game = load(save(q.game));
    const story = restoreStory(q.story, { game });
    return new Quay({ game, story, saved: structuredClone(saved), ...extra });
}

// No GPU, baked scene or network needed to run the story state machine.
function lane() {
    const origin = { x: 0, y: 0, z: 0, a: 0 };
    const clerk = { ...origin, base: { ...origin }, previous: { ...origin }, stops: [origin],
        name: 'Clerk', role: 1, pace: 1.25, action: 1, path: { a: 0 } };
    return {
        routes: { Headway: { Mile: [-10, 0, 0] },
            Zeuxippos: Object.fromEntries(watch.stops.map((s, i) => [s, [10 * (i + 1), 0, 0]])) },
        ground: { nearest: (x, y) => ({ x, y, z: 0 }), path: (a, b) => [a, b], trace: () => 1 },
        street: { people: [clerk] }
    };
}

function begin(ending) {
    const q = play(ending, lane());
    say(q, 'investigate');
    say(q, 'shadow');
    assert.equal(q.active, true);
    return q;
}

function trail(q, goal) {
    const route = q.walk.route;
    let event;
    for (let i = 0; i < 2400 && !event; i++) {
        const p = goal === 'lost' ? route.start : goal === 'caught' ? q.walk.clerk :
            clerkAt(route, q.walk.live.time - 10);
        if (goal === 'heard' && q.walk.live.time < 10) p.x = -10 + route.pace * q.walk.live.time;
        event = q.advance(1 / 30, p);
    }
    assert.equal(event?.result, goal);
    assert.equal(q.active, false);
    assert.ok(!q.observe({}));
    return event;
}

test('both languages cover each actor, cue, choice and unique consequence within the line budget', () => {
    function scan(value) {
        if (!value || typeof value !== 'object') return;
        if ('en' in value || 'pt' in value) {
            for (const key of ['en', 'pt']) {
                assert.ok(value[key]?.trim() && value[key].length <= 150, value[key]);
                assert.ok(!/[<>{}]/u.test(value[key]));
            }
        } else Object.values(value).forEach(scan);
    }
    scan({ chapter, cues, leads, meeting });
    assert.deepEqual(Object.keys(leads).sort(), [...endings].sort());
    const outcomes = new Set();
    for (const lead of Object.values(leads)) {
        assert.ok(storyData.speakers[lead.speaker]);
        assert.equal(lead.choices.length, 3);
        for (const option of lead.choices) {
            assert.ok(option.text.en.length <= 65 && option.text.pt.length <= 65);
            outcomes.add(option.id);
        }
    }
    assert.equal(outcomes.size, 9);
});

test('the opening and an active duel remain undisturbed, and both special endings change the first line', () => {
    const early = new Quay({ story: createStory(), game: createGame() });
    assert.equal(early.serialize(), null);
    assert.equal(early.describe(), null);
    assert.equal(early.atMilion, false);
    assert.equal(early.talk('anna'), null);
    assert.equal(early.choose('quay.offer.anna.0', 'decide').ok, false);
    for (const ending of ['witness', 'thread']) {
        const lead = leads[ending];
        const alt = play(ending, {}, graph.examples['#' + ending + '.0']);
        const base = play(ending, {}, graph.examples['#' + ending + '.base']);
        assert.equal(alt.talk(lead.speaker).text, lead.variant[1]);
        assert.equal(base.talk(lead.speaker).text, lead.opening);
        const before = base.talk(lead.speaker).node;
        base.game.duel = { id: 'spar' };
        assert.equal(base.talk(lead.speaker), null);
        assert.equal(base.choose(before, 'decide').reason, chapter.busy);
        assert.equal(base.serialize(), null);
    }
});

test('all nine decisions, including each resource cost, survive replay with the original ending intact', () => {
    for (const ending of endings) {
        const lead = leads[ending];
        for (const row of lead.choices) {
            let q = play(ending);
            assert.equal(q.atMilion, false);
            const original = JSON.stringify(q.story);
            const coins = q.game.coins, xp = q.game.xp;
            say(q, 'investigate');
            assert.equal(q.atMilion, true);
            assert.equal(q.available, false);
            assert.equal(q.talk('milion').text, meeting.absent);
            assert.ok(!q.talk('milion').choices.some(choice => choice.id === 'shadow'));
            say(q, 'copy');
            say(q, 'berth');
            assert.equal(q.talk('milion').text, meeting.hint);
            q = resume(q);
            say(q, 'letter');
            say(q, 'wage');
            assert.equal(q.describe().evidence, chapter.read);
            q = resume(q);
            const result = say(q, row.id);
            assert.equal(result.dialogue.text, row.close);
            assert.equal(result.dialogue.speaker, lead.speaker);
            assert.equal(q.describe().objective, row.result);
            assert.notDeepEqual(row.result, row.close);
            assert.notDeepEqual(row.echo, row.close);
            assert.equal(q.game.coins, coins - (row.cost ?? 0));
            assert.equal(q.game.xp, xp + 24);
            assert.equal(q.echo(lead.speaker), row.echo);
            assert.equal(q.echo('milion'), null);
            const copy = resume(q);
            assert.deepEqual(copy.outcome, q.outcome);
            assert.equal(copy.outcome.work, row.work);
            assert.equal(copy.outcome.reply, row.reply);
            assert.equal(copy.talk(lead.speaker), null);
            assert.equal(copy.describe().complete, true);
            assert.equal(copy.atMilion, false);
            assert.equal(copy.game.xp, q.game.xp);
            assert.equal(copy.claims().length, 1);
            assert.equal(JSON.stringify(copy.story), original);
        }
    }
});

test('a direct decision costs no proof, timing, equipment or money, and no rejected choice can pay out', () => {
    for (const ending of endings) {
        const q = play(ending);
        const { choices, speaker } = q.lead;
        assert.ok(apply(q.game, { coins: -q.game.coins }).ok);
        say(q, 'decide');
        const before = JSON.stringify([q.serialize(), q.game]);
        const line = q.talk(speaker);
        assert.equal(line.choices[1].reason, chapter.empty);
        for (const id of [choices[1].id, choices[2].id, 'constructor']) {
            assert.equal(q.choose(line.node, id).ok, false);
            assert.equal(JSON.stringify([q.serialize(), q.game]), before);
        }
        say(q, 'investigate');
        say(q, 'back');
        say(q, choices[0].id);
        assert.equal(q.outcome.xp, 16);
        assert.equal(q.game.coins, 0);
    }
});

test('caught, lost, waiting, returning, a mid-walk resume and a clean observation lead to different results', () => {
    for (const ending of endings) {
        let q = begin(ending);
        assert.equal(q.observe(q.walk.route.start).cue, 'cross');
        trail(q, 'caught');
        assert.ok(q.describe().noticed);
        assert.deepEqual(q.describe().targets, ['milion', q.lead.speaker]);
        q = resume(q, lane());
        assert.ok(q.walk.returning > 0);
        say(q, 'repeat');
        trail(q, 'lost');
        assert.equal(q.describe().evidence, chapter.lost);
        say(q, 'repeat');
        const before = q.walk.clerk;
        q.advance(.2, q.walk.route.start);
        const midway = q.walk.clerk;
        assert.notDeepEqual(before, midway);
        q = resume(q, lane());
        assert.deepEqual(q.walk.clerk, midway);
        trail(q, 'heard');
        assert.equal(q.describe().evidence, chapter.heard);
        say(q, q.lead.choices[2].id);
        assert.equal(q.outcome.noticed, true);
        assert.equal(q.outcome.xp, 24);
        const quiet = begin(ending);
        trail(quiet, 'heard');
        say(quiet, quiet.lead.choices[2].id);
        assert.equal(quiet.outcome.xp, 28);
        assert.equal(quiet.outcome.noticed, false);
        assert.deepEqual(resume(quiet, lane()).outcome, quiet.outcome);
    }
});

test('loss, a changed pack, giving up and a missing clerk all permit a finish without replaying the chase', () => {
    let q = begin('witness');
    assert.equal(q.breakOff().result, 'lost');
    assert.equal(q.breakOff(), null);
    say(q, q.lead.choices[0].id, 'anna');
    assert.equal(q.complete, true);
    q = begin('thumb');
    const snapshot = q.serialize();
    snapshot.trail.key += '.new';
    const changed = resume(q, lane(), snapshot);
    assert.equal(changed.describe().evidence, chapter.interrupted);
    const old = resume(q);
    assert.equal(old.describe().evidence, chapter.interrupted);
    assert.equal(old.available, false);
    say(old, 'copy');
    say(old, 'wage');
    say(old, 'seal');
    assert.equal(old.outcome.work, 'joint_terms');
});

test('tampering with a settlement, lead, reward or proof cannot reopen payment', () => {
    const q = play('thread');
    say(q, 'decide');
    say(q, 'mast');
    const saved = q.serialize();
    const malformed = [null, { ...saved, lead: 'witness' }, { ...saved, version: 14 }];
    for (const invalid of [{ choice: 'rest' }, { phase: 'paper' }, { proof: 'read' }, { rounds: -1 },
        { phase: 'decision', choice: null }, { noticed: true }, { choice: 'round' }])
        malformed.push({ ...saved, state: { ...saved.state, ...invalid } });
    for (const candidate of malformed) assert.throws(() => resume(q, {}, candidate), RangeError);
    const receipt = q.game.claimed.pop();
    assert.throws(() => resume(q), RangeError);
    q.game.claimed.push(receipt, receipt + '.duplicate');
    assert.throws(() => resume(q), RangeError);
});

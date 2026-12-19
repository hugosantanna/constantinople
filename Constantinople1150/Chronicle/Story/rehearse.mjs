// Disposable playtest characters only. Replaying every choice from the start
// makes a draft's current prices, skill checks and text visible immediately.
import { apply, catalog, createGame } from '../Systems/index.mjs';
import { choose, createStory, describe, resolveDuel, storyData, talk } from './index.mjs';

export const defaults = { build: 'runner', coins: 3, bread: 0 };

export function rehearse(history = [], { data = storyData, build, coins, bread } = {}) {
    const game = createGame(build ?? defaults.build), story = createStory();
    const context = { game, apply, data };
    const setup = apply(game, { coins: (coins ?? defaults.coins) - game.coins, items: { bread: bread ?? defaults.bread } });
    if (!setup.ok) throw new RangeError('Unsupported playtest supplies.');
    const transcript = [];
    let blocked = null;
    for (const step of history) {
        const [node, choice] = step.split('/');
        const duel = node === '@';
        const speaker = duel ? data.duel.speaker : data.nodes[node]?.speaker;
        const line = talk(story, speaker, context);
        const result = duel ? resolveDuel(story, choice, context) : choose(story, node, choice, context);
        if (!result.ok) {
            blocked = { step, reason: result.reason };
            break;
        }
        // The desk lets authors force one of the duel's three outcomes. Use
        // the same first-victory prize as the district without simulating HP.
        if (duel && choice === 'won') {
            const id = data.duel.id;
            apply(game, { ...catalog.encounters[id].reward, key: 'duel:' + id });
        }
        transcript.push({ node, choice, speaker, line, result });
    }
    const info = describe(story, context);
    const conversations = info.duel ? [] : info.markers.map(m => talk(story, m.id, context));
    return { ...context, story, info, transcript, blocked, conversations };
}

// A route found by the structural validator may need a particular background
// or loaf. Prefer the character the writer selected. If the route is impassable
// for every new character, return the closest step and its real failure reason.
export function locate(history, options = {}) {
    const start = { ...defaults, ...options };
    let best;
    for (const supplies of [start, { ...start, coins: Math.max(3, start.coins), bread: Math.max(1, start.bread) }]) {
        for (const build of new Set([start.build, ...Object.keys(catalog.builds)])) {
            const settings = { ...supplies, build };
            const result = rehearse(history, settings);
            if (!best || result.transcript.length > best.result.transcript.length) best = { settings, result };
            if (!result.blocked) return best;
        }
    }
    return best;
}

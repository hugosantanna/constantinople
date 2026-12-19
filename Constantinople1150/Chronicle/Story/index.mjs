// One script serves both the district and the writing desk. Only the shared
// reducer can change the player's purse, belongings or experience.
import { catalog } from '../Systems/catalog.mjs';

const source = new URL('./story.json', import.meta.url);
async function readSource() {
    if (source.protocol === 'file:' && typeof process !== 'undefined' && process.versions?.node) {
        const { readFile } = await import('node:fs/promises');
        return JSON.parse(await readFile(source, 'utf8'));
    }
    const response = await fetch(source);
    if (!response.ok) throw new Error('Cannot load story.json (' + response.status + ')');
    return response.json();
}
export const storyData = await readSource();
const t = (en, pt) => ({ en, pt });
const problems = {
    stale: t('This conversation has moved on.', 'A conversa já avançou.'),
    missing: t('Connect a character first.', 'Escolha um personagem primeiro.'),
    busy: t('Finish the bout first.', 'Termine o duelo primeiro.'),
    claimed: t('This exchange is already recorded.', 'A troca já foi registrada.'),
    full: t('There is no room for this reward.', 'Não há espaço para esta recompensa.'),
    capacity: t('Lighten your pack first.', 'Alivie o peso da bolsa primeiro.'),
    unavailable: t('You lack an item for this exchange.', 'Falta um item para a troca.'),
    unknown: t('This exchange is unavailable.', 'A troca não está disponível.')
};
const labels = {
    might: t('Might', 'Força'), agility: t('Agility', 'Agilidade'),
    insight: t('Insight', 'Percepção')
};
const fail = reason => ({ ok: false, reason, dialogue: null, effects: [], events: [] });
const fits = (story, row) => !row.all || row.all.every(flag => story.flags.includes(flag));
const line = (story, row) => row.variants?.find(alt => fits(story, alt))?.text ?? row.text;
const current = (story, data) => data.stages.find(stage =>
    fits(story, stage) && !stage.until.some(flag => story.flags.includes(flag)));
const at = (story, id, data) => {
    const targets = current(story, data)?.targets;
    if (typeof id !== 'string' || story.ending || story.duel || !targets || !Object.hasOwn(targets, id)) return null;
    return story.focus[id] ?? targets[id];
};

export function createStory() {
    return { version: 1, history: [], flags: [], log: [], focus: {}, duel: null, ending: null };
}

export function describe(story, { data = storyData } = {}) {
    const stage = current(story, data);
    if (!stage) throw new RangeError((story.history.at(-1) ?? 'start') + ' · No active objective.');
    const end = data.endings[story.ending];
    const ending = end ? { id: story.ending, title: end.title, text: line(story, end) } : null;
    const speakers = story.duel ? [data.duel.speaker] : Object.keys(stage.targets);
    const markers = ending ? [] : speakers.map((id, i) => ({
        ...data.speakers[id], id, primary: i === 0, node: at(story, id, data),
        entry: stage.targets[id]
    }));
    return {
        chapter: stage.chapter, stage: stage.id, title: data.chapters[stage.chapter].title,
        objective: ending ? ending.title : story.duel ? data.duel.objective : stage.objective,
        markers, log: story.log.map(id => ({ id, text: data.journal[id] })),
        ending, complete: !!ending, duel: story.duel
    };
}

function costReason(delta, code) {
    if (code === 'coins') {
        const n = -delta.coins;
        return n === 1 ? t('Need one coin.', 'Falta uma moeda.')
            : t('Need ' + n + ' coins.', 'São necessárias ' + n + ' moedas.');
    }
    if (code === 'unavailable' && delta.items?.bread === -1)
        return t('Bring a loaf from the bakery.', 'Traga um pão da padaria.');
    if (code === 'combat') return problems.busy;
    return problems[code] ?? problems.unknown;
}

function blocked(choice, { game, apply }) {
    if (game?.duel) return problems.busy;
    if (choice.stat) {
        const { name, min } = choice.stat;
        const value = game?.stats?.[name] ?? 0;
        if (value < min) {
            const label = labels[name];
            return t(label.en + ' ' + value + '/' + min, label.pt + ' ' + value + '/' + min);
        }
    }
    if (choice.delta) {
        if (!game || !apply) return problems.missing;
        const test = apply(game, choice.delta, { dryRun: true });
        if (!test.ok) return costReason(choice.delta, test.reason);
    }
    return null;
}

// Paused conversations have separate cursors. A player may walk away from
// Irene to interview Leon and return to the same line, in either language.
export function talk(story, speakerId, context = {}) {
    const data = context.data ?? storyData;
    const node = at(story, speakerId, data);
    if (!node) return null;
    const row = data.nodes[node];
    const choices = row.choices.filter(choice => fits(story, choice)).map(choice => {
        const { id, text, stat, delta, duel } = choice;
        const reason = blocked(choice, context);
        return { id, text, stat, delta, duel, disabled: !!reason, reason };
    });
    return {
        node, speaker: speakerId, text: line(story, row), choices,
        prop: row.prop ?? null, gesture: row.gesture ?? 'talk'
    };
}

function option(story, data, node, id) {
    if (typeof node !== 'string' || !Object.hasOwn(data.nodes, node)) return null;
    const row = data.nodes[node];
    if (at(story, row.speaker, data) !== node) return null;
    return row.choices.find(c => c.id === id && fits(story, c));
}

// Close and back only rewind a side-effect-free question. They do not
// accumulate save data or undo anything about the world or its inventory.
function rewind(story, data, speaker, back) {
    const history = story.history.slice();
    // A second speaker may have advanced while this question was open.
    // Leave their interview intact, including a completed staff encounter.
    for (let i = history.length - 1; i >= 0; --i) {
        const [from, id] = history[i].split('/');
        if (from === '@' && data.duel.speaker === speaker) break;
        const row = data.nodes[from];
        if (row?.speaker !== speaker) continue;
        const prev = row?.choices.find(c => c.id === id);
        if (!prev?.next || prev.delta || prev.log || prev.set) break;
        history.splice(i, 1);
        if (from === back) break;
    }
    const focus = { ...story.focus };
    if (back && current(story, data).targets[speaker] !== back) focus[speaker] = back;
    else delete focus[speaker];
    return { ...story, history, focus };
}

function step(story, data, node, choice) {
    const speaker = data.nodes[node].speaker;
    if (choice.close || choice.back) return rewind(story, data, speaker, choice.back);
    const focus = { ...story.focus };
    if (choice.next) focus[speaker] = choice.next;
    else delete focus[speaker];
    return {
        version: story.version, history: [...story.history, node + '/' + choice.id],
        flags: [...new Set([...story.flags, ...(choice.set ?? [])])],
        log: choice.log ? [...story.log, choice.log] : [...story.log],
        focus, duel: choice.duel ?? null, ending: choice.ending ?? null
    };
}

function settleBout(story, data, outcome) {
    if (story.duel !== data.duel.id || typeof outcome !== 'string' || !Object.hasOwn(data.duel.outcomes, outcome)) return null;
    const focus = { ...story.focus, [data.duel.speaker]: data.duel.outcomes[outcome] };
    return { ...story, history: [...story.history, '@/' + outcome], duel: null, focus };
}

export function choose(story, node, choiceId, context = {}) {
    const data = context.data ?? storyData;
    const choice = option(story, data, node, choiceId);
    if (!choice) return fail(problems.stale);
    const reason = blocked(choice, context);
    if (reason) return fail(reason);

    const next = step(story, data, node, choice);
    const events = [];
    if (choice.delta) {
        const result = context.apply(context.game, choice.delta);
        if (!result.ok) return fail(costReason(choice.delta, result.reason));
        events.push(...(result.events ?? []));
    }
    Object.assign(story, next);
    const effects = [];
    if (choice.duel) effects.push({ type: 'duel', id: choice.duel });
    if (choice.log) effects.push({ type: 'journal', id: choice.log });
    if (choice.ending) effects.push({ type: 'ending', id: choice.ending });
    const dialogue = (choice.next || choice.back) ? talk(story, data.nodes[node].speaker, context) : null;
    return { ok: true, dialogue, effects, events };
}

export function resolveDuel(story, outcome, context = {}) {
    const data = context.data ?? storyData;
    if (context.game?.duel) return fail(problems.busy);
    const after = settleBout(story, data, outcome);
    if (!after) return fail(problems.stale);
    Object.assign(story, after);
    return { ok: true, dialogue: talk(story, data.duel.speaker, context), effects: [], events: [] };
}

// Rebuild only the narrative from a legal path. Player receipts live in the
// companion game save and must never be applied again when loading a story.
export function restoreStory(json, { data = storyData, game } = {}) {
    const invalid = () => { throw new RangeError('Incompatible or broken story save'); };
    let saved;
    try { saved = typeof json === 'string' ? JSON.parse(json) : json; }
    catch { invalid(); }
    if (saved?.version !== data.version || !Array.isArray(saved.history)
        || saved.history.length > 128) invalid();
    let story = createStory();
    const receipts = new Set();
    const inventory = {};
    let xp = 0;
    for (const entry of saved.history) {
        if (typeof entry !== 'string' || entry.length > 128) invalid();
        const [node, id, extra] = entry.split('/');
        if (!id || extra !== undefined) invalid();
        if (node === '@') {
            story = settleBout(story, data, id);
            if (!story) invalid();
        } else {
            const choice = option(story, data, node, id);
            if (!choice || choice.back || choice.close) invalid();
            if (game && choice.stat && !(game.stats?.[choice.stat.name] >= choice.stat.min)) invalid();
            const delta = choice.delta;
            if (delta) {
                if (receipts.has(delta.key)) invalid();
                receipts.add(delta.key);
                xp += delta.xp ?? 0;
                for (const [item, n] of Object.entries(delta.items ?? {})) {
                    if (catalog.items[item]?.kind === 'quest')
                        inventory[item] = (inventory[item] ?? 0) + n;
                }
            }
            story = step(story, data, node, choice);
        }
    }
    if (game) {
        if (!Array.isArray(game.claimed) || !(game.xp >= xp) ||
            (story.duel && game.duel && game.duel.id !== story.duel)) invalid();
        const claimed = new Set(game.claimed);
        for (const row of Object.values(data.nodes)) {
            for (const choice of row.choices) {
                const key = choice.delta?.key;
                if (key && claimed.has(key) !== receipts.has(key)) invalid();
                for (const item of Object.keys(choice.delta?.items ?? {})) {
                    if (catalog.items[item].kind === 'quest' &&
                        (game.inventory?.[item] ?? 0) !== (inventory[item] ?? 0)) invalid();
                }
            }
        }
    }
    return story;
}

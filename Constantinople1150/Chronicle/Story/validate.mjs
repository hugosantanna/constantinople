// Validate untrusted drafts before offering either a download or an in-game
// preview. The route check uses the same public calls as the game.
import { catalog } from '../Systems/catalog.mjs';
import { createStory, describe, talk, choose, resolveDuel, restoreStory, storyData } from './index.mjs';

const record = v => v && typeof v === 'object' && !Array.isArray(v);
const id = v => typeof v === 'string' && /^[a-z][a-z0-9_]{0,47}$/.test(v)
    && !Object.hasOwn(Object.prototype, v) && v !== 'prototype';
const known = (map, key) => id(key) && Object.hasOwn(map, key);
const integer = (n, lo, hi) => Number.isSafeInteger(n) && n >= lo && n <= hi;
const isQuest = item => catalog.items[item].kind === 'quest';
const fields = (o, keys) => record(o) && Object.keys(o).every(k => keys.includes(k));
export const props = ['loaf', 'selvedge', 'selvedge_a', 'selvedge_b', 'staff', 'tablet', 'board', 'coin', 'figs'];
export const gestures = ['idle', 'talk', 'interact', 'point', 'inspect'];
// Keep the writer's desk responsive when pasting a whole file. Limit bytes
// separately before parsing text with JSON.parse in the importer.
export const MAX_DRAFT_BYTES = 1024 * 1024;

function checkShape(data, warnings) {
    const flags = new Set(), reads = new Set(), keys = new Map();
    const check = (ok, path, message) => {
        if (!ok) throw new RangeError(path + ' · ' + message);
    };
    const table = (o, path) => {
        check(record(o) && Object.keys(o).length && Object.keys(o).every(id), path, 'Expected named records.');
    };
    const line = (o, path, warn = 150) => {
        check(fields(o, ['en', 'pt']), path, 'Expected English and Brazilian Portuguese.');
        for (const language of ['en', 'pt']) {
            const s = o[language];
            check(typeof s === 'string' && s.trim().length && s.length <= 500 &&
                !/[\u0000-\u001f\u007f\u202a-\u202e\u2066-\u2069]/.test(s),
                path + '.' + language, 'Enter a single line of plain text, 1 to 500 characters.');
            if (s.length > warn) warnings.push(path + '.' + language + ' · ' + s.length +
                ' characters. Check line wrapping at 1280 × 720.');
        }
    };
    function tags(list, path, destination = reads) {
        check(Array.isArray(list) && list.length <= 32 && list.every(id) && new Set(list).size === list.length,
            path, 'Use up to 32 distinct flags.');
        list.forEach(tag => destination.add(tag));
    }
    function variants(row, path) {
        line(row.text, path + '.text');
        if (!Object.hasOwn(row, 'variants')) return;
        check(Array.isArray(row.variants) && row.variants.length <= 24, path, 'Use up to 24 variants.');
        row.variants.forEach((v, i) => {
            const p = path + '.variants.' + i;
            check(fields(v, ['all', 'text']), p, 'Invalid variant.');
            tags(v.all, p + '.all');
            check(v.all.length, p, 'A variant needs at least one flag.');
            line(v.text, p + '.text');
        });
    }
    check(fields(data, ['id', 'version', 'title', 'hook', 'speakers', 'stages', 'chapters', 'nodes',
        'duel', 'journal', 'endings']) && data.id === storyData.id && data.version === 1, 'story', 'Unknown script or version.');
    line(data.title, 'title', 50);
    line(data.hook, 'hook');
    for (const key of ['speakers', 'chapters', 'nodes', 'journal', 'endings']) table(data[key], key);
    check(Object.keys(data.nodes).length <= 512, 'nodes', 'Use up to 512 dialogue nodes.');
    for (const [name, row] of Object.entries(data.chapters)) {
        check(fields(row, ['title']), name, 'Unknown chapter property.');
        line(row.title, name + '.title', 50);
    }
    for (const [name, row] of Object.entries(data.speakers)) {
        const reference = storyData.speakers[name];
        check(reference && fields(row, ['site', 'route', 'stop', 'kind', 'name', 'role', 'place', 'action']) &&
            ['site', 'route', 'stop', 'kind'].every(k => row[k] === reference[k]),
            name, 'Match a registered district actor and route.');
        for (const key of ['name', 'role', 'place', 'action']) line(row[key], name + '.' + key, 50);
    }
    const targets = (node, actor, p) => check(known(data.nodes, node) &&
        data.nodes[node]?.speaker === actor && known(data.speakers, actor), p, 'Check the destination node and speaker.');
    check(Array.isArray(data.stages) && integer(data.stages.length, 1, 128),
        'stages', 'Use one to 128 quest objectives.');
    const stages = new Set();
    for (const row of data.stages) {
        check(fields(row, ['id', 'chapter', 'until', 'all', 'objective', 'targets']) && id(row.id) && !stages.has(row.id) &&
            known(data.chapters, row.chapter), 'stages', 'Each stage needs a unique id and existing chapter.');
        stages.add(row.id);
        if ('all' in row) tags(row.all, row.id + '.all');
        tags(row.until, row.id + '.until');
        table(row.targets, row.id + '.targets');
        for (const [speaker, target] of Object.entries(row.targets)) targets(target, speaker, row.id + '.targets.' + speaker);
        line(row.objective, row.id + '.objective');
    }
    const duel = data.duel;
    check(fields(duel, ['id', 'speaker', 'outcomes', 'objective']) && duel.id === storyData.duel.id &&
        duel.speaker === storyData.duel.speaker && fields(duel.outcomes, ['won', 'lost', 'yielded']), 'duel', 'Check the encounter and outcomes.');
    line(duel.objective, 'duel.objective');
    for (const outcome of ['won', 'lost', 'yielded']) targets(duel.outcomes[outcome], duel.speaker, 'duel.' + outcome);
    for (const [name, row] of Object.entries(data.nodes)) {
        const p = 'nodes.' + name;
        check(fields(row, ['speaker', 'text', 'choices', 'variants', 'gesture', 'prop', 'heading']) &&
            known(data.speakers, row.speaker), p, 'Missing speaker or unexpected property.');
        if ('heading' in row) line(row.heading, p + '.heading', 50);
        if ('gesture' in row) check(gestures.includes(row.gesture), p, 'Unknown performance cue.');
        if ('prop' in row) check(props.includes(row.prop), p, 'Unknown prop.');
        variants(row, p);
        check(Array.isArray(row.choices) && integer(row.choices.length, 1, 4), p, 'Use one to four responses.');
        const choices = new Set();
        for (const c of row.choices) {
            check(fields(c, ['id', 'text', 'all', 'stat', 'delta', 'next', 'back', 'close', 'duel', 'ending', 'log', 'set']) &&
                id(c.id) && !choices.has(c.id), p, 'Invalid or duplicate response.');
            choices.add(c.id);
            const q = p + '.' + c.id;
            line(c.text, q, 65);
            const exits = ['next', 'close', 'back', 'ending', 'duel'].filter(k => k in c);
            check(exits.length <= 1 && (exits.length || c.set?.length), q, 'Choose a single destination or advance the objective.');
            if ('all' in c) tags(c.all, q + '.all');
            if ('set' in c) tags(c.set, q + '.set', flags);
            if ('log' in c) check(known(data.journal, c.log), q, 'Unknown journal entry.');
            if ('next' in c) targets(c.next, row.speaker, q);
            if ('back' in c) targets(c.back, row.speaker, q);
            if ('close' in c || 'back' in c) check(!c.delta && !c.log && !c.set && (!('close' in c) || c.close === true),
                q, 'Back and close must leave inventory and story untouched.');
            if ('duel' in c) check(c.duel === duel.id && row.speaker === duel.speaker, q, 'Unknown opponent.');
            if ('ending' in c) check(known(data.endings, c.ending), q, 'Unknown ending.');
            if ('stat' in c) check(fields(c.stat, ['name', 'min']) &&
                known(catalog.stats, c.stat.name) && integer(c.stat.min, 1, 6), q, 'Unknown skill or rank.');
            if (!('delta' in c)) continue;
            const d = c.delta;
            check(fields(d, ['key', 'coins', 'xp', 'items']) && id(d.key) && integer(d.xp ?? 0, 0, 999999) &&
                integer(d.coins ?? 0, -999999, 999999) && d.xp !== null && d.coins !== null, q, 'Invalid receipt, coins or XP.');
            keys.set(d.key, (keys.get(d.key) ?? 0) + 1);
            if ('items' in d) {
                table(d.items, q + '.delta.items');
                for (const [item, n] of Object.entries(d.items)) check(known(catalog.items, item) && n !== 0 &&
                    integer(n, -99, 99), q, 'Invalid item or quantity.');
            }
        }
    }
    for (const [key, value] of Object.entries(data.journal)) line(value, 'journal.' + key);
    for (const [key, row] of Object.entries(data.endings)) {
        check(fields(row, ['text', 'title', 'variants']), key, 'Unknown ending property.');
        line(row.title, key + '.title', 50);
        variants(row, 'endings.' + key);
    }
    for (const tag of reads) check(flags.has(tag), tag, 'This flag is never set.');
    return { reads, keys };
}

// Collapse equivalent routes using only the facts that a future line can
// observe. Check every style of play with no assumed supply of food or cash.
function walk(data, { reads, keys }) {
    const errors = new Set(), stages = new Set(), paths = {}, examples = {}, links = new Map();
    const responses = new Set(), seen = new Map(), texts = new Set();
    const canFinish = new Set(), earlier = new Map(), forward = new Map(), queue = [];
    const first = createStory();
    const fake = { data, game: { stats: { might: 6, agility: 6, insight: 6 } }, apply: () => ({ ok: true }) };
    const repeated = new Set([...keys].filter(([, n]) => n > 1).map(([key]) => key));
    const signature = ({ s, used, bag }) => JSON.stringify([
        s.ending, s.duel, Object.entries(s.focus).sort(), s.flags.filter(f => reads.has(f)).sort(),
        used.filter(k => repeated.has(k)).sort(), Object.entries(bag).sort()
    ]);
    function enqueue(state) {
        const key = signature(state);
        if (seen.has(key)) return seen.get(key);
        if (queue.length >= 20000) throw new RangeError('More than 20,000 distinct story states. Simplify the branches.');
        const index = queue.length;
        seen.set(key, index);
        queue.push(state);
        earlier.set(index, new Set());
        forward.set(index, new Set());
        return index;
    }
    enqueue({ s: first, used: [], bag: {} });
    function connect(i, j, free, progress) {
        if (free) earlier.get(j).add(i);
        if (progress) forward.get(i).add(j);
    }
    function link(from, label, to) {
        links.set([from, label, to].join('/'), { from, choice: label, to });
    }
    const capture = (key, row, text, history) => {
        const n = row.variants?.findIndex(alt => alt.text === text) ?? -1;
        examples[key + '.' + (n < 0 ? 'base' : n)] ??= history;
        texts.add(text);
    };
    for (let i = 0; i < queue.length; ++i) {
        const { s, used, bag } = queue[i];
        const info = describe(s, fake);
        if (s.ending) {
            paths['#' + s.ending] ??= s.history;
            capture('#' + s.ending, data.endings[s.ending], info.ending.text, s.history);
            if (Object.values(bag).some(Boolean)) errors.add(s.ending + ' · Unresolved quest item.');
            canFinish.add(i);
            continue;
        }
        stages.add(info.stage);
        examples['stage:' + info.stage] ??= s.history;
        if (s.duel) {
            paths['@'] ??= s.history;
            for (const [outcome, target] of Object.entries(data.duel.outcomes)) {
                const after = { ...s };
                resolveDuel(after, outcome, fake);
                connect(i, enqueue({ s: after, used, bag }), true, true);
                link('@', outcome, target);
            }
            continue;
        }
        for (const marker of info.markers) {
            const dialog = talk(s, marker.id, fake);
            const row = data.nodes[dialog.node];
            paths[dialog.node] ??= s.history;
            capture(dialog.node, row, dialog.text, s.history);
            for (const { id } of dialog.choices) {
                const c = row.choices.find(option => option.id === id);
                const edge = dialog.node + '/' + id;
                responses.add(edge);
                examples[edge] ??= s.history;
                const after = { ...s };
                const r = choose(after, dialog.node, id, fake);
                if (!r.ok) throw new RangeError(edge + ' · Invalid transition.');
                const loot = { ...bag };
                let free = !c.stat && !(c.delta?.coins < 0);
                for (const [item, n] of Object.entries(c.delta?.items ?? {})) {
                    if (!isQuest(item)) {
                        // Spending a normal item can fail with an empty bag.
                        // Granting one can fail with a full bag.
                        free = false;
                        continue;
                    }
                    loot[item] = (loot[item] ?? 0) + n;
                    if (!integer(loot[item], 0, 99)) errors.add(edge + ' · Quest item underflow or overflow.');
                }
                if (c.delta && used.includes(c.delta.key)) errors.add(edge + ' · A receipt is claimed twice on one path.');
                if (c.back || c.close) {
                    let replay;
                    try { replay = restoreStory(after, { data }); }
                    catch { replay = null; }
                    if (JSON.stringify(replay) !== JSON.stringify(after)) errors.add(edge + ' · Cannot resume this return path.');
                }
                connect(i, enqueue({ s: after, bag: loot, used: c.delta ? [...used, c.delta.key] : used }), free, !c.back && !c.close);
                if (c.close) continue;
                const to = c.next ?? c.back ?? (c.duel ? '@' : c.ending ? '#' + c.ending : null);
                if (to) link(dialog.node, id, to);
                else {
                    for (const next of describe(after, fake).markers) link(dialog.node, id, next.entry);
                }
            }
        }
    }
    for (const j of canFinish) {
        for (const i of earlier.get(j)) canFinish.add(i);
    }
    if (canFinish.size !== queue.length) {
        const stuck = queue.findIndex((_, i) => !canFinish.has(i));
        const route = queue[stuck].s.history.slice(-3).join(' → ') || 'start';
        errors.add(route + ' · No ending reachable with an empty purse and no skill gates.');
    }
    const visiting = new Set(), longest = new Map();
    function depth(i) {
        if (visiting.has(i)) throw new RangeError('Unbounded dialogue loop. Use an explicit back response for a reversible question.');
        if (longest.has(i)) return longest.get(i);
        if (visiting.size >= 128) throw new RangeError('Route exceeds the 128-step save limit.');
        visiting.add(i);
        let distance = 0;
        for (const j of forward.get(i)) distance = Math.max(distance, depth(j) + 1);
        visiting.delete(i);
        longest.set(i, distance);
        return distance;
    }
    for (let i = 0; i < queue.length; i++) depth(i);
    const maximum = Math.max(...longest.values());
    if (maximum > 128) errors.add('Route exceeds the 128-step save limit.');
    for (const stage of data.stages) if (!stages.has(stage.id)) errors.add(stage.id + ' · Unreachable objective.');
    for (const [key, row] of Object.entries(data.nodes)) {
        if (!paths[key]) errors.add(key + ' · Unreachable dialogue.');
        for (const c of row.choices) {
            if (!responses.has(key + '/' + c.id)) errors.add(key + '/' + c.id + ' · Unreachable response.');
        }
    }
    for (const key of Object.keys(data.endings)) {
        if (!paths['#' + key]) errors.add(key + ' · Unreachable ending.');
    }
    for (const [name, row] of [...Object.entries(data.nodes), ...Object.entries(data.endings)]) {
        if (!texts.has(row.text)) errors.add(name + '.text · This line is never shown.');
        row.variants?.forEach((v, i) => {
            if (!texts.has(v.text)) errors.add(name + '.variants.' + i + ' · This line is never shown.');
        });
    }
    return {
        paths, examples, links: [...links.values()], errors: [...errors], stats: {
            nodes: Object.keys(data.nodes).length, responses: responses.size, endings: Object.keys(data.endings).length,
            stages: stages.size, states: queue.length, longest: maximum
        }
    };
}

export function validateStory(data) {
    const warnings = [];
    try {
        const facts = checkShape(data, warnings);
        const result = walk(data, facts);
        return { ok: !result.errors.length, warnings, ...result };
    } catch (error) {
        return { ok: false, errors: [error.message], warnings, stats: null, links: [], paths: {}, examples: {} };
    }
}

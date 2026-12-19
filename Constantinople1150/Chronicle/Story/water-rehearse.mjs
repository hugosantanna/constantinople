// The lab has no player slot. Rebuild the earlier ledger through real story
// decisions. Only the three street outcomes and purse size are staged.
import { example, readTable } from './table-rehearse.mjs';
import { Knock } from './knock.mjs';
import { tableTitles, knockTitles } from './chapter-titles.mjs';
import { apply } from '../Systems/index.mjs';
import { Water } from './water.mjs';
import { lines, choices, settlements, objectives, evidence } from './water-lines.mjs';

const last = {
    wake: 'kin plain guard keep', supper: 'kin plain guard share',
    mornings: 'workers plain guard keep', seven: 'workers plain guard share',
    threshold: 'public keep', chorus: 'public share', third: 'workers plain guard knock'
};

export const examples = {
    tap: 'ask follow tap',
    look: 'ask follow look',
    dry: 'ask follow tap right',
    proof: 'ask follow look left',
    repair: 'ask follow look left repair account',
    return: 'ask follow tap right leave return account',
    buy: 'ask follow tap left buy account',
    carry: 'ask follow look leave carry fill give'
};

export function scene({ ending = 'cords', letter = 'third', coins = 1 } = {}) {
    if (typeof ending !== 'string' || !Object.hasOwn(tableTitles, ending) ||
        typeof letter !== 'string' || !Object.hasOwn(knockTitles, letter) || ![0, 1].includes(coins))
        throw new RangeError('Unknown prior ending or purse');
    const { table } = example(readTable(), ending);
    const knock = new Knock({ table });
    const before = 'kin plain clean keep workers plain crowd share ';
    for (const id of (before + last[letter]).split(' ')) {
        const result = knock.active ? knock.resolve(id) : knock.choose(knock.talk(knock.target).node, id);
        if (!result.ok) throw new Error('Missing prior choice ' + id);
    }
    if (knock.outcome?.prior !== ending || knock.outcome.id !== letter ||
        !apply(knock.game, { coins: coins - knock.game.coins }).ok)
        throw new Error('Missing prior receipt');
    return { knock, can: tx => apply(knock.game, tx, { dryRun: true }), apply: tx => apply(knock.game, tx) };
}

export function rehearseWater({ ending = 'cords', letter = 'third', coins = 1, path = [] } = {}) {
    if (!Array.isArray(path) || path.length > 32 ||
        path.some(id => typeof id !== 'string' || !Object.hasOwn(choices, id)))
        throw new RangeError('Invalid rehearsal path');
    const host = scene({ ending, letter, coins });
    const water = new Water(host);
    const history = [];
    let blocked = null;
    for (const id of path) {
        const line = water.talk(water.target);
        const result = water.choose(line?.node, id);
        if (!result.ok) {
            blocked = result.reason;
            break;
        }
        const choice = line.choices.find(c => c.id === id);
        history.push({ line, choice, reply: result.dialogue, phase: water.phase, coins: host.knock.game.coins });
    }
    const last = history.at(-1)?.reply;
    return {
        ending, letter, coins, water, history, blocked, path: path.slice(0, history.length),
        reply: last, line: last?.choices.length ? last : water.talk(water.target),
        balance: host.knock.game.coins, page: water.describe()
    };
}

export function readWater(query) {
    const data = new URLSearchParams(query);
    const path = data.get('steps') || '';
    const purse = data.get('coin') ?? '1';
    if (!['0', '1'].includes(purse) || path.length > 320) throw new RangeError('Invalid rehearsal link');
    return rehearseWater({
        ending: data.get('ending') ?? 'cords', letter: data.get('letter') ?? 'third',
        coins: Number(purse), path: path ? path.split('.') : []
    });
}

export function waterLink({ ending, letter, coins, path }, lang) {
    return '/Story/water-lab.html?' + new URLSearchParams({ lang, ending, letter, coin: coins, steps: path.join('.') });
}

// Authoring changes only text. Keep the path, causal links, transaction
// keys and all other game data out of an imported translation file.
const row = (key, text) => [key, text];
function rows(name, obj) { return Object.entries(obj).map(([id, pair]) => row(name + '.' + id, pair)); }

export const script = Object.fromEntries([
    ...rows('lines', lines), ...rows('choices', choices),
    ...Object.entries(settlements).flatMap(([id, section]) => rows('settlements.' + id, section)),
    ...rows('objectives', objectives), ...rows('evidence', evidence)
]);

const ids = new Map(Object.entries(script).map(([key, value]) => [value, key]));
export const lineId = value => ids.get(value);
export const budget = key => key.startsWith('choices.') ? 76 : key.endsWith('.title') ? 45 : 150;

export function readDraft(input) {
    const exact = (row, keys) => row && typeof row === 'object' && !Array.isArray(row) &&
        Object.keys(row).length === keys.length && keys.every(k => Object.hasOwn(row, k));
    if (!exact(input, ['format', 'lines']) || input.format !== 'water.lines.1' ||
        !exact(input.lines, Object.keys(script))) throw new RangeError('water.lines.1');
    const draft = {};
    for (const key of Object.keys(script)) {
        const pair = input.lines[key];
        if (!exact(pair, ['en', 'pt'])) throw new RangeError(key);
        draft[key] = {};
        for (const lang of ['en', 'pt']) {
            const text = pair[lang];
            if (typeof text !== 'string' || !text.trim() || text.length > budget(key) ||
                /[\u0000-\u001f\u007f-\u009f\u202a-\u202e\u2066-\u2069]/u.test(text))
                throw new RangeError(key + '.' + lang);
            draft[key][lang] = text.trim();
        }
    }
    return { format: 'water.lines.1', lines: draft };
}

// A writer's rehearsal contains only choices. Rebuild both branches from
// independent paid ledgers. Never write to game storage or accept saved data.
import { example, readTable } from './table-rehearse.mjs';
import { settlements } from './table-data.mjs';
import { Knock } from './knock.mjs';

export const addresses = ['milion', 'well', 'irene'];
export const plans = ['plain', 'decoy', 'relay'];
export const arrivals = ['clean', 'guard', 'crowd'];
export const cases = ['i', 'ii', 'iii', 'alt'];
const decision = ['keep', 'share', 'knock'];
const sample = [
    'milion.decoy.clean.keep',
    'well.plain.guard.share',
    'milion.decoy.crowd.keep',
    'well.decoy.crowd.knock'
];

function shape(fields, position) {
    const [to, plan, result, answer] = fields;
    if (fields.length !== 4 || !addresses.includes(to) || !decision.includes(answer) ||
        (position < 2 && answer === 'knock') ||
        (to === 'irene' ? plan !== 'public' || result !== 'public' || answer === 'knock' :
            !plans.includes(plan) || !arrivals.includes(result))) {
        throw new RangeError('Invalid letter selection');
    }
    return { to, plan, result, decision: answer };
}

function read(encoded, position) {
    if (encoded.length > 32) throw new RangeError('Invalid letter link');
    return shape(encoded.split('.'), position);
}

export function edit(row, change) {
    const next = { ...row, ...change };
    if (next.to === 'irene') {
        next.plan = next.result = 'public';
        if (next.decision === 'knock') next.decision = 'keep';
    } else if (row.to === 'irene') {
        next.plan = change.plan ?? 'decoy';
        next.result = change.result ?? 'crowd';
    }
    return next;
}

function stage(ending) {
    const { table } = example(readTable(), ending);
    if (table.outcome?.id !== ending) throw new Error('Missing settlement ' + ending);
    return new Knock({ table });
}

function choose(k, id) {
    const line = k.talk(k.target);
    const result = k.choose(line.node, id);
    if (!result.ok) throw new Error('Missing letter choice ' + id);
    return result;
}

function perform(k, row) {
    const offer = k.talk(k.target), { letter, section } = k.describe();
    const { to, plan, result, decision } = row;
    choose(k, { milion: 'kin', well: 'workers', irene: 'public' }[to]);
    let challenge, options = [];
    if (to !== 'irene') {
        options = k.talk(k.target).choices.filter(c => plans.includes(c.id));
        const load = options.find(c => c.id === plan) ?? options.find(c => c.id === 'decoy');
        challenge = choose(k, load.id).challenge;
        if (!k.resolve(result).ok) throw new Error('Invalid street result');
    }
    const reply = k.talk(k.target);
    const answer = reply.choices.find(c => c.id === decision) ?? reply.choices.find(c => c.id === 'keep');
    const cue = k.describe().evidence;
    choose(k, answer.id);
    return { offer, section, letter, options, challenge, reply, cue, record: k.history.at(-1) };
}

function compact({ to, plan, result, decision }) {
    return [to, plan, result, decision];
}

export function compare({ lang = 'en', ending = 'cords', rows = sample.map(read) } = {}) {
    if (!['en', 'pt'].includes(lang) || typeof ending !== 'string' || !Object.hasOwn(settlements, ending) ||
        !Array.isArray(rows) || rows.length !== cases.length) throw new RangeError('Invalid letter comparison');
    const input = Array.from(rows, (row, i) => shape(compact(row ?? {}), i));
    const left = stage(ending);
    const first = perform(left, input[0]), second = perform(left, input[1]);
    const { proof } = left.describe();
    const last = perform(left, input[2]);
    const right = stage(ending);
    perform(right, input[0]);
    perform(right, input[1]);
    const alt = perform(right, input[3]);
    const scenes = [first, second, last, alt];
    const repaired = [];
    const normalized = scenes.map(({ record }, i) => {
        if (compact(record).join() !== compact(input[i]).join()) repaired.push(i);
        return shape(compact(record), i);
    });
    const result = (k, scene) => ({ ...scene, outcome: k.outcome, echoes: [k.echo('well'), k.echo('milion')] });
    return { lang, ending, rows: normalized, repaired, scenes, proof, link: left.link,
        branches: [result(left, last), result(right, alt)] };
}

export function readLink(params) {
    const lang = params.get('lang') === 'pt' ? 'pt' : 'en';
    const ending = params.get('ending') ?? 'cords';
    try {
        return compare({ lang, ending, rows: cases.map((key, i) => read(params.get(key) ?? sample[i], i)) });
    } catch (error) {
        if (!(error instanceof RangeError)) throw error;
        return { ...compare({ lang }), invalid: true };
    }
}

export function writeLink({ lang, ending, rows }) {
    const params = new URLSearchParams({ lang, ending });
    for (const [i, key] of cases.entries()) params.set(key, compact(rows[i]).join('.'));
    return params;
}

export function practise({ lang, ending, scenes }, index) {
    const route = scenes[index]?.challenge;
    if (!route) return null;
    const { to, plan, round } = route;
    return '/?' + new URLSearchParams({ practice: 'letter', to, plan, ending, round, lang });
}

// Preserve the writer's first choices wherever possible. Never infer a
// successful ending from a gate formula. Ask the live dialogue for the third
// option. At most ten variations per letter, usually only one or two trials.
function alternatives(row, canRelay) {
    const next = [];
    for (const to of addresses) {
        const base = edit(row, { to });
        const routes = canRelay && to !== 'irene' && base.plan !== 'relay' ?
            [base, edit(base, { plan: 'relay' })] : [base];
        for (const route of routes) {
            next.push(route, edit(route, { decision: route.decision === 'keep' ? 'share' : 'keep' }));
        }
    }
    return next;
}

function cost(a, b) {
    let score = 0;
    if (a.to !== b.to) score += 4;
    else if (a.plan !== b.plan) score += 2;
    if (a.decision !== b.decision) score += 1;
    return score > 0 ? score + 10 : 0;
}

export function findThird(page) {
    const [first, second, last, alternate] = page.rows;
    const both = [];
    for (const a of alternatives(first, page.link.helper)) {
        for (const b of alternatives(second, page.link.helper)) {
            const score = cost(first, a) + cost(second, b);
            both.push({ a, b, score, early: cost(first, a) });
        }
    }
    both.sort((x, y) => x.score - y.score || x.early - y.early);
    const to = alternate.to === 'irene' ? 'well' : alternate.to;
    const final = edit(alternate, { to, decision: 'knock' });
    for (const { a, b } of both) {
        const result = compare({ ...page, rows: [a, b, last, final] });
        if (result.branches[1].outcome.id === 'third') return result;
    }
    throw new Error('No path to the third reply');
}

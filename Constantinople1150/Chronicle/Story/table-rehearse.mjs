// The writer's desk builds a real prior ledger, then replays public choices.
// Only the results of real-time interventions are selected by hand.
import { apply } from '../Systems/index.mjs';
import { storyData } from './index.mjs';
import { rehearse } from './rehearse.mjs';
import { validateStory } from './validate.mjs';
import { Quay } from './quay.mjs';
import { Basket } from './basket.mjs';
import { Table } from './table.mjs';
import { chapter, favors, settlements, voices } from './table-data.mjs';

const text = (en, pt) => ({ en, pt });
const interventions = {
    held: text('Hold the line', 'Conter Pedro'),
    broken: text('Let Petros slip past', 'Deixar Pedro passar'),
    withdraw: text('Withdraw', 'Recuar'),
    caught: text('Reach Maria', 'Alcançar Maria'),
    lost: text('Lose the messenger', 'Perder a mensageira de vista'),
    reload: text('Reload during the attempt', 'Recarregar durante a ação'),
    away: text('Walk away from the bowl', 'Virar de costas e se afastar da tigela')
};
const positions = { leon: { home: { x: 0, y: 0 } }, changer: { x: 6, y: 0 } };
// A late simulated reload can reopen the entire scene. Keep enough room
// for witness → step → held → chase → lost → offer → turn → away → hired.
const reloadWindow = 10;
const maxLength = reloadWindow + 9;
let prior;
export const speakerCards = {
    leon: storyData.speakers.leon,
    changer: { name: voices.menas, place: text('The wagon', 'Carroça'), role: voices.changer },
    maria: { name: voices.maria, place: text('By the alley', 'Entrada da viela'), role: voices.runner }
};

function priorChoices(story, path) {
    for (const id of path.split(' ')) {
        const line = story.talk(story.describe().targets[0]);
        if (!story.choose(line.node, id).ok) throw new Error('Broken rehearsal lead at ' + id);
    }
}

function opening(favor, empty, build) {
    prior ??= validateStory(storyData).paths['#witness'];
    const { story, game, blocked } = rehearse(prior, { bread: 1, build });
    if (blocked || !story.ending) throw new Error('Missing public ending for the table');
    const quay = new Quay({ story, game });
    priorChoices(quay, 'investigate copy wage oven');
    const basket = new Basket({ quay });
    if (favor === 'pair') priorChoices(basket, 'terms board add add ask pair');
    else if (favor === 'trial' || favor === 'water') priorChoices(basket, 'terms board add ask ' + favor);
    else priorChoices(basket, 'terms carry help test guide keep hand ' + favor);
    if (empty && !apply(game, { coins: -game.coins }).ok) throw new Error('Cannot set the purse aside');
    return new Table({ basket, sites: positions });
}

function alternatives(table, line) {
    if (table.complete) return [];
    const playback = id => ({ id, text: interventions[id], simulated: true });
    if (table.active) {
        const successful = table.challenge.kind === 'rush' ? ['held', 'broken'] : ['caught', 'lost'];
        return [...successful, 'withdraw', 'reload'].map(playback);
    }
    return table.blind ? [playback('away'), ...line.choices] : line.choices;
}

function step(table, line, id) {
    if (id === 'reload') {
        return { table: new Table({ basket: table.basket, sites: positions, saved: table.serialize() }) };
    }
    if (id === 'away') {
        let cue;
        for (let n = 0; n < 120 && !cue; n++) cue = table.advance(1 / 60, positions.changer, { a: 0 });
        if (cue?.result !== 'returned') throw new Error('Missing anonymous exchange');
        return { table, cue };
    }
    const result = table.active ? table.resolve(id) : table.choose(line.node, id);
    if (!result.ok) throw new Error('Failed valid table choice ' + id);
    return { table, last: result.dialogue };
}

// Unreachable suffixes can occur when changing the prior bargain or opening a
// link from an older draft. Stop at the last valid decision and explain why.
export function readTable({ favor = 'trial', path = [], empty = false, build = 'runner' } = {}) {
    if (typeof favor !== 'string' || !Object.hasOwn(favors, favor) || typeof empty !== 'boolean' || !Array.isArray(path) ||
        path.length > maxLength || path.some(id => typeof id !== 'string' || !/^[a-z]{3,10}$/.test(id))) {
        throw new RangeError('Invalid table rehearsal');
    }
    let table = opening(favor, empty, build), last, cue;
    const before = { xp: table.game.xp, coins: table.game.coins };
    const history = [];
    for (;;) {
        const { phase } = table.state;
        const line = table.complete ? last : table.talk(table.target);
        let choices = alternatives(table, line);
        if (history.length >= reloadWindow) choices = choices.filter(c => c.id !== 'reload');
        const id = path[history.length];
        const choice = choices.find(c => c.id === id);
        if (!choice || choice.disabled) {
            return { favor, empty, path: path.slice(0, history.length), table, line, history, before, choices, cue,
                blocked: id ? choice?.reason ?? chapter.stale : null };
        }
        history.push({ phase, line, choice });
        ({ table, last, cue } = step(table, line, id));
    }
}

// Only a known bargain and a bounded sequence of local reply ids cross the URL.
// Read links into ordinary data, never revive a saved actor, receipt or script.
function decode(favor, steps, purse) {
    if (typeof steps !== 'string' || steps.length > maxLength * 11 || !['0', '1'].includes(purse)) {
        throw new RangeError('Invalid link');
    }
    return readTable({ favor, path: steps ? steps.split('.') : [], empty: purse === '1' });
}

export function readLink(params) {
    const lang = params.get('lang') === 'pt' ? 'pt' : 'en';
    const link = { lang, run: null, pinned: null, repaired: false };
    try {
        link.run = decode(params.get('favor') ?? 'trial', params.get('path') ?? '', params.get('empty') ?? '0');
        link.repaired = !!link.run.blocked;
        if (params.has('pin')) {
            const [favor, purse, steps, extra] = params.get('pin').split('/', 4);
            if (extra != null) throw new RangeError('Invalid comparison');
            const pinned = decode(favor, steps, purse);
            if (pinned.table.complete && !pinned.blocked) link.pinned = pinned;
            else link.repaired = true;
        }
    } catch (error) {
        if (!(error instanceof RangeError)) throw error;
        link.run ??= readTable();
        link.repaired = true;
    }
    return link;
}

export function writeLink({ lang, run, pinned }) {
    const params = new URLSearchParams({ lang, favor: run.favor });
    if (run.path.length) params.set('path', run.path.join('.'));
    if (run.empty) params.set('empty', '1');
    if (pinned) params.set('pin', [pinned.favor, Number(pinned.empty), pinned.path.join('.')].join('/'));
    return params;
}

export function retryPath(run) {
    const last = run.path.findLastIndex(id => id === 'step' || id === 'chase' || id === 'turn');
    return last < 0 ? null : run.path.slice(0, last);
}

// Representative scenes for the ending index. An ally needs their own
// prior bargain. Keep the current one everywhere else.
export function example(run, id) {
    if (!Object.hasOwn(settlements, id)) throw new RangeError('Unknown settlement');
    const ally = Object.keys(favors).find(key => favors[key].ally === id);
    const favor = ally ?? run.favor;
    let prefix = 'hands';
    if (id === 'cords') prefix = 'hands offer turn away';
    if (id === 'hired') prefix = 'hands offer turn cloak';
    if (id === 'name') prefix = 'step held chase caught listen return';
    if (id === 'escort') prefix = 'step broken';
    if (id === 'knots') prefix = 'step held stay';
    if (id === 'oven') prefix = 'step held chase lost';
    return readTable({ favor, build:run.table?.game.build, empty: run.empty && id !== 'escort', path: [...prefix.split(' '), id] });
}

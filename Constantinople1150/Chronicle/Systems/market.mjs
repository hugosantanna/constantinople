// The Fourth Cup is optional and does not consume a story item or move a
// story cursor. Only agreements belong in the save. Moving the small counters
// on the merchant's balance is a reversible experiment until the load is tied.
import { apply, catalog } from './index.mjs';
import { fail, MAX_TOTAL } from './player.mjs';
import { locate } from './market-sites.mjs';

const both = (en, pt) => ({ en, pt });
const prefix = 'market:fourth:';
const stages = ['potter', 'scale', 'table'];
const choices = [['accept'], ['pack', 'hire'], ['fee', 'sash', 'lesson']];
const title = both('The Fourth Cup', 'O quarto copo');
const objectives = {
    potter: both('Visit the potter’s workbench.', 'Visite a bancada do oleiro.'),
    scale: both('Balance the potter’s load at the merchant’s scales.', 'Equilibre a carga do oleiro na balança do mercador.'),
    table: both('Set the seven pieces on the family table.', 'Ponha as sete peças na mesa da família.'),
    done: both('Four cups. Four places at the table.', 'Quatro copos. Quatro lugares à mesa.'),
};
const lines = {
    potter: both(
        '“My daughter has a room of her own at last. I made her a jug, two bowls and two cups. She made two more. Who for? ‘I haven’t met them yet,’ she said. Will you take the set?”',
        '“Minha filha enfim tem um canto só dela. Fiz uma jarra, duas tigelas e dois copos. Ela fez mais dois. Pra quem? ‘Ainda não sei. Nem conheci a vizinhança’, disse ela. Leva as peças pra mim?”'),
    scale: both(
        'Use a small counter for each piece. The jug is tied on the left. Shift the bowls and cups until the two baskets hang level.',
        'Cada ficha vale uma peça. A jarra já está presa à esquerda. Mude as tigelas e os copos de lado até equilibrar os dois cestos.'),
    balanced: both(
        'The beam rests level. Tie the baskets while the rims are quiet.',
        'A haste parou na horizontal. Amarre os cestos agora que as peças pararam de bater.'),
    hint: both('One bowl weighs as much as three cups.', 'Uma tigela pesa tanto quanto três copos.'),
    table: both(
        'A woman from next door comes to borrow a light. The potter’s daughter takes down a third cup. “Sit with us. And you, what do I owe you for the trouble?”',
        'Uma vizinha vem pedir fogo. A filha do oleiro pega o terceiro copo. “Sente com a gente. E você, quanto lhe devo pelo trabalho?”'),
    waiting: both(
        'The potter’s mark is still visible in the damp clay by the door.',
        'Ainda se vê a marca do oleiro no barro úmido junto à porta.'),
    ready: both('Seven pieces wait in two baskets.', 'Sete peças esperam em dois cestos.'),
    tied: both('You have the two baskets. The cups no longer knock together.',
        'Você leva os dois cestos. Os copos já não batem uns nos outros.'),
    fee: both('Two coins change hands.', 'Duas moedas mudam de mãos.'),
    sash: both('She folds the carrying sash and puts it in your pack.', 'Ela dobra a faixa de carga e a guarda na sua bolsa.'),
    lesson: both('She shows you how to turn a thin rim without pinching it.',
        'Ela ensina a dar forma a uma borda fina sem apertar o barro.'),
    end: both('Another knock. She slides the fourth cup across the table.',
        'Outra batida à porta. Ela desliza o quarto copo pela mesa.'),
};
const labels = {
    accept: both('Take the two baskets', 'Levar os dois cestos'),
    cup_left: both('Move a cup left', 'Passar um copo para a esquerda'),
    cup_right: both('Move a cup right', 'Passar um copo para a direita'),
    bowl_left: both('Move a bowl left', 'Passar uma tigela para a esquerda'),
    bowl_right: both('Move a bowl right', 'Passar uma tigela para a direita'),
    pack: both('Tie the baskets', 'Amarrar os cestos'),
    hire: both('Hire a packer · 1 coin', 'Pagar pelo serviço · 1 moeda'),
    fee: both('Take two coins', 'Receber duas moedas'),
    sash: both('Keep the carrying sash', 'Ficar com a faixa de carga'),
    lesson: both('Ask for a pottery lesson', 'Pedir uma aula de cerâmica'),
};

// The nominal masses are the Jug, Bowl and Cup profiles from props.json,
// rounded to integer grams for exact comparisons. These are game values.
export const vesselGrams = Object.freeze({ Jug: 900, Bowl: 450, Cup: 150 });

export function marketSites(world, ground, options) {
    return locate(world, ground, vesselGrams, options);
}

function basket(jugs, bowls, cups) {
    const grams = jugs * vesselGrams.Jug + bowls * vesselGrams.Bowl + cups * vesselGrams.Cup;
    return { jugs, bowls, cups, grams };
}

// One jug stays tied on the left. Encode the independent choices for two
// bowls and four cups in 3 × 5 positions. Position zero starts visibly uneven.
function layout(packing, lang) {
    if (!Number.isInteger(packing) || packing < 0 || packing >= 15) throw new RangeError('Invalid packing');
    const cups = packing % 5, bowls = Math.floor(packing / 5);
    const left = basket(1, 2 - bowls, cups), right = basket(0, bowls, 4 - cups);
    const balanced = left.grams === right.grams;
    const count = (n, en, pt) => n + ' ' + (lang === 'pt' ? pt : en) + (n === 1 ? '' : 's');
    const describe = side => [
        count(side.jugs, 'jug', 'jarra'), count(side.bowls, 'bowl', 'tigela'),
        count(side.cups, 'cup', 'copo'), side.grams + ' g',
    ].join(', ');
    const alt = lang === 'pt'
        ? 'À esquerda, ' + describe(left) + '. À direita, ' + describe(right) + '.'
        : 'Left, ' + describe(left) + '. Right, ' + describe(right) + '.';
    return { left, right, balanced, alt };
}

function progress(game) {
    const history = game.claimed.filter(key => key.startsWith(prefix)).map(key => key.slice(prefix.length));
    for (const [step, id] of history.entries()) {
        if (!choices[step]?.includes(id)) throw new RangeError('Invalid Fourth Cup receipt sequence');
    }
    return { next: stages[history.length] ?? null, outcome: history[2] ?? null };
}

function options(next, load, packing) {
    if (next === 'potter') return { accept: {} };
    if (next === 'table') return {
        fee: { coins: 2, xp: 15 },
        sash: { items: { sash: 1 }, xp: 15 },
        lesson: { xp: 30 },
    };
    const moves = {};
    if (load.right.cups) moves.cup_left = packing + 1;
    if (load.left.cups) moves.cup_right = packing - 1;
    if (load.right.bowls) moves.bowl_left = packing - 5;
    if (load.left.bowls) moves.bowl_right = packing + 5;
    if (load.balanced) return { pack: { xp: 5 }, ...moves };
    return { ...moves, hire: { coins: -1 } };
}

function panel(game, site, packing, lang) {
    const { next, outcome } = progress(game);
    const here = typeof site === 'string' ? site : site?.id;
    if (!stages.includes(here)) throw new RangeError('Unknown market site');
    const load = here === 'scale' && next === here ? layout(packing, lang) : null;
    let text;
    if (outcome) text = lines[outcome][lang] + ' ' + lines.end[lang];
    else if (here !== next) text = lines[{ potter: 'waiting', scale: 'ready', table: 'tied' }[next]][lang];
    else if (load?.balanced) text = lines.balanced[lang];
    else {
        text = lines[here][lang];
        if (load && game.stats.insight >= 3) text += ' ' + lines.hint[lang];
    }
    const actions = here === next ? options(next, load, packing) : {};
    return { here, next, outcome, text, load, actions };
}

function run(game, info, action, packing, dryRun) {
    const failure = reason => ({ ...fail(reason), packing });
    if (game.duel) return failure('combat');
    if (typeof action !== 'string') return failure('invalid');
    const key = prefix + action;
    if (game.claimed.includes(key)) return failure('claimed');
    if (!Object.hasOwn(info.actions, action)) return failure('invalid');
    const option = info.actions[action];
    if (typeof option === 'number') return { ok: true, reason: null, events: [], packing: option };
    const delta = { ...option, key };
    if (delta.xp) delta.xp = Math.min(delta.xp, MAX_TOTAL - game.xp);
    const result = apply(game, delta, { dryRun });
    if (!result.ok) return failure(result.reason);
    result.events.push({ type: 'market', site: info.here, action });
    return { ...result, packing: 0 };
}

export function marketView(game, site, lang = 'en', packing = 0) {
    if (!['en', 'pt'].includes(lang)) throw new RangeError('Unknown market language');
    const info = panel(game, site, packing, lang);
    const { next, outcome, text, load } = info;
    const actions = Object.keys(info.actions).map(id => {
        const check = run(game, info, id, packing, true);
        const xp = check.events.find(e => e.type === 'xp')?.delta;
        return {
            id, label: labels[id][lang] + (xp ? ' · +' + xp + ' XP' : ''),
            ok: check.ok, reason: check.ok ? null : catalog.messages[check.reason][lang],
        };
    });
    return {
        title: title[lang], text, objective: objectives[next ?? 'done'][lang],
        next, actions, load, done: !!outcome,
    };
}

export function marketAct(game, site, actionId, packing = 0, { dryRun = false } = {}) {
    if (!Number.isInteger(packing) || packing < 0 || packing >= 15 || !stages.includes(site?.id ?? site)) {
        return { ...fail('invalid'), packing: 0 };
    }
    return run(game, panel(game, site, packing, 'en'), actionId, packing, dryRun);
}

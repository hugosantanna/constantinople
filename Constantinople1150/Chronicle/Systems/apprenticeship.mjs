// One school and one optional specialty. Work already recorded in the game
// opens a route. No talent awards a stat, an item, XP or a refill on selection.
import { catalog } from './catalog.mjs';

const text = (en, pt) => ({ en, pt });
export const SPECIALTY_XP = 50;
export const BENCH_RECEIPT = 'apprentice:bench:rebate';
const schools = {
    road: {
        name: text('The porters’ road', 'Caminho dos carregadores'),
        description: text(
            'Halve the penalties of a heavy pack. Running costs 8% less stamina.',
            'Reduza pela metade as penalidades da carga pesada. Correr gasta 8% menos fôlego.'),
        unlock: text(
            'Start as a Courier, take Anna’s order or accept the potter’s delivery.',
            'Comece como Mensageiro ou aceite o pedido de Ana ou a entrega do oleiro.'),
        build: 'runner', receipts: ['loaf_order', 'market:fourth:accept'],
        effects: { loadPenalty: .5, runCost: .92 },
        specialties: {
            relay: {
                name: text('Relay pace', 'Passo de revezamento'),
                description: text(
                    'Run 5% faster at 25% below normal cost. Recovery after running starts 0.30 s later.',
                    'Corra 5% mais rápido gastando 25% menos que o normal. O fôlego demora mais 0,30 s para voltar.'),
                effects: { runSpeed: 1.05, runCost: .75, runDelay: .76 },
            },
            slip: {
                name: text('Slip the blow', 'Esquiva rente'),
                description: text(
                    'Evade an incoming blow to recover 80% of the step’s cost instead of 45%. Guarding costs 15% more.',
                    'Ao evitar um golpe, recupere 80% do custo da esquiva em vez de 45%. A defesa custa 15% a mais.'),
                effects: { evasionRefund: .80, guardCost: 1.15 },
            },
        },
    },
    yard: {
        name: text('The practice yard', 'Pátio de treino'),
        description: text(
            'Gain 0.10 s to land a counter after a parry or a successful sidestep.',
            'Ganhe mais 0,10 s para contra-atacar após um aparo ou uma esquiva bem-sucedida.'),
        unlock: text(
            'Start as a Porter, win any bout or settle the claim with Leon. A peaceful settlement counts.',
            'Comece como Carregador, vença um duelo ou resolva a disputa com Leão. Um acordo pacífico também vale.'),
        build: 'porter', receipts: ['duel:spar', 'duel:leon', 'duel:master', 'loaf_settlement'],
        effects: { evadeCounter: .90, parryCounter: .95 },
        specialties: {
            riposte: {
                name: text('First touch', 'Primeiro toque'),
                description: text(
                    'Quick counters deal 1.95× normal damage. Heavy counters fall to 1.25×. Both start at 1.55×.',
                    'Contra-ataques rápidos causam 1,95× o dano normal. Os fortes caem para 1,25×. O padrão é 1,55×.'),
                effects: { quickCounter: 1.95, heavyCounter: 1.25 },
            },
            drive: {
                name: text('Full turn', 'Giro completo'),
                description: text(
                    'Heavy counters deal 1.90× normal damage. Quick counters fall to 1.20×. Both start at 1.55×.',
                    'Contra-ataques fortes causam 1,90× o dano normal. Os rápidos caem para 1,20×. O padrão é 1,55×.'),
                effects: { quickCounter: 1.20, heavyCounter: 1.90 },
            },
        },
    },
    bench: {
        name: text('The workbench', 'Bancada de ofício'),
        description: text(
            'Save one coin on the first weapon or padded vest above the minimum price. Once per journey.',
            'Poupe uma moeda na primeira arma ou colete acolchoado acima do preço mínimo. Uma vez por jornada.'),
        spent: text('Your one-coin discount has been used on this journey.',
            'Você já usou o desconto de uma moeda nesta jornada.'),
        unlock: text(
            'Start as a Scribe, hear Irene’s account, deliver the pottery or finish the quay inquiry.',
            'Comece como Escriba, ouça o relato de Irene, entregue a cerâmica ou conclua a investigação do cais.'),
        build: 'scribe', receipts: ['loaf_weaver', 'market:fourth:fee', 'market:fourth:sash', 'market:fourth:lesson'],
        effects: {},
        specialties: {
            ration: {
                name: text('A measured meal', 'Refeição na medida'),
                description: text(
                    'Recover 4 extra stamina per second after eating. Without a meal, recover 2 less per second.',
                    'Depois de comer, recupere mais 4 de fôlego por segundo. Sem refeição, recupere 2 a menos por segundo.'),
                effects: { fedRegen: 4, hungryRegen: -2 },
            },
            grip: {
                name: text('Steady grip', 'Pegada firme'),
                description: text(
                    'Guarding costs 25% less stamina. You have 0.04 s less to parry.',
                    'A defesa gasta 25% menos fôlego. Você tem 0,04 s a menos para aparar.'),
                effects: { guardCost: .75, parryShift: -.04 },
            },
        },
    },
};

// Precompute immutable combinations. Recompute the player's derived values
// from base equipment on every inspection, never by modifying item records.
const base = Object.freeze({
    loadPenalty: 1, runCost: 1, runSpeed: 1, runDelay: .46,
    evasionRefund: .45, guardCost: 1, parryShift: 0,
    evadeCounter: .80, parryCounter: .85, quickCounter: 1.55, heavyCounter: 1.55,
    fedRegen: 0, hungryRegen: 0,
});
const effects = new Map(), parents = new Map();
for (const [id, school] of Object.entries(schools)) {
    effects.set(id, Object.freeze({ ...base, ...school.effects }));
    for (const [key, row] of Object.entries(school.specialties)) {
        parents.set(key, id);
        effects.set(key, Object.freeze({ ...effects.get(id), ...row.effects }));
    }
}

export function technique(game) {
    return effects.get(game.talents.at(-1)) ?? base;
}

// The campaign checks the lead and choice against the story on restore.
// A stray prefix alone cannot attest that the quay inquiry was settled.
const quayReceipt = /^district\.quay\.[a-z0-9_]+\.[a-z0-9_]+\.(heard|read|direct)\.(known|quiet)$/;

function eligible(game, id) {
    const school = schools[id];
    return game.build === school.build || school.receipts.some(key => game.claimed.includes(key)) ||
        (id === 'bench' && game.claimed.some(key => quayReceipt.test(key)));
}

export function validTalents(game) {
    const path = game.talents;
    if (!Array.isArray(path) || path.length > 2 || Object.keys(path).length !== path.length) return false;
    if (path.length === 0) return true;
    if (typeof path[0] !== 'string' || !Object.hasOwn(schools, path[0]) || !eligible(game, path[0])) return false;
    return path.length === 1 || (parents.get(path[1]) === path[0] && game.xp >= SPECIALTY_XP);
}

export function trainingReason(game, id) {
    if (game.duel) return 'combat';
    if (id === null) return game.talents.length ? null : 'noSchool';
    if (!effects.has(id)) return 'invalid';
    const parent = parents.get(id);
    if (!eligible(game, parent ?? id)) return 'schoolLocked';
    if (game.talents.includes(id)) return 'learned';
    if (parent && !game.talents.length) return 'schoolFirst';
    if (game.talents.length && (!parent || parent !== game.talents[0] || game.talents.length === 2)) return 'leaveSchool';
    if (parent && game.xp < SPECIALTY_XP) return 'specialtyXp';
    return null;
}

export function apprenticeship(game, lang = 'en') {
    if (!['en', 'pt'].includes(lang)) throw new RangeError('Unknown apprenticeship language');
    const status = id => {
        const reason = trainingReason(game, id);
        return { ok: !reason, reason: reason ? catalog.messages[reason][lang] : null };
    };
    function node(id, row) {
        const spent = id === 'bench' && game.claimed.includes(BENCH_RECEIPT);
        return {
            id, name: row.name[lang], description: (spent ? row.spent : row.description)[lang],
            active: game.talents.includes(id), ...status(id),
        };
    }
    return {
        active: game.talents.at(-1) ?? null, school: game.talents[0] ?? null,
        specialty: game.talents[1] ?? null, rank: game.talents.length,
        nextXp: game.xp < SPECIALTY_XP ? SPECIALTY_XP : null,
        schools: Object.entries(schools).map(([id, def]) => ({
            ...node(id, def), unlock: def.unlock[lang], unlocked: eligible(game, id),
            specialties: Object.entries(def.specialties).map(([key, row]) => node(key, row)),
        })),
        reset: status(null),
    };
}

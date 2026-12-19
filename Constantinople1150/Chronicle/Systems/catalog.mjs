// Flat, bilingual data for the game, authoring tools and headless simulations.
// A coin, a background and all mechanical values are design choices.
const text = (en, pt) => ({ en, pt });
const named = (en, pt, english, portuguese) => ({
    name: text(en, pt), description: text(english, portuguese),
});

function freeze(value) {
    if (value && typeof value === 'object') {
        for (const child of Object.values(value)) freeze(child);
        Object.freeze(value);
    }
    return value;
}

function table(entries) {
    return Object.fromEntries(Object.entries(entries).map(([id, row]) => [id, { id, ...row }]));
}

const stats = table({
    might: named('Might', 'Força',
        'Carry more, endure more and strike harder.',
        'Carregue mais peso, resista aos golpes e bata com mais força.'),
    agility: named('Agility', 'Agilidade',
        'Run faster, keep your breath and recover it sooner.',
        'Corra mais rápido, preserve o fôlego e recupere-o antes.'),
    insight: named('Insight', 'Percepção',
        'Read a swing earlier and bargain for better equipment prices.',
        'Antecipe os golpes e negocie melhores preços para o equipamento.'),
});

const builds = table({
    runner: {
        ...named('Courier', 'Mensageiro',
            'You know the short way through every courtyard. Keep your distance with a walking staff.',
            'Você conhece os atalhos de cada pátio. Use o bordão para manter distância.'),
        stats: { might: 2, agility: 3, insight: 1 }, weapon: 'staff',
    },
    porter: {
        ...named('Porter', 'Carregador',
            'A day on the quays has taught you how to carry a load. Close in with a short club.',
            'O trabalho no cais ensinou você a aguentar o peso. Aproxime-se com o bastão curto.'),
        stats: { might: 3, agility: 1, insight: 2 }, weapon: 'baton',
    },
    scribe: {
        ...named('Scribe', 'Escriba',
            'Watch a needle, a pen or the tip of a staff. A small movement often gives the game away.',
            'Observe a agulha, a pena ou a ponta de um bordão. Um pequeno gesto costuma dizer tudo.'),
        stats: { might: 1, agility: 2, insight: 3 }, weapon: 'staff',
    },
});

// Range is measured between the actors' centres, in metres. Strike times are
// seconds from input to contact and to the end of the entire motion.
const strike = (damage, cost, contact, duration) => ({ damage, cost, contact, duration });
const item = (kind, weight, price, sell) => ({ kind, weight, price, sell });
const items = table({
    staff: {
        ...named('Walking staff', 'Bordão',
            'A smooth pole with a darkened grip. Catch a step from just beyond arm’s reach.',
            'Uma vara lisa, escurecida na empunhadura. Alcance o adversário a um passo de distância.'),
        ...item('weapon', 1.2, 4, 1), slot: 'weapon', reach: 1.95,
        attack: strike(16, 16, .32, .72), heavy: strike(32, 30, .60, 1.23),
    },
    baton: {
        ...named('Short club', 'Bastão curto',
            'A palm-worn piece of hardwood. Quick enough to strike twice before a slow reply.',
            'Madeira pesada, polida pelo uso. Rápida o bastante para dois golpes antes de uma resposta lenta.'),
        ...item('weapon', .7, 3, 1), slot: 'weapon', reach: 1.47,
        attack: strike(13, 12, .23, .54), heavy: strike(26, 23, .44, .96),
    },
    sword: {
        ...named('Wooden sword', 'Espada de madeira',
            'A blunt practice blade. The weight at the tip lends force to a committed blow.',
            'Lâmina sem fio para treino. O peso na ponta dá força a um golpe decidido.'),
        ...item('weapon', 1.05, 6, 3), slot: 'weapon', reach: 1.74,
        attack: strike(19, 18, .29, .68), heavy: strike(39, 36, .58, 1.28),
    },
    linen: {
        ...named('Linen tunic', 'Túnica de linho',
            'A light layer for the long walk uphill. Softens a glancing blow.',
            'Uma peça leve para subir as ladeiras. Amortece golpes de raspão.'),
        ...item('armor', .55, 2, 1), slot: 'armor', protection: 2,
    },
    quilted: {
        ...named('Padded vest', 'Colete acolchoado',
            'Layers of cloth take the sting out of a hard strike. A heavier load slows your steps.',
            'As camadas de tecido amortecem golpes fortes. O peso extra deixa o passo mais lento.'),
        ...item('armor', 2.8, 5, 2), slot: 'armor', protection: 7,
    },
    sash: {
        ...named('Carrying sash', 'Faixa de carga',
            'Tie the bundle close to your ribs to carry three more kilograms.',
            'Prenda a trouxa junto ao corpo para carregar mais três quilos.'),
        ...item('accessory', .2, 3, 1), slot: 'accessory', capacity: 3,
    },
    wraps: {
        ...named('Hand wraps', 'Faixas para as mãos',
            'A firmer grip reduces the effort of a block by a quarter.',
            'Com a pegada mais firme, defender um golpe exige um quarto a menos de fôlego.'),
        ...item('accessory', .1, 2, 1), slot: 'accessory', guardCost: .75,
    },
    bread: {
        ...named('Mese loaf', 'Pão da Mese',
            'Crack the crust. Restore 32 health and 20 stamina. Gain 12 maximum stamina for the next bout.',
            'Parta a casca. Recupere 32 de vida e 20 de fôlego. Ganhe 12 de fôlego máximo no próximo duelo.'),
        ...item('food', .45, 1, 0), heal: 32, restore: 20, bonusStamina: 12,
    },
    figs: {
        ...named('Dried figs', 'Figos secos',
            'A sweet mouthful. Restore 16 health and 50 stamina. Recover 4 extra stamina each second in the next bout.',
            'Um bocado doce. Recupere 16 de vida e 50 de fôlego. Recupere mais 4 de fôlego por segundo no próximo duelo.'),
        ...item('food', .15, 2, 1), heal: 16, restore: 50, bonusRegen: 4,
    },
    blue_strip: {
        ...named('Blue-edged strip', 'Tira de borda azul',
            'A narrow strip of cloth. The woven edge holds a clue.',
            'Uma tira estreita de tecido. A ourela guarda uma pista.'),
        ...item('quest', 0, 0, 0),
    },
    wax_tablet: {
        ...named('Wax tablet', 'Tabuinha de cera',
            'A thin bed of wax in a wooden frame. Keep it safe.',
            'Uma fina camada de cera emoldurada em madeira. Guarde-a com cuidado.'),
        ...item('quest', 0, 0, 0),
    },
});

// The cadence is deliberate. Readable sequences allow learning across retries
// and reproducible replays. A ward is a short opportunity to break a guard.
const move = (damage, cost, contact, duration, rest) => ({ ...strike(damage, cost, contact, duration), rest });
const encounters = table({
    spar: {
        ...named('First lesson', 'Primeira lição',
            'Watch the raised hand. Hold guard as the staff falls, then answer with a strong strike.',
            'Observe a mão erguida. Defenda quando o bordão descer e responda com um golpe forte.'),
        weapon: 'staff', hp: 68, reach: 1.78, approachSpeed: 1.26, opening: 1.22,
        pattern: ['attack', 'attack', 'heavy'],
        attack: move(14, 9, .90, 1.64, .69), heavy: move(22, 17, 1.20, 2.04, .76),
        reward: { xp: 12, coins: 1 },
    },
    leon: {
        ...named('Leon', 'Leão',
            'He plants his staff after the second strike. Slip past the long swing or break his guard.',
            'Ele firma o bordão depois do segundo golpe. Esquive-se do golpe amplo ou rompa a guarda.'),
        weapon: 'staff', hp: 128, reach: 1.93, approachSpeed: 1.68, opening: .75,
        pattern: ['attack', 'heavy', 'guard', 'attack', 'attack', 'heavy'],
        attack: move(23, 15, .64, 1.13, .31), heavy: move(36, 24, .93, 1.65, .38),
        guard: .84, reward: { xp: 18, coins: 0 },
    },
    master: {
        ...named('The old hand', 'O veterano',
            'A light tap draws a hasty reply. Wait for the follow-up and watch your breath.',
            'Um toque leve provoca uma resposta precipitada. Espere o próximo golpe e poupe o fôlego.'),
        weapon: 'sword', hp: 172, reach: 1.81, approachSpeed: 1.94, opening: .56,
        pattern: ['attack', 'attack', 'guard', 'heavy', 'attack', 'guard', 'attack', 'heavy'],
        attack: move(27, 17, .49, .90, .20), heavy: move(41, 28, .80, 1.39, .25),
        guard: .65, reward: { xp: 35, coins: 3 },
    },
});

const messages = {
    invalid: text('Check the requested action.', 'Verifique a ação escolhida.'),
    unknownItem: text('Unknown item.', 'Item desconhecido.'),
    unavailable: text('You have none to spare.', 'Não há unidades disponíveis.'),
    equipped: text('Change equipment first.', 'Troque o equipamento primeiro.'),
    weapon: text('Equip another weapon first.', 'Equipe outra arma primeiro.'),
    locked: text('Keep this clue with you.', 'Guarde esta pista com você.'),
    coins: text('Not enough coins.', 'Faltam moedas.'),
    capacity: text('Lighten your load first.', 'Diminua o peso da bagagem primeiro.'),
    full: text('No more will fit.', 'Não cabe mais.'),
    claimed: text('Already settled.', 'Assunto resolvido.'),
    notForSale: text('No trade for this item.', 'Este item não pode ser negociado.'),
    fed: text('Save this for later.', 'Guarde para depois.'),
    combat: text('Finish the bout first.', 'Termine o duelo primeiro.'),
    peaceful: text('You can only strike in an agreed bout.', 'Só é possível golpear em um duelo combinado.'),
    stamina: text('Catch your breath.', 'Recupere o fôlego.'),
    busy: text('Finish the movement first.', 'Termine o movimento primeiro.'),
    points: text('Earn another training point.', 'Ganhe mais um ponto de treino.'),
    maxStat: text('Already at the limit.', 'Limite atingido.'),
    noSchool: text('No apprenticeship selected.', 'Nenhum aprendizado selecionado.'),
    schoolLocked: text('Meet the school’s entry requirement first.', 'Cumpra o requisito de entrada primeiro.'),
    learned: text('Already practising this lesson.', 'Você já pratica esta lição.'),
    schoolFirst: text('Join this school first.', 'Entre nesta escola primeiro.'),
    leaveSchool: text('Leave your current apprenticeship first.', 'Encerre o aprendizado atual primeiro.'),
    specialtyXp: text('Reach 50 XP to choose a specialty.', 'Chegue a 50 XP para escolher uma especialidade.'),
    tuning: text('Check the tuning values.', 'Confira os valores de ajuste.'),
    time: text('Invalid simulation interval.', 'Intervalo de simulação inválido.'),
};

export const catalog = freeze({ stats, builds, items, encounters, messages });

const range = (en, pt, value, min, max, step) => ({ name: text(en, pt), value, min, max, step });
export const limits = freeze({
    damage: range('Strike strength', 'Força do golpe', 1, .4, 2, .05),
    enemyDamage: range('Opponent strength', 'Força do adversário', 1, .3, 2, .05),
    enemyHealth: range('Opponent health', 'Vida do adversário', 1, .35, 2, .05),
    enemySpeed: range('Opponent tempo', 'Ritmo do adversário', 1, .5, 1.5, .05),
    staminaCost: range('Stamina costs', 'Custo de fôlego', 1, .4, 1.6, .05),
    staminaRegen: range('Stamina recovery', 'Recuperação de fôlego', 1, .5, 2, .05),
    parryWindow: range('Parry window (s)', 'Tempo de aparo (s)', .16, .06, .35, .01),
    dodgeWindow: range('Evasion window (s)', 'Tempo de esquiva (s)', .31, .12, .41, .01),
    reach: range('Weapon reach', 'Alcance da arma', 1, .8, 1.3, .025),
    enemyReach: range('Opponent reach', 'Alcance do adversário', 1, .8, 1.3, .025),
    walkSpeed: range('Walk (m/s)', 'Caminhada (m/s)', 1.76, 1, 3.2, .01),
    sprintSpeed: range('Run (m/s)', 'Corrida (m/s)', 4.67, 3.2, 7, .01),
});
export const defaults = freeze(Object.fromEntries(Object.entries(limits).map(([k, v]) => [k, v.value])));

export function record(obj) {
    if (!obj || typeof obj !== 'object') return false;
    const proto = Object.getPrototypeOf(obj);
    return proto === Object.prototype || proto === null;
}

export function validateTuning(patch) {
    const value = { ...defaults };
    const errors = [];
    if (!record(patch)) errors.push('tuning');
    else for (const [key, x] of Object.entries(patch)) {
        const spec = limits[key];
        if (!Object.hasOwn(limits, key) || !Number.isFinite(x) || x < spec.min || x > spec.max) {
            errors.push(key);
        } else {
            value[key] = x;
        }
    }
    return { ok: errors.length === 0, errors, value };
}

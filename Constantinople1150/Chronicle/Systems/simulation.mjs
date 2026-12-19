// A reproducible input driver for balance comparisons. The player and opponent
// below use the public game API, including its timing, inventory and fatigue.
import { act, advance, apply, apprenticeship, catalog, createGame, HZ, inspect, quote } from './index.mjs';
import { SPECIALTY_XP } from './apprenticeship.mjs';

export const strategies = Object.freeze({
    counter: { en: 'Timed parry', pt: 'Aparo preciso' },
    quick: { en: 'Parry and tap', pt: 'Aparo e toque' },
    evade: { en: 'Sidestep', pt: 'Esquiva' },
    guard: { en: 'Early guard', pt: 'Guarda antecipada' },
    rush: { en: 'Press attack', pt: 'Ataque contínuo' },
});

export const scenario = Object.freeze({
    build: 'runner', encounter: 'leon', weapon: null, armor: 'linen', accessory: null,
    meal: null, talent: null, laden: false, strategy: 'evade', seed: 1150, reaction: 260, jitter: 270,
});

const paths = new Map();
for (const school of apprenticeship(createGame()).schools) {
    paths.set(school.id, [school.id]);
    for (const child of school.specialties) paths.set(child.id, [school.id, child.id]);
}
export const talentIds = Object.freeze([...paths.keys()]);

function command(s, type, id) {
    const result = act(s, { type, id });
    if (!result.ok) throw new Error(type + ' failed (' + result.reason + ')');
}

// This is a fitting room. Issue the chosen test kit free of charge but apply
// the same carrying limit and mutually exclusive equipment slots as in play.
export function outfit(config = {}, tuning) {
    const loadout = { ...scenario, ...config };
    const s = createGame(loadout.build, tuning);
    if (loadout.talent !== null) {
        // Issue one entry receipt on the disposable character. A specialty
        // gets just enough XP to qualify. The stat point stays unspent.
        const path = paths.get(loadout.talent);
        if (!path) throw new RangeError('Unknown test apprenticeship');
        const key = { road: 'loaf_order', yard: 'loaf_settlement', bench: 'loaf_weaver' }[path[0]];
        apply(s, { key, xp: path.length === 2 ? SPECIALTY_XP : 0 });
        for (const id of path) command(s, 'learn', id);
    }
    for (const slot of ['weapon', 'armor', 'accessory', 'meal']) {
        const id = loadout[slot], before = s.equipment[slot];
        if (id === null && slot === 'weapon') continue;
        if (id === before) continue;
        if (id === null) {
            if (before) command(s, 'unequip', before);
        } else {
            const item = catalog.items[id];
            if (typeof id !== 'string' || !Object.hasOwn(catalog.items, id) ||
                (slot === 'meal' ? item.kind !== 'food' : item.slot !== slot)) {
                throw new RangeError('Invalid test kit slot: ' + slot);
            }
            if (!apply(s, { items: { [id]: 1 } }).ok) throw new RangeError('Overweight test kit');
            command(s, slot === 'meal' ? 'use' : 'equip', id);
        }
        if (before) command(s, 'stash', before);
    }
    if (typeof loadout.laden !== 'boolean') throw new RangeError('Invalid test cargo');
    if (loadout.laden) {
        const { weight, capacity } = inspect(s);
        const count = Math.floor(Math.round((capacity - weight) * 1000) / Math.round(catalog.items.bread.weight * 1000));
        if (!apply(s, { items: { bread: count } }).ok) throw new RangeError('Invalid delivery weight');
    }
    return s;
}

// This run is independent of the 24 bouts. It measures the first uninterrupted
// sprint and time until sprinting can resume, using the actual fatigue ticks.
export function fieldTest(config = {}, tuning) {
    validate({ ...scenario, ...config });
    const s = outfit(config, tuning), view = inspect(s);
    const enemy = catalog.encounters[config.encounter ?? scenario.encounter];
    const moving = { sprinting: true, moving: true };
    let run = 0, wait = 0;
    while (!s.winded && run < 60 * HZ) {
        advance(s, 1 / HZ, moving);
        run++;
    }
    while (s.winded && wait < 60 * HZ) {
        advance(s, 1 / HZ);
        wait++;
    }
    return {
        weight: view.weight, capacity: view.capacity, loaves: s.inventory.bread ?? 0,
        sprint: { duration: run / HZ, distance: run * view.sprintSpeed / HZ, wait: wait / HZ },
        quick: view.weapon.attack.counterDamage, heavy: view.weapon.heavy.counterDamage,
        guard: Math.ceil(enemy.attack.cost * view.guardCost), dodgeRefund: view.dodgeRefund,
        parryMs: Math.round(view.parryWindow * HZ) * (1000 / HZ), regen: view.regen,
        sword: quote(s, 'sword').buy, vest: quote(s, 'quilted').buy,
    };
}

function validate(config) {
    if (Object.keys(config).some(key => !Object.hasOwn(scenario, key))) {
        throw new RangeError('Unknown scenario field');
    }
    if (typeof config.strategy !== 'string' || !Object.hasOwn(strategies, config.strategy) ||
        typeof config.encounter !== 'string' || !Object.hasOwn(catalog.encounters, config.encounter)) {
        throw new RangeError('Unknown opponent or strategy');
    }
    for (const [key, min, max] of [['seed', 1, 999999], ['reaction', 80, 750], ['jitter', 0, 400]]) {
        const x = config[key];
        if (!Number.isInteger(x) || x < min || x > max) throw new RangeError('Invalid ' + key);
    }
}

// 32-bit generator for simulation inputs only. Use the same seeds for A/B.
function randomSequence(seed) {
    let state = seed;
    return () => {
        state = (Math.imul(1664525, state) + 1013904223) >>> 0;
        return state / 4294967296;
    };
}

export function trial(options = {}, tuning, trace = false) {
    const config = { ...scenario, ...options };
    validate(config);
    const s = outfit(config, tuning), random = randomSequence(config.seed);
    const { strategy, reaction, jitter } = config;
    const noise = () => (random() - random()) * jitter;
    const delay = () => Math.max(5, Math.round((reaction + .55 * noise()) / 10));
    const initial = inspect(s);
    const result = {
        seed: config.seed, outcome: 'timeout', duration: 60,
        playerHp: s.hp, maxHp: initial.maxHp, enemyHp: 0, enemyMax: 0, maxStamina: initial.maxStamina,
        attacks: 0, landed: 0, taken: 0, parries: 0, blocks: 0, dodges: 0, breaks: 0,
        quickCounters: 0, heavyCounters: 0, guardBroken: 0, staminaLow: s.stamina, events: [], samples: [],
    };
    command(s, 'duel', config.encounter);
    result.enemyHp = result.enemyMax = s.duel.hp;
    let distance = 2.85;
    let defence = null, response = delay(), opened = false, nextInput = response;
    let inputChanged = false;
    function sample(time) {
        // A movement can begin at a tick already recorded by the simulation.
        // Store the post-input state once, including the immediate stamina cost.
        if (result.samples.at(-1)?.[0] === time) result.samples.pop();
        result.samples.push([time, result.playerHp, result.enemyHp, s.stamina, Math.round(distance * 100) / 100]);
    }
    function record(events, tick) {
        for (const e of events) {
            if (trace) result.events.push({ time: tick / HZ, ...e });
            if (e.type === 'attack' && e.actor === 'enemy' && strategy !== 'rush') {
                // Only the visible tell supplies timing information. The model
                // observes it after a delay and can estimate the apex poorly.
                const first = tick + delay();
                const impact = tick + Math.round(e.contact * HZ);
                const lead = strategy === 'evade' ? .05 + s.tuning.dodgeWindow / 2 : initial.parryWindow / 2;
                const aim = impact + Math.round(noise() / 10 - lead * HZ);
                defence = {
                    at: strategy === 'guard' ? first : Math.max(first, aim),
                    impact, done: false,
                };
                response = impact + Math.round(delay() * .55);
            }
            if (e.type === 'attack' && e.actor === 'player') result.attacks++;
            if (e.type === 'hit') {
                if (e.actor === 'player') {
                    result.landed++;
                    result.enemyHp -= e.damage;
                    if (e.counter) result[e.action === 'heavy' ? 'heavyCounters' : 'quickCounters']++;
                } else {
                    result.taken++;
                    result.playerHp -= e.damage;
                    if (e.guardBreak) result.guardBroken++;
                }
                if (e.guardBreak) result.breaks++;
            }
            if (e.type === 'parry') result.parries++;
            if (e.type === 'block' && e.actor === 'enemy') result.blocks++;
            if (e.type === 'miss' && e.actor === 'enemy' && e.reason === 'evaded') result.dodges++;
            if (e.type === 'duelEnd') {
                result.outcome = e.outcome;
                result.duration = e.duration;
            }
        }
    }
    function input(tick, type, held) {
        const change = act(s, { type, held });
        record(change.events, tick);
        if (change.events.length) inputChanged = true;
        return change.ok;
    }
    function choose(t, view) {
        const { player, enemy, weapon } = view;
        if (defence) {
            if (t >= defence.at && t < defence.impact && !defence.done) {
                if (strategy !== 'evade' || !input(t, 'dodge')) input(t, 'guard', true);
                defence.done = true;
            }
            if (t < defence.impact + 4) return;
            if (s.duel.guarding) input(t, 'guard', false);
            defence = null;
        }
        if (player.action !== 'idle' || distance > weapon.reach || t < nextInput) return;
        if (strategy === 'rush') {
            input(t, 'attack');
            nextInput = t + Math.round(delay() * .5);
            return;
        }
        if (t < response) return;
        const reserve = strategy === 'evade' ? view.dodgeCost : 9;
        const opening = !opened && enemy.action === 'idle' && enemy.cooldown > .3;
        const followUp = (enemy.phase === 'recovery' || enemy.action === 'hit') && s.stamina >= weapon.attack.cost + reserve;
        const canBreak = enemy.action === 'guard' && enemy.duration - enemy.elapsed >= weapon.heavy.contact;
        if (player.counter > 0 || canBreak) {
            if (player.counter > 0 && (strategy === 'quick' || player.counter < weapon.heavy.contact)) input(t, 'attack');
            else if (!input(t, 'heavy') && player.counter > 0) input(t, 'attack');
        } else if (opening || followUp) {
            input(t, 'attack');
        } else return;
        opened = true;
        nextInput = t + delay();
    }

    if (trace) sample(0);
    for (let tick = 0; s.duel && tick < 60 * HZ; tick++) {
        const view = inspect(s);
        inputChanged = false;
        choose(tick, view);
        if (trace && inputChanged) sample(tick / HZ);
        // Both approach along one clear lane. This intentionally isolates
        // timing from pathfinding, collisions, frame rate and camera controls.
        const { player, enemy } = view;
        const gap = Math.min(view.weapon.reach * .86, enemy.desiredDistance);
        const scale = inputChanged ? inspect(s).player.moveScale : player.moveScale;
        const closing = view.speed * scale + enemy.approachSpeed;
        distance = Math.max(gap, distance - closing / HZ);
        const update = advance(s, 1 / HZ, { distance });
        record(update.events, tick + 1);
        result.staminaLow = Math.min(result.staminaLow, s.stamina);
        if (trace && ((tick + 1) % 10 === 0 || update.events.length || !s.duel)) sample((tick + 1) / HZ);
    }
    return result;
}

export function batch(config = {}, tuning, count = 24) {
    if (!Number.isInteger(count) || count < 1 || count > 1000) throw new RangeError('Invalid trial count');
    const options = { ...scenario, ...config };
    validate(options);
    const rows = [];
    for (let i = 0; i < count; i++) {
        // Spacing avoids comparing nearly identical first inputs of nearby seeds.
        const seed = 1 + (options.seed - 1 + i * 7919) % 999999;
        rows.push(trial({ ...options, seed }, tuning, i === 0));
    }
    const times = rows.map(r => Math.round(r.duration * HZ)).sort((a, b) => a - b);
    const median = (times[Math.floor((count - 1) / 2)] + times[Math.floor(count / 2)]) / (2 * HZ);
    const meanHp = rows.reduce((sum, row) => sum + row.playerHp / row.maxHp, 0) / count;
    const means = {};
    for (const key of ['quickCounters', 'heavyCounters', 'parries', 'dodges', 'blocks', 'guardBroken', 'staminaLow']) {
        means[key] = rows.reduce((sum, row) => sum + row[key], 0) / count;
    }
    return {
        count, rows, median, meanHp, means, field: fieldTest(options, tuning),
        wins: rows.filter(r => r.outcome === 'won').length,
        losses: rows.filter(r => r.outcome === 'lost').length,
        timeouts: rows.filter(r => r.outcome === 'timeout').length,
    };
}

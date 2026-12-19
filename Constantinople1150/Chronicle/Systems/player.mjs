import { catalog, defaults, record, validateTuning } from './catalog.mjs';
import { BENCH_RECEIPT, technique, trainingReason } from './apprenticeship.mjs';

const { items, builds, stats } = catalog;
export const STAT_CAP = 6;
export const MAX_LEVEL = 13; // 6 initial ranks, then up to 12 earned ranks.
export const STACK = 99;
export const MAX_TOTAL = 999999;
export const RECEIPTS = 4096;
export const receiptKey = /^[a-zA-Z0-9_][a-zA-Z0-9_.:/-]{0,95}$/;
export const success = (events = []) => ({ ok: true, reason: null, events });
export const fail = reason => ({ ok: false, reason, events: [] });
export const known = (table, id) => typeof id === 'string' && Object.hasOwn(table, id);
export const integer = (x, min, max) => Number.isSafeInteger(x) && x >= min && x <= max;
export const round = x => Math.round(x * 1000) / 1000;

export function threshold(level) {
    return 25 * (level - 1) * (level + 2) / 2;
}

export function levelFor(xp) {
    let level = 1;
    while (level < MAX_LEVEL && threshold(level + 1) <= xp) level++;
    return level;
}

function mass(inventory) {
    let grams = 0;
    for (const [id, count] of Object.entries(inventory)) {
        grams += Math.round(items[id].weight * 1000) * count;
    }
    return grams / 1000;
}

function capacityOf(s, equipment) {
    return round(5 + 1.6 * s.stats.might + (items[equipment.accessory]?.capacity ?? 0));
}

export function attributes(s) {
    const { might, agility, insight } = s.stats;
    const skill = technique(s);
    const weapon = items[s.equipment.weapon];
    const armor = items[s.equipment.armor];
    const accessory = items[s.equipment.accessory];
    const meal = items[s.meal];
    const weight = mass(s.inventory);
    const capacity = capacityOf(s, s.equipment);
    const load = Math.max(0, weight / capacity - .5) * 2 * skill.loadPenalty;
    const speedScale = 1 + .026 * (agility - 2) - .14 * load;
    const damage = (1 + .075 * (might - 2)) * s.tuning.damage;
    const cost = s.tuning.staminaCost * (1 + .12 * load);
    const strike = (def, bonus) => {
        const base = Math.round(def.damage * damage);
        return { ...def, damage: base, cost: Math.ceil(def.cost * cost), counterDamage: Math.round(base * bonus) };
    };
    const mealRegen = meal ? (meal.bonusRegen ?? 0) + skill.fedRegen : skill.hungryRegen;
    const dodgeCost = Math.ceil(22 * cost);
    return {
        maxHp: 80 + 10 * might,
        maxStamina: 80 + 10 * agility + (meal?.bonusStamina ?? 0),
        regen: round((14 + 1.6 * agility + mealRegen) * s.tuning.staminaRegen),
        speed: round(s.tuning.walkSpeed * speedScale),
        sprintSpeed: round(s.tuning.sprintSpeed * speedScale * skill.runSpeed),
        sprintCost: round(12 * cost * skill.runCost),
        sprintDelay: skill.runDelay,
        protection: armor?.protection ?? 0,
        dodgeCost, dodgeRefund: Math.floor(dodgeCost * skill.evasionRefund),
        guardCost: (accessory?.guardCost ?? 1) * cost * skill.guardCost,
        parryWindow: round(s.tuning.parryWindow + .025 * (insight - 1) + skill.parryShift),
        evadeCounter: skill.evadeCounter, parryCounter: skill.parryCounter,
        weight, capacity,
        weapon: {
            ...weapon, reach: round(weapon.reach * s.tuning.reach),
            attack: strike(weapon.attack, skill.quickCounter), heavy: strike(weapon.heavy, skill.heavyCounter),
        },
        nextXp: s.level < MAX_LEVEL ? threshold(s.level + 1) : null,
    };
}

export function createGame(build = 'runner', tuning = defaults) {
    if (!known(builds, build)) throw new RangeError('Unknown background');
    const tuned = validateTuning(tuning);
    if (!tuned.ok) throw new RangeError('Invalid tuning fields: ' + tuned.errors.join(', '));
    const origin = builds[build];
    const s = {
        version: 2, build, stats: { ...origin.stats }, talents: [],
        hp: 0, stamina: 0, coins: 3, xp: 0, level: 1, points: 0,
        inventory: { [origin.weapon]: 1, linen: 1 },
        stash: {}, equipment: { weapon: origin.weapon, armor: 'linen', accessory: null },
        meal: null, claimed: [], duel: null, tuning: tuned.value,
        fraction: 0, fatigue: 0, winded: false,
    };
    const { maxHp, maxStamina } = attributes(s);
    s.hp = maxHp;
    s.stamina = maxStamina;
    return s;
}

export function available(s, id) {
    if (!known(items, id)) return 0;
    return (s.inventory[id] ?? 0) - Number(Object.values(s.equipment).includes(id));
}

function terms(s, id) {
    const { price, sell } = items[id];
    const discount = price >= 3 ? Math.floor((s.stats.insight - 1) / 2) : 0;
    const buy = price ? Math.max(sell + 1, price - discount) : 0;
    const eligible = items[id].slot === 'weapon' || id === 'quilted';
    const rebate = eligible && buy > sell + 1 && s.talents[0] === 'bench' && !s.claimed.includes(BENCH_RECEIPT);
    return { buy, sell, rebate };
}

export function quote(s, id) {
    if (!known(items, id)) return { buy: 0, sell: 0 };
    const { buy, sell, rebate } = terms(s, id);
    return { buy: buy - Number(rebate), sell };
}

function changeCount(bag, id, n) {
    if (n > 0) bag[id] = n;
    else delete bag[id];
}

const fields = ['coins', 'items', 'xp', 'key'];
// A receipt identifies a whole decision. Costs, rewards, experience and the
// receipt commit together after every check, even when one item pays for another.
export function apply(s, delta, { dryRun = false } = {}) {
    if (s.duel) return fail('combat');
    if (!record(delta) || Object.keys(delta).some(k => !fields.includes(k))) return fail('invalid');
    const { coins = 0, xp = 0, items: changes = {}, key } = delta;
    if (!record(changes) || !integer(coins, -MAX_TOTAL, MAX_TOTAL) || !integer(xp, 0, MAX_TOTAL)) {
        return fail('invalid');
    }
    if (key !== undefined) {
        if (typeof key !== 'string' || !receiptKey.test(key)) return fail('invalid');
        if (s.claimed.includes(key)) return fail('claimed');
        if (s.claimed.length === RECEIPTS) return fail('full');
    }
    if (s.coins + coins < 0) return fail('coins');
    if (s.coins + coins > MAX_TOTAL || s.xp + xp > MAX_TOTAL) return fail('full');
    const bag = { ...s.inventory };
    const events = [];
    for (const [id, count] of Object.entries(changes)) {
        if (!known(items, id)) return fail('unknownItem');
        if (!integer(count, -STACK, STACK)) return fail('invalid');
        if (count === 0) continue;
        const total = (bag[id] ?? 0) + count;
        if (total < 0) return fail('unavailable');
        if (count < -available(s, id)) return fail('equipped');
        if (total > STACK) return fail('full');
        changeCount(bag, id, total);
        events.push({ type: 'inventory', id, delta: count, total });
    }
    if (mass(bag) > capacityOf(s, s.equipment)) return fail('capacity');
    const level = levelFor(s.xp + xp);
    if (coins) events.push({ type: 'coins', delta: coins, total: s.coins + coins });
    if (xp) events.push({ type: 'xp', delta: xp, total: s.xp + xp });
    if (level > s.level) events.push({ type: 'levelUp', level, points: level - s.level });
    if (!dryRun) {
        s.inventory = bag;
        s.coins += coins;
        s.xp += xp;
        s.points += level - s.level;
        s.level = level;
        if (key !== undefined) s.claimed.push(key);
    }
    return success(events);
}

function unsignedTransfer(s, a) {
    const { coins = 0, xp = 0, items: changes = {}, key } = a;
    if (!record(changes) || !integer(coins, 0, MAX_TOTAL) || !integer(xp, 0, MAX_TOTAL) ||
        (a.type === 'pay' && xp)) return fail('invalid');
    const sign = a.type === 'pay' ? -1 : 1;
    const entries = Object.entries(changes);
    if (!entries.every(([, n]) => integer(n, 0, STACK))) return fail('invalid');
    return apply(s, { coins: coins * sign, xp, key,
        items: Object.fromEntries(entries.map(([id, n]) => [id, n * sign])) });
}

function train(s, id) {
    if (!known(stats, id)) return fail('invalid');
    if (s.stats[id] >= STAT_CAP) return fail('maxStat');
    if (s.points < 1) return fail('points');
    const before = attributes(s);
    s.stats[id]++;
    s.points--;
    const after = attributes(s);
    s.hp += after.maxHp - before.maxHp;
    s.stamina = round(s.stamina + after.maxStamina - before.maxStamina);
    return success([{ type: 'trained', id, rank: s.stats[id] }]);
}

function gear(s, item, equip) {
    const { id, slot } = item;
    if (!slot) return fail('invalid');
    if (!s.inventory[id]) return fail('unavailable');
    if (!equip && slot === 'weapon') return fail('weapon');
    const previous = s.equipment[slot];
    if ((previous === id) === equip) return fail(equip ? 'equipped' : 'unavailable');
    const next = { ...s.equipment, [slot]: equip ? id : null };
    if (mass(s.inventory) > capacityOf(s, next)) return fail('capacity');
    s.equipment = next;
    return success([{ type: 'equipment', slot, previous, id: next[slot] }]);
}

function meal(s, item) {
    const { id, heal, restore } = item;
    if (item.kind !== 'food') return fail('invalid');
    if (!available(s, id)) return fail('unavailable');
    const { maxHp, maxStamina } = attributes(s);
    if (s.meal === id && s.hp === maxHp && s.stamina === maxStamina) return fail('fed');
    const result = apply(s, { items: { [id]: -1 } });
    if (!result.ok) return result;
    const hp = s.hp, stamina = s.stamina;
    s.meal = id;
    s.hp = Math.min(maxHp, hp + heal);
    s.stamina = round(Math.min(attributes(s).maxStamina, stamina + restore));
    s.winded = false;
    result.events.push({ type: 'meal', id, hp: s.hp - hp, stamina: round(s.stamina - stamina) });
    return result;
}

function transfer(s, id, qty, toStash) {
    const stored = (s.stash[id] ?? 0) + (toStash ? qty : -qty);
    if (stored < 0) return fail('unavailable');
    if (stored > STACK) return fail('full');
    const result = apply(s, { items: { [id]: toStash ? -qty : qty } });
    if (!result.ok) return result;
    changeCount(s.stash, id, stored);
    result.events.push({ type: 'stash', id, delta: toStash ? qty : -qty, total: stored });
    return result;
}

export function manage(s, action) {
    if (s.duel) return fail('combat');
    const { type, id, qty = 1 } = action;
    if (type === 'grant' || type === 'pay') return unsignedTransfer(s, action);
    if (type === 'train') return train(s, id);
    if (type === 'learn' || type === 'unlearn') {
        if (type === 'learn' && typeof id !== 'string') return fail('invalid');
        const reason = trainingReason(s, type === 'learn' ? id : null);
        if (reason) return fail(reason);
        const previous = s.talents;
        s.talents = type === 'learn' ? [...previous, id] : [];
        return success([{ type: 'apprenticeship', previous, talents: [...s.talents] }]);
    }
    if (type === 'rest') {
        const { maxHp, maxStamina } = attributes(s);
        s.hp = maxHp;
        s.stamina = maxStamina;
        s.fatigue = 0;
        s.winded = false;
        return success([{ type: 'rest' }]);
    }
    if (!known(items, id)) return fail('unknownItem');
    const item = items[id];
    if (item.kind === 'quest') return fail('locked');
    if (!integer(qty, 1, STACK)) return fail('invalid');
    if (type === 'stash' || type === 'take') return transfer(s, id, qty, type === 'stash');
    if (type === 'buy' || type === 'sell') {
        const prices = terms(s, id), price = prices[type];
        if (!price) return fail('notForSale');
        const delta = type === 'buy' ? qty : -qty;
        // The rebate applies to one unit in the entire journey. A failed
        // order, a fitting-room preview or a resale cannot consume or renew it.
        const rebate = Number(type === 'buy' && prices.rebate);
        const result = apply(s, { coins: -delta * price + rebate, items: { [id]: delta },
            key: rebate ? BENCH_RECEIPT : undefined });
        if (result.ok) result.events.push({ type, id, qty, price: price - rebate, total: price * qty - rebate });
        return result;
    }
    if (qty !== 1) return fail('invalid');
    if (type === 'equip' || type === 'unequip') return gear(s, item, type === 'equip');
    if (type === 'use') return meal(s, item);
    return fail('invalid');
}

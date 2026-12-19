import { catalog, defaults, record, validateTuning } from './catalog.mjs';
import { validTalents } from './apprenticeship.mjs';
import {
    attributes, integer, known, levelFor, MAX_TOTAL, receiptKey, RECEIPTS, STACK, STAT_CAP,
} from './player.mjs';

// Save files are edited by people, imported in the browser and used for
// deterministic QA. Validate the complete shape before handing control back.
const { items, builds, encounters, stats } = catalog;
const versionOne = [
    'version', 'build', 'stats', 'hp', 'stamina', 'coins', 'xp', 'level', 'points',
    'inventory', 'stash', 'equipment', 'meal', 'claimed', 'duel', 'tuning',
    'fraction', 'fatigue', 'winded',
];
const fields = [...versionOne, 'talents'];

function check(ok, field) {
    if (!ok) throw new RangeError('Invalid Chronicle save field: ' + field);
}

function exact(obj, keys, field) {
    check(record(obj) && Object.keys(obj).length === keys.length &&
        keys.every(k => Object.hasOwn(obj, k)), field);
}

function bag(entries, field) {
    check(record(entries), field);
    for (const [id, count] of Object.entries(entries)) {
        check(known(items, id) && integer(count, 1, STACK), field);
        check(field !== 'stash' || items[id].kind !== 'quest', field);
    }
}

function checkMotion(m, actor) {
    if (m === null) return;
    exact(m, ['kind', 'age', 'duration', 'contact', 'reach', 'damage', 'cost', 'rest'], actor);
    check(integer(m.duration, 1, 500) && integer(m.age, 0, m.duration - 1), actor);
    check(integer(m.contact, 0, m.duration - 1) && integer(m.cost, 0, 100) &&
        integer(m.rest, 0, 180), actor);
    if (m.kind === 'attack' || m.kind === 'heavy') {
        check(m.contact > 0 && integer(m.damage, 1, 200) &&
            Number.isFinite(m.reach) && m.reach > 0 && m.reach < 4, actor);
        check(actor === 'player' ? m.cost === 0 && m.rest === 0 : m.cost > 0 && m.rest > 0, actor);
        return;
    }
    check(m.reach === 0 && m.damage === 0 && m.rest === 0, actor);
    if (m.kind === 'dodge') {
        check(actor === 'player' && m.duration === 54 && integer(m.contact, 17, 46), actor);
    } else {
        check(m.cost === 0 && m.contact === 0 &&
            (m.kind === 'hit' || (actor === 'enemy' && m.kind === 'guard')), actor);
    }
}

function checkDuel(s, a) {
    const d = s.duel;
    if (d === null) return;
    exact(d, [
        'id', 'hp', 'maxHp', 'startHp', 'tick', 'index', 'player', 'enemy', 'cooldown',
        'guarding', 'parryUntil', 'parryReady', 'counterUntil', 'buffer',
    ], 'duel');
    check(known(encounters, d.id), 'duel.id');
    const spec = encounters[d.id];
    check(d.maxHp === Math.round(spec.hp * s.tuning.enemyHealth) && integer(d.hp, 1, d.maxHp), 'duel.hp');
    check(integer(d.startHp, s.hp, a.maxHp) && integer(d.tick, 0, Number.MAX_SAFE_INTEGER - 10000), 'duel.tick');
    check(integer(d.index, 0, spec.pattern.length - 1) && integer(d.cooldown, 0, 250), 'duel.index');
    check(typeof d.guarding === 'boolean' && integer(d.parryUntil, 0, d.tick + 48) &&
        integer(d.parryReady, 0, d.tick + 84) &&
        integer(d.counterUntil, 0, d.tick + Math.round(a.parryCounter * 100)), 'duel.guard');
    checkMotion(d.player, 'player');
    checkMotion(d.enemy, 'enemy');
    check(d.buffer === null || (['attack', 'heavy', 'dodge'].includes(d.buffer) &&
        d.player && d.player.kind !== 'hit' && d.player.duration - d.player.age <= 12), 'duel.buffer');
}

function validate(s) {
    exact(s, fields, 'state');
    check(s.version === 2, 'version');
    check(known(builds, s.build), 'build');
    exact(s.tuning, Object.keys(defaults), 'tuning');
    check(validateTuning(s.tuning).ok, 'tuning');
    check(integer(s.coins, 0, MAX_TOTAL) && integer(s.xp, 0, MAX_TOTAL), 'currency');
    check(s.level === levelFor(s.xp) && integer(s.points, 0, s.level - 1), 'level');
    exact(s.stats, Object.keys(stats), 'stats');
    let ranks = 0;
    for (const [id, value] of Object.entries(s.stats)) {
        const initial = builds[s.build].stats[id];
        check(integer(value, initial, STAT_CAP), 'stats.' + id);
        ranks += value - initial;
    }
    check(s.points + ranks === s.level - 1, 'points');
    bag(s.inventory, 'inventory');
    bag(s.stash, 'stash');
    exact(s.equipment, ['weapon', 'armor', 'accessory'], 'equipment');
    for (const [slot, id] of Object.entries(s.equipment)) {
        if (slot !== 'weapon' && id === null) continue;
        check(known(items, id) && items[id].slot === slot && s.inventory[id] > 0, 'equipment.' + slot);
    }
    check(s.meal === null || (known(items, s.meal) && items[s.meal].kind === 'food'), 'meal');
    check(Array.isArray(s.claimed) && s.claimed.length <= RECEIPTS &&
        new Set(s.claimed).size === s.claimed.length &&
        s.claimed.every(key => typeof key === 'string' && receiptKey.test(key)), 'claimed');
    check(validTalents(s), 'talents');
    const a = attributes(s);
    check(a.weight <= a.capacity, 'capacity');
    check(integer(s.hp, 1, a.maxHp), 'hp');
    check(Number.isFinite(s.stamina) && s.stamina >= 0 && s.stamina <= a.maxStamina, 'stamina');
    check(Number.isFinite(s.fraction) && s.fraction >= 0 && s.fraction < 1, 'fraction');
    check(integer(s.fatigue, 0, 150) && typeof s.winded === 'boolean', 'fatigue');
    checkDuel(s, a);
}

function upgrade(s) {
    if (s?.version !== 1) return s;
    // Verify the historical keys before extending the state. Reuse all other
    // checks below, including active motions, receipts and trained stat totals.
    exact(s, versionOne, 'state.v1');
    return { ...s, version: 2, talents: [] };
}

export function save(s) {
    validate(s);
    return JSON.stringify(s);
}

export function load(json) {
    const text = typeof json === 'string' ? json : save(upgrade(json));
    check(text.length <= 524288, 'size');
    const state = upgrade(JSON.parse(text));
    validate(state);
    return state;
}

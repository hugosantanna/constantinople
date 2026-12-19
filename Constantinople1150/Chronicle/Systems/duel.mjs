import { catalog, record, validateTuning } from './catalog.mjs';
import { technique } from './apprenticeship.mjs';
import { apply, attributes, fail, known, manage, round, success } from './player.mjs';

// Run at 100 Hz. Authoring values and readouts use seconds. A strike has a
// single contact tick; the pose can be resampled at any display frame rate.
export const HZ = 100;
const ticks = t => Math.round(t * HZ);
const seconds = n => n / HZ;
const duelActions = ['attack', 'heavy', 'dodge', 'guard', 'yield'];
const stepScale = { idle: 1, guard: .52, hit: .08, dodge: 1.48, attack: .49, heavy: .23 };
const { encounters } = catalog;

function motion(kind, duration, contact = 0, reach = 0, damage = 0, cost = 0, rest = 0) {
    return { kind, age: 0, duration, contact, reach, damage, cost, rest };
}

function readMotion(move, held, reach) {
    const action = move?.kind ?? (held ? 'guard' : 'idle');
    const phase = move?.contact ? (move.age < move.contact ? 'windup' : 'recovery') : action;
    return {
        action, phase, reach: move?.reach || reach, moveScale: stepScale[action],
        elapsed: move ? seconds(move.age) : 0,
        duration: move ? seconds(move.duration) : 0,
        contact: move ? seconds(move.contact) : 0,
        progress: move ? move.age / move.duration : 0,
        damage: move?.damage ?? 0,
    };
}

function enemyReach(s) {
    return round(encounters[s.duel.id].reach * s.tuning.enemyReach);
}

function canRun(s) {
    return !s.winded && s.stamina > 0 && !s.duel?.player && !s.duel?.guarding;
}

function vulnerableToCounter(d) {
    return d.counterUntil > d.tick;
}

function evading(d) {
    return d.player?.kind === 'dodge' && d.player.age >= 5 && d.player.age < d.player.contact;
}

export function inspect(s) {
    const a = attributes(s), d = s.duel;
    const player = {
        ...readMotion(d?.player, d?.guarding, a.weapon.reach),
        hp: s.hp, maxHp: a.maxHp, stamina: s.stamina, maxStamina: a.maxStamina,
        weapon: s.equipment.weapon, evading: d ? evading(d) : false,
        parrying: !!(d?.guarding && !d.player && d.tick < d.parryUntil),
        counter: d ? Math.max(0, seconds(d.counterUntil - d.tick)) : 0,
        buffered: d?.buffer ?? null,
    };
    // Evasion uses a private window end rather than a weapon contact frame.
    if (player.action === 'dodge') {
        player.phase = 'dodge';
        player.contact = 0;
    }
    let enemy = null;
    if (d) {
        const spec = encounters[d.id], reach = enemyReach(s);
        const idle = !d.enemy;
        enemy = {
            ...readMotion(d.enemy, false, reach),
            id: d.id, hp: d.hp, maxHp: d.maxHp, weapon: spec.weapon,
            desiredDistance: Math.min(1.36, round(reach * .76)),
            approachSpeed: idle ? round(spec.approachSpeed * s.tuning.enemySpeed) : 0,
            retreatSpeed: idle ? round(.57 * s.tuning.enemySpeed) : 0,
            cooldown: seconds(d.cooldown), vulnerable: vulnerableToCounter(d),
        };
    }
    return { ...a, player, enemy, canSprint: canRun(s) };
}

function opponentHp(s, id) {
    return Math.round(encounters[id].hp * s.tuning.enemyHealth);
}

export function retune(s, patch) {
    if (!record(patch)) return fail('tuning');
    const check = validateTuning({ ...s.tuning, ...patch });
    if (!check.ok) return { ...fail('tuning'), errors: check.errors };
    s.tuning = check.value;
    if (s.duel) {
        // Preserve the remaining fraction. Keep the wind-up, contact range
        // and damage of a strike already in flight unchanged.
        const d = s.duel, maximum = opponentHp(s, d.id);
        d.hp = Math.max(1, Math.round(maximum * d.hp / d.maxHp));
        d.maxHp = maximum;
    }
    return success([{ type: 'tuning', fields: Object.keys(patch) }]);
}

function begin(s, id) {
    if (s.duel) return fail('combat');
    if (!known(encounters, id)) return fail('invalid');
    const spec = encounters[id], hp = opponentHp(s, id);
    s.duel = {
        id, hp, maxHp: hp, startHp: s.hp, tick: 0, index: 0,
        player: null, enemy: null, cooldown: ticks(spec.opening / s.tuning.enemySpeed),
        guarding: false, parryUntil: 0, parryReady: 0, counterUntil: 0, buffer: null,
    };
    return success([{ type: 'duelStart', id }]);
}

function finish(s, outcome, events) {
    const { id, tick, startHp } = s.duel;
    s.duel = null;
    s.meal = null;
    const a = attributes(s);
    s.stamina = Math.min(s.stamina, a.maxStamina);
    if (outcome === 'lost') s.hp = Math.min(startHp, Math.ceil(.35 * a.maxHp));
    const key = 'duel:' + id;
    let rewarded = false;
    if (outcome === 'won' && !s.claimed.includes(key)) {
        const result = apply(s, { ...encounters[id].reward, key });
        rewarded = result.ok;
        events.push(...result.events);
    }
    events.push({ type: 'duelEnd', id, outcome, duration: seconds(tick), rewarded });
}

function spend(s, amount, lock) {
    s.stamina = Math.max(0, round(s.stamina - amount));
    s.fatigue = Math.max(s.fatigue, lock);
    if (s.stamina <= 0) s.winded = true;
}

// The hired guard is trying to reach a third person. Use the same stamina,
// kit, timing and recovery rules as the yard, without starting a weapon bout.
export function brace(s, heldFor) {
    if (s.duel || !Number.isFinite(heldFor) || heldFor < 0) return { kind: 'broken', cost: 0 };
    const a = attributes(s);
    const deflect = heldFor <= a.parryWindow + 1e-9;
    const cost = Math.ceil((deflect ? 9 : 34) * a.guardCost);
    if (s.stamina < cost) {
        const left = s.stamina;
        spend(s, left, 64);
        return { kind: 'broken', cost: left };
    }
    spend(s, cost, deflect ? 28 : 64);
    return { kind: deflect ? 'turned' : 'blocked', cost };
}

function attackEvent(move, actor) {
    return {
        type: 'attack', actor, target: actor === 'player' ? 'enemy' : 'player',
        action: move.kind, contact: seconds(move.contact), duration: seconds(move.duration),
        reach: move.reach, damage: move.damage,
    };
}

function startMove(s, kind, a) {
    const d = s.duel, def = a.weapon[kind];
    const dodge = kind === 'dodge', cost = dodge ? a.dodgeCost : def.cost;
    if (s.stamina < cost) return fail('stamina');
    if (d.player) {
        if (d.buffer || d.player.kind === 'hit' || d.player.duration - d.player.age > 12) return fail('busy');
        d.buffer = kind;
        return success([{ type: 'buffer', actor: 'player', action: kind }]);
    }
    d.parryUntil = 0;
    if (dodge) {
        // The sidestep opens after five setup ticks. Record the actual spend
        // so a live tuning change cannot alter a later refund.
        d.player = motion(kind, 54, 5 + ticks(s.tuning.dodgeWindow), 0, 0, cost);
        spend(s, cost, 68);
        return success([{ type: 'dodge', actor: 'player', duration: .54 }]);
    }
    d.player = motion(kind, ticks(def.duration), ticks(def.contact), a.weapon.reach, def.damage);
    spend(s, cost, d.player.duration + 14);
    return success([attackEvent(d.player, 'player')]);
}

function combat(s, action) {
    const d = s.duel;
    if (!d) return fail('peaceful');
    if (action.type === 'yield') {
        const events = [];
        finish(s, 'yielded', events);
        return success(events);
    }
    const a = attributes(s);
    if (action.type !== 'guard') return startMove(s, action.type, a);
    if (typeof action.held !== 'boolean') return fail('invalid');
    if (action.held === d.guarding) return success();
    d.guarding = action.held;
    d.parryUntil = 0;
    if (d.guarding && !d.player && d.tick >= d.parryReady) {
        d.parryUntil = d.tick + ticks(a.parryWindow);
        d.parryReady = d.parryUntil + 36;
    }
    return success([{ type: 'guard', actor: 'player', held: d.guarding }]);
}

export function act(s, action, { dryRun = false } = {}) {
    if (!record(action) || typeof action.type !== 'string') return fail('invalid');
    if (dryRun) return act(structuredClone(s), action);
    if (action.type === 'duel') return begin(s, action.id);
    if (duelActions.includes(action.type)) return combat(s, action);
    return manage(s, action);
}

function recover(s, a, ctx) {
    if (ctx.sprinting && ctx.moving && canRun(s)) {
        spend(s, a.sprintCost / HZ, ticks(a.sprintDelay));
    } else if (s.fatigue > 0) {
        s.fatigue--;
    } else if (s.stamina < a.maxStamina && !s.duel?.player) {
        const rate = a.regen * (s.duel?.guarding ? .27 : 1);
        s.stamina = Math.min(a.maxStamina, round(s.stamina + rate / HZ));
        if (s.stamina >= a.maxStamina * .30) s.winded = false;
    }
}

function decide(s, ctx, events) {
    const d = s.duel, spec = encounters[d.id], reach = enemyReach(s);
    if (d.enemy || d.cooldown || ctx.distance > reach || !ctx.enemyFacing || !ctx.lineOfSight) return;
    const kind = spec.pattern[d.index];
    d.index = (d.index + 1) % spec.pattern.length;
    const tempo = s.tuning.enemySpeed;
    if (kind === 'guard') {
        d.enemy = motion('guard', ticks(spec.guard / tempo));
        events.push({ type: 'guard', actor: 'enemy', held: true, duration: seconds(d.enemy.duration) });
        return;
    }
    const def = spec[kind];
    d.enemy = motion(kind, ticks(def.duration / tempo), ticks(def.contact / tempo), reach,
        Math.round(def.damage * s.tuning.enemyDamage), def.cost, ticks(def.rest / tempo));
    events.push(attackEvent(d.enemy, 'enemy'));
}

function strikeOpponent(s, events) {
    const d = s.duel, swing = d.player;
    const source = { actor: 'player', target: 'enemy', action: swing.kind };
    const ward = d.enemy?.kind === 'guard';
    if (ward && swing.kind === 'attack') {
        events.push({ ...source, type: 'block', damage: 0 });
        return;
    }
    const counter = vulnerableToCounter(d);
    d.counterUntil = 0;
    const skill = technique(s);
    const multiplier = swing.kind === 'heavy' ? skill.heavyCounter : skill.quickCounter;
    const damage = Math.min(d.hp, Math.round(swing.damage * (counter ? multiplier : 1)));
    d.hp -= damage;
    // Ordinary taps cannot keep a committed or recovering opponent in hit stun.
    const reaction = ward || !d.enemy;
    if (reaction) d.enemy = motion('hit', ward ? 59 : 27);
    events.push({ ...source, type: 'hit', damage, counter, guardBreak: ward, reaction });
    if (d.hp === 0) finish(s, 'won', events);
}

function strikePlayer(s, a, ctx, events) {
    const d = s.duel, swing = d.enemy;
    const source = { actor: 'enemy', target: 'player', action: swing.kind };
    if (evading(d)) {
        // Reward evading a real threat, not repeated empty sidesteps. An
        // opponent who swings past is open but keeps their normal recovery.
        const refund = Math.floor(d.player.cost * technique(s).evasionRefund);
        s.stamina = round(Math.min(a.maxStamina, s.stamina + refund));
        d.counterUntil = d.tick + ticks(a.evadeCounter);
        events.push({ ...source, type: 'miss', reason: 'evaded', refund });
        return;
    }
    const protecting = d.guarding && !d.player && ctx.facing;
    const blockCost = Math.ceil(swing.cost * a.guardCost);
    const parryCost = Math.ceil(blockCost / 4);
    if (protecting && d.tick <= d.parryUntil && s.stamina >= parryCost) {
        spend(s, parryCost, 22);
        d.enemy = motion('hit', 85);
        d.counterUntil = d.tick + ticks(a.parryCounter);
        d.parryUntil = 0;
        events.push({ ...source, type: 'parry', damage: 0, cost: parryCost });
        return;
    }
    if (protecting && s.stamina >= blockCost) {
        spend(s, blockCost, 45);
        events.push({ ...source, type: 'block', damage: 0, cost: blockCost });
        return;
    }
    if (protecting) spend(s, s.stamina, 64);
    const damage = Math.min(s.hp, Math.max(1, swing.damage - a.protection));
    s.hp -= damage;
    d.buffer = null;
    d.player = motion('hit', protecting ? 51 : 27);
    d.parryUntil = 0;
    events.push({ ...source, type: 'hit', damage, guardBreak: protecting, reaction: true });
    if (s.hp === 0) finish(s, 'lost', events);
}

function contact(s, actor, a, ctx, events) {
    const move = s.duel[actor];
    if (!move || move.kind === 'dodge' || !move.contact || move.age !== move.contact) return;
    const facing = actor === 'player' ? ctx.facing : ctx.enemyFacing;
    if (!ctx.lineOfSight || !facing || ctx.distance > move.reach) {
        const reason = !ctx.lineOfSight ? 'obstructed' : !facing ? 'facing' : 'distance';
        events.push({
            type: 'miss', actor, target: actor === 'player' ? 'enemy' : 'player',
            action: move.kind, reason,
        });
    } else if (actor === 'player') strikeOpponent(s, events);
    else strikePlayer(s, a, ctx, events);
}

function step(s, a, ctx, events) {
    recover(s, a, ctx);
    const d = s.duel;
    if (!d) return;
    d.tick++;
    if (d.cooldown) d.cooldown--;
    if (d.player) d.player.age++;
    if (d.enemy) d.enemy.age++;
    // A simultaneous clean final contact favours the player. If a blow does
    // not end the exchange the opponent can still answer on the same tick.
    contact(s, 'player', a, ctx, events);
    if (!s.duel) return;
    contact(s, 'enemy', a, ctx, events);
    if (!s.duel) return;
    if (d.player && d.player.age >= d.player.duration) {
        d.player = null;
        if (d.buffer) {
            const queued = d.buffer;
            d.buffer = null;
            const result = startMove(s, queued, a);
            events.push(...result.events);
        }
    }
    if (d.enemy && d.enemy.age >= d.enemy.duration) {
        d.cooldown = Math.max(d.cooldown, d.enemy.rest);
        d.enemy = null;
    }
    decide(s, ctx, events);
}

export function advance(s, dtSeconds, context = {}) {
    if (!Number.isFinite(dtSeconds) || dtSeconds < 0 || dtSeconds > 60) return fail('time');
    if (!record(context)) return fail('invalid');
    const {
        distance = 1.35, facing = true, enemyFacing = true, lineOfSight = true,
        sprinting = false, moving = sprinting,
    } = context;
    if (!Number.isFinite(distance) || distance < 0 ||
        ![facing, enemyFacing, lineOfSight, sprinting, moving].every(v => typeof v === 'boolean')) {
        return fail('invalid');
    }
    const ctx = { distance, facing, enemyFacing, lineOfSight, sprinting, moving };
    const total = s.fraction + dtSeconds * HZ;
    const steps = Math.floor(total + 1e-9);
    s.fraction = total - steps < 1e-9 ? 0 : total - steps;
    const events = [];
    let a = attributes(s);
    for (let i = 0; i < steps; i++) {
        const active = s.duel;
        step(s, a, ctx, events);
        if (active && !s.duel) a = attributes(s);
    }
    return success(events);
}

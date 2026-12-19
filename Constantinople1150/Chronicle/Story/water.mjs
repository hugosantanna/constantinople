import { waterTitle, targets, labels, objectives, evidence, lines, choices, settlements, error } from './water-lines.mjs';
import { waterCue } from './water-motion.mjs';

export { waterTitle, waterSites } from './water-lines.mjs';
export { waterCue, waterBeat } from './water-motion.mjs';

const purchase = Object.freeze({ coins: -1, key: 'district.water.cup' });
const empty = Object.freeze({ phase: 'offer', clue: null, hand: null, choice: null });
const fail = reason => ({ ok: false, water: true, reason, dialogue: null, events: [], effects: [] });
const proof = s => s.hand === 'left' || s.hand === 'both';
const dry = s => s.hand === 'right' || s.hand === 'both';
const fields = ['v', 'letter', 'receipt', ...Object.keys(empty)];
const letters = ['wake', 'supper', 'mornings', 'seven', 'threshold', 'chorus', 'third'];

function valid(saved, knock) {
    if (!saved || typeof saved !== 'object' || Array.isArray(saved) ||
        Object.keys(saved).length !== fields.length || !fields.every(f => Object.hasOwn(saved, f)) ||
        saved.v !== 1 || !letters.includes(saved.letter) || saved.letter !== knock?.outcome?.id ||
        typeof saved.receipt !== 'string' || saved.receipt !== knock.receipt) return false;
    const { phase, clue, hand, choice } = saved;
    if (phase === 'arch' || phase === 'clue') return clue === null && hand === null && choice === null;
    if (!['tap', 'look'].includes(clue) || ![null, 'left', 'right', 'both'].includes(hand)) return false;
    switch (phase) {
        case 'lift': return !proof(saved) && choice === null;
        case 'terms': return choice === null;
        case 'carry': return choice === 'carry';
        case 'delivery': case 'done':
            return ['return', 'buy', 'carry'].includes(choice) || (choice === 'repair' && proof(saved));
        default: return false;
    }
}

function notes(s) {
    const clues = [], log = [];
    if (s.phase !== 'offer') log.push(evidence.arch);
    if (s.clue || s.phase === 'clue') clues.push(evidence.clue);
    if (s.clue) clues.push(evidence[s.clue]);
    if (dry(s)) clues.push(evidence.dry);
    if (proof(s)) clues.push(evidence.proof);
    if (s.choice) {
        log.push(evidence.covered);
        if (s.phase !== 'done') {
            log.push(settlements[s.choice].task);
            if (s.choice === 'carry' && s.phase === 'delivery') log.push(evidence.held);
        } else log.push(settlements[s.choice].text);
    }
    return { clues, log };
}

function answers(s) {
    switch (s.phase) {
        case 'offer': return ['ask', 'wait'];
        case 'arch': return ['follow'];
        case 'clue': return ['tap', 'look'];
        case 'lift': return ['left', 'right', 'leave'];
        case 'terms': return [proof(s) ? 'repair' : 'test', 'return', 'buy', 'carry'];
        case 'carry': return ['fill'];
        case 'delivery': return [s.choice === 'carry' ? 'give' : 'account'];
        default: return [];
    }
}

function question(s, prior) {
    if (s.phase === 'terms' && proof(s)) {
        if (prior === 'name') return lines.named;
        if (prior === 'pail') return lines.pail;
        return lines.proven;
    }
    if (s.phase === 'delivery' && s.choice === 'carry') return lines.carryBack;
    return lines[s.phase];
}

function change(s, id) {
    switch (id) {
        case 'wait': return s;
        case 'ask': return { ...s, phase: 'arch' };
        case 'follow': return { ...s, phase: 'clue' };
        case 'tap': case 'look': return { ...s, phase: 'lift', clue: id };
        case 'left': return { ...s, phase: 'terms', hand: dry(s) ? 'both' : 'left' };
        case 'right': return { ...s, hand: 'right' };
        case 'leave': return { ...s, phase: 'terms' };
        case 'test': return { ...s, phase: 'lift' };
        case 'repair': case 'return': case 'buy': return { ...s, choice: id, phase: 'delivery' };
        case 'carry': return { ...s, choice: id, phase: 'carry' };
        case 'fill': return { ...s, phase: 'delivery' };
        case 'give': case 'account': return { ...s, phase: 'done' };
    }
}

function reply(s, id) {
    switch (id) {
        case 'left': return lines.wet;
        case 'right': return lines.dry;
        case 'give': case 'account': return settlements[s.choice].close;
        case 'repair': case 'return': case 'buy': case 'carry': return settlements[id].line;
        default: return lines[id];
    }
}

function action(id) {
    switch (id) {
        case 'tap': case 'look': return waterCue(id);
        case 'left': case 'right': return waterCue('lift', id);
        case 'fill': return waterCue('pour');
        default: return null;
    }
}

function facts(s) {
    return { weak: 'right', proof: proof(s), hand: s.hand, clue: s.clue, choice: s.choice };
}

// Keep every fee and item in the host ledger. An unpaid, malformed optional
// record can start over. An inconsistent coin receipt must never be replayed.
export class Water {
    constructor({ knock, saved = null, can, apply } = {}) {
        this.knock = knock;
        this.can = can;
        this.apply = apply;
        this.serial = 0;
        this.state = empty;
        this.damaged = saved != null && !valid(saved, knock);
        if (saved && !this.damaged) {
            const { phase, clue, hand, choice } = saved;
            this.state = Object.freeze({ phase, clue, hand, choice });
        }
        const paid = knock?.game?.claimed?.filter(key => key.startsWith('district.water.')) ?? [];
        if (paid.length !== Number(this.state.choice === 'buy') || paid.some(key => key !== purchase.key))
            throw new RangeError('Incompatible water chapter or payment');
    }

    get ready() { return !!(this.knock?.complete && this.knock.outcome); }
    get phase() { return this.state.phase; }
    get complete() { return this.phase === 'done'; }
    get target() { return this.ready ? targets[this.phase] : null; }
    get outcome() {
        if (!this.complete) return null;
        const { choice: id } = this.state;
        const { title, text } = settlements[id];
        return { id, title, text, cost: id === 'buy' ? 1 : 0, ...facts(this.state) };
    }

    serialize() {
        if (this.phase === 'offer') return null;
        return { v: 1, letter: this.knock.outcome.id, receipt: this.knock.receipt, ...this.state };
    }

    describe() {
        if (!this.ready) return null;
        const s = this.state, outcome = this.outcome;
        const carrying = s.phase === 'delivery' && s.choice === 'carry';
        return {
            title: waterTitle, phase: s.phase, target: targets[s.phase],
            objective: outcome?.text ?? objectives[carrying ? 'withCup' : s.phase],
            action: labels[s.phase] ?? null, ...notes(s), ...facts(s),
            done: !!outcome, complete: !!outcome, outcome, ending: outcome?.id ?? null
        };
    }

    talk(site) {
        if (!site || this.target !== site || this.knock.game?.duel) return null;
        const s = this.state, phase = s.phase;
        const actor = site === 'well' || site === 'leon';
        return {
            node: ['water', phase, site, this.serial].join('.'), speaker: site, phase,
            gesture: actor ? 'talk' : 'inspect', prop: null,
            cue: phase === 'arch' ? waterCue('arch') : null,
            ...facts(s), text: question(s, this.knock.outcome.prior),
            choices: answers(s).map(id => {
                const choice = { id, text: choices[id] };
                if (id !== 'buy') return choice;
                const disabled = typeof this.apply !== 'function' || this.can?.(purchase)?.ok !== true;
                return { ...choice, delta: purchase, disabled, reason: disabled ? error.fee : null };
            })
        };
    }

    choose(node, id) {
        const site = this.target, line = this.talk(site);
        if (!line || line.node !== node) return fail(error.stale);
        const picked = line.choices.find(c => c.id === id);
        if (!picked) return fail(id === 'repair' ? error.proof : error.stale);
        if (picked.disabled) return fail(picked.reason);
        let events = [];
        if (id === 'buy') {
            const cost = this.apply(purchase);
            if (!cost?.ok) return fail(error.fee);
            events = cost.events ?? [];
        }
        const s = this.state = Object.freeze(change(this.state, id));
        this.serial++;
        if (id !== 'wait') this.damaged = false;
        const cue = action(id);
        const dialogue = id === 'right' ? { ...this.talk(site), text: lines.dry, cue } : {
            node: ['water', 'close', site, id, this.serial].join('.'),
            speaker: site, phase: line.phase, gesture: line.gesture, prop: null, ...facts(s),
            text: reply(s, id), choices: [], cue
        };
        return {
            ok: true, water: true, dialogue, next: this.target, cue, events, outcome: this.outcome,
            effects: id === 'wait' ? [] : [{ type: 'journal', id: 'water.' + s.phase }]
        };
    }
}

import { apply } from '../Systems/index.mjs';
import { chapter, favors, speech, replies, settlements } from './table-data.mjs';

const prefix = 'district.table.';
const stations = {
    offer: 'changer', witness: 'changer', held: 'leon', truce: 'leon', bargain: 'leon',
    swap: 'changer', reckoning: 'changer', caught: 'maria', promise: 'maria'
};
const fresh = () => ({
    phase: 'offer', stand: null, chase: null, screen: null, progress: 0, decision: null
});
const fail = reason => ({ ok: false, reason, dialogue: null, events: [] });
const angle = Math.cos(100 * Math.PI / 180);
export const privacy = { distance: 3, seconds: .85 };

function price(s, favor, id) {
    const coins = settlements[id].coins;
    const xp = s.chase === 'caught' ? 34 : s.stand === 'held' ? 32 : 30;
    const key = prefix + [favor, s.stand, s.chase, s.screen, id].map(part => part ?? '-').join('.');
    return { key, coins, xp };
}

function offers(s, link) {
    switch (s.phase) {
        case 'truce': case 'bargain':
            return link.ally ? [link.ally, 'escort'] : ['escort'];
        case 'reckoning': return s.chase === 'caught' ? ['cords', 'name'] : ['cords', 'hired'];
        default: return [];
    }
}

function legal(s, link) {
    const { phase, stand, chase, screen, progress, decision } = s;
    if (![null, 'held', 'broken', 'withdraw'].includes(stand) ||
        ![null, 'caught', 'lost', 'withdraw'].includes(chase) || (chase && stand !== 'held') ||
        ![null, 'turned', 'cloak'].includes(screen) || (screen && chase === 'caught') ||
        !Number.isFinite(progress) || progress < 0 || progress >= 1 || (progress && phase !== 'swap') ||
        (screen && !['reckoning', 'done'].includes(phase)) || (phase !== 'done' && decision !== null)) return false;
    switch (phase) {
        case 'offer': case 'witness': case 'rush': return stand === null;
        case 'held': case 'chase': return stand === 'held' && chase === null;
        case 'caught': case 'promise': return chase === 'caught';
        case 'truce': case 'bargain': case 'swap': return chase !== 'caught';
        case 'reckoning': return !!screen || chase === 'caught';
        case 'done': {
            const from = screen || chase === 'caught' ? 'reckoning' : 'truce';
            return offers({ phase: from, chase }, link).includes(decision);
        }
        default: return false;
    }
}

// The physical challenge belongs to the host. A save on a live attempt
// returns to its preceding decision. Conversation and the anonymous exchange
// can resume exactly. No coordinates, actor indices or display strings persist.
export class Table {
    constructor({ basket, sites = {}, saved = null }) {
        this.basket = basket;
        this.game = basket.game;
        this.sites = sites;
        this.state = fresh();
        this.interrupted = null;
        this.serial = 0;
        const claims = this.game.claimed.filter(k => k.startsWith(prefix));
        const invalid = () => { throw new RangeError('Incompatible table chapter or payment'); };
        if (saved == null) {
            if (claims.length) invalid();
            return;
        }
        if (!this.link || saved.version !== 1 || saved.bargain !== this.favor ||
            saved.receipt !== this.receipt || !saved.state) invalid();
        const s = Object.fromEntries(Object.keys(this.state).map(k => [k, saved.state[k]]));
        if (!legal(s, this.link)) invalid();
        if (s.phase === 'done') {
            const paid = price(s, this.favor, s.decision);
            if (claims.length !== 1 || claims[0] !== paid.key || this.game.xp < paid.xp) invalid();
        } else if (claims.length) invalid();
        if (s.phase === 'rush' || s.phase === 'chase') {
            this.interrupted = s.phase;
            s.phase = this.interrupted === 'rush' ? 'offer' : 'held';
        }
        this.state = s;
    }

    get favor() { return this.basket.outcome?.id; }
    get link() { return Object.hasOwn(favors, this.favor) ? favors[this.favor] : null; }
    get receipt() { return this.game.claimed.find(key => key.startsWith('district.basket.')); }
    get active() { return ['rush', 'chase'].includes(this.state.phase); }
    get blind() { return this.state.phase === 'swap'; }
    get complete() { return this.state.phase === 'done'; }
    get target() { return this.link ? stations[this.state.phase] ?? null : null; }

    get challenge() {
        if (!this.active) return null;
        return { kind: this.state.phase, favor: this.favor,
            warning: this.link.warning ?? 0, lead: this.link.lead ?? 0 };
    }

    get outcome() {
        if (!this.complete) return null;
        const { decision: id, stand, chase, screen } = this.state;
        const { work, messenger, result: text } = settlements[id];
        const { xp, coins } = price(this.state, this.favor, id);
        return { id, work, messenger, stand, chase, screen, favor: this.favor, xp, coins, text };
    }

    echo(id) {
        if (!this.complete || !['changer', 'leon'].includes(id)) return null;
        return settlements[this.state.decision][id];
    }

    serialize() {
        if (this.state.phase === 'offer') return null;
        return { version: 1, bargain: this.favor, receipt: this.receipt, state: { ...this.state } };
    }

    describe() {
        if (!this.link) return null;
        const s = this.state;
        const phase = s.phase === 'promise' ? 'caught' : s.phase;
        let clue = phase === 'offer' ? null : chapter.other;
        if (s.chase === 'caught' || ['truce', 'bargain', 'swap'].includes(phase)) clue = chapter.mixed;
        if (s.screen) clue = chapter.returned;
        if (this.complete) clue = chapter.settled;
        return {
            chapter: 'table', title: chapter.title, section: chapter.section, phase: s.phase,
            targets: this.target ? [this.target] : [], complete: this.complete, outcome: this.outcome,
            objective: this.outcome?.text ?? chapter[phase], evidence: clue,
            noticed: this.complete ? null : this.interrupted ? chapter.interrupted : this.link.sign
        };
    }

    observe(player, view) {
        if (!this.blind) return null;
        const station = this.sites.leon?.home ?? this.sites.leon;
        const x = station?.x - player?.x, y = station?.y - player?.y;
        const gap = Math.hypot(x, y);
        const a = view?.a ?? player?.a;
        const close = !Number.isFinite(gap) || gap < privacy.distance;
        const hidden = !close && Number.isFinite(a) && (Math.cos(a) * x + Math.sin(a) * y) / gap <= angle;
        const text = close ? chapter.near : hidden ? chapter.quiet : chapter.watched;
        return { text, hidden, progress: this.state.progress };
    }

    advance(dt, player, view) {
        if (!this.blind || this.game.duel || !Number.isFinite(dt) || dt <= 0) return null;
        const s = this.state;
        s.progress = this.observe(player, view).hidden ? s.progress + Math.min(.25, dt) / privacy.seconds : 0;
        if (s.progress < 1 - 1e-9) return null;
        this.#cover('turned');
        this.serial++;
        return { type: 'table', result: 'returned', text: chapter.returned, next: this.describe() };
    }

    #cover(how) {
        this.state.progress = 0;
        this.state.screen = how;
        this.state.phase = 'reckoning';
    }

    resolve(outcome) {
        if (this.game.duel) return fail(chapter.busy);
        const s = this.state;
        if (s.phase === 'rush' && ['held', 'broken', 'withdraw'].includes(outcome)) {
            s.stand = outcome;
            s.phase = outcome === 'held' ? 'held' : 'truce';
        } else if (s.phase === 'chase' && ['caught', 'lost', 'withdraw'].includes(outcome)) {
            s.chase = outcome;
            s.phase = outcome === 'caught' ? 'caught' : 'truce';
        } else return fail(chapter.stale);
        this.serial++;
        return this.#result(null);
    }

    #result(dialogue, events = []) {
        return { ok: true, next: this.target, challenge: this.challenge, dialogue, events,
            outcome: this.outcome, effects: [{ type: 'journal', id: 'table.' + this.state.phase }] };
    }

    talk(speaker) {
        if (!speaker || !this.link || this.game.duel || this.target !== speaker) return null;
        const s = this.state;
        const line = (text, ids, gesture = 'talk', prop = null) => ({
            node: ['table', s.phase, speaker, this.serial].join('.'), speaker, text, gesture, prop,
            choices: ids.map(id => {
                if (!Object.hasOwn(settlements, id)) return { id, text: replies[id] };
                const delta = price(s, this.favor, id);
                const disabled = !apply(this.game, delta, { dryRun: true }).ok;
                const reason = delta.coins < 0 && this.game.coins < 1 ? chapter.short : chapter.full;
                return { id, text: settlements[id].text, delta, disabled, reason: disabled ? reason : null };
            })
        });
        switch (s.phase) {
            case 'offer':
                return line(this.interrupted ? speech.rushAgain : speech.offer, ['step', 'hands', 'witness'], 'point');
            case 'witness': return line(this.link.voice, ['step', 'hands'], 'show_purse', 'purse_light');
            case 'held':
                return line(this.interrupted ? speech.chaseAgain : speech.held, ['chase', 'stay'], 'point');
            case 'caught': return line(speech.caught, ['listen', 'return'], 'show_purse', 'purse_heavy');
            case 'promise': return line(speech.promise, ['return'], 'return_purse', 'purse_heavy');
            case 'truce': {
                const words = s.chase === 'lost' ? speech.lost : s.stand === 'broken' ? speech.broken : speech.truce;
                return line(words, ['offer', ...offers(s, this.link)], 'inspect');
            }
            case 'bargain': return line(speech.bargain, ['turn', ...offers(s, this.link)], 'interact');
            case 'swap': return line(speech.screen, ['cloak'], 'point');
            case 'reckoning': {
                const found = s.chase === 'caught';
                return line(found ? speech.identified : speech.returned, offers(s, this.link), 'rub_coin', 'coin');
            }
        }
    }

    choose(node, id) {
        if (this.game.duel) return fail(chapter.busy);
        const speaker = typeof node === 'string' ? node.split('.')[2] : null;
        const line = this.talk(speaker);
        const picked = line?.choices.find(c => c.id === id);
        if (!picked || node !== line.node || this.game.claimed.some(key => key.startsWith(prefix)))
            return fail(chapter.stale);
        if (picked.disabled) return fail(picked.reason);
        const s = this.state;
        let events = [];
        if (picked.delta) {
            const paid = apply(this.game, picked.delta);
            if (!paid.ok) return fail(chapter.full);
            events = paid.events;
            s.decision = id;
            s.phase = 'done';
        } else {
            switch (id) {
                case 'witness': s.phase = 'witness'; break;
                case 'step': s.phase = 'rush'; break;
                case 'hands': case 'stay': s.phase = 'truce'; break;
                case 'chase': s.phase = 'chase'; break;
                case 'listen': s.phase = 'promise'; break;
                case 'return': s.phase = 'reckoning'; break;
                case 'offer': s.phase = 'bargain'; break;
                case 'turn': s.phase = 'swap'; break;
                case 'cloak': this.#cover('cloak'); break;
            }
        }
        this.interrupted = null;
        this.serial++;
        const done = this.complete && { node: 'table.done.' + speaker, speaker,
            text: settlements[s.decision].close, choices: [], gesture: 'talk' };
        return this.#result(done || this.talk(speaker), events);
    }
}

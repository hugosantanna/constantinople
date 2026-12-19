import { apply } from '../Systems/index.mjs';
import { makeDispatch } from './knock-route.mjs';
import { copy, script, record, signs, speakAgain } from './knock-data.mjs';

export { makeDispatch };

const prefix = 'district.knock.';
const arrivals = ['clean', 'crowd', 'guard'];
const routes = ['milion', 'well'];
const rings = 6; // Six changing neighbourhood cases after the three paid letters.
const posts = ['oven', 'basket', 'call', 'shut', 'relief', 'seal', 'rest', 'mast', 'round'];
const partners = {
    cords: 'maria', hired: 'petros', name: null, escort: 'petros',
    knots: 'leon', oven: 'maria', pail: 'maria'
};
const fail = reason => ({ ok: false, reason, dialogue: null, events: [] });
const invalid = () => { throw new RangeError('Incompatible courier chapter or payment'); };
const fresh = (phase = 'offer', to = null, plan = null, result = null) => ({ phase, to, plan, result });
const exact = (row, keys) => row && typeof row === 'object' && !Array.isArray(row) &&
    Object.keys(row).length === keys.length && keys.every(key => Object.hasOwn(row, key));

// A relay can leave a spoken word on the other side. A public reading gets
// news through, but can't establish who saw the cloth in private.
function witnesses(history) {
    const reached = id => history.some(r => r.to === id || r.plan === 'relay');
    const kin = reached('milion'), workers = reached('well');
    const thread = history.some(r => r.result !== 'public' && r.decision === 'keep');
    return { kin, workers, thread, together: kin && workers && thread };
}

function possible(route, link) {
    return routes.includes(route.to) &&
        (['plain', 'decoy'].includes(route.plan) || (route.plan === 'relay' && !!link.helper));
}

function delivered(route, link, repeat) {
    return (possible(route, link) && arrivals.includes(route.result)) ||
        (!repeat && route.to === 'irene' && route.plan === 'public' && route.result === 'public');
}

function options(route, history) {
    return history.length === 2 && route.result !== 'public' && witnesses(history).together ?
        ['keep', 'share', 'knock'] : ['keep', 'share'];
}

function completed(row, link, history) {
    return exact(row, ['to', 'plan', 'result', 'decision']) && delivered(row, link, history.length === 3) &&
        options(row, history).includes(row.decision);
}

function legal(state, link, repeat) {
    if (!exact(state, ['phase', 'to', 'plan', 'result'])) return false;
    const { phase, to, plan, result } = state;
    switch (phase) {
        case 'read': case 'last': case 'done': case 'offer':
            if ((phase === 'done' && !repeat) || (repeat && ['read', 'last'].includes(phase))) return false;
            return to === null && plan === null && result === null;
        case 'plan': return routes.includes(to) && plan === null && result === null;
        case 'courier': return possible(state, link) && result === null;
        case 'retry': return possible(state, link) && ['lost', 'withdraw'].includes(result);
        case 'reply': return delivered(state, link, repeat);
        default: return false;
    }
}

function price(link, round, row) {
    const { to, plan, result, decision } = row;
    const key = prefix + [link.id, link.quay, round, to, plan, result, decision].join('.');
    const coins = plan === 'public' ? 0 : round === 3 ? 2 : 1;
    const xp = (round === 3 ? 22 : 16) + (result === 'clean' ? 2 : 0);
    return { key, coins, xp };
}

function resolveLink(table) {
    const id = table.outcome?.id, quay = table.basket.quay.outcome?.id;
    if (!Object.hasOwn(partners, id) || !posts.includes(quay)) return null;
    // If Maria lost the round she cannot be asked to carry another message.
    // Only the porter the player left free at the quay can stand in for her.
    const helper = partners[id] ?? (quay === 'rest' ? 'leon' : null);
    const seed = 1150 + 17 * Object.keys(partners).indexOf(id) + 7 * posts.indexOf(quay);
    return { id, quay, helper, seed, sign: signs[id] };
}

// All author-facing data is regenerated from bounded choices. An optional
// round rotates six cases and keeps one recent reply without a new receipt.
export class Knock {
    constructor({ table, sites = {}, saved = null }) {
        this.table = table;
        this.game = table.game;
        this.sites = sites;
        this.state = fresh();
        this.interrupted = null;
        this.serial = 0;
        this.letters = [];
        this.post = null;
        if (saved == null) {
            if (this.#claims().length) invalid();
            return;
        }
        const link = this.link;
        if (!link || !exact(saved, ['version', 'receipt', 'quay', 'state', 'letters', 'post']) ||
            saved.version !== 1 || saved.receipt !== this.receipt || saved.quay !== link.quay ||
            !Array.isArray(saved.letters) || saved.letters.length > 3) invalid();
        for (const row of saved.letters) {
            if (!completed(row, link, this.letters)) invalid();
            this.letters.push({ ...row });
        }
        if (!this.#paid()) invalid();
        if (saved.post !== null) {
            if (!this.repeat || !exact(saved.post, ['index', 'row']) ||
                !Number.isInteger(saved.post.index) || saved.post.index < 0 || saved.post.index >= rings ||
                !completed(saved.post.row, link, this.letters)) invalid();
            this.post = { index: saved.post.index, row: { ...saved.post.row } };
        }
        if (!legal(saved.state, link, this.repeat) || (saved.state.phase === 'last' && !this.letters.length)) invalid();
        this.state = { ...saved.state };
        if (this.active) {
            if (this.game.duel) invalid();
            this.interrupted = 'courier';
            this.state = fresh('plan', this.state.to);
        }
    }

    get link() { return resolveLink(this.table); }
    get receipt() { return this.game.claimed.find(k => k.startsWith('district.table.')); }
    get active() { return this.state.phase === 'courier'; }
    get repeat() { return this.letters.length === 3; }
    get complete() { return this.state.phase === 'done'; }
    get round() {
        if (!this.repeat) return this.letters.length + 1;
        const last = this.post ? 4 + this.post.index : 3;
        return this.complete ? last : 4 + (last - 3) % rings;
    }
    get target() {
        if (this.complete || this.active || !this.link) return null;
        return this.state.phase === 'reply' ? this.state.to : 'irene';
    }
    get challenge() {
        if (!this.active) return null;
        const { seed, helper } = this.link;
        return makeDispatch(seed, this.state.to, this.state.plan, helper, this.round);
    }

    #claims() { return this.game.claimed.filter(k => k.startsWith(prefix)); }
    #paid() {
        const found = this.#claims(), link = this.link;
        if (!link || found.length !== this.letters.length) return false;
        let xp = 0;
        for (const [i, row] of this.letters.entries()) {
            const receipt = price(link, i + 1, row);
            if (receipt.key !== found[i]) return false;
            xp += receipt.xp;
        }
        return this.game.xp >= xp;
    }

    get history() {
        const link = this.link;
        const rows = this.letters.map((row, i) => {
            const { coins, xp } = price(link, i + 1, row);
            return { ...record(row, i + 1, link), coins, xp };
        });
        if (this.post) rows.push({ ...record(this.post.row, this.post.index + 4, link), coins: 0, xp: 0 });
        return rows;
    }

    get outcome() {
        if (!this.repeat) return null;
        const [first, second, last] = this.history;
        return { ...last, xp: first.xp + second.xp + last.xp, coins: first.coins + second.coins + last.coins,
            ...witnesses(this.letters.slice(0, 2)), prior: this.link.id };
    }

    echo(id) {
        return this.repeat ? speakAgain(this.letters[2], id) : null;
    }

    serialize() {
        if (this.state.phase === 'offer' && !this.letters.length) return null;
        return { version: 1, receipt: this.receipt, quay: this.link.quay, state: { ...this.state },
            letters: this.letters.map(row => ({ ...row })),
            post: this.post && { index: this.post.index, row: { ...this.post.row } } };
    }

    #page() {
        return script({ state: this.state, link: this.link, interrupted: this.interrupted,
            round: this.round, history: this.history, proof: witnesses(this.letters.slice(0, 2)) });
    }

    describe() {
        if (!this.link) return null;
        const page = this.#page();
        return {
            chapter: 'knock', title: copy.title, section: page.section, phase: this.state.phase,
            targets: this.target ? [this.target] : [], complete: this.complete, outcome: this.outcome,
            objective: page.objective, evidence: page.evidence, noticed: page.noticed,
            round: this.round, history: this.history, dispatch: this.challenge, repeat: this.repeat,
            letter: page.letter, proof: witnesses(this.letters.slice(0, 2))
        };
    }

    talk(speaker) {
        if (!speaker || !this.link || this.game.duel ||
            speaker !== (this.complete ? 'irene' : this.target)) return null;
        const { phase } = this.state;
        const { text, gesture = 'talk', prop = null, answers } = this.#page();
        const choices = Object.entries(answers).flatMap(([id, text]) => {
            if (phase !== 'reply') return [{ id, text }];
            if (!options(this.state, this.letters).includes(id)) return [];
            if (this.repeat) return [{ id, text }];
            const delta = price(this.link, this.round, { ...this.state, decision: id });
            const disabled = !apply(this.game, delta, { dryRun: true }).ok;
            return [{ id, text, delta, disabled, reason: disabled ? copy.full : null }];
        });
        return { node: ['knock', phase, speaker, this.serial].join('.'), speaker, text, gesture, prop, choices };
    }

    #result(dialogue, events = []) {
        return { ok: true, next: this.target, challenge: this.challenge, dialogue, events,
            outcome: this.outcome, effects: [{ type: 'journal', id: 'knock.' + this.state.phase }] };
    }

    resolve(result) {
        if (this.game.duel) return fail(copy.busy);
        if (!this.active || ![...arrivals, 'lost', 'withdraw'].includes(result) || !this.#paid()) return fail(copy.stale);
        this.state.result = result;
        this.state.phase = arrivals.includes(result) ? 'reply' : 'retry';
        this.serial++;
        return this.#result(null);
    }

    choose(node, id) {
        if (this.game.duel) return fail(copy.busy);
        const speaker = typeof node === 'string' ? node.split('.')[2] : null;
        const line = this.talk(speaker);
        const picked = line?.choices.find(c => c.id === id);
        if (!picked || line.node !== node || !this.#paid()) return fail(copy.stale);
        if (picked.disabled) return fail(picked.reason);
        let events = [], close = null;
        const { phase, to, plan, result } = this.state;
        if (phase === 'reply') {
            if (picked.delta) {
                const paid = apply(this.game, picked.delta);
                if (!paid.ok) return fail(copy.full);
                events = paid.events;
            }
            const row = { to, plan, result, decision: id };
            const round = this.round;
            close = record(row, round, this.link).close;
            if (this.repeat) this.post = { index: round - 4, row };
            else this.letters.push(row);
            this.state = fresh(this.repeat ? 'done' : 'offer');
        } else {
            switch (id) {
                case 'workers': case 'kin': this.state = fresh('plan', id === 'kin' ? 'milion' : 'well'); break;
                case 'decoy': case 'relay': case 'plain': this.state = fresh('courier', to, id); break;
                case 'public': this.state = fresh('reply', 'irene', 'public', 'public'); break;
                case 'retry': this.state = fresh('plan', to); break;
                case 'last': case 'read': this.state = fresh(id); break;
                case 'back': case 'round': this.state = fresh(); break;
                case 'enough': case 'leave': this.state = fresh('done'); close = copy.leave; break;
                default: return fail(copy.stale);
            }
        }
        this.interrupted = null;
        this.serial++;
        const dialogue = close ? { node: 'knock.close.' + speaker, speaker, text: close, choices: [], gesture: 'talk' } :
            this.talk(speaker);
        return this.#result(dialogue, events);
    }
}

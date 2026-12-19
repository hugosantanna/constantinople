import { apply } from '../Systems/index.mjs';
import { bargains, chapter, replies, sight, speech, ties } from './basket-data.mjs';
import { basketWatch, observer, returningEyes, timing } from './basket-watch.mjs';

const prefix = 'district.basket.';
const fresh = () => ({
    phase: 'offer', method: null, today: 0, help: false, witness: null,
    seam: 2, tucked: false, hint: null, seal: null, seen: null, diverted: null,
    eye: null, exposure: 0, decision: null
});
const actor = {
    offer: 'well', terms: 'well', board: 'well', bakery: 'anna', load: 'scale',
    grip: 'scale', tie: 'scale', home: 'well', price: 'well'
};
const fail = reason => ({ ok: false, reason, dialogue: null, events: [] });
const answer = id => ({ id, text: replies[id] });
const eyes = id => returningEyes.includes(id);
const benefit = (s, tie) => s.help ? tie.help : null;
const clear = s => { s.eye = null; s.exposure = 0; };

function bargain(s, tie) {
    if (s.method === 'board') return s.today === 2 ? 'double' : 'single';
    if (s.seen) return 'spread';
    if (s.seal === 'keep' && s.witness) return 'six';
    return benefit(s, tie) === 'share' ? 'double' : 'single';
}

function proposed(s, tie, id) {
    const kind = bargain(s, tie);
    return bargains[id].kinds.includes(kind) ||
        (kind === 'six' && id === 'pair' && benefit(s, tie) === 'share');
}

function rate(s, work, id) {
    return {
        xp: s.method === 'carry' ? 24 : 20,
        coins: Number(s.method === 'carry'),
        key: prefix + [work, s.method, s.today, Number(s.help), s.witness, s.seal,
            s.diverted, s.seen, id].map(token => token ?? '-').join('.')
    };
}

// Validate the finite combinations of posture, onlookers and method. No
// actor positions, code or references to old actor indices enter a save.
function legal(s, tie) {
    const phase = s.phase;
    if (!Number.isInteger(s.today) || s.today < 0 || s.today > 6 ||
        !Number.isInteger(s.seam) || s.seam < 0 || s.seam > 3 ||
        typeof s.help !== 'boolean' || typeof s.tucked !== 'boolean' ||
        !Number.isFinite(s.exposure) || s.exposure < 0 || s.exposure >= 1) return false;
    const arrived = ['price', 'done'].includes(phase);
    if (phase === 'terms') {
        if (s.method !== null) return false;
    } else if (s.method === 'board') {
        if (arrived ? ![1, 2].includes(s.today) : phase !== 'board') return false;
    } else if (s.method !== 'carry' || !(arrived || ['bakery', 'load', 'grip', 'tie', 'home'].includes(phase))) {
        return false;
    }
    const loading = s.method === 'carry' && phase !== 'bakery';
    const returning = loading && (arrived || phase === 'home');
    if ((s.method !== 'board' && s.today) || (!loading && (s.help || s.witness !== null))) return false;
    const aid = benefit(s, tie);
    if (!['ally', 'seller', null].includes(s.witness) || (s.witness === 'ally') !== (aid === 'vouch')) return false;
    if (returning || phase === 'tie') {
        if (s.seam !== 0 || !s.tucked) return false;
    } else if (phase !== 'grip' && (s.seam !== (aid === 'rig' ? 0 : 2) || s.tucked)) return false;
    if (s.hint !== null) {
        if (phase === 'grip') {
            if (!['raised', 'loose'].includes(s.hint) || (s.hint === 'raised') !== (s.seam !== 0) ||
                (s.hint === 'loose' && s.tucked)) return false;
        } else if (phase !== 'board' || s.hint !== (s.today === 0 ? 'free' : s.today > 2 ? 'excess' : null)) return false;
    }
    if (returning ? !['keep', 'cut'].includes(s.seal) : s.seal !== null) return false;
    if (s.diverted !== null && (aid !== 'cover' || !eyes(s.diverted) || !returning)) return false;
    if (s.seen !== null && (s.seal !== 'keep' || !eyes(s.seen) || s.seen === s.diverted ||
        (aid === 'cover' && !s.diverted))) return false;
    if (s.eye !== null) {
        if (!s.exposure || s.eye === s.diverted) return false;
        if (phase === 'load' ? s.eye !== 'seller' || s.witness :
            phase !== 'home' || !eyes(s.eye) || s.seal !== 'keep' || s.seen) return false;
    } else if (s.exposure) return false;
    if (phase !== 'done') return s.decision === null;
    return typeof s.decision === 'string' && Object.hasOwn(bargains, s.decision) && proposed(s, tie, s.decision);
}

export class Basket {
    constructor({ quay, sites, street, ground, saved = null }) {
        this.quay = quay;
        this.game = quay.game;
        this.scene = { sites, street };
        this.ground = ground;
        this.state = fresh();
        this.serial = 0;
        const receipts = this.game.claimed.filter(key => key.startsWith(prefix));
        const bad = () => { throw new RangeError('Incompatible basket chapter or payment'); };
        if (saved == null) {
            if (receipts.length) bad();
            return;
        }
        if (!this.tie || saved.version !== 1 || saved.work !== this.work || !saved.state) bad();
        const s = Object.fromEntries(Object.keys(this.state).map(key => [key, saved.state[key]]));
        if (!legal(s, this.tie)) bad();
        if (s.phase === 'done') {
            const paid = rate(s, this.work, s.decision);
            if (receipts.length !== 1 || receipts[0] !== paid.key || this.game.xp < paid.xp) bad();
        } else if (receipts.length) bad();
        this.state = s;
    }

    get work() { return this.quay.outcome?.work; }
    get tie() { return Object.hasOwn(ties, this.work) ? ties[this.work] : null; }
    get active() { return this.state.phase === 'load' || this.state.phase === 'home'; }
    get complete() { return this.state.phase === 'done'; }
    get actors() { return this.posts ??= basketWatch(this.scene.sites, this.scene.street); }

    get carry() {
        if (!this.active) return null;
        const s = this.state;
        return { loaves: s.phase === 'load' ? 3 : 0, seam: s.seam, tucked: s.tucked, marked: s.seal === 'keep' };
    }

    get outcome() {
        if (!this.complete) return null;
        const s = this.state, row = bargains[s.decision];
        const { xp, coins } = rate(s, this.work, s.decision);
        return { id: s.decision, work: row.work, grips: row.grips, place: row.place,
            method: s.method, witness: s.witness, noticed: s.seen, text: row.result, xp, coins };
    }

    echo(id) {
        return this.complete && ['well', 'anna'].includes(id) ? bargains[this.state.decision][id] : null;
    }

    serialize() {
        if (this.state.phase === 'offer') return null;
        return { version: 1, work: this.work, state: { ...this.state } };
    }

    describe() {
        if (!this.tie) return null;
        const s = this.state;
        const id = actor[s.phase];
        const attention = s.seen ? 'public' : s.seal === 'cut' ? 'cut' : 'home';
        const objective = s.phase === 'home' ? attention : s.phase === 'load' && s.witness ? 'vouched' : s.phase;
        const evidence = ['price', 'done'].includes(s.phase) ? chapter[bargain(s, this.tie)] :
            s.seen ? sight.seen : s.diverted ? sight.divert : s.witness ? sight.vouch : null;
        return {
            chapter: 'basket', title: chapter.title, section: chapter.section, phase: s.phase,
            targets: id ? [id] : [], complete: this.complete, outcome: this.outcome,
            objective: this.outcome?.text ?? chapter[objective], evidence,
            noticed: this.quay.outcome.noticed && !this.complete && s.method !== 'board' ? chapter.memory : null
        };
    }

    observe(player) {
        if (!this.active) return null;
        const s = this.state, load = s.phase === 'load';
        const calm = text => ({ mode: 'safe', text, actor: null, name: null,
            gap: null, exposure: 0, visible: false, watched: false });
        if (load && s.witness) return calm(sight.signed);
        if (!load && (s.seen || s.seal === 'cut')) return calm(s.seen ? sight.seen : sight.cut);
        const person = observer(this, player);
        if (!person) return calm(load ? sight.night : sight.shield);
        const text = load ? person.watched ? sight.watch : sight.seek : person.watched ? sight.alert : sight.shield;
        return { ...person, text, mode: load ? 'show' : 'hide', exposure: s.eye === person.id ? s.exposure : 0 };
    }

    #notice(id) {
        const s = this.state;
        clear(s);
        if (s.phase === 'load') {
            s.witness = 'seller';
            return 'vouch';
        }
        if (benefit(s, this.tie) === 'cover' && !s.diverted) {
            s.diverted = id;
            return 'divert';
        }
        s.seen = id;
        return 'seen';
    }

    advance(dt, player) {
        if (!this.active || this.game.duel || !Number.isFinite(dt) || !(dt > 0)) return null;
        const s = this.state, view = this.observe(player);
        const time = Math.min(.25, dt);
        if (!view.watched) {
            s.exposure = Math.max(0, s.exposure - timing.fade * time);
            if (s.exposure === 0) s.eye = null;
            return null;
        }
        if (s.eye !== view.id) {
            s.eye = view.id;
            s.exposure = 0;
        }
        const limit = view.mode === 'show' ? timing.demonstrate :
            this.quay.outcome.noticed ? timing.remembered : timing.recognise;
        s.exposure += time / limit;
        if (s.exposure < 1) return null;
        const result = this.#notice(view.id);
        this.serial++;
        return { type: 'basket', result, text: sight[result], next: this.describe() };
    }

    talk(speaker, player) {
        const s = this.state;
        if (!this.tie || this.complete || this.game.duel || !speaker || actor[s.phase] !== speaker) return null;
        const node = ['basket', s.phase, speaker, this.serial].join('.');
        const line = (text, ids, art, gesture = 'talk', prop) => ({
            node, speaker, text, art, gesture, prop,
            choices: ids.map(id => typeof id === 'string' ? answer(id) : id)
        });
        switch (s.phase) {
            case 'offer': return line(this.tie.opening, ['terms'], 'basket', 'point');
            case 'terms': return line(speech.terms, ['carry', 'board'], 'basket', 'interact');
            case 'board': {
                const options = [];
                if (s.today < 6) options.push('add');
                if (s.today > 0) options.push('back');
                return line(speech[s.hint ?? 'board'], [...options, 'ask', 'carry'], { type: 'board', today: s.today }, 'inspect', 'board');
            }
            case 'bakery': {
                const available = this.actors.seller?.enabled;
                return line(this.quay.outcome.noticed ? speech.bakeryKnown : speech.bakery,
                    [available ? 'alone' : 'quiet', { id: 'help', text: this.tie.ask }], null, 'interact', 'loaf');
            }
            case 'load': case 'grip': {
                const ids = ['roll', ...(!s.tucked ? ['tuck'] : []), 'test'];
                if (s.hint) ids.push('guide');
                return line(speech[s.hint ?? 'grip'], ids, { type: 'grip', seam: s.seam, tucked: s.tucked }, 'inspect');
            }
            case 'tie': return line(s.witness ? speech.tie : speech.tieAlone, ['keep', 'cut'], 'marked');
            case 'home': {
                const visible = this.observe(player)?.watched;
                const pass = benefit(s, this.tie) === 'cover' && !s.diverted ? 'divert' : 'public';
                if (visible) return line(speech.danger, ['hold', 'cut', pass], 'marked', 'point');
                return line(s.seen ? speech.seen : speech.hand, ['hand'], s.seal === 'keep' ? 'marked' : 'basket', 'inspect');
            }
            case 'price': {
                const kind = bargain(s, this.tie);
                const ids = Object.keys(bargains).filter(id => proposed(s, this.tie, id));
                const choices = ids.map(id => {
                    const delta = rate(s, this.work, id);
                    const allowed = apply(this.game, delta, { dryRun: true }).ok;
                    return { id, text: bargains[id].text, delta, disabled: !allowed, reason: allowed ? null : chapter.full };
                });
                return line(speech[kind], choices, null, 'talk');
            }
        }
    }

    choose(node, id, player) {
        if (this.game.duel) return fail(chapter.busy);
        const speaker = typeof node === 'string' ? node.split('.')[2] : null;
        const line = this.talk(speaker, player);
        const picked = line?.choices.find(c => c.id === id);
        if (!picked || line.node !== node || this.game.claimed.some(key => key.startsWith(prefix))) return fail(chapter.stale);
        if (picked.disabled) return fail(picked.reason);
        const s = this.state;
        let events = [], close = false;
        if (picked.delta) {
            const paid = apply(this.game, picked.delta);
            if (!paid.ok) return fail(chapter.full);
            events = paid.events;
            s.phase = 'done';
            s.decision = id;
        } else {
            s.hint = null;
            switch (id) {
                case 'terms': s.phase = 'terms'; break;
                case 'board': s.phase = s.method = 'board'; break;
                case 'carry': s.method = 'carry'; s.phase = 'bakery'; s.today = 0; break;
                case 'add': s.today++; break;
                case 'back': s.today--; break;
                case 'ask':
                    if (s.today === 0 || s.today > 2) s.hint = s.today ? 'excess' : 'free';
                    else s.phase = 'price';
                    break;
                case 'alone': case 'quiet': case 'help':
                    s.help = id === 'help';
                    if (benefit(s, this.tie) === 'vouch') s.witness = 'ally';
                    if (benefit(s, this.tie) === 'rig') s.seam = 0;
                    s.phase = 'load';
                    break;
                case 'roll': case 'tuck': case 'test': case 'guide':
                    clear(s);
                    s.phase = 'grip';
                    if (id === 'roll') s.seam = (s.seam + 1) % 4;
                    if (id === 'tuck') s.tucked = true;
                    if (id === 'guide') { s.seam = 0; s.tucked = true; }
                    if (id === 'test' || id === 'guide') {
                        if (s.seam !== 0 || !s.tucked) s.hint = s.seam !== 0 ? 'raised' : 'loose';
                        else s.phase = 'tie';
                    }
                    break;
                case 'keep': case 'cut':
                    clear(s);
                    s.seal = id;
                    s.phase = 'home';
                    break;
                case 'hold': close = true; break;
                case 'divert': case 'public': this.#notice(this.observe(player).id); s.phase = 'price'; break;
                case 'hand': clear(s); s.phase = 'price'; break;
            }
        }
        this.serial++;
        const done = this.complete && { node: 'basket.done.' + speaker, speaker, text: bargains[s.decision].close,
            choices: [], gesture: 'talk' };
        const dialogue = close ? null : done || this.talk(speaker, player);
        if (dialogue?.art && ['roll', 'tuck', 'add', 'back'].includes(id)) dialogue.art.move = id;
        return { ok: true, dialogue, events, outcome: this.outcome, effects: [{ type: 'journal', id: 'basket.' + s.phase }] };
    }
}

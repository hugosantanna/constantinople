import { apply } from '../Systems/index.mjs';
import { chapter, cues, leads, meeting } from './quay-data.mjs';
import { QuayWalk, surveyQuay } from './quay-route.mjs';

const receipt = 'district.quay.';
const unused = () => ({
    phase: 'offer', proof: null, failure: null, noticed: false,
    hint: false, rounds: 0, choice: null
});
const fail = reason => ({ ok: false, reason, dialogue: null, events: [] });
const response = id => ({ id, text: meeting[id] });
const resultFor = (lead, state) => lead.choices.find(row => row.id === state.choice);
const earned = s => 16 + (s.proof ? 8 : 0) + (s.proof === 'heard' && !s.noticed ? 4 : 0);

function terms(ending, row, state) {
    return {
        coins: row.cost ? -row.cost : 0,
        xp: earned(state),
        key: receipt + [ending, row.id, state.proof ?? 'direct', state.noticed ? 'known' : 'quiet'].join('.')
    };
}

function readState(raw, lead) {
    if (!raw || !['signal', 'paper', 'shadow', 'decision', 'done'].includes(raw.phase)) return null;
    const s = Object.fromEntries(Object.keys(unused()).map(k => [k, raw[k]]));
    if (![null, 'heard', 'read'].includes(s.proof) || ![null, 'caught', 'lost', 'interrupted'].includes(s.failure) ||
        !Number.isSafeInteger(s.rounds) || s.rounds < 0 || typeof s.noticed !== 'boolean' || typeof s.hint !== 'boolean')
        return null;
    if ((s.hint && s.phase !== 'paper') || (s.failure && s.phase !== 'signal') ||
        (s.proof && !['decision', 'done'].includes(s.phase)) || (s.failure === 'caught' && !s.noticed)) return null;
    const needed = Number(s.noticed) + Number(s.phase === 'shadow' || s.proof === 'heard' ||
        ['lost', 'interrupted'].includes(s.failure));
    if (s.rounds < needed) return null;
    const result = resultFor(lead, s);
    if (s.phase === 'done' ? !result || (result.proof && !s.proof) : s.choice !== null) return null;
    return s;
}

// A companion to the finished investigation. The campaign keeps its original
// ending and legal replay unchanged. Survey work starts only on demand.
export class Quay {
    constructor({ story, game, ground, routes, street, saved = null }) {
        this.story = story;
        this.game = game;
        this.scene = { ground, routes, street };
        this.state = unused();
        this.serial = 0;
        this.#restore(saved);
    }

    get lead() {
        return Object.hasOwn(leads, this.story?.ending) ? leads[this.story.ending] : null;
    }
    get active() { return this.state.phase === 'shadow'; }
    get complete() { return this.state.phase === 'done'; }
    get atMilion() { return !!this.lead && this.state.phase !== 'offer' && !this.complete; }
    get available() {
        if (this.walk === undefined) {
            const route = surveyQuay(this.scene);
            this.walk = route ? new QuayWalk(route) : null;
        }
        return !!this.walk;
    }
    get outcome() {
        if (!this.complete) return null;
        const s = this.state, row = resultFor(this.lead, s);
        return { id: row.id, work: row.work, reply: row.reply, noticed: s.noticed,
            evidence: s.proof, text: row.result, echo: row.echo, xp: earned(s), cost: row.cost ?? 0 };
    }

    claims() { return this.game.claimed.filter(key => key.startsWith(receipt)); }

    serialize() {
        if (this.state.phase === 'offer') return null;
        return { version: 1, lead: this.story.ending, state: { ...this.state }, trail: this.walk?.serialize() ?? null };
    }

    #restore(saved) {
        const corrupt = () => { throw new RangeError('Incompatible quay chapter or receipt'); };
        const claimed = this.claims();
        if (saved == null) {
            if (claimed.length) corrupt();
            return;
        }
        if (!this.lead || saved.version !== 1 || saved.lead !== this.story.ending) corrupt();
        const s = readState(saved.state, this.lead);
        if (!s) corrupt();
        if (s.phase === 'done') {
            const cost = terms(saved.lead, resultFor(this.lead, s), s);
            if (claimed.length !== 1 || claimed[0] !== cost.key || this.game.xp < cost.xp) corrupt();
        } else if (claimed.length) corrupt();
        this.state = s;
        if (this.active || saved.trail) {
            const resumed = this.available && this.walk.restore(saved.trail, this.active);
            // A missing model or changed alley must never strand an existing save.
            if (!resumed && this.active) {
                s.phase = 'signal';
                s.failure = 'interrupted';
            }
        }
    }

    describe() {
        const lead = this.lead;
        if (!lead) return null;
        const s = this.state;
        const meetingPoint = ['paper', 'signal'].includes(s.phase);
        const targets = this.active || this.complete ? [] :
            meetingPoint ? ['milion', ...(s.failure ? [lead.speaker] : [])] : [lead.speaker];
        const objective = this.outcome?.text ?? (s.failure ? chapter.retry :
            ({ offer: lead.objective, decision: lead.return, paper: chapter.paper,
                shadow: chapter.trail, signal: chapter.signal })[s.phase]);
        return { title: chapter.title, section: chapter.section, objective, targets,
            phase: s.phase, lead: this.story.ending, complete: this.complete, outcome: this.outcome,
            evidence: chapter[s.proof ?? s.failure] ?? null, noticed: s.noticed ? chapter.noticed : null };
    }

    echo(id) { return id === this.lead?.speaker ? this.outcome?.echo ?? null : null; }

    quote(row) {
        const delta = terms(this.story.ending, row, this.state);
        const paid = apply(this.game, delta, { dryRun: true });
        const reason = paid.ok ? null : paid.reason === 'coins' ? chapter.empty : chapter.full;
        return { id: row.id, text: row.text, delta, disabled: !paid.ok, reason };
    }

    talk(speaker) {
        if (this.game.duel || !this.describe()?.targets.includes(speaker)) return null;
        const s = this.state, lead = this.lead;
        const node = ['quay', s.phase, speaker, this.serial].join('.');
        const line = (text, choices, gesture = 'talk') => ({ node, speaker, text, choices, gesture });
        if (s.phase === 'offer') {
            const alt = lead.variant && this.story.flags?.includes(lead.variant[0]);
            return line(alt ? lead.variant[1] : lead.opening, ['investigate', 'decide'].map(response), lead.gesture);
        }
        if (s.phase === 'paper') {
            return line(s.hint ? meeting.hint : meeting.paper, ['berth', 'wage', 'letter', 'back'].map(response), 'inspect');
        }
        if (speaker === 'milion') {
            const choices = [response('copy'), response('back')];
            if (this.available) choices.unshift(response(s.rounds ? 'repeat' : 'shadow'));
            return line(!this.available ? meeting.absent : s.failure ? meeting.again : meeting.signal, choices, 'point');
        }
        const choices = lead.choices.filter(row => !row.proof || s.proof).map(row => this.quote(row));
        if (!s.proof) choices.push(response('investigate'));
        return line(lead.decision, choices);
    }

    choose(node, choiceId) {
        if (this.game.duel) return fail(chapter.busy);
        const speaker = typeof node === 'string' ? node.split('.')[2] : null;
        const line = this.talk(speaker);
        const opt = line?.choices.find(row => row.id === choiceId);
        if (!opt || line.node !== node || this.claims().length) return fail(chapter.stale);
        if (opt.disabled) return fail(opt.reason);
        const s = this.state;
        let events = [], ending = null;
        if (opt.delta) {
            const payment = apply(this.game, opt.delta);
            if (!payment.ok) return fail(payment.reason === 'coins' ? chapter.empty : chapter.full);
            events = payment.events;
            s.phase = 'done';
            s.choice = choiceId;
            s.failure = null;
            ending = { node: 'quay.done.' + speaker, speaker, text: this.outcome.text, gesture: 'talk', choices: [] };
        } else {
            s.failure = null;
            s.hint = false;
            switch (choiceId) {
                case 'investigate': s.phase = 'signal'; break;
                case 'decide': case 'back': s.phase = 'decision'; break;
                case 'shadow': case 'repeat':
                    this.walk.begin();
                    s.rounds++;
                    s.phase = 'shadow';
                    break;
                case 'copy': s.phase = 'paper'; break;
                case 'wage': s.phase = 'decision'; s.proof = 'read'; break;
                case 'berth': case 'letter': s.hint = true; break;
            }
        }
        this.serial++;
        return { ok: true, events, dialogue: ending ?? this.talk(speaker), outcome: this.outcome,
            effects: [{ type: 'journal', id: 'quay.' + s.phase }] };
    }

    observe(player) {
        if (!this.active) return null;
        const info = this.walk.view(player);
        // The first section bends back towards the Milion. Let him cross
        // in front before moving down the lane.
        if (info.cue === 'walk' && this.walk.live.time < this.walk.route.looks[0].when - 3) info.cue = 'cross';
        return { ...info, text: cues[info.cue], name: chapter.clerk };
    }

    #finish(result) {
        const s = this.state;
        if (result === 'heard') {
            s.phase = 'decision';
            s.proof = result;
        } else {
            s.phase = 'signal';
            s.failure = result;
            if (result === 'caught') s.noticed = true;
        }
        this.serial++;
        return { type: 'quay', result, text: chapter[result], next: this.describe() };
    }

    advance(dt, player) {
        const outcome = this.walk?.step(dt, player);
        return outcome ? this.#finish(outcome) : null;
    }

    breakOff() {
        if (!this.active) return null;
        this.walk.retire();
        return this.#finish('lost');
    }
}

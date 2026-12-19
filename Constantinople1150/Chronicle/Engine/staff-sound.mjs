// The lesson owns every contact decision. A lift only arms its own
// movement sound. A hit cannot play unless the measured partners meet.
export class StaffSound {
    constructor(sound, { page = globalThis.document, load = () => import('./staff-voice.mjs'),
        now = () => performance.now() } = {}) {
        this.sound = sound;
        this.page = page;
        this.load = load;
        this.now = now;
        this.sources = new Set();
        this.pending = new Set();
        this.lesson = this.loading = this.voice = this.error = null;
        this.variant = 0;
        this.paused = false;
        this.visibility = () => { if (this.page.hidden) this.silence(); };
    }

    audible() {
        const { ctx, master, volume } = this.sound;
        return !this.paused && volume > 0 && !!master && ctx?.state === 'running' && !this.page?.hidden;
    }

    prepare() {
        if (!this.voice && !this.loading) {
            this.loading = Promise.resolve().then(this.load).then(voice => {
                this.voice = voice;
                this.error = null;
            }).catch(error => { this.error = error; }).finally(() => { this.loading = null; });
        }
        return this.loading;
    }

    update(lesson, paused) {
        if (!lesson && !this.lesson && !this.sources.size && !this.pending.size) return;
        this.paused = !!(lesson && paused);
        if (this.lesson !== (lesson ?? null)) {
            this.silence();
            this.lesson = lesson ?? null;
            this.variant = 0;
        }
        if (!this.lesson || !this.audible()) this.silence();
        else if (!this.voice && !this.loading && !this.error) this.prepare();
    }

    unlisten() {
        if (!this.sources.size && !this.pending.size)
            this.page?.removeEventListener('visibilitychange', this.visibility);
    }

    release(cue, stop = false) {
        this.sources.delete(cue);
        cue.source.onended = null;
        if (stop) {
            try { cue.source.stop(); } catch { /* May have closed with the page. */ }
        }
        cue.source.disconnect();
        cue.gain.disconnect();
        this.unlisten();
    }

    silence() {
        if (!this.sources.size && !this.pending.size) return;
        this.pending.clear();
        for (const cue of this.sources) this.release(cue, true);
        this.unlisten();
    }

    async play(event) {
        if (!this.audible() || !event || !['lift', 'wood', 'linen', 'air', 'step'].includes(event.kind)) return false;
        const { ctx, master } = this.sound;
        const request = { ...event, time: this.now(), variant: this.variant++ };
        this.pending.add(request);
        this.page?.addEventListener('visibilitychange', this.visibility);
        let cue;
        try {
            // If a low frame rate covers both the wind-up and collision,
            // the collision supersedes any pending wind-up.
            const movement = event.kind === 'lift' || event.kind === 'step';
            if (!movement) {
                for (const p of this.pending) if (p.kind === 'lift') this.pending.delete(p);
                for (const old of this.sources) if (old.kind === 'lift') {
                    old.gain.gain.setTargetAtTime(0, ctx.currentTime, .0017);
                    old.source.stop(ctx.currentTime + .009);
                }
            }
            if (!this.voice) await this.prepare();
            if (!this.pending.has(request) || !this.audible() || !this.voice || this.sound.ctx !== ctx ||
                this.now() - request.time > 90) return false;
            const buffer = this.voice.staffBuffer(ctx, request, request.variant);
            const delay = Math.max(0, this.now() - request.time) / 1000;
            if (delay > .09) return false;
            if (this.sources.size >= 3) this.release(this.sources.values().next().value, true);
            const source = ctx.createBufferSource(), gain = ctx.createGain();
            cue = { kind: event.kind, source, gain };
            this.sources.add(cue);
            source.buffer = buffer;
            source.connect(gain).connect(master);
            source.onended = () => this.release(cue);
            source.start(0, movement ? delay : 0);
            this.error = null;
            return true;
        } catch (error) {
            if (cue) this.release(cue, true);
            this.error = error;
            return false;
        } finally {
            this.pending.delete(request);
            this.unlisten();
        }
    }
}

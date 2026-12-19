// Share the stroke lengths between the drawing and its sound. A drag
// starts the remaining motion at offset. An interrupted stroke is retired
// as soon as the next one starts, even while an import is still in flight.
export const loomTimes = Object.freeze({ find: 450, lift: 230, pass: 540, beat: 310, mark: 108 });

export class LoomSound {
    constructor(sound, { page = globalThis.document, load = () => import('./loom-voice.mjs'),
        now = () => performance.now() } = {}) {
        this.sound = sound;
        this.page = page;
        this.load = load;
        this.now = now;
        this.pending = this.current = this.retiring = this.error = null;
        this.visibility = () => { if (this.page.hidden) this.silence(); };
    }

    audible() {
        const { ctx, master, volume } = this.sound;
        return !!master && volume > 0 && !this.page?.hidden && ctx?.state === 'running';
    }

    async play(event) {
        if (!this.audible() || !event || event.verb === 'stop') {
            this.silence();
            return false;
        }
        if (!Object.hasOwn(loomTimes, event.verb)) return false;
        const { ctx, master } = this.sound;
        const request = this.pending = { ...event };
        const time = this.now();
        this.page?.addEventListener('visibilitychange', this.visibility);
        try {
            this.fade();
            const { loomBuffer } = await this.load();
            if (request !== this.pending || !this.audible() || this.sound.ctx !== ctx) return false;
            const delay = Math.max(0, this.now() - time);
            const length = loomTimes[request.verb] * (request.still ? .56 : 1);
            // If the instrument arrived late, skip past the elapsed stroke.
            // A future frame, unmute or resume must never replay an old cue.
            if (delay > 125) return false;
            request.offset = Math.min(1, (request.offset ?? 0) + delay / length);
            const buffer = loomBuffer(ctx, request);
            const source = ctx.createBufferSource(), gain = ctx.createGain();
            const cue = this.current = { source, gain };
            source.buffer = buffer;
            source.connect(gain).connect(master);
            source.onended = () => this.release(cue);
            source.start();
            this.error = null;
            return true;
        } catch (error) {
            if (this.pending === request) {
                this.error = error;
                this.silence();
            }
            return false;
        } finally {
            if (this.pending === request) this.pending = null;
            this.unlisten();
        }
    }

    unlisten() {
        if (!this.pending && !this.current && !this.retiring)
            this.page?.removeEventListener('visibilitychange', this.visibility);
    }

    release(cue, stop = false) {
        if (!cue) return;
        cue.source.onended = null;
        if (stop) {
            try { cue.source.stop(); } catch { /* The context may have closed. */ }
        }
        cue.source.disconnect();
        cue.gain.disconnect();
        if (this.current === cue) this.current = null;
        if (this.retiring === cue) this.retiring = null;
        this.unlisten();
    }

    fade() {
        if (!this.current) return;
        this.release(this.retiring, true);
        const cue = this.retiring = this.current;
        this.current = null;
        const t = this.sound.ctx.currentTime;
        cue.gain.gain.setTargetAtTime(0, t, .00165);
        cue.source.stop(t + .009);
    }

    silence() {
        this.pending = null;
        this.release(this.current, true);
        this.release(this.retiring, true);
        this.unlisten();
    }
}

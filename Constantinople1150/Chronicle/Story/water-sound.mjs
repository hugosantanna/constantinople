import { waterCue } from './water-motion.mjs';

// One investigation, one current cue. Muted or hidden sessions do not import
// synthesis, retain a pending playback request or replay it after resuming.
export class WaterSound {
    constructor(sound, { page = globalThis.document, load = () => import('./water-voice.mjs'),
        now = () => performance.now() } = {}) {
        this.sound = sound;
        this.page = page;
        this.load = load;
        this.now = now;
        this.pending = this.current = this.error = null;
        this.visibility = () => { if (this.page.hidden) this.silence(); };
    }

    audible() {
        const { ctx, master, volume } = this.sound;
        return !!master && volume > 0 && !this.page?.hidden && ctx?.state === 'running';
    }

    async play(input) {
        this.silence();
        const cue = waterCue(input?.kind, input?.hand);
        if (!cue || !this.audible()) return false;
        const { ctx, master } = this.sound;
        const start = this.now();
        this.pending = cue;
        this.page?.addEventListener('visibilitychange', this.visibility);
        try {
            const { waterBuffer } = await this.load();
            if (this.pending !== cue || !this.audible() || this.sound.ctx !== ctx ||
                this.sound.master !== master || this.now() - start > 205) return false;
            const buffer = waterBuffer(ctx, cue);
            const delay = Math.max(0, this.now() - start) * .001;
            // The first clue starts after the lead-in. Do not present just
            // one half of the comparison after an unusually late import.
            if (delay > .22) return false;
            const source = this.current = ctx.createBufferSource();
            source.buffer = buffer;
            source.connect(master);
            source.onended = () => {
                if (source !== this.current) return;
                source.disconnect();
                this.current = null;
                this.unlisten();
            };
            source.start(0, delay);
            this.error = null;
            return true;
        } catch (error) {
            if (this.pending === cue) {
                this.error = error;
                this.silence();
            }
            return false;
        } finally {
            if (this.pending === cue) this.pending = null;
            this.unlisten();
        }
    }

    unlisten() {
        if (!this.pending && !this.current) this.page?.removeEventListener('visibilitychange', this.visibility);
    }

    silence() {
        this.pending = null;
        if (this.current) {
            const source = this.current;
            this.current = null;
            source.onended = null;
            try { source.stop(); } catch { /* May already have ended. */ }
            source.disconnect();
        }
        this.unlisten();
    }
}

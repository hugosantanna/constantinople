// A reply is a single spatial cue with a human pause in the middle. Never
// schedule the answer as a future timer that could escape into another scene.
export class KnockSound {
    constructor(sound, { page = globalThis.document, load = () => import('./knock-voice.mjs') } = {}) {
        this.sound = sound;
        this.page = page;
        this.load = load;
        this.source = null;
        this.pending = null;
        this.error = null;
        this.visibility = () => { if (this.page.hidden) this.silence(); };
    }

    audible() {
        const { ctx, master, volume } = this.sound;
        return !!ctx && !!master && volume > 0 && !this.page?.hidden && ctx.state !== 'closed';
    }

    async play(id) {
        if (!this.audible() || this.pending || this.source) return false;
        const { ctx, master } = this.sound;
        const request = this.pending = { id };
        this.page?.addEventListener('visibilitychange', this.visibility);
        try {
            const { knockBuffer } = await this.load();
            if (!this.audible() || this.pending !== request || ctx !== this.sound.ctx) return false;
            const buffer = knockBuffer(ctx, id);
            const source = this.source = ctx.createBufferSource();
            source.buffer = buffer;
            source.connect(master);
            source.onended = () => {
                if (source === this.source) this.disconnect();
            };
            source.start();
            this.error = null;
            return true;
        } catch (error) {
            if (this.pending === request) {
                this.error = error;
                this.disconnect();
            }
            return false;
        } finally {
            if (this.pending === request) {
                this.pending = null;
                if (!this.source) this.page?.removeEventListener('visibilitychange', this.visibility);
            }
        }
    }

    disconnect() {
        if (this.source) {
            this.source.onended = null;
            this.source.disconnect();
            this.source = null;
        }
        this.page?.removeEventListener('visibilitychange', this.visibility);
    }

    silence() {
        this.pending = null;
        if (this.source) this.source.stop();
        this.disconnect();
    }
}

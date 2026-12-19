// Listening is opt-in. Render the same source graph and automation as
// Sound.update. The desk never creates a game, profile or saved setting.
import { setStreet, streetChannel, streetSites } from '../Engine/street-sound.mjs';

export class Listener {
    requested = false;
    serial = 0;
    channels = [];
    clips = new Map();

    constructor(changed) {
        this.changed = changed;
    }

    buffer(key) {
        if (!this.clips.has(key)) {
            const task = fetch('/assets/sounds/' + key + '.wav')
                .then(response => {
                    if (!response.ok) throw Error('Missing local loop');
                    return response.arrayBuffer();
                }).then(bytes => this.ctx.decodeAudioData(bytes));
            this.clips.set(key, task);
            task.catch(() => this.clips.delete(key));
        }
        return this.clips.get(key);
    }

    async begin(keys, snapshot) {
        if (this.requested || document.hidden) return;
        this.requested = true;
        const ticket = ++this.serial;
        this.changed('loading');
        try {
            if (!this.ctx || this.ctx.state === 'closed') {
                this.ctx = new AudioContext();
                this.master = this.ctx.createGain();
                this.master.gain.value = 0;
                this.master.connect(this.ctx.destination);
            }
            const ctx = this.ctx;
            await ctx.resume();
            if (ticket !== this.serial || document.hidden) {
                if (!this.requested) ctx.suspend().catch(() => {});
                return;
            }
            const sites = streetSites.filter(site => keys.includes(site.key));
            const samples = await Promise.all(sites.map(site => this.buffer(site.key)));
            if (ticket !== this.serial || document.hidden) return;
            for (const [i, site] of sites.entries())
                this.channels.push(streetChannel(ctx, this.master, site, samples[i]));
            const time = ctx.currentTime;
            this.master.gain.cancelScheduledValues(time);
            this.master.gain.setValueAtTime(0, time);
            this.mix(snapshot(), true);
            for (const channel of this.channels) channel.sound.start(time);
            this.changed('on');
        } catch {
            if (this.serial === ticket) this.end('error');
        }
    }

    mix({ rows, level, solo }, instant = false) {
        if (!this.requested || !this.channels.length) return;
        const time = this.ctx.currentTime;
        for (const channel of this.channels) {
            const row = rows[channel.key];
            const quiet = solo && solo !== channel.key;
            setStreet(channel, quiet ? { ...row, gain: 0 } : row, time, instant);
        }
        if (instant || this.level !== level) this.master.gain.setTargetAtTime(level, time, .025);
        this.level = level;
    }

    end(status = 'off') {
        ++this.serial;
        this.requested = false;
        for (const node of this.channels.splice(0)) {
            try { node.sound.stop(); } catch { /* An incomplete graph has not started. */ }
            node.sound.disconnect();
            node.filter.disconnect();
            node.pan.disconnect();
            node.gain.disconnect();
        }
        if (this.ctx?.state === 'running') this.ctx.suspend().catch(() => {});
        this.changed(status);
    }
}

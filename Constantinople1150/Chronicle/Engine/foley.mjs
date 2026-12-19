// Short, original stereo takes. Seconds and Hz throughout. Each take owns
// its noise source so a second clip, a slow frame or an adjacent tool cannot
// change what it sounds like. Synthesis runs only on a requested action.
const tau = 2 * Math.PI;
export const edge = t => t <= 0 ? 0 : t >= 1 ? 1 : t * t * (3 - 2 * t);
const stop = (rate, hz) => 1 - Math.exp(-tau * Math.min(rate * .4, hz) / rate);
const position = pan => Math.min(.98, Math.max(-.98, pan));

export class Foley {
    constructor(rate, seconds, seed) {
        if (!Number.isInteger(rate) || rate < 8000 || rate > 192000 ||
            !Number.isFinite(seconds) || seconds <= 0 || seconds > 6.25)
            throw new RangeError('Invalid take length or sample rate');
        this.rate = rate;
        this.left = new Float32Array(Math.ceil(seconds * rate));
        this.right = new Float32Array(this.left.length);
        this.seed = seed >>> 0 || 1150;
    }

    random() {
        let x = this.seed;
        x ^= x << 13;
        x ^= x >>> 17;
        x ^= x << 5;
        this.seed = x;
        return (x >>> 0) / 4294967296;
    }

    // Strike one flexural mode. Damp a pair of rotating components instead
    // of creating an AudioNode or evaluating a sine for every sample.
    ring(at, hz, strength, decay, pan, attack = .0008) {
        const { rate, left, right } = this;
        if (hz >= .43 * rate || hz <= 0 || strength === 0) return;
        const start = Math.max(0, Math.round(at * rate));
        const length = Math.min(left.length - start, Math.ceil(decay * 7 * rate));
        const phase = tau * hz / rate;
        const damp = Math.exp(-1 / (decay * rate));
        const co = damp * Math.cos(phase), si = damp * Math.sin(phase);
        const l = Math.sqrt(.5 - .5 * position(pan)), r = Math.sqrt(.5 + .5 * position(pan));
        const rise = 1 / Math.max(1, attack * rate);
        let a = 0, b = strength;
        for (let i = 0, j = start; i < length; i++, j++) {
            const sample = edge(i * rise) * a;
            left[j] += sample * l;
            right[j] += sample * r;
            const next = a * co + b * si;
            b = b * co - a * si;
            a = next;
        }
    }

    // A hand, wood or twisted fibres rubbing. Remove the slow drift and
    // high hiss, then move the source through a smooth acceleration arc.
    rub(at, duration, low, high, strength, from = 0, to = from, attack = .14, release = .29) {
        const { rate, left, right } = this;
        const start = Math.max(0, Math.round(at * rate));
        const length = Math.round(duration * rate), end = Math.min(left.length - start, length);
        const top = stop(rate, high), bottom = stop(rate, low);
        const pan = position(from), travel = position(to) - pan;
        const scale = strength * Math.sqrt(rate / 48000);
        let smooth = 0, slow = 0, fine = 0;
        for (let i = 0, j = start; i < end; i++, j++) {
            smooth += top * (2 * this.random() - 1 - smooth);
            slow += bottom * (smooth - slow);
            fine += top * (smooth - slow - fine);
            const t = i / length, p = pan + travel * edge(t);
            const sample = fine * scale * edge(t / attack) * edge((1 - t) / release);
            left[j] += sample * Math.sqrt(.5 - .5 * p);
            right[j] += sample * Math.sqrt(.5 + .5 * p);
        }
    }

    // Two short, offset wall returns and a final smooth tail to silence.
    // Retain relative force between gestures. Limit peaks without raising
    // a quiet touch to the level of a firm strike.
    finish({ room = .1, peak = .25, start = 0 } = {}) {
        const { left, right, rate } = this;
        const a = Math.round(.0113 * rate), b = Math.round(.0181 * rate);
        const first = Math.min(left.length - 1, Math.max(0, Math.round(start * rate)));
        const attack = 1 / (.0024 * rate), end = 1 / (.018 * rate);
        let high = 0;
        for (let i = left.length - 1; i >= first; i--) {
            const e = edge((i - first) * attack) * edge((left.length - i - 1) * end);
            const l = i >= a ? right[i - a] : 0, r = i >= a ? left[i - a] : 0;
            const x = i >= b ? left[i - b] : 0, y = i >= b ? right[i - b] : 0;
            left[i] = e * (left[i] + room * (l - .37 * x));
            right[i] = e * (right[i] + room * (.86 * r + .44 * y));
            high = Math.max(high, Math.abs(left[i]), Math.abs(right[i]));
        }
        if (high > peak) for (let i = first; i < left.length; i++) {
            left[i] *= peak / high;
            right[i] *= peak / high;
        }
        return { rate, left: left.subarray(first), right: right.subarray(first) };
    }
}

export function stereoBuffer(ctx, take) {
    const audio = ctx.createBuffer(2, take.left.length, take.rate);
    audio.copyToChannel(take.left, 0);
    audio.copyToChannel(take.right, 1);
    return audio;
}

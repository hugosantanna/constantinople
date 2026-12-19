// An isolated observer. No output devices or system volume are used by a test.
export function recording() {
    const page = Object.assign(new EventTarget(), { hidden: false });
    const started = [];
    const node = extra => Object.assign({
        output: null,
        connect(target) { this.output = target; return target; },
        disconnect() { this.output = null; }
    }, extra);
    const control = value => ({
        value,
        setTargetAtTime(target, time, constant) { this.target = { target, time, constant }; }
    });
    const ctx = {
        currentTime: 1.5, sampleRate: 48000, state: 'running',
        createBuffer: (count, frames, rate) => ({
            count, frames, rate, channels: [],
            copyToChannel(data, index) { this.channels[index] = data.slice(); }
        }),
        createGain: () => node({ gain: control(1) }),
        createBufferSource: () => node({
            start() { started.push(this); },
            stop(time) { this.stopTime = time ?? ctx.currentTime; }
        })
    };
    const sound = { ctx, volume: .3, master: ctx.createGain() };
    return {
        page, started, ctx, sound, now: () => ctx.currentTime * 1000,
        hide(hidden = true) {
            page.hidden = hidden;
            page.dispatchEvent(new Event('visibilitychange'));
        }
    };
}

export function energy(clip, start = 0, end = 1) {
    const first = Math.round(clip.length * start), last = Math.round(clip.length * end);
    let total = 0;
    for (let i = first; i < last; i++) total += clip[i] * clip[i];
    return Math.sqrt(total / (last - first));
}

export function levels({ left, right, rate }) {
    let peak = 0, index = 0, mono = 0;
    const size = left.length;
    for (let i = 0; i < size; i++) {
        const value = Math.max(Math.abs(left[i]), Math.abs(right[i]));
        if (value > peak) { peak = value; index = i; }
        mono += ((left[i] + right[i]) * .5) ** 2;
    }
    const rms = (energy(left) + energy(right)) * .5;
    return { rms, peak, time: index / rate, mono: Math.sqrt(mono / size) / rms };
}

// A memory of the door, never evidence of another person arriving. The
// caller gives the short pair. A softer strike comes through the leaf.
// Times, impact strengths and answering shutters are dramatic direction.
export const phrasing = {
    //         second, answer, reply force, pan, first force
    wake:      [.231, 1.218, .44, -.31, .76],
    supper:    [.244,  .803, .81,  .08, .85],
    mornings:  [.289,  .958, .66, -.19, .72],
    seven:     [.212,  .752, .88,  .29, .95],
    threshold: [.258, 1.457, .59,  .06, .65],
    chorus:    [.212,  .748, .89,  .16, .89],
    third:     [.235, 1.043, .97, -.06, .93],
    neighbour: [.199,  .655, .64, -.18, .52]
};

export const settings = {
    wait: [1, .6, 1.6],
    board: [73, 54, 89],
    damping: [1, .6, 1.8],
    space: [1, 0, 1.6]
};
const limits = (id, value) => {
    const [base, low, high] = settings[id];
    return Number.isFinite(value) ? Math.min(high, Math.max(low, value)) : base;
};

export function score(id, tuning = {}) {
    if (!Object.hasOwn(phrasing, id)) throw new RangeError('Unknown knock');
    const [pair, gap, power, pan, strength] = phrasing[id];
    const answer = pair + (gap - pair) * limits('wait', tuning.wait);
    const hits = [];
    const add = (kind, t, x, y, strength, pan, size = 1) =>
        hits.push({ kind, t: .08 + t, x, y, strength, pan, size });
    add('caller', 0, .397, .638, strength, pan - .1);
    add('caller', pair, .413, .668, strength * .85, pan - .075);
    add('answer', answer, .643, .562, power, pan + .13);
    if (id === 'chorus') {
        add('shutter', answer + .183, .282, .52, .53, -.67, .97);
        add('shutter', answer + .396, .618, .43, .64, .57, 1.11);
        add('shutter', answer + .554, .703, .69, .38, -.22, .89);
        add('shutter', answer + .848, .334, .48, .27, .83, 1.02);
    }
    return hits;
}

// District lane door and shutter geometry, in metres. The bars are treated
// as simple supports. Real boards, braces, hinges and their energy losses
// are more complex. Refer to Docs/ChronicleKnockSound.md for the assumptions.
export const leaf = { width: 1.058 - .061, span: (2.079 - .085) * .674 };
export const shutter = { width: 1.013 * .477, span: (1.227 - .067) * .674 };
const pi = Math.PI;
const along = 11.8e9, across = .082 * along, shear = .081 * along;
const density = 620, poisson = .35, correction = 1 - poisson ** 2 * across / along;

// Apply the sine-product modes directly to the orthotropic plate equation.
// The mixed fourth derivative has a factor of two. Mass per area is rho*h.
export function resonance(m, n, panel = leaf, thickness = .073) {
    const x = m * pi / panel.width, y = n * pi / panel.span;
    const mixed = poisson * across + 2 * shear * correction;
    const stiffness = (across * x ** 4 + 2 * mixed * (x * y) ** 2 + along * y ** 4) / correction;
    return thickness * Math.sqrt(stiffness / (12 * density)) / (2 * pi);
}

function respond(output, excitation, rate, hz, gain, decay) {
    if (hz >= rate * .42) return;
    const radius = Math.exp(-decay / rate), angle = 2 * pi * hz / rate;
    const a = 2 * radius * Math.cos(angle), b = radius ** 2;
    // Impulse response starts with sin(angle) and has unit sine amplitude.
    const inject = gain * Math.sin(angle);
    let now = 0, last = 0;
    const tail = Math.min(output.length, excitation.length + Math.ceil(rate * 9.5 / decay));
    for (let i = 0; i < tail; ++i) {
        const sample = a * now - b * last + (i < excitation.length ? inject * excitation[i] : 0);
        output[i] += sample;
        last = now;
        now = sample;
    }
}

function impact(hit, number, rate, tuning) {
    const far = hit.kind === 'shutter', inside = hit.kind === 'answer';
    const base = far ? shutter : leaf;
    const shape = { width: base.width * hit.size, span: base.span * hit.size };
    const h = limits('board', tuning.board) / 1000;
    const damp = limits('damping', tuning.damping);
    const wave = new Float32Array(Math.ceil(rate * .31));
    const length = far ? .00085 : inside ? .00168 : number ? .00112 : .00098;
    const impulse = new Float32Array(Math.max(4, Math.round(rate * length)));
    for (let i = 0; i < impulse.length; ++i) {
        impulse[i] = 2 / impulse.length * Math.sin(pi * i / impulse.length) ** 2;
    }
    // The grip has a slightly different centre on the second strike. Sum
    // low-order flexure at a fixed listening point on the other side.
    for (let m = 1; m <= 5; ++m) for (let n = 1; n <= 4; ++n) {
        const hz = resonance(m, n, shape, h);
        const drive = Math.sin(m * pi * hit.x) * Math.sin(n * pi * hit.y);
        const pickup = Math.sin(m * pi * .309) * Math.sin(n * pi * .629);
        const colour = (far ? 1.67 : 1) * 1.88 / (1 + (hz / 730) ** 1.16);
        const loss = (30 + .068 * hz) * damp * (far ? 1.36 : 1);
        respond(wave, impulse, rate, hz, drive * pickup * colour, loss);
    }

    // Short local creak of rough timber, then a lighter rattle from the ring.
    let seed = 1150 + number * 43;
    const grain = new Float32Array(Math.ceil(rate * .043));
    const knuckle = new Float32Array(Math.max(3, Math.round(rate * (inside ? .00073 : .00043))));
    const rattleAt = far ? .012 : .018 + number * .0017;
    let smooth = 0;
    const filter = 1 - Math.exp(-2 * pi * (inside ? 1240 : 4100) / rate);
    for (let i = 0; i < grain.length; ++i) {
        seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
        const r = seed / 2147483648 - 1;
        smooth += filter * (r - smooth);
        if (i < knuckle.length) knuckle[i] = 2 / knuckle.length * Math.sin(pi * i / knuckle.length) ** 2;
        const t = i / rate, tail = Math.max(0, t - rattleAt);
        const edge = (1 - Math.exp(-t * 8500)) * Math.exp(-t * (far ? 266 : 495));
        const ring = (1 - Math.exp(-tail * 4900)) * Math.exp(-tail * 410);
        wave[i] += (inside ? .26 : .57) * smooth * (edge + .48 * ring);
        grain[i] = (r - smooth) * (.25 * edge + .52 * ring) * Math.sqrt(48000 / rate);
    }
    respond(wave, knuckle, rate, 1160 / hit.size, inside ? .21 : .49, 248);
    respond(wave, knuckle, rate, 2026 / hit.size, inside ? .085 : .32, 410);
    if (!far) {
        respond(wave, grain, rate, 1717, inside ? .047 : .11, 93);
        respond(wave, grain, rate, 2614, inside ? .028 : .064, 114);
    }

    // DC block, leave the upper modes more muffled through the door, and
    // close the final few milliseconds even at the longest decay setting.
    let bass = 0;
    const filterLow = 1 - Math.exp(-2 * pi * 58 / rate);
    for (let i = 0; i < wave.length; ++i) {
        bass += filterLow * (wave[i] - bass);
        const tail = Math.min(1, (wave.length - i - 1) / (.012 * rate));
        wave[i] = (wave[i] - bass) * hit.strength * tail;
    }
    return wave;
}

// Early returns are deliberately sparse, at several plausible lane and yard
// distances. They are a stereo illustration, not a district acoustic bake.
const returns = [
    [.0074, -.77, .172], [.0131, .62, .137], [.0245, .31, -.093],
    [.0364, -.41, .079], [.0497, .87, .063], [.0716, -.59, .047],
    [.0953, .68, -.034], [.1332, -.72, .025], [.1659, .55, .016]
];

function place(channels, sound, rate, time, pan, gain) {
    const angle = (pan + 1) * pi / 4;
    const left = Math.cos(angle) * gain, right = Math.sin(angle) * gain;
    const start = Math.round(time * rate);
    for (let i = 0; i < sound.length; ++i) {
        channels[0][i + start] += left * sound[i];
        channels[1][i + start] += right * sound[i];
    }
}

export function renderKnock(id, rate, tuning = {}) {
    if (!Number.isInteger(rate) || rate < 8000 || rate > 384000) throw new RangeError('Unsupported sample rate');
    const hits = score(id, tuning);
    const frames = Math.ceil(rate * (hits.at(-1).t + .49));
    const channels = [new Float32Array(frames), new Float32Array(frames)];
    const space = limits('space', tuning.space);
    for (const [i, hit] of hits.entries()) {
        const wave = impact(hit, i, rate, tuning);
        place(channels, wave, rate, hit.t, hit.pan, 1);
        if (!space) continue;
        let dark = 0;
        const k = 1 - Math.exp(-2 * pi * 940 / rate);
        for (let j = 0; j < wave.length; ++j) {
            dark += k * (wave[j] - dark);
            wave[j] = dark;
        }
        for (const [delay, pan, amount] of returns) place(channels, wave, rate, hit.t + delay, pan, space * amount);
    }
    let peak = 0;
    for (const data of channels) for (let i = 0; i < frames; ++i) peak = Math.max(peak, Math.abs(data[i]));
    const level = Math.min(.157, .30 / peak);
    for (const data of channels) for (let i = 0; i < frames; ++i) data[i] *= level;
    return { hits, channels, frames, rate, peak: peak * level };
}

export function knockBuffer(context, id, tuning) {
    const { frames, rate, channels } = renderKnock(id, context.sampleRate, tuning);
    const out = context.createBuffer(2, frames, rate);
    channels.forEach((data, channel) => out.copyToChannel(data, channel));
    return out;
}

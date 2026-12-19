import { Foley, stereoBuffer } from '../Engine/foley.mjs';
import { taps, drops, waterCue } from './water-motion.mjs';

// Original study of two ceramic bodies. The lower shell on the right is
// deliberately overdamped. Keep the distinction even on one small speaker.
function clay(f, at, rough, pan, size = 1, force = 1) {
    f.rub(at, .019, 620, 5450, .29 * force, pan, pan, .06, .78);
    const damp = rough ? .145 : 1;
    for (const [hz, amplitude, decay] of [[586, .105, .165], [619, .057, .142], [1244, .046, .094],
        [1789, .043, .051], [2516, .037, .037], [3690, .028, .012]]) {
        f.ring(at, hz * size * (rough ? .93 : 1), force * amplitude, decay * damp, pan);
    }
    f.ring(at, 252 * size, .062 * force, .028, pan);
    if (rough) f.rub(at + .006, .043, 122, 1911, .23 * force, pan);
}

function slip(f, at, side, strength) {
    f.rub(at, .33, 374, 2970, .117 * strength, .13 * side, .48 * side);
    for (let i = 0; i < 12; i++) {
        const t = at + .014 * i + .0019 * i * i / 3;
        const k = (.42 + .58 * f.random()) * strength;
        f.rub(t, .04, 840, 3470, .09 * k, .35 * side);
        f.ring(t, 420 - 13 * i + f.random() * 28, .026 * k, .023, .37 * side);
    }
}

// The rising, hollow partial follows a drop striking water over a brief
// impact. A soft mode below it lets the shallow receiving basin answer.
function drop(f, at, hz, force, pan) {
    f.rub(at, .013, 932, 5250, .23 * force, pan, pan, .12, .8);
    f.ring(at, 497, .045 * force, .026, pan);
    f.ring(at + .002, 1567, .019 * force, .039, pan);
    const index = Math.round((at + .002) * f.rate);
    const left = Math.sqrt(.5 - .5 * pan) * .112 * force;
    const right = Math.sqrt(.5 + .5 * pan) * .112 * force;
    const w = 2 * Math.PI * Math.min(hz, f.rate * .275);
    for (let i = 0; i < .071 * f.rate && i + index < f.left.length; i++) {
        const t = i / f.rate;
        const sample = Math.sin(w * (t + 2.34 * t * t)) * Math.exp(-105 * t) * Math.min(1, 1330 * t);
        f.left[i + index] += sample * left;
        f.right[i + index] += sample * right;
    }
}

function fill(f) {
    f.rub(.24, 1.76, 206, 1815, .099, -.17, .02, .07, .13);
    f.rub(.31, 1.69, 1746, 5800, .068, -.08, .03, .12, .2);
    for (let at = .32; at < 1.91; at += .009 + .018 * f.random()) {
        const u = (at - .32) / 1.6;
        const pan = -.07 + .17 * f.random();
        const force = (.17 + .45 * f.random()) * (1 - .41 * u);
        // Increasing pitch from the shrinking air space, with irregular
        // little splashes between impacts. No sustained loop.
        f.ring(at, 431 + 364 * u + 34 * f.random(), .067 * force, .016, pan);
        drop(f, at, (1 + .41 * u) * (613 + 1082 * f.random()), force, pan);
    }
    drop(f, 2.073, 1866, .57, .03);
    f.ring(2.18, 241, .054, .037, .06);
    f.rub(2.164, .19, 133, 2579, .092, .1, .02);
}

export function waterTake(input, rate = 48000) {
    const cue = waterCue(input?.kind, input?.hand);
    if (!cue) throw new RangeError('Unknown water cue');
    const f = new Foley(rate, cue.duration, 115021);
    switch (cue.kind) {
        case 'arch':
            // The incomplete sentence is written. Let the rim and answering
            // cup establish the two distinct positions under the arcade.
            f.rub(.05, .57, 179, 1396, .06, -.47, -.2);
            clay(f, .8, false, -.39, .82, .53);
            clay(f, .842, true, -.16, 1.18, .49);
            clay(f, 1.51, false, .57, 1.78, .67);
            f.rub(1.84, .29, 180, 3022, .071, .61, .43);
            break;
        case 'tap':
            clay(f, taps[0], false, -.51);
            clay(f, taps[1], true, .51);
            break;
        case 'look':
            slip(f, .21, -1, .86);
            slip(f, .85, 1, .94);
            f.rub(1.19, .42, 570, 3320, .106, .41, .34);
            break;
        case 'lift': {
            const side = cue.leaks ? -1 : 1;
            slip(f, .25, side, .87);
            f.rub(.61, .47, 147, 1730, .153, .2 * side, -.43 * side, .44);
            if (cue.leaks) drops.forEach((at, i) => drop(f, at, [1490, 1285, 1731][i], [1, .81, .93][i], .41));
            f.rub(2, .54, 183, 1350, .113, -.41 * side, .2 * side);
            slip(f, 2.26, side, .57);
            f.ring(2.57, 248, .053, .037, .07);
            break;
        }
        case 'pour': fill(f); break;
    }
    return f.finish({ room: cue.kind === 'arch' ? .22 : .107, peak: .22 });
}

export function waterBuffer(ctx, cue) {
    return stereoBuffer(ctx, waterTake(cue, ctx.sampleRate));
}

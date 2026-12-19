// Original synthesis for the measured partners in Characters/drill.py.
// Geometry is in metres. Times are seconds. See ChronicleStaffSound.md
// for evidence, approximations and why the heavy bind has a short tick.
import { Foley, stereoBuffer } from './foley.mjs';

export const contact = Object.freeze({
    light: Object.freeze([.493525, -.431091]),
    heavy: Object.freeze([.506141, -.451978])
});

const length = 1.60, diameter = .032, front = .50, rear = front - .255;
const tau = 2 * Math.PI;
const bending = diameter / 4 * Math.sqrt(12.31e9 / 680);
const limit = (n, fallback, a, b) => Number.isFinite(n) ? Math.max(a, Math.min(b, n)) : fallback;

// Free-free slender beam, using the nominal diameter of the grips. The
// taper, wraps and hands affect real notes. We use the two palm positions
// to damp the modes, keeping a small difference between the two stocks.
function bendingMode(i) {
    const beta = [4.730040745, 7.853204624, 10.995607838, 14.137165491][i] ?? (i + 1.5) * Math.PI;
    const hz = bending * (beta / length) ** 2 / tau;
    const correction = (Math.cos(beta) - Math.sin(beta) - Math.exp(-beta)) / (Math.sinh(beta) - Math.sin(beta));
    const shape = position => {
        const k = beta * Math.min(position, length - position) / length;
        const sign = i % 2 && position > length / 2 ? -1 : 1;
        return sign * .5 * (Math.cos(k) - Math.sin(k) + Math.exp(-k) +
            correction * (Math.sin(k) + Math.sinh(k)));
    };
    const grip = shape(front) ** 2 + shape(rear) ** 2;
    return { shape, hz, grip };
}

const modes = Array.from({ length: 15 }, (_, i) => bendingMode(i));

// Relative spectrum of one half-sine impulse. Replace the removable
// singularity at a half-period by its limiting value.
function impulse(hz, seconds) {
    const ratio = 2 * hz * seconds;
    return Math.abs(ratio - 1) < .000001 ? Math.PI / 4 :
        Math.abs(Math.cos(Math.PI * .5 * ratio) / (1 - ratio * ratio));
}

export function ashModes(position, pulse, actor) {
    if (!Number.isFinite(position) || position < -.5 || position > 1.1 ||
        !Number.isFinite(pulse) || pulse <= 0) throw RangeError('Invalid staff contact');
    const scale = actor === 'leon' ? .991 : 1.004;
    return modes.map(({ shape, hz, grip }) => {
        const f = scale * hz;
        const motion = shape(front + position);
        const amplitude = impulse(f, pulse) * motion * (f * f / (f * f + 335 ** 2)) / (1 + .54 * grip);
        const decay = .126 / (1 + 2.25 * grip + .00091 * f);
        return { hz: f, amplitude, decay };
    });
}

export function staffScore(event, variant = 0) {
    const { actor, kind, heavy, first, direction } = event;
    if (!['lift', 'step', 'wood', 'linen', 'air'].includes(kind) || !['player', 'leon'].includes(actor))
        throw RangeError('Unknown staff action');
    const enemy = actor === 'leon';
    const gap = limit(event.gap, 1.54, 1, 3.2);
    const normal = kind === 'step' ? .44 : heavy ? .60 : .32;
    // The timing viewer can stretch a heavy lift to 6 s at one tenth speed.
    const wind = limit(event.wind > 0 ? event.wind : null, normal, normal * .8, normal * 10);
    const at = limit(event.pan, enemy ? .45 : -.45, -1, 1);
    const sleeve = kind === 'linen', bind = kind === 'wood', miss = kind === 'air';
    // The host projects the attacker. The sleeve is on the other partner.
    // In first person, the leading hand crosses the eye line only slightly.
    const flip = enemy ? -1 : 1;
    const pan = first ? (sleeve ? .16 : bind ? .18 : .07) * flip :
        at * (sleeve ? -.58 : bind ? -.27 : miss ? .19 : .71);
    const range = !first ? Math.hypot(2.06, gap * .58) :
        kind === 'step' ? Math.hypot(enemy ? gap : .25, 1.48) :
        sleeve ? (enemy ? .52 : gap - .17) : bind ? (enemy ? gap - .90 : 1.07) :
        miss ? (enemy ? gap - 1.02 : 1.28) : enemy ? gap : .45;
    const gain = Math.min(1, 1.12 / (.90 + .34 * Math.max(.28, range)));
    const seed = (Math.trunc(variant) & 65535) + (enemy ? 163 : 1) + (heavy ? 223 : 0);
    return { kind, actor, enemy, heavy: !!heavy, first: !!first, forward: direction !== -1, wind,
        pan, gain, seed: seed * 0x1c679, gap };
}

function stock(take, actor, point, pulse, at, pan, force, cloth = false) {
    const struck = point + (take.random() - .5) * .0028;
    const modes = ashModes(struck, pulse, actor);
    const scale = force / Math.sqrt(modes.reduce((s, n) => s + n.amplitude ** 2, 0));
    for (const n of modes)
        take.ring(at, n.hz, n.amplitude * scale, n.decay * (cloth ? .48 : 1), pan, pulse);
}

function bind(take, { actor, heavy, enemy, pan }) {
    const [swing, cover] = contact[heavy ? 'heavy' : 'light'];
    const at = .003, spread = enemy ? -.085 : .085;
    const hard = heavy ? .00019 : .00027;
    stock(take, actor, swing, hard, at, pan + spread, .143);
    stock(take, enemy ? 'player' : 'leon', cover, hard * 1.2, at + .00045, pan - spread, .128);
    take.rub(at, .017, 490, 6750, .29, pan, pan, .029, .92);
    take.rub(at + .007, heavy ? .106 : .063, 290, 2740, .116, pan, pan - spread, .07, .8);
    if (heavy) {
        // The crossing shifts to the edge of the worn ferrule. No long ring.
        take.ring(at + .0002, 3847, .073, .0078, pan - spread, .0003);
        take.ring(at + .0006, 5363, -.031, .0057, pan - spread, .0003);
        take.rub(at + .023, .018, 1260, 6060, .119, pan, pan, .05, .84);
    }
}

function sleeve(take, { actor, enemy, heavy, pan }) {
    const at = .0028;
    stock(take, actor, enemy ? .696 : .682, .0036, at, pan, .071, true);
    // A broad contact through folds of cloth, followed by the sleeve moving.
    take.rub(at, .079, 105, 845, .61, pan, pan, .056, .89);
    take.rub(at + .004, .031, 620, 3650, .078, pan, pan, .094, .82);
    take.rub(at + .026, heavy ? .176 : .123, 308, 1890, .124, pan, pan + .09, .22, .72);
    take.ring(at, 119, .091, .023, pan, .0037);
    take.ring(at + .001, 226, -.049, .017, pan, .0037);
}

function sole(take, at, pan, force) {
    const pitch = .961 + .078 * take.random();
    take.ring(at, 137 * pitch, .051 * force, .034, pan, .0036);
    take.ring(at + .002, 328 * pitch, .045 * force, .016, pan, .003);
    take.rub(at, .057, 118, 1023, .47 * force, pan, pan, .076, .82);
    take.rub(at + .011, .029, 785, 3800, .127 * force, pan, pan, .13, .78);
}

function shuffle(take, { forward, wind, pan }) {
    // The reverse player take samples the same two heel plants backwards.
    for (const [land, side] of [[.487, 1], [.985, -1]]) {
        const x = pan + side * (forward ? .112 : -.112);
        const strength = (land < .5 ? 1 : .81) * (forward ? 1 : .94);
        take.rub((land - .45) * wind, wind * .19, 430, 3690, strength * .083, x, x, .13, .68);
        const scuff = Math.min(.088, wind * .135);
        take.rub(land * wind - scuff, scuff, 215, 3120, strength * .162, x, x, .44, .41);
        sole(take, land * wind, x, strength);
    }
}

function lift(take, { heavy, enemy, wind, pan }) {
    const side = enemy ? -1 : 1;
    const speed = Math.sqrt((heavy ? .60 : .32) / wind);
    take.rub(.012, .57 * wind, 340, 2360, .085 * speed, pan, pan + side * .07, .18, .58);
    take.rub(.23 * wind, .26 * wind, 710, 3725, .051 * speed, pan + side * .09, pan, .28, .68);
    const rush = (heavy ? .32 : .48) * wind;
    take.rub(wind - rush, rush, 135, 1200, .27 * speed, pan + side * .17, pan, .77, .19);
    take.rub(wind - rush * .67, rush * .67, 860, 2860, .11 * speed, pan + side * .12, pan, .62, .27);
    sole(take, (heavy ? .532 / .60 : .258 / .32) * wind, pan + side * .06, .41);
}

function miss(take, { heavy, enemy, pan }) {
    const to = pan + (enemy ? .23 : -.23);
    take.rub(0, heavy ? .161 : .128, 86, 902, .32, pan, to, .12, .75);
    take.rub(0, .083, 602, 2490, .091, pan, to, .14, .76);
    take.rub(.065, .152, 455, 3310, .059, to, pan, .23, .73);
}

const strokes = { wood: bind, linen: sleeve, step: shuffle, lift, air: miss };
const peak = { wood: .242, linen: .184, step: .148, lift: .107, air: .112 };

export function staffTake(event, rate = 48000, variant = 0) {
    const score = staffScore(event, variant);
    const { kind, wind, seed, heavy, gain } = score;
    const seconds = kind === 'step' ? wind + .144 : kind === 'lift' ? wind :
        kind === 'wood' ? .39 : kind === 'linen' ? .262 : .278;
    const take = new Foley(rate, seconds, seed);
    strokes[kind](take, score);
    const force = heavy && kind !== 'step' ? 1.14 : 1;
    const out = take.finish({ room: .11, peak: peak[kind] });
    for (let i = 0; i < out.left.length; i++) {
        out.left[i] *= gain * force;
        out.right[i] *= gain * force;
    }
    return out;
}

export function staffBuffer(ctx, event, variant) {
    return stereoBuffer(ctx, staffTake(event, ctx.sampleRate, variant));
}

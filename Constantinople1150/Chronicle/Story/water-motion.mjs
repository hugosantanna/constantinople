// Model coordinates put the right handle at +X. A positive rotation raises
// that side. Keep cues as data so muted play, the editor and the street agree.
import { t } from './water-lines.mjs';

const lengths = { arch: 2.7, tap: 2.25, look: 2.1, lift: 2.8, pour: 2.55 };
export const taps = Object.freeze([.35, 1.21]);
export const drops = Object.freeze([1.20, 1.38, 1.75]);

export function waterCue(kind, hand = null) {
    if (!Object.hasOwn(lengths, kind) || typeof kind !== 'string' ||
        (kind === 'lift' ? !['left', 'right'].includes(hand) : hand !== null)) return null;
    return Object.freeze({ kind, hand, duration: lengths[kind], leaks: hand === 'left' });
}

const words = {
    voice: t('“…before she saw.”', '“…antes que ela visse.”'),
    rim: t('Clay on clay, under the arch', 'Barro contra barro, sob o arco'),
    arch: t('A higher note, from the passage', 'Um som mais agudo, vindo da passagem'),
    left: t('Left · a clear ringing sound', 'Esquerda · um som que ressoa'),
    right: t('Right · a short, dull knock', 'Direita · um toque surdo e breve'),
    rope: t('Both knots are dry', 'Os dois nós estão secos'),
    mark: t('A wet line beneath the right handle', 'Um risco molhado sob a alça direita'),
    rightUp: t('Right up · water against the left side', 'Direita para cima · água à esquerda'),
    leftUp: t('Left up · water against the right side', 'Esquerda para cima · água à direita'),
    wet: t('Three drops below the right handle', 'Três gotas sob a alça direita'),
    dry: t('The basin stays dry', 'A bacia continua seca'),
    pour: t('Fresh water hits the cup', 'Água fresca bate na caneca'),
    filled: t('Water stills at the mark', 'A água se acalma no risco')
};

function smooth(x, a, b) {
    if (x <= a) return 0;
    if (x >= b) return 1;
    const u = (x - a) / (b - a);
    return u * u * (3 - 2 * u);
}

function pulse(x, at, tail) {
    return x < at ? 0 : 1 - smooth(x, at, at + tail);
}

// Fill 1 is the level just below the upper handle joins. Cup 1 is its mark,
// just below the lip. The cup is filled at the spout, never from the basin.
export function waterBeat(cue, seconds) {
    const beat = { lift: 0, tilt: 0, fill: 1, leak: 0, cup: 0, tapLeft: 0, tapRight: 0,
        light: 0, stream: 0, caption: null };
    if (!cue || !Number.isFinite(seconds) || seconds < 0) return beat;
    const x = seconds;
    switch (cue.kind) {
        case 'arch':
            beat.caption = x < .8 ? words.voice : x < 1.51 ? words.rim : words.arch;
            break;
        case 'tap':
            beat.tapLeft = pulse(x, taps[0], .52);
            beat.tapRight = pulse(x, taps[1], .23);
            if (x >= taps[0]) beat.caption = x < taps[1] ? words.left : words.right;
            break;
        case 'look':
            beat.light = smooth(x, .34, 1.13) * (1 - smooth(x, 1.72, 2.1));
            beat.caption = x < .85 ? words.rope : words.mark;
            break;
        case 'lift': {
            if (!['left', 'right'].includes(cue.hand)) return beat;
            const wet = cue.hand === 'left';
            beat.lift = smooth(x, .25, .95) * (1 - smooth(x, 2, 2.65));
            beat.tilt = (wet ? -.18 : .18) * smooth(x, .65, 1.2) * (1 - smooth(x, 2, 2.5));
            if (wet) for (const at of drops) {
                beat.leak = Math.max(beat.leak, pulse(x, at, .16));
                beat.fill -= .002 * smooth(x, at, at + .1);
            }
            if (x >= .25) beat.caption = x < 1.2 ? (wet ? words.leftUp : words.rightUp) : wet ? words.wet : words.dry;
            break;
        }
        case 'pour':
            beat.cup = smooth(x, .32, 1.97);
            beat.stream = smooth(x, .24, .47) * (1 - smooth(x, 1.77, 2));
            if (x >= .24) beat.caption = x < 1.97 ? words.pour : words.filled;
            break;
    }
    if (x >= lengths[cue.kind]) beat.caption = null;
    return beat;
}

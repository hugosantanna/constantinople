import { Foley, edge, stereoBuffer } from './foley.mjs';
import { fromLeft } from './loom-repair.mjs';
import { loomTimes } from './loom-sound.mjs';

const tail = { find: .11, lift: .13, pass: .14, beat: .25, mark: .12 };

// A short bar and the larger frame it rests against. Shorter high modes
// disappear fast into the cloth. These are chosen colours for the teaching
// frame, not measurements of an excavated loom.
function wood(take, at, pan, force, pitch = 1) {
    const tune = pitch * (.982 + .036 * take.random());
    for (const [hz, weight, decay] of [
        [146, .86, .044], [314, .67, .033], [762, -.42, .021],
        [1043, .31, .012], [1932, -.17, .007], [3174, .11, .005]
    ]) take.ring(at, hz * tune, force * weight, decay, pan);
    take.rub(at, .024, 590, 5360, force * 1.2, pan, pan, .034, .91);
}

function yarn(take, at, pan, force, hz) {
    const f = hz * (.91 + .18 * take.random());
    take.ring(at, f, force, .022, pan, .0025);
    take.ring(at, f * 2.047, -.34 * force, .014, pan, .0018);
    take.rub(at, .018, 1450, 6540, force * 1.96, pan, pan, .04, .85);
}

// The shuttle crosses 24 separate groups at the same smooth travel rate
// used in drawFrame. Find the time for each spatial crossing once.
const crossings = Array.from({ length: 24 }, (_, i) => {
    const x = (140 + 20 * (i + .5) - 86) / (760 - 172);
    let a = 0, b = 1;
    for (let n = 0; n < 15; n++) {
        const mid = (a + b) * .5;
        if (edge(mid) < x) a = mid;
        else b = mid;
    }
    return (a + b) * .5;
});

export function loomTake(event, rate = 48000) {
    const { verb, row, offset = 0, still = false } = event;
    if (!Object.hasOwn(tail, verb) || !Number.isInteger(row) || row < 19 || row > 23 ||
        !Number.isFinite(offset) || offset < 0 || offset > 1) throw RangeError('Invalid loom gesture');
    const length = loomTimes[verb] / 1000 * (still ? .56 : 1);
    const take = new Foley(rate, length + tail[verb], 31337 * row + 9376 * length);
    const side = fromLeft(row) ? 1 : -1;
    const width = still ? .24 : .61;
    const start = Math.max(0, length * offset - .004);
    switch (verb) {
        case 'find': {
            const rows = 24 - row;
            for (let i = 0; i < rows; i++) {
                const t = (length - .038) * i / rows;
                const x = (i % 2 ? -1 : 1) * width;
                take.rub(t, .98 * length / rows, 510, 4260, .157, x, -x, .18, .48);
                yarn(take, t + .01, x, .024, 450 - 28 * i);
            }
            wood(take, length, -.21, .049, 1.23);
            break;
        }
        case 'lift':
            take.rub(.002, length, 340, 2620, .104, -side * .11, side * .14);
            for (let i = 0; i < 12; i++) {
                yarn(take, (.22 + .61 * take.random()) * length,
                    width * (i - 5.5) / 6, .018, 392 + 18 * (i % 5));
            }
            wood(take, .92 * length, side * .15, .058, 1.49);
            break;
        case 'pass':
            wood(take, .007, -width * side, .043, 1.39);
            take.rub(0, length, 260, 2290, .169, -width * side, width * side, .32, .33);
            for (const t of crossings) {
                const pan = width * side * (2 * edge(t) - 1);
                const speed = 4 * t * (1 - t);
                take.rub(t * length, .02, 1100, 5740, speed * (.059 + .064 * take.random()), pan, pan, .21, .6);
                take.ring(t * length, 522 + 103 * take.random(), speed * .008, .012, pan);
            }
            wood(take, length, width * side, .087, 1.33);
            break;
        case 'mark':
            take.rub(0, length, 730, 4810, .112, -.32, -.08);
            yarn(take, length * .81, -.08, .037, 597);
            break;
        case 'beat':
            take.rub(.002, length, 350, 2730, .141, side * .085, 0, .29, .17);
            wood(take, length, -.09, .165, .87);
            wood(take, length + .008, .27, .061, 1.06);
            for (let i = 0; i < 12; i++)
                yarn(take, length + .006 + .018 * take.random(), width * (i - 5.5) / 6, .012, 273 + 13 * i);
            if (row === 23) {
                // The last few taut threads relax into the new edge.
                take.rub(length + .04, .128, 220, 2620, .09, -.31, .15);
                yarn(take, length + .105, .15, .024, 307);
            }
            break;
    }
    return take.finish({ peak: .23, room: .095, start });
}

export function loomBuffer(ctx, event) {
    return stereoBuffer(ctx, loomTake(event, ctx.sampleRate));
}

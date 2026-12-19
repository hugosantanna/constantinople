// Pure, metric-independent street score. The campaign and rehearsal stage
// can ask for precisely the same pass without instantiating a player or story.
const beats = ['pause', 'cross', 'echo'];
const hands = ['maria', 'petros', 'leon'];

export function makeDispatch(seed = 1, to = 'milion', plan = 'decoy', helper = null, round = 1) {
    if (!Number.isInteger(seed) || seed < 0 || seed > 0xffffffff ||
        !['milion', 'well'].includes(to) || !['decoy', 'plain', 'relay'].includes(plan) ||
        (helper !== null && !hands.includes(helper)) || !Number.isSafeInteger(round) || round < 1)
        throw new RangeError('Invalid courier score');

    // Keep spacing and traffic stable while trying a different loadout. Each
    // round rotates the leading beat, with a slightly different point of entry.
    let n = (seed ^ Math.imul(round, 0x9e3779b9) ^ (to === 'well' ? 0x5252 : 0x7171)) >>> 0;
    const next = () => {
        n = (Math.imul(n, 1664525) + 1013904223) >>> 0;
        return n / 0x100000000;
    };
    const start = ((seed % 3) + ((round - 1) % 3)) % 3;
    const side = next() < .5 ? -1 : 1;
    const gates = [.22, .50, .78].map((position, i) => ({
        at: Math.round((position + .06 * (next() - .5)) * 1000) / 1000,
        side: i === 1 ? -side : side,
        rhythm: beats[(start + i) % 3],
        phase: Math.floor(next() * 1000) / 1000
    }));
    return {
        kind: 'courier', round, seed, from: 'irene', to, rhythm: gates[0].rhythm, gates, plan,
        decoys: plan === 'decoy' ? 2 : plan === 'relay' ? 1 : 0,
        helper: plan === 'relay' ? helper : null,
        grace: plan === 'plain' ? .55 : plan === 'relay' ? .2 : 0
    };
}

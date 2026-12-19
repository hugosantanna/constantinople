// Compact, periodic interlacing drafts. The draft carries no executable code,
// filesystem paths or pixel data. Picks are numbered from the bottom up.
export const THREADS = 24;
export const FIBRES = Object.freeze(['linen', 'wool', 'silk']);
const n = THREADS;
const repeat = s => s.repeat(n / s.length);
const straight = repeat('0123');
const point = repeat('012321');
const ground = repeat('5a');

const samples = {
    bench: ['linen', 9, straight, ground, '002011111111111111110200', '000010000002200000010000'],
    quay: ['wool', 12, straight, repeat('36c9'), repeat('110011112222'), repeat('000011113333')],
    steps: ['linen', 7, straight, repeat('36c9c6'), repeat('222200'), repeat('1333')],
    eyes: ['silk', 4, point, repeat('36c9c6'), repeat('111101'), repeat('222322')],
    dusk: ['silk', 5, point, repeat('36c9'), repeat('333332'), repeat('1011')],
    checks: ['wool', 15, straight, ground, repeat('001121110033'), repeat('001121110033')]
};

export const PATTERNS = Object.freeze(Object.keys(samples));
export const DYES = Object.freeze({
    strait: Object.freeze(['#d6ba87', '#254965', '#c48a32', '#8c3a30']),
    madder: Object.freeze(['#ead6b0', '#863834', '#c9783a', '#44354b']),
    myrtle: Object.freeze(['#ddd0a1', '#1c5153', '#a49546', '#476646']),
    smoke: Object.freeze(['#dacdae', '#362f36', '#937b68', '#575963'])
});

export function sampleDraft(id = 'bench', dyes = 'strait') {
    if (!Object.hasOwn(samples, id) || !Object.hasOwn(DYES, dyes)) throw RangeError('Unknown swatch');
    const [fibre, pitch, groups, lifts, warp, weft] = samples[id];
    return readDraft({ v: 1, fibre, pitch, relief: 100, seed: 1150, palette: DYES[dyes], warp, weft, groups, lifts });
}

const string = (s, re) => typeof s === 'string' && re.test(s);
const whole = (x, min, max) => Number.isInteger(x) && x >= min && x <= max;
const four = s => string(s, /^[0-3]{24}$/);

export function readDraft(d) {
    if (typeof d === 'string') {
        if (d.length > 4096) throw RangeError('Oversize draft');
        d = JSON.parse(d);
    }
    if (!d || typeof d !== 'object' || Array.isArray(d) || Object.keys(d).length !== 10 ||
        d.v !== 1 || !FIBRES.includes(d.fibre) || !whole(d.pitch, 2, 30) || !whole(d.relief, 20, 150) ||
        !whole(d.seed, 0, 65535) || !four(d.warp) || !four(d.weft) || !four(d.groups) ||
        !string(d.lifts, /^[0-9a-f]{24}$/) || !Array.isArray(d.palette) || d.palette.length !== 4 ||
        !Array.from(d.palette).every(s => string(s, /^#[0-9a-f]{6}$/i))) throw TypeError('Invalid draft');
    return Object.freeze({
        v: 1, fibre: d.fibre, pitch: d.pitch, relief: d.relief, seed: d.seed,
        palette: Object.freeze(d.palette.map(s => s.toLowerCase())),
        warp: d.warp, weft: d.weft, groups: d.groups, lifts: d.lifts
    });
}

// One letter encodes the set of raised groups for this pass. In the editor,
// pulling a group moves every warp on that cord, not only the selected cell.
export function editThread(d, field, index, value) {
    if (!['groups', 'warp', 'weft', 'lifts'].includes(field) || !whole(index, 0, n - 1) ||
        !whole(value, 0, field === 'lifts' ? 15 : 3)) throw RangeError('Thread outside repeat');
    const old = d[field];
    return readDraft({ ...d, [field]: old.slice(0, index) + value.toString(16) + old.slice(index + 1) });
}

export function raised(d, x, y) {
    return Boolean(parseInt(d.lifts[y], 16) & (1 << Number(d.groups[x])));
}

// Include floats crossing the tile boundary. A long float is a design warning.
// An entire unbound row or column cannot be packed as a woven material.
export function binding(d) {
    const free = [];
    let longest = 0, span = null;
    for (const axis of ['warp', 'weft']) for (let line = 0; line < n; line++) {
        const lifted = j => axis === 'warp' ? raised(d, line, j % n) : raised(d, j % n, line);
        let start = 0, previous = lifted(0);
        while (start < n && lifted(start) === previous) start++;
        if (start === n) {
            free.push({ axis, line });
            start = 0;
        }
        for (let j = 0; j < n;) {
            const offset = start + j;
            const over = lifted(offset);
            let length = 1;
            while (j + length < n && lifted(offset + length) === over) length++;
            if (length > longest) {
                longest = length;
                span = { axis, line, start: offset % n, length, face: axis === 'warp' ? over : !over };
            }
            j += length;
        }
    }
    return { bound: free.length === 0, free, longest, span };
}

// Last-resort plain binding retains the artist's complete set of colour stripes.
export function rebind(d) {
    return readDraft({ ...d, groups: straight, lifts: ground });
}

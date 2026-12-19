// A disposable campaign supplies the same Milion arrival, surrounding
// residents, avoidance, acceleration and ground as walking in the district.
import { bearing, clamp, distance } from '../Engine/ground.mjs';
import { clerkAt, QuayWalk, surveyQuay, visibility, watchRanges, watchRules } from './quay-route.mjs';
import { cues } from './quay-data.mjs';

export const hz = 30;
export const presets = {
    steady: { wait: 16, gap: 10.8 },
    close: { wait: 16, gap: 6 },
    late: { wait: 33, gap: 10.8 }
};
export const strideRanges = { wait: [0, 45, .5], gap: [3, 18, .1] };
const cueNames = Object.keys(cues);
const count = 7; // player x/y/z/heading, recognition, loss of contact, cue index
const columns = Object.keys(watchRanges);

export function verifyStride(input) {
    if (!input || Object.keys(input).length !== 2) throw new RangeError('Incomplete walk');
    for (const [key, [lo, hi]] of Object.entries(strideRanges)) {
        const n = input[key];
        if (!Number.isFinite(n) || n < lo || n > hi) throw new RangeError('Invalid ' + key);
    }
    return { wait: input.wait, gap: input.gap };
}

export function settings(route) {
    return Object.fromEntries(columns.map(k => [k, k === 'pace' ? route.pace : route.rules[k]]));
}

export function exportRun(route, runs, selected = 'test') {
    const cases = Object.entries(runs).map(([strategy, r]) => ({
        strategy, ...r.stride, result: r.result, seconds: +(r.end / hz).toFixed(3),
        exposure: +r.seen.toFixed(3), lost: +r.lost.toFixed(3)
    }));
    return { chapter: 'crooked-mast', version: 1, survey: route.key, tuning: settings(route), stride: runs[selected].stride, cases };
}

export function importRun(record) {
    const { tuning, stride } = record ?? {};
    if (record?.chapter !== 'crooked-mast' || record.version !== 1 ||
        !columns.every(k => Object.hasOwn(tuning ?? {}, k))) throw new TypeError('Unknown rehearsal');
    watchRules(tuning);
    // Never trust a result, path or asset reference from a file.
    return { tuning: { ...tuning }, stride: verifyStride(stride) };
}

export function survey(c, tuning) {
    if (!c.travel(c.sites.milion)) return null;
    return surveyQuay({ ground: c.ground, routes: c.data.routes, street: c.street, tuning });
}

export function playbackRoute({ legs, looks, rules, home, start, length, pace, duration, key }) {
    return { legs, looks, rules, home, start, length, pace, duration, key };
}

// Crop only the drawing sent to the main thread. Movement always uses the
// entire collision field. Exact grid values keep traces in both views equal.
export function drawing(route) {
    const { ground: g } = route;
    const points = [route.start, route.home, ...route.legs.map(p => p.to)];
    const axis = name => points.map(p => (p[name] - g.config[name]) / g.step);
    const bounds = ['x', 'y'].map(key => [Math.min(...axis(key)), Math.max(...axis(key))]);
    const side = Math.ceil(Math.max(...bounds.map(([a, b]) => b - a)) + 22 / g.step);
    const width = side * 2, height = Math.ceil(side * 1.46);
    const [x, y] = bounds.map(([a, b], i) => Math.floor((a + b - (i ? height : width)) / 2));
    const field = new Int16Array(width * height);
    for (let j = 0; j < height; j++) for (let i = 0; i < width; i++) field[width * j + i] = g.sample(x + i, y + j);
    return { config: { x: g.config.x + x * g.step, y: g.config.y + y * g.step,
        width, height, step: g.step, blocked: g.config.blocked }, field };
}

export function frame(route, run, index) {
    const tick = clamp(Math.round(index), 0, run.end), k = count * tick;
    const read = i => run.frames[k + i];
    const player = { x: read(0), y: read(1), z: read(2), a: read(3) };
    const clerk = clerkAt(route, tick / hz);
    return { tick, player, clerk, ...visibility(route, clerk, player),
        exposure: read(4), lost: read(5), cue: cueNames[read(6)], result: tick === run.end ? run.result : null };
}

export function intervals(route, run) {
    const ranges = [];
    for (let i = 0; i <= run.end; i++) {
        const look = route.looks.find(p => i / hz >= p.when - route.rules.tell && i / hz < p.until);
        const phase = run.frames[i * count + 4] > 0 ? 'seen' : run.frames[i * count + 5] > 0 ? 'lost' :
            !look ? 'clear' : i / hz < look.when ? 'warn' : 'turn';
        if (ranges.at(-1)?.phase !== phase) ranges.push({ phase, start: i, end: i });
        ranges.at(-1).end = i + 1;
    }
    return ranges;
}

// The same simple walker can be run against each proposal. It aims for the
// cart once, then follows the alley. It does not teleport through corners or
// use the sight cone to make good decisions. A poor approach really can fail.
export function simulate(c, route, stride) {
    const { wait, gap } = verifyStride(stride);
    const cart = route.looks[0].length;
    const toCart = c.ground.path(c.player, route.legs.find(leg => leg.end === cart).to);
    if (!toCart?.length) throw new Error('The cart is unreachable');
    const path = [...toCart.slice(1), ...route.legs.filter(l => l.start >= cart).map(l => l.to)];
    const max = Math.ceil(hz * (route.duration + route.rules.settle + 1));
    const frames = new Float64Array(max * count);
    let seen = 0, lost = 0, head = 0, tick = 0, result = null;
    const walk = new QuayWalk(route);
    walk.begin();
    const save = (info) => {
        const { x, y, z, a } = c.player;
        seen = Math.max(seen, info.exposure);
        lost = Math.max(lost, info.lost);
        frames.set([x, y, z, a, info.exposure, info.lost, cueNames.indexOf(info.cue)], tick * count);
    };
    for (; tick < max - 1; tick++) {
        const now = walk.view(c.player);
        save(now);
        if (head < path.length - 1 && distance(c.player, path[head]) < .23) head++;
        c.view.a = bearing(c.player, path[head]);
        const ahead = walk.live.time > wait && now.gap > gap ? 1 : 0;
        result = walk.step(1 / hz, c.player);
        if (result) {
            tick++;
            save({ ...now, exposure: result === 'caught' ? 1 : now.exposure,
                lost: result === 'lost' && now.slipping ? 1 : now.lost });
            break;
        }
        c.time += 1 / hz;
        c.street.advance(1 / hz, c);
        c.movePlayer(1 / hz, { ahead });
    }
    if (!result) throw new Error('Unexpected pursuit timeout');
    return { stride: { wait, gap }, result, end: tick, seen, lost, frames: frames.slice(0, (tick + 1) * count) };
}

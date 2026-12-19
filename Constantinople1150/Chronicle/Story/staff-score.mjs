// A score is made by the same 100 Hz lesson as the street. This file has
// no DOM, actor loader, save slots or external dependencies.
import { Lesson } from '../Engine/lesson.mjs';
import { blow, mark, pairAt, stride, timings } from '../Engine/measure.mjs';
import { staffTake } from '../Engine/staff-voice.mjs';

export const actions = ['wood', 'linen', 'air', 'advance', 'retreat', 'lesson'];
export const preset = (kind = 'wood') =>
    ({ kind, actor: 'player', weight: 'light', first: false, speed: 1, pan: -.48 });
const valid = (n, a, b) => Number.isFinite(n) && n >= a && n <= b;
const check = ok => { if (!ok) throw RangeError('Invalid staff take'); };
const single = kind => ['wood', 'linen', 'air'].includes(kind);

export function settings(value) {
    check(value && typeof value === 'object' && !Array.isArray(value));
    const { kind, actor, weight, first, speed, pan } = value;
    check(actions.includes(kind) && ['leon', 'player'].includes(actor) && ['light', 'heavy'].includes(weight) &&
        typeof first === 'boolean' && valid(speed, .1, 1.25) && valid(pan, -1, 1));
    return {
        kind, first, pan, speed: single(kind) ? speed : Math.max(.4, speed),
        actor: single(kind) ? actor : 'player', weight: single(kind) ? weight : 'light'
    };
}

// Read only authoring values. Rebuild every motion locally before accepting
// the stamps. Never use asset names, links or executable data from a file.
export function readStaffTake(source) {
    check(typeof source === 'string' && source.length <= 131072);
    const data = JSON.parse(source);
    check(data?.version === 1 && data.hz === 100 && Array.isArray(data.stamps));
    const { config: c, stroke: saved, stamps } = data;
    check(c && saved && single(c.target) && ['early', 'late'].includes(c.guard));
    if (data.pan != null) check(valid(data.pan, -1, 1) && (!c.first || data.pan === 0));
    const estimated = !c.first && data.pan == null;
    const side = c.actor === 'player' ? -1 : 1;
    const fallback = side * .54 * Math.sin((valid(c.yaw, -165, 165) ? c.yaw : 63) * Math.PI / 180);
    const take = settings({
        ...c, kind: c.target, pan: c.first ? 0 : estimated ? fallback : data.pan
    });
    const guard = take.kind === 'wood' ? (c.guard === 'early' ? 0 : timings[take.weight].decide) : null;
    const stroke = blow(take.actor, take.weight, mark + (take.kind === 'air' ? stride : 0), guard);
    for (const key of ['actor', 'receiver', 'weight', 'target', 'guard', 'gap', 'contact', 'decide', 'end'])
        check(saved[key] === stroke[key]);
    check(Number.isInteger(data.frame) && valid(data.frame, 0, stroke.end) && stamps.length === stroke.end + 1);
    for (let i = 0; i < stamps.length; i++) {
        check(stamps[i]?.tick === i);
        for (const who of ['player', 'leon']) {
            const expected = pairAt(stroke, i, who).motion, given = stamps[i][who];
            check(given?.action === expected.action && given.paired === true &&
                given.duration === expected.duration && given.elapsed === expected.elapsed);
        }
    }
    return { take, estimated, ticks: stamps.length };
}

export function staffPlan(input) {
    const take = settings(input);
    const { kind, speed, first, pan } = take;
    const lesson = new Lesson({ player: {}, opponent: {}, view: { first } }, { x: 0, y: 0, z: 0, a: 0 });
    const events = [];
    function collect() {
        for (const event of lesson.events.splice(0)) if (event.type === 'staff') {
            const projected = first ? 0 : event.actor === take.actor ? pan : -pan;
            events.push({ ...event, wind: event.wind / speed, pan: projected, tick: lesson.time,
                at: lesson.time / 100 / speed, variant: events.length });
        }
    }
    function until(done) {
        collect();
        while (!done()) {
            if (lesson.time > 1200) throw Error('The practice sequence did not settle');
            lesson.tick();
            collect();
        }
    }
    if (single(kind)) {
        if (kind !== 'air') lesson.place(mark);
        lesson.begin(take.actor, take.weight, kind === 'wood');
        until(() => !!lesson.verdict);
    } else {
        if (kind === 'retreat') lesson.place(mark);
        check(lesson.move(kind === 'retreat' ? -1 : 1));
        until(() => !lesson.step);
        if (kind === 'lesson') {
            const strike = weight => {
                check(lesson.hit(weight));
                until(() => !lesson.stroke);
            };
            strike('light');
            strike('heavy');
            until(() => lesson.stroke && lesson.clock === lesson.stroke.decide);
            check(lesson.guard(true));
            until(() => !lesson.stroke);
            lesson.guard(false);
            strike('light');
            check(lesson.completed);
        }
    }
    return events;
}

export function perform(input, rate = 48000) {
    const events = staffPlan(input);
    const clips = events.map(event => staffTake(event, rate, event.variant));
    const offsets = events.map(event => Math.round(rate * event.at));
    const frames = Math.max(...clips.map((clip, i) => offsets[i] + clip.left.length));
    const left = new Float32Array(frames), right = new Float32Array(frames);
    for (let c = 0; c < clips.length; c++) {
        const clip = clips[c];
        // A real contact retires its wind-up. Round the junction once.
        const count = events[c].kind === 'lift' ? offsets[c + 1] - offsets[c] : clip.left.length;
        for (let i = 0, at = offsets[c]; i < Math.min(count, clip.left.length); i++, at++) {
            left[at] += clip.left[i];
            right[at] += clip.right[i];
        }
    }
    let peak = 0, sum = 0;
    for (let i = 0; i < frames; i++) {
        peak = Math.max(peak, Math.abs(left[i]), Math.abs(right[i]));
        sum += left[i] ** 2 + right[i] ** 2;
    }
    return { rate, left, right, seconds: frames / rate, events, peak, rms: Math.sqrt(.5 * sum / frames) };
}

// Signed little-endian stereo PCM, same gain as the source. The monitor
// slider is deliberately independent of downloaded material.
export function wav(take) {
    const { rate, left, right } = take;
    const n = left.length, bytes = new Uint8Array(44 + 4 * n);
    const view = new DataView(bytes.buffer);
    const u32 = (offset, value) => view.setUint32(offset, value, true);
    const u16 = (offset, value) => view.setUint16(offset, value, true);
    const ascii = (offset, text) => { for (const c of text) bytes[offset++] = c.charCodeAt(0); };
    ascii(0, 'RIFF'); u32(4, 36 + n * 4);
    ascii(8, 'WAVEfmt '); u32(16, 16); u16(20, 1); u16(22, 2);
    u32(24, rate); u32(28, rate * 4); u16(32, 4); u16(34, 16);
    ascii(36, 'data'); u32(40, n * 4);
    const pcm = v => Math.max(-32768, Math.min(32767, Math.round(v * 32768)));
    for (let i = 0; i < n; i++) {
        view.setInt16(44 + i * 4, pcm(left[i]), true);
        view.setInt16(46 + i * 4, pcm(right[i]), true);
    }
    return bytes;
}

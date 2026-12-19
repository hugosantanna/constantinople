// A street resident follows a path made from the actual district survey.
// Save route time, never arbitrary world coordinates or a resident index.
import { angleGap, bearing, clamp, distance } from '../Engine/ground.mjs';

export const watch = {
    model: 'Clerk',
    route: 'Zeuxippos',
    stops: ['Well', '_Cart', 'Cloth', '_Arch', 'Lane', '_House', 'End', 'Stalls'],
    turns: ['_Cart', '_Arch', 'End'],
    pause: 2.85,
    tell: 1.7,
    settle: 8,
    near: 2.25,
    notice: 7.8,
    hearing: 14,
    outOfReach: 21,
    seenSeconds: 1.16,
    lostSeconds: 4.4
};

const safe = p => p && [p.x, p.y, p.z].every(Number.isFinite);
const within = (v, limit) => Number.isFinite(v) && v >= 0 && v <= limit;
const number = x => Math.round(x * 1000);
const coords = p => ({ x: p.x, y: p.y, z: p.z });

function post(ground, routes, group, stop) {
    const p = routes?.[group]?.[stop];
    if (!Array.isArray(p) || !p.slice(0, 3).every(Number.isFinite)) return null;
    const q = ground.nearest(p[0], p[1], .6);
    return safe(q) && Math.abs(q.z - p[2]) < .48 ? q : null;
}

export function surveyQuay({ ground, routes, street } = {}) {
    if (!ground || !Array.isArray(street?.people)) return null;
    const start = post(ground, routes, 'Headway', 'Mile');
    if (!start) return null;
    // A stationary, standing, all-hours clerk. Reject a lookalike across
    // the square or on a different floor. A reduced pack gets a paper lead.
    const candidates = street.people.filter(n => n.name === watch.model && n.role === 1 && !n.seated &&
        !n.day && !n.way && n.stops?.length === 1 && safe(n.base) && safe(n.stops[0]) &&
        n.pace > 0 && Number.isFinite(n.pace) && Math.abs(n.base.z - start.z) < .5 &&
        distance(start, n.stops[0]) >= 8 && distance(start, n.stops[0]) <= 18 &&
        ground.trace(start, n.stops[0]) === 1);
    candidates.sort((a, b) => distance(start, a.stops[0]) - distance(start, b.stops[0]) ||
        a.stops[0].x - b.stops[0].x || a.stops[0].y - b.stops[0].y);
    const actor = candidates[0];
    if (!actor) return null;
    const origin = actor.stops[0];
    const first = ground.nearest(origin.x, origin.y, .24);
    if (!safe(first) || Math.abs(first.z - origin.z) >= .35) return null;
    const pace = clamp(actor.pace, 1.18, 1.48);
    let last = first, length = 0;
    const legs = [], looks = [];
    for (const stop of watch.stops) {
        const point = post(ground, routes, watch.route, stop);
        const path = point && ground.path(last, point);
        if (!path?.length) return null;
        for (const next of path.slice(1)) {
            if (!safe(next) || ground.trace(last, next) < 1) return null;
            const span = distance(last, next);
            if (span < .005) continue;
            legs.push({ start: length, end: length + span, from: last, to: next, a: bearing(last, next) });
            length += span;
            last = next;
        }
        if (distance(last, point) > .02) return null;
        if (watch.turns.includes(stop)) {
            const when = length / pace + looks.length * watch.pause;
            looks.push({ when, until: when + watch.pause, length, stop });
        }
    }
    if (length < 55 || length > 115 || looks.length !== 3) return null;
    // Different paths or gait speeds can make an old position meaningless.
    const key = [number(pace), ...legs.flatMap(l => [number(l.from.x), number(l.from.y)]),
        number(last.x), number(last.y)].join('.');
    return { actor, ground, start, legs, looks, length, pace, key,
        home: { ...coords(origin), a: actor.path.a, action: actor.action },
        duration: length / pace + looks.length * watch.pause };
}

function pointAt(route, travelled) {
    const leg = route.legs.find(l => l.end >= travelled) ?? route.legs.at(-1);
    const t = clamp((travelled - leg.start) / (leg.end - leg.start), 0, 1);
    const blend = key => leg.from[key] + (leg.to[key] - leg.from[key]) * t;
    return { x: blend('x'), y: blend('y'), z: blend('z'), a: leg.a };
}

export function clerkAt(route, time) {
    let walked = time, mode = 'walk';
    for (const look of route.looks) {
        if (time < look.when) {
            if (time >= look.when - watch.tell) mode = 'warn';
            break;
        }
        if (time < look.until) {
            const pose = pointAt(route, look.length);
            const phase = (time - look.when) / watch.pause;
            const spin = clamp(Math.min(phase, 1 - phase) * 4.3, 0, 1);
            pose.a += Math.PI * spin * spin * (3 - 2 * spin);
            return { ...pose, mode: 'turn', travelled: look.length, stop: look.stop };
        }
        walked -= watch.pause;
    }
    const travelled = clamp(walked * route.pace, 0, route.length);
    return { ...pointAt(route, travelled), mode: time >= route.duration ? 'stall' : mode, travelled };
}

export function visibility(route, clerk, player) {
    const gap = safe(player) ? distance(player, clerk) : Infinity;
    const visible = gap < watch.outOfReach && Math.abs(player.z - clerk.z) < 1 &&
        route.ground.trace(clerk, player) === 1;
    const ahead = visible && Math.abs(angleGap(clerk.a, bearing(clerk, player))) < 1.08;
    return {
        gap, visible,
        watched: visible && (gap < watch.near || (ahead && gap < watch.notice)),
        slipping: gap > watch.outOfReach || (!visible && gap > watch.hearing)
    };
}

// Only the local actor's base transform and resting action change. The
// district's Streets update still handles gait, blending and avoidance.
function place(actor, p, snap = false) {
    const root = { ...coords(p), a: p.a };
    Object.assign(actor.base, root);
    actor.action = p.action ?? 0;
    if (snap) {
        Object.assign(actor, root);
        Object.assign(actor.previous, root);
    }
}

export class QuayWalk {
    constructor(route) {
        this.route = route;
        this.live = null;
        this.returning = 0;
    }

    begin() {
        this.returning = 0;
        this.live = { time: 0, exposure: 0, lost: 0 };
        // A repeat starts after waiting for a fresh round at the Milion.
        place(this.route.actor, this.clerk, true);
    }

    get clerk() { return this.live ? clerkAt(this.route, this.live.time) : null; }

    view(player) {
        if (!this.live) return null;
        const clerk = this.clerk;
        const { gap, visible, watched, slipping } = visibility(this.route, clerk, player);
        const { exposure, lost } = this.live;
        let cue = clerk.mode;
        if (watched) cue = 'close';
        else if (slipping) cue = 'far';
        else if (!visible && cue !== 'turn') cue = 'cover';
        return { clerk, gap, visible, watched, slipping, cue, exposure, lost };
    }

    retire() {
        if (!this.live) return;
        this.returning = this.clerk.travelled;
        this.live = null;
        this.walkHome(0);
    }

    walkHome(dt, snap = false) {
        this.returning = Math.max(0, this.returning - this.route.pace * dt);
        if (this.returning <= 0) return place(this.route.actor, this.route.home, snap);
        const pose = pointAt(this.route, this.returning);
        pose.a += Math.PI;
        place(this.route.actor, pose, snap);
    }

    step(dt, player) {
        if (!(dt > 0) || !Number.isFinite(dt)) return null;
        if (!this.live) {
            if (this.returning > 0) this.walkHome(dt);
            return null;
        }
        // Freeze the screen when a menu is open. A suspended tab cannot
        // consume an entire attempt in a single frame.
        let remaining = Math.min(dt, .25);
        while (remaining > 1e-9) {
            const step = Math.min(remaining, 1 / 30);
            remaining -= step;
            const s = this.live;
            s.time += step;
            const clerk = this.clerk;
            place(this.route.actor, clerk);
            const { gap, visible, watched, slipping } = visibility(this.route, clerk, player);
            s.exposure = clamp(s.exposure + (watched ? 1 : -1.7) * step / watch.seenSeconds, 0, 1);
            s.lost = clamp(s.lost + (slipping ? 1 : -1.4) * step / watch.lostSeconds, 0, 1);
            let result;
            if (s.exposure >= 1) result = 'caught';
            else if (s.lost >= 1) result = 'lost';
            else if (clerk.mode === 'stall') {
                if (visible && gap <= watch.hearing && !watched) result = 'heard';
                else if (s.time >= this.route.duration + watch.settle) result = 'lost';
            }
            if (result) {
                this.retire();
                return result;
            }
        }
        return null;
    }

    serialize() {
        const key = this.route.key;
        if (this.live) return { key, ...this.live };
        return this.returning ? { key, returning: this.returning } : null;
    }

    restore(saved, active) {
        if (saved?.key !== this.route.key) return false;
        if (active) {
            const { time, exposure, lost } = saved;
            if (!within(time, this.route.duration + watch.settle) ||
                !within(exposure, 1) || !within(lost, 1) || exposure === 1 || lost === 1) return false;
            this.live = { time, exposure, lost };
            this.returning = 0;
            place(this.route.actor, this.clerk, true);
        } else {
            if (!within(saved.returning, this.route.length)) return false;
            this.live = null;
            this.returning = saved.returning;
            this.walkHome(0, true);
        }
        return true;
    }
}

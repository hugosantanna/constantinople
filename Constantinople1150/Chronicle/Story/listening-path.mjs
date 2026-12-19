// These are ordinary waypoints on the walking survey. The first walk
// includes the turn around the end of the counter. Never cut across it.
import { Ground, distance, bearing, clamp, angleGap } from '../Engine/ground.mjs';
import { loadStreet, streetMix } from '../Engine/street-sound.mjs';

export const walkBook = {
    bread: { site: 'LoopVoices1', stops: ['WalkFilm.Gutter', 'WalkFilm.Shade', 'Bread.Door',
        'Bread.Inside', 'Bread.Sale', 'Bread.Other'] },
    square: { site: 'LoopVoices0', stops: ['Exchange.ToWest', 'Exchange._End',
        'Exchange.Square', 'Exchange.Stalls', 'Exchange.Wagon'] },
    well: { site: 'LoopSpout', stops: ['WellHouse.Turning', 'WellHouse.Facade',
        'WellHouse.Gallery', 'WellHouse.Door', 'WellHouse.Inside', 'WellHouse.Food'] },
    basin: { site: 'LoopCourt', stops: ['Passage.Fountains', 'Passage.Front',
        'Passage.Cup', 'Landmarks.Phiale'] }
};

export async function district(request = fetch) {
    const asset = async path => {
        const response = await request('/assets/district/' + path);
        if (!response.ok) throw Error('Missing district pack');
        return response;
    };
    const data = await (await asset('district.json')).json();
    if (data.version !== 1 || !/^walk-[a-f0-9]{24}\.bin$/.test(data.navigation?.path))
        throw Error('Unexpected district pack');
    const [buffer, fields] = await Promise.all([
        asset(data.navigation.path).then(r => r.arrayBuffer()), loadStreet(data.acoustics, request).catch(() => null)
    ]);
    return { data, fields, ground: new Ground(data.navigation, buffer) };
}

export function route(world, key) {
    const points = [], stops = [];
    let metres = 0;
    function append(p) {
        if (points.length) metres += distance(p, points.at(-1));
        points.push({ ...p, at: metres });
    }
    for (const id of walkBook[key].stops) {
        const [set, name] = id.split('.');
        const [x, y] = world.data.routes[set][name];
        const p = world.ground.nearest(x, y);
        if (!p) throw Error('A walk marker has moved');
        if (!points.length) append(p);
        else {
            const path = world.ground.path(points.at(-1), p);
            if (!path) throw Error('No connected walking path');
            for (const q of path.slice(1)) append(q);
        }
        stops.push({ ...p, id, at: metres });
    }
    function locate(at) {
        at = clamp(at, 0, metres);
        let i = 1;
        while (i < points.length - 1 && points[i].at < at) i++;
        const a = points[i - 1], b = points[i];
        const f = (at - a.at) / Math.max(.0001, b.at - a.at);
        return { x: a.x + f * (b.x - a.x), y: a.y + f * (b.y - a.y) };
    }
    const first = bearing(points[0], points[1]);
    const turns = points.slice(1, -1).map((p, i) => ({
        at: p.at, delta: angleGap(bearing(points[i], p), bearing(p, points[i + 2]))
    }));
    function sample(at, { turn = 0, night = false } = {}) {
        const p = locate(at);
        let yaw = first + turn;
        for (const corner of turns) {
            const t = clamp((at - corner.at + 1) * .5, 0, 1);
            yaw += t * t * (3 - 2 * t) * corner.delta;
        }
        return { p, at, yaw, ...streetMix(world.fields, p, yaw, { night }),
            radial: streetMix(null, p, yaw, { radial: true, night }).rows };
    }
    function project(p) {
        let best = Infinity, at = 0;
        for (let i = 1; i < points.length; i++) {
            const a = points[i - 1], b = points[i];
            const x = b.x - a.x, y = b.y - a.y;
            const s = clamp(((p.x - a.x)*x + (p.y - a.y)*y) / Math.max(.0001, x*x + y*y), 0, 1);
            const d = Math.hypot(a.x + s*x - p.x, a.y + s*y - p.y);
            if (d < best) { best = d; at = a.at + s * (b.at - a.at); }
        }
        return at;
    }
    function trace(options) {
        const n = Math.ceil(metres / .08);
        return Array.from({ length: n + 1 }, (_, i) => sample(metres * i / n, options));
    }
    return { key, metres, points, stops, sample, project, trace };
}

export function csv(samples, id) {
    const lines = ['position_m,x_m,y_m,yaw_rad,enclosure,bend_m,level,cutoff_hz,pan,radial_level,radial_pan'];
    for (const { p, at, yaw, rows, radial, room } of samples) {
        const row = rows[id], direct = radial[id];
        lines.push([at, p.x, p.y, yaw, room, row.extra, row.gain, row.cutoff, row.pan,
            direct.gain, direct.pan].map(n => n.toFixed(5)).join(','));
    }
    return lines.join('\r\n') + '\r\n';
}

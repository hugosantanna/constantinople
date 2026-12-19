import { codas, objects, pairs } from './margin-data.mjs';

const entries = new Map(objects.map(row => [row.id, row]));
const memberOf = new Map(pairs.flatMap(pair => pair.members.map(id => [id, pair])));
export const reach = 2.4;

function survey(ground, routes, item) {
    if (!routes?.[item.route]?.[item.stop]) return null;
    const [x, y, z, pitch, yaw] = routes[item.route][item.stop];
    const shift = item.offset;
    const point = ground.nearest(x + (shift?.x ?? 0), y + (shift?.y ?? 0), .65);
    // A baked survey has one walking height per cell. Never silently move
    // an upstairs observation to a ground-floor surface below the table.
    if (!point || Math.abs(z - point.z) > .65) return null;
    return { ...point, a: (shift?.yaw ?? yaw) * Math.PI / 180, pitch: (shift?.pitch ?? pitch) * Math.PI / 180 };
}

export function reflection(pair, story) {
    const matches = key => key.startsWith('#')
        ? story?.ending === key.slice(1)
        : Array.isArray(story?.flags) && story.flags.includes(key);
    return pair.lines.find(([key]) => matches(key))?.[1] ?? pair.default;
}

// The six finds are independent of all campaign inventory and story flags.
// Only the words underneath two completed observations refer to a decision.
export class MarginBook {
    #found = new Set();

    constructor({ ground, routes } = {}) {
        this.ground = ground;
        this.markers = [];
        if (!ground) return;
        for (const item of objects) {
            const home = survey(ground, routes, item);
            if (!home) continue;
            const { id, site, route, stop, name, title, action, place } = item;
            const seen = () => this.#found.has(id);
            this.markers.push({
                id, site, route, stop, name, title, action, place, kind: 'margin',
                home: { ...home }, ...home, get found() { return seen(); }
            });
        }
    }

    get found() { return this.#found.size; }
    get complete() { return this.found === objects.length; }
    knows(id) { return this.#found.has(id); }
    item(id) { return entries.get(id) ?? null; }
    partner(id) { return memberOf.get(id)?.members.find(key => key !== id) ?? null; }
    connection(id, story) {
        const pair = memberOf.get(id);
        if (!pair || !pair.members.every(member => this.knows(member))) return null;
        return { id: pair.id, title: pair.title, text: reflection(pair, story) };
    }

    coda(story) {
        if (!this.complete) return null;
        return Object.hasOwn(codas, story?.ending) ? codas[story.ending] : codas.default;
    }

    nearest(player) {
        if (!Number.isFinite(player?.x) || !Number.isFinite(player?.y)) return null;
        let closest = null, limit = reach;
        for (const mark of this.markers) {
            const d = Math.hypot(mark.x - player.x, mark.y - player.y);
            if (d > limit || (player.z != null && !(Math.abs(player.z - mark.z) <= .8))) continue;
            if (this.ground.trace(player, mark) < 1) continue;
            closest = mark;
            limit = d;
        }
        return closest;
    }

    answer(id, choice) {
        const item = this.item(id);
        if (!item || choice !== item.correct || this.knows(id)) return false;
        this.#found.add(id);
        return true;
    }

    serialize() { return { version: 1, found: [...this.#found] }; }

    restore(saved) {
        if (saved == null) { this.#found.clear(); return true; }
        if (saved.version !== 1 || !Array.isArray(saved.found) || saved.found.length > objects.length ||
            new Set(saved.found).size !== saved.found.length || !saved.found.every(id => entries.has(id))) return false;
        this.#found = new Set(saved.found);
        return true;
    }
}

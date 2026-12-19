import { angleGap, bearing, distance } from '../Engine/ground.mjs';
import { sight } from './basket-data.mjs';

// Relative to the current shop, scales and well. A day resident can still
// leave at night. Never wake them, freeze them or move them for this scene.
const posts = [
    ['seller', 'Seller', 'anna', 12],
    ['guest', 'Guest', 'scale', 9],
    ['spinner', 'Spinner', 'scale', 9],
    ['cook', 'Cook', 'well', 11]
];

export const returningEyes = posts.slice(1).map(row => row[0]);
export const timing = { demonstrate: .95, recognise: 1.3, remembered: .78, fade: 1.8 };

export function basketWatch(sites, street) {
    const actors = {};
    for (const [id, name, site, reach] of posts) {
        const ref = sites?.[site];
        if (!ref || !Array.isArray(street?.people)) continue;
        const valid = street.people.filter(n => n.name === name && !n.way && !n.seated &&
            Math.abs(n.z - ref.z) < .8 && distance(ref, n) <= reach);
        valid.sort((a, b) => distance(ref, a) - distance(ref, b) || a.x - b.x || a.y - b.y);
        if (valid.length) actors[id] = valid[0];
    }
    return actors;
}

export function viewing(ground, actor, player) {
    if (!ground || !player || !actor || actor.enabled === false) return null;
    const gap = distance(actor, player);
    const visible = gap < 16 && Math.abs(actor.z - player.z) < .8 && ground.trace(actor, player) === 1;
    const ahead = visible && Math.abs(angleGap(actor.a, bearing(actor, player))) < 1.08;
    return { actor, gap, visible, watched: visible && (gap < 2.25 || (ahead && gap <= 8)) };
}

// At most one eye builds recognition at a time. A moment in front of a
// seller cannot become half a second of recognition by a different cook.
export function observer({ state, ground, actors }, player) {
    let pick;
    const names = state.phase === 'load' ? ['seller'] : returningEyes;
    for (const id of names) {
        if (id === state.diverted) continue;
        const hit = viewing(ground, actors[id], player);
        if (!hit) continue;
        const rank = hit.gap - (hit.watched ? 100 : hit.visible ? 50 : 0) - (state.eye === id ? 16 : 0);
        if (!pick || rank < pick.rank) pick = { ...hit, id, name: sight[id], rank };
    }
    return pick;
}

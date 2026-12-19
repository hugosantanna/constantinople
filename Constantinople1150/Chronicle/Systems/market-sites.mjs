// Resolve the actual balance, display and family table once per district
// load. Working in district metres keeps the rules independent of Three.js.
const names = {
    potter: { en: 'Potter’s bench', pt: 'Bancada do oleiro' },
    scale: { en: 'Merchant’s scales', pt: 'Balança do mercador' },
    table: { en: 'Family table', pt: 'Mesa da família' },
};
const radians = degrees => degrees * Math.PI / 180;
const dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
const xyz = ([x, y, z]) => ({ x, y, z });
const valid = at => Array.isArray(at) && at.length >= 3 && at.slice(0, 3).every(Number.isFinite);
const along = (object, angle, radius) => ({
    x: object.x + Math.cos(angle) * radius,
    y: object.y + Math.sin(angle) * radius,
});

function site(id, source, objects, foot) {
    const { x, y, z } = foot, main = objects[0];
    const target = { x: main.x, y: main.y, z: main.z + (id === 'scale' ? .36 : .12) };
    const a = Math.atan2(target.y - y, target.x - x);
    const pitch = Math.atan2(target.z - z - 1.55, dist(foot, target));
    return { id, name: { ...names[id] }, source, objects, x, y, z, a, pitch, target };
}

// The three display objects already exist in the original visitor walk.
// Match by local cluster, never an instance index, so a reordered bake is safe.
function display(world, kind, x, y, z, tolerance) {
    const instances = world.models?.[kind]?.instances ?? [];
    let nearest = null, best = tolerance;
    for (const row of instances) {
        if (!valid(row) || !Number.isFinite(row[3])) continue;
        const at = xyz(row);
        const distance = Math.hypot(at.x - x, at.y - y, at.z - z);
        if (distance >= best) continue;
        best = distance;
        nearest = {
            ...at, kind, yaw: row[3],
            id: kind + '@' + row.slice(0, 3).map(n => Math.round(n * 100)).join(','),
        };
    }
    return nearest;
}

function visitorDisplays(world, add) {
    const dish = display(world, 'DishUpCat', -172.46, 113.90, .50, .16);
    const bowls = display(world, 'Bowl', -172.81, 114.35, .50, .12);
    const pitcher = display(world, 'Pitcher', -172.68, 113.56, .50, .15);
    if (dish && bowls && pitcher) {
        add('potter', 'models', [dish, bowls, pitcher], [radians(dish.yaw + 90)], [1.40, 1.55]);
    }
    const scale = display(world, 'TrayBalance', -167.62, 137.86, .54, .18);
    const weights = display(world, 'NestedWeights', -168.19, 137.95, .54, .18);
    if (scale && weights && dist(scale, weights) < .85) {
        // trades.py turns the cashier's balance eight degrees on its bench.
        add('scale', 'models', [scale, weights], [radians(scale.yaw - 8 + 90)], [1.45, 1.60]);
    }
    const jug = display(world, 'Jug', -172.42, 169.40, .32, .17);
    const bird = display(world, 'DishBird', -172.74, 169.33, .32, .18);
    const food = world.routes?.WellHouse?.Food;
    if (jug && bird && valid(food)) {
        add('table', 'models', [jug, bird], [Math.atan2(food[1] - jug.y, food[0] - jug.x)], [1.14, 1.30]);
    }
}

const matches = {
    potter: ['Cup', 'Bowl', 'Jug', 'CookingPot'],
    scale: ['Balance', 'Weight_Bronze'],
    table: ['Bowl', 'Cup', 'Stool'],
};
const wanted = new Set(Object.values(matches).flat());

function households(book, grams, add) {
    if (book?.version !== 1 || !Array.isArray(book.places)) return;
    // A changed prop profile calls for a new puzzle review. Never silently
    // claim the imported set balances if its design masses no longer agree.
    for (const [kind, g] of Object.entries(grams)) {
        if (Math.round(book.types?.[kind]?.kg * 1000) !== g) return;
    }
    const groups = new Map(), ids = new Set();
    for (const row of book.places) {
        if (!wanted.has(row?.kind)) continue;
        const { group, id, at, kind, yaw } = row;
        if (!valid(at) || !Number.isFinite(yaw) || typeof group !== 'string' || !group ||
            typeof id !== 'string' || !id || ids.has(id) || !book.types?.[kind] || book.types[kind].sacred) return;
        ids.add(id);
        if (!groups.has(group)) groups.set(group, []);
        groups.get(group).push({ ...xyz(at), kind, group, id, yaw });
    }
    for (const key of [...groups.keys()].sort()) {
        const records = groups.get(key).sort((a, b) => a.id < b.id ? -1 : 1);
        for (const [id, kinds] of Object.entries(matches)) {
            for (const main of records.filter(row => row.kind === kinds[0])) {
                const objects = [main];
                for (const kind of kinds.slice(1)) {
                    const neighbor = records.find(p => {
                        if (p.kind !== kind || dist(main, p) > 1.18) return false;
                        const drop = main.z - p.z;
                        return kind === 'Stool' ? drop > .45 && drop < .8 : Math.abs(drop) < .10;
                    });
                    if (neighbor) objects.push(neighbor);
                }
                if (objects.length !== kinds.length) continue;
                // Recover each bench's outward normal from the local yaw in
                // courtyard.py. A stool sits on the visitor side of the table.
                const yaw = main.yaw - { potter: 111, scale: 4, table: 12 }[id];
                const angles = id === 'table' ? [0, 180, 45, 135] : [90, 60, 120, -90];
                add(id, 'wares', objects, angles.map(turn => radians(yaw + turn)), [1.1, .92, 1.32]);
            }
        }
    }
}

export function locate(world, ground, grams, {household = false} = {}) {
    const origin = world?.routes?.WalkFilm?.Road;
    if (!valid(origin)) return null;
    const start = ground.nearest(origin[0], origin[1]);
    if (!start) return null;
    const sites = { potter: [], scale: [], table: [] };
    function add(id, source, objects, angles, distances) {
        const main = objects[0];
        for (const a of angles) for (const d of distances) {
            const mark = along(main, a, d);
            const z = ground.height(mark.x, mark.y);
            if (z == null || main.z - z < .42 || main.z - z > 1.12) continue;
            const foot = { ...mark, z };
            if (ground.trace(foot, main) < .09 || !ground.path(start, foot)) continue;
            sites[id].push(site(id, source, objects, foot));
            return;
        }
    }
    // The public scale also anchors the fraying cord sketch, a camera and
    // two witness walks. Another balance in a courtyard has a separate role.
    // Resolve the known public circuit before inspecting household meshes.
    if (!household) {
        visitorDisplays(world, add);
        const displays = circuit(sites, start);
        if (displays) return displays;
    }
    households(world.wares, grams, add);
    return circuit(sites, start);
}

function circuit(sites, start) {
    // A display in the same room as the destination would defeat the favor.
    let best = null, score = Infinity;
    for (const potter of sites.potter)
    for (const scale of sites.scale)
    for (const table of sites.table) {
        const route = [potter, scale, table];
        const homes = route.map(p => p.objects[0].group).filter(Boolean);
        if (new Set(homes).size !== homes.length ||
            Math.min(dist(potter, scale), dist(potter, table), dist(scale, table)) < 4) continue;
        const cost = dist(start, potter) + dist(potter, scale) + dist(scale, table);
        if (best && best.scale.source !== scale.source) {
            if (best.scale.source === 'models') continue;
        } else if (cost >= score) continue;
        best = { potter, scale, table };
        score = cost;
    }
    return best;
}

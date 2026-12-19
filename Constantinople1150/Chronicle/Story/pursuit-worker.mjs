import { Campaign } from '../Engine/campaign.mjs';
import { Ground } from '../Engine/ground.mjs';
import { drawing, playbackRoute, presets, settings, simulate, survey } from './pursuit-run.mjs';

const district = '/assets/district/';
let world, sentGrid = false;
const cache = new Map();

async function districtCache() {
    const index = await fetch(district + 'district.json');
    if (!index.ok) throw new Error('district');
    const data = await index.json();
    const path = data.navigation?.path;
    if (!/^[a-z0-9_-]+\.bin$/i.test(path)) throw new Error('district');
    const walk = await fetch(district + path);
    if (!walk.ok) throw new Error('district');
    return { data, ground: new Ground(data.navigation, await walk.arrayBuffer()) };
}

self.onmessage = async ({ data: { tuning, stride, id } }) => {
    try {
        world ??= await districtCache();
        const runs = {};
        let route, chosen;
        for (const [name, style] of Object.entries({ test: stride, ...presets })) {
            const key = JSON.stringify([chosen ?? tuning, style]);
            if (chosen && cache.has(key)) {
                runs[name] = cache.get(key);
                continue;
            }
            const c = new Campaign(world);
            const r = survey(c, tuning);
            if (!r) throw new Error('absent');
            route ??= r;
            chosen ??= settings(r);
            const token = JSON.stringify([chosen, style]);
            if (!cache.has(token)) cache.set(token, simulate(c, r, style));
            runs[name] = cache.get(token);
            if (cache.size > 16) cache.delete(cache.keys().next().value);
        }
        const grid = sentGrid ? null : drawing(route);
        self.postMessage({ id, route: playbackRoute(route), runs, grid }, grid ? [grid.field.buffer] : []);
        sentGrid = true;
    } catch (err) {
        self.postMessage({ id, error: err.message === 'absent' ? 'absent' : 'district' });
    }
};

// Campaign imports the script asynchronously. The browser can dispatch
// a message during that fetch, before the module has installed its listener.
self.postMessage({ ready: true });

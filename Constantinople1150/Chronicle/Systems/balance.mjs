// Node-only report for comparing a lab tuning export with the shipping catalog.
import { readFileSync, statSync } from 'node:fs';
import { parseArgs } from 'node:util';
import { catalog, defaults, validateTuning } from './index.mjs';
import { batch, scenario, strategies } from './simulation.mjs';

const usage = 'node Systems/balance.mjs [tuning.json] [--count 24] [--seed 1150] [--json]';

function tuningFile(path) {
    if (!path) return defaults;
    const file = statSync(path);
    if (!file.isFile() || file.size > 16384) throw new RangeError('Expected a JSON file up to 16 KB');
    const checked = validateTuning(JSON.parse(readFileSync(path, 'utf8').replace(/^\uFEFF/, '')));
    if (!checked.ok) throw new RangeError('Invalid fields ' + checked.errors.join(', '));
    return checked.value;
}

function main() {
    const { values, positionals } = parseArgs({
        allowPositionals: true,
        options: {
            count: { type: 'string', default: '24' },
            seed: { type: 'string', default: String(scenario.seed) },
            json: { type: 'boolean' },
            help: { type: 'boolean', short: 'h' },
        },
    });
    if (values.help) return console.log(usage);
    if (positionals.length > 1) throw new RangeError('Select at most one tuning file');
    const tuning = tuningFile(positionals[0]);
    const count = Number(values.count), seed = Number(values.seed);
    const results = [];
    for (const build of Object.keys(catalog.builds)) {
        for (const encounter of Object.keys(catalog.encounters)) {
            for (const strategy of Object.keys(strategies)) {
                const { wins, losses, timeouts, median, meanHp } = batch({ build, encounter, strategy, seed }, tuning, count);
                results.push({ build, encounter, strategy, wins, losses, timeouts, median, meanHp });
            }
        }
    }
    const { reaction, jitter, armor } = scenario;
    if (values.json) {
        console.log(JSON.stringify({ seed, count, reaction, jitter, armor, tuning, results }, null, 2));
    } else {
        console.log('Sparring yard · ' + count + ' bouts per row · first seed ' + seed);
        console.log('Starting weapons, linen tunic, no meal. Clear lane. Synthetic inputs.');
        console.table(results.map(({ meanHp, ...row }) => ({ ...row, 'mean HP': Math.round(100 * meanHp) + '%' })));
    }
}

try {
    main();
} catch (error) {
    console.error(error.message);
    console.error(usage);
    process.exitCode = 1;
}

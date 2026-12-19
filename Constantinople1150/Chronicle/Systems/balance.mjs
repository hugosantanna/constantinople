// Node-only report for comparing a lab tuning export with the shipping catalog.
import { readFileSync, statSync } from 'node:fs';
import { parseArgs } from 'node:util';
import { catalog, defaults, validateTuning } from './index.mjs';
import { batch, scenario, strategies, talentIds } from './simulation.mjs';

const usage = [
    'node Systems/balance.mjs [tuning.json] [--count 24] [--seed 1150] [--json]',
    '  [--study | --talent ID] [--build ID] [--encounter ID] [--strategy ID] [--meal bread|figs] [--laden]',
    '  [--weapon ID] [--armor ID|none] [--accessory ID|none] [--reaction 260] [--jitter 270]',
    '--study compares every school and specialty on one build, encounter and strategy.',
    'Builds  ' + Object.keys(catalog.builds).join(' '),
    'Encounters  ' + Object.keys(catalog.encounters).join(' '),
    'Strategies  ' + Object.keys(strategies).join(' '),
    'Talents  ' + talentIds.join(' '),
    ...['weapon', 'armor', 'accessory'].map(slot => slot + '  ' + Object.values(catalog.items)
        .filter(item => item.slot === slot).map(item => item.id).join(' ')),
].join('\n');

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
            study: { type: 'boolean' },
            talent: { type: 'string' },
            build: { type: 'string' },
            encounter: { type: 'string' },
            strategy: { type: 'string' },
            meal: { type: 'string' },
            weapon: { type: 'string' },
            armor: { type: 'string', default: scenario.armor },
            accessory: { type: 'string' },
            reaction: { type: 'string', default: String(scenario.reaction) },
            jitter: { type: 'string', default: String(scenario.jitter) },
            laden: { type: 'boolean', default: false },
            help: { type: 'boolean', short: 'h' },
        },
    });
    if (values.help) return console.log(usage);
    if (positionals.length > 1) throw new RangeError('Select at most one tuning file');
    if (values.study && values.talent !== undefined) throw new RangeError('Choose --study or --talent');
    const tuning = tuningFile(positionals[0]);
    const count = Number(values.count), seed = Number(values.seed);
    const results = [];
    const list = (key, table) => values[key] !== undefined ? [values[key]]
        : values.study ? [scenario[key]] : Object.keys(table);
    const optional = id => id === 'none' ? null : id ?? null;
    const reaction = Number(values.reaction), jitter = Number(values.jitter);
    const weapon = values.weapon ?? null, armor = optional(values.armor), accessory = optional(values.accessory);
    const meal = values.meal ?? null, laden = values.laden;
    const paths = values.study ? [null, ...talentIds] : [values.talent ?? null];
    for (const build of list('build', catalog.builds))
    for (const encounter of list('encounter', catalog.encounters))
    for (const strategy of list('strategy', strategies))
    for (const talent of paths) {
        const kit = { build, encounter, strategy, talent, meal, laden, weapon, armor, accessory };
        const series = batch({ ...kit, seed, reaction, jitter }, tuning, count);
        const { wins, losses, timeouts, median, meanHp, means, field } = series;
        results.push({ ...kit, wins, losses, timeouts, median, meanHp, means, field });
    }
    if (values.json) {
        console.log(JSON.stringify({ seed, count, reaction, jitter, armor, tuning, results }, null, 2));
    } else {
        console.log('Sparring yard · ' + count + ' bouts per row · first seed ' + seed);
        console.log([weapon ?? 'starting weapons', armor ?? 'no armor', accessory ?? 'no accessory',
            meal ?? 'no meal', laden ? 'loaded pack' : 'ordinary pack',
            'synthetic inputs ' + reaction + ' ms ± ' + jitter + ' ms'].join(' · '));
        console.table(results.map(({ build, encounter, strategy, talent, wins, losses, timeouts, median, meanHp }) => ({
            build, encounter, strategy, talent: talent ?? 'none', wins, losses, timeouts, median,
            'mean HP': Math.round(100 * meanHp) + '%',
        })));
        if (values.study) {
            console.log('Mean contacts per bout, uninterrupted sprint distance and wait to resume running');
            console.table(results.map(({ talent, means: m, field: f }) => ({
                talent: talent ?? 'none', parries: m.parries.toFixed(2), dodges: m.dodges.toFixed(2),
                blocks: m.blocks.toFixed(2), broken: m.guardBroken.toFixed(2),
                'quick replies': m.quickCounters.toFixed(2), 'heavy replies': m.heavyCounters.toFixed(2),
                'sprint m': f.sprint.distance.toFixed(1), 'wait s': f.sprint.wait, 'sword price': f.sword,
            })));
        }
    }
}

try {
    main();
} catch (error) {
    console.error(error.message);
    console.error(usage);
    process.exitCode = 1;
}

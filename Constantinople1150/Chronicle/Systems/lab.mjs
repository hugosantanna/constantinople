import { apprenticeship, catalog, defaults, inspect, limits, validateTuning } from './index.mjs';
import { batch, outfit, scenario, strategies, trial } from './simulation.mjs';
import { timeline } from './timeline.mjs';
import { words } from './lab-text.mjs';

const el = id => document.getElementById(id);
const replay = timeline();
const lessons = new Map();
let lang = new URLSearchParams(location.search).get('lang') === 'pt' ? 'pt' : 'en';
let t = words(lang);
let config = { ...scenario }, tuning = { ...defaults }, baseline = null;
let results, selected = 0, timer, worker, ticket = 0;
const formats = new Map();
function number(x, precision) {
    const key = lang + precision;
    if (!formats.has(key)) {
        formats.set(key, new Intl.NumberFormat(lang === 'pt' ? 'pt-BR' : 'en', {
            minimumFractionDigits: precision, maximumFractionDigits: precision, useGrouping: false,
        }));
    }
    return formats.get(key).format(x);
}
const label = (table, id) => table[id].name[lang];
const idText = (n, digits = 2) => String(n).padStart(digits, '0');

function element(tag, text, parent, className) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text != null) node.textContent = text;
    parent.append(node);
    return node;
}

function notice(key) {
    const area = el('notice');
    area.hidden = !key;
    area.classList.toggle('problem', key === 'error' || key === 'invalid');
    area.textContent = key ? t(key) : '';
}

function translate() {
    t = words(lang);
    document.documentElement.lang = lang === 'pt' ? 'pt-BR' : 'en';
    document.title = t('title') + ' · Constantinople 1150';
    for (const node of document.querySelectorAll('[data-t]')) node.textContent = t(node.dataset.t);
    for (const node of document.querySelectorAll('[data-label]')) {
        node.title = t(node.dataset.label);
        node.setAttribute('aria-label', node.title);
    }
    const language = el('language');
    language.title = t('language');
    language.setAttribute('aria-label', language.title);
    language.textContent = lang === 'en' ? 'PT' : 'EN';
    el('method').replaceChildren();
    for (const n of [1, 2, 3, 4]) element('p', t('note' + n), el('method'));
    notice(null);
}

function lessonTree() {
    lessons.clear();
    el('schools').replaceChildren();
    el('specialties').replaceChildren();
    function add(parent, row, title) {
        const button = element('button', title, parent);
        button.id = 'lesson-' + row.id;
        button.setAttribute('aria-description', row.description);
        button.title = row.name + ' · ' + row.description;
        button.onclick = () => {
            config.talent = row.id;
            schedule();
        };
        lessons.set(row.id, { ...row, button });
    }
    for (const school of apprenticeship(outfit(), lang).schools) {
        add(el('schools'), school, t(school.id));
        const group = element('div', null, el('specialties'), 'branches');
        group.dataset.school = school.id;
        for (const child of school.specialties) add(group, child, child.name);
    }
}

function showLesson(s) {
    const active = lessons.get(config.talent);
    for (const { button, id } of lessons.values()) button.setAttribute('aria-pressed', s.talents.includes(id));
    for (const [i, group] of [...el('specialties').children].entries()) {
        group.hidden = group.dataset.school !== s.talents[0];
        if (!group.hidden) {
            const x = 50 + i * 100;
            el('branches').firstElementChild.setAttribute('d',
                'M' + x + ' 0V9 M' + Math.min(x, 75) + ' 9H' + Math.max(x, 225) + ' M75 9V18 M225 9V18');
        }
    }
    el('branches').toggleAttribute('hidden', !active);
    el('clear-talent').disabled = !active;
    el('lesson-summary').textContent = active ? active.description : t('try');
}

function drawKit() {
    const s = outfit(config, tuning), view = inspect(s);
    showLesson(s);
    el('ranks').replaceChildren();
    for (const [id, n] of Object.entries(s.stats)) {
        const cell = element('div', null, el('ranks'));
        cell.title = catalog.stats[id].description[lang];
        element('dt', label(catalog.stats, id), cell);
        element('dd', n, cell);
    }
    const values = el('kit-values');
    values.replaceChildren();
    const w = view.weapon;
    const entry = (key, text) => {
        const line = element('div', null, values);
        element('span', t(key), line);
        element('b', text, line);
        return line;
    };
    const qty = s.inventory.bread ?? 0;
    entry('load', (qty ? qty + ' ' + t('loaves') + ' · ' : '') + number(view.weight, 2) + ' kg');
    entry('reach', number(w.reach, 2) + ' m');
    for (const kind of ['attack', 'heavy']) {
        const strike = w[kind];
        entry(kind, strike.damage + ' ' + t('dmg') + ' · ' + Math.round(strike.contact * 1000) + ' ms')
            .title = t('strikeSummary');
    }
    entry('armorSummary', view.protection);
    const changes = Object.keys(tuning).filter(key => tuning[key] !== defaults[key]).length;
    el('changed').textContent = changes ? t('changed') + ' · ' + changes + ' / 12' : t('defaults');
    el('reset').disabled = changes === 0;
}

function select(parent, key, table, filter = () => true, empty = false) {
    const field = element('label', null, el(parent), 'select-field');
    element('span', t(key), field);
    const input = element('select', null, field);
    input.id = 'pick-' + key;
    if (empty) element('option', t(key === 'accessory' ? 'none' : 'noneF'), input).value = '';
    for (const [id, def] of Object.entries(table)) {
        if (filter(def)) element('option', (def.name ?? def)[lang], input).value = id;
    }
    input.value = key === 'weapon' ? config.weapon ?? catalog.builds[config.build].weapon : config[key] ?? '';
    const hint = () => { input.title = table[input.value]?.description?.[lang] ?? ''; };
    hint();
    input.onchange = () => {
        config[key] = input.value || null;
        hint();
        if (key === 'build') {
            config.weapon = null;
            const weapon = catalog.builds[config.build].weapon;
            el('pick-weapon').value = weapon;
            el('pick-weapon').title = catalog.items[weapon].description[lang];
        }
        schedule();
    };
}

function slider(parent, object, key, spec) {
    const { min, max, step } = spec;
    const caption = spec.name?.[lang] ?? t(key);
    const field = element('div', null, parent, 'range');
    const head = element('div', null, field, 'range-head');
    const label = element('label', caption, head);
    const box = element('input', null, head);
    const range = element('input', null, field);
    Object.assign(box, { type: 'number', id: 'number-' + key, min, max, step: object === config ? step : 'any' });
    Object.assign(range, { type: 'range', id: 'range-' + key, min, max, step });
    label.htmlFor = box.id;
    range.setAttribute('aria-label', caption);
    function paint() {
        const n = object[key];
        range.value = n;
        range.style.setProperty('--fill', 100 * (n - min) / (max - min) + '%');
        field.classList.toggle('changed', object === tuning && n !== defaults[key]);
    }
    box.value = object[key];
    paint();
    range.oninput = () => {
        object[key] = range.valueAsNumber;
        box.value = object[key];
        paint();
        schedule();
    };
    box.oninput = () => {
        if (!box.validity.valid || !Number.isFinite(box.valueAsNumber)) return;
        object[key] = box.valueAsNumber;
        paint();
        schedule();
    };
    box.onchange = box.onblur = () => { box.value = object[key]; };
}

function forms() {
    for (const id of ['fighters', 'gear', 'strategy', 'automation', 'tune-values']) el(id).replaceChildren();
    select('fighters', 'build', catalog.builds);
    select('fighters', 'encounter', catalog.encounters);
    lessonTree();
    for (const slot of ['weapon', 'armor', 'accessory']) {
        select('gear', slot, catalog.items, item => item.slot === slot, slot !== 'weapon');
    }
    select('gear', 'meal', catalog.items, item => item.kind === 'food', true);
    el('cargo').checked = config.laden;
    select('strategy', 'strategy', strategies);
    slider(el('automation'), config, 'reaction', { min: 80, max: 750, step: 10 });
    slider(el('automation'), config, 'jitter', { min: 0, max: 400, step: 10 });
    el('seed').value = config.seed;
    const sections = {
        exchange: ['damage', 'enemyDamage', 'enemyHealth', 'enemySpeed'],
        endurance: ['staminaCost', 'staminaRegen', 'parryWindow', 'dodgeWindow'],
        movement: ['reach', 'enemyReach', 'walkSpeed', 'sprintSpeed'],
    };
    for (const [name, keys] of Object.entries(sections)) {
        const section = element('section', null, el('tune-values'));
        element('h3', t(name), section);
        for (const key of keys) slider(section, tuning, key, limits[key]);
    }
    drawKit();
}

function metrics(result) {
    return { wins: result.wins, duration: result.median, remaining: 100 * result.meanHp };
}

function scores() {
    const stats = metrics(results);
    el('scores').replaceChildren();
    for (const [key, suffix, precision] of [
        ['wins', '/ ' + results.count, 0], ['duration', 's', 2], ['remaining', '%', 0],
    ]) {
        const field = element('div', null, el('scores'), 'score');
        element('div', t(key), field);
        element('b', number(stats[key], precision), field);
        element('small', suffix, field);
        if (baseline) {
            const diff = Math.round((stats[key] - baseline.stats[key]) * 10 ** precision) / 10 ** precision || 0;
            const delta = (diff > 0 ? '+' : '') + number(diff, precision);
            element('div', 'Δ ' + delta + (key === 'duration' ? ' s' : key === 'remaining' ? ' pp' : ''), field, 'delta');
        }
    }
    el('pinned').hidden = !baseline;
    el('seed').disabled = !!baseline;
    el('pin-baseline').querySelector('span').textContent = t(baseline ? 'replace' : 'pin');
    if (baseline) {
        const { config: stored, stats: first } = baseline;
        el('pinned').querySelector('span').textContent = [
            t('baseline'), label(catalog.builds, stored.build), label(catalog.encounters, stored.encounter),
            lessons.get(stored.talent)?.name ?? t('noTalent'),
            first.wins + '/' + results.count, number(first.duration, 2) + ' s',
        ].join(' · ');
    }
}

function readings({ field, means }) {
    return {
        sprint: number(field.sprint.distance, 1) + ' m',
        regain: number(field.sprint.wait, 2) + ' s',
        enduranceTime: number(field.sprint.duration, 2) + ' s',
        carried: number(field.weight, 2) + ' / ' + number(field.capacity, 2) + ' kg',
        parryTime: field.parryMs + ' ms',
        recovery: number(field.regen, 1),
        blockCost: field.guard,
        refund: field.dodgeRefund,
        returns: field.quick + ' / ' + field.heavy,
        quotes: field.sword + ' / ' + field.vest,
        ...Object.fromEntries(Object.entries(means).map(([key, value]) => [key, number(value, 2)])),
    };
}

function fieldReadings() {
    const values = el('field-values'), contacts = el('field-means');
    values.replaceChildren();
    contacts.replaceChildren();
    el('field-lesson').textContent = lessons.get(config.talent)?.name ?? t('noTalent');
    const current = readings(results), pinned = baseline && readings(baseline);
    const entry = (name, list) => {
        const row = element('div', null, list);
        element('dt', t(name), row);
        const cell = element('dd', null, row);
        element('span', current[name], cell).id = 'metric-' + name;
        if (pinned && pinned[name] !== current[name]) {
            element('small', t('prior') + ' ' + pinned[name], cell).id = 'prior-' + name;
        }
    };
    for (const key of ['sprint', 'regain', 'enduranceTime', 'carried', 'parryTime', 'recovery',
        'blockCost', 'refund', 'returns', 'quotes']) entry(key, values);
    for (const key of ['parries', 'dodges', 'blocks', 'guardBroken', 'quickCounters', 'heavyCounters']) {
        entry(key, contacts);
    }
}

function selectRow(index) {
    selected = index;
    const entry = results.rows[index];
    const row = entry.events.length ? entry : trial({ ...config, seed: entry.seed }, tuning, true);
    for (const [i, button] of [...el('seeds').children].entries()) button.setAttribute('aria-pressed', i === index);
    const actors = { player: label(catalog.builds, config.build), enemy: label(catalog.encounters, config.encounter) };
    el('trace-seed').textContent = t('bout') + ' ' + idText(index + 1) + '   ·   ' + t('trialSeed') + ' ' + row.seed;
    el('pair').textContent = actors.player + ' ' + t('versus') + ' ' + actors.enemy;
    el('result').textContent = t(row.outcome);
    el('result').className = 'seal-result ' + row.outcome;
    replay.show(row, actors, t, number);
}

function render(result) {
    results = result;
    scores();
    fieldReadings();
    el('field').setAttribute('aria-busy', false);
    el('seeds').replaceChildren();
    for (const [i, row] of result.rows.entries()) {
        const glyph = { won: '✓', lost: '×', timeout: '–' }[row.outcome];
        const button = element('button', glyph, el('seeds'), row.outcome);
        button.title = [t('bout') + ' ' + (i + 1), t(row.outcome), number(row.duration, 2) + ' s'].join(' · ');
        button.setAttribute('aria-label', button.title);
        button.onclick = () => selectRow(i);
    }
    el('key-count').textContent = result.losses + ' ' + t(result.losses === 1 ? 'loss' : 'lostCount') +
        (result.timeouts ? ' · ' + result.timeouts + ' ' + t('timeoutCount') : '');
    selectRow(selected);
    el('outcomes').setAttribute('aria-busy', false);
    el('pin-baseline').disabled = false;
}

function run() {
    if (worker) worker.terminate();
    const id = ticket;
    function inline() {
        if (id !== ticket) return;
        try {
            render(batch(config, tuning));
        } catch {
            notice('error');
            el('outcomes').setAttribute('aria-busy', false);
            el('field').setAttribute('aria-busy', false);
            el('key-count').textContent = t('error');
        }
    }
    try {
        worker = new Worker(new URL('./lab-worker.mjs', import.meta.url), { type: 'module' });
        worker.onmessage = ({ data }) => {
            if (data.ticket !== ticket) return;
            if (data.error) inline();
            else render(data.result);
        };
        worker.onerror = event => { event.preventDefault(); inline(); };
        worker.postMessage({ config, tuning, ticket });
    } catch {
        // Some embedded web views support modules but do not host workers.
        inline();
    }
}

function schedule() {
    replay.pause();
    ticket++;
    drawKit();
    el('outcomes').setAttribute('aria-busy', true);
    el('field').setAttribute('aria-busy', true);
    el('pin-baseline').disabled = true;
    for (const button of el('seeds').children) button.disabled = true;
    el('key-count').textContent = t('playing');
    clearTimeout(timer);
    timer = setTimeout(run, 65);
}

el('clear-talent').onclick = () => {
    config.talent = null;
    schedule();
};
el('cargo').onchange = () => {
    config.laden = el('cargo').checked;
    schedule();
};
el('seed').onchange = () => {
    const input = el('seed');
    if (!baseline && input.validity.valid && Number.isInteger(input.valueAsNumber)) {
        config.seed = input.valueAsNumber;
        selected = 0;
        schedule();
    }
    input.value = config.seed;
};
el('language').onclick = () => {
    lang = lang === 'en' ? 'pt' : 'en';
    const url = new URL(location.href);
    url.searchParams.set('lang', lang);
    history.replaceState(null, '', url);
    translate();
    forms();
    schedule();
};
el('reset').onclick = () => {
    tuning = { ...defaults };
    notice(null);
    forms();
    schedule();
};
el('pin-baseline').onclick = () => {
    baseline = {
        config: { ...config }, tuning: { ...tuning }, stats: metrics(results),
        field: results.field, means: results.means,
    };
    scores();
    fieldReadings();
};
el('restore').onclick = () => {
    config = { ...baseline.config };
    tuning = { ...baseline.tuning };
    forms();
    schedule();
};
el('clear').onclick = () => {
    baseline = null;
    scores();
    fieldReadings();
};
el('open-patch').onclick = () => el('file').click();
el('file').onchange = async () => {
    const file = el('file').files[0];
    el('file').value = '';
    if (!file) return;
    try {
        if (file.size > 16384) return notice('invalid');
        const parsed = JSON.parse((await file.text()).replace(/^\uFEFF/, ''));
        const checked = validateTuning(parsed);
        if (!checked.ok) return notice('invalid');
        tuning = checked.value;
        forms();
        schedule();
        notice('imported');
    } catch {
        notice('invalid');
    }
};
el('export-patch').onclick = () => {
    const checked = validateTuning(tuning);
    if (!checked.ok) return notice('invalid');
    const json = JSON.stringify(checked.value, null, 2) + '\n';
    const href = URL.createObjectURL(new Blob([json], { type: 'application/json' }));
    const a = document.createElement('a');
    a.href = href;
    a.download = 'chronicle-balance.json';
    a.click();
    setTimeout(() => URL.revokeObjectURL(href), 1000);
    notice('exported');
};

translate();
forms();
schedule();

import { button, el, icon, label, link, select, set } from './dom.mjs';
import { waterTitle, waterSites } from './water.mjs';
import { settlements } from './water-lines.mjs';
import { tableTitles, knockTitles } from './chapter-titles.mjs';
import { mountPlate } from './water-plate.mjs';
import { readWater, waterLink, rehearseWater, examples, script, lineId, readDraft, budget } from './water-rehearse.mjs';

const get = id => document.getElementById(id);
const params = new URLSearchParams(location.search);
const lang = params.get('lang') === 'pt' ? 'pt' : 'en';
const t = (en, pt) => lang === 'en' ? en : pt;
const plate = mountPlate(lang, t);
const scope = t('Only this rehearsal changes. Your game saves are untouched.',
    'As alterações valem somente para este ensaio. Seus jogos salvos continuam como estavam.');
const presets = {
    start: t('From the well', 'Desde o poço'), tap: t('Hear the handles', 'Ouvir as alças'),
    look: t('See the cord', 'Olhar a corda'), dry: t('A dry basin', 'A bacia seca'),
    proof: t('Show the split', 'Mostrar a fenda'),
    ...Object.fromEntries(Object.entries(settlements).map(([id, item]) => [id, item.title[lang]]))
};
const name = id => waterSites[id]?.name[lang] ?? {
    well: t('Zoe · The well', 'Zoé · Poço'), leon: t('Leon · The stalls', 'Leão · Bancas')
}[id];
let run, badLink;
try {
    run = readWater(params);
} catch {
    badLink = t('This link is incomplete. Start again at the well.', 'O link está incompleto. Recomece no poço.');
    run = rehearseWater();
}
document.documentElement.lang = t('en', 'pt-BR');
document.title = waterTitle[lang] + ' · 1150';
let draft = readDraft({ format: 'water.lines.1', lines: script });
const text = value => (draft.lines[lineId(value)] ?? value)?.[lang];
const swap = link('', t('Português', 'English'));
const street = link('', t('Try a lift in 3D', 'Erguer a talha em 3D'));
street.id = 'practice';
swap.hreflang = t('pt-BR', 'en');
const skip = button(t('Go to scene', 'Ir à cena'), () => {
    const scene = get('dialogue');
    scene.scrollIntoView({ block: 'start' });
    scene.querySelector('button:not(:disabled)')?.focus({ preventScroll: true });
}, 'mobile');
set(get('head'), el('div', '', el('p', 'kicker', t('The Mese · Water and clay', 'A Mese · Água e barro')),
    el('h1', '', waterTitle[lang])),
    el('nav', '', skip, link('/Story/listening.html?walk=well&lang=' + lang, t('Well road', 'Caminho do poço')),
        link('/workshop.html?lang=' + lang, t('Workshop', 'Oficina')), swap));

function address() {
    swap.href = waterLink(run, t('pt', 'en'));
    street.href = '/?' + new URLSearchParams({ practice: 'water', at: 'lift', ending: run.letter, lang });
    history.replaceState(null, '', waterLink(run, lang));
}

function change(values, focus = false) {
    const setting = document.activeElement.closest('#settings select')?.id;
    plate.stop();
    badLink = null;
    run = rehearseWater({ ...run, ...values });
    render();
    const cue = run.reply?.cue || run.line?.cue;
    if (cue) plate.selectCue(cue, true);
    else if (run.path.length === 0) plate.selectCue({ kind: 'arch' });
    if (setting) get(setting)?.focus({ preventScroll: true });
    if (focus) {
        const next = document.querySelector('#dialogue button:not(:disabled)');
        next?.focus({ preventScroll: true });
        if (next && next.getBoundingClientRect().bottom > innerHeight)
            get('dialogue').scrollIntoView({ block: 'nearest' });
    }
}

function control(caption, id, value, names, change) {
    const entry = select(value, Object.entries(names), change, caption);
    entry.id = id;
    return label(caption, entry);
}

const settings = () => {
    const jump = Object.keys(examples).find(key => examples[key] === run.path.join(' '));
    const titles = rows => Object.fromEntries(Object.entries(rows).map(([k, v]) => [k, v[lang]]));
    const stage = run.path.length ? { custom: t('Current scene', 'Cena atual'), ...presets } : presets;
    set(get('settings'),
        control(t('At the table', 'Na mesa'), 'ending', run.ending, titles(tableTitles), ending => change({ ending })),
        control(t('Last letter', 'Última carta'), 'letter', run.letter, titles(knockTitles), letter => change({ letter })),
        control(t('Start with', 'Começar com'), 'coins', run.coins,
            [t('No coin', 'Sem moeda'), t('One coin', 'Uma moeda')], value => change({ coins: Number(value) })),
        control(t('Jump to', 'Ir para'), 'jump', jump ?? (run.path.length ? 'custom' : 'start'), stage, id => {
            if (id === 'custom') return;
            change({ path: id === 'start' ? [] : examples[id].split(' ') });
        }), button(t('Restart', 'Recomeçar'), () => change({ path: [] }), '', 'refresh'));
};

function dialogue() {
    const { line, reply, page, balance, blocked } = run;
    const actor = line?.speaker ?? reply.speaker;
    const info = page.outcome ? text(page.outcome.title) : name(actor);
    const choices = el('div', 'answers');
    if (run.path.length >= 32) {
        choices.append(el('p', 'note', t('The link holds 32 decisions. Step back to change one.',
            'O link guarda 32 decisões. Volte um passo para mudar uma delas.')));
    } else for (const [i, option] of (line?.choices ?? []).entries()) {
        const item = button([el('span', '', String(i + 1).padStart(2, '0')), text(option.text)],
            () => change({ path: [...run.path, option.id] }, true), 'choice');
        item.dataset.answer = option.id;
        item.setAttribute('aria-keyshortcuts', String(i + 1));
        item.disabled = !!option.disabled;
        choices.append(item);
        if (option.reason && option.reason !== blocked) choices.append(el('p', 'note', text(option.reason)));
    }
    const back = button(t('Undo', 'Voltar'), () => change({ path: run.path.slice(0, -1) }, true), '', 'undo');
    back.disabled = !run.path.length;
    back.id = 'back';
    const edit = button(t('Edit line', 'Editar fala'), () => {
        get('edit').open = true;
        editLine(lineId((line ?? reply).text));
        get('edit-' + lang).focus();
    }, '', 'feather');
    const previous = line && reply && reply !== line ? el('div', 'previous',
        el('p', 'kicker', name(reply.speaker)), el('p', '', text(reply.text))) : null;
    set(get('dialogue'), el('div', 'row', el('span', 'label', page.outcome ? t('Settlement', 'Acerto') :
        t('Current scene', 'Cena atual'))), el('h2', '', info),
        badLink || blocked ? el('p', 'error', badLink || text(blocked)) : null, previous,
        el('blockquote', '', text((line ?? reply).text)), choices,
        !run.path.length && el('p', 'note', scope),
        el('div', 'row', back, edit, get('edit-state')?.dataset.changed && t('Draft text', 'Texto em revisão')));
    const stats = el('div', '', el('p', 'objective', text(page.objective)),
        el('span', '', icon('coin'), ' ', t('Coins', 'Moedas'), ' · ', String(balance)),
        el('strong', '', page.proof ? t('Leak witnessed', 'Vazamento visto') :
            t('No proof yet', 'Sem prova')));
    stats.id = 'stats';
    get('dialogue').append(stats);
}

function render() {
    settings();
    dialogue();
    const route = el('div', 'row');
    const notes = el('ul');
    for (const [i, row] of run.history.entries()) {
        const item = button((i + 1) + ' · ' + text(row.choice.text), () => change({ path: run.path.slice(0, i) }));
        item.title = t('Reconsider this decision', 'Rever esta decisão');
        route.append(item);
    }
    for (const entry of run.page.clues) notes.append(el('li', '', text(entry)));
    set(get('record'), el('h2', '', t('Decisions', 'Decisões')), route,
        el('p', 'note', run.path.length ? t('Select a decision to return to the moment before it.',
            'Escolha uma decisão para voltar ao momento anterior.') :
            t('Answers appear here. The vessel study stays separate from the story.',
              'As respostas aparecem aqui. O estudo da talha funciona à parte da história.')),
        notes, run.page.log.length ? el('p', 'summary', text(run.page.log.at(-1))) : null);
    address();
}

// Mirror the street's numbered choices without consuming a translator's
// keystrokes or interrupting native range, select and text controls.
document.addEventListener('keydown', event => {
    if (event.defaultPrevented || event.repeat || event.ctrlKey || event.metaKey || event.altKey ||
        event.shiftKey || event.isComposing || !/^[1-4]$/.test(event.key) ||
        event.target.closest('input, textarea, select, [contenteditable], #edit')) return;
    const option = document.querySelectorAll('[data-answer]')[Number(event.key) - 1];
    if (!option || option.disabled) return;
    event.preventDefault();
    option.click();
});

// Keep proposed bilingual copy in memory. Only an explicit export writes a file.
const status = el('p', 'note');
status.id = 'edit-state';
status.setAttribute('role', 'status');
const selector = select('lines.offer', Object.keys(script).map(id => [id, id]), editLine,
    t('Choose line', 'Escolher fala'));
selector.id = 'line-id';
const fields = {};
for (const key of ['en', 'pt']) {
    const area = fields[key] = el('textarea');
    area.id = 'edit-' + key;
    area.lang = key === 'en' ? 'en' : 'pt-BR';
    area.rows = 3;
    area.required = true;
}
function editLine(key) {
    selector.value = key;
    for (const [lang, input] of Object.entries(fields)) {
        input.value = draft.lines[key][lang];
        input.maxLength = budget(key);
    }
    status.textContent = budget(key) + t(' characters per language.', ' caracteres por idioma.');
}
function update(next) {
    try {
        draft = readDraft(next);
        const count = Object.keys(script).filter(k => ['en', 'pt'].some(l => script[k][l] !== draft.lines[k][l])).length;
        status.dataset.changed = count ? 'yes' : '';
        editLine(selector.value);
        status.textContent = t('Changed pairs', 'Pares alterados') + ' · ' + count;
        render();
        return true;
    } catch (error) {
        status.textContent = t('Check this entry', 'Confira este campo') + ' · ' + error.message;
        return false;
    }
}
function applyLine() {
    const key = selector.value;
    const pair = { en: fields.en.value, pt: fields.pt.value };
    return update({ ...draft, lines: { ...draft.lines, [key]: pair } });
}
const file = el('input');
file.type = 'file';
file.accept = '.json';
file.hidden = true;
file.id = 'draft-file';
file.addEventListener('change', async () => {
    const [blob] = file.files;
    file.value = '';
    if (!blob) return;
    try {
        if (blob.size > 65536) throw new Error('Oversized draft');
        update(JSON.parse(await blob.text()));
    } catch {
        status.textContent = t('Choose a valid JSON draft smaller than 64 KiB.',
            'Escolha um rascunho JSON válido de até 64 KiB.');
    }
});
function download() {
    if (!applyLine()) return;
    const url = URL.createObjectURL(new Blob([JSON.stringify(draft, null, 2) + '\n'], { type: 'application/json' }));
    const anchor = link(url, 'water.lines.1');
    anchor.download = 'water-lines.json';
    anchor.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
}
get('edit-label').textContent = t('Revise the script · English and Portuguese', 'Revisar o roteiro · Português e inglês');
set(get('editor'), el('p', 'note', t(
    'Apply the pair to preview both versions here. The link keeps your choices. Export before changing languages or leaving to keep your draft.',
    'Aplique o par para ver as alterações aqui. O link guarda as escolhas. Exporte antes de trocar de idioma ou sair para guardar o rascunho.')),
    el('div', 'row', selector, button(t('Restore line', 'Restaurar fala'), () => {
        update({ ...draft, lines: { ...draft.lines, [selector.value]: script[selector.value] } });
    })), el('div', 'pair', label('English', fields.en), label('Português do Brasil', fields.pt)),
    el('div', 'row', button(t('Apply pair', 'Aplicar par'), applyLine, 'primary'),
        button(t('Export JSON', 'Exportar JSON'), download),
        button(t('Import JSON', 'Importar JSON'), () => file.click()), file), status);
set(get('foot-links'), el('span', 'note', scope),
    link('/Story/knock-lab.html?lang=' + lang, t('The Third Knock', 'A terceira batida')),
    street, link('/?lang=' + lang, t('Enter the city', 'Entrar na cidade')));
editLine('lines.offer');
render();
plate.selectCue(run.reply?.cue || run.line?.cue);

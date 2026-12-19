import { storyData, restoreStory } from './index.mjs';
import { mountMargins } from './margins.mjs';
import { validateStory, MAX_DRAFT_BYTES } from './validate.mjs';
import { defaults, locate, rehearse } from './rehearse.mjs';
import { catalog } from '../Systems/index.mjs';
import {
    PLAY_DRAFT, LOCAL_DRAFT, LANGUAGE, Draft, formatScript, parseScript,
    buildScenes, rankScene, search, ask, insert
} from './desk.mjs';
import { el, add, set, svg, button, icon, active, identify, label, link, select, quantity } from './dom.mjs';
import { inspector, lines, propsLabel } from './inspector.mjs';

const $ = id => document.getElementById(id);
const modal = $('modal');
const draft = new Draft();
const project = () => draft.data;
const langName = { en: 'en', pt: 'pt-BR' };
let language = navigator.language.toLowerCase().startsWith('pt') ? 'pt' : 'en';
let pendingDraft = null;
try {
    const stored = localStorage.getItem(LANGUAGE);
    if (Object.hasOwn(langName, stored)) language = stored;
    const raw = JSON.parse(localStorage.getItem(LOCAL_DRAFT));
    if (raw?.script) {
        const { data } = parseScript(raw.script);
        if (raw.original === draft.base) draft.data = data;
        else pendingDraft = data;
    }
} catch { /* An unavailable or incompatible cache never replaces story.json. */ }
const requestedLanguage = new URLSearchParams(location.search).get('lang');
if (Object.hasOwn(langName, requestedLanguage)) language = requestedLanguage;
const t = (en, pt) => language === 'pt' ? pt : en;
const local = text => text?.[language] ?? '';
const resultLabel = key => ({
    won: t('Win', 'Vitória'), lost: t('Lose', 'Derrota'), yielded: t('Yield', 'Rendição')
})[key];
const compact = n => n.toLocaleString(langName[language]);
let check = validateStory(project());
let routes = check;
let scenes = buildScenes(project(), check);
let node = scenes[0].root, scene = scenes[0], variant = -1, reply = -1, tab = 'lines';
let query = '', mode = 'graph', options = { ...defaults }, test = null;
let revision = 0, waiting = false, saved = true, debounce, worker;
let notebook;
let noticeTimer;
const narrow = () => window.matchMedia('(max-width: 1000px)').matches;
const row = () => node.startsWith('#') ? project().endings[node.slice(1)] : project().nodes[node];
const speaker = () => project().speakers[scene.speaker];
const segment = id => scenes.find(s => s.vertices.includes(id));
const panel = view => {
    $('workspace').dataset.view = view;
    for (const b of $('panels').children) active(b, b.dataset.panel === view);
};
const statLabel = stat => local(catalog.stats[stat.name].name) + ' ' + stat.min;

function notify(message, warning = false) {
    clearTimeout(noticeTimer);
    const area = $('notice');
    area.textContent = message;
    area.className = warning ? 'show alert' : 'show';
    noticeTimer = setTimeout(() => { area.className = ''; }, warning ? 6500 : 3600);
}

function showDialog(title, content, actions = []) {
    const close = button(null, () => modal.close(), 'icon-btn', 'close', t('Close', 'Fechar'));
    set(modal, el('div', 'dialog-top', identify(el('h3', '', title), 'modal-title'), close),
        el('div', 'dialog-body scroll', content), actions.length && el('div', 'dialog-actions', actions));
    if (!modal.open) modal.showModal();
}
function persist() {
    if (!check.ok) return;
    try {
        if (draft.changed)
            localStorage.setItem(LOCAL_DRAFT, JSON.stringify({ original: draft.base, script: JSON.stringify(project()) }));
        else localStorage.removeItem(LOCAL_DRAFT);
        saved = true;
    } catch { saved = false; }
}
function accept(status, at) {
    if (revision !== at || !waiting) return;
    waiting = false;
    check = status;
    if (check.ok) {
        routes = check;
        persist();
    }
    statusBar();
    if (mode === 'test' && check.ok && test) {
        test = rehearse(test.story.history, { ...options, data: project() });
        paintRun();
    }
}
function verify() {
    clearTimeout(debounce);
    if (waiting) accept(validateStory(project()), revision);
    return check.ok;
}
function schedule() {
    waiting = true;
    revision++;
    clearTimeout(debounce);
    debounce = setTimeout(() => {
        if (worker) worker.postMessage({ revision, script: project() });
        else verify();
    }, 310);
    statusBar();
}
function edit(change, target) {
    draft.edit(change, target);
    schedule();
    if (mode === 'graph') {
        const y = $('flow').scrollTop;
        paintBranches();
        $('flow').scrollTop = y;
    }
}
function change(fn) {
    const y = $('form').scrollTop;
    draft.edit(fn);
    schedule();
    verify();
    paint();
    $('form').scrollTop = y;
}
function navigate(id, index = -1, alt = -1) {
    scene = segment(id) ?? scenes[0];
    node = scene.vertices.includes(id) ? id : scene.root;
    const active = row();
    reply = active?.choices?.[index] ? index : -1;
    variant = active?.variants?.[alt] ? alt : -1;
    tab = 'lines';
    draft.group = null;
    $('flow').scrollTop = 0;
    $('form').scrollTop = 0;
}
function jump(id, index = -1, alt = -1) {
    if (mode === 'test') mode = 'graph';
    navigate(id, index, alt);
    panel('stage');
    paint();
}
function currentPath() {
    const c = row()?.choices?.[reply];
    const path = routes.examples[c ? node + '/' + c.id : node + '.' + (variant >= 0 ? variant : 'base')];
    return path ?? routes.paths[node] ?? [];
}
function previewNotes() {
    if (!verify()) return diagnostics();
    notebook ??= mountMargins({
        preview: true,
        getLanguage: () => language,
        getStory: () => mode === 'test' ? test.story : restoreStory({ version: 1, history: currentPath() }, { data: project() })
    });
    notebook.openJournal();
}
function afterReplace(id, index = -1, alt = -1) {
    mode = 'graph';
    query = '';
    schedule();
    verify();
    scenes = buildScenes(project(), routes);
    navigate(id, index, alt);
    paint();
}
function undo(redo = false) {
    if (draft.move(redo)) afterReplace(node, reply, variant);
}
function pickReply(index) {
    reply = index;
    tab = 'lines';
    $('form').scrollTop = 0;
    if (mode === 'graph') paintBranches();
    paintInspector();
    if (narrow()) panel('inspector');
}
function pickVariant(n) {
    variant = n;
    if (mode === 'test') startPreview();
    else { paintBranches(); paintInspector(); }
}

function scriptDialog() {
    const content = el('div', '', el('h4', '', t('Title', 'Título')), lines(project(), 'title', edit, t, 50),
        el('h4', '', t('Opening', 'Abertura')), lines(project(), 'hook', edit, t));
    showDialog(t('Quest introduction', 'Abertura da missão'), content,
        [button(t('Done', 'Pronto'), () => { modal.close(); paint(); }, 'primary')]);
}

function diagnostics() {
    verify();
    const data = check.stats;
    const body = el('div');
    if (data) {
        const numbers = el('dl', 'numbers');
        for (const [title, value] of [[t('Lines', 'Falas'), data.nodes], [t('Replies', 'Respostas'), data.responses],
            [t('Objectives', 'Objetivos'), data.stages], [t('Endings', 'Finais'), data.endings],
            [t('Story states', 'Estados da história'), data.states], [t('Longest route', 'Rota mais longa'), data.longest]]) {
            numbers.append(el('div', '', el('dt', '', title), el('dd', '', compact(value))));
        }
        body.append(numbers);
    }
    if (check.ok) body.append(el('p', 'hint', t(
        'Every branch has a way to finish without money, food or a skill check. The route check also covers the three staff outcomes and both languages.',
        'Toda rota pode terminar sem moedas, pão ou teste de atributo. A análise também cobre os três resultados do duelo e os dois idiomas.')));
    for (const message of [...check.errors, ...check.warnings].slice(0, 10)) {
        const target = message.match(/^nodes\.([a-z0-9_]+)/)?.[1];
        const issue = target ? button(message, () => { modal.close(); jump(target); panel('inspector'); }, 'issue') : el('p', 'issue', message);
        body.append(issue);
    }
    body.append(el('h4', '', t('Drafts on this device', 'Rascunhos neste dispositivo')),
        el('p', 'hint', t(
            'This desk keeps the last valid edit in this browser. Export JSON to share your work. Play draft opens a separate save in the district.',
            'A mesa guarda a última edição válida neste navegador. Exporte o JSON para compartilhar. Jogar rascunho usa uma partida separada no bairro.')));
    const reset = button(t('Restore original', 'Restaurar original'), () => {
        draft.replace(storyData);
        afterReplace(null);
        modal.close();
        notify(t('Original restored. Undo brings back your edits.', 'Original restaurado. Use Desfazer para recuperar as alterações.'));
    }, 'secondary', 'refresh');
    reset.disabled = !draft.changed;
    showDialog(t('Script checks', 'Verificação do roteiro'), body, [reset, button(t('Done', 'Pronto'), () => modal.close(), 'primary')]);
}

function download(data) {
    const a = link(URL.createObjectURL(new Blob([formatScript(data)], { type: 'application/json' })), '', '');
    a.download = 'story.json';
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 5000);
}
function submit(play) {
    if (!verify()) return diagnostics();
    if (!play) return download(project());
    try { localStorage.setItem(PLAY_DRAFT, JSON.stringify(project())); }
    catch {
        notify(t('Storage unavailable. Export JSON and import it in the workshop.',
            'Armazenamento indisponível. Exporte o JSON e importe na oficina.'), true);
        return;
    }
    location.assign('/?draft=1');
}
async function loadFile() {
    const file = $('import').files[0];
    if (!file) return;
    $('import').value = '';
    try {
        if (file.size > MAX_DRAFT_BYTES) throw new RangeError('1 MiB');
        const { data } = parseScript(await file.text());
        draft.replace(data);
        afterReplace(null);
        notify(t('Draft loaded. Undo returns to the previous text.', 'Rascunho aberto. Desfazer recupera o texto anterior.'));
    } catch (error) {
        notify(t('Could not open this draft. ', 'Não foi possível abrir o rascunho. ') +
            (error instanceof SyntaxError ? t('Check the JSON.', 'Confira o JSON.') : error.message), true);
    }
}

function newDialogue(index = -1) {
    const aside = index === -1;
    const text = { a: { en: '', pt: '' }, b: { en: '', pt: '' } };
    const first = aside ? t('Ask a question', 'Fazer uma pergunta') : local(speaker().name);
    const second = aside ? local(speaker().name) : t('Player reply', 'Resposta do jogador');
    const write = fn => fn();
    const warning = el('p', 'issue');
    const content = el('div', '', el('p', 'hint', aside
        ? t('The answer returns here with no cost or change to the story.',
            'Depois da resposta, a conversa volta a este ponto sem cobrar nem mudar a história.')
        : t('This line comes after the selected response. Existing costs and events stay on that response.',
            'A nova fala vem depois da resposta escolhida. Os custos e eventos continuam nessa resposta.')),
        el('h4', '', first), lines(text, 'a', write, t, aside ? 65 : 150, first),
        el('h4', '', second), lines(text, 'b', write, t, aside ? 150 : 65, second), warning);
    const save = () => {
        const trial = structuredClone(project());
        const id = aside ? ask(trial, node, text.a, text.b) : insert(trial, node, index, text.a, text.b);
        const result = validateStory(trial);
        if (!result.ok) {
            warning.textContent = t('Check both languages. ', 'Confira os dois idiomas. ') + result.errors[0];
            return;
        }
        modal.close();
        draft.replace(trial);
        afterReplace(id);
        panel('stage');
    };
    showDialog(aside ? t('New question', 'Nova pergunta') : t('Insert a line', 'Inserir fala'), content, [
        button(t('Cancel', 'Cancelar'), () => modal.close(), 'secondary'),
        button(t('Add to scene', 'Adicionar à cena'), save, 'primary', 'add')
    ]);
    content.querySelector('textarea').focus();
}

function paintToolbar() {
    document.documentElement.lang = langName[language];
    document.title = t('Story desk', 'Mesa de roteiro') + ' · Constantinople 1150';
    const left = el('div', 'brand',
        link('/workshop.html', t('Workshop', 'Oficina'), 'backlink', 'back'),
        el('div', 'identity', Object.assign(el('img'), { src: 'seal.svg', alt: '', width: 40, height: 40 }),
            el('h1', '', t('Story desk', 'Mesa de roteiro'))));
    const locale = el('div', 'locale');
    for (const lang of ['en', 'pt']) {
        const toggle = button(lang.toUpperCase(), () => {
            language = lang;
            try { localStorage.setItem(LANGUAGE, lang); } catch { /* Tab only. */ }
            paint();
        }, 'small', null, lang === 'en' ? 'English' : 'Português (Brasil)');
        locale.append(active(toggle, language === lang));
    }
    const undoTools = el('div', 'undo',
        identify(button(null, () => undo(), 'icon-btn', 'undo', t('Undo', 'Desfazer') + ' · Ctrl Z'), 'undo'),
        identify(button(null, () => undo(true), 'icon-btn', 'redo', t('Redo', 'Refazer') + ' · Ctrl Y'), 'redo'));
    const open = button(el('span', '', t('Import', 'Importar')), () => $('import').click(), 'action', 'import', t('Import JSON', 'Importar JSON'));
    const exportBtn = button(el('span', '', t('Export', 'Exportar')), () => submit(false), 'action', 'export',
        t('Export JSON', 'Exportar JSON') + ' · Ctrl S');
    const play = button(t('Play draft', 'Jogar rascunho'), () => submit(true), 'primary', 'play',
        t('Play this draft in a separate district save', 'Jogar o rascunho em uma partida separada'));
    set($('toolbar'), left,
        el('div', 'actions', locale, undoTools, identify(open, 'open'), identify(exportBtn, 'export'), identify(play, 'play')));
    const mobile = $('panels');
    mobile.setAttribute('aria-label', t('Panels', 'Painéis'));
    set(mobile);
    for (const [key, title, symbol] of [['scenes', t('Scenes', 'Cenas'), 'script'],
        ['stage', t('Branches', 'Caminhos'), 'graph'], ['inspector', t('Edit', 'Editar'), 'feather']]) {
        const b = button(title, () => panel(key), 'tab', symbol);
        b.dataset.panel = key;
        mobile.append(active(b, $('workspace').dataset.view === key));
    }
}

function statusBar() {
    const ready = !waiting && check.ok;
    const diagnostic = waiting ? t('Checking…', 'Verificando…') : !check.ok ? t('Check script', 'Revisar roteiro')
        : check.warnings.length ? t('Check line length', 'Revisar tamanho') : t('Routes verified', 'Rotas verificadas');
    const sub = waiting ? t('Unsaved edits', 'Alterações pendentes') : !check.ok ? t('Last valid edit kept', 'Última versão válida mantida')
        : !saved ? t('Export to keep a copy', 'Exporte para guardar') : draft.changed
            ? t('Draft saved locally', 'Rascunho salvo aqui') : compact(check.stats.states) + t(' states', ' estados');
    const btn = button([
        el('span', 'tick', icon(waiting ? 'refresh' : ready && !check.warnings.length ? 'check' : 'alert')),
        el('span', 'status-copy', el('strong', '', diagnostic), el('small', '', sub)), icon('next')
    ], diagnostics, !waiting && (!ready || check.warnings.length) ? 'status warn' : 'status');
    set($('condition'), btn);
    $('undo').disabled = !draft.undo.length;
    $('redo').disabled = !draft.redo.length;
    $('export').disabled = $('play').disabled = !waiting && !ready;
    for (const id of ['export', 'play']) $(id).setAttribute('aria-busy', String(waiting));
}

function paintScenes() {
    const input = identify(el('input'), 'find');
    Object.assign(input, {
        type: 'search', value: query, placeholder: t('Find dialogue', 'Buscar diálogo'),
        autocomplete: 'off', spellcheck: false
    });
    input.setAttribute('aria-label', t('Find a line in either language', 'Buscar fala em qualquer idioma'));
    input.addEventListener('input', () => {
        query = input.value;
        $('scene-list').scrollTop = 0;
        paintList();
    });
    input.addEventListener('keydown', e => {
        if (e.key === 'Enter') $('scene-list').querySelector('button')?.click();
    });
    $('scenes').setAttribute('aria-label', t('Scenes', 'Cenas'));
    set($('search'), el('div', 'subhead', el('h3', '', t('Scenes', 'Cenas')),
        button(null, scriptDialog, 'icon-btn', 'book', t('Quest introduction', 'Abertura da missão'))),
        el('label', 'search-box', icon('search'), input, el('kbd', '', 'Ctrl K')));
    paintList();
}

function paintList() {
    const list = $('scene-list');
    const scroll = list.scrollTop;
    set(list);
    if (query.trim()) {
        const results = search(project(), query);
        list.append(el('p', 'eyebrow', results.length + t(' matches', ' resultados')));
        for (const hit of results) {
            list.append(button([
                el('code', 'key', hit.speaker ? local(hit.speaker.name) : t('Ending', 'Final')),
                el('span', '', local(hit.line))
            ], () => jump(hit.id, hit.choice, hit.variant), 'hit'));
        }
        if (!results.length) list.append(el('p', 'hint', t('Try a speaker’s name or a phrase.', 'Tente um nome ou trecho da fala.')));
    } else {
        for (const [i, [id, chapter]] of Object.entries(project().chapters).entries()) {
            const items = scenes.filter(s => s.chapter === id);
            if (!items.length) continue;
            list.append(el('div', 'chapter', el('span', 'chapter-n', String(i + 1).padStart(2, '0')),
                el('span', '', local(chapter.title))));
            for (const item of items) {
                const actor = project().speakers[item.speaker];
                const name = local(project().nodes[item.root].heading ?? actor.place);
                const b = button([
                    el('span', 'scene-n', item.number),
                    el('span', 'scene-copy', el('strong', '', name), el('small', '', local(actor.name)))
                ], () => jump(item.root), 'scene');
                b.dataset.scene = item.root;
                if (item.root === scene.root) b.setAttribute('aria-current', 'step');
                list.append(b);
            }
        }
    }
    list.scrollTop = scroll;
}

function paintBanner() {
    const source = { anna: 'Oven', irene: 'Court', leon: 'Mese', well: 'Court', milion: 'DawnApproach' };
    const title = local(project().nodes[scene.root].heading ?? speaker().name);
    const top = el('div', 'banner-head', el('span', 'eyebrow', t('Scene ', 'Cena ') + scene.number,
        el('span', 'sep', '◆'), local(speaker().place)), el('h2', '', title));
    const graph = active(button(t('Branches', 'Caminhos'), () => { mode = 'graph'; paint(); }, 'tab', 'graph'), mode === 'graph');
    const preview = active(button(t('Rehearse', 'Ensaiar'), () => {
        if (mode !== 'test') startPreview();
    }, 'tab', 'play', t('Test from this line with a disposable character', 'Testar esta fala com um personagem temporário')), mode === 'test');
    const backdrop = Object.assign(el('img', 'backdrop'), { src: '/assets/preview/' + source[scene.speaker] + '.png', alt: '' });
    const notesTitle = t('City notes', 'Notas da cidade');
    const notes = button(el('span', '', notesTitle), previewNotes, 'tab', 'book', notesTitle);
    const trial = link('./pursuit-lab.html?lang=' + language, el('span', '', t('Pursuit', 'Perseguição')), 'tab', 'tune');
    const telling = link('./table-lab.html?lang=' + language, el('span', '', t('Endings', 'Desfechos')), 'tab', 'outcome');
    // Keep an unexported script open in the original tab.
    trial.title = t('Rehearse the pursuit in a new tab', 'Ensaiar a perseguição em outra aba');
    telling.title = t('Compare endings of The Overturned Table in a new tab',
        'Comparar desfechos de A banca virada em outra aba');
    for (const tool of [trial, telling]) {
        tool.target = '_blank';
        tool.rel = 'noopener';
        tool.setAttribute('aria-label', tool.title);
    }
    const buttons = el('div', 'modes', identify(graph, 'graph'), identify(preview, 'rehearse'),
        identify(notes, 'margins'), identify(trial, 'pursuit'), identify(telling, 'telling'));
    set($('banner'), backdrop, top, buttons);
}

function dialogueTitle(actor, current, prop) {
    const content = el('div', 'cue-meta',
        el('span', 'actor', icon('diamond'), local(actor.name)),
        el('code', 'key', current));
    if (prop) content.append(el('span', 'prop', t(...propsLabel[prop])));
    return content;
}

function costs(c) {
    const labels = [];
    if (c.stat) labels.push(statLabel(c.stat));
    const values = c.delta;
    const n = v => (v > 0 ? '+' : '') + v;
    if (values?.coins) labels.push(n(values.coins) + (Math.abs(values.coins) === 1 ? t(' coin', ' moeda') : t(' coins', ' moedas')));
    for (const [item, count] of Object.entries(values?.items ?? {}))
        labels.push(n(count) + ' ' + local(catalog.items[item].name));
    if (values?.xp) labels.push('+' + values.xp + ' XP');
    if (!labels.length) return null;
    return el('small', 'costs', labels.join(' · '));
}

function targets(c) {
    if (c.close) return el('span', 'dest quiet', icon('door'), t('Close', 'Sair'));
    const ids = routes.links.filter(e => e.from === node && e.choice === c.id).map(link => link.to);
    const group = el('span', 'destinations');
    for (const id of ids) {
        const target = segment(id);
        const name = id === '@' ? t('Duel', 'Duelo') : id.startsWith('#') ? t('Ending', 'Final')
            : target !== scene && target ? local(project().speakers[target.speaker].name) : id;
        const label = c.back ? t('Back', 'Voltar') : name;
        const b = button([el('span', '', label), icon(c.back ? 'back' : 'next')], () => jump(id), 'dest',
            null, t('Open ', 'Abrir ') + id);
        b.dataset.to = id;
        group.append(b);
    }
    return group;
}

function paintBranches() {
    const board = el('div', 'branch-board');
    const line = row();
    if (node === '@') {
        board.append(el('div', 'speech selected', dialogueTitle(speaker(), node, 'staff'),
            el('p', 'words', local(project().duel.objective))));
        const list = el('ol', 'branch-list');
        for (const [key, id] of Object.entries(project().duel.outcomes))
            list.append(el('li', 'branch', button([resultLabel(key), icon('next')], () => jump(id), 'choice')));
        board.append(list);
    } else {
        const text = local(line.variants?.[variant]?.text ?? line.text);
        const heading = line.speaker ? dialogueTitle(speaker(), node, line.prop) :
            el('div', 'cue-meta', el('span', 'actor', icon('outcome'), local(line.title)), el('code', 'key', node));
        const say = button([heading, el('span', 'words', text || '…')], () => pickReply(-1), 'speech' + (reply < 0 ? ' selected' : ''));
        say.dataset.node = node;
        board.append(say);
        const list = el('ol', 'branch-list');
        for (const [i, c] of (line.choices ?? []).entries()) {
            const label = el('span', 'choice-text', el('span', '', local(c.text) || '…'), costs(c));
            if (c.all?.length) label.append(el('small', 'costs', icon('lock'), c.all.join(' + ')));
            const b = button([el('span', 'digit', i + 1), label], () => pickReply(i), 'choice');
            b.dataset.reply = c.id;
            list.append(el('li', 'branch' + (reply === i ? ' selected' : ''), b, targets(c)));
        }
        if (line.choices) board.append(list);
        if (line.choices?.length < 4) board.append(button(t('Add a question', 'Adicionar pergunta'),
            () => newDialogue(), 'new-branch', 'add'));
    }
    set($('flow'), board);
}

function paintThread() {
    const host = $('thread');
    host.setAttribute('aria-label', t('Scene map', 'Mapa da cena'));
    const rank = rankScene(scene);
    const width = 92, height = 34, padding = 22;
    const frame = el('div', 'map-frame');
    frame.style.width = (width * rank.columns) + 'px';
    frame.style.height = (height * rank.rows + padding * 2) + 'px';
    const path = svg('svg', { width: '100%', height: '100%', 'aria-hidden': 'true' });
    frame.append(path);
    const coordinate = ({ x, y }) => ({ x: width * (x + .5), y: padding + height * (y + .5) });
    for (const edge of scene.links) {
        const a = coordinate(rank.points.get(edge.from)), b = coordinate(rank.points.get(edge.to));
        const mid = (a.x + b.x) / 2;
        const offset = b.x - a.x > width ? (a.y <= height * rank.rows / 2 + padding ? -34 : 34) : 0;
        const d = offset
            ? ['M', a.x, a.y, 'C', a.x + 8, a.y + offset, b.x - 8, b.y + offset, b.x, b.y]
            : ['M', a.x, a.y, 'C', mid, a.y, mid, b.y, b.x, b.y];
        path.append(svg('path', {
            d: d.join(' '), class: edge.from === node || edge.to === node ? 'thread bright' : 'thread'
        }));
    }
    let focus;
    for (const [id, point] of rank.points) {
        const { x, y } = coordinate(point);
        const name = id === '@' ? t('Duel', 'Duelo') : id.startsWith('#') ? id.slice(1) : id;
        const b = button(name, () => jump(id), 'stop', null,
            id === '@' ? local(project().duel.objective) : local(project().nodes[id]?.text ?? project().endings[id.slice(1)]?.text));
        if (id === node) { b.setAttribute('aria-current', 'step'); focus = b; }
        if (id.startsWith('#')) b.classList.add('end');
        b.dataset.vertex = id;
        Object.assign(b.style, { left: x + 'px', top: y + 'px' });
        frame.append(b);
    }
    const scroll = el('div', 'map-scroll', frame);
    set(host, el('div', 'map-key', icon('graph'), t('Scene map', 'Mapa da cena'),
        el('span', 'key', scene.vertices.length + t(' cues', ' falas'))), scroll);
    if (focus) scroll.scrollLeft = Math.max(0, focus.offsetLeft - scroll.clientWidth / 2);
}

function showTest(sim, prefer) {
    test = sim;
    mode = 'test';
    const chosen = sim.conversations.find(c => c.node === prefer) ?? sim.conversations[0];
    const id = sim.info.ending ? '#' + sim.info.ending.id : sim.info.duel ? '@' : chosen?.node;
    const line = project().nodes[id] ?? project().endings[sim.info.ending?.id];
    const activeText = sim.info.ending?.text ?? chosen?.text;
    const index = line?.variants?.findIndex(v => v.text === activeText) ?? -1;
    navigate(id, -1, index);
    paint();
    panel('stage');
    if (sim.blocked) notify(local(sim.blocked.reason) + ' · ' + sim.blocked.step, true);
}
function startPreview() {
    if (!verify()) return diagnostics();
    const { settings, result } = locate(currentPath(), { data: project(), ...options });
    const { build, bread, coins } = settings;
    const switched = build !== options.build || bread !== options.bread || coins !== options.coins;
    options = { build, bread, coins };
    showTest(result, node);
    if (switched) notify(t('Test supplies or background adjusted to reach this line.',
        'Itens ou origem ajustados para chegar a esta fala.'));
}
function follow(history, prefer) {
    if (!verify()) return diagnostics();
    showTest(rehearse(history, { ...options, data: project() }), prefer);
}
function paintRun() {
    const board = el('div', 'rehearsal');
    const { game, story, conversations, info } = test;
    const step = story.history;
    const resources = (name, title, max) => label(title, quantity(options[name], 0, max, value => {
        options[name] = value;
        follow(step, node);
    }, title));
    const origin = t('Background', 'Origem');
    const builds = select(options.build, Object.values(catalog.builds).map(b => [b.id, local(b.name)]), value => {
        options.build = value;
        follow(step, node);
    }, origin);
    const back = button(null, () => follow(step.slice(0, -1)), 'icon-btn', 'undo', t('Undo one step', 'Voltar um passo'));
    back.disabled = !step.length;
    const restart = button(null, () => follow([]), 'icon-btn', 'refresh', t('Start over', 'Recomeçar'));
    board.append(el('div', 'resources', label(origin, builds),
        resources('coins', t('Start coins', 'Moedas iniciais'), 99), resources('bread', t('Loaves', 'Pães'), 3), back, restart));
    const bag = el('div', 'bag', el('span', '', icon('coin'), game.coins),
        el('span', '', icon('points'), game.xp + ' XP'));
    for (const [item, count] of Object.entries(game.inventory)) {
        if (catalog.items[item].kind === 'quest' || item === 'bread')
            bag.append(el('span', '', local(catalog.items[item].name), count > 1 ? ' × ' + count : ''));
    }
    board.append(bag);
    const aim = el('p', 'objective', icon(info.complete ? 'outcome' : 'pin'), local(info.objective));
    board.append(aim);
    if (info.complete) {
        board.append(el('div', 'speech', el('div', 'cue-meta actor', t('Ending', 'Final')),
            el('p', 'words', local(info.ending.text))),
            button(t('Try another route', 'Testar outra rota'), () => follow([]), 'secondary wide', 'refresh'));
    } else if (info.duel) {
        const options = el('div', 'forced');
        for (const [entry, id] of Object.entries(project().duel.outcomes)) {
            options.append(button(resultLabel(entry), () => follow([...step, '@/' + entry], id), 'secondary'));
        }
        board.append(el('p', 'hint', t('Choose the result here. Play draft to fight in the district.',
            'Escolha o resultado aqui. Use Jogar rascunho para lutar no bairro.')), options);
    } else {
        if (conversations.length > 1) {
            const who = el('div', 'picks');
            for (const c of conversations) {
                who.append(active(button(local(project().speakers[c.speaker].name),
                    () => showTest(test, c.node), 'small'), node === c.node));
            }
            board.append(who);
        }
        const line = conversations.find(c => c.node === node) ?? conversations[0];
        board.append(el('div', 'speech', dialogueTitle(project().speakers[line.speaker], line.node, line.prop),
            el('p', 'words', local(line.text))));
        const choices = el('div', 'run-choices');
        for (const [i, c] of line.choices.entries()) {
            const next = project().nodes[line.node].choices.find(choice => choice.id === c.id);
            const press = button([
                el('span', 'digit', i + 1),
                el('span', 'choice-text', local(c.text), c.reason
                    ? el('small', 'reason', icon('lock'), local(c.reason)) : costs(c)), icon('next')
            ], () => follow([...step, line.node + '/' + c.id], next.next ?? next.back), 'choice');
            press.dataset.try = c.id;
            press.disabled = c.disabled;
            choices.append(press);
        }
        board.append(choices);
    }
    const journal = el('details', 'transcript', el('summary', '', t('Journal and flags', 'Diário e marcas')));
    for (const entry of info.log) journal.append(el('p', 'hint', local(entry.text)));
    journal.append(el('p', 'key flags', story.flags.join(' · ') || '—'));
    board.append(journal);
    set($('flow'), board);
}

function paintInspector() {
    const controls = {
        edit, change, chooseTab: id => { tab = id; $('form').scrollTop = 0; paintInspector(); },
        pickReply, pickVariant, jump, askQuestion: () => newDialogue(), extend: newDialogue,
        preview: startPreview, openScript: scriptDialog
    };
    const { bar, form } = inspector({
        data: project(), row: row(), scene, t, lang: language, tab, reply, node, variant, speaker: speaker(), controls
    });
    $('inspector').setAttribute('aria-label', t('Edit script', 'Editar roteiro'));
    set($('tabs'), bar);
    set($('form'), form);
}
function paint() {
    $('workspace').dataset.mode = mode;
    paintToolbar();
    paintScenes();
    paintBanner();
    if (mode === 'graph') paintBranches();
    else paintRun();
    paintThread();
    paintInspector();
    statusBar();
}

$('import').addEventListener('change', loadFile);
document.addEventListener('pointerdown', () => { $('notice').className = ''; });
document.addEventListener('keydown', e => {
    if (modal.open || notebook?.active || !(e.ctrlKey || e.metaKey) || e.altKey) return;
    const key = e.key.toLowerCase();
    if (key === 'k') {
        e.preventDefault();
        panel('scenes');
        $('find').focus();
        $('find').select();
    } else if (key === 's') {
        e.preventDefault();
        submit(false);
    } else if ((key === 'z' || key === 'y') && !e.target.matches('input,textarea,select')) {
        e.preventDefault();
        undo(e.shiftKey || key === 'y');
    }
});
document.addEventListener('focusout', e => { if (e.target === draft.group) draft.group = null; });
window.addEventListener('beforeunload', event => {
    if (!verify() || (draft.changed && !saved)) {
        event.preventDefault();
        event.returnValue = true;
    }
});
try {
    worker = new Worker(new URL('./check-worker.mjs', import.meta.url), { type: 'module' });
    worker.addEventListener('message', ({ data }) => accept(data.check, data.revision));
    worker.addEventListener('error', () => {
        worker?.terminate();
        worker = null;
        verify();
    });
} catch { /* Synchronous validation is available on older engines. */ }

paint();
if (!pendingDraft && new URLSearchParams(location.search).get('notes') === '1') previewNotes();
if (pendingDraft) {
    showDialog(t('Earlier draft found', 'Rascunho anterior'), el('p', 'hint', t(
        'The source script changed. Save a copy of the earlier version or continue with the current script.',
        'O roteiro original mudou. Guarde uma cópia da versão anterior ou continue com a atual.')), [
        button(t('Export previous', 'Exportar anterior'), () => download(pendingDraft), 'secondary', 'export'),
        button(t('Use previous', 'Usar anterior'), () => {
            draft.replace(pendingDraft); afterReplace(null); modal.close();
        }, 'secondary'),
        button(t('Continue', 'Continuar'), () => { modal.close(); persist(); }, 'primary')
    ]);
}

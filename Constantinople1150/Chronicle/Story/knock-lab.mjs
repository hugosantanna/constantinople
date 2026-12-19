import { el, set, button, icon, identify, link, label, select, svg } from './dom.mjs';
import { addresses, arrivals, cases, compare, edit, findThird, practise, readLink, writeLink } from './knock-rehearse.mjs';
import { tableTitles, knockTitles } from './chapter-titles.mjs';
import { copy } from './knock-data.mjs';
import { example, readTable, writeLink as writeTable } from './table-rehearse.mjs';

const $ = id => document.getElementById(id);
let page = readLink(new URLSearchParams(location.search));
const undo = [];
const t = (en, pt) => page.lang === 'pt' ? pt : en;
const l = data => data[page.lang];
const action = (id, text, fn, glyph, cls = '') => identify(button(text, fn, cls, glyph), id);
const p = text => el('p', '', text);
const tag = text => el('span', 'tag', text);
const heading = text => el('h2', '', text);
const option = (id, text, options, current, change) =>
    label(text, identify(select(current, options, change, text), id));
const ordinal = i => ['I', 'II', 'III · A', 'III · B'][i];
const details = (id, text, ...body) =>
    identify(el('details', '', el('summary', '', text), el('div', 'transcript', ...body)), id);
const recipient = id => ({
    milion: t('Traveller', 'Viajante'), well: t('Zoe', 'Zoé'), irene: t('Reader', 'Leitor')
})[id];
const plan = id => ({
    decoy: t('Two decoys', 'Duas iscas'), plain: t('Letter only', 'Só a carta'),
    relay: t('Via ', 'Por ') + ({ maria: 'Maria', petros: t('Petros', 'Pedro'), leon: t('Leon', 'Leão') }[page.link.helper] ?? '')
})[id];
const arrival = id => ({
    crowd: t('Escaped', 'Despiste'), guard: t('Blocked', 'Defesa'), clean: t('Unseen', 'Discrição')
})[id];
const choice = id => ({
    keep: t('Keep', 'Guardar'), share: t('Share', 'Contar'), knock: t('Knock', 'Bater')
})[id];

let timer;
function tell(text) {
    clearTimeout(timer);
    set($('notice'), text);
    timer = setTimeout(() => set($('notice')), 4300);
}

function address() {
    const url = new URL(location.pathname, location.href);
    url.search = writeLink(page);
    return url.href;
}

async function share() {
    const url = address();
    try {
        await navigator.clipboard.writeText(url);
        tell(t('Both replies copied in one link.', 'As duas respostas no mesmo link. Link copiado.'));
    } catch {
        clearTimeout(timer);
        const input = Object.assign(el('input'), { type: 'text', readOnly: true, value: url });
        input.setAttribute('aria-label', t('Link to both replies', 'Link para as duas respostas'));
        set($('notice'), input, button(null, () => { set($('notice')); $('copy').focus(); },
            '', 'close', t('Close', 'Fechar')));
        input.select();
    }
}

function update(next, focus, remember = true) {
    if (remember) {
        undo.push(writeLink(page));
        if (undo.length > 50) undo.shift();
    }
    page = next;
    draw();
    const field = $(focus);
    const target = field && !field.disabled ? field : $('locale');
    target.focus({ preventScroll: true });
    const box = target.getBoundingClientRect();
    if (box.top < 0 || box.bottom > innerHeight) target.scrollIntoView({ block: 'nearest' });
    if (page.repaired.length) tell(t(
        'An earlier choice closes that route. The changed letters are marked.',
        'Uma escolha anterior fechou essa opção. Veja as cartas marcadas.'));
}

function revise(i, property, value) {
    const rows = page.rows.map((row, n) => n === i ? edit(row, { [property]: value }) : row);
    update(compare({ ...page, rows }), cases[i] + '-' + property);
}

function bar() {
    const title = t('Two replies', 'Duas respostas');
    document.title = title + ' · ' + l(copy.title) + ' · Constantinople 1150';
    document.documentElement.lang = t('en', 'pt-BR');
    const previous = example(readTable(), page.ending);
    const href = './table-lab.html?' + writeTable({ lang: page.lang, run: previous });
    const back = link(href, el('span', '', t('A Second Telling', 'Outra versão')), 'back', 'back');
    const prev = action('undo', el('span', '', t('Undo', 'Desfazer')), () => {
        const last = readLink(undo.pop());
        update({ ...last, lang: page.lang }, 'undo', false);
    }, 'undo');
    prev.disabled = !undo.length;
    const write = action('copy', el('span', '', t('Copy link', 'Copiar link')), share, 'export', 'gold');
    for (const entry of [back, prev, write]) entry.setAttribute('aria-label', entry.textContent);
    const lang = action('locale', t('PT', 'EN'), () => update({ ...page, lang: t('pt', 'en') }, 'locale', false));
    lang.setAttribute('aria-label', t('Português do Brasil', 'English'));
    set($('bar'), back, el('h1', '', title), prev, lang, write);
}

function fields(i) {
    const { record, options, reply } = page.scenes[i];
    const ids = (rows, fn) => rows.map(id => [id, fn(id)]);
    const input = (key, name, entries) => {
        const field = option(cases[i] + '-' + key, name, entries, record[key], value => revise(i, key, value));
        field.lastChild.setAttribute('aria-label', ordinal(i) + ' · ' + name);
        return field;
    };
    return el('div', 'fields',
        input('to', t('To', 'Para'), ids(addresses, recipient)),
        input('decision', t('Reply', 'Resposta'), ids(reply.choices.map(c => c.id), choice)),
        record.to === 'irene' ? el('p', 'yard', icon('talk'), t('Read aloud in the yard. No fee.', 'Leitura em voz alta no pátio. Sem paga.')) :
            [input('plan', t('Packet', 'Pacote'), ids(options.map(c => c.id), plan)),
                input('result', t('Arrival', 'Chegada'), ids(arrivals, arrival))]);
}

function practice(i) {
    const path = practise(page, i);
    if (!path) return null;
    const play = link(path, t('Practise', 'Treinar'), 'play', 'play');
    play.setAttribute('aria-label', t('Practise delivery ', 'Treinar entrega ') + ordinal(i));
    play.id = cases[i] + '-practice';
    return play;
}

function transcript(i) {
    const { record, letter, offer, reply, cue, challenge } = page.scenes[i];
    const line = (name, value) => el('div', 'line', tag(name), p(l(value)));
    const score = challenge && [t('Decoys', 'Iscas') + ' · ' + challenge.decoys,
        t('Extra time', 'Tempo extra') + ' · ' + challenge.grace.toLocaleString(t('en', 'pt-BR')) + ' s'].join('   /   ');
    return details(cases[i] + '-lines', t('Read the exchange', 'Ler a conversa'),
        line('Irene', offer.text), line(t('Letter', 'Carta'), letter),
        score && el('p', 'score', score), p(l(cue)),
        line(reply.speaker === 'irene' ? 'Irene' : recipient(record.to), reply.text),
        line(t('Your reply', 'Sua resposta'), record.choice),
        line(reply.speaker === 'irene' ? 'Irene' : recipient(record.to), record.close),
        i < 2 && line(t('Journal', 'Diário'), record.text),
        i >= 2 && page.branches[i - 2].echoes.map((echo, n) =>
            line(recipient(n ? 'milion' : 'well') + ' · ' + t('Later', 'Depois'), echo)));
}

function stitch() {
    const art = svg('svg', { viewBox: '0 0 108 36', class: 'selvedge', 'aria-hidden': true });
    const stripe = (d, stroke, width) => art.append(svg('path', {
        d, stroke, 'stroke-width': width, fill: 'none', 'stroke-linecap': 'round'
    }));
    stripe('M1 2H107 M1 34H107', '#084760', 3.8);
    stripe('M2 5H106 M2 31H106', '#508a91', 1);
    for (let i = 0; i < 28; i++) {
        const x = 3.6 * i + 4;
        stripe('M' + x + ' 7v21', '#e5d4a1', .8);
    }
    for (let i = 0; i < 5; i++) {
        const x = 28 + i * 4.25, y = 32 - i * 4.4;
        stripe('M' + x + ' ' + y + 'l2.5 -2.8', '#915527', 2.4);
        stripe('M' + x + ' ' + (y - .5) + 'l2.5 -2.8', '#efb93c', 1.3);
    }
    stripe('M49 11l6 -8', '#a29061', 1);
    stripe('M49 11l.1 -.1M55 3l.1 -.1', '#483622', 2.3);
    return art;
}

function repaired(i) {
    return page.repaired.includes(i) && el('span', 'repaired', icon('alert'), t('Revised', 'Alterada'));
}

function previous(i) {
    const { record, section } = page.scenes[i];
    return el('section', 'early',
        el('div', 'row', heading(ordinal(i) + ' · ' + l(section)), repaired(i), practice(i)),
        fields(i), el('p', 'previous-choice', l(record.choice)),
        details(cases[i] + '-letter', t('Read the reply', 'Ler a resposta'), p(l(record.letter))), transcript(i));
}

function before() {
    const name = t('The Overturned Table', 'A banca virada');
    const endings = Object.entries(tableTitles).map(([id, title]) => [id, l(title)]);
    const select = option('ending', name, endings, page.ending, ending => update(compare({ ...page, ending }), 'ending'));
    const jump = action('skip', t('Compare replies', 'Comparar respostas'), () => {
        $('proof').focus({ preventScroll: true });
        $('proof').scrollIntoView({ block: 'start' });
    }, 'more');
    set($('prior'), el('div', 'root', select, p(l(page.link.sign)), jump), previous(0), previous(1));
}

function proof() {
    const mark = (key, name) => {
        const on = page.proof[key];
        const item = el('li', on ? 'known' : '', icon(on ? 'check' : 'lock'), name);
        item.setAttribute('aria-label', name + ' · ' + (on ? t('yes', 'sim') : t('no', 'não')));
        return item;
    };
    const complete = page.proof.together && page.rows[3].decision === 'knock';
    const find = action('solve', t('Find a path', 'Ver um caminho'), () => {
        const old = page;
        const next = findThird(old);
        const steps = old.rows.flatMap((r, i) => JSON.stringify(next.rows[i]) === JSON.stringify(r) ? [] : [ordinal(i)]);
        update(next, 'alt-decision');
        tell(t('Changed ', 'Alterações em ') + steps.join(', ') + t('. Undo to go back.', '. Use Desfazer para voltar.'));
    }, 'graph');
    const rule = t('Before the third letter, let both sides hear and keep one reply private. Carry the last letter yourself.',
        'Antes da terceira carta, avise os dois lados e guarde uma resposta em segredo. Faça a última entrega em mãos.');
    set($('proof'), el('div', 'row', tag(l(copy.title)), el('ul', 'proofs',
        mark('kin', 'Milion'), mark('workers', t('Zoe', 'Zoé')), mark('thread', t('Private word', 'Segredo'))),
        complete ? el('span', 'unlocked', icon('check'), t('Two marks', 'Duas marcas')) : find), p(rule));
}

function column(i) {
    const { outcome } = page.branches[i - 2];
    const other = page.branches[3 - i].outcome;
    const change = key => outcome[key] !== other[key] ? 'changed' : '';
    const count = outcome.coins;
    const coins = count === 1 ? t('coin', 'moeda') : t('coins', 'moedas');
    const receipt = el('div', 'receipt', tag('Total'),
        el('span', change('coins'), icon('coin'), count + ' ' + coins), el('span', change('xp'), icon('diamond'), outcome.xp + ' XP'));
    const paper = el('article', 'letter', el('div', 'row', tag(t('Reply', 'Resposta')), stitch()),
        heading(l(knockTitles[outcome.id])), el('blockquote', '', l(outcome.letter)), p(l(outcome.text)), receipt);
    paper.dataset.outcome = outcome.id;
    return [
        el('div', 'row', heading(t('Letter ', 'Carta ') + ordinal(i)), repaired(i), practice(i)),
        fields(i), el('p', 'decision', l(outcome.choice)), paper, transcript(i)
    ];
}

function draw() {
    const open = Array.from(document.querySelectorAll('details[open]'), node => node.id);
    $('proof').tabIndex = -1;
    $('prior').setAttribute('aria-label', t('First two letters', 'Duas primeiras cartas'));
    $('left').setAttribute('aria-label', t('Reply A', 'Resposta A'));
    $('right').setAttribute('aria-label', t('Reply B', 'Resposta B'));
    bar();
    before();
    proof();
    set($('left'), column(2));
    set($('right'), column(3));
    const audio = writeLink(page);
    audio.set('a', page.branches[0].outcome.id);
    audio.set('b', page.branches[1].outcome.id);
    set($('note'), identify(link('./knock-audio.html?' + audio, t('Compare sounds', 'Comparar sons'),
        'play', 'play'), 'audio'),
        t('Rehearse from the bakery agreement. Your saves stay intact.',
            'Ensaie a partir do acordo da padaria. Seus jogos salvos ficam intactos.'));
    for (const id of open) if ($(id)) $(id).open = true;
    try { history.replaceState(null, '', address()); } catch { /* The read-only preview still works. */ }
}

draw();
if (page.invalid || page.repaired.length) tell(t('That comparison is unavailable. Showing valid choices.',
    'Essa comparação não está disponível. Veja as escolhas válidas.'));

import { el, set, button, icon, identify, label, link, select } from './dom.mjs';
import { chapter, favors } from './table-data.mjs';
import { example, readLink, readTable, retryPath, speakerCards, writeLink } from './table-rehearse.mjs';

const $ = id => document.getElementById(id);
const page = readLink(new URLSearchParams(location.search));
const t = (en, pt) => page.lang === 'pt' ? pt : en;
const word = copy => copy[page.lang];
const small = text => el('span', 'small', text);
const title = text => el('h2', '', text);
const tag = text => el('p', 'tag', text);
const row = (...children) => el('div', 'row', ...children);
const act = (id, text, fn, glyph, cls) => identify(button(text, fn, cls, glyph), id);
const num = value => value > 0 ? '+' + value : String(value).replace('-', '−');
const wallet = n => Math.abs(n) === 1 ? t('coin', 'moeda') : t('coins', 'moedas');
const reputation = entry => ({
    private: t('Her name stays private', 'O nome dela fica em segredo'),
    named: t('Maria loses the route', 'Maria perde o serviço'),
    witnessed: t('A neighbour vouches for her', 'Alguém da vizinhança dá a palavra por ela')
})[entry];
const context = id => ({
    trial: t('One sample', 'Uma amostra'), pair: t('Zoe and Irene', 'Zoé e Irene'),
    six: t('A private order', 'Encomenda discreta'), circle: t('Six equal shares', 'Seis partes iguais'),
    water: t('The pail grip', 'A alça do balde')
})[id];
const ending = id => ({
    cords: t('Two colours', 'Duas cores'), hired: t('Another day’s work', 'Mais um dia de trabalho'),
    escort: t('A paid escort', 'Escolta paga'), name: t('A name for a coin', 'Um nome por uma moeda'),
    knots: t('By lamplight', 'À luz da lamparina'), oven: t('Wait until dusk', 'Até o anoitecer'),
    pail: t('A second customer', 'Mais um freguês')
})[id];
const movement = (phase, speaker) => ({
    rush: t('Block the rush', 'Conter o avanço'),
    chase: t('Reach the alley', 'Chegar à viela'),
    done: ending(page.run.table.outcome?.id)
})[phase] ?? word(speakerCards[speaker].name);
const colour = (outcome, ref) => outcome !== ref ? 'changed' : '';

let timer;
function announce(message) {
    clearTimeout(timer);
    $('notice').textContent = message;
    timer = setTimeout(() => { $('notice').textContent = ''; }, 3700);
}

function href(target, params = writeLink(page)) {
    return target + '?' + params;
}

function sharePage() {
    const address = new URL(href(location.pathname), location.href);
    try { history.replaceState(null, '', address); } catch { /* A file preview can be read only. */ }
    return address.href;
}

async function copy() {
    const address = sharePage();
    try {
        await navigator.clipboard.writeText(address);
        announce(t('Link copied, including the comparison.', 'Link copiado com a comparação.'));
    } catch {
        const input = el('input');
        input.readOnly = true;
        input.value = address;
        input.setAttribute('aria-label', t('Rehearsal link', 'Link do ensaio'));
        clearTimeout(timer);
        set($('notice'), input, button(null, () => { set($('notice')); $('copy').focus(); },
            '', 'close', t('Close', 'Fechar')));
        input.select();
    }
}

function replace(run, focus = 'beat') {
    page.run = run;
    draw();
    const target = $(focus) ?? $('beat');
    target.focus({ preventScroll: true });
    const bounds = target.getBoundingClientRect();
    if (bounds.top < 0 || bounds.bottom > innerHeight) target.scrollIntoView({ block: 'nearest' });
    if (run.blocked) announce(t('The earlier choice changed. Pick again here.',
        'A escolha anterior mudou. Escolha de novo aqui.'));
}

function walk(path) { replace(readTable({ ...page.run, path })); }

function bar() {
    const name = t('A Second Telling', 'Outra versão');
    document.title = name + ' · Constantinople 1150';
    document.documentElement.lang = t('en', 'pt-BR');
    const desk = link('./editor.html?lang=' + page.lang, el('span', '', t('Story desk', 'Mesa de roteiro')), 'back', 'back');
    desk.setAttribute('aria-label', desk.textContent);
    const share = act('copy', el('span', '', t('Copy link', 'Copiar link')), copy, 'export', 'gold');
    share.setAttribute('aria-label', share.textContent);
    set($('bar'), desk, el('h1', '', name), act('locale', t('PT', 'EN'), () => {
        page.lang = t('pt', 'en');
        replace(page.run, 'locale');
    }), share);
}

function settings(run) {
    const copy = t('Zoe’s bargain', 'O acordo de Zoé');
    const choices = Object.keys(favors).map(id => [id, context(id)]);
    const selector = identify(select(run.favor, choices, favor => replace(readTable({ ...run, favor }), 'favor'), copy), 'favor');
    const empty = identify(el('input'), 'empty');
    empty.type = 'checkbox';
    empty.checked = run.empty;
    empty.addEventListener('change', () => replace(readTable({ ...run, empty: empty.checked }), 'empty'));
    const { coins } = run.before;
    const details = favors[run.favor];
    let extra = '';
    if (details.warning) extra = t('+0.28 s per warning', '+0,28 s por aviso');
    if (details.lead) extra = t('+0.85 s to catch up', '+0,85 s para alcançar');
    if (details.ally) extra = t('Opens “', 'Libera “') + ending(details.ally) + '”';
    set($('opening'), label(copy, selector), el('p', 'aid', word(details.sign)),
        el('p', 'boon', icon('points'), extra),
        el('label', 'purse', empty, t('Empty purse', 'Sem dinheiro'), small(coins + ' ' + wallet(coins))));
}

function castLink() {
    const params = writeLink(page);
    params.set('node', 'table');
    return link(href('/Tools/rehearsal.html', params), t('Direct this line', 'Dirigir a fala'), 'direct', 'talk');
}

function training(run) {
    const live = false; // Enable once the host exercise is available.
    if (!live || !run.table.active) return null;
    const params = new URLSearchParams({ lang: page.lang, favor: run.favor, act: run.table.challenge.kind });
    return link(href('/Tools/exchange.html', params), t('Practise in the street', 'Treinar na rua'), 'direct', 'play');
}

function gains(delta, other) {
    const stat = (id, symbol, suffix) => el('span', other && colour(delta[id], other[id]),
        icon(symbol), num(delta[id]) + ' ' + suffix);
    return el('div', 'gains', stat('coins', 'coin', wallet(delta.coins)), stat('xp', 'diamond', 'XP'));
}

function after(run, other) {
    const outcome = run.table.outcome;
    const previous = other?.table.outcome;
    const facts = [
        outcome.stand === 'broken' && t('Leon is bruised', 'Leão ficou com um roxo'),
        outcome.screen === 'turned' && t('You walked away', 'Você se afastou'),
        outcome.screen === 'cloak' && t('Menas spread his cloak', 'Menas abriu a capa'),
        outcome.chase === 'caught' && t('You spoke to Maria', 'Você falou com Maria')
    ].filter(Boolean);
    return el('div', 'costs', gains(outcome, previous), el('p', 'verdict',
        icon('hand'), reputation(outcome.messenger)), facts.length && small(facts.join(' · ')) || null);
}

function choice(c, index) {
    const b = button([el('b', 'ordinal', String(index + 1)),
        el('span', 'answer', word(c.text), c.disabled ? small(word(c.reason)) : null),
        c.delta ? gains(c.delta) : icon(c.id === 'reload' ? 'refresh' : 'next')],
        () => walk([...page.run.path, c.id]), 'choice' + (c.simulated ? ' simulated' : ''));
    b.disabled = !!c.disabled;
    b.dataset.reply = c.id;
    return b;
}

function scene(run) {
    const { table, line, choices, cue } = run;
    const kind = table.state.phase;
    const speaker = line && speakerCards[line.speaker];
    const heading = title(movement(kind, line?.speaker));
    const beat = identify(el('div', 'beat', tag(word(chapter.title)), row(heading, line ? castLink() : training(run))), 'beat');
    beat.tabIndex = -1;
    const subject = line ? word(line.text) : word(table.describe().objective);
    const preview = table.active ? t('Simulate the result', 'Simular o resultado')
        : table.blind ? t('Simulate a walk or speak to Menas', 'Simule a caminhada ou fale com Menas')
        : t('Your reply', 'Sua resposta');
    const returnCue = cue && el('p', 'cue', word(cue.text));
    const reminder = table.interrupted && el('p', 'cue', word(chapter.interrupted));
    const detail = speaker && el('p', 'role', table.complete ? word(speaker.name) : word(speaker.role),
        ' · ', word(speaker.place));
    const words = el('blockquote', '', subject);
    const prompt = el('div', 'options', tag(preview), choices.map(choice));
    const result = table.complete && el('div', 'settled',
        tag(t('In the journal', 'No diário')), el('p', 'recall', word(table.outcome.text)),
        after(run, page.pinned),
        act('pin', page.pinned ? t('Replace comparison', 'Substituir comparação') : t('Pin & try another', 'Fixar e tentar outra'),
            () => {
                page.pinned = run;
                walk(run.path.slice(0, -1));
            }, 'pin', 'gold'));
    set($('reading'), beat, detail, reminder, returnCue, words, result || prompt);
}

function rewind(run) {
    const back = act('undo', t('One step back', 'Voltar um passo'), () => walk(run.path.slice(0, -1)), 'undo');
    const path = retryPath(run);
    const retry = act('retry', t('Replay intervention', 'Repetir intervenção'), () => walk(path), 'refresh');
    const first = act('start', t('Start again', 'Recomeçar'), () => walk([]));
    back.disabled = first.disabled = !run.path.length;
    retry.disabled = path === null;
    $('transport').setAttribute('aria-label', t('Replay', 'Repetir'));
    set($('transport'), back, retry, first);
    const entries = run.history.map(({ phase, line, choice }, index) => {
        const b = button([small(String(index + 1).padStart(2, '0') + ' · ' + movement(phase, line?.speaker)),
            word(choice.text)], () => walk(run.path.slice(0, index)), 'take', 'undo');
        b.dataset.turn = index;
        return b;
    });
    set($('trace'), entries.length ? tag(t('Return to a decision', 'Voltar a uma decisão')) : null, entries);
}

function comparison(run) {
    const pinned = page.pinned;
    if (pinned) {
        const release = act('release', null, () => { page.pinned = null; replace(run); }, 'close');
        release.setAttribute('aria-label', t('Remove comparison', 'Tirar comparação'));
        release.title = release.getAttribute('aria-label');
        const swap = act('swap', run.table.complete ? t('Swap endings', 'Trocar desfechos') : t('Reopen this ending', 'Reabrir este desfecho'), () => {
            if (run.table.complete) page.pinned = run;
            replace(pinned);
        }, 'graph', 'swap');
        return set($('comparison'), row(tag(t('Pinned ending', 'Desfecho fixado')), release),
            title(ending(pinned.table.outcome.id)), small(context(pinned.favor)), el('p', 'recall', word(pinned.table.outcome.text)),
            after(pinned, run), swap);
    }
    if (run.table.complete) {
        const echo = id => el('div', 'echo', small(word(speakerCards[id].name)), el('p', 'recall', word(run.table.echo(id))));
        return set($('comparison'), tag(t('After the exchange', 'Depois da troca')), echo('leon'), echo('changer'),
            el('p', 'tip', t('Pin this ending to compare its price with another.',
                'Fixe este desfecho para comparar o custo com o de outro.')));
    }
    const art = Object.assign(el('img'), { src: './table-purses.svg', alt: '', width: 270, height: 165 });
    const evidence = run.table.describe().evidence;
    set($('comparison'), art, tag(t('At stake', 'Em jogo')), title(t('Who earns the coin?', 'Quem ganha a moeda?')),
        el('p', 'recall', evidence ? word(evidence) :
            t('A changer has tied two purses alike. One holds the washhouse wages. A mistaken name can cost a woman her work.',
                'O cambista amarrou duas bolsas do mesmo jeito. Uma leva a paga das lavadeiras. Dar um nome por engano pode custar o trabalho de uma mulher.')),
        el('p', 'tip', t('Choose a reply or open an ending. Pin a result to compare two tellings.',
            'Escolha uma resposta ou abra um desfecho. Fixe o resultado para comparar as duas versões.')));
}

function outcomes(run) {
    const heading = t('Open an ending', 'Abrir um desfecho');
    $('endings').setAttribute('aria-label', heading);
    const keys = ['cords', 'hired', 'name', 'escort', 'knots', 'oven', 'pail'];
    const buttons = keys.map(id => {
        const ally = Object.keys(favors).find(k => favors[k].ally === id);
        const reset = run.empty && id === 'escort';
        const change = ally && ally !== run.favor;
        const note = reset ? t('Use a full purse', 'Usar dinheiro') : change ? context(ally) : null;
        const chosen = run.table.outcome?.id === id;
        const mark = page.pinned?.table.outcome.id === id;
        const b = button([el('span', '', ending(id), note && small('↳ ' + note)),
            icon(mark ? 'pin' : chosen ? 'check' : 'next')], () => replace(example(run, id)), 'ending');
        b.dataset.ending = id;
        if (chosen) b.setAttribute('aria-current', 'true');
        if (note) b.title = t('This example changes the opening.', 'Este exemplo muda o início.');
        return b;
    });
    set($('endings'), tag(heading), buttons);
}

function draw() {
    const { run } = page;
    document.body.dataset.phase = run.table.state.phase;
    document.body.classList.toggle('pinned', !!page.pinned);
    document.body.dataset.result = run.table.outcome?.id ?? '';
    bar();
    settings(run);
    scene(run);
    rewind(run);
    outcomes(run);
    comparison(run);
    set($('note'), icon('detail'), t('Rehearsal only. No saved journey changes. Timed action results are simulated.',
        'Só para ensaio. As partidas salvas ficam intactas. Os resultados das ações cronometradas são simulados.'));
    sharePage();
}

draw();
if (page.repaired) announce(t('Part of this link is no longer playable. Showing the last valid choice.',
    'Parte do link não vale mais. Voltamos à última escolha válida.'));

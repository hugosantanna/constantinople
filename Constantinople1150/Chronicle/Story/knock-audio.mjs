import { el, set, svg, identify, button, label, select, link } from './dom.mjs';
import { knockTitles } from './chapter-titles.mjs';
import { dispatches, neighbours } from './knock-letters.mjs';
import { knockBuffer, phrasing, renderKnock, resonance, settings } from '../Engine/knock-voice.mjs';

const $ = id => document.getElementById(id);
const input = new URLSearchParams(location.search);
let lang = input.get('lang') === 'pt' ? 'pt' : 'en';
const t = (en, pt) => lang === 'en' ? en : pt;
const number = (n, digits = 0) => n.toFixed(digits).replace('.', t('.', ','));
const tag = text => el('span', 'tag', text);
const act = (id, text, handler, glyph, cls) => identify(button(text, handler, cls, glyph), id);
const valid = (key, fallback) => Object.hasOwn(phrasing, input.get(key)) ? input.get(key) : fallback;
const chosen = { a: valid('a', 'threshold'), b: valid('b', 'chorus') };
const tuning = {};
const base = {};
for (const [id, [ref, min, max]] of Object.entries(settings)) {
    const value = input.get(id);
    const n = value && /^\d{1,2}(\.\d{1,2})?$/.test(value) ? Number(value) : NaN;
    const scale = id === 'board' ? 1 : 100;
    base[id] = ref;
    tuning[id] = n >= min && n <= max ? Math.round(n * scale) / scale : ref;
}

const cards = { neighbour: { close: neighbours[0].opening }, ...Object.fromEntries(
    ['milion', 'well', 'irene'].flatMap(to => Object.values(dispatches[2][to])
        .filter(answer => answer.id).map(answer => [answer.id, answer]))) };
const title = key => key === 'neighbour' ? t('Neighbours', 'Vizinhança') : knockTitles[key][lang];
const points = 560, period = 2.8;
let ctx, source, master, timer, frame;
let volume = .22, generation = 0;

function tell(text) {
    clearTimeout(timer);
    set($('notice'), text);
    timer = setTimeout(() => set($('notice')), 3600);
}

function address() {
    const params = new URLSearchParams({ lang });
    for (const key of ['ending', 'i', 'ii', 'iii', 'alt']) {
        const part = input.get(key);
        if (part && /^[a-z.]{1,32}$/.test(part)) params.set(key, part);
    }
    $('return').href = './knock-lab.html?' + params;
    for (const [key, value] of Object.entries({ ...chosen, ...tuning })) params.set(key, value);
    try { history.replaceState(null, '', '?' + params); } catch { /* Read-only preview. */ }
}

function stop() {
    ++generation;
    cancelAnimationFrame(frame);
    if (source) {
        source.onended = null;
        source.stop();
        source.disconnect();
        source = null;
    }
    for (const id of ['a', 'b']) {
        const control = $('play-' + id);
        if (!control) continue;
        control.setAttribute('aria-pressed', 'false');
        control.lastChild.textContent = t('Play ', 'Ouvir ') + id.toUpperCase();
        $(id).style.removeProperty('--cursor');
    }
}

// This page is silent until a deliberate press. Keep preview gain private
// to this page, avoid overlaps and leave the system mixer alone.
async function play(id) {
    const previous = $('play-' + id).getAttribute('aria-pressed') === 'true';
    stop();
    const request = generation;
    if (previous || document.hidden || !volume) return;
    try {
        if (!ctx) {
            ctx = new AudioContext();
            master = ctx.createGain();
            master.connect(ctx.destination);
        }
        if (ctx.state === 'suspended') await ctx.resume();
        if (request !== generation || document.hidden || !volume || source) return;
        const voice = ctx.createBufferSource();
        const clip = knockBuffer(ctx, chosen[id], id === 'b' ? tuning : base);
        master.gain.value = volume;
        voice.buffer = clip;
        voice.connect(master);
        voice.onended = () => {
            if (voice !== source) return;
            voice.disconnect();
            source = null;
            stop();
        };
        const control = $('play-' + id);
        control.lastChild.textContent = t('Stop ', 'Parar ') + id.toUpperCase();
        control.setAttribute('aria-pressed', 'true');
        const start = ctx.currentTime;
        voice.start();
        source = voice;
        const cursor = () => {
            const pc = Math.min(1, (ctx.currentTime - start) / period);
            $(id).style.setProperty('--cursor', (pc * 100) + '%');
            frame = requestAnimationFrame(cursor);
        };
        cursor();
    } catch {
        stop();
        tell(t('Audio unavailable. The plots still show each impact.', 'Áudio indisponível. Os gráficos mostram cada batida.'));
    }
}

function chart(cue) {
    const { hits, rate, channels } = cue;
    const seconds = cue.frames / cue.rate;
    const box = svg('svg', { viewBox: '0 0 560 136', class: 'trace', role: 'img' });
    const time = hit => number(hit.t, 2);
    box.setAttribute('aria-label', hits.map(hit => ({
        caller: t('Outside', 'Fora'), answer: t('Inside', 'Dentro'), shutter: t('Shutter', 'Folha da janela')
    })[hit.kind] + ' ' + time(hit) + ' s').join(', '));
    const x = t => t * points / period;
    for (let i = 1; i <= 11; ++i) {
        box.append(svg('path', { class: 'tick', d: 'M' + x(i / 4) + ' 24v110' }));
    }
    const bins = new Float32Array(points);
    for (const channel of channels) for (let i = 0; i < channel.length; ++i) {
        const bin = Math.floor(x(i / rate));
        bins[bin] = Math.max(bins[bin], Math.abs(channel[i]));
    }
    for (const [i, hit] of hits.entries()) {
        const start = x(hit.t);
        const text = svg('text', { x: start, y: 19, class: hit.kind });
        text.textContent = ['I', 'II', 'III'][i] ?? '·';
        box.append(text, svg('path', { d: 'M' + start + ' 24v110', class: hit.kind }));
    }
    const height = n => Math.round(50 * Math.sqrt(n / .30));
    const d = ['M0 79H' + x(seconds)];
    bins.forEach((sample, i) => {
        const h = height(sample);
        if (h > 0) d.push('M' + i + ' ' + (79 - h) + 'v' + 2 * h);
    });
    box.append(svg('path', { class: 'wave', d: d.join('') }));
    return el('div', 'graph', box);
}

function paint(id) {
    const tune = id === 'b' ? tuning : base;
    const key = chosen[id];
    const cue = renderKnock(key, 48000, tune);
    const gap = Math.round((cue.hits[2].t - cue.hits[1].t) * 1000);
    const level = number(20 * Math.log10(cue.peak), 1);
    const mode = Math.round(resonance(1, 1, undefined, tune.board / 1000));
    const metrics = el('div', 'metrics',
        el('span', '', t('Wait ', 'Pausa ') + gap + ' ms'),
        el('span', '', mode + ' Hz'), el('span', '', level + ' dBFS'));
    set($('plot-' + id), chart(cue), metrics,
        el('blockquote', '', cards[key].close[lang]));
    address();
}

function panel(id) {
    const ref = id === 'a';
    const name = ref ? t('A · Original', 'A · Original') : t('B · Study', 'B · Estudo');
    const options = Object.keys(phrasing).map(key => [key, title(key)]);
    const pick = select(chosen[id], options, key => { stop(); chosen[id] = key; paint(id); }, name);
    const playButton = act('play-' + id, '', () => play(id), 'play', ref ? 'gold' : 'listen');
    playButton.append(el('span', '', t('Play ', 'Ouvir ') + id.toUpperCase()));
    playButton.setAttribute('aria-pressed', 'false');
    set($(id), el('div', 'row', label(name, identify(pick, 'pick-' + id)), playButton), identify(el('div'), 'plot-' + id));
    paint(id);
}

function fader(id, title, values, scale, unit, initial, onInput) {
    const [, min, max] = values;
    const input = Object.assign(el('input'), {
        type: 'range', id, min: Math.round(min * scale), max: Math.round(max * scale),
        step: 1, value: Math.round(initial * scale)
    });
    const meter = el('output');
    meter.htmlFor.add(id);
    const update = () => {
        meter.value = input.value + unit;
        input.setAttribute('aria-valuetext', meter.value);
    };
    input.addEventListener('input', () => {
        update();
        onInput(Number(input.value) / scale);
    });
    update();
    return el('label', 'range', el('span', 'row', tag(title), meter), input);
}

function controls() {
    const names = {
        board: t('Board thickness', 'Espessura da tábua'),
        wait: t('Wait for the reply', 'Pausa até a resposta'),
        damping: t('Damping', 'Amortecimento'),
        space: t('Reflections', 'Reflexos sonoros')
    };
    const knobs = Object.entries(names).map(([id, title]) =>
        fader(id, title, settings[id], id === 'board' ? 1 : 100, id === 'board' ? ' mm' : '%', tuning[id], value => {
            stop();
            tuning[id] = value;
            paint('b');
        }));
    const level = fader('level', t('Playback', 'Volume'), [0, 0, .50], 100, '%', volume, next => {
        volume = next;
        if (master) master.gain.setTargetAtTime(volume, ctx.currentTime, .012);
        if (!volume) stop();
        for (const id of ['a', 'b']) $('play-' + id).disabled = !volume;
    });
    const same = act('match', t('Match A’s ending', 'Usar o desfecho A'), () => {
        stop();
        chosen.b = chosen.a;
        $('pick-b').value = chosen.b;
        paint('b');
    }, 'redo');
    const reset = act('reset', t('Reset B', 'Restaurar B'), () => {
        Object.assign(tuning, base);
        draw();
        $('reset').focus();
    }, 'refresh');
    set($('settings'), el('div', 'row', el('h2', '', t('Tune B', 'Ajustar B')), same, reset),
        el('div', 'ranges', knobs), el('div', 'row', level, el('p', 'hint', t(
            'The plot shows peak levels every 5 ms. Two knocks outside, one from inside. The square adds four shutters.',
            'O gráfico mostra os picos a cada 5 ms. Duas batidas de fora e uma de dentro. Na praça, quatro janelas se juntam.'))));
    for (const id of ['a', 'b']) $('play-' + id).disabled = !volume;
}

async function share() {
    try {
        await navigator.clipboard.writeText(location.href);
        tell(t('Both takes and the four settings copied.', 'Link com as duas versões e os quatro ajustes copiado.'));
    } catch {
        clearTimeout(timer);
        const copy = Object.assign(el('input'), { type: 'text', readOnly: true, value: location.href });
        copy.setAttribute('aria-label', t('Comparison link', 'Link de comparação'));
        set($('notice'), copy, button(null, () => { set($('notice')); $('copy').focus(); },
            '', 'close', t('Close', 'Fechar')));
        copy.select();
    }
}

function draw() {
    stop();
    const title = t('At the door', 'Na porta');
    document.title = title + ' · Constantinople 1150';
    document.documentElement.lang = t('en', 'pt-BR');
    const back = identify(link('./knock-lab.html', el('span', '', t('Two replies', 'Duas respostas')), 'back', 'back'), 'return');
    const locale = act('locale', t('PT', 'EN'), () => { lang = t('pt', 'en'); draw(); $('locale').focus(); });
    locale.setAttribute('aria-label', t('Português do Brasil', 'English'));
    const copy = act('copy', el('span', '', t('Copy link', 'Copiar link')), share, 'export', 'gold');
    for (const control of [back, copy]) control.setAttribute('aria-label', control.textContent);
    set($('bar'), back, el('h1', '', title), locale, copy);
    panel('a');
    panel('b');
    controls();
    set($('note'), t('Model of a timber door · The plots use 48 kHz. Adjustments stay on this page.',
        'Modelo de uma porta de madeira · Gráficos a 48 kHz. Os ajustes valem só nesta página.'));
}

document.addEventListener('visibilitychange', () => { if (document.hidden) stop(); });
window.addEventListener('pagehide', stop);
draw();

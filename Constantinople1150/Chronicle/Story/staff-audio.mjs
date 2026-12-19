import { button, el, icon, label, link, select, set, svg } from './dom.mjs';
import { actions, perform, preset, readStaffTake, settings, wav } from './staff-score.mjs';
import { stereoBuffer } from '../Engine/foley.mjs';

const $ = id => document.getElementById(id);
const params = new URLSearchParams(location.search);
const pt = params.get('lang') === 'pt', lang = pt ? 'pt' : 'en';
const t = (en, br) => pt ? br : en;
const number = (n, decimals = 2) => n.toFixed(decimals).replace('.', pt ? ',' : '.');
const title = t('Ash and linen', 'Freixo e linho');
document.documentElement.lang = pt ? 'pt-BR' : 'en';
document.title = title + ' · Constantinople 1150';
const targets = {
    wood: t('Staff', 'Bastão'), linen: t('Sleeve', 'Manga'), air: t('Miss', 'Fora de alcance'),
    advance: t('Step in', 'Avançar'), retreat: t('Step back', 'Recuar'), lesson: t('Full lesson', 'Lição completa')
};
const lesson = t('Step in, tap the sleeve, cross staffs twice, return the touch.',
    'Avance, toque a manga, cruze os bastões duas vezes e dê o último toque.');
function describe(take) {
    const { kind, weight } = take;
    if (kind === 'wood') return weight === 'heavy' ?
        t('The ferrule adds a high tick.', 'A ponteira dá um estalo agudo.') :
        t('Both shafts vibrate in the hands.', 'Os dois bastões vibram nas mãos.');
    if (kind === 'linen') return t('Cloth wraps the tip and softens the tap.', 'O tecido envolve a ponta e amortece o toque.');
    if (kind === 'air') return t('The tip slips past the sleeve.', 'A ponta passa rente à manga.');
    if (kind === 'lesson') return lesson;
    return kind === 'advance' ? t('The front foot closes the gap.', 'O pé da frente encurta a distância.') :
        t('The back foot leads the retreat.', 'O pé de trás puxa o recuo.');
}
function restore(id, kind) {
    try {
        const [action, actor, weight, eye, speed, pan] = params.get(id).split(',');
        if (eye === '0' || eye === '1')
            return settings({ kind: action, actor, weight, first: eye === '1', speed: +speed, pan: +pan });
    } catch { /* Any damaged take falls back to a known pair. */ }
    return preset(kind);
}
const names = ['A', 'B'];
const takes = [restore('A', 'wood'), restore('B', 'linen')];
const audio = takes.map(s => perform(s));
const language = link('', pt ? 'EN' : 'PT', 'lang');
language.hreflang = pt ? 'en' : 'pt-BR';
function save() {
    const query = new URLSearchParams({ lang });
    takes.forEach(({ kind, actor, weight, first, speed, pan }, i) =>
        query.set(names[i], [kind, actor, weight, +first, speed, pan].join(',')));
    history.replaceState(null, '', '?' + query);
    query.set('lang', pt ? 'en' : 'pt');
    language.href = '?' + query;
}

const notice = el('output', 'notice');
notice.setAttribute('role', 'status');
const silence = t('Ready to compare', 'Pronto para comparar');
const stopped = t('Stopped', 'Reprodução interrompida');
const say = (message = silence) => set(notice, message);
const volume = Object.assign(el('input'), { type: 'range', min: 0, max: 100, value: 24, id: 'volume' });
const meter = el('span', 'value', '24%');
let context, playback, ticket = 0, animation, requested = false;
function gain() { return +volume.value / 100; }
function stop(message = stopped) {
    ++ticket;
    requested = false;
    cancelAnimationFrame(animation);
    if (playback) {
        playback.source.onended = null;
        playback.source.stop();
        playback.source.disconnect();
        playback.level.disconnect();
        playback = null;
    }
    for (const card of cards) {
        card.panel.classList.remove('playing');
        card.cursor.hidden = true;
    }
    if (context?.state === 'running') context.suspend().catch(() => {});
    say(message);
}
function progress(order, offsets, start) {
    const elapsed = context.currentTime - start;
    order.forEach((i, p) => {
        const time = elapsed - offsets[p], show = time >= 0 && time < audio[i].seconds;
        cards[i].panel.classList.toggle('playing', show);
        const cursor = cards[i].cursor;
        cursor.hidden = !show;
        if (show) cursor.style.left = 100 * time / span + '%';
    });
    animation = requestAnimationFrame(() => progress(order, offsets, start));
}
async function play(...order) {
    stop(silence);
    if (!gain()) return say(t('Raise the preview level to listen.', 'Aumente o volume da prévia para ouvir.'));
    const live = ticket;
    try {
        if (document.hidden) return;
        requested = true;
        if (!context || context.state === 'closed') context = new AudioContext();
        await context.resume();
        if (live !== ticket || document.hidden) {
            if (!requested && context.state === 'running') context.suspend().catch(() => {});
            return;
        }
        const level = context.createGain(), source = context.createBufferSource();
        const rate = audio[0].rate, gap = rate / 4;
        const offsets = [];
        let frames = 0;
        for (const i of order) {
            offsets.push(frames / rate);
            frames += audio[i].left.length + gap;
        }
        const left = new Float32Array(frames - gap), right = new Float32Array(frames - gap);
        order.forEach((i, p) => {
            const at = Math.round(offsets[p] * rate);
            left.set(audio[i].left, at);
            right.set(audio[i].right, at);
        });
        source.buffer = stereoBuffer(context, { rate, left, right });
        level.gain.value = gain();
        source.connect(level).connect(context.destination);
        playback = { source, level };
        source.onended = () => { if (ticket === live) stop(silence); };
        say(t('Playing ', 'Ouvindo ') + order.map(i => names[i]).join(' → '));
        const start = context.currentTime;
        source.start(start);
        progress(order, offsets, start);
    } catch {
        if (live === ticket) stop(t('Preview unavailable. WAV export still works.',
            'Prévia indisponível. Você ainda pode baixar o WAV.'));
    }
}
volume.oninput = () => {
    meter.textContent = volume.value + '%';
    volume.setAttribute('aria-valuetext', meter.textContent);
    if (!gain()) stop(t('Muted', 'Sem som'));
    else if (playback) playback.level.gain.setTargetAtTime(gain(), context.currentTime, .012);
    else say();
};
document.addEventListener('visibilitychange', () => { if (document.hidden) stop(); });
window.addEventListener('pagehide', () => stop());
window.addEventListener('keydown', event => { if (event.key === 'Escape') stop(); });

function download(i) {
    const url = URL.createObjectURL(new Blob([wav(audio[i])], { type: 'audio/wav' }));
    const a = link(url, '');
    a.download = 'staff-' + names[i] + '-' + takes[i].kind + '.wav';
    a.click();
    setTimeout(() => URL.revokeObjectURL(url), 60000);
    say(t('WAV prepared', 'WAV gerado') + ' · ' + names[i]);
}

// One time axis and one linear amplitude scale across both takes.
// Plot peak sample in the left channel above the rule, right below.
let span;
function wave(card, sample, max) {
    const width = 640, mid = 65, buckets = width * sample.seconds / span;
    const points = [[], []];
    for (const [index, channel] of [sample.left, sample.right].entries()) {
        for (let x = 0; x < buckets; x++) {
            let y = 0;
            const a = Math.floor(x / buckets * channel.length);
            const b = Math.min(channel.length, Math.floor((x + 1) / buckets * channel.length));
            for (let j = a; j < b; j++) y = Math.max(y, Math.abs(channel[j]));
            points[index].push(x + ',' + (mid + (index ? 1 : -1) * (mid - 4) * y / max).toFixed(1));
        }
    }
    const graph = svg('svg', { viewBox: '0 0 640 130', preserveAspectRatio: 'none', 'aria-hidden': 'true' });
    for (const channel of points)
        graph.append(svg('polygon', { fill: 'currentColor', points: '0,65 ' + channel.join(' ') + ' ' + buckets + ',65' }));
    graph.append(svg('path', { d: 'M0 65H640', stroke: 'currentColor', opacity: .52 }));
    const markers = sample.events.filter(e => e.kind !== 'lift' && e.kind !== 'step').map(e => e.at);
    const step = sample.events.find(e => e.kind === 'step');
    if (step) for (const land of [.487, .985]) markers.push(step.at + land * step.wind);
    for (const time of markers) {
        graph.append(svg('path', { d: 'M' + (time * width / span) + ' 0v130', stroke: '#f7edcf',
            'stroke-width': 1.3, opacity: .8, 'stroke-dasharray': '5,4' }));
    }
    set(card.track, graph, card.cursor);
    const timings = markers.sort((a, b) => a - b).map(time => number(time, 3)).join(' · ');
    const metric = (name, value) => el('span', '', el('small', '', name), ' ', value);
    set(card.readout, metric(t('Duration', 'Duração'), number(sample.seconds) + ' s'),
        metric(t('Peak', 'Pico'), number(20 * Math.log10(sample.peak), 1) + ' dBFS'),
        metric('RMS', number(20 * Math.log10(sample.rms), 1) + ' dBFS'));
    set(card.events, t('Marks', 'Marcas') + ' · ' + timings + ' s');
}
function paint() {
    const peak = Math.max(...audio.map(sample => sample.peak));
    span = Math.max(...audio.map(sample => sample.seconds));
    cards.forEach((card, i) => wave(card, audio[i], peak));
    save();
}

function makeCard(i) {
    const panel = el('section', 'card');
    panel.id = names[i];
    const title = el('h2', '', names[i]);
    const hint = el('p', 'hint'), readout = el('div', 'readout');
    const track = el('div', 'track'), cursor = el('i', 'needle'), events = el('p', 'marks');
    cursor.hidden = true;
    const fields = {}, texts = {}, tag = el('span', 'tag');
    let revision = 0;
    function menu(key, name, items) {
        const node = fields[key] = select('', Object.entries(items), value => {
            apply({ ...takes[i], [key]: key === 'first' ? value === 'true' : value });
        }, names[i] + ' · ' + name);
        node.dataset.field = key;
        return label(name, node, key);
    }
    function slider(key, name, min, max, step, show) {
        const node = fields[key] = Object.assign(el('input'), { type: 'range', min, max, step });
        const info = el('span', 'value');
        node.dataset.field = key;
        node.setAttribute('aria-label', names[i] + ' · ' + name);
        texts[key] = value => {
            info.textContent = show(value);
            node.setAttribute('aria-valuetext', info.textContent);
        };
        node.oninput = () => { stop(silence); texts[key](+node.value); };
        node.onchange = () => apply({ ...takes[i], [key]: +node.value });
        return label(el('span', 'split', name, info), node, key);
    }
    const target = menu('kind', t('Take', 'Cena'), targets);
    const lead = menu('actor', t('Lead', 'Quem ataca'), {
        player: t('Traveller', 'Viajante'), leon: t('Leon', 'Leão')
    });
    const weight = menu('weight', t('Stroke', 'Golpe'), {
        light: t('Touch', 'Toque'), heavy: t('Press', 'Pressão')
    });
    const eye = menu('first', t('Listen from', 'Posição'), {
        false: t('Both figures', 'Ver os dois'), true: t('My eyes', 'Meus olhos')
    });
    const speed = slider('speed', t('Speed', 'Ritmo'), .1, 1.25, .05, value => number(value) + '×');
    const pan = slider('pan', t('Lead position', 'Lado do ataque'), -1, 1, .01, value =>
        (Math.abs(value) < .005 ? t('Centre', 'Centro') : Math.round(Math.abs(value * 100)) + '% ' +
            (value < 0 ? t('L', 'E') : t('R', 'D'))));
    const file = Object.assign(el('input'), { type: 'file', accept: '.json,application/json', hidden: true });
    file.onchange = async () => {
        const input = file.files[0], pending = ++revision;
        file.value = '';
        if (!input) return;
        try {
            if (input.size > 131072) throw RangeError();
            const result = readStaffTake(await input.text());
            if (pending !== revision) return;
            apply(result.take, result.estimated ? t('F4 · estimated position', 'F4 · posição estimada') :
                t('F4 · camera position', 'F4 · posição da câmera'));
            say(names[i] + ' · ' + result.ticks + t(' frames checked', ' quadros verificados'));
        } catch {
            if (pending === revision) say(t('Invalid F4 file. Take unchanged.', 'Arquivo do F4 inválido. Cena mantida.'));
        }
    };
    function fill(take, source) {
        ++revision;
        const stroke = actions.indexOf(take.kind) < 3;
        fields.actor.disabled = fields.weight.disabled = !stroke;
        fields.speed.min = stroke ? .1 : .4;
        fields.pan.disabled = take.first;
        for (const key in fields) fields[key].value = take[key];
        texts.speed(take.speed);
        texts.pan(take.first ? 0 : take.pan);
        if (take.first) fields.pan.value = 0;
        set(title, names[i], el('span', '', targets[take.kind]));
        set(tag, source || '');
        set(hint, describe(take));
    }
    function apply(value, source) {
        stop(silence);
        takes[i] = settings(value);
        audio[i] = perform(takes[i]);
        fill(takes[i], source);
        paint();
    }
    const load = button(t('Load F4', 'Abrir F4'), () => { stop(silence); file.click(); }, 'load', 'import');
    load.setAttribute('aria-label', load.textContent + ' · ' + names[i]);
    const out = button('WAV', () => download(i), 'out', 'export');
    out.setAttribute('aria-label', t('Download WAV', 'Baixar WAV') + ' · ' + names[i]);
    const listen = button(t('Play ', 'Ouvir ') + names[i], () => play(i), 'play', 'play');
    const copy = button(t('Copy to ', 'Copiar para ') + names[1 - i], () => {
        cards[1 - i].apply(takes[i]);
        say(t('Copied ', 'Cópia ') + names[i] + ' → ' + names[1 - i]);
    }, 'copy', 'next');
    panel.append(el('div', 'head', title, tag, listen), hint, track, readout, events,
        el('div', 'controls', target, lead, weight, eye, speed, pan),
        el('div', 'buttons', copy, load, file, out));
    fill(takes[i]);
    return { panel, track, cursor, readout, events, apply };
}

const cards = names.map((_, i) => makeCard(i));
const workshop = link('/workshop.html?lang=' + lang, t('Workshop', 'Oficina'), '', 'back');
const nav = el('nav', '', workshop, link('./knock-audio.html?lang=' + lang, t('At the door', 'À porta')),
    link('./loom.html?lang=' + lang, t('Loom', 'Tear')), language);
set($('bar'), el('div', 'shell', nav,
    link('/?practice=staff&lang=' + lang, t('Staff practice', 'Treino de bastão'), 'practice', 'next')));
const pairs = [
    [t('Staff and sleeve', 'Bastão e manga'), preset('wood'), preset('linen')],
    [t('Touch and press', 'Toque e pressão'), preset(), { ...preset(), weight: 'heavy' }],
    [t('Step in and back', 'Avanço e recuo'), preset('advance'), preset('retreat')],
    [t('Near and far', 'Perto e longe'), { ...preset('linen'), first: true, actor: 'leon' },
        { ...preset('linen'), first: true }],
    [t('Full lesson', 'Lição completa'), preset('lesson'), { ...preset('lesson'), first: true }]
];
const name = t('Load pair', 'Escolher dupla');
const choose = select('', [['', name], ...pairs.map(([text], i) => [i, text])], value => {
    if (!value) return;
    const [description, ...items] = pairs[Number(value)];
    items.forEach((item, i) => cards[i].apply(item));
    say(description);
    choose.value = '';
}, name);
choose.id = 'pairs';
const compare = button(t('Compare A → B', 'Ouvir A → B'), () => play(0, 1), 'compare', 'play');
const pause = button(t('Stop', 'Parar'), () => stop(), 'stop', 'pause');
pause.setAttribute('aria-keyshortcuts', 'Escape');
const monitor = label(el('span', 'split', t('Preview level', 'Volume da prévia'), meter), volume, 'monitor');
const controls = el('div', 'transport', choose, compare, pause, monitor);
const heading = el('div', 'heading', el('h1', '', title), notice);
set($('desk'), heading, controls);
set($('pair'), cards.map(c => c.panel));
set($('note'), el('p', '', icon('detail'),
    t('Left channel above, right below. The same scale shows each stroke or footfall.',
        'Esquerda acima, direita abaixo. Veja cada golpe ou pisada na mesma escala.')),
    el('p', '', t('Load a local F4 JSON. Preview level leaves the stereo WAV unchanged.',
        'Abra um JSON local do F4. O volume da prévia não altera o WAV estéreo.')));
paint();
say();

import { button, el, icon, label, link, select, set, svg } from './dom.mjs';
import { csv, district, route, walkBook } from './listening-path.mjs';
import { drawMap } from './listening-map.mjs';
import { Listener } from './listening-player.mjs';
import { streetSites } from '../Engine/street-sound.mjs';
import { clamp } from '../Engine/ground.mjs';

const $ = id => document.getElementById(id);
const query = new URLSearchParams(location.search);
const pt = query.get('lang') === 'pt', lang = pt ? 'pt' : 'en';
const t = (a, b) => pt ? b : a;
const num = (n, f = 1) => n.toFixed(f).replace('.', pt ? ',' : '.');
const title = t('Round the corner', 'Depois da esquina');
const routeNames = {
    bread: t('The bakery door', 'A porta da padaria'),
    square: t('Across the exchange', 'Pela praça dos cambistas'),
    well: t('The covered well', 'O poço coberto'),
    basin: t('Around the basin', 'Em volta da fonte')
};
const landmarks = {
    bread: t(['Gutter', 'Shade', 'Door', 'Inside', 'Counter', 'Corner'],
        ['Sarjeta', 'Sombra', 'Porta', 'Entrada', 'Balcão', 'Canto']),
    square: t(['Side lane', 'Bend', 'Square', 'Stalls', 'Wagon'],
        ['Travessa', 'Curva', 'Praça', 'Bancas', 'Carroça']),
    well: t(['Turn', 'Spout', 'Gallery', 'Door', 'Inside', 'Table'],
        ['Curva', 'Bica', 'Galeria', 'Porta', 'Entrada', 'Mesa']),
    basin: t(['Approach', 'Front', 'Water', 'West side'],
        ['Acesso', 'Frente', 'Água', 'Lado oeste'])
};
const voices = {
    LoopOven: t('Oven fire', 'Fogo do forno'),
    LoopVoices0: t('Market voices', 'Vozes do mercado'),
    LoopVoices1: t('Voices on the Mese', 'Vozes da Mese'),
    LoopCourt: t('Courtyard water', 'Água do pátio'),
    LoopSpout: t('The spout', 'A bica')
};
const topics = {
    bread: t('Walk to the end of the counter. Turn to hear the voices coming through the opening while the fire stays clear.',
        'Vá até o fim do balcão. Vire-se para ouvir as vozes pela abertura e o fogo ainda nítido.'),
    square: t('Keep the voices in one ear. As you round the corner, their direction changes before the stalls come close.',
        'Mantenha as vozes de um lado. Ao dobrar a esquina, elas mudam de direção antes de você chegar às bancas.'),
    well: t('Follow the water into the house. Its sound fades, and the walls still shelter you from the wind at the table.',
        'Siga o som da água até a casa. Ele vai sumindo, e as paredes ainda protegem do vento quem se senta à mesa.'),
    basin: t('The rim blocks your feet. The sound of the water carries over it. Listen for the change of side.',
        'A borda barra seus passos. O som da água passa por cima. Ouça quando ele muda de lado.')
};

const heading = el('h1', '', title), status = el('output', 'notice', t('Reading the survey…', 'Lendo o mapa…'));
status.setAttribute('role', 'status');
document.title = title + ' · Constantinople 1150';
document.documentElement.lang = pt ? 'pt-BR' : 'en';
const language = link('', pt ? 'EN' : 'PT', 'lang');
language.hreflang = pt ? 'en' : 'pt-BR';
set($('bar'), el('div', 'shell', el('nav', '',
    link('/workshop.html?lang=' + lang, t('Workshop', 'Oficina'), '', 'back'),
    link('./staff-audio.html?lang=' + lang, t('Ash and linen', 'Freixo e linho')),
    link('./knock-audio.html?lang=' + lang, t('At the door', 'À porta')), language),
    link('/?lang=' + lang, t('Walk the district', 'Explorar o bairro'), 'practice', 'next')));
set($('heading'), heading, status);

function mount(world) {
    const street = world.fields ? t('Surveyed corners', 'Esquinas mapeadas') : t('Door estimate', 'Porta estimada');
    const state = {
        key: Object.hasOwn(walkBook, query.get('walk')) ? query.get('walk') : 'bread',
        at: Math.max(0, Number(query.get('m')) || 0),
        radial: query.get('mix') === 'straight', night: query.get('hour') === 'night',
        solo: query.get('solo') === '1', turn: clamp(Number(query.get('turn')) || 0, -180, 180)
    };
    let path, site, sample, chart, rows, playing = false, started = 0, frame, nextMix = 0;
    const options = () => ({ night: state.night, turn: state.turn * Math.PI / 180 });
    const player = new Listener(changed);
    const canvas = el('canvas', 'field-map');
    canvas.setAttribute('aria-hidden', 'true');
    const plot = el('div', 'plot'), marks = el('div', 'stops'), distance = el('span', 'distance');
    const line = el('p', 'tip');
    const graph = svg('svg', { viewBox: '0 0 1000 110', preserveAspectRatio: 'none', 'aria-hidden': 'true' });
    const cursor = el('i', 'cursor'), detail = el('div', 'readout');
    const side = el('span', 'side');
    const pathList = select(state.key, Object.entries(routeNames), value => {
        stop();
        state.key = value;
        state.at = 0;
        loadRoute();
    }, t('Walking route', 'Trajeto'));
    pathList.id = 'route';
    const sources = el('select');
    sources.id = 'source';
    sources.onchange = () => {
        site = streetSites.find(s => s.key === sources.value);
        paint();
    };
    function range(id, name, start, end, step, value, action) {
        const input = Object.assign(el('input'), { id, type: 'range', min: start, max: end, step, value });
        input.setAttribute('aria-label', name);
        input.oninput = () => action(+input.value);
        return input;
    }
    const seek = range('seek', t('Distance walked', 'Distância percorrida'), 0, 1000, 1, 0,
        v => move(v * path.metres / 1000));
    const level = range('level', t('Preview level', 'Volume da prévia'), 0, 65, 1, 23, value => {
        if (!value) player.end();
        levelText.textContent = value + '%';
        level.setAttribute('aria-valuetext', levelText.textContent);
        if (value && !player.requested) changed('off');
        player.mix(snapshot());
    });
    const levelText = el('span', 'value', '23%');
    const turnText = el('span', 'value');
    const heading = range('yaw', t('Turn your head', 'Girar a cabeça'), -180, 180, 5, state.turn, value => {
        state.turn = value;
        present(true);
        save();
    });
    const solo = toggle(t('Solo', 'Isolar'), 'solo');
    const hour = toggle(t('Night', 'Noite'), 'night');
    const listen = button('', () => {
        if (player.requested) player.end();
        else if (+level.value) player.begin(Object.keys(voices).filter(key => rows.some(r => r.rows[key].gain > 0))
            .concat(['LoopBreeze', 'LoopEvening']), snapshot);
        else set(status, t('Raise the preview level first.', 'Aumente o volume da prévia primeiro.'));
    }, 'listen compare');
    const start = button('', () => playing ? pause() : run(), 'walk-button');
    start.setAttribute('aria-keyshortcuts', 'Space');
    const repeat = button('', () => move(0), 'rewind', 'refresh', t('Back to the start', 'Voltar ao início'));
    const measured = button(street, () => use(false), 'measured');
    const straight = button(t('Direct only', 'Som direto'), () => use(true), 'straight');
    const saveTrace = button('CSV', download, 'save-trace', 'export');
    saveTrace.setAttribute('aria-label', t('Download route CSV', 'Baixar trajeto em CSV'));
    function changed(mode) {
        const labels = {
            off: t('Silent preview', 'Prévia sem som'), on: t('Listening', 'Áudio ligado'),
            loading: t('Loading local loops…', 'Carregando os sons…'),
            error: t('Audio unavailable. The map still works.', 'Áudio indisponível. O mapa continua ativo.')
        };
        set(status, labels[mode]);
        set(listen, icon(player.requested ? 'pause' : 'play'),
            player.requested ? t('Mute', 'Silenciar') : t('Listen', 'Ouvir'));
        listen.setAttribute('aria-pressed', player.requested);
    }
    function toggle(text, key) {
        const node = button(text, () => {
            state[key] = !state[key];
            node.setAttribute('aria-pressed', state[key]);
            if (key === 'night') paint();
            else { present(true); save(); }
        }, key);
        node.setAttribute('aria-pressed', state[key]);
        return node;
    }
    function save() {
        const q = new URLSearchParams({ lang, walk: state.key, m: state.at.toFixed(2), source: site.key });
        if (state.night) q.set('hour', 'night');
        if (state.radial) q.set('mix', 'straight');
        if (state.solo) q.set('solo', '1');
        if (state.turn) q.set('turn', state.turn);
        history.replaceState(null, '', '?' + q);
        q.set('lang', pt ? 'en' : 'pt');
        language.href = '?' + q;
    }
    function download() {
        const blob = new Blob([csv(rows, site.key)], { type: 'text/csv;charset=utf-8' });
        const url = URL.createObjectURL(blob), node = link(url, '');
        node.download = 'street-' + state.key + '-' + site.key + '.csv';
        node.click();
        setTimeout(() => URL.revokeObjectURL(url), 60000);
    }
    function snapshot() {
        return { rows: state.radial ? sample.radial : sample.rows,
            level: +level.value / 100, solo: state.solo ? site.key : null };
    }
    function use(radial) {
        state.radial = radial;
        paint();
    }

    function metric(label, value) {
        return el('div', '', el('small', '', label), el('strong', '', value));
    }
    function present(force = false) {
        sample = path.sample(state.at, options());
        chart.paint(sample);
        heading.setAttribute('aria-valuetext', turnText.textContent = state.turn + '°');
        const ratio = state.at / path.metres;
        cursor.style.left = ratio * 100 + '%';
        seek.value = Math.round(ratio * 1000);
        distance.textContent = num(state.at) + ' / ' + num(path.metres) + ' m';
        seek.setAttribute('aria-valuetext', distance.textContent);
        const row = snapshot().rows[site.key];
        const pan = Math.round(Math.abs(row.pan) * 100);
        const place = !row.gain ? t('Out of range', 'Fora de alcance') : !pan ? t('Centre', 'Centro') :
            pan + '% ' + (row.pan < 0 ? t('left', 'à esquerda') : t('right', 'à direita'));
        set(side, place);
        set(detail, metric(t('Distance', 'Distância'), num(row.d) + ' m'),
            metric(t('Detour', 'Desvio'), row.closed ? '—' : '+' + num(row.extra, 2) + ' m'),
            metric(t('Gain', 'Ganho'), row.gain ? num(20 * Math.log10(row.gain)) + ' dB' : '—'),
            metric(t('Low-pass', 'Passa-baixas'), row.gain ? num(row.cutoff / 1000) + ' kHz' : '—'));
        const now = performance.now();
        if (force || now >= nextMix) {
            player.mix(snapshot());
            nextMix = now + 90;
        }
    }
    function paint() {
        measured.setAttribute('aria-pressed', !state.radial);
        straight.setAttribute('aria-pressed', state.radial);
        chart = drawMap(canvas, world, path, site, state.radial);
        rows = path.trace(options());
        const high = Math.max(.001, ...rows.flatMap(r => [r.rows[site.key].gain, r.radial[site.key].gain]));
        const trace = key => rows.map((r, i) => (i ? 'L' : 'M') + (r.at / path.metres * 1000).toFixed(2) + ' ' +
            (107 - 103 * r[key][site.key].gain / high).toFixed(2)).join('');
        const measuredPath = trace('rows');
        set(graph, svg('path', { d: measuredPath + 'V110H0Z', fill: '#e6b67825' }),
            svg('path', { d: measuredPath, class: 'volume' }),
            svg('path', { d: trace('radial'), class: 'direct' }));
        present(true);
        save();
    }
    function loadRoute(first = false) {
        path = route(world, state.key);
        state.at = Math.min(path.metres, state.at);
        rows = path.trace(options());
        const keys = Object.keys(voices).filter(key => rows.some(r => r.rows[key].gain > 0));
        const requested = first && query.get('source');
        const key = keys.includes(requested) ? requested : walkBook[state.key].site;
        set(sources, keys.map(id => new Option(voices[id], id)));
        sources.value = key;
        site = streetSites.find(s => s.key === key);
        set(line, topics[state.key]);
        set(marks, path.stops.map((stop, i) =>
            button([el('b', '', i + 1), landmarks[state.key][i]], () => move(stop.at))));
        paint();
    }
    function move(at) {
        pause();
        state.at = clamp(at, 0, path.metres);
        present(true);
        save();
    }
    function walkLabel() {
        set(start, icon(playing ? 'pause' : 'next'), playing ? t('Pause', 'Pausar') : t('Walk', 'Caminhar'));
        start.setAttribute('aria-pressed', playing);
    }
    function pause() {
        if (!playing) return;
        cancelAnimationFrame(frame);
        playing = false;
        walkLabel();
        present(true);
        save();
    }
    function stop() {
        pause();
        player.end();
    }
    function run() {
        if (state.at >= path.metres - .001) state.at = 0;
        started = performance.now();
        playing = true;
        walkLabel();
        function tick(time) {
            const elapsed = clamp((time - started) / 1000, 0, .25);
            if (elapsed < .029) { frame = requestAnimationFrame(tick); return; }
            started = time;
            state.at = Math.min(path.metres, state.at + elapsed * 1.68);
            if (state.at >= path.metres) return stop();
            present();
            frame = requestAnimationFrame(tick);
        }
        frame = requestAnimationFrame(tick);
    }
    function atPointer(event) {
        const bounds = event.currentTarget.getBoundingClientRect();
        const x = (event.clientX - bounds.left) / bounds.width;
        const y = (event.clientY - bounds.top) / bounds.height;
        move(event.currentTarget === canvas ? chart.seek(x, y) : path.metres * x);
    }
    canvas.addEventListener('click', atPointer);
    plot.addEventListener('click', atPointer);
    window.addEventListener('keydown', event => {
        if (event.key === 'Escape') stop();
        if (event.code === 'Space' && !event.repeat && event.target === document.body) {
            event.preventDefault();
            playing ? pause() : run();
        }
    });
    window.addEventListener('pagehide', stop);
    document.addEventListener('visibilitychange', () => { if (document.hidden) stop(); });

    const fields = el('div', 'fields', label(t('Route', 'Trajeto'), pathList),
        label(t('Sound to trace', 'Som no mapa'), sources));
    set($('survey'), canvas,
        el('div', 'legend', el('span', 'observer', t('Listener', 'Ouvinte')),
            el('span', 'emitter', t('Sound source', 'Fonte sonora')),
            el('span', 'arrival', t('Arrival direction', 'Direção do som'))));
    set($('mix'), fields, line, el('div', 'pairs', measured, straight),
        el('div', 'choice', listen, solo, hour),
        el('div', 'ranges', label(el('span', 'split', t('Preview', 'Volume'), levelText), level),
            label(el('span', 'split', t('Turn', 'Giro'), turnText), heading)),
        el('div', 'audio-readout', el('div', 'split', t('In the headphones', 'Nos fones'), side), detail));
    set(plot, graph, cursor);
    set($('walk'), el('div', 'rail', start, repeat, distance,
        el('div', 'legend', el('span', 'bent', street), el('span', 'radius', t('Direct only', 'Som direto'))), saveTrace),
        plot, seek, marks);
    set($('note'), world.fields ? el('p', '', icon('detail'),
        t('Select a point on the route or drag the slider. Escape stops the walk and the sound.',
            'Escolha um ponto no trajeto ou arraste a barra. Esc interrompe a caminhada e o som.')) :
        el('p', 'warning', t('Run Develop.cmd PrepareRPG to add the measured corners.',
            'Execute Develop.cmd PrepareRPG para incluir as esquinas mapeadas.')),
        el('p', '', t('Both curves show gain on the same scale.', 'As duas curvas mostram ganho na mesma escala.')));
    $('explore').hidden = false;
    loadRoute(true);
    changed('off');
    walkLabel();
    let lastWidth = canvas.clientWidth;
    new ResizeObserver(() => {
        if (lastWidth === canvas.clientWidth) return;
        lastWidth = canvas.clientWidth;
        chart = drawMap(canvas, world, path, site, state.radial);
        chart.paint(sample);
    }).observe(canvas);
}

try { mount(await district()); }
catch {
    $('explore').hidden = true;
    set(status, t('Run Develop.cmd PrepareRPG to prepare the streets, then reload this page.',
        'Execute Develop.cmd PrepareRPG para preparar as ruas. Depois, recarregue a página.'));
    language.href = '?lang=' + (pt ? 'en' : 'pt');
}

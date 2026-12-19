import { button, el, icon, link, set } from './dom.mjs';
import { Ground, clamp } from '../Engine/ground.mjs';
import { chapter, cues } from './quay-data.mjs';
import { visibility, watchRanges } from './quay-route.mjs';
import { exportRun, frame, hz, importRun, intervals, presets, settings, strideRanges } from './pursuit-run.mjs';
import { drawMap } from './pursuit-map.mjs';

const $ = id => document.getElementById(id);
const canvas = $('survey');
const params = new URLSearchParams(location.search);
let lang = params.get('lang') === 'pt' ? 'pt' : 'en';
const t = (en, pt) => lang === 'pt' ? pt : en;
const title = () => t('Pursuit rehearsal', 'Ensaio da perseguição');
const loc = (n, precision = 1) => t(n.toFixed(precision), n.toFixed(precision).replace('.', ','));
const stamp = n => loc(n) + ' s';
const resultName = id => ({
    heard: t('Overheard', 'Ouviu'), caught: t('Spotted', 'Foi visto'), lost: t('Lost contact', 'Perdeu a pista')
})[id];
const named = (node, id) => Object.assign(node, { id });
const stack = (cls, ...kids) => el('div', cls, ...kids);
const text = (id, value) => { if ($(id).textContent !== value) $(id).textContent = value; };
const labels = {
    test: ['Your timing', 'Seu ritmo'], steady: ['Steady', 'Passo regular'],
    close: ['Close behind', 'Bem de perto'], late: ['Late start', 'Saída tardia'],
    wait: ['Wait at the Milion', 'Espera no Milion'], gap: ['Target gap', 'Distância desejada'],
    pace: ['Walking speed', 'Velocidade do passo'], pause: ['Turning pause', 'Pausa na virada'],
    tell: ['Advance warning', 'Aviso prévio'], notice: ['Recognition distance', 'Distância para reconhecer'],
    seenSeconds: ['Time to recognise', 'Tempo para reconhecer'], lostSeconds: ['Time to lose contact', 'Tempo para perder a pista'],
    beyondCover: ['Reach behind cover', 'Limite fora de vista']
};
const label = id => t(...labels[id]);
const units = id => id === 'pace' ? 'm/s' : ['gap', 'notice', 'beyondCover'].includes(id) ? 'm' : 's';
const print = (id, n) => loc(n, id === 'pace' ? 3 : ['pause', 'seenSeconds'].includes(id) ? 2 : 1) + ' ' + units(id);
let route, runs, map, ground, baseline, tuning, probe, alertTimeout;
let stride = presets.steady, selected = 'test', tick = 0, rate = 2;
let running = false, start, anchor, latest = 0, waiting = false, scheduled, failed, lastReady = 0;
const worker = new Worker(new URL('./pursuit-worker.mjs', import.meta.url), { type: 'module' });
const chosen = () => runs[selected];

function report(message, error = false) {
    clearTimeout(alertTimeout);
    $('alert').classList.toggle('error', error);
    text('alert', message);
    alertTimeout = setTimeout(() => text('alert', ''), 5100);
}

function heading() {
    document.documentElement.lang = t('en', 'pt-BR');
    document.title = title() + ' · Constantinople 1150';
    const language = named(button(t('PT', 'EN'), () => {
        lang = t('pt', 'en');
        params.set('lang', lang);
        history.replaceState(null, '', '?' + params.toString());
        refresh();
        $('locale').focus();
    }, 'secondary', null, t('Português brasileiro', 'English')), 'locale');
    const load = named(button(t('Import', 'Importar'), () => $('tuningFile').click(), 'action', 'import'), 'loadRun');
    const save = named(button(t('Export', 'Exportar'), download, 'primary', 'export'), 'saveRun');
    save.disabled = !runs || lastReady !== latest;
    load.disabled = !runs;
    set($('desk'), stack('return', link('./editor.html?lang=' + lang, t('Story desk', 'Mesa de roteiro'), 'backlink', 'back'),
        el('h1', '', title())), stack('file-tools', language, load, save));
    set($('sections'), link('#model', t('Route', 'Trajeto'), ''), link('#approach', t('Walker', 'Caminhante'), ''),
        link('#settings', t('Clerk', 'Escrivão'), ''));
    $('approach').setAttribute('aria-label', t('Test walkers', 'Caminhantes de teste'));
    $('settings').setAttribute('aria-label', t('The clerk', 'O escrivão'));
    canvas.setAttribute('aria-label', t('Surveyed pursuit route. Arrow keys move a test point. Escape clears it.',
        'Rota de perseguição. Mova o ponto de teste com as setas. Esc limpa o ponto.'));
}

function field(id, value) {
    const [min, max, step] = (strideRanges[id] ?? watchRanges[id]);
    const input = Object.assign(named(el('input'), id), { type: 'range', min, max, step, value });
    const output = named(el('output', '', print(id, value)), 'n-' + id);
    output.setAttribute('for', id);
    input.setAttribute('aria-label', label(id));
    input.setAttribute('aria-valuetext', output.textContent);
    input.oninput = () => {
        const number = input.valueAsNumber;
        output.textContent = print(id, number);
        input.setAttribute('aria-valuetext', output.textContent);
        if (Object.hasOwn(strideRanges, id)) {
            stride = { ...(selected === 'test' ? stride : chosen().stride), [id]: number };
            selected = 'test';
        } else tuning = { ...tuning, [id]: number };
        queue();
    };
    return el('label', 'parameter', stack('level', el('span', '', label(id)), output), input);
}

function chooseRun(name) {
    if (!runs || latest !== lastReady) return;
    selected = name;
    showStride();
    const seek = chosen().result === 'heard' ? route.looks[0].when + route.rules.pause / 2 : chosen().end / hz - .55;
    tick = Math.round(hz * seek);
    pause();
    highlight();
    controls();
    paint();
}

function highlight() {
    for (const name of Object.keys(runs)) {
        const node = $('case-' + name);
        node.setAttribute('aria-pressed', String(selected === name));
    }
}

function showStride() {
    for (const [id, value] of Object.entries(selected === 'test' ? stride : chosen().stride)) {
        $(id).value = value;
        text('n-' + id, print(id, value));
        $(id).setAttribute('aria-valuetext', print(id, value));
    }
}

function methods() {
    const trials = stack('methods');
    for (const [name, trial] of Object.entries(runs)) {
        const line = stack('test-info', stack('level', el('strong', '', label(name)),
            el('span', trial.result, resultName(trial.result))),
            stack('level', el('span', '', loc(trial.stride.wait) + ' s · ' + loc(trial.stride.gap) + ' m'),
                el('span', '', stamp(trial.end / hz))));
        const item = named(button(line, () => chooseRun(name), 'trial'), 'case-' + name);
        item.dataset.outcome = trial.result;
        trials.append(item);
    }
    set($('comparisons'), trials);
    highlight();
}

function panels() {
    const reset = button(t('Restore', 'Restaurar'), () => {
        tuning = { ...baseline };
        stride = presets.steady;
        selected = 'test';
        probe = null;
        queue(true);
        panels();
        $('resetRun').focus();
    }, 'reset', 'refresh');
    set($('approach'), el('p', 'eyebrow', chapter.title[lang]),
        el('h2', '', t('The walker', 'O caminhante')),
        ...Object.keys(strideRanges).map(id => field(id, stride[id])),
        el('h3', '', t('Compare walks', 'Compare os trajetos')),
        el('p', 'hint', t('Wait time · gap. Select a walk. Adjust either slider above to try a variation.',
            'Espera · distância. Escolha um trajeto. Ajuste os controles acima para testar uma variação.')),
        named(stack(''), 'comparisons'),
        el('p', 'hint', t('The walker heads to the cart, then turns into the lane. They move whenever the gap exceeds their target.',
            'O caminhante vai até a carroça e entra na travessa. Anda sempre que a distância passa do valor escolhido.')));
    set($('settings'), el('p', 'eyebrow', t('Pace and perception', 'Ritmo e percepção')),
        stack('level', el('h2', '', t('The clerk', 'O escrivão')), named(reset, 'resetRun')),
        ...Object.keys(watchRanges).map(id => field(id, tuning[id])),
        el('p', 'hint', t('Try a 14 m gap and lower the reach behind cover to 14 m. Watch the last blind corner.',
            'Teste a distância e o limite fora de vista em 14 m. Observe a última esquina.')),
        el('p', 'hint', t('Only this rehearsal changes. Export a JSON file to share the settings.',
            'As mudanças só valem neste ensaio. Exporte um arquivo JSON para compartilhar os ajustes.')));
    methods();
    showStride();
}
function seek(index) {
    pause();
    tick = clamp(index, 0, chosen().end);
    paint();
}

function pause() {
    running = false;
    if ($('playRun')) {
        set($('playRun'), icon('play'), t('Play', 'Iniciar'));
        $('playRun').setAttribute('aria-pressed', 'false');
    }
}

function play() {
    if (running) return pause();
    if (tick >= chosen().end) tick = 0;
    running = true;
    set($('playRun'), el('span', 'bars', 'Ⅱ'), t('Pause', 'Pausar'));
    $('playRun').setAttribute('aria-pressed', 'true');
    anchor = tick;
    start = performance.now();
    const advance = now => {
        if (!running) return;
        tick = Math.min(chosen().end, anchor + (now - start) * hz * rate / 1000);
        paint();
        if (tick < chosen().end) requestAnimationFrame(advance);
        else pause();
    };
    requestAnimationFrame(advance);
}

function controls() {
    const key = (cls, name) => el('span', 'legend-key ' + cls, name);
    set($('legend'), el('strong', '', label(selected)),
        key('clerk', t('Clerk', 'Escrivão')), key('walker', t('Walker', 'Caminhante')),
        key('sight', t('Risk', 'Risco')), el('span', 'total', loc(route.length) + ' m'));
    const range = Object.assign(named(el('input'), 'scrub'), { type: 'range', min: 0, max: chosen().end, step: 1 });
    const tint = { clear: '#617871', turn: '#f6d793', warn: '#ad8e5e', seen: '#ff8c68', lost: '#ffae75' };
    const pct = n => (n * 100 / (chosen().end + 1)).toFixed(2) + '%';
    const stops = intervals(route, chosen()).map(p => [tint[p.phase], pct(p.start), pct(p.end)].join(' '));
    range.style.setProperty('--sequence', 'linear-gradient(90deg,' + stops.join(',') + ')');
    range.title = t('Gold marks a turn. Orange marks a risk of discovery or loss.', 'Dourado indica uma virada. Laranja indica risco de ser visto ou de perder a pista.');
    range.setAttribute('aria-label', t('Pursuit time', 'Tempo de perseguição'));
    range.oninput = () => seek(range.valueAsNumber);
    const jumps = stack('turns', button(t('Start', 'Início'), () => seek(0), 'jump'));
    const stations = [t('Cart', 'Carroça'), t('Arch', 'Arco'), t('Corner', 'Esquina')];
    route.looks.forEach(({ when, until }, i) => {
        const time = Math.min((when + until) / 2 * hz, chosen().end);
        const b = named(button((i + 1) + ' · ' + stations[i], () => seek(time), 'jump'), 'turn-' + i);
        b.disabled = when * hz > chosen().end;
        b.title = stamp(when);
        jumps.append(b);
    });
    jumps.append(named(button(t('End', 'Fim'), () => seek(chosen().end), 'jump'), 'endRun'));
    const speed = named(button(rate + '×', () => {
        rate = rate === 4 ? 1 : rate * 2;
        text('speed', rate + '×');
        start = performance.now();
        anchor = tick;
    }, 'secondary', null, t('Playback speed', 'Velocidade de reprodução')), 'speed');
    const status = named(el('strong'), 'cue');
    status.setAttribute('role', 'status');
    const gauge = named(el('meter'), 'gauge');
    gauge.min = 0;
    gauge.max = 1;
    gauge.setAttribute('aria-label', t('Immediate risk', 'Risco imediato'));
    set($('timeline'), stack('level', status, stack('meters', named(el('span'), 'gapNow'), gauge)),
        stack('transport', named(button('', play, 'primary'), 'playRun'), range,
            named(el('span'), 'clock'), speed), jumps);
    pause();
}

function probeInfo(info) {
    if (!probe) {
        const hint = t('Pick a spot on the map to test cover.', 'Escolha um ponto do mapa para testar a cobertura.');
        if ($('probe').textContent !== hint) set($('probe'), icon('detail'), hint);
        return;
    }
    const z = ground.height(probe.x, probe.y);
    const v = z === null ? null : visibility(route, info.clerk, { ...probe, z });
    const claim = !v ? t('Blocked ground', 'Terreno bloqueado') :
        v.watched ? t('At risk', 'Em risco') : v.visible ? t('Clear line', 'Visão livre') :
            v.gap >= route.rules.outOfReach ? t('Out of reach', 'Fora de alcance') : t('Behind cover', 'A coberto');
    const description = claim + (v ? '  ·  ' + loc(v.gap) + ' m' : '');
    if (!$('pinStatus')) {
        set($('probe'), icon('diamond'), named(el('span'), 'pinStatus'),
            button(t('Clear', 'Limpar'), () => { probe = null; canvas.focus(); paint(); }, 'clear', 'close'));
    }
    text('pinStatus', description);
}

function paint() {
    if (!runs) return;
    const state = frame(route, chosen(), tick);
    map.render(route, state, probe, [t('Milion', 'Milion'), t('Cloth stalls', 'Bancas de tecido')]);
    probeInfo(state);
    const caption = state.result ? resultName(state.result) : cues[state.cue][lang];
    text('cue', caption);
    $('cue').className = state.result || (state.watched || state.slipping ? 'caught' : '');
    text('gapNow', loc(state.gap) + ' m');
    $('gauge').value = Math.max(state.exposure, state.lost);
    text('clock', stamp(state.tick / hz));
    $('scrub').value = state.tick;
    $('scrub').setAttribute('aria-valuetext', stamp(state.tick / hz) + ' · ' + caption);
}

function failure() {
    const absent = failed === 'absent';
    const info = absent ? t('This district has no suitable clerk or complete route. In the game, the stranger can still share the copy.',
        'Este distrito não tem escrivão disponível ou rota completa. No jogo, o viajante ainda pode mostrar a cópia.') :
        t('The district survey could not be loaded. Prepare the district and reopen this page.',
            'Não foi possível abrir o levantamento do distrito. Prepare o distrito e abra esta página novamente.');
    $('rehearsal').setAttribute('aria-busy', 'false');
    $('loading').hidden = false;
    set($('loading'), el('p', '', info), button(t('Retry', 'Tentar de novo'), () => location.reload(), 'secondary', 'refresh'));
}

function refresh() {
    pause();
    probe = null;
    text('alert', '');
    heading();
    if (failed) return failure();
    if (!route) return text('loading', t('Walking the route…', 'Percorrendo a rota…'));
    panels();
    controls();
    paint();
}

function dispatch() {
    if (waiting) return;
    waiting = true;
    worker.postMessage({ id: latest, tuning, stride });
}

function queue(immediate = false) {
    pause();
    latest++;
    $('rehearsal').setAttribute('aria-busy', 'true');
    $('saveRun').disabled = true;
    clearTimeout(scheduled);
    scheduled = setTimeout(dispatch, immediate ? 0 : 180);
}

worker.onmessage = ({ data }) => {
    if (data.ready) return queue(true);
    waiting = false;
    if (data.error) { failed = data.error; return failure(); }
    if (data.grid) {
        ground = new Ground(data.grid.config, data.grid.field);
        map = drawMap(canvas, ground);
    }
    if (data.id !== latest) {
        clearTimeout(scheduled);
        return dispatch();
    }
    const first = !runs;
    lastReady = latest;
    runs = data.runs;
    route = { ...data.route, ground };
    tuning = settings(route);
    $('loading').hidden = true;
    $('rehearsal').setAttribute('aria-busy', 'false');
    $('saveRun').disabled = false;
    if (first) {
        baseline = { ...tuning };
        tick = Math.round((route.looks[0].when + route.rules.pause / 2) * hz);
        refresh();
    } else {
        tick = Math.min(tick, chosen().end);
        methods();
        controls();
        paint();
    }
};
worker.onerror = () => { failed = 'worker'; failure(); };

function download() {
    if (lastReady !== latest || !runs) return;
    const content = JSON.stringify(exportRun(route, runs, selected), null, 2) + '\n';
    const url = URL.createObjectURL(new Blob([content], { type: 'application/json' }));
    const target = link(url, '', '');
    target.download = 'crooked-mast.json';
    document.body.append(target);
    target.click();
    target.remove();
    setTimeout(() => URL.revokeObjectURL(url), 3000);
}

$('tuningFile').onchange = async event => {
    const file = event.target.files[0];
    event.target.value = '';
    if (!file || !runs) return;
    try {
        if (file.size > 16384) throw new RangeError('Oversize input');
        const proposal = importRun(JSON.parse(await file.text()));
        ({ stride, tuning } = proposal);
        selected = 'test';
        queue(true);
        panels();
        report(t('Settings loaded. Rehearsing on the local survey.', 'Ajustes carregados. Ensaio no terreno local.'));
    } catch {
        report(t('Choose a valid rehearsal JSON file under 16 KB.', 'Escolha um JSON de ensaio válido de até 16 KB.'), true);
    }
};

canvas.addEventListener('click', event => {
    if (!map) return;
    const box = canvas.getBoundingClientRect();
    probe = map.position(event.clientX - box.left, event.clientY - box.top);
    paint();
});
canvas.addEventListener('keydown', event => {
    if (!map) return;
    const arrows = { ArrowUp: [0, -1], ArrowDown: [0, 1], ArrowLeft: [-1, 0], ArrowRight: [1, 0] };
    if (event.key === 'Escape') probe = null;
    else if (Object.hasOwn(arrows, event.key)) {
        const [x, y] = arrows[event.key];
        const p = probe || frame(route, chosen(), tick).player;
        const lo = map.position(12, 12), hi = map.position(canvas.clientWidth - 12, canvas.clientHeight - 12);
        probe = { x: clamp(p.x + x * .5, lo.x, hi.x), y: clamp(p.y + y * .5, lo.y, hi.y) };
    } else return;
    event.preventDefault();
    paint();
});

new ResizeObserver(() => paint()).observe(canvas);
document.fonts.ready.then(() => paint());
document.addEventListener('visibilitychange', () => { if (document.hidden) pause(); });
refresh();

import { button, el, label, select, set } from './dom.mjs';
import { FIND_ROWS, MARKS, fromLeft, parity, progress, repairDraft, undoPick } from '../Engine/loom-repair.mjs';
import { voices, scenes, loomTitles, beginBand, bandResult } from './loom-story.mjs';
import { WIDTH, HEIGHT, dragAmount, identify, drawFrame } from './loom-frame.mjs';
import { tagged, paintCut } from './loom-paint.mjs';
import { loomTimes } from '../Engine/loom-sound.mjs';

export function repairPane(api) {
    const { t, lang, painter } = api;
    const paper = el('div', 'loom-page loom-repair');
    const info = el('section', 'loom-box loom-task');
    const header = el('div', 'loom-scene');
    const body = el('div', 'loom-body');
    const line = el('p', 'loom-hint');
    line.setAttribute('role', 'status');
    const board = tagged(el('canvas', 'loom-frame'), 'frame');
    board.setAttribute('aria-hidden', 'true');
    const density = Math.min(2, Math.max(1, devicePixelRatio || 1));
    board.width = Math.round(WIDTH * density);
    board.height = Math.round(HEIGHT * density);
    const c = board.getContext('2d');
    const cut = el('canvas');
    let textile, loaded = null, highlight = null;
    let raf, anim, drag, closed = false;
    const still = matchMedia('(prefers-reduced-motion: reduce)');
    const act = (id, text, run, cls, glyph, tip) => tagged(button(text, run, cls, glyph, tip), id);
    const parityName = value => value === 'odd' ? t('Odd', 'Ímpares') : t('Even', 'Pares');
    const tag = text => el('span', 'loom-tag', text);
    const tip = (en, pt) => set(line, t(en, pt));
    const now = () => api.repair;
    const rowName = i => t('Row ', 'Carreira ') + (i + 1);
    const text = (en, pt) => el('p', '', t(en, pt));
    const undo = act('take-back', t('Undo', 'Desfazer'), () => {
        const prior = undoPick(now());
        if (prior !== now()) step(prior);
    }, '', 'undo');
    const hint = act('clue', t('Hint', 'Dica'), () => {
        const s = now();
        if (s.phase === 'locate') {
            highlight = s.fault;
            paint();
            tip('Look at row ' + (s.fault + 1) + '. Both neighbours start on the same threads.',
                'Veja a carreira ' + (s.fault + 1) + '. As duas vizinhas começam nos mesmos fios.');
        } else if (s.phase === 'lift') {
            set(line, t('Bring these forward', 'Puxe estes fios para a frente') + ' · ' +
                (parity(s.row) === 'odd' ? '1, 3, 5…' : '2, 4, 6…'));
        } else if (s.phase === 'choose') {
            tip('Both bind firmly. A red end is easier to find in the dark.',
                'As duas pontas ficam firmes. A vermelha é mais fácil de achar no escuro.');
        } else {
            tip('Use the gold button. You can take as long as you need.',
                'Use o botão dourado. Não há limite de tempo.');
        }
    }, '', 'detail');
    const footer = el('div', 'loom-actions', undo, hint);
    // Only the standalone desk owns a separate opt-in audio control.
    // Campaign sessions use their existing mute and volume settings.
    if (api.audition) {
        const listen = act('listen', '', async () => {
            listen.disabled = true;
            const ok = await api.audition.toggle();
            if (closed) return;
            listen.disabled = false;
            syncButton();
            if (!ok) tip('Sound is unavailable in this browser.', 'O som não está disponível neste navegador.');
        });
        function syncButton() {
            const active = api.audition.active;
            listen.setAttribute('aria-pressed', String(active));
            listen.textContent = active ? t('Sound on', 'Com som') : t('Sound off', 'Sem som');
        }
        syncButton();
        footer.insertBefore(listen, hint);
    }
    const caption = el('figcaption', 'loom-meter');
    info.append(header, body, line, footer);
    paper.append(el('figure', 'loom-board', board, caption), info);

    function paint(options = {}) {
        const current = options.state || now();
        drawFrame(c, current, options.draft || textile, options.cut || loaded, { ...options, highlight });
    }
    function sync() {
        const d = textile = repairDraft(now());
        loaded = null;
        painter.render(d, maps => {
            if (closed || textile !== d) return;
            paintCut(cut, maps);
            loaded = cut;
            if (!anim && !drag) paint();
        });
    }
    function stop() {
        if (raf) cancelAnimationFrame(raf);
        raf = anim = drag = null;
    }
    function run(before, verb, offset) {
        if (still.matches || !verb) { paint(); return; }
        const duration = loomTimes[verb];
        if (!duration || verb === 'mark') { paint(); return; }
        const old = ['pass', 'beat'].includes(verb);
        const start = performance.now() - offset * duration;
        const options = old ? { state: before, draft: repairDraft(before) } : {};
        anim = verb;
        const frame = time => {
            const fraction = Math.max(0, (time - start) / duration);
            if (fraction >= 1) {
                anim = raf = null;
                paint();
            } else {
                paint({ ...options, action: verb, t: fraction });
                raf = requestAnimationFrame(frame);
            }
        };
        frame(start + offset * duration);
    }
    function step(next, verb, offset = 0) {
        const before = now();
        stop();
        highlight = null;
        api.repair = next;
        if (!textile || ['mark', 'find'].includes(verb) || !verb) sync();
        api.persist();
        render(true);
        run(before, verb, offset);
        api.gesture(verb ? { verb, row: verb === 'find' ? next.fault : before.row, offset, still: still.matches } :
            { verb: 'stop' });
        if (next.phase === 'finished') api.done(bandResult(api.ending, next));
    }
    function perform(verb, value, offset = 0) {
        const s = now(), next = progress(s, verb, value);
        if (next === s) {
            if (verb === 'find') {
                highlight = value;
                paint();
                tip('Keep that row. Look for three matching rows and choose the one in the middle.',
                    'Guarde essa carreira. Procure três iguais e escolha a do meio.');
            } else if (verb === 'lift') {
                tip('That would repeat the last row. Lift the other threads.',
                    'Assim a carreira anterior se repete. Levante os outros fios.');
            }
            return;
        }
        step(next, verb, offset);
    }
    function point(e) {
        const box = board.getBoundingClientRect();
        return [(e.clientX - box.left) * WIDTH / box.width, (e.clientY - box.top) * HEIGHT / box.height];
    }
    board.onpointerdown = e => {
        if (!e.isPrimary || e.button !== 0) return;
        const [x, y] = point(e);
        if (now().phase === 'locate') {
            const row = identify(x, y);
            if (row !== null) perform('find', row);
        } else if (dragAmount(now(), x, y, x, y) !== null) {
            stop();
            board.setPointerCapture(e.pointerId);
            drag = { id: e.pointerId, x, y };
        }
    };
    function pull(e) {
        if (drag?.id !== e.pointerId) return null;
        return Math.max(0, Math.min(1, dragAmount(now(), drag.x, drag.y, ...point(e))));
    }
    board.onpointermove = e => {
        const t = pull(e);
        if (t != null) paint({ action: now().phase, t });
    };
    board.onpointerup = e => {
        const t = pull(e);
        if (t == null) return;
        drag = null;
        if (t > .57) perform(now().phase, undefined, t);
        else paint();
    };
    board.onlostpointercapture = board.onpointercancel = e => {
        if (drag?.id === e.pointerId) { drag = null; paint(); }
    };
    function rowChoice(i) {
        const odd = textile.lifts[i] === '5';
        const hint = rowName(i) + ' · ' + (odd ? t('Odd', 'Ímpares') : t('Even', 'Pares'));
        const item = act('row-' + (i + 1),
            [el('strong', '', String(i + 1)), el('small', '', odd ? '1·3' : '2·4')],
            () => perform('find', i), 'loom-row', null, hint);
        item.onfocus = () => { highlight = i; paint(); };
        item.onmouseenter = () => { highlight = i; paint(); };
        return item;
    }
    function reset(id) {
        api.ending = id;
        step(beginBand(id));
    }

    function render(focus = false) {
        const s = now(), scene = scenes[api.ending];
        const locate = s.phase === 'locate', finished = s.phase === 'finished';
        line.replaceChildren();
        line.hidden = finished;
        footer.hidden = finished;
        board.dataset.phase = paper.dataset.phase = s.phase;
        undo.disabled = locate;
        const endingName = t('After the letter', 'Depois da carta');
        set(header, api.rehearse ? label(endingName,
            tagged(select(api.ending, Object.entries(loomTitles).map(([id, title]) => [id, title[lang]]),
                reset, endingName), 'ending')) : tag(loomTitles[api.ending][lang]));
        const completed = locate ? 0 : s.row - s.fault;
        const ticks = Array.from({ length: 24 - s.fault }, (_, i) => el('i', i < completed ? 'set' : ''));
        set(caption, tag(t('Rows restored', 'Carreiras refeitas')),
            el('span', 'loom-ticks', ticks), el('strong', '', completed + ' / ' + ticks.length));
        const stage = (name, content, ...choices) => set(body,
            el('h2', '', name), content, el('div', 'loom-options', ...choices));
        if (locate) {
            set(body, tag(voices[scene.voice][lang]), el('blockquote', '', '“' + scene.opening[lang] + '”'),
                el('h2', '', t('Find the slipped row', 'Ache a falha')),
                text('Three rows start on the same threads. Choose the middle row to unpick it and the rows above.',
                    'Três carreiras começam nos mesmos fios. Escolha a do meio para desfazer essa carreira e as de cima.'),
                el('div', 'loom-rows', FIND_ROWS.map(rowChoice)));
        } else if (s.phase === 'lift') {
            const previous = parity(s.row - 1);
            stage(t('Lift a set of threads', 'Levante um grupo de fios'), [
                text('The last row began on ' + (previous === 'odd' ? '1, 3, 5…' : '2, 4, 6…') + ' Alternate to hold the next thread in place.',
                    'A última carreira começou nos fios ' + (previous === 'odd' ? '1, 3, 5…' : '2, 4, 6…') + ' Alterne para prender o próximo fio.'),
                tag(rowName(s.row))
            ], ...['odd', 'even'].map(id => act(id,
                parityName(id) + (id === 'odd' ? '   1 · 3 · 5' : '   2 · 4 · 6'), () => perform('lift', id))));
        } else if (s.phase === 'pass') {
            const right = fromLeft(s.row);
            const hint = right ? t('Pass to the right', 'Passar para a direita') : t('Pass to the left', 'Passar para a esquerda');
            stage(t('Pass the shuttle', 'Passe a lançadeira'),
                text('The raised threads leave a gap. Slide the wooden shuttle all the way through or use the button.',
                    'Os fios levantados abrem uma passagem. Deslize a lançadeira de madeira até o outro lado ou use o botão.'),
                act('pass', hint, () => perform('pass'), 'loom-main', right ? 'next' : 'back'));
        } else if (s.phase === 'beat') {
            stage(t('Set the row', 'Assente a carreira'),
                text('The new thread is loose. Pull the comb down to bring it snug against the cloth or use the button.',
                    'O fio novo está solto. Puxe o pente para baixo até encostar o fio no tecido ou use o botão.'),
                act('beat', t('Draw the comb down', 'Puxar o pente'), () => perform('beat'), 'loom-main', 'more'));
        } else if (s.phase === 'choose') {
            stage(t('The last thread', 'O último fio'),
                text('A pale thread will hide your work. A red one will say someone was here.',
                    'Um fio claro esconde o conserto. O vermelho mostra que alguém passou por aqui.'),
                ...MARKS.map((id, i) => act(id, i ? t('Leave a red line', 'Deixar uma linha vermelha') :
                    t('Match the linen', 'Usar o mesmo tom do linho'),
                    () => perform('mark', id), 'loom-choice loom-' + id, 'diamond')));
        } else {
            const end = bandResult(api.ending, s);
            stage(s.mark === 'match' ? t('A hidden seam', 'Uma emenda invisível') :
                t('A red line', 'Uma linha vermelha'), el('blockquote', '', end.text[lang]),
                act('open-band', t('Edit this cloth', 'Editar este tecido'), () => api.openBand(end.draft), 'loom-main', 'tune'),
                api.rehearse ? act('again', t('Try again', 'Refazer'), () => reset(api.ending), '', 'refresh') :
                    act('done', t('Return', 'Voltar'), api.leave, '', 'back'));
        }
        if (focus) body.querySelector('button')?.focus({ preventScroll: true });
    }
    body.setAttribute('aria-live', 'polite');
    body.setAttribute('aria-atomic', 'true');
    sync();
    render();
    paint();
    return { root: paper, close() { closed = true; stop(); api.gesture({ verb: 'stop' }); } };
}

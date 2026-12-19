import { el, button, active, set } from './dom.mjs';
import { download, packWorker, tagged } from './loom-paint.mjs';
import { drapeScene } from './loom-drape-scene.mjs';

export function openDrape(owner, draft, maps, t, size, leave) {
    const dialog = tagged(el('dialog', 'loom-drape'), 'hanging');
    const canvas = tagged(el('canvas'), 'folds');
    const title = t('Hanging cloth', 'Pano suspenso');
    const controls = el('div', 'loom-fold-controls');
    const air = el('div', 'loom-air');
    const hint = el('p', 'loom-note',
        t('Drag or use the arrows to turn. + and − zoom.', 'Arraste ou use as setas para girar. + e − ajustam o zoom.'));
    const number = (n, k = 0) => n.toFixed(k).replace('.', t('.', ','));
    const alert = el('p', 'loom-feedback');
    alert.setAttribute('role', 'status');
    const stress = el('p', 'loom-stress');
    const prefs = matchMedia('(prefers-reduced-motion: reduce)');
    const base = { orbit: -13, tilt: 8, light: 143, zoom: 1, gather: .23, inspect: false };
    const state = { ...base, still: prefs.matches };
    let scene, closed = false, exportJob, drag;
    const act = (id, text, handler, css, glyph) => tagged(button(text, handler, css, glyph), id);
    const pair = (...els) => el('div', 'loom-fold-pair', ...els);
    const finish = act('back-to-draft', t('Back to design', 'Voltar ao desenho'), () => close(), '', 'back');
    const inspect = act('strain', t('Stretch', 'Deformação'), () => { state.inspect = true; sync(); });
    const inspectOff = act('cloth', t('Cloth', 'Tecido'), () => { state.inspect = false; sync(); });
    const reset = act('centre', t('Fit', 'Enquadrar'), () => {
        Object.assign(state, { orbit: base.orbit, tilt: base.tilt, zoom: 1 });
        sync();
    });
    dialog.setAttribute('aria-label', title);
    canvas.tabIndex = 0;
    canvas.setAttribute('role', 'img');
    canvas.setAttribute('aria-label', title + '. ' + hint.textContent);
    function tug(side) {
        if (state.still || exportJob) return;
        scene.pull(side);
    }
    const left = act('pull-left', t('Tug left', 'Puxar à esquerda'), () => tug(-1));
    const right = act('pull-right', t('Tug right', 'Puxar à direita'), () => tug(1));
    const still = tagged(el('input'), 'still');
    still.type = 'checkbox';
    still.checked = state.still;
    still.onchange = () => { state.still = still.checked; sync(); };
    const stillLabel = el('label', 'loom-still', still, t('Hold still', 'Manter parado'));
    function preference() {
        if (prefs.matches) {
            state.still = still.checked = true;
            sync();
        }
    }
    const sliders = {};
    function slider(id, name, min, max, divisor = 1, unit = '°') {
        const field = tagged(el('input'), id);
        Object.assign(field, { type: 'range', min, max, step: 1 });
        field.setAttribute('aria-label', name);
        const output = el('output');
        const write = value => {
            field.value = Math.round(value * divisor);
            set(output, (id === 'zoom' ? number(value, 1) : number(value * divisor)) + unit);
            field.setAttribute('aria-valuetext', output.textContent);
        };
        field.oninput = () => {
            const v = field.valueAsNumber / divisor;
            if (id === 'gather') write(v);
            else { state[id] = v; sync(); }
        };
        field.onchange = () => {
            if (id === 'gather') { state[id] = field.valueAsNumber / divisor; sync(); }
        };
        sliders[id] = write;
        return el('div', 'loom-slider', el('span', '', name), field, output);
    }
    const description = t('32.4 × 36 cm · 7 ties', '32,4 × 36 cm · 7 laços');
    const exportName = t('Save pose · GLB', 'Salvar pose · GLB');
    const downloadPose = act('pose', exportName, () => {
        if (exportJob) { exportJob(); done(); return; }
        const positions = scene.snapshot();
        set(alert, t('Packing the cloth…', 'Gerando o tecido…'));
        set(downloadPose, t('Cancel', 'Cancelar'));
        exportJob = packWorker(draft, size, () => {}, bytes => {
            download('Hanging-' + size + '.glb', bytes, 'model/gltf-binary');
            done(t('Saved the cloth alone.', 'Apenas o tecido foi salvo.'));
        }, () => done(t('Export failed. Try smaller maps.', 'Falha ao exportar. Tente mapas menores.')), positions);
        lock();
    }, 'loom-main', 'export');
    function done(message = '') {
        exportJob = null;
        set(alert, message);
        set(downloadPose, exportName);
        lock();
    }
    function lock() {
        left.disabled = right.disabled = state.still || !!exportJob;
    }
    function sync() {
        if (closed) return;
        active(inspect, state.inspect);
        active(inspectOff, !state.inspect);
        lock();
        for (const [id, write] of Object.entries(sliders)) write(state[id]);
        scene.set(state);
    }
    function report({ low, high, tick, moving }) {
        canvas.dataset.tick = tick;
        canvas.dataset.moving = String(moving);
        const v = t('Compression ', 'Compressão ') + number(-low * 100, 1) + '%';
        const w = t('Stretch ', 'Alongamento ') + number(high * 100, 1) + '%';
        stress.hidden = !state.inspect;
        set(stress, el('span', '', v), el('span', '', w));
    }
    function close(failed = false) {
        if (closed) return;
        closed = true;
        prefs.removeEventListener('change', preference);
        scene?.close();
        exportJob?.();
        dialog.close();
        dialog.remove();
        leave(failed);
    }
    const clamp = (x, min, max) => Math.max(min, Math.min(max, x));
    function orbit(a, b) {
        state.orbit = clamp(Math.round(a), -55, 55);
        state.tilt = clamp(Math.round(b), -26, 26);
        sync();
    }
    canvas.onpointerdown = e => {
        if (!e.isPrimary || e.button !== 0) return;
        drag = { x: e.clientX, y: e.clientY, a: state.orbit, b: state.tilt };
        canvas.setPointerCapture(e.pointerId);
    };
    canvas.onpointermove = e => {
        if (!drag || !canvas.hasPointerCapture(e.pointerId)) return;
        orbit(drag.a + (drag.x - e.clientX) * .23, drag.b + (e.clientY - drag.y) * .18);
    };
    canvas.onpointercancel = canvas.onlostpointercapture = canvas.onpointerup = () => { drag = null; };
    canvas.onkeydown = e => {
        if (e.ctrlKey || e.altKey || e.metaKey) return;
        const deltas = { ArrowLeft: [-4, 0], ArrowRight: [4, 0], ArrowUp: [0, 3], ArrowDown: [0, -3] };
        if (Object.hasOwn(deltas, e.key)) {
            e.preventDefault();
            const [da, db] = deltas[e.key];
            orbit(state.orbit + da, state.tilt + db);
        } else if (['+', '=', '-', '_'].includes(e.key)) {
            e.preventDefault();
            state.zoom = clamp(state.zoom + (['-', '_'].includes(e.key) ? -.5 : .5), 1, 8);
            sync();
        }
    };
    dialog.onkeydown = e => {
        e.stopPropagation();
        if (e.key === 'Escape') { e.preventDefault(); close(); }
    };
    dialog.oncancel = e => { e.preventDefault(); close(); };

    controls.append(pair(inspectOff, inspect), stress,
        slider('gather', t('Gather', 'Franzido'), 0, 38, 100, '%'),
        slider('orbit', t('Turn', 'Giro'), -55, 55), slider('tilt', t('Tilt', 'Inclinação'), -26, 26),
        slider('zoom', 'Zoom', 10, 80, 10, '×'), slider('light', t('Light', 'Luz'), 0, 360),
        el('div', 'loom-fold-view', stillLabel, reset), pair(left, right), downloadPose,
        el('small', 'loom-note', size + ' px · ' + t('Current folds, no rail', 'Dobras atuais, sem a vara')), alert);
    air.append(canvas, hint);
    dialog.append(el('header', 'loom-fold-head',
        el('div', '', el('span', 'loom-tag', description), el('h2', '', title)), finish),
        el('div', 'loom-fold-body', air, controls));
    owner.append(dialog);
    dialog.showModal();
    try {
        scene = drapeScene(canvas, draft, maps, report, () => close(true));
        sync();
        prefs.addEventListener('change', preference);
        canvas.focus({ preventScroll: true });
    } catch (error) {
        dialog.close();
        dialog.remove();
        throw error;
    }
    return { close };
}

import { el, active, button, label, select, set } from './dom.mjs';
import { DYES, FIBRES, PATTERNS, THREADS, binding, readDraft, sampleDraft } from '../Engine/loom.mjs';
import { download, packWorker, paintCut, tagged } from './loom-paint.mjs';
import { draftGrid } from './loom-grid.mjs';

export function materialPane(api) {
    const { t, painter } = api;
    const repeat = t('Repeat', 'Repetição');
    const volume = t('Relief', 'Relevo');
    const spacing = t('Spacing', 'Espaço');
    const illumination = t('Light', 'Luz');
    const number = v => v.toFixed(1).replace('.', t('.', ','));
    const size = px => px + ' px';
    const act = (id, text, run, cls, glyph) => tagged(button(text, run, cls, glyph), id);
    const title = text => el('h2', '', text);
    const group = (name, ...items) => el('section', 'loom-box', title(name), ...items);
    const choices = (keys, names) => keys.map((id, i) => [id, names[i]]);
    let maps, room, closed = false, cancelPack, timer, angle = 134, tiles = 1;

    const patterns = choices(PATTERNS, [
        t('Window band', 'Faixa da janela'), t('Quay twill', 'Sarja do cais'),
        t('Stone steps', 'Degraus de pedra'), t('Little eyes', 'Olhinhos'),
        t('Portico at dusk', 'Pórtico ao anoitecer'), t('Winter checks', 'Xadrez de inverno')
    ]);
    const themes = choices(Object.keys(DYES), [
        t('Strait', 'Estreito'), t('Madder', 'Ruiva'), t('Myrtle', 'Murta'), t('Smoke', 'Fumaça')
    ]);
    const fibres = choices(FIBRES, [t('Linen', 'Linho'), t('Wool', 'Lã'), t('Silk', 'Seda')]);
    const mapsNames = [
        ['lamp', t('Raking light', 'Luz rasante')], ['base', t('Colour', 'Cor')],
        ['normal', t('Normals +Y', 'Normais +Y')], ['orm', 'ORM'],
        ['relief', t('Height', 'Altura')], ['dye', t('Dye mask', 'Máscara de cor')],
        ['detail', t('Variation', 'Variação')], ['grain', t('Warp direction', 'Direção dos fios')]
    ];
    const status = el('p', 'loom-feedback');
    status.setAttribute('role', 'status');
    function notice(value = '', alert = false) {
        status.classList.toggle('loom-alert', alert);
        set(status, value);
    }
    function edit(candidate) {
        api.change(candidate);
        update();
    }
    function patch(changes) { edit(readDraft({ ...api.draft, ...changes })); }
    function choose(id, name, entries, run) {
        const control = tagged(select('', entries, run, name), id);
        return { control, root: label(name, control) };
    }
    const grid = draftGrid(api, edit);
    const preset = choose('preset', t('Weave', 'Desenho'), [['', t('Custom', 'Personalizado')], ...patterns],
        id => { if (id) edit(readDraft({ ...sampleDraft(id), palette: api.draft.palette })); });
    const theme = choose('dyes', t('Palette', 'Paleta'), [['', t('Custom', 'Personalizada')], ...themes],
        id => { if (id) patch({ palette: DYES[id] }); });
    const fibre = choose('fibre', t('Fibre', 'Fibra'), fibres, fibre => patch({ fibre }));
    function slider(id, name, min, max, commit, format) {
        const field = tagged(el('input'), id);
        const output = el('output');
        Object.assign(field, { type: 'range', min, max, step: 1 });
        field.setAttribute('aria-label', name);
        const setValue = value => {
            field.value = value;
            set(output, format(value));
            field.setAttribute('aria-valuetext', format(value));
        };
        field.oninput = () => {
            setValue(field.valueAsNumber);
            if (id === 'angle') commit(field.valueAsNumber);
        };
        field.onchange = () => { if (id !== 'angle') commit(field.valueAsNumber); };
        return { root: el('div', 'loom-slider', el('span', '', name), field, output), setValue };
    }

    const pitch = slider('pitch', spacing, 2, 30, pitch => patch({ pitch }), p => number(p / 10) + ' mm');
    const relief = slider('relief', volume, 20, 150, relief => patch({ relief }), p => p + '%');
    const lamp = slider('angle', illumination, 0, 360, value => {
        angle = value;
        if (!timer) timer = requestAnimationFrame(() => { timer = null; preview(); });
    }, p => p + '°');
    lamp.setValue(angle);
    const variation = act('grain', t('Vary the yarn', 'Variar o fio'), () =>
        patch({ seed: (api.draft.seed + 137) % 65536 }), '', 'refresh');
    const palettes = [0, 1, 2, 3].map(i => {
        const colour = tagged(el('input'), 'dye-' + (i + 1));
        const hex = tagged(el('input'), 'hex-' + (i + 1));
        const name = t('Dye ', 'Cor ') + (i + 1);
        colour.type = 'color';
        colour.setAttribute('aria-label', name);
        Object.assign(hex, { type: 'text', maxLength: 7, spellcheck: false, autocomplete: 'off', size: 7 });
        hex.setAttribute('aria-label', name + ' · HEX');
        const enter = value => {
            if (!/^#?[0-9a-f]{6}$/i.test(value)) {
                hex.value = api.draft.palette[i];
                notice(t('Use a six-digit colour such as #ba7432.', 'Use seis dígitos, como em #ba7432.'), true);
                return;
            }
            const palette = [...api.draft.palette];
            palette[i] = '#' + value.replace('#', '');
            patch({ palette });
        };
        colour.onchange = () => enter(colour.value);
        hex.onchange = () => enter(hex.value.trim());
        hex.onkeydown = e => { if (e.key === 'Enter') hex.blur(); };
        return { colour, hex, root: el('div', 'loom-dye', el('span', '', String(i + 1)), colour, hex) };
    });

    const view = choose('view', t('View', 'Ver'), mapsNames, () => preview());
    view.control.value = 'lamp';
    const swatch = tagged(el('canvas', 'loom-swatch'), 'swatch');
    swatch.width = swatch.height = 768;
    swatch.setAttribute('role', 'img');
    const cut = el('canvas');
    const caption = el('p', 'loom-note');
    const zoom = [1, 2, 4].map(n => act('repeat-' + n, n + '×', () => { tiles = n; preview(); }));
    function preview() {
        const name = view.control.value;
        lamp.root.hidden = name !== 'lamp';
        zoom.forEach((item, i) => active(item, tiles === 2 ** i));
        const mm = number(THREADS * api.draft.pitch * .1 * tiles);
        set(caption, '24 × 24  ·  ' + repeat + ' ' + tiles + '×  ·  ' + mm + ' mm');
        swatch.setAttribute('aria-label', view.control.selectedOptions[0].text + ' · ' + mm + ' mm');
        if (!maps) return;
        paintCut(cut, maps, name, angle);
        const c = swatch.getContext('2d');
        const length = swatch.width / tiles;
        c.imageSmoothingQuality = 'high';
        for (let y = 0; y < tiles; y++) for (let x = 0; x < tiles; x++) {
            c.drawImage(cut, x * length, y * length, length, length);
        }
    }
    const undo = act('undo', t('Undo', 'Desfazer'), () => { api.undo(); update(); }, '', 'undo');
    const redo = act('redo', t('Redo', 'Refazer'), () => { api.redo(); update(); }, '', 'redo');
    const pickFile = tagged(el('input'), 'source');
    Object.assign(pickFile, { type: 'file', accept: '.json,application/json', hidden: true });
    pickFile.onchange = async () => {
        const file = pickFile.files[0];
        pickFile.value = '';
        if (!file) return;
        try {
            if (file.size > 4096) throw RangeError();
            const d = readDraft(await file.text());
            if (closed) return;
            edit(d);
            notice(t('Draft loaded. Undo restores the previous cloth.', 'Desenho aberto. Desfazer recupera o tecido anterior.'));
        } catch {
            notice(t('Choose Pattern.json from a loom pack. Your cloth is safe.',
                'Escolha Pattern.json de um pacote do tear. Seu tecido continua aqui.'), true);
        }
    };
    const load = act('import', t('Open JSON', 'Abrir JSON'), () => pickFile.click(), '', 'import');
    const save = act('save', t('Save JSON', 'Salvar JSON'), () =>
        download('Pattern.json', JSON.stringify(api.draft, null, 2) + '\n', 'application/json'), '', 'export');

    const resolution = choose('size', t('Maps', 'Mapas'), [256, 512, 1024, 2048].map(v => [v, size(v)]), () => {});
    resolution.control.value = '1024';
    const zipName = t('Material ZIP', 'Material ZIP');
    const zip = act('zip', zipName, () => {
        if (cancelPack) { cancelPack(); endPack(); notice(t('Stopped.', 'Interrompido.')); return; }
        const d = api.draft;
        const px = Number(resolution.control.value);
        if (!binding(d).bound) return;
        set(zip, t('Cancel', 'Cancelar'));
        notice(t('Spinning threads…', 'Fiando…'));
        cancelPack = packWorker(d, px, (n, total) => {
            set(progress, t('Packing ', 'Gerando ') + size(px) + ' · ' + n + '/' + total);
        }, bytes => {
            endPack();
            download('Loom-' + px + '.zip', bytes, 'application/zip');
            notice(t('The ZIP includes the editable pattern.', 'O ZIP inclui o desenho editável.'));
        }, () => {
            endPack();
            notice(t('Could not pack this size. Try 512 px or save the JSON.',
                'Falha ao gerar o pacote. Tente 512 px ou salve o JSON.'), true);
        });
    }, 'loom-main', 'export');
    const progress = el('span', 'loom-cell');
    progress.setAttribute('role', 'status');
    function endPack() {
        cancelPack = null;
        set(progress);
        set(zip, zipName);
        zip.disabled = !binding(api.draft).bound;
    }

    const paletteControls = el('div', 'loom-palette', palettes.map(item => item.root));
    const sourceControls = el('div', 'loom-pair', save, load, pickFile);
    const settings = group(t('Threads', 'Fios'), preset.root, theme.root, paletteControls,
        fibre.root, pitch.root, relief.root, variation,
        el('div', 'loom-pair', undo, redo), sourceControls);
    const drape = api.drape ? act('drape', t('Drape', 'Caimento'), async () => {
        if (room || !maps) return;
        const target = api.draft;
        drape.disabled = true;
        notice(t('Hanging the sample…', 'Pendurando a amostra…'));
        const leave = lost => {
            room = null;
            if (closed) return;
            drape.disabled = false;
            drape.focus({ preventScroll: true });
            if (lost) notice(t('3D view unavailable. The flat sample and ZIP are still here.',
                'A vista 3D está indisponível. A amostra plana e o ZIP continuam aqui.'), true);
        };
        try {
            const { openDrape } = await import('./loom-drape.mjs');
            if (closed || target !== api.draft) return;
            notice();
            room = openDrape(page, target, maps, t, Number(resolution.control.value), leave);
        } catch { leave(true); }
    }, '', 'hand') : null;
    const viewer = el('section', 'loom-box loom-preview',
        el('div', 'loom-map-menu', view.root, el('div', 'loom-zoom', zoom)),
        swatch, caption, lamp.root,
        el('div', 'loom-download', resolution.root, drape, zip), progress, status);
    const page = el('div', 'loom-page loom-design', settings, viewer, grid.root);
    page.addEventListener('keydown', e => {
        if (e.defaultPrevented || (!e.ctrlKey && !e.metaKey) || e.altKey || e.target.matches('input, select, textarea')) return;
        if (e.key.toLowerCase() !== 'z') return;
        e.preventDefault();
        (e.shiftKey ? redo : undo).click();
    });
    function update() {
        const d = api.draft;
        preset.control.value = PATTERNS.find(id => {
            const p = sampleDraft(id);
            return ['groups','warp','weft','lifts'].every(field => d[field] === p[field]);
        }) || '';
        theme.control.value = Object.keys(DYES).find(id => DYES[id].every((hex, i) => d.palette[i] === hex)) || '';
        fibre.control.value = d.fibre;
        palettes.forEach(({ colour, hex }, i) => { colour.value = hex.value = d.palette[i]; });
        pitch.setValue(d.pitch);
        relief.setValue(d.relief);
        undo.disabled = !api.before.length;
        redo.disabled = !api.after.length;
        const tied = grid.update();
        if (drape) drape.disabled = true;
        zip.disabled = !tied && !cancelPack;
        notice(tied ? '' : t('A strand floats across the whole repeat. Bind it before packing.',
            'Um fio atravessa a peça inteira sem se prender. Prenda o fio antes de exportar.'), !tied);
        if (!maps) preview();
        swatch.setAttribute('aria-busy', 'true');
        painter.render(d, result => {
            if (closed || d !== api.draft) return;
            maps = result;
            if (drape) drape.disabled = !tied;
            preview();
            swatch.setAttribute('aria-busy', 'false');
        });
    }
    update();
    return {
        root: page,
        close() {
            closed = true;
            room?.close();
            cancelPack?.();
            if (timer) cancelAnimationFrame(timer);
        }
    };
}

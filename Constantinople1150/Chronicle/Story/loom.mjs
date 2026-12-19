import { active, button, el, link, set } from './dom.mjs';
import { readDraft, sampleDraft } from '../Engine/loom.mjs';
import { readRepair } from '../Engine/loom-repair.mjs';
import { beginBand, loomName } from './loom-story.mjs';
import { repairPane } from './loom-action.mjs';
import { materialPane } from './loom-design.mjs';
import { loomPainter, tagged } from './loom-paint.mjs';

function context(api) {
    const { t } = api;
    const p = (en, pt) => el('p', '', t(en, pt));
    const source = (url, name) => {
        const a = link(url, name);
        a.target = '_blank';
        a.rel = 'noopener noreferrer';
        return a;
    };
    return el('details', 'loom-guide', el('summary', '', t('How it works & sources', 'Como funciona e fontes')),
        el('div', 'loom-guide-body',
            p('The warp runs vertically. Each pass lays one horizontal weft. In plain weave, odd and even ends take turns on top. The last six rows are numbered from the bottom. All gestures have a button equivalent.',
              'A urdidura é vertical. Cada passada acrescenta um fio horizontal de trama. No ponto tela, os fios ímpares e pares se alternam por cima. As últimas seis carreiras são numeradas de baixo para cima. Cada gesto também tem um botão.'),
            p('In the editor, click a crossing or select a row and warp. Assign a dye to either thread. A warp belongs to one of four groups. Raising a group affects that entire set in the chosen row. The small dashes show which thread is on top.',
              'No editor, clique em um cruzamento ou selecione uma carreira e um fio vertical. Escolha a cor de cada fio. Cada vertical pertence a um dos quatro grupos. Erga um grupo para mover todos os fios dele nessa carreira. Os traços mostram qual fio passa por cima.'),
            p('A float passes several threads without changing sides. Find includes the join between tiles. Bind resets the groups to plain weave and keeps the colour stripes. Save JSON to return to the design or download the material pack for eight maps and a glTF sample.',
              'Um fio pode saltar sobre vários outros sem mudar de lado. Achar inclui a emenda entre repetições. Prender volta ao ponto tela sem mudar as cores. Salve o JSON para continuar depois ou baixe o pacote com oito mapas e uma amostra glTF.'),
            el('p', '', t('The upright frame is an interpretation of ', 'O tear vertical é uma interpretação do '),
                source('https://grbs.library.duke.edu/index.php/grbs/article/view/16558', t('Gang Wu’s study', 'estudo de Gang Wu')),
                t('. The four-group editor is a modern design aid. It models ', '. O editor de quatro grupos é uma ferramenta moderna. Ele simula '),
                source('https://museum.gwu.edu/structure', t('simple interlacings', 'entrelaçamentos simples')),
                t('. The ', '. A '),
                source('https://www.clevelandart.org/art/1974.99', t('Byzantine silk at Cleveland', 'seda bizantina de Cleveland')),
                t(' uses a more complex compound twill.', ' usa uma sarja composta, mais complexa.'))));
}

// The host owns persistence, reward policy and focus outside this surface.
// No campaign imports, global key bindings or automatic writes.
export function mountLoom(root, options = {}) {
    const ending = options.ending || 'third';
    const initial = beginBand(ending);
    let repair = initial, draft = sampleDraft(), pane, closed = false, recovered = false;
    if (options.repair != null) {
        try {
            const saved = readRepair(options.repair);
            if (saved.fault !== initial.fault) throw TypeError();
            repair = saved;
        } catch { recovered = true; }
    }
    if (options.draft != null) {
        try { draft = readDraft(options.draft); }
        catch { recovered = true; }
    }
    const painter = loomPainter(), shell = el('div', 'loom-app');
    const api = {
        lang: options.lang === 'pt' ? 'pt' : 'en',
        ending, repair, draft, painter, before: [], after: [],
        mode: options.mode === 'design' ? 'design' : 'repair',
        rehearse: !!options.rehearse,
        drape: !!options.drape,
        audition: options.audition,
        gesture(event) { options.onGesture?.(event); },
        t: (en, pt) => api.lang === 'pt' ? pt : en,
        change(d) {
            d = readDraft(d);
            if (JSON.stringify(d) === JSON.stringify(api.draft)) return;
            api.before.push(api.draft);
            if (api.before.length > 48) api.before.shift();
            api.after.length = 0;
            api.draft = d;
            api.persist();
        },
        undo() {
            if (api.before.length) {
                api.after.push(api.draft);
                api.draft = api.before.pop();
                api.persist();
            }
        },
        redo() {
            if (api.after.length) {
                api.before.push(api.draft);
                api.draft = api.after.pop();
                api.persist();
            }
        },
        openBand(d) { api.change(d); show('design'); },
        persist() { if (!closed) options.onSave?.(state()); },
        done(result) { if (!closed) options.onFinish?.(result, state()); },
        leave() { if (!closed) options.onLeave?.(state()); }
    };
    function state() {
        const { lang, ending, repair, draft, mode } = api;
        return Object.freeze({ v: 1, lang, ending, repair, draft, mode });
    }
    function show(mode, focus = mode) {
        if (closed) return;
        api.mode = mode;
        api.persist();
        render(focus);
    }
    function render(focus) {
        pane?.close();
        const { t, lang, mode } = api;
        shell.lang = lang === 'pt' ? 'pt-BR' : 'en';
        const tab = (key, text, icon) => active(tagged(button(text, () => {
            if (key !== api.mode) show(key);
        }, '', icon), key), key === mode);
        const language = tagged(button(lang === 'en' ? 'PT' : 'EN', () => {
            api.lang = api.lang === 'en' ? 'pt' : 'en';
            show(api.mode, 'language');
        }, '', null, lang === 'en' ? 'Português do Brasil' : 'English'), 'language');
        const back = options.onLeave ? tagged(button(t('Back', 'Voltar'), api.leave, '', 'back'), 'back') : null;
        const head = el('header', 'loom-head', el('div', 'loom-brand',
            el('span', 'loom-tag', t('Constantinople 1150 · Loom', 'Constantinopla 1150 · Tear')),
            el('h1', '', loomName[lang])), el('nav', '',
            tab('repair', t('Repair', 'Conserto'), 'hand'),
            tab('design', t('Materials', 'Materiais'), 'tune'), language, back));
        pane = mode === 'design' ? materialPane(api) : repairPane(api);
        const notice = recovered ? el('p', 'loom-alert', t('One saved part could not be read and was reset.',
            'Uma parte dos dados salvos estava ilegível e foi reiniciada.')) : null;
        set(shell, head, notice, pane.root, context(api));
        if (focus) shell.querySelector('[data-loom="' + focus + '"]')?.focus({ preventScroll: true });
    }
    shell.addEventListener('keydown', e => {
        if (e.key === 'Escape' && !e.defaultPrevented && !e.target.matches('input,select')) {
            if (options.onLeave) { e.preventDefault(); e.stopPropagation(); api.leave(); }
        }
    });
    set(root, shell);
    render();
    return {
        state, recovered,
        focus() { shell.querySelector('.loom-body button, [data-loom=preset]')?.focus(); },
        destroy() {
            if (closed) return;
            closed = true;
            pane.close();
            painter.close();
            shell.remove();
        }
    };
}

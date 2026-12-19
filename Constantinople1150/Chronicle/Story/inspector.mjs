import { add, el, button, icon, label, quantity, select, active, set, identify } from './dom.mjs';
import { catalog } from '../Systems/index.mjs';
import { props, gestures } from './validate.mjs';

export const propsLabel = {
    loaf: ['Loaf', 'Pão'], selvedge: ['Joined strip', 'Tira inteira'],
    selvedge_a: ['Leon’s strip', 'Tira de Leão'], selvedge_b: ['Zoe’s strip', 'Tira de Zoé'],
    staff: ['Staff', 'Bordão'], tablet: ['Wax tablet', 'Tabuinha de cera'],
    board: ['Game board', 'Tabuleiro'], coin: ['Coin', 'Moeda'], figs: ['Figs', 'Figos']
};
const gestureLabel = {
    idle: ['Rest', 'Repouso'], talk: ['Speak', 'Falar'], interact: ['Offer or accept', 'Entregar ou receber'],
    point: ['Point', 'Apontar'], inspect: ['Inspect', 'Examinar']
};

export function lines(target, field, edit, t, max = 150, prefix = '') {
    const group = el('div', 'translations');
    for (const language of ['en', 'pt']) {
        const name = language === 'en' ? 'English' : 'Português (BR)';
        const input = el('textarea');
        input.lang = language === 'en' ? 'en' : 'pt-BR';
        input.value = target[field][language];
        input.required = true;
        input.maxLength = 500;
        input.rows = max <= 65 ? 2 : 4;
        input.setAttribute('aria-label', [prefix, name].filter(Boolean).join(' · '));
        const count = el('span', 'count');
        const measure = () => {
            const bad = !input.value.trim() || /[\u0000-\u001f\u007f\u202a-\u202e\u2066-\u2069]/.test(input.value);
            input.setAttribute('aria-invalid', String(bad));
            count.textContent = bad ? t('One line required', 'Escreva uma linha') : input.value.length + ' / ' + max;
            count.classList.toggle('long', input.value.length > max || bad);
        };
        measure();
        input.addEventListener('keydown', e => { if (e.key === 'Enter') e.preventDefault(); });
        input.addEventListener('input', () => {
            measure();
            edit(() => { target[field][language] = input.value; }, input);
        });
        group.append(el('label', 'translation', el('span', 'label', name, count), input));
    }
    return group;
}

const block = (title, ...content) => el('section', 'block', el('h4', '', title), ...content);
const inline = (...nodes) => el('div', 'fields', ...nodes);

export function inspector({ data, row, scene, t, lang, tab, reply, node, variant, speaker, controls }) {
    const { edit, change, chooseTab, pickReply, pickVariant, jump, askQuestion, extend, preview, openScript } = controls;
    const form = el('div', 'sheet');
    const tabs = [
        ['lines', t('Dialogue', 'Diálogo'), 'talk'],
        ['cue', t('Direction', 'Direção'), 'tune'],
        ['notes', t('Journal', 'Diário'), 'book']
    ];
    const bar = el('div', 'segmented');
    for (const [id, title, glyph] of tabs) {
        const text = id === 'lines' && node.startsWith('#') ? t('Ending', 'Final') : title;
        bar.append(active(button(text, () => chooseTab(id), 'tab', glyph), id === tab));
    }
    const entry = data.nodes[scene.root];
    const headings = (title, small) => el('div', 'section-title', el('h3', '', title), el('code', 'key', small));
    const localized = (name, obj, key, max = 150) => block(name, lines(obj, key, edit, t, max, name));

    if (tab === 'notes') {
        const chapter = data.chapters[scene.chapter];
        form.append(headings(t('Journal', 'Diário'), scene.chapter));
        const options = new Set((row?.choices ?? []).map(c => c.log).filter(Boolean));
        if (node.startsWith('#')) {
            for (const source of Object.values(data.nodes)) {
                for (const c of source.choices) if ('#' + c.ending === node && c.log) options.add(c.log);
            }
        }
        for (const key of options) {
            form.append(localized(t('Entry', 'Anotação') + ' · ' + key, data.journal, key));
        }
        for (const stage of scene.stages) {
            form.append(localized(t('Objective', 'Objetivo') + ' · ' + stage.id, stage, 'objective'));
        }
        if (node === '@') form.append(localized(t('Duel objective', 'Objetivo do duelo'), data.duel, 'objective'));
        form.append(localized(t('Chapter name', 'Título do capítulo'), chapter, 'title', 50),
            button(t('Edit story title and opening', 'Editar título e abertura'), openScript, 'wide secondary', 'book'));
        return { bar, form };
    }

    if (tab === 'cue') {
        form.append(headings(t('Direction', 'Direção'), node));
        if (row?.speaker) {
            const types = (table, list) => list.map(id => [id, t(...table[id])]);
            const cue = (k, value) => change(() => { if (value) row[k] = value; else delete row[k]; });
            const title = t('Gesture', 'Gesto'), prop = t('Prop', 'Objeto');
            form.append(block(t('Performance', 'Atuação'), inline(
                label(title, select(row.gesture ?? 'talk', types(gestureLabel, gestures), v => cue('gesture', v), title)),
                label(prop, select(row.prop ?? '', [['', t('None', 'Nenhum')], ...types(propsLabel, props)], v => cue('prop', v), prop))
            ), el('p', 'hint', t('These cues travel with the line. The scene renderer decides which models can perform them.',
                'A fala traz essas indicações. O jogo decide quais modelos podem executá-las.'))));
        }
        const place = el('div', 'place', icon('pin'), el('span', '', speaker.place[lang]));
        form.append(block(t('District stop', 'Parada no bairro'), place,
            el('code', 'key', [speaker.site, speaker.route, speaker.stop].join(' / '))));
        if (entry.heading) form.append(localized(t('Scene heading', 'Título da cena'), entry, 'heading', 50));
        form.append(el('p', 'hint', t('Changes to the following fields affect this speaker in every scene.',
            'As alterações abaixo valem para todas as cenas desta pessoa.')));
        for (const [key, name] of [['name', t('Name', 'Nome')], ['role', t('Role', 'Função')],
            ['action', t('Prompt', 'Ação')], ['place', t('Place', 'Local')]]) {
            form.append(localized(name, speaker, key, 50));
        }
        return { bar, form };
    }

    if (node === '@') {
        form.append(headings(t('Staff bout', 'Duelo de bordão'), node),
            localized(t('Objective', 'Objetivo'), data.duel, 'objective'));
        for (const [key, id] of Object.entries(data.duel.outcomes))
            form.append(button(key + ' → ' + id, () => jump(id), 'wide secondary', 'graph'));
        form.append(button(t('Test each outcome', 'Testar os resultados'), preview, 'wide secondary', 'play'));
        return { bar, form };
    }

    const choice = row.choices?.[reply];
    const title = node.startsWith('#') ? t('Ending', 'Final') : choice
        ? t('Player reply ', 'Resposta ') + (reply + 1) : speaker.name[lang];
    form.append(headings(title, choice ? choice.id : node));

    if (row.choices) {
        const cards = el('div', 'picks');
        cards.append(active(button(t('Speaker', 'Fala'), () => pickReply(-1), 'small', 'feather'), !choice));
        for (const [index, c] of row.choices.entries()) {
            cards.append(active(button(String(index + 1), () => pickReply(index), 'small', null, c.text[lang]), reply === index));
        }
        if (row.choices.length < 4)
            cards.append(identify(button(null, askQuestion, 'small', 'add', t('Add a question', 'Adicionar pergunta')), 'new-question'));
        form.append(cards);
    }
    if (!choice) {
        if (!row.speaker) form.append(localized(t('Heading', 'Título'), row, 'title', 50));
        if (row.variants?.length) {
            const options = [['-1', t('Default line', 'Fala padrão')], ...row.variants.map((v, i) => [String(i), v.all.join(' + ')])];
            const name = t('Shown when', 'Mostrar quando');
            form.append(label(name, select(variant, options, v => pickVariant(Number(v)), name)));
        }
        form.append(lines(row.variants?.[variant] ?? row, 'text', edit, t));
        if (row.choices) {
            const options = el('div', 'summary-list');
            for (const [i, c] of row.choices.entries()) {
                options.append(button([
                    el('span', 'digit', String(i + 1)), el('span', '', c.text[lang]), icon('next')
                ], () => pickReply(i), 'summary'));
            }
            form.append(block(t('Player replies', 'Respostas do jogador'), options));
        }
        return { bar, form };
    }

    form.append(lines(choice, 'text', edit, t, 65));
    const effects = el('div', 'mechanics');
    if (choice.all?.length) effects.append(el('p', 'hint', t('Requires ', 'Exige ') + choice.all.join(' + ')));
    if (choice.set?.length) effects.append(el('p', 'hint', t('Records ', 'Registra ') + choice.set.join(' + ')));
    const statName = t('Skill check', 'Teste de atributo'), rank = t('Rank', 'Grau');
    const skill = select(choice.stat?.name ?? '', [['', t('None', 'Nenhum')], ...Object.values(catalog.stats).map(s => [s.id, s.name[lang]])],
        name => change(() => {
            if (name) choice.stat = { name, min: choice.stat?.min ?? 3 };
            else delete choice.stat;
        }), statName);
    effects.append(inline(label(statName, skill), choice.stat &&
        label(rank, quantity(choice.stat.min, 1, 6, value => change(() => { choice.stat.min = value; }), rank))));
    if (choice.delta) {
        const coins = t('Coins ±', 'Moedas ±');
        const stepper = (id, item, min, max) => quantity(choice.delta[id] ?? 0, min, max, v => change(() => {
            if (v) choice.delta[id] = v;
            else delete choice.delta[id];
        }), item);
        effects.append(inline(label('XP', stepper('xp', 'XP', 0, 999999)),
            label(coins, stepper('coins', coins, -999999, 999999))));
        for (const [id, n] of Object.entries(choice.delta.items ?? {})) {
            const item = catalog.items[id];
            effects.append(el('p', 'hint', (n > 0 ? '+' : '') + n + ' · ' + item.name[lang]));
        }
        effects.append(el('code', 'key', choice.delta.key));
    }
    form.append(block(t('Rules', 'Regras'), effects));
    if (choice.next) {
        form.append(button(t('Insert a line before ', 'Inserir fala antes de ') + choice.next, () => extend(reply), 'wide secondary', 'add'));
    }
    if (choice.log) form.append(button(t('Edit journal entry', 'Editar anotação'), () => chooseTab('notes'), 'wide secondary', 'book'));
    return { bar, form };
}

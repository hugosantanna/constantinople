// Pure authoring operations shared by the browser, tests and contributors.
import { storyData } from './index.mjs';
import { validateStory, MAX_DRAFT_BYTES } from './validate.mjs';

export const PLAY_DRAFT = 'chronicle.story.draft.v1';
export const LOCAL_DRAFT = 'chronicle.story.editor.v1';
export const LANGUAGE = 'chronicle.story.language';
export const DEFAULT_NODE = data => Object.values(data.stages[0].targets)[0];

export function formatScript(data) {
    // Keep both languages together in the review diff, just like story.json.
    return JSON.stringify(data, null, 2)
        .replace(/\{\n +("en": .+),\n +("pt": .+)\n +\}/g, '{ $1, $2 }')
        .replace(/\[\n +("[a-z0-9_]+"(?:,\n +"[a-z0-9_]+")*)\n +\]/g,
            (_, values) => '[' + values.replaceAll(/,\n +/g, ', ') + ']') + '\n';
}

export function parseScript(text) {
    if (typeof text !== 'string' || new TextEncoder().encode(text).length > MAX_DRAFT_BYTES)
        throw new RangeError('1 MiB');
    const data = JSON.parse(text.replace(/^\uFEFF/, ''));
    const check = validateStory(data);
    if (!check.ok) throw new RangeError(check.errors[0]);
    return { data, check };
}

function remember(stack, text) {
    stack.push(text);
    let size = 0;
    for (let i = stack.length - 1; i >= 0; --i) {
        size += stack[i].length;
        if (stack.length - i > 48 || size > MAX_DRAFT_BYTES * 4) {
            stack.splice(0, i + 1);
            break;
        }
    }
}

export class Draft {
    constructor(data = storyData) {
        this.data = structuredClone(data);
        this.base = JSON.stringify(storyData);
        this.undo = [];
        this.redo = [];
        this.group = null;
    }

    get changed() { return JSON.stringify(this.data) !== this.base; }

    edit(change, group = null) {
        if (!group || group !== this.group) remember(this.undo, JSON.stringify(this.data));
        this.redo = [];
        this.group = group;
        change(this.data);
    }

    replace(data) {
        this.edit(() => { this.data = structuredClone(data); });
    }

    move(redo = false) {
        const [from, to] = redo ? [this.redo, this.undo] : [this.undo, this.redo];
        if (!from.length) return false;
        remember(to, JSON.stringify(this.data));
        this.data = JSON.parse(from.pop());
        this.group = null;
        return true;
    }
}

export function buildScenes(data, check) {
    const scenes = [];
    for (const stage of data.stages) {
        for (const [speaker, root] of Object.entries(stage.targets)) {
            const existing = scenes.find(scene => scene.root === root);
            if (existing) { existing.stages.push(stage); continue; }
            scenes.push({ chapter: stage.chapter, speaker, root, stages: [stage], vertices: [], links: [] });
        }
    }
    const roots = new Set(scenes.map(s => s.root));
    // Show each scene once even if a player can visit the market and loom
    // in either order. Chapter and shortest playable path define reading order.
    const order = Object.keys(data.chapters);
    scenes.sort((a, b) => order.indexOf(a.chapter) - order.indexOf(b.chapter) ||
        (check.paths[a.root]?.length ?? Infinity) - (check.paths[b.root]?.length ?? Infinity));
    for (const [i, scene] of scenes.entries()) {
        scene.number = String(i + 1).padStart(2, '0');
        const vertices = new Set([scene.root]);
        const connect = (from, to) => {
            if (!to || roots.has(to)) return;
            vertices.add(to);
            if (!scene.links.some(link => link.from === from && link.to === to)) scene.links.push({ from, to });
        };
        for (const from of vertices) {
            if (from === '@') {
                for (const to of Object.values(data.duel.outcomes)) connect(from, to);
            } else {
                for (const c of data.nodes[from]?.choices ?? []) {
                    if (c.next) connect(from, c.next);
                    if (c.ending) connect(from, '#' + c.ending);
                    if (c.duel) connect(from, '@');
                }
            }
        }
        scene.vertices = [...vertices];
    }
    return scenes;
}

// Rank the compact diagram by dependencies. Back buttons are kept in the
// dialogue inspector and never stretched into a loop through the map.
export function rankScene(scene) {
    const rank = new Map(), pending = new Set(scene.vertices);
    while (pending.size) {
        const before = pending.size;
        for (const id of pending) {
            const sources = scene.links.filter(l => l.to === id).map(l => l.from);
            if (sources.some(s => pending.has(s))) continue;
            rank.set(id, Math.max(0, ...sources.map(s => rank.get(s) + 1)));
            pending.delete(id);
        }
        if (pending.size === before) {
            // A writer may be fixing a loop. Keep its nodes selectable.
            for (const id of pending) rank.set(id, Math.max(...rank.values(), -1) + 1);
            break;
        }
    }
    const columns = [];
    for (const [id, n] of rank) (columns[n] ??= []).push(id);
    const rows = Math.max(...columns.map(c => c.length));
    const points = new Map();
    for (const [x, ids] of columns.entries()) {
        for (const [i, id] of ids.entries()) {
            points.set(id, { x, y: i + (rows - ids.length) / 2 });
        }
    }
    return { columns: columns.length, rows, points };
}

export function search(data, input) {
    const key = s => s.normalize('NFD').replace(/\p{M}/gu, '').toLowerCase();
    const q = key(input.trim());
    if (!q) return [];
    const hits = [];
    const match = (id, row, speaker, extra) => {
        const record = (line, fields) => {
            if (key(line.en).includes(q) || key(line.pt).includes(q))
                hits.push({ id, speaker, line, ...fields });
        };
        if (key([id, speaker?.name.en, speaker?.name.pt, extra].join(' ')).includes(q))
            hits.push({ id, speaker, line: row.text });
        else record(row.text, {});
        row.variants?.forEach((v, variant) => record(v.text, { variant }));
        row.choices?.forEach((c, choice) => record(c.text, { choice }));
    };
    for (const [id, row] of Object.entries(data.nodes))
        match(id, row, data.speakers[row.speaker], [row.heading?.en, row.heading?.pt].join(' '));
    for (const [id, row] of Object.entries(data.endings))
        match('#' + id, row, null, [row.title.en, row.title.pt].join(' '));
    return hits;
}

function nextId(data, node) {
    const stem = node.slice(0, 40);
    for (let i = 1; ; i++) {
        const id = stem + '_' + i;
        if (!Object.hasOwn(data.nodes, id) && !data.nodes[node].choices.some(c => c.id === id)) return id;
    }
}

// A reversible aside never charges twice, advances the main branch or
// changes the player's flags. Works even after interviewing a second actor.
export function ask(data, node, prompt, answer) {
    const source = data.nodes[node];
    if (!source || source.choices.length >= 4) throw new RangeError('No free response slot.');
    const id = nextId(data, node);
    source.choices.push({ id, text: prompt, next: id });
    data.nodes[id] = {
        speaker: source.speaker, text: answer,
        choices: [{ id: 'back', text: { en: 'Back to my question.', pt: 'Voltando à minha pergunta.' }, back: node }]
    };
    return id;
}

// Insert a line on an existing direct edge. The original response keeps
// its skill test, costs and side effects, the new beat only continues.
export function insert(data, node, index, line, reply) {
    const row = data.nodes[node];
    const choice = row?.choices[index];
    if (!choice?.next) throw new RangeError('Requires a direct continuation.');
    const id = nextId(data, node);
    data.nodes[id] = {
        speaker: row.speaker, text: line,
        choices: [{ id: 'continue', text: reply, next: choice.next }]
    };
    choice.next = id;
    return id;
}

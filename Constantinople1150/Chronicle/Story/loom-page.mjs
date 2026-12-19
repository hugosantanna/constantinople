import { mountLoom } from './loom.mjs';
import { loomName, loomTitles } from './loom-story.mjs';
import { PATTERNS, sampleDraft } from '../Engine/loom.mjs';

const query = new URLSearchParams(location.search);
const key = 'chronicle.loom.v1';
let prior;
try {
    const text = localStorage.getItem(key);
    if (text && text.length < 6000) {
        const parsed = JSON.parse(text);
        if (parsed?.v === 1 && Object.hasOwn(loomTitles, parsed.ending)) prior = parsed;
    }
} catch { /* Storage is optional in private or offline windows. */ }

const letter = query.get('ending'), pattern = query.get('pattern');
const ending = Object.hasOwn(loomTitles, letter) ? letter : prior?.ending || 'third';
const lang = ['en', 'pt'].includes(query.get('lang')) ? query.get('lang') : prior?.lang;
const mode = ['repair', 'design'].includes(query.get('mode')) ? query.get('mode') :
    PATTERNS.includes(pattern) ? 'design' : letter ? 'repair' : prior?.mode;
function heading(s) {
    document.documentElement.lang = s.lang === 'pt' ? 'pt-BR' : 'en';
    document.title = loomName[s.lang] + ' · 1150';
}
const desk = mountLoom(document.querySelector('main'), {
    rehearse: true, drape: true, lang, ending, mode,
    repair: prior?.ending === ending ? prior.repair : null,
    draft: PATTERNS.includes(pattern) ? sampleDraft(pattern) : prior?.draft,
    onLeave(s) { location.assign('/workshop.html?lang=' + s.lang); },
    onSave(s) {
        heading(s);
        try { localStorage.setItem(key, JSON.stringify(s)); } catch { /* Downloads still work. */ }
        const url = new URLSearchParams({ lang: s.lang, ending: s.ending, mode: s.mode });
        try { history.replaceState(null, '', '?' + url); } catch { /* A static preview can still run. */ }
    }
});
heading(desk.state());

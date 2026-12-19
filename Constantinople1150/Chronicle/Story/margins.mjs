import { objects, pairs, references } from './margin-data.mjs';
import { MarginBook } from './margin-book.mjs';
import { study } from './margin-art.mjs';
import { button, el, icon, identify, link, set } from './dom.mjs';

const pairCount = book => pairs.filter(p => p.members.every(id => book.knows(id))).length;
const grades = {
    A: ['Written evidence', 'Registro escrito'],
    B: ['Corroborated account', 'Relato com várias fontes'],
    C: ['Earlier example', 'Exemplo anterior']
};

class Margins {
    constructor(options) {
        this.options = options;
        this.preview = !!options.preview;
        // A running campaign owns the same survey used by its route planner.
        // The desk keeps a separate, disposable copy.
        this.book = options.book ?? new MarginBook(options);
        this.host = el('div');
        this.host.setAttribute('data-chronicle-margins', '');
        this.root = this.host.attachShadow({ mode: 'open' });
        this.dialog = el('dialog', 'city-notes');
        this.dialog.setAttribute('aria-labelledby', 'note-title');
        const sheet = el('link');
        sheet.rel = 'stylesheet';
        sheet.href = new URL('./margins.css', import.meta.url).href;
        this.root.append(sheet, this.dialog);
        document.body.append(this.host);
        this.dialog.addEventListener('cancel', event => { event.preventDefault(); this.close(); });
        this.dialog.addEventListener('close', () => { if (!this.active) this.release(); });
        this.dialog.addEventListener('click', event => {
            if (event.target !== this.dialog) return;
            const r = this.dialog.getBoundingClientRect();
            if (event.clientX < r.x || event.clientY < r.y || event.clientX > r.right || event.clientY > r.bottom)
                this.close();
        });
        this.dialog.addEventListener('keydown', event => {
            // The host may also bind Escape, numbers and the map shortcut.
            event.stopPropagation();
            if (event.altKey || event.ctrlKey || event.metaKey || event.isComposing || event.repeat) return;
            if (event.key === 'Escape') {
                event.preventDefault();
                this.close();
            } else if (/^[123]$/.test(event.key)) {
                const answer = this.dialog.querySelector('[data-answer="' + event.key + '"]');
                if (answer) {
                    event.preventDefault();
                    answer.focus();
                    answer.click();
                }
            }
        });
    }

    get active() { return this.dialog.open; }
    get markers() { return this.book.markers; }
    get found() { return this.book.found; }
    get total() { return objects.length; }
    get complete() { return this.book.complete; }
    get lang() { return this.options.getLanguage?.() === 'pt' ? 'pt' : 'en'; }
    get story() { return this.options.getStory?.(); }
    t(en, pt) { return this.lang === 'pt' ? pt : en; }
    local(line) { return line[this.lang]; }
    nearest(player) { return this.book.nearest(player); }
    serialize() { return this.book.serialize(); }
    restore(save) {
        if (!this.book.restore(save)) return false;
        if (this.active) this.openJournal();
        return true;
    }
    release() {
        if (!this.session) return;
        this.session = false;
        this.options.onFocus?.(false);
        if (this.previous?.isConnected && document.activeElement === document.body)
            this.previous.focus({ preventScroll: true });
        this.previous = null;
    }
    close() {
        if (!this.active) return false;
        this.dialog.close();
        this.release();
        return true;
    }
    dispose() {
        this.close();
        this.host.remove();
    }

    render(title, content, footer, journal = false) {
        if (!this.host.isConnected) return false;
        const heading = identify(el('h2', '', title), 'note-title');
        heading.tabIndex = -1;
        const closeText = this.t('Close', 'Fechar');
        const close = button([el('kbd', '', 'Esc'), icon('close')], () => this.close(), 'close', null, closeText);
        close.setAttribute('aria-keyshortcuts', 'Escape');
        const book = this.t('The city’s margins', 'À margem da cidade');
        const stripe = el('div', 'stripe', icon('book'), journal ? this.t('City notes', 'Notas da cidade') : book);
        if (this.preview) stripe.append(el('span', 'preview', this.t('Desk copy', 'Ensaio')));
        const count = el('span', 'progress', this.found + ' / ' + objects.length);
        const head = el('header', '', stripe, count, close);
        const main = el('div', journal ? 'book' : 'page');
        if (journal) main.append(heading);
        else content.querySelector('.text').prepend(heading);
        main.append(content);
        set(this.dialog, head, main, footer);
        this.dialog.lang = this.lang === 'pt' ? 'pt-BR' : 'en';
        if (!this.active) {
            this.previous = document.activeElement;
            this.session = true;
            this.dialog.showModal();
            this.options.onFocus?.(true);
        }
        heading.focus({ preventScroll: true });
        main.scrollTop = 0;
        return true;
    }

    // A journal clue may lead to the map, never directly to a new find.
    // The desk opens all studies with a separate, disposable notebook.
    mapButton(item) {
        const target = this.markers.find(m => m.id === item.id);
        if (!target || typeof this.options.onMap !== 'function') return null;
        const go = button(this.t('Show on map', 'Ver no mapa'), () => {
            this.close();
            this.options.onMap(target);
        }, 'gold', 'pin');
        go.dataset.map = target.id;
        return go;
    }

    openJournal() {
        const entry = el('div', 'spread');
        entry.append(el('p', 'lead', this.preview
            ? this.t('Choose any drawing. Solve a pair to read a note shaped by your current scene. Sources appear after each answer.',
                'Escolha um desenho. Complete uma dupla para ler uma nota que muda conforme a cena atual. As fontes aparecem após o acerto.')
            : this.t('Look for these details on your walk. Press R nearby to examine one. Two discoveries complete a thought.',
                'Procure estes detalhes no passeio. Ao se aproximar, pressione R para examinar. Duas descobertas completam uma ideia.')));
        for (const pair of pairs) {
            const group = el('section', 'pair', el('h3', '', this.local(pair.title)));
            const cards = el('div', 'cards');
            for (const id of pair.members) {
                const item = this.book.item(id);
                const read = this.book.knows(id);
                const card = button([
                    el('span', 'stamp', study(item, this.lang, true)),
                    el('span', 'caption', el('strong', '', this.local(item.name)), el('small', '', this.local(item.place))),
                    icon(read ? 'check' : 'next')
                ], () => this.open(id, true), 'note-card' + (read ? ' read' : ''));
                card.setAttribute('aria-label', this.local(item.name) + ' · ' +
                    (read ? this.t('Read again', 'Reler') : this.preview ? this.t('Try study', 'Testar estudo') :
                        this.t('Find this detail', 'Procurar este detalhe')));
                card.dataset.note = id;
                cards.append(card);
            }
            group.append(cards);
            const linked = this.book.connection(pair.members[0], this.story);
            if (linked) group.append(el('p', 'reflection', this.local(linked.text)));
            entry.append(group);
        }
        const coda = this.book.coda(this.story);
        if (coda) entry.append(el('p', 'complete', icon('diamond'), this.local(coda)));
        const progress = pairCount(this.book) + ' / ' + pairs.length + this.t(' pairs', ' duplas');
        const footer = el('footer', '', el('span', 'place', icon('graph'), progress));
        if (this.preview && this.found)
            footer.append(button(this.t('Clear study marks', 'Limpar estudos'), () => this.restore(null), 'plain', 'refresh'));
        footer.append(button(this.t('Done', 'Pronto'), () => this.close(), 'gold', 'check'));
        return this.render(this.t('The city’s margins', 'À margem da cidade'), entry, footer, true);
    }

    open(id, fromJournal = false) {
        const item = this.book.item(id);
        if (!this.host.isConnected || !item) return false;
        const read = this.book.knows(id);
        const clue = fromJournal && !this.preview && !read;
        const left = el('figure', 'print', study(item, this.lang),
            el('figcaption', '', icon('pin'), this.local(item.place)));
        const right = el('div', 'text');
        const back = button(this.t('All notes', 'Ver anotações'), () => this.openJournal(), 'plain', 'book');
        const footer = el('footer', '', back);
        if (clue) {
            right.append(el('p', 'question', this.local(item.clue)));
            const locate = this.mapButton(item);
            right.append(el('p', 'hint', locate
                ? this.t('Walk to this spot and press R to examine the detail.', 'Vá até este ponto e pressione R para examinar o detalhe.')
                : this.t('This point is unavailable in this build.', 'Este ponto está indisponível nesta versão.')));
            if (locate) footer.append(locate);
        } else if (read) {
            this.reading(item, right, footer);
        } else {
            this.challenge(item, right);
            footer.append(el('span', 'hint', this.t('Try again as often as you like.', 'Tente quantas vezes quiser.')));
        }
        return this.render(this.local(item.title), el('div', 'sides', left, right), footer);
    }

    challenge(item, body) {
        const choices = el('div', 'answers');
        const status = el('p', 'feedback');
        status.setAttribute('role', 'status');
        const caption = el('details', 'description', el('summary', '',
            this.t('Describe the drawing', 'Descrever o desenho')), el('p', 'hint', this.local(item.description)));
        for (const [index, option] of item.options.entries()) {
            const digit = String(index + 1);
            const target = button([el('kbd', '', digit), el('span', '', this.local(option))], () => {
                if (!this.active || !target.isConnected) return;
                if (!this.book.answer(item.id, index)) {
                    target.classList.add('retry');
                    status.textContent = this.local(item.hint);
                    status.scrollIntoView({ block: 'nearest' });
                    return;
                }
                this.open(item.id);
                this.options.onSave?.(this.serialize());
            }, 'answer');
            target.dataset.answer = digit;
            target.setAttribute('aria-keyshortcuts', digit);
            choices.append(target);
        }
        body.append(el('p', 'question', this.local(item.prompt)), choices, status, caption);
    }

    reading(item, body, footer) {
        body.append(el('p', 'finding', this.local(item.finding)));
        const pair = this.book.connection(item.id, this.story);
        if (pair) body.append(el('section', 'joined',
            el('h3', '', icon('graph'), this.local(pair.title)), el('p', '', this.local(pair.text))));
        // Reveal the closing line on the sixth page as well as in the
        // journal. Reopening after the quest can change the lead to the quay.
        const coda = this.book.coda(this.story);
        if (coda && this.serialize().found.at(-1) === item.id)
            body.append(el('p', 'complete', icon('diamond'), this.local(coda)));
        body.append(el('p', 'evidence', this.local(item.fact)), el('p', 'limit', this.local(item.limit)));
        const citations = el('details', 'references', el('summary', '', this.t('Sources', 'Fontes')));
        citations.append(el('p', 'scope', item.evidence + ' · ' + this.t(...grades[item.evidence])));
        for (const key of item.sources) {
            const ref = references[key];
            const label = this.local(ref.title);
            if (this.preview) {
                // The research catalogue is bundled here. A story import
                // cannot supply a destination, markup or external resource.
                const citation = link(ref.link, label + ' ↗', 'reference');
                citation.target = '_blank';
                citation.rel = 'noopener noreferrer';
                citations.append(citation);
            } else citations.append(el('p', 'reference', label));
        }
        citations.append(el('p', 'scope', this.t(
            'D · Drawing and dialogue composed for this story.', 'D · Desenho e diálogo criados para esta história.')));
        citations.open = this.preview;
        body.append(citations);
        const other = this.book.item(this.book.partner(item.id));
        const read = this.book.knows(other.id);
        const label = read ? this.local(other.name) : this.t('Find the ', 'Procurar ') + this.local(other.name).toLocaleLowerCase(this.lang);
        const more = button(label, () => this.open(other.id, true), 'gold', read ? 'book' : 'search');
        more.dataset.partner = other.id;
        footer.append(more);
    }
}

export function mountMargins(options = {}) {
    return new Margins(options);
}

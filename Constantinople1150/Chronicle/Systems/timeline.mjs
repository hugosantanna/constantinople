const el = id => document.getElementById(id);
const contact = e => ['hit', 'parry', 'block', 'miss'].includes(e.type);
const resultName = e => e.counter ? 'counter' : e.guardBreak ? 'broken' : e.reason === 'evaded' ? 'evaded' : e.type;
const color = actor => 'var(--' + actor + ')';

function svg(tag, attrs, label) {
    const node = document.createElementNS('http://www.w3.org/2000/svg', tag);
    for (const [key, value] of Object.entries(attrs)) node.setAttribute(key, value);
    if (label !== undefined) node.textContent = label;
    return node;
}

// Stop a timing bar on the actual interruption. A wind-up cut short by
// another hit must never display a phantom contact or recovery.
function segments(row) {
    const strikes = [], current = {};
    for (const e of row.events) {
        if (e.type === 'attack') {
            const strike = { actor: e.actor, start: e.time, impact: null, end: Math.min(row.duration, e.time + e.duration) };
            current[e.actor] = strike;
            strikes.push(strike);
        } else if (contact(e)) {
            if (current[e.actor]) current[e.actor].impact = e.time;
            const stopped = e.type === 'parry' ? e.actor : e.reaction ? e.target : null;
            if (stopped && current[stopped]) {
                current[stopped].end = Math.min(current[stopped].end, e.time);
                current[stopped] = null;
            }
        }
    }
    return strikes;
}

function chart(row, number) {
    const root = el('trace');
    const w = Math.max(180, root.clientWidth), h = root.clientHeight;
    const top = 7, bottom = h - 53;
    const x = time => 6 + (w - 12) * time / row.duration;
    const y = ratio => bottom - (bottom - top) * ratio;
    root.replaceChildren();
    root.setAttribute('viewBox', [0, 0, w, h].join(' '));
    for (let i = 0; i <= 4; i++) {
        const py = y(i / 4);
        root.append(svg('line', { x1: 6, y1: py, x2: w - 6, y2: py, class: 'grid' }));
    }
    const divisions = w < 400 ? 4 : 6;
    for (let i = 0; i <= divisions; i++) {
        const time = row.duration * i / divisions, px = x(time);
        root.append(svg('line', { x1: px, y1: top, x2: px, y2: h - 23, class: 'grid' }));
        root.append(svg('text', {
            x: px, y: h - 3, class: 'axis',
            'text-anchor': i === 0 ? 'start' : i === divisions ? 'end' : 'middle',
        }, number(time, i === 0 ? 0 : 1) + ' s'));
    }
    const lines = [
        ['player', 1, row.maxHp], ['enemy', 2, row.enemyMax], ['energy', 3, row.maxStamina],
    ];
    for (const [actor, channel, max] of lines) {
        const path = row.samples.map((frame, i) => {
            const px = x(frame[0]).toFixed(1), py = y(frame[channel] / max).toFixed(1);
            return i === 0 ? 'M' + px + ',' + py : 'H' + px + 'V' + py;
        }).join('');
        root.append(svg('path', {
            d: path, fill: 'none', stroke: color(actor), 'stroke-linejoin': 'round',
            'stroke-width': actor === 'energy' ? 1.8 : 2.3,
            'stroke-dasharray': actor === 'energy' ? '5 3' : 'none',
        }));
    }
    for (const { actor, start, impact, end } of segments(row)) {
        const py = bottom + (actor === 'player' ? 12 : 25);
        root.append(svg('rect', {
            x: x(start), y: py - 3, width: x(end) - x(start), height: 6,
            fill: color(actor), opacity: .23,
        }));
        root.append(svg('rect', {
            x: x(start), y: py - 3, width: x(impact ?? end) - x(start), height: 6,
            fill: color(actor), opacity: .69,
        }));
        if (impact !== null) {
            root.append(svg('path', { d: 'M' + x(impact) + ',' + (py - 4) + 'l4,4 -4,4 -4,-4Z', fill: color(actor) }));
        }
    }
    const head = svg('g', {});
    head.append(svg('line', { y1: 0, y2: h - 21, class: 'cursor' }));
    for (const [actor] of lines) head.append(svg('circle', { r: 3, fill: color(actor), stroke: 'var(--shade)' }));
    root.append(head);
    return (time, sample) => {
        head.setAttribute('transform', 'translate(' + x(time) + ' 0)');
        for (const [, channel, max] of lines) {
            head.children[channel].setAttribute('cy', y(sample[channel] / max));
        }
    };
}

export function timeline() {
    const graph = el('trace'), range = el('seek'), log = el('log'), button = el('toggle');
    let row, names, labels, number, contacts, head, time, lastIndex;
    let playing = false, animation = 0, lastFrame = 0;
    const stamp = t => number(t, 2) + ' s';
    function seek(t, scroll = true) {
        time = Math.max(0, Math.min(t, row.duration));
        let low = 0, high = row.samples.length;
        while (low + 1 < high) {
            const test = Math.floor((low + high) / 2);
            if (row.samples[test][0] <= time) low = test;
            else high = test;
        }
        const sample = row.samples[low];
        head(time, sample);
        range.value = time;
        range.style.setProperty('--fill', 100 * time / row.duration + '%');
        el('hero-hp').textContent = sample[1];
        el('enemy-hp').textContent = sample[2];
        el('hero-energy').textContent = number(sample[3], 0);
        el('current').textContent = stamp(time);
        el('distance').textContent = number(sample[4], 2) + ' m';
        const index = contacts.findLastIndex(e => e.time <= time + .00001);
        if (index !== lastIndex) {
            if (lastIndex >= 0) log.rows[lastIndex].classList.remove('active');
            lastIndex = index;
            const e = contacts[index];
            if (!e) {
                el('caption').textContent = labels('approach');
                if (scroll) log.closest('.scroll').scrollTop = 0;
                return;
            }
            el('caption').textContent = [stamp(e.time), names[e.actor], labels(e.action), labels(resultName(e))].join(' · ');
            const tr = log.rows[index];
            tr.classList.add('active');
            if (scroll) {
                const frame = log.closest('.scroll'), clip = frame.getBoundingClientRect();
                const pos = tr.getBoundingClientRect();
                if (pos.bottom > clip.bottom) frame.scrollTop += pos.bottom - clip.bottom;
                else if (pos.top < clip.top + 34) frame.scrollTop += pos.top - clip.top - 34;
            }
        }
    }
    function tick(now) {
        if (!playing) return;
        if (lastFrame) seek(time + (now - lastFrame) / 1000 * Number(el('speed').value));
        lastFrame = now;
        if (time >= row.duration) toggle(false);
        else animation = requestAnimationFrame(tick);
    }
    function toggle(run) {
        playing = run;
        cancelAnimationFrame(animation);
        lastFrame = 0;
        button.querySelector('use').setAttribute('href', run ? '#pause' : '#play');
        if (labels) button.title = labels(run ? 'pause' : 'play');
        button.setAttribute('aria-label', button.title);
        if (run && row) {
            if (time >= row.duration) seek(0);
            animation = requestAnimationFrame(tick);
        }
    }
    function jump(t) {
        toggle(false);
        if (row) seek(t);
    }
    function show(result, actors, copy, format) {
        row = result;
        names = actors;
        labels = copy;
        number = format;
        toggle(false);
        lastIndex = -2;
        contacts = row.events.filter(contact);
        el('hero-title').textContent = names.player;
        el('enemy-title').textContent = names.enemy;
        el('end').textContent = stamp(row.duration);
        el('contacts').textContent = row.landed + ' / ' + row.attacks + ' ' + labels('blows');
        range.max = row.duration;
        log.replaceChildren();
        for (const e of contacts) {
            const tr = log.insertRow();
            const link = document.createElement('button');
            link.textContent = stamp(e.time);
            tr.insertCell().append(link);
            const actor = tr.insertCell();
            actor.className = e.actor;
            actor.textContent = names[e.actor];
            tr.insertCell().textContent = labels(e.action);
            tr.insertCell().textContent = labels(resultName(e));
            tr.insertCell().textContent = e.damage ? '−' + e.damage : '—';
            tr.onclick = () => jump(e.time);
        }
        log.closest('.scroll').scrollTop = 0;
        head = chart(row, number);
        seek(0);
    }
    button.onclick = () => { if (row) toggle(!playing); };
    el('previous').onclick = () => {
        if (row) jump(contacts.findLast(e => e.time < time - .005)?.time ?? 0);
    };
    el('next').onclick = () => {
        if (row) jump(contacts.find(e => e.time > time + .005)?.time ?? row.duration);
    };
    range.oninput = () => jump(Number(range.value));
    graph.onpointerdown = event => {
        graph.setPointerCapture(event.pointerId);
        graph.onpointermove(event);
    };
    graph.onpointermove = event => {
        if (!row || !graph.hasPointerCapture(event.pointerId)) return;
        const rect = graph.getBoundingClientRect();
        jump(row.duration * (event.clientX - rect.left - 6) / (rect.width - 12));
    };
    document.addEventListener('visibilitychange', () => { if (document.hidden) toggle(false); });
    new ResizeObserver(() => {
        if (row) {
            head = chart(row, number);
            seek(time, false);
        }
    }).observe(graph);
    return { show, pause: () => toggle(false) };
}

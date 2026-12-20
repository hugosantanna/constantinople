import { active, button, el, set } from './dom.mjs';
import { waterCue, waterBeat, drops } from './water-motion.mjs';
import { WaterSound } from './water-sound.mjs';

const keys = ['arch', 'tap', 'look', 'left', 'right', 'pour'];
const trials = Object.fromEntries(keys.map(id => [id, ['left', 'right'].includes(id) ?
    waterCue('lift', id) : waterCue(id)]));
const get = id => document.getElementById(id);
const opacity = (id, n) => get(id).setAttribute('opacity', String(n));
const transform = (id, value) => get(id).setAttribute('transform', value);

export function drawPlate(cue, seconds, overturned) {
    const beat = waterBeat(cue, seconds);
    const tilt = -beat.tilt * 180 / Math.PI, y = 160 - 20 * beat.lift;
    transform('vessel', 'translate(265 ' + y + ') rotate(' + tilt + ')');
    // Counter-rotate the fluid around the same origin inside the turning body.
    transform('level', 'rotate(' + (-tilt) + ') translate(0 ' + (-53 + (1 - beat.fill) * 130) + ')');
    const angle = -beat.tilt, co = Math.cos(angle), si = Math.sin(angle);
    const point = (a, b) => [265 + co * a - si * b, y + si * a + co * b];
    const left = point(-86, -93), right = point(86, -93);
    get('sling').setAttribute('d', 'M' + left + 'Q201 10 239 -6M' + right + 'Q328 10 291 -6');
    for (const [id, pulse] of [['ring-left', beat.tapLeft], ['ring-right', beat.tapRight]]) {
        get(id).setAttribute('r', String(10 + (1 - pulse) * 36));
        opacity(id, pulse);
    }
    const wet = cue?.kind === 'lift' && cue.hand === 'left';
    opacity('crack', Math.max(beat.light, wet ? beat.lift * Math.min(1, Math.max(0, (seconds - .93) * 10)) : 0));
    opacity('puddle', wet ? Math.min(.82, Math.max(0, 1.7 * (seconds - drops[0]))) : 0);
    // Each marker denotes the impact in the pan. Lead it by the fall.
    for (const [i, node] of Array.from(get('drops').children).entries()) {
        const fraction = 1 + (seconds - drops[i]) / .22;
        node.setAttribute('opacity', wet && fraction >= 0 && fraction <= 1 ? '1' : '0');
        if (fraction >= 0 && fraction <= 1) {
            const [x, top] = point(73, -26);
            node.setAttribute('transform', 'translate(' + (x + fraction * 14) + ' ' +
                (top + (275 - top) * fraction * fraction) + ')');
        }
    }
    opacity('standing-cup', Number(!overturned));
    opacity('foot', Number(overturned));
    opacity('stream', beat.stream);
    get('cup-level').setAttribute('y', String(1 - beat.cup * 40));
    return beat;
}

export function mountPlate(lang, t) {
    const names = t(['Arch', 'Tap', 'Light', 'Lift left', 'Lift right', 'Pour'],
        ['Arco', 'Toque', 'Luz', 'Esquerda', 'Direita', 'Encher']);
    const ids = new Map();
    const sound = { volume: 0 };
    const audio = new WaterSound(sound);
    let cue = trials.arch, time = 0, frame = 0, overturned = false;
    const reduced = matchMedia('(prefers-reduced-motion: reduce)');
    const caption = el('p'), slider = el('input'), counter = el('output');
    caption.id = 'caption';
    Object.assign(slider, { type: 'range', id: 'clock', min: 0, max: cue.duration, step: .01, value: 0 });
    slider.setAttribute('aria-label', t('Time in seconds', 'Tempo em segundos'));
    get('plate-title').textContent = t('A cutaway of a suspended water jar and cup',
        'Corte de uma talha suspensa e uma caneca');
    get('side-left').textContent = t('LEFT', 'ESQUERDA');
    get('side-right').textContent = t('RIGHT', 'DIREITA');

    function show(at) {
        time = Math.max(0, Math.min(at, cue.duration));
        const beat = drawPlate(cue, time, overturned);
        const final = time === cue.duration;
        const words = (final ? waterBeat(cue, time - .001).caption : beat.caption)?.[lang];
        const text = overturned ? t('An engraved blue fish underneath the cup', 'Um peixe azul gravado no fundo da caneca') :
            words || t('Scrub the study or play a cue. The story waits.', 'Mova o controle ou reproduza um som. A história espera.');
        if (caption.textContent !== text) {
            caption.textContent = text;
            get('plate-info').textContent = text;
        }
        slider.value = time;
        counter.value = time.toFixed(2).replace('.', lang === 'pt' ? ',' : '.') + ' s';
        slider.setAttribute('aria-valuetext', counter.value + ' · ' + text);
    }

    const turn = button(t('Turn cup over', 'Virar a caneca'), () => {
        stop();
        overturned = !overturned;
        active(turn, overturned);
        show(time);
    });
    turn.id = 'turn-cup';
    const listen = button('', async () => {
        const previous = !!sound.volume;
        stop();
        listen.disabled = true;
        try {
            if (!previous && !sound.ctx) {
                const ctx = sound.ctx = new AudioContext();
                const master = sound.master = ctx.createGain();
                master.gain.value = .34;
                master.connect(ctx.destination);
            }
            if (!previous && sound.ctx.state === 'suspended') await sound.ctx.resume();
            sound.volume = previous ? 0 : .34;
            displaySound();
            if (!previous) selectCue(cue, true);
        } catch {
            sound.volume = 0;
            listen.textContent = t('Sound unavailable', 'Som indisponível');
        } finally {
            listen.disabled = false;
        }
    });
    listen.id = 'listen';
    function displaySound() {
        active(listen, !!sound.volume);
        listen.textContent = sound.volume ? t('Sound on', 'Som ligado') : t('Sound off', 'Som desligado');
    }
    displaySound();
    const play = button(t('Replay', 'Repetir'), () => frame ? stop() : selectCue(cue, true), 'primary');
    play.id = 'replay';
    function stop() {
        cancelAnimationFrame(frame);
        frame = 0;
        audio.silence();
        play.textContent = t('Replay', 'Repetir');
    }

    function selectCue(input, run = false) {
        stop();
        const id = input?.hand || input?.kind;
        if (!Object.hasOwn(trials, id)) return;
        cue = trials[id];
        slider.max = cue.duration;
        for (const [key, control] of ids) active(control, key === id);
        overturned = false;
        active(turn, false);
        const poses = { arch: 0, tap: 1.25, look: 1.25, lift: 1.69, pour: 1.99 };
        show(run ? 0 : poses[cue.kind]);
        if (!run) return;
        const begin = performance.now();
        if (sound.volume) audio.play(cue);
        play.textContent = t('Pause', 'Pausar');
        const loop = now => {
            const elapsed = (now - begin) * .001;
            if (reduced.matches && elapsed < cue.duration) {
                // Switch between held poses with captions. Scrubbing is precise.
                const marks = { arch: [0, .8, 1.51], tap: [0, .35, 1.21], look: [0, 1.25],
                    lift: [0, .58, 1.31], pour: [0, .82, 1.97] };
                const pose = marks[cue.kind].findLast(t => t <= elapsed);
                if (pose != null && pose !== time) show(pose);
            } else show(elapsed);
            if (elapsed < cue.duration) frame = requestAnimationFrame(loop);
            else stop();
        };
        frame = requestAnimationFrame(loop);
    }

    keys.forEach((id, index) => {
        const item = button(names[index], () => selectCue(trials[id], true));
        item.dataset.cue = id;
        ids.set(id, item);
    });
    slider.addEventListener('input', () => {
        stop();
        overturned = false;
        active(turn, false);
        show(Number(slider.value));
    });
    document.addEventListener('visibilitychange', () => { if (document.hidden) stop(); });
    window.addEventListener('pagehide', stop);
    set(get('figure-head'), el('span', 'label', t('Vessel study', 'Estudo da talha')),
        el('div', 'buttons', turn, listen));
    set(get('timing'), caption, el('div', 'scale', play, slider, counter), el('div', 'buttons', ...ids.values()));
    selectCue(cue);
    return { stop, selectCue };
}

import { illuminate, loomGeometry, tint } from '../Engine/loom-texture.mjs';

function spin() {
    return new Worker(new URL('./loom-worker.mjs', import.meta.url), { type: 'module' });
}

// Fetch the newest geometry when the worker becomes free. Rapid tinkering
// never creates a queue of obsolete frames. Colour, scale and lamp changes
// reuse the current geometry. No work is scheduled while the picture rests.
export function loomPainter() {
    const cache = new Map();
    let worker, busy = null, wanted = null, closed = false;
    function complete(maps) {
        if (closed) return;
        cache.set(busy.key, maps);
        if (cache.size > 3) cache.delete(cache.keys().next().value);
        busy = null;
        next();
    }
    function fallback() {
        if (closed) return;
        worker?.terminate();
        worker = null;
        if (busy) complete(loomGeometry(busy.draft, 288));
    }
    function next() {
        if (!wanted || closed) return;
        if (cache.has(wanted.key)) {
            const { key, draft, done } = wanted;
            wanted = null;
            const g = cache.get(key);
            done({ ...g, base: tint(g, draft.palette) });
        } else if (!busy) {
            busy = wanted;
            if (worker) worker.postMessage({ draft: busy.draft, size: 480 });
            else queueMicrotask(fallback);
        }
    }
    try {
        worker = spin();
        worker.onmessage = ({ data }) => data.error ? fallback() : complete(data.result);
        worker.onerror = fallback;
    } catch { worker = null; }
    return {
        render(draft, done) {
            const { palette, pitch, ...shape } = draft;
            wanted = { draft, done, key: JSON.stringify(shape) };
            next();
        },
        close() {
            closed = true;
            worker?.terminate();
            wanted = busy = null;
            cache.clear();
        }
    };
}

export function packWorker(draft, size, report, done, error, positions) {
    let worker, closed = false;
    const stop = () => { closed = true; worker?.terminate(); };
    function failed() {
        if (closed) return;
        stop();
        error();
    }
    try {
        worker = spin();
        worker.onerror = failed;
        worker.onmessage = ({ data }) => {
            if (closed) return;
            if (data.error) failed();
            else if (data.result) { stop(); done(data.result); }
            else report(data.n, data.total);
        };
        if (positions) worker.postMessage({ kind: 'pose', draft, size, positions }, [positions.buffer]);
        else worker.postMessage({ kind: 'export', draft, size });
    } catch { queueMicrotask(failed); }
    return stop;
}

export function paintCut(canvas, maps, view = 'lamp', angle = 134) {
    const { size } = maps;
    const pixels = view === 'lamp' ? illuminate(maps, angle) : maps[view];
    const mono = pixels.length === size * size;
    canvas.width = canvas.height = size;
    const c = canvas.getContext('2d'), image = c.createImageData(size, size);
    for (let i = 0, j = 0; j < image.data.length; j += 4) {
        image.data[j] = pixels[i];
        image.data[j + 1] = pixels[i + (mono ? 0 : 1)];
        image.data[j + 2] = pixels[i + (mono ? 0 : 2)];
        image.data[j + 3] = 255;
        i += mono ? 1 : 3;
    }
    c.putImageData(image, 0, 0);
}

export function download(name, data, type) {
    const url = URL.createObjectURL(new Blob([data], { type }));
    const a = document.createElement('a');
    a.href = url;
    a.download = name;
    document.body.append(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 30000);
}

export function tagged(item, name) {
    item.dataset.loom = name;
    return item;
}

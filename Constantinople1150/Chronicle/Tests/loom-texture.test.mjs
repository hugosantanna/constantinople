import test from 'node:test';
import assert from 'node:assert/strict';
import { DYES, PATTERNS, THREADS, editThread, raised, readDraft, sampleDraft } from '../Engine/loom.mjs';
import { illuminate, tint, weave } from '../Engine/loom-texture.mjs';
import { materialPack, pixelsPNG } from '../Engine/loom-export.mjs';

test('The visible strand at every crossing follows the draft, bottom pick first', () => {
    const size = THREADS * 5;
    for (const id of PATTERNS) {
        const d = sampleDraft(id), g = weave(d, size);
        for (let y = 0; y < THREADS; y++) for (let x = 0; x < THREADS; x++) {
            const end = raised(d, x, y);
            const dye = Number(end ? d.warp[x] : d.weft[y]);
            const p = (size - 3 - y * 5) * size + 2 + x * 5;
            assert.equal(g.grain[p], end ? 255 : 0);
            const weights = g.dye.slice(p * 3, p * 3 + 3);
            assert.equal(dye === 3 ? weights[0] + weights[1] + weights[2] : weights[dye], dye === 3 ? 0 : 255);
        }
    }
});

test('Tinting uses four exact, energy-conserving masks. Light is never baked into base colour', () => {
    const d = sampleDraft('quay');
    const g = weave(d, 120);
    const unlit = g.base.slice();
    assert.deepEqual(g, weave(d, 120));
    assert.notDeepEqual(illuminate(g, 45), illuminate(g, 225));
    assert.deepEqual(g.base, unlit);
    assert.notDeepEqual(weave(readDraft({ ...d, seed: 0 }), 120).relief, g.relief);
    const swapped = readDraft({ ...d, palette: DYES.madder });
    assert.deepEqual(tint(g, swapped.palette), weave(swapped, 120).base);
    assert.notDeepEqual(tint(g, swapped.palette), g.base);
    const ids = new Set();
    let partial = 0;
    for (let i = 0; i < g.dye.length; i += 3) {
        const total = g.dye[i] + g.dye[i + 1] + g.dye[i + 2];
        assert(total <= 255);
        if (total === 0) ids.add(3);
        for (let j = 0; j < 3; j++) {
            const w = g.dye[i + j];
            if (w === 255) ids.add(j);
            else if (w) partial++;
        }
    }
    assert.equal(ids.size, 4);
    assert(partial > 0);
    assert.throws(() => weave(d, 8192));
});

test('Normals are unit length and use the height beyond each wrapped edge. ORM has zero metal', () => {
    const d = sampleDraft('steps');
    const size = 192;
    const { normal, relief, orm } = weave(d, size);
    for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
        const p = y * size + x;
        const ix = p * 3;
        const nx = normal[ix] / 127.5 - 1;
        const ny = normal[ix + 1] / 127.5 - 1;
        const nz = normal[ix + 2] / 127.5 - 1;
        assert(Math.abs(Math.hypot(nx, ny, nz) - 1) < .007);
        assert(nz > 0);
        assert(orm[ix] > 0 && orm[ix + 1] > 0);
        assert.equal(orm[ix + 2], 0);
        const left = relief[y * size + (x + size - 1) % size], right = relief[y * size + (x + 1) % size];
        const top = relief[(y + size - 1) % size * size + x], bottom = relief[(y + 1) % size * size + x];
        if (Math.abs(left - right) > 3) assert.equal(Math.sign(nx), Math.sign(left - right));
        if (Math.abs(top - bottom) > 3) assert.equal(Math.sign(ny), Math.sign(bottom - top));
    }
});

test('Unbound threads stay editable but cannot accidentally be sold as finished cloth', async () => {
    const d = sampleDraft();
    const open = editThread(d, 'lifts', 0, 0);
    await assert.rejects(materialPack(open, 256));
    await assert.rejects(materialPack(d, 8192));
    await assert.rejects(pixelsPNG(new Uint8Array(12), 4));
    assert.equal(weave(open, 96).size, 96);
});

test('Portable package contains the card, four-dye controls, two normal conventions and exact editable source', async () => {
    const d = sampleDraft('dusk');
    const progress = [];
    const zip = await materialPack(d, 256, (i, n) => progress.push(i / n));
    assert.equal(progress[0], 0);
    assert.equal(progress.at(-1), 1);
    assert.equal(new Set(progress).size, 9);
    const bytes = Buffer.from(zip), files = {};
    let k = 0;
    while (bytes.readUInt32LE(k) === 0x04034b50) {
        const length = bytes.readUInt32LE(k + 18);
        const body = k + 30 + bytes.readUInt16LE(k + 26);
        const name = bytes.toString('utf8', k + 30, body);
        files[name] = bytes.subarray(body, body + length);
        k = body + length;
    }
    assert.equal(bytes.readUInt32LE(k), 0x02014b50);
    assert.equal(bytes.readUInt16LE(bytes.length - 12), 12);
    assert.equal(bytes.readUInt32LE(bytes.length - 6), k);
    assert.deepEqual(readDraft(files['Pattern.json'].toString()), d);
    assert.match(files['README.txt'].toString(), /PT-BR/);
    const card = JSON.parse(files['Cloth.gltf']);
    assert.equal(card.asset.version, '2.0');
    assert.equal(card.buffers[0].byteLength, files['Cloth.bin'].length);
    for (const view of card.bufferViews) {
        assert(view.byteOffset % 4 === 0);
        assert(view.byteOffset + view.byteLength <= files['Cloth.bin'].length);
    }
    for (const name of ['BaseColor', 'NormalGL', 'NormalDX', 'ORM', 'Detail', 'Height', 'Dye', 'Grain']) {
        const png = files[name + '.png'];
        assert.equal(png.readUInt32BE(0), 0x89504e47);
        assert.equal(png.readUInt32BE(16), 256);
        assert.equal(png.readUInt32BE(20), 256);
        assert.equal(png[24], 8);
        assert.equal(png[25], ['Detail', 'Height', 'Grain'].includes(name) ? 0 : 2);
    }
    assert.notDeepEqual(files['NormalGL.png'], files['NormalDX.png']);
});

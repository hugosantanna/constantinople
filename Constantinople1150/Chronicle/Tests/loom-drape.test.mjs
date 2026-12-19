import test from 'node:test';
import assert from 'node:assert/strict';
import { Drape, drapeMesh, pose, rail, strain, timestep } from '../Engine/loom-drape.mjs';
import { sampleDraft, editThread } from '../Engine/loom.mjs';
import { clothGLB } from '../Engine/loom-pose.mjs';

test('Gravity loads the hanging piece without moving the seven ties or crossing the wall', () => {
    for (const [fibre, gather] of [['linen', 0], ['wool', .23], ['silk', .38]]) {
        const cloth = new Drape(fibre, gather);
        const pins = rail.pegs.map(i => cloth.positions.slice(i * 3, i * 3 + 3));
        const expectedWidth = rail.across * rail.step * (1 - gather);
        assert(Math.abs(pins.at(-1)[0] - pins[0][0] - expectedWidth) < 1e-6);
        cloth.settle();
        const rest = cloth.positions.slice();
        cloth.pull(-1);
        for (let t = 0; t < 45; t++) {
            cloth.solve();
            assert(cloth.positions.every(Number.isFinite));
            if (t % 8) continue;
            for (const [k, i] of rail.pegs.entries()) {
                assert.deepEqual(cloth.positions.slice(i * 3, i * 3 + 3), pins[k]);
            }
            for (let i = 2; i < cloth.positions.length; i += 3) assert(cloth.positions[i] >= rail.wall - 1e-6);
            const { low, high } = strain(cloth.positions);
            assert(low > -.14 && high < .14, fibre + ' ' + low + ', ' + high);
        }
        const hem = rail.down * (rail.across + 1) * 3;
        assert(Math.abs(cloth.positions[hem + 2] - rest[hem + 2]) > .010);
        assert(cloth.positions[hem + 1] < -.34);
    }
});

test('A tug respects fixed substeps, sheds energy and never catches up a sleeping tab', () => {
    const first = new Drape('wool').settle(36);
    const second = new Drape('wool').settle(36);
    first.pull(1);
    second.pull(1);
    for (let i = 0; i < 30; i++) first.advance(1 / 30);
    for (let i = 0; i < 90; i++) second.advance(timestep);
    assert.equal(first.tick, 126);
    assert.deepEqual(first.positions, second.positions);
    assert.equal(first.advance(120), 8);
    assert.equal(first.advance(NaN), 0);
    for (let i = 0; i < 130; i++) first.solve();
    assert(first.speed < .012, first.speed);
    assert.throws(() => new Drape('linen', 1));
    assert.throws(() => new Drape('fibre'));
    assert.throws(() => first.pull(0));
    assert.throws(() => first.settle(-1));
});

test('The smooth mesh preserves solver vertices, unit tangent frames and the pitch of a physical repeat', () => {
    const body = new Drape().settle(36);
    const interval = .0216;
    for (const smooth of [false, true]) {
        const mesh = pose(drapeMesh(interval, smooth), body);
        const { positions: p, normals: n, tangents: t, uv, w, h } = mesh;
        const scale = smooth ? 2 : 1;
        assert(Math.abs(uv[w * 2] - uv[0] - rail.step * rail.across / interval) < .0001);
        assert(Math.abs(uv[1] - uv[uv.length - 1] - rail.step * rail.down / interval) < .0001);
        for (let j = 0; j <= h; j++) for (let i = 0; i <= w; i++) {
            const k = i + j * (w + 1);
            const a = 3 * k, b = 4 * k;
            if (i % scale === 0 && j % scale === 0) {
                const at = (i + j * (rail.across + 1)) * 3 / scale;
                for (let c = 0; c < 3; c++) assert.equal(p[a + c], body.positions[at + c]);
            }
            assert(Math.abs(Math.hypot(n[a], n[a + 1], n[a + 2]) - 1) < .00001);
            assert(Math.abs(Math.hypot(t[b], t[b + 1], t[b + 2]) - 1) < .00001);
            assert(Math.abs(n[a] * t[b] + n[a + 1] * t[b + 1] + n[a + 2] * t[b + 2]) < .00001);
            assert.equal(t[b + 3], 1);
        }
        assert(mesh.indices.every(i => i < p.length / 3));
    }
    assert.throws(() => drapeMesh(0));
});

test('The frozen GLB carries the exact pose, bounded editable draft and packed images without fixtures', async () => {
    const draft = sampleDraft('quay');
    const body = new Drape('wool').settle(36);
    body.pull(1);
    for (let i = 0; i < 19; i++) body.solve();
    const mesh = pose(drapeMesh(.0288, true), body);
    const packed = Buffer.from(await clothGLB(draft, body.positions, 256));
    assert.equal(packed.toString('ascii', 0, 4), 'glTF');
    assert.equal(packed.readUInt32LE(4), 2);
    assert.equal(packed.readUInt32LE(8), packed.length);
    const chunk = packed.readUInt32LE(12);
    assert.equal(packed.toString('ascii', 16, 20), 'JSON');
    const json = JSON.parse(packed.toString('utf8', 20, 20 + chunk));
    const data = packed.subarray(28 + chunk);
    assert.equal(packed.readUInt32LE(24 + chunk), 0x004e4942);
    assert.equal(data.length, packed.readUInt32LE(20 + chunk));
    assert.equal(data.length, json.buffers[0].byteLength);
    assert.equal(json.buffers[0].uri, undefined);
    assert.deepEqual(json.materials[0].extras.draft, draft);
    assert.equal(json.meshes.length, 1);
    assert.equal(json.nodes.length, 1);
    assert.equal(json.images.length, 3);
    for (const part of json.bufferViews) {
        assert.equal(part.byteOffset % 4, 0);
        assert(part.byteOffset + part.byteLength <= data.length);
    }
    for (let i = 0; i < mesh.positions.length; i++) assert.equal(data.readFloatLE(i * 4), mesh.positions[i]);
    for (const image of json.images) {
        assert.equal(image.uri, undefined);
        assert.equal(data.readUInt32BE(json.bufferViews[image.bufferView].byteOffset), 0x89504e47);
    }
    await assert.rejects(clothGLB(draft, new Float32Array(1)));
    await assert.rejects(clothGLB(editThread(draft, 'lifts', 0, 0), body.positions, 256));
    await assert.rejects(clothGLB(draft, body.positions, 4096));
});

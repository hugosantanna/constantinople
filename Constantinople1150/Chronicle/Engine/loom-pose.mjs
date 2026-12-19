// Save just the hanging cloth. The studio rail, scene lights, camera and
// false-colour strain readout are intentionally left in the workshop.
import { binding, readDraft, THREADS } from './loom.mjs';
import { drapeMesh, pose, rail } from './loom-drape.mjs';
import { pixelsPNG } from './loom-export.mjs';
import { weave } from './loom-texture.mjs';

const padded = n => (n + 3) & ~3;

export async function clothGLB(input, positions, size = 1024) {
    const draft = readDraft(input);
    if (!binding(draft).bound || ![256, 512, 1024, 2048].includes(size)) throw RangeError('Invalid material');
    if (!(positions instanceof Float32Array) || positions.length !== (rail.across + 1) * (rail.down + 1) * 3 ||
            !positions.every(Number.isFinite)) throw TypeError('Invalid hanging panel');
    const period = THREADS * draft.pitch * .0001;
    const mesh = pose(drapeMesh(period, true), { positions });
    const maps = weave(draft, size);
    const parts = [], bufferViews = [], accessors = [], images = [];
    let byteLength = 0;
    function append(bytes, target) {
        const n = bufferViews.length;
        bufferViews.push({ buffer: 0, byteOffset: byteLength, byteLength: bytes.byteLength, target });
        byteLength += padded(bytes.byteLength);
        parts.push(bytes);
        return n;
    }
    function field(type, array, width, limits = {}) {
        const index = width === 1;
        const bytes = new Uint8Array(array.byteLength);
        const data = new DataView(bytes.buffer);
        for (let i = 0; i < array.length; i++) {
            if (index) data.setUint16(i * 2, array[i], true);
            else data.setFloat32(i * 4, array[i], true);
        }
        const id = accessors.length;
        accessors.push({ bufferView: append(bytes, index ? 34963 : 34962), count: array.length / width,
            componentType: index ? 5123 : 5126, type, ...limits });
        return id;
    }
    const min = [Infinity, Infinity, Infinity], max = [-Infinity, -Infinity, -Infinity];
    for (let i = 0; i < mesh.positions.length; i++) {
        min[i % 3] = Math.min(min[i % 3], mesh.positions[i]);
        max[i % 3] = Math.max(max[i % 3], mesh.positions[i]);
    }
    // Live UVs use a flipped texture. glTF images start in the top-left.
    for (let i = 1; i < mesh.uv.length; i += 2) mesh.uv[i] = 1 - mesh.uv[i];
    const attributes = {
        POSITION: field('VEC3', mesh.positions, 3, { min, max }),
        NORMAL: field('VEC3', mesh.normals, 3),
        TANGENT: field('VEC4', mesh.tangents, 4),
        TEXCOORD_0: field('VEC2', mesh.uv, 2)
    };
    const indices = field('SCALAR', mesh.indices, 1);
    for (const [key, name] of [['base', 'BaseColor'], ['normal', 'NormalGL'], ['orm', 'ORM']]) {
        const image = await pixelsPNG(maps[key], size);
        images.push({ name, bufferView: append(image), mimeType: 'image/png' });
    }
    const model = {
        asset: { version: '2.0', generator: 'Constantinople 1150 · Loom' },
        scene: 0, scenes: [{ nodes: [0] }], nodes: [{ mesh: 0 }],
        meshes: [{ name: 'Hanging cloth', primitives: [{ attributes, indices, material: 0 }] }],
        buffers: [{ byteLength }], bufferViews, accessors, images,
        samplers: [{ wrapS: 10497, wrapT: 10497, magFilter: 9729, minFilter: 9987 }],
        textures: images.map((_, source) => ({ source, sampler: 0 })),
        materials: [{
            name: draft.fibre, doubleSided: true, normalTexture: { index: 1 },
            occlusionTexture: { index: 2 },
            pbrMetallicRoughness: { baseColorTexture: { index: 0 }, metallicRoughnessTexture: { index: 2 }, metallicFactor: 0 },
            extras: { draft, repeatMm: THREADS * draft.pitch / 10 }
        }]
    };
    const json = new TextEncoder().encode(JSON.stringify(model));
    const header = padded(json.length);
    const bytes = new Uint8Array(28 + header + byteLength);
    const view = new DataView(bytes.buffer);
    const word = (offset, value) => view.setUint32(offset, value, true);
    word(0, 0x46546c67);
    word(4, 2);
    word(8, bytes.length);
    word(12, header);
    word(16, 0x4e4f534a);
    bytes.set(json, 20);
    bytes.fill(32, 20 + json.length, 20 + header);
    word(20 + header, byteLength);
    word(24 + header, 0x004e4942);
    parts.forEach((part, i) => bytes.set(part, 28 + header + bufferViews[i].byteOffset));
    return bytes;
}

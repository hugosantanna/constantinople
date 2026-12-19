// No canvas conversion or image profiles. Linear masks go straight from the
// yarn sampler into 8-bit PNG scanlines. The only colour texture is base.
import { binding, readDraft, THREADS } from './loom.mjs';
import { weave } from './loom-texture.mjs';

const text = s => new TextEncoder().encode(s);
function join(parts) {
    const out = new Uint8Array(parts.reduce((n, p) => n + p.length, 0));
    let offset = 0;
    for (const p of parts) {
        out.set(p, offset);
        offset += p.length;
    }
    return out;
}
const crcTable = Uint32Array.from({ length: 256 }, (_, i) => {
    for (let k = 0; k < 8; k++) i = (i >>> 1) ^ (i & 1 ? 0xedb88320 : 0);
    return i;
});
function checksum(data, start = 0, end = data.length) {
    let c = 0xffffffff;
    for (let i = start; i < end; i++) c = crcTable[(c ^ data[i]) & 255] ^ (c >>> 8);
    return (~c) >>> 0;
}
function chunk(name, data) {
    const bytes = new Uint8Array(12 + data.length), view = new DataView(bytes.buffer);
    view.setUint32(0, data.length);
    bytes.set(text(name), 4);
    bytes.set(data, 8);
    view.setUint32(bytes.length - 4, checksum(bytes, 4, bytes.length - 4));
    return bytes;
}

export async function pixelsPNG(data, size, reverseGreen = false) {
    const depth = data.length / (size * size);
    if (!(data instanceof Uint8Array) || !Number.isInteger(size) || size < 1 || size > 2048 ||
        (depth !== 3 && depth !== 1)) throw RangeError('Expected square RGB or grayscale bytes');
    const head = new Uint8Array(13), view = new DataView(head.buffer);
    view.setUint32(0, size);
    view.setUint32(4, size);
    head[8] = 8;
    head[9] = depth === 3 ? 2 : 0;
    const scan = new Uint8Array(data.length + size);
    let i = 0, j = 0;
    for (let y = 0; y < size; y++) {
        scan[j++] = 1; // PNG Sub, beginning each row with a zero left neighbour
        for (let x = 0; x < size * depth; x++, i++) {
            const invert = reverseGreen && x % 3 === 1;
            const value = invert ? 255 - data[i] : data[i];
            const prior = x < depth ? 0 : invert ? 255 - data[i - depth] : data[i - depth];
            scan[j++] = value - prior;
        }
    }
    const compressed = new Blob([scan]).stream().pipeThrough(new CompressionStream('deflate'));
    const deflate = new Uint8Array(await new Response(compressed).arrayBuffer());
    return join([
        Uint8Array.of(137, 80, 78, 71, 13, 10, 26, 10),
        chunk('IHDR', head), chunk('IDAT', deflate), chunk('IEND', new Uint8Array())
    ]);
}

// Small, fixed ASCII file set only. PNG payloads are already deflated, so
// ZIP Store avoids a second compression and keeps the worker memory bounded.
function packageFiles(files) {
    const entries = [], index = [];
    let offset = 0, count = 0;
    for (const [name, payload] of Object.entries(files)) {
        const label = text(name);
        const crc = checksum(payload);
        const header = prefix => {
            const row = new Uint8Array(prefix ? 30 : 46);
            const view = new DataView(row.buffer);
            const p = prefix ? 4 : 6;
            view.setUint32(0, prefix ? 0x04034b50 : 0x02014b50, true);
            if (!prefix) view.setUint16(4, 20, true);
            view.setUint16(p, 20, true);
            view.setUint16(p + 8, 33, true);
            view.setUint32(p + 10, crc, true);
            view.setUint32(p + 14, payload.length, true);
            view.setUint32(p + 18, payload.length, true);
            view.setUint16(p + 22, label.length, true);
            if (!prefix) view.setUint32(42, offset, true);
            return row;
        };
        entries.push(header(true), label, payload);
        index.push(header(false), label);
        offset += 30 + label.length + payload.length;
        count++;
    }
    const end = new Uint8Array(22), view = new DataView(end.buffer);
    view.setUint32(0, 0x06054b50, true);
    view.setUint16(8, count, true);
    view.setUint16(10, count, true);
    view.setUint32(12, index.reduce((n, p) => n + p.length, 0), true);
    view.setUint32(16, offset, true);
    return join([...entries, ...index, end]);
}

// A small material card with eight repeats across. Positions are metres.
// The supplied surface frame has +X right and +Y up on the face.
function card(d) {
    const half = Math.fround(d.pitch * .0001 * THREADS * 4);
    const bufferViews = [], accessors = [], parts = [];
    let byteOffset = 0;
    function accessor(type, arr, bounds = {}, indices = false) {
        const bytes = new Uint8Array(arr.length * (indices ? 2 : 4));
        const view = new DataView(bytes.buffer);
        arr.forEach((x, i) => indices ? view.setUint16(i * 2, x, true) : view.setFloat32(i * 4, x, true));
        const bufferView = bufferViews.length;
        bufferViews.push({ buffer: 0, byteOffset, byteLength: bytes.length, target: indices ? 34963 : 34962 });
        parts.push(bytes);
        byteOffset += bytes.length;
        accessors.push({ bufferView, componentType: indices ? 5123 : 5126, count: indices ? 6 : 4, type, ...bounds });
        return bufferView;
    }
    const square = [-half, -half, 0, half, -half, 0, half, half, 0, -half, half, 0];
    const attributes = {
        POSITION: accessor('VEC3', square, { min: [-half, -half, 0], max: [half, half, 0] }),
        NORMAL: accessor('VEC3', [0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1]),
        TANGENT: accessor('VEC4', [1, 0, 0, 1, 1, 0, 0, 1, 1, 0, 0, 1, 1, 0, 0, 1]),
        TEXCOORD_0: accessor('VEC2', [0, 8, 8, 8, 8, 0, 0, 0])
    };
    const indices = accessor('SCALAR', [0, 1, 2, 0, 2, 3], {}, true);
    const images = ['BaseColor.png', 'NormalGL.png', 'ORM.png'].map(uri => ({ uri }));
    const model = {
        asset: { version: '2.0', generator: 'Constantinople 1150 · Loom' },
        scene: 0, scenes: [{ nodes: [0] }], nodes: [{ mesh: 0 }],
        meshes: [{ name: 'Handwoven sample', primitives: [{ attributes, indices, material: 0 }] }],
        buffers: [{ uri: 'Cloth.bin', byteLength: byteOffset }], bufferViews, accessors, images,
        samplers: [{ wrapS: 10497, wrapT: 10497, magFilter: 9729, minFilter: 9987 }],
        textures: images.map((_, source) => ({ source, sampler: 0 })),
        materials: [{
            name: d.fibre, doubleSided: true,
            normalTexture: { index: 1 }, occlusionTexture: { index: 2 },
            pbrMetallicRoughness: { baseColorTexture: { index: 0 }, metallicRoughnessTexture: { index: 2 }, metallicFactor: 0 },
            extras: { contactsPerSide: THREADS, repeatMm: d.pitch * THREADS / 10 }
        }]
    };
    return { 'Cloth.gltf': text(JSON.stringify(model, null, 2)), 'Cloth.bin': join(parts) };
}

function guide(d, size) {
    const period = d.pitch * THREADS / 10;
    const span = (d.relief * .0007 * d.pitch).toFixed(4);
    return [
        'Constantinople 1150   /   Loom   /   Tear',
        size + ' × ' + size + ' px   ·   ' + period + ' × ' + period + ' mm   ·   24 × 24',
        d.palette.join('   '),
        '',
        'EN   Original procedural sample. The weave and colours are artistic studies.',
        'Open Pattern.json in the loom editor to modify the draft. Import Cloth.gltf',
        'with its sibling files for an eight-repeat card. Wrap both UV axes.',
        'Only BaseColor uses sRGB. Treat every other texture as linear data.',
        'NormalGL points +Y up. NormalDX inverts green. Use one normal map only.',
        'ORM stores ambient occlusion, roughness and metalness in R, G and B.',
        'Height covers ' + span + ' mm, with zero at 2/7. Grain is white on the vertical warp.',
        'To tint, read Dye.rgb as three weights. The fourth is 1 − R − G − B.',
        'Blend four linear colours with these weights. Multiply by Detail.r once.',
        'Use that result as the base colour. Do not multiply by BaseColor again.',
        '',
        'PT-BR   Amostra procedural original. A trama e as cores são estudos artísticos.',
        'Abra Pattern.json no editor do tear para alterar o desenho. Importe Cloth.gltf',
        'com os demais arquivos para ver oito repetições. Repita a textura nos dois eixos UV.',
        'Só BaseColor usa sRGB. Leia as outras texturas como dados lineares.',
        'NormalGL usa +Y para cima. NormalDX inverte o verde. Use apenas um mapa de normais.',
        'Em ORM, R é oclusão ambiental, G é rugosidade e B é metalicidade.',
        'Height cobre ' + span.replace('.', ',') + ' mm, com zero em 2/7. Em Grain, a urdidura vertical aparece em branco.',
        'Para tingir, use Dye.rgb como três pesos. O quarto é 1 − R − G − B.',
        'Misture quatro cores lineares com esses pesos e multiplique por Detail.r uma vez.',
        'Use esse resultado como cor base. Não multiplique de novo por BaseColor.',
        ''
    ].join('\n');
}

export const MAPS = Object.freeze({
    BaseColor: 'base', NormalGL: 'normal', NormalDX: 'normal', ORM: 'orm',
    Height: 'relief', Dye: 'dye', Detail: 'detail', Grain: 'grain'
});

export async function materialPack(input, size = 1024, progress = () => {}) {
    const d = readDraft(input);
    if (![256, 512, 1024, 2048].includes(size) || !binding(d).bound) throw RangeError('Invalid repeat');
    const files = {
        ...card(d),
        'Pattern.json': text(JSON.stringify(d, null, 2) + '\n'),
        'README.txt': text(guide(d, size))
    };
    const total = Object.keys(MAPS).length;
    progress(0, total);
    const g = weave(d, size);
    let done = 0;
    for (const [name, field] of Object.entries(MAPS)) {
        files[name + '.png'] = await pixelsPNG(g[field], size, name === 'NormalDX');
        progress(++done, total);
    }
    return packageFiles(files);
}

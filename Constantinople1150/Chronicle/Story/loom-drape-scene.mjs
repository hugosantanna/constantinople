import * as THREE from 'three';
import { Drape, drapeMesh, pose, strain, rail } from '../Engine/loom-drape.mjs';
import { THREADS } from '../Engine/loom.mjs';

const clamp = THREE.MathUtils.clamp;
const radians = THREE.MathUtils.degToRad;
const tau = Math.PI * 2;

function surfaceMap(rgb, size, color, limit) {
    const data = new Uint8Array(size * size * 4);
    for (let i = 0, k = 0; i < rgb.length; i += 3, k += 4) {
        data[k] = rgb[i]; data[k + 1] = rgb[i + 1]; data[k + 2] = rgb[i + 2]; data[k + 3] = 255;
    }
    const texture = new THREE.DataTexture(data, size, size, THREE.RGBAFormat);
    texture.colorSpace = color ? THREE.SRGBColorSpace : THREE.NoColorSpace;
    texture.flipY = true;
    texture.wrapS = texture.wrapT = THREE.RepeatWrapping;
    texture.generateMipmaps = true;
    texture.magFilter = THREE.LinearFilter;
    texture.minFilter = THREE.LinearMipmapLinearFilter;
    texture.anisotropy = Math.min(limit, 8);
    texture.needsUpdate = true;
    return texture;
}

// A rubbed wooden roller and a limewashed background, both original.
function workshop(wood) {
    const size = 384, bytes = new Uint8Array(size * size * 3);
    const tint = wood ? [136, 79, 39] : [154, 135, 109];
    let state = 407;
    for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
        state = (Math.imul(state, 1664525) + 1013904223) >>> 0;
        const noise = state / 4294967296 - .5;
        const i = (y * size + x) * 3;
        const u = x * tau / size, v = y * tau / size;
        const uneven = Math.cos(u * 5 + Math.sin(v * 2)) + Math.sin(v * 6 + 1.3 * Math.sin(u * 4));
        const phase = u * 54 + 1.2 * Math.sin(v * 3 + u) + 6 * Math.sin(2 * u + Math.sin(v));
        const intensity = wood ?
            1 + .13 * Math.cos(phase) + .06 * Math.sin(phase * 3) + .055 * uneven + .13 * noise :
            1 + .15 * noise + .045 * uneven + .023 * Math.sin(u * 22 + Math.cos(14 * v));
        for (let k = 0; k < 3; k++) bytes[i + k] = tint[k] * intensity;
    }
    return surfaceMap(bytes, size, true, 4);
}

function add(parent, geometry, material, x = 0, y = 0, z = 0) {
    const mesh = new THREE.Mesh(geometry, material);
    mesh.castShadow = mesh.receiveShadow = true;
    mesh.position.set(x, y, z);
    parent.add(mesh);
    return mesh;
}

function fixture(scene) {
    const wood = new THREE.MeshStandardMaterial({ map: workshop(true), roughness: .62 });
    const wall = new THREE.MeshStandardMaterial({ map: workshop(false), roughness: .96 });
    wall.map.repeat.set(6, 6);
    const brass = new THREE.MeshStandardMaterial({ color: 0xc09252, metalness: .46, roughness: .48 });
    const brace = new THREE.MeshStandardMaterial({ color: 0x5e351f, roughness: .73 });
    const roller = add(scene, new THREE.CylinderGeometry(.011, .011, .403, 48), wood, 0, .022);
    roller.rotation.z = Math.PI * .5;
    const ground = add(scene, new THREE.PlaneGeometry(2, 2), wall, 0, -.16, rail.wall - .004);
    ground.castShadow = false;
    for (const side of [-1, 1]) {
        const x = .18 * side;
        add(scene, new THREE.BoxGeometry(.025, .046, .065), brace, x, .014, -.034);
        for (const offset of [-.008, -.004, .008, .015]) {
            const ring = add(scene, new THREE.TorusGeometry(.0115, .0013, 9, 40), brass, x + side * offset, .022);
            ring.rotation.y = Math.PI * .5;
        }
        const cap = add(scene, new THREE.SphereGeometry(.013, 24, 12), brass, .203 * side, .022);
        cap.scale.x = .54;
        const pin = add(scene, new THREE.SphereGeometry(.004, 16, 9), brass, x, .001, -.001);
        pin.scale.z = .53;
    }
    const cord = new THREE.MeshStandardMaterial({ color: 0xb88d52, roughness: .91 });
    const attachments = new THREE.Group();
    scene.add(attachments);
    return positions => {
        for (const mesh of attachments.children) mesh.geometry.dispose();
        attachments.clear();
        for (const peg of rail.pegs) {
            const points = [];
            const x = positions[peg * 3];
            points.push(new THREE.Vector3(x, -.002, -.001));
            for (let k = 0; k <= 16; k++) {
                const angle = (k / 16 - .5) * Math.PI;
                points.push(new THREE.Vector3(x, .022 + .0123 * Math.cos(angle), .0123 * Math.sin(angle)));
            }
            points.push(new THREE.Vector3(x, -.002, .001));
            add(attachments, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(points), 32, .00127, 7), cord);
            const knot = add(attachments, new THREE.SphereGeometry(.0025, 12, 8), cord, x, -.0012, .001);
            knot.scale.y = .74;
        }
    };
}

function readout(values, attribute) {
    const c = new THREE.Color(), base = new THREE.Color(0xeeead9);
    const short = new THREE.Color(0x2064a8), long = new THREE.Color(0xc13e2c);
    const stride = rail.across + 1;
    for (let y = 0; y <= rail.down * 2; y++) for (let x = 0; x <= rail.across * 2; x++) {
        const i = Math.round(y / 2) * stride + Math.round(x / 2);
        const v = values[i];
        c.copy(base).lerp(v < 0 ? short : long, clamp(Math.abs(v) * 18, 0, 1));
        attribute.setXYZ(y * (rail.across * 2 + 1) + x, c.r, c.g, c.b);
    }
    attribute.needsUpdate = true;
}

export function drapeScene(canvas, draft, maps, report, lost) {
    const options = { antialias: true, alpha: false, powerPreference: 'low-power' };
    const context = canvas.getContext('webgl2', options);
    if (!context) throw Error('WebGL 2 unavailable');
    const renderer = new THREE.WebGLRenderer({ canvas, context, ...options });
    renderer.setPixelRatio(Math.min(1.5, devicePixelRatio || 1));
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFShadowMap;
    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0x493729);
    const camera = new THREE.PerspectiveCamera(31, 1, .03, 2.5);
    const target = new THREE.Vector3(0, -.166, 0);
    const sun = new THREE.DirectionalLight(0xffebce, 2.6);
    sun.castShadow = true;
    sun.shadow.mapSize.set(1024, 1024);
    Object.assign(sun.shadow.camera, { left: -.36, right: .36, top: .36, bottom: -.36, near: .08, far: 2.4 });
    sun.shadow.camera.updateProjectionMatrix();
    sun.shadow.bias = -.00016;
    sun.shadow.normalBias = .00035;
    sun.target.position.copy(target);
    scene.add(sun, sun.target, new THREE.HemisphereLight(0xdde8ff, 0xb49272, 1.64));
    const hang = fixture(scene);
    const limit = renderer.capabilities.getMaxAnisotropy();
    const color = surfaceMap(maps.base, maps.size, true, limit);
    const normal = surfaceMap(maps.normal, maps.size, false, limit);
    const orm = surfaceMap(maps.orm, maps.size, false, limit);
    const cloth = new THREE.MeshPhysicalMaterial({
        side: THREE.DoubleSide, map: color, normalMap: normal, aoMap: orm,
        aoMapIntensity: .88, roughnessMap: orm, roughness: 1, metalness: 0,
        sheen: draft.fibre === 'silk' ? .57 : .29, sheenColor: 0xe9d2bd,
        sheenRoughness: draft.fibre === 'silk' ? .48 : .83
    });
    const heat = new THREE.MeshStandardMaterial({
        side: THREE.DoubleSide, vertexColors: true, roughness: 1,
        polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1
    });
    const frame = drapeMesh(THREADS * draft.pitch * .0001, true);
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute('position', new THREE.BufferAttribute(frame.positions, 3));
    geometry.setAttribute('normal', new THREE.BufferAttribute(frame.normals, 3));
    geometry.setAttribute('tangent', new THREE.BufferAttribute(frame.tangents, 4));
    geometry.setAttribute('uv', new THREE.BufferAttribute(frame.uv, 2));
    geometry.setAttribute('color', new THREE.BufferAttribute(new Float32Array(frame.positions.length), 3));
    geometry.setIndex(new THREE.BufferAttribute(frame.indices, 1));
    const panel = add(scene, geometry, cloth);
    panel.frustumCulled = false;
    const lines = [];
    for (let y = 0; y <= frame.h; y++) for (let x = 0; x <= frame.w; x++) {
        const i = y * (frame.w + 1) + x;
        if (x < frame.w && y % 2 === 0) lines.push(i, i + 1);
        if (y < frame.h && x % 2 === 0) lines.push(i, i + frame.w + 1);
    }
    const lattice = new THREE.BufferGeometry();
    lattice.setAttribute('position', geometry.attributes.position);
    lattice.setIndex(lines);
    const grid = new THREE.LineSegments(lattice, new THREE.LineBasicMaterial({
        color: 0x2c201a, transparent: true, opacity: .22, depthWrite: false
    }));
    grid.frustumCulled = false;
    scene.add(grid);
    const strains = new Float32Array((rail.across + 1) * (rail.down + 1));
    let body, paused = false, disposed = false, raf = 0, lastTime = 0, started = 0;
    let orbit = -13, tilt = 8, magnification = 1, light = 143, inspect = false;
    let reportAt = 0, draws = 0;
    function draw() {
        if (disposed || document.hidden) return;
        panel.material = inspect ? heat : cloth;
        grid.visible = inspect;
        const a = radians(orbit), b = radians(tilt), l = radians(light);
        camera.position.set(Math.sin(a) * Math.cos(b), Math.sin(b), Math.cos(a) * Math.cos(b));
        camera.position.multiplyScalar(.878).add(target);
        camera.zoom = magnification * Math.min(1, camera.aspect);
        camera.lookAt(target);
        camera.updateProjectionMatrix();
        sun.position.set(Math.cos(l) * .76, Math.sin(l) * .76, .56).add(target);
        renderer.render(scene, camera);
        draws++;
    }
    function poseNow() {
        pose(frame, body);
        for (const name of ['position', 'normal', 'tangent']) geometry.attributes[name].needsUpdate = true;
        const now = performance.now();
        if (inspect || !raf || now >= reportAt) {
            const { low, high, values } = strain(body.positions, strains);
            if (inspect) readout(values, geometry.attributes.color);
            if (!raf || now >= reportAt) {
                reportAt = now + 180;
                report({ low, high, tick: body.tick, moving: !!raf });
            }
        }
        draw();
    }
    function pause() {
        if (raf) cancelAnimationFrame(raf);
        raf = 0;
    }
    function run(time) {
        if (disposed || document.hidden || paused) { pause(); return; }
        body.advance(Math.max(0, (time - lastTime) / 1000));
        lastTime = time;
        if ((body.tick - started > 45 && body.speed < .009) || body.tick - started > 330) raf = 0;
        else raf = requestAnimationFrame(run);
        poseNow();
    }
    function suspend() {
        pause();
        if (!document.hidden) poseNow();
    }
    function reset(gather) {
        pause();
        body = new Drape(draft.fibre, gather).settle();
        hang(body.positions);
        poseNow();
    }
    function resize() {
        if (disposed) return;
        const { clientWidth, clientHeight } = canvas;
        if (clientWidth < 2 || clientHeight < 2) return;
        renderer.setSize(clientWidth, clientHeight, false);
        camera.aspect = clientWidth / clientHeight;
        draw();
    }
    function contextLost(e) {
        if (disposed) return;
        e.preventDefault();
        pause();
        lost();
    }
    const observer = new ResizeObserver(resize);
    observer.observe(canvas);
    canvas.addEventListener('webglcontextlost', contextLost);
    document.addEventListener('visibilitychange', suspend);
    reset(.23);
    resize();
    return {
        set(view) {
            orbit = view.orbit;
            tilt = view.tilt;
            magnification = view.zoom;
            light = view.light;
            inspect = view.inspect;
            paused = view.still;
            if (paused) pause();
            if (body.gather !== view.gather) reset(view.gather);
            else if (inspect || !raf) poseNow();
            else draw();
        },
        pull(side) {
            if (paused || disposed || document.hidden) return;
            pause();
            body.pull(side);
            started = body.tick;
            lastTime = performance.now();
            reportAt = 0;
            raf = requestAnimationFrame(run);
        },
        snapshot() {
            pause();
            poseNow();
            return body.positions.slice();
        },
        close() {
            if (disposed) return;
            disposed = true;
            pause();
            observer.disconnect();
            document.removeEventListener('visibilitychange', suspend);
            canvas.removeEventListener('webglcontextlost', contextLost);
            const resources = new Set([cloth, heat, normal, orm, color, lattice, grid.material]);
            scene.traverse(item => {
                if (!item.isMesh) return;
                resources.add(item.geometry);
                resources.add(item.material);
                if (item.material.map) resources.add(item.material.map);
            });
            for (const resource of resources) resource.dispose();
            sun.shadow.dispose();
            renderer.dispose();
            renderer.forceContextLoss();
        },
        get draws() { return draws; }
    };
}

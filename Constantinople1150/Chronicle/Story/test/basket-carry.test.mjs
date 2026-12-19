import { test } from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync, existsSync } from 'node:fs'
import * as THREE from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { Actor, Library } from '../../Engine/actors.mjs'
import { BasketProp } from '../../Engine/basket-prop.mjs'
import { BasketCarry } from '../../Engine/basket-carry.mjs'

const full = Object.freeze({ seam: 2, tucked: false, marked: false, loaves: 3 })
const empty = Object.freeze({ seam: 0, tucked: true, marked: true, loaves: 0 })
const vec = () => new THREE.Vector3()
const xAxis = vec().set(1, 0, 0), yAxis = vec().set(0, 1, 0), zAxis = vec().set(0, 0, 1)
const near = (a, b, tolerance = 1e-6) => assert.ok(Math.abs(a - b) <= tolerance, a + ' != ' + b)

test('original basket has metre bounds, finite normals, four batches and seeded fibre grain', () => {
  const basket = new BasketProp()
  const { min, max } = basket.reeds.geometry.boundingBox
  near(max.x - min.x, .279, .002)
  near(max.z - min.z, .378, .003)
  near(min.y, -.337, .001)
  assert.equal(basket.parts.length, 4)
  let triangles = 0
  for (const mesh of basket.parts) {
    const g = mesh.geometry
    triangles += g.index.count / 3
    assert.ok(mesh.castShadow && mesh.receiveShadow)
    assert.equal(g.attributes.normal.count, g.attributes.position.count)
    assert.equal(g.attributes.uv.count, g.attributes.position.count)
    assert.ok(g.index.array.every(i => i < g.attributes.position.count))
    const point = vec()
    for (let i = 0; i < g.attributes.normal.count; i++)
      near(point.fromBufferAttribute(g.attributes.normal, i).length(), 1)
  }
  assert.ok(triangles < 37000)
  const next = new BasketProp()
  assert.deepEqual(next.material.map.image.data, basket.material.map.image.data)
  assert.deepEqual(next.reeds.geometry.attributes.position.array, basket.reeds.geometry.attributes.position.array)
  basket.release()
  next.release()
})

test('turning the seam clockwise, tucking and cutting are reversible exact-time poses', () => {
  const basket = new BasketProp()
  for (const seam of [0, 1, 2, 3]) {
    const state = { ...full, seam }
    basket.set(state, 'roll', 0)
    near(basket.grip.rotation.z, -Math.PI / 2 * (seam - 1))
    basket.set(state, 'roll', 1)
    near(basket.grip.rotation.z, -Math.PI / 2 * seam)
    assert.equal(basket.mark.visible, false)
    assert.equal(basket.edge.visible, true)
  }
  basket.set({ ...full, tucked: true }, 'tuck', .5)
  const partial = basket.edge.rotation.z
  basket.set(empty)
  assert.equal(basket.mark.visible, true)
  assert.equal(basket.edge.visible, false)
  basket.set({ ...empty, marked: false }, 'cut', 1)
  assert.equal(basket.mark.visible || basket.grip.visible, false)
  basket.set({ ...full, tucked: true }, 'tuck', .5)
  near(basket.edge.rotation.z, partial)
  basket.release()
})

function pivotTest(fps, load) {
  const root = new THREE.Group(), grip = new THREE.Group()
  root.add(grip)
  grip.rotation.x = Math.PI / 2
  const carry = new BasketCarry(new THREE.Scene(), { actor: {}, object: root, grip })
  const dt = 1 / fps
  let peak = 0
  for (let i = 0; i <= fps * 4; i++) {
    grip.position.set(.18 * THREE.MathUtils.smoothstep(i / fps, 0, .6), .84, .12)
    grip.rotation.y = .12 * Math.sin(i * dt)
    const basket = carry.follow(dt, load)
    assert.ok(carry.angle >= -.29 && carry.angle <= .038)
    near(basket.object.position.distanceTo(grip.position), 0)
    near(zAxis.clone().applyQuaternion(basket.object.quaternion)
      .distanceTo(yAxis.clone().applyQuaternion(grip.quaternion)), 0)
    peak = Math.min(peak, carry.angle)
  }
  assert.ok(Math.abs(carry.angle) < .003)
  grip.position.x = .38
  carry.follow(dt, load, true)
  near(carry.angle, 0)
  grip.position.x = 14
  carry.follow(dt, load)
  near(carry.angle, 0)
  carry.release()
  return peak
}

test('wrist pivot stays locked, inertial lag is damped, and late frames never detach the handle', () => {
  const peaks = [24, 60, 120].map(fps => pivotTest(fps, full))
  assert.ok(peaks.every(x => x < -.055))
  assert.ok(Math.max(...peaks) - Math.min(...peaks) < .013)
  assert.ok(Math.abs(pivotTest(60, empty) - peaks[1]) > .005)
  const absent = new BasketCarry(new THREE.Scene(), null)
  assert.equal(absent.play(.01, {}, full), false)
  absent.release()
})

// Keep the real bind pose and animation tracks. Strip binary image references
// from an in-memory copy so the optional cast checks need neither GPU nor DOM.
const folder = new URL('../../../../Work/Characters/', import.meta.url)
const manifest = new URL('manifest.json', folder)
const available = { skip: !existsSync(manifest) && 'Prepare the cast first.' }
async function readCast(library, id) {
  const descriptor = JSON.parse(readFileSync(manifest)).assets[id]
  const bytes = readFileSync(new URL(descriptor.file, folder))
  const header = 20 + bytes.readUInt32LE(12)
  const file = JSON.parse(bytes.subarray(20, header))
  file.images = file.textures = file.materials = []
  for (const mesh of file.meshes) for (const prim of mesh.primitives) delete prim.material
  const body = Buffer.from(JSON.stringify(file))
  const size = Math.ceil(body.length / 4) * 4
  const blob = Buffer.alloc(20 + size + bytes.length - header, 32)
  bytes.copy(blob, 0, 0, 20)
  body.copy(blob, 20)
  bytes.copy(blob, 20 + size, header)
  blob.writeUInt32LE(blob.length, 8)
  blob.writeUInt32LE(size, 12)
  const gltf = await new GLTFLoader().parseAsync(blob.buffer, '')
  library.loaded.set(id, { ...gltf, descriptor })
}

test('all three rounds clear the woven wall and leave the shared crust intact', available, async () => {
  const library = new Library()
  await readCast(library, 'loaf')
  const source = library.loaded.get('loaf').scene.getObjectByName('loaf_HotCrust').geometry
  const uv = source.attributes.uv.array.slice()
  let disposed = false
  source.addEventListener('dispose', () => { disposed = true })
  const prop = new BasketProp(library).set(full)
  prop.object.updateMatrixWorld(true)
  assert.equal(prop.bread.length, 3)
  assert.notEqual(prop.crust, source)
  const p = vec()
  let edge = -Infinity
  for (const loaf of prop.bread) {
    const bounds = new THREE.Box3().setFromObject(loaf, true)
    assert.ok(bounds.min.z > edge)
    edge = bounds.max.z
    near(bounds.min.y, -.326, .001)
    loaf.traverse(mesh => {
      if (!mesh.isMesh) return
      const attr = mesh.geometry.attributes.position
      for (let i = 0; i < attr.count; i++) {
        p.fromBufferAttribute(attr, i).applyMatrix4(mesh.matrixWorld)
        if (p.y > -.171) continue
        const h = (p.y + .33) / .159, arc = h * (1 - h)
        assert.ok(Math.hypot(p.x / (.093 + .035 * h + .022 * arc), p.z / (.128 + .044 * h + .028 * arc)) < 1)
      }
    })
  }
  prop.set(empty)
  assert.ok(prop.bread.every(o => !o.visible))
  prop.release()
  assert.equal(disposed, false)
  assert.deepEqual(source.attributes.uv.array, uv)
  library.release()
})

// Sample hem, belt, boots, thigh and satchel vertices against the conservative
// outer ellipse at their own height. This catches an inward swing on a turn.
function sweep(library, old) {
  const hero = new Actor(library, 'player')
  if (old) hero.clips = Object.fromEntries(Object.entries(hero.clips).filter(([id]) => !id.startsWith('carry')))
  const scene = new THREE.Scene()
  scene.add(hero.object)
  const carry = new BasketCarry(scene, hero)
  const body = []
  hero.object.traverse(o => { if (o.isSkinnedMesh && o.name.startsWith('body_')) body.push(o) })
  assert.ok(body.length)
  const p = vec()
  let clearance = Infinity
  for (let i = 0; i <= 200; i++) {
    const speed = i < 50 ? 0 : i < 100 ? 1.7 : i < 150 ? 4 : 0
    const dt = 1 / 48
    hero.object.position.z += speed * dt
    hero.object.rotation.y += i > 90 && i < 120 ? .034 : 0
    hero.object.updateMatrixWorld(true)
    assert.ok(carry.play(dt, { speed }, i < 144 ? full : empty))
    const obj = carry.prop.object
    near(hero.grip.getWorldPosition(p).distanceTo(obj.position), 0)
    near(zAxis.clone().applyQuaternion(obj.quaternion)
      .dot(yAxis.clone().applyQuaternion(hero.grip.getWorldQuaternion(new THREE.Quaternion()))), 1)
    assert.ok(obj.position.y > .65 && obj.position.y < 1.04)
    const inv = obj.matrixWorld.clone().invert()
    for (const mesh of body) {
      const matrix = inv.clone().multiply(mesh.matrixWorld)
      for (let n = i % 7; n < mesh.geometry.attributes.position.count; n += 7) {
        mesh.getVertexPosition(n, p).applyMatrix4(matrix)
        if (p.y < -.34 || p.y > -.16) continue
        const h = THREE.MathUtils.clamp((p.y + .33) / .159, 0, 1), a = h * (1 - h)
        const factor = Math.hypot(p.x / (.105 + .035 * h + .022 * a), p.z / (.14 + .044 * h + .028 * a))
        clearance = Math.min(clearance, (factor - 1) * .105)
      }
    }
  }
  assert.ok(clearance > 0 && clearance < .2, 'minimum fabric clearance ' + clearance)
  assert.equal(carry.play(.01, { weapon: 'staff' }, full), false)
  assert.equal(carry.prop.object.visible, false)
  for (const m of [{ motion: { action: 'guard' } }, { pose: 'yield' }, { speak: {} }])
    assert.equal(carry.play(.01, m, full), false)
  assert.ok(carry.play(0, {}, full))
  assert.equal(carry.play(0, {}, full, { shown: false }), false)
  const clean = new Actor(library, 'player')
  for (const a of [hero, clean]) a.setPose('staff_attack', .315)
  for (const bone of ['upperarm_r', 'lowerarm_r', 'hand_r', 'grip_r']) {
    const q = a => a.object.getObjectByName(bone).quaternion
    near(q(hero).angleTo(q(clean)), 0, .001)
  }
  carry.release()
  assert.equal(scene.children.length, 1)
  hero.release()
  clean.release()
  return Math.round(clearance * 1000)
}

test('prepared traveller clears the basket in motion and can go straight into a staff attack', available, async t => {
  const library = new Library()
  await readCast(library, 'player')
  t.diagnostic('Early cast sampled clearance in mm ' + sweep(library, true))
  if (library.loaded.get('player').descriptor.clips.carry)
    t.diagnostic('Authored sampled clearance in mm ' + sweep(library, false))
  library.release()
})

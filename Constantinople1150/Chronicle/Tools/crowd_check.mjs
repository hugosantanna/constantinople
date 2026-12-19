/** Resident format, pose and visibility checks. Optional isolated bake name. */
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { gunzipSync } from 'node:zlib'
import * as THREE from 'three'
import { unpackPerson } from '../Engine/crowd.mjs'
import { StreetContact, landmark } from '../Engine/crowd-contact.mjs'
import { residentKind, complexionMap } from '../Engine/crowd-material.mjs'
import { chooseLevel, closeSubject, coverage, nearestLoaded, sightline } from '../Engine/crowd-visibility.mjs'
import { readTakes, writePose } from '../Engine/streets.mjs'

const study = process.argv[2]
if (study) assert.match(study, /^[a-zA-Z0-9][a-zA-Z0-9_.-]{0,58}$/)
const path = study ? 'CrowdStudy/' + study + '/' : ''
const base = new URL('../../../Work/Chronicle/' + path + 'District/', import.meta.url)
function payload(name) {
  const data = gunzipSync(readFileSync(new URL(name + '.gz', base)))
  return data.buffer.slice(data.byteOffset, data.byteOffset + data.byteLength)
}
const { residents, surfaces } = JSON.parse(new TextDecoder().decode(payload('district.json')))
const scene = new THREE.Scene()
const pads = new StreetContact(scene, residents.paths.length, false)
const origin = new THREE.Matrix4().makeRotationY(.33).setPosition(-20, 0, 7)
const point = new THREE.Vector3()
const at = { x: -20, y: 7, z: 0, a: 0 }
const ground = { height: () => 0 }
let meshes = 0, extra = 0, detailed = 0, derived = 0, contacts = 0, vertices = 0, landmarks = 0
for (const [key, rig] of Object.entries(residents.models)) {
  const tracks = readTakes(payload(rig.motion), rig)
  const rows = new Float32Array(2 * rig.joints * 12)
  const start = rows.length / 2
  if (rig.landmarks) {
    for (const action of [0, 1, 2]) for (let f=0; f<16; f++) {
      writePose(rows, start, { rig, action, rest: f/16, gait: f/16, blend: action === 2 ? 1 : 0 }, tracks)
      for (const [label, mark] of Object.entries(rig.landmarks)) {
        landmark(mark, rows, start, origin, point)
        assert.ok(Number.isFinite(point.length()) && point.distanceTo(new THREE.Vector3(-20,0,7)) < 6, key)
        if (label.startsWith('eye')) assert.ok(point.y > .75 && point.y < 2.2, key)
        else assert.ok(point.y > -.18 && point.y < .5, key)
        landmarks++
      }
      pads.clear()
      pads.add(ground, {scale: 1, role: 2}, at, 4, rig.landmarks, rows, start, origin, .8)
      assert.ok(pads.commit() >= 1 && pads.mesh.count <= 3, key)
      assert.ok(pads.mesh.instanceMatrix.array.subarray(0, 16*pads.mesh.count).every(Number.isFinite))
      contacts += pads.mesh.count
    }
  }
  for (const [index, meta] of rig.levels.entries()) {
    const level = { ...meta, fine: index === 0 }
    const buffer = payload(level.path)
    const body = unpackPerson(buffer, rig, level, 2, surfaces)
    const attrs = body.attributes
    assert.equal(body.index.count, 3*level.triangles)
    assert.notEqual(body.index.array.buffer, buffer)
    assert.equal(attrs.aResident.count, 2)
    assert.equal(attrs.aResident.itemSize, 2)
    assert.equal(attrs.aTailor.count, level.vertices)
    const metric = Boolean(level.fine && rig.landmarks && rig.palette.some(i => residentKind(surfaces[i].name) === 1))
    assert.equal(Boolean(attrs.aChart), level.appearance === 5 || metric)
    assert.ok(Object.keys(attrs).length + 4 <= 16, 'Exceeds WebGL 2 attribute budget')
    const raw = new Uint8Array(buffer)
    const kinds = surfaces.map(s => residentKind(s.name))
    let authored = false
    for (let i=0; i<level.vertices; i++) {
      const visibility = attrs.aTailor.getX(i)
      assert.ok(visibility >= 127 && visibility <= 255)
      if (level.appearance) assert.equal(visibility, raw[raw.length-level.vertices+i])
      else assert.equal(visibility, 255)
      assert.equal(attrs.aTailor.getZ(i), kinds[attrs.aSurface.getX(i)])
      if (attrs.aChart) {
        if (!metric) assert.equal(attrs.aTailor.getY(i), raw[40*i+23])
        assert.ok(Number.isFinite(attrs.aChart.getX(i)+attrs.aChart.getY(i)))
        authored ||= attrs.aTailor.getZ(i) === (metric ? 1 : 2) && attrs.aTailor.getY(i) > 128
      }
    }
    vertices += level.vertices
    if (level.appearance) extra++
    if (attrs.aChart) {
      assert.ok(authored, key + ' missing detail mask')
      if (metric) derived++
      else detailed++
    }
    body.dispose()
    if (!index) {
      // An old cache must remain readable without changing the source
      // triangle order or accidentally consuming a malformed postamble.
      const old = buffer.slice(0, raw.length - (level.appearance || 0) * level.vertices)
      const legacy = unpackPerson(old, rig, { ...level, appearance: 0 }, 1, surfaces)
      assert.equal(legacy.attributes.aTailor.getX(0), 255)
      legacy.dispose()
      assert.throws(() => unpackPerson(buffer.slice(0,-1), rig, level, 2, surfaces), /Invalid skin/)
    }
    meshes++
  }
}
pads.clear()
assert.equal(pads.commit(), 0)
assert.equal(pads.mesh.visible, false)
pads.release()
assert.equal(scene.children.length, 0)
if (residents.complexion) {
  assert.equal(extra, meshes)
  assert.ok(landmarks > 0 && contacts > 0 && detailed > 0)
  for (const map of [residents.complexion, residents.complexion.light].filter(Boolean)) {
    const image = complexionMap(payload(map.path), map.size)
    assert.equal(image.image.depth, 3)
    assert.equal(image.image.width, map.size)
    image.dispose()
  }
}
assert.throws(() => complexionMap(new ArrayBuffer(11)), /Invalid resident/)
const p = {near:6, medium:16, low:36}
assert.equal(chooseLevel(p, 6.2, 3, 0), 0)
assert.equal(chooseLevel(p, 5.8, 3, 1), 1)
assert.equal(chooseLevel(p, 5.4, 3, 1), 0)
assert.equal(chooseLevel(p, 18, 3, 1), 2)
assert.equal(chooseLevel(p, 44, 3, 2), 3)
assert.equal(chooseLevel(p, 2, 3, 3), 0)
assert.equal(nearestLoaded([{mesh:1},{},{mesh:2}], 1).mesh, 2)
assert.equal(nearestLoaded([{mesh:1},{}], 1, 1), undefined)
const camera = new THREE.PerspectiveCamera(50, 1, .05, 250)
camera.position.set(0, 1.58, 0)
camera.updateMatrixWorld()
const subject = {x:0,y:-2,z:0,kind:'person',id:'speaker'}
const opacity = (x,y,z=0) => coverage(camera.position, sightline(subject), x,y,z,z+1.81,1)
assert.equal(opacity(0,0), 0)
assert.equal(opacity(0,-1), 0)
assert.ok(opacity(.5,-1) > 0 && opacity(.5,-1) < 1)
assert.equal(opacity(1,-1), 1)
assert.equal(opacity(0,-3), 1)
assert.equal(opacity(0,-1,-3), 1)
assert.equal(sightline({id:'well'}).id, 'zoe')
assert.equal(sightline({id:'milion'}).id, 'stranger')
const first = {enabled:true,x:0,y:-1.2,z:0}
const second = {...first,y:-1.24}
assert.equal(closeSubject([first,second], camera, null, 2.35), first)
assert.equal(closeSubject([first,second], camera, second, 2.35), second)
console.log({meshes, vertices, extra, detailed, derived, landmarks, contacts})

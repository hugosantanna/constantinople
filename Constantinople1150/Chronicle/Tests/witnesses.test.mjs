import { test } from 'node:test'
import assert from 'node:assert/strict'
import * as THREE from 'three'
import { witnesses, witnessShot, present, performance } from '../Engine/witnesses.mjs'
import { storyData } from '../Story/index.mjs'

test('bring out the messenger after either tablet handoff and let him go after the answer', () => {
  const story = { flags: [], ending: null }
  assert.equal(present('well', story), true)
  assert.equal(present('milion', story), false)
  for (const key of ['rope', 'catch']) {
    story.flags = storyData.nodes[key].choices[0].set
    assert.equal(present('milion', story), true)
  }
  story.ending = 'thread'
  assert.equal(present('milion', story), false)
})

test('stage directions leave the examine prompt and next story conversation intact', () => {
  const talk = Object.freeze({ node: 'shutter', gesture: 'talk' })
  assert.equal(performance(talk).gesture, 'cough')
  const caught = Object.freeze({ node: 'catch', prop: 'tablet' })
  assert.equal(performance(caught).prop, null)
  assert.equal(caught.prop, 'tablet')
})

test('the camera follows the evidence with space for the answers and can stay still instead', () => {
  const site = witnesses.well
  const lens = { ...site.lens }
  const actor = { current:'lower_tablet', elapsed: 0, prop: new THREE.Object3D() }
  const target = actor.prop.position
  const cam = new THREE.PerspectiveCamera()
  for (const aspect of [16 / 9, 16 / 10, 390 / 844]) {
    const narrow = aspect < 1
    const still = witnessShot(site, actor, 'rope', narrow, aspect, true)
    for (let k = 0; k <= 80; k++) {
      actor.elapsed = 4.25 * k / 80
      target.set(site.x-.22, site.z + 1.12 - 3.17*k/80, site.y-.54)
      actor.prop.updateMatrixWorld()
      for (const steady of [true,false]) {
        const shot = witnessShot(site, actor, 'rope', narrow, aspect, steady)
        const { lens, yaw, tilt, fov } = shot
        if (steady) assert.deepEqual(shot, still)
        assert.ok(shot.depth > .8 && shot.depth < 6)
        cam.aspect = aspect
        cam.fov = fov
        cam.position.set(lens.x, lens.z, lens.y)
        cam.lookAt(lens.x + Math.cos(yaw), lens.z + Math.tan(tilt), lens.y + Math.sin(yaw))
        cam.updateProjectionMatrix()
        cam.updateMatrixWorld()
        // Reduced motion displays only the held frame.
        const point = (steady ? new THREE.Vector3(-172.19471, .76899, 165.16342) : target.clone()).project(cam)
        if (steady && narrow) assert.ok(Math.abs(point.x) < .04 && point.y > .25 && point.y < .64)
        assert.ok(point.z < 1 && point.z > 0 && Math.abs(point.x) < 1 && Math.abs(point.y) < 1,
          JSON.stringify({point, narrow, steady, k}))
        if (!narrow) assert.ok(point.x < 0)
      }
    }
  }
  assert.deepEqual(site.lens, lens)
})

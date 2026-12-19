import test from 'node:test'
import assert from 'node:assert/strict'
import { Object3D, Quaternion, Vector3 } from 'three'
import { Rod } from '../Engine/release.mjs'

function staff(tilt = .78, ground = () => 0) {
  const pose = dx => ({ p: new Vector3(-20 + dx, 1.12, 9),
    q: new Quaternion().setFromAxisAngle(new Vector3(0,0,1), tilt + dx) })
  return new Rod([[-.02,-.5,-.02],[.02,1.1,.02]], pose(0), pose(-.014), 1/60, ground)
}

test('a falling staff keeps its length and lands on the measured paving', () => {
  const floor = (x,z) => .014 * (x + 20) + .004 * (z - 9)
  for (const tilt of [0,.4,1.2,1.57,2.2]) {
    const body = staff(tilt, floor)
    const obj = new Object3D()
    for (let i = 0; i < 240; i++) {
      body.sample(i / 120, obj)
      const [a,b] = body.ends
      assert.ok(Math.abs(a.p.distanceTo(b.p) - 1.6) < .0003)
      for (const end of [a,b]) assert.ok(end.p.y >= floor(end.p.x,end.p.z) + .0199)
      assert.ok(Math.abs(obj.quaternion.length() - 1) < .00001)
    }
    assert.ok(body.firstImpact > .2 && body.firstImpact < .72)
    for (const {p,v} of body.ends) {
      assert.ok(p.y - floor(p.x,p.z) < .022)
      assert.ok(v.length() < .026)
    }
  }
})

test('seeking, stepping and a low frame rate agree at the same time', () => {
  const body = staff()
  const obj = new Object3D()
  body.sample(1.06, obj)
  const expected = [obj.position.clone(), obj.quaternion.clone(), body.firstImpact]
  assert.ok(body.sample(.1, obj) === null)
  for (let i = 0; i < 11; i++) body.sample(.1*i, obj)
  body.sample(1.06, obj)
  assert.ok(expected[0].equals(obj.position))
  assert.ok(expected[1].equals(obj.quaternion))
  assert.equal(body.firstImpact, expected[2])
})

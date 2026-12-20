import {test} from 'node:test'
import assert from 'node:assert/strict'
import {lidChange} from '../Engine/attention.mjs'

const radians=n=>Math.PI*n/180
test('a complete blink or an unchanged gaze leaves the authored pose intact',()=>{
  for (let angle=-14;angle<=14;angle+=.5) {
    const p=radians(angle)
    assert.equal(Math.abs(lidChange(p,-p,radians(34))),0)
    assert.equal(Math.abs(lidChange(p,p,radians(12))),0)
  }
})
test('the upper lid changes direction once and never passes its open limit',()=>{
  const start=radians(6*.78)
  const end=start+lidChange(radians(6),radians(10),start)
  assert.ok(Math.abs(end-radians(7.8))<1e-8)
  assert.ok(Math.abs(end+lidChange(radians(10),radians(6),end)-start)<1e-8)
  for (const open of [0,1,5,11,29,33]) {
    const a=radians(open)
    const up=lidChange(0,radians(-13),a)
    const down=lidChange(0,radians(8),a)
    assert.ok(up<0 && a+up>=radians(-.68)-1e-12)
    assert.ok(down>0 && a+down<radians(34))
  }
})

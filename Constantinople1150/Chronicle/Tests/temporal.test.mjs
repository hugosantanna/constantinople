import { test } from 'node:test'
import assert from 'node:assert/strict'
import * as THREE from 'three'
import { temporalMode } from '../Engine/temporal.mjs'
import { ActorMotion } from '../Engine/temporal-actors.mjs'
import { Finish } from '../Engine/finish.mjs'

function stage(enabled = true) {
  const renderer = {
    extensions:{has:() => true}, capabilities:{maxSamples:4},
    shadowMap:{autoUpdate:true}, toneMappingExposure:1,
    target:null, width:640, height:360, log:[], clear:new THREE.Color(0x363442), alpha:.83,
    getDrawingBufferSize(size) { return size.set(this.width,this.height) },
    setRenderTarget(target) { this.target=target },
    getClearAlpha() { return this.alpha },
    getClearColor(c) { return c.copy(this.clear) },
    setClearColor(c,a) { this.clear.set(c); this.alpha=a },
    render(scene,c) {
      if (c.isPerspectiveCamera) {
        this.log.push([c.projectionMatrix.elements[8],c.projectionMatrix.elements[9],this.shadowMap.autoUpdate])
        if (this.log.length===this.fail) throw Error('interrupted')
      }
    }
  }
  const f = new Finish(renderer,enabled)
  const s = new THREE.Scene()
  const c = new THREE.PerspectiveCamera(50,640/360,.052,395)
  return {r:renderer,s,c,f}
}

test('history is opt-in, unavailable on Light, and absent on a regular High frame', () => {
  for (const text of ['', 'temporal', 'temporal=still', 'temporal=tripod', 'temporal=on']) {
    assert.equal(temporalMode(true,new URLSearchParams(text)),'off')
  }
  const request = new URLSearchParams('temporal=motion')
  assert.equal(temporalMode(false,request),'off')
  assert.equal(temporalMode(true,request),'motion')
  for (const enabled of [false,true]) {
    const {s,c,f,r} = stage(enabled)
    f.render(s,c,enabled ? undefined : {sampling:'motion'})
    assert.equal(r.log.length,1)
    assert.equal(f.temporal,undefined)
    if (enabled) assert.equal(f.grade.uniforms.source.value,f.hdr.texture)
    f.release()
  }
})

test('cuts, diagnostics, lens changes, time gaps and re-entry use the exact current source', () => {
  const {r,s,c,f} = stage()
  f.temporalMode = 'motion'
  let cut = 'wide'
  const draw = (camera=c) => f.render(s,camera,{cut})
  const source = f.grade.uniforms.source
  draw()
  assert.equal(source.value,f.hdr.texture)
  assert.equal(f.temporal.frames,1)
  f.temporal.delay = 5000
  c.translateX(.006)
  draw()
  assert.equal(f.temporal.frames,2)
  assert.equal(source.value,f.temporal.pair[0].texture)
  assert.ok(f.temporal.inputs.confidence.value>0)
  for (const [reason,change] of [
    ['move',() => c.translateX(1)],
    ['turn',() => c.rotateY(.16)],
    ['lens',() => {c.fov=44; c.updateProjectionMatrix()}],
    ['shift',() => c.setViewOffset(640,360,130,0,640,360)],
    ['cut',() => {cut='portrait'}],
    ['exposure',() => {r.toneMappingExposure=2}],
    ['pause',() => {f.temporal.last=-6000}],
    ['size',() => {r.width=750}]
  ]) {
    change()
    draw()
    assert.equal(f.temporal.reason,reason)
    assert.equal(f.temporal.frames,1)
    assert.equal(source.value,f.hdr.texture)
    assert.equal(f.temporal.inputs.confidence.value,0)
    draw()
    assert.equal(f.temporal.frames,2)
  }
  draw(c.clone())
  assert.equal(f.temporal.reason,'scene')
  f.preview('limits')
  draw()
  assert.equal(source.value,f.hdr.texture)
  assert.equal(f.temporal.frames,0)
  f.preview()
  draw()
  assert.equal(f.temporal.reason,'diagnostic')
  f.render(s,c,{sampling:'off'})
  assert.equal(f.temporal.frames,0)
  draw()
  assert.equal(f.temporal.reason,'off')
  f.resetTemporal('seek')
  draw()
  assert.equal(f.temporal.reason,'seek')
  assert.equal(r.target,null)
  f.release()
})

test('tripod reuses shadows, restores the projection and leaves a centre depth sample', () => {
  const {r,s,c,f} = stage()
  c.setViewOffset(640,360,8,2,640,360)
  const p = c.projectionMatrix.clone(), inv = c.projectionMatrixInverse.clone()
  let captures = 0
  f.render(s,c,{sampling:'tripod',baseline() {
    captures++
    assert.equal(f.grade.uniforms.source.value,f.hdr.texture)
    assert.equal(f.grade.uniforms.antialias.value,f.settings.antialias)
  }})
  assert.equal(captures,1)
  assert.equal(r.log.length,9)
  assert.equal(new Set(r.log.map(x=>x.slice(0,2).join(' '))).size,9)
  assert.deepEqual(r.log.at(-1),[p.elements[8],p.elements[9],false])
  assert.deepEqual(r.log.map(x=>x[2]),[true,...Array(8).fill(false)])
  assert.ok(r.shadowMap.autoUpdate)
  assert.ok(c.projectionMatrix.equals(p))
  assert.ok(c.projectionMatrixInverse.equals(inv))
  assert.equal(f.temporal.frames,0)
  assert.ok(f.grade.uniforms.source.value!==f.hdr.texture)
  assert.equal(f.grade.uniforms.depth.value,f.hdr.depthTexture)
  r.fail = 13
  assert.throws(() => f.render(s,c,{sampling:'tripod'}),/interrupted/)
  assert.ok(c.projectionMatrix.equals(p))
  assert.ok(c.projectionMatrixInverse.equals(inv))
  assert.ok(r.shadowMap.autoUpdate)
  f.render(s,c,{sampling:'motion'})
  assert.equal(f.grade.uniforms.source.value,f.hdr.texture)
  assert.equal(f.grade.uniforms.antialias.value,f.settings.antialias)
  f.release()
})

test('one bone snapshot per rig, no stale vectors after disappearance, cut, or distant movement', () => {
  const {r,s,c,f} = stage()
  const a = new ActorMotion()
  const bone = new THREE.Bone()
  bone.position.set(0,0,-2)
  bone.updateMatrixWorld()
  const rig = new THREE.Skeleton([bone])
  rig.computeBoneTexture()
  const mat = new THREE.MeshStandardMaterial()
  for (let i=0;i<2;i++) {
    const part = new THREE.SkinnedMesh(new THREE.BufferGeometry(),mat)
    part.bind(rig)
    s.add(part)
  }
  const clear = r.clear.clone(), alpha = r.alpha
  const draw = (cut=false) => a.render(r,s,c,640,360,cut)
  assert.equal(draw(),null)
  assert.equal(a.rows.size,2)
  assert.equal(a.snapshots.size,1)
  const pose = a.snapshots.get(rig).texture
  rig.boneTexture.image.data[0] = .25
  assert.notEqual(pose.image.data[0],.25)
  assert.equal(draw(),a.target.texture)
  assert.equal(a.draws,2)
  assert.equal(pose.image.data[0],.25)
  assert.ok(r.clear.equals(clear))
  assert.equal(r.alpha,alpha)
  const twin = rig.clone()
  twin.computeBoneTexture()
  s.children[1].skeleton = twin
  twin.boneTexture.image.data[0] = .72
  draw()
  assert.equal(a.snapshots.size,1)
  assert.equal(a.draws,1)
  assert.ok(Math.abs(pose.image.data[0]-.72)<1e-5)
  draw()
  assert.equal(a.draws,2)
  const different = new THREE.Skeleton([bone],[new THREE.Matrix4().makeTranslation(0,.2,0)])
  different.computeBoneTexture()
  s.children[1].skeleton = different
  draw()
  assert.equal(a.snapshots.size,2)
  assert.equal(a.draws,1)
  assert.equal(draw(true),null)
  s.visible=false
  assert.equal(draw(),null)
  assert.equal(a.rows.size,0)
  assert.equal(a.snapshots.size,0)
  s.visible=true
  assert.equal(draw(),null)
  assert.equal(draw(),a.target.texture)
  bone.position.z=-12
  bone.updateMatrixWorld()
  assert.equal(draw(),null)
  a.release()
  assert.equal(a.scene.children.length,0)
  rig.dispose()
  twin.dispose()
  different.dispose()
  mat.dispose()
  f.release()
})

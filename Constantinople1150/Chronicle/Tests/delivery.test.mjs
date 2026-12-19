import { test } from 'node:test'
import assert from 'node:assert/strict'
import * as THREE from 'three'
import { storyData } from '../Story/index.mjs'
import { direction, directionDefaults, gestureAt, readDirection, readPart, writePart } from '../Engine/delivery.mjs'
import { Actor } from '../Engine/actors.mjs'

const row = { node:'oven', ...storyData.nodes.oven }
const clips = { idle: { seconds:5.8, loop:true }, talk:{ seconds:4.6, loop:true },
  point:{ seconds:1.65 }, show_loaf:{ seconds:2.4, hold:1.2 }, lower_tablet:{ seconds:4.8, hold:4.25, line:{} } }

test('each translation has a finite reading, then the cast listens without repeating a phrase', () => {
  for (const [node,line] of Object.entries(storyData.nodes)) for (const lang of ['en','pt']) {
    const part = writePart(line.speaker, { ...line, node }, lang)
    assert.ok(part.phrases.length && part.syllables.length)
    assert.ok(part.end > 1 && part.end < 24)
    assert.ok(part.syllables.every(({peak}, i, all) => peak > (all[i - 1]?.peak || 0)))
    const t = part.end + 2
    const heard = readPart(part, t)
    assert.equal(heard.jaw, 0)
    assert.equal(heard.voice, 0)
    assert.equal(heard.listening, 1)
    assert.equal(heard.look, 0)
    for (let s=0;s<t;s+=1/24) {
      const r = readPart(part,s)
      assert.ok(Object.values(r).every(Number.isFinite))
      for (const field of ['jaw','voice','look','contact','follow','tongueLift']) assert.ok(r[field] >= 0 && r[field] <= 1)
      assert.ok(r.rounding >= -.26 && r.rounding <= .88)
      if (r.jaw === 0) assert.equal(Math.abs(r.rounding) + r.tongueLift, 0)
    }
  }
})

test('visible vowel and consonant shapes blend independently of the head and spoken language', () => {
  const take = (text, lang) => writePart('anna', { text }, lang)
  for (const lang of ['en','pt']) {
    const [open, pursed, spread, shut, lifted] = ['a','o','i','pa','ta'].map(word => take(word, lang))
    const mark = (part, dt = 0) => {
      const { peak, width } = part.syllables[0]
      return readPart(part, peak + width * dt)
    }
    assert.equal(mark(open).rounding, 0)
    assert.ok(mark(pursed).rounding > .6)
    assert.ok(mark(spread).rounding < -.12)
    assert.ok(mark(lifted,-.32).tongueLift > .98)
    assert.ok(mark(shut,-.92).jaw < .01)
    assert.ok(mark(shut).jaw > .5)
  }
  const eu = take('meu','pt')
  const { peak, width } = eu.syllables[0]
  assert.ok(readPart(eu,peak + width*.23).rounding > readPart(eu,peak - width*.23).rounding)
})

test('questions lift before the following phrase, with closed lips during the pause', () => {
  const en = writePart('anna',row)
  const pt = writePart('anna',row,'pt')
  assert.equal(en.phrases[0].text,'Hear that crackle?')
  assert.equal(pt.phrases[0].text,'Ouviu o estalo?')
  assert.ok(Math.abs(en.end-pt.end) > .5)
  for (const part of [en,pt]) {
    const [a,b] = part.phrases
    assert.ok(readPart(part,a.end).nod < 0)
    assert.equal(readPart(part,(a.end+b.start)*.5).jaw,0)
    assert.equal(readPart(part,.54).look,1)
    assert.ok(readPart(part,.31).look > readPart(part,.31).follow)
    assert.ok(Math.abs(readPart(part,a.end,true).nod) < Math.abs(readPart(part,a.end).nod))
  }
  assert.equal(readPart(writePart('zoe', { ...row, node:'catch' }), .6).look, 0)
})

test('shared takes constrain numeric controls and ignore arbitrary input', () => {
  assert.deepEqual(readDirection(new URLSearchParams('tempo=NaN&emphasis=abc&attention=0x1&contact=-1')), directionDefaults)
  assert.deepEqual(direction({ contact:2,tempo:-40,attention:0,emphasis:1.4,private:0 }),
    { contact:1, tempo:.72, attention:0, emphasis:1.35 })
  const pure = writePart('anna', row)
  const fast = writePart('anna', row, 'en', readDirection(new URLSearchParams('tempo=1.26')))
  assert.ok(fast.end < pure.end)
  assert.equal(gestureAt(clips,'point',1,8).name,'point')
  assert.equal(gestureAt(clips,'point',3,8).name,'talk')
  assert.equal(gestureAt(clips,'point',6,8).name,'idle')
  assert.equal(gestureAt(clips,'talk',2,1).name,'idle')
  assert.equal(gestureAt(clips,'idle',0,1).seconds,0)
  assert.equal(gestureAt(clips,'lower_tablet',0,8,true).seconds,4.25)
  assert.ok(Math.abs(gestureAt(clips,'show_loaf',50,9).seconds-1.2) < .13)
})

function speaker() {
  const root = new THREE.Group()
  function joint(parent,name,x = 0) {
    const child = new THREE.Bone()
    child.name = name
    child.position.x = x
    parent.add(child)
    return child
  }
  const head = joint(joint(root,'neck_01'),'head')
  joint(head,'eyes')
  joint(head,'chin')
  for (const [side,x] of [['l',.03],['r',-.03]]) {
    joint(head,'globe_'+side,x)
    joint(head,'lid_'+side,x)
  }
  joint(root,'item').position.set(.05,-.44,.54)
  const animations = Object.entries(clips).map(([name, {seconds}]) => new THREE.AnimationClip(name,seconds,[
    new THREE.QuaternionKeyframeTrack('head.quaternion',[0,seconds],[0,0,0,1, 0,0,0,1]),
    new THREE.VectorKeyframeTrack('lid_l.position',[0,1,seconds],[.03,0,0,.03,0,.00132,.03,0,0]),
    new THREE.QuaternionKeyframeTrack('lid_l.quaternion',[0,1,seconds],[0,0,0,1, Math.sin(.30),0,0,Math.cos(.30),0,0,0,1])
  ]))
  const lib = { loaded:new Map([['anna',{ descriptor:{height:1.63,clips}, animations }],['loaf',{}]]),
    copy:id=>id==='anna'?root:new THREE.Group() }
  return new Actor(lib,'anna')
}

test('a held prop is invariant under gaze, full lid closure travels, and paused frames never accumulate offsets', () => {
  const a = speaker()
  const listener = new THREE.Vector3(.12,.04,1.6)
  const options = { speak:row, listener, take:1 }
  const position = () => a.prop.getWorldPosition(new THREE.Vector3())
  const pose = () => a.attention.fields.map(({target}) => target.toArray())
  a.play(0,options)
  const start = pose(), hand = position()
  assert.ok(a.attention.lids[0].position.z >= .00131)
  assert.ok(a.attention.lids[0].quaternion.x > .295)
  for(let i=0;i<120;i++) a.play(0, options)
  assert.deepEqual(pose(),start)
  a.play(0,{ ...options,take:3 })
  a.play(0,options)
  assert.deepEqual(pose(),start)
  a.play(0,{ ...options,raw:true })
  assert.ok(position().distanceTo(hand) < 1e-9)
  assert.notDeepEqual(pose(),start)
  a.play(0,options)
  a.play(.07)
  assert.equal(a.line,null)
  assert.ok(a.lowering)
  a.play(1)
  assert.equal(a.current,'idle')
  assert.equal(a.prop,null)
  a.release()
})

test('a line can change language, receive a second reply, and end without a second lift', () => {
  const a = speaker()
  a.play(1.7,{ speak:row })
  const before = a.part.end
  a.play(.1,{ speak:row, lang:'pt' })
  assert.equal(a.lineTime, .1)
  assert.ok(a.part.end > before)
  assert.ok(a.elapsed >= 1.79)
  a.play(.02,{ speak:{ ...row,node:'counter' }, lang:'pt' })
  assert.equal(a.line,'counter')
  assert.equal(a.lineTime,.02)
  assert.ok(a.elapsed > 1.81)
  a.release()
})

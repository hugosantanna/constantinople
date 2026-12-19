// Measure the exported skeleton without creating GPU textures. The browser
// review checks the skin, hands, cord and light with the complete GLBs.
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'
import { fileURLToPath } from 'node:url'
import * as THREE from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { Actor } from '../Engine/actors.mjs'
import { performance as witness, witnesses } from '../Engine/witnesses.mjs'
import { storyData } from '../Story/index.mjs'

const dir = process.argv[2] ? resolve(process.argv[2]) : fileURLToPath(new URL('../../../Work/Characters/', import.meta.url))
const manifest = JSON.parse(readFileSync(resolve(dir,'manifest.json'))).assets
const point = o => o.getWorldPosition(new THREE.Vector3())
const forward = o => o.getWorldDirection(new THREE.Vector3())
const angle = (a,b) => THREE.MathUtils.radToDeg(a.angleTo(b))

async function skeleton(id) {
  const descriptor = manifest[id]
  const bytes = readFileSync(resolve(dir,descriptor.file))
  const end = 20 + bytes.readUInt32LE(12)
  const json = JSON.parse(bytes.toString('utf8',20,end))
  for (const key of ['meshes','materials','textures','images','samplers','skins','extensions','extensionsRequired','extensionsUsed'])
    delete json[key]
  for (const n of json.nodes) { delete n.mesh; delete n.skin }
  const text = Buffer.from(JSON.stringify(json),'utf8')
  assert.ok(text.length <= end - 20)
  bytes.fill(32,20,end)
  text.copy(bytes,20)
  const gltf = await new GLTFLoader().parseAsync(bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),'')
  const loaded = new Map([[id,{...gltf,descriptor}]])
  for (const [name,item] of Object.entries(manifest))
    if (!['actor','view','fitting'].includes(item.kind)) loaded.set(name,{ scene:new THREE.Group() })
  return { loaded, copy(name) { return loaded.get(name).scene.clone() } }
}

function orientation(actor, at) {
  return Math.max(...actor.attention.globes.map(ball => angle(forward(ball),at.clone().sub(point(ball)))))
}

const marks = { anna:'oven', irene:'loom', leon:'staff', well:'message', milion:'proof' }
let deliveries = 0, inspected = 0, maxGap = 0
for (const [site,key] of Object.entries(marks)) {
  const row = witnesses[site], id = row?.id || site
  const lib = await skeleton(id)
  const actor = new Actor(lib,id)
  const listener = row ? new THREE.Vector3(0,row.lens.z-row.z,Math.hypot(row.lens.x-row.x,row.lens.y-row.y)) :
    new THREE.Vector3(0,actor.actor.height-.155,1.68)
  let maxTurn = 0, eye = 0, item = null, previous
  const speak = witness({ ...storyData.nodes[key], node:key })
  for (let i=1; i<=180; i++) {
    actor.play(1/60,{ speak,listener })
    const head = forward(actor.attention.head)
    if (previous) maxTurn = Math.max(maxTurn,angle(head,previous)*60)
    previous = head
    if (i===72 && actor.cue.look && actor.prop)
      item=orientation(actor,point(actor.prop).add(new THREE.Vector3(0,.045,0)))
    if (i===130) eye=orientation(actor,listener)
  }
  console.log(id, 'peak head speed', maxTurn.toFixed(2), 'deg/s, gaze error in degrees, listener',eye.toFixed(2),
    'article',item===null?'—':item.toFixed(2))
  assert.ok(maxTurn<225 && eye<2 && (item===null || item<7))
  if (key==='oven') assert.ok(item!==null)
  for (const [node,line] of Object.entries(storyData.nodes)) {
    if (line.speaker!==site) continue
    const speak=witness({...line,node})
    for (const lang of ['en','pt']) {
      for (const take of [.12,1.1,1.8,4.65,8.1,24]) {
        actor.play(0,{speak,listener,take,lang})
        const pose = actor.attention.fields.map(({target})=>target.toArray())
        assert.ok(pose.flat().every(Number.isFinite))
        const { chin, upper, lower, tongue, k } = actor.attention
        if (upper && lower && tongue && actor.current !== 'cough') {
          const mm = .001*k
          const gap = (upper.position.y - lower.position.y - chin.position.y) / mm
          assert.ok(gap >= -.00001 && gap <= 8.82001, id + ' lip gap ' + gap)
          assert.ok(Math.abs(upper.position.z/mm - 2.83*actor.cue.rounding) < .00001)
          assert.ok(Math.abs(tongue.position.y/mm - 1.72*actor.cue.tongueLift) < .00001)
          if (!actor.cue.jaw) assert.ok(Math.abs(gap) < .00001)
          inspected++
          maxGap = Math.max(maxGap, gap)
        }
        const wrist=point(actor.grip)
        const prop=actor.prop && point(actor.prop)
        actor.play(0,{speak,listener,take,lang,raw:true})
        assert.ok(wrist.distanceTo(point(actor.grip)) < 1e-6)
        if (prop) assert.ok(prop.distanceTo(point(actor.prop)) < 1e-6)
        actor.play(0,{speak,listener,take,lang})
        const again = actor.attention.fields.map(({target})=>target.toArray())
        assert.ok(again.every((r,i)=>r.every((n,j)=>Math.abs(n-pose[i][j])<.000001)), node)
      }
      assert.equal(actor.cue.jaw,0)
      assert.equal(actor.cue.listening,1)
      deliveries++
    }
  }
  actor.release()
}
assert.equal(deliveries,Object.keys(storyData.nodes).length*2)
if (inspected) {
  assert.ok(maxGap > 5)
  console.log(inspected, 'lip and tongue samples, maximum aperture', maxGap.toFixed(2), 'mm at unit scale.')
}
console.log(deliveries,'readings, six marks per line. Wrist and prop unchanged. Pose repeated after toggling direction.')

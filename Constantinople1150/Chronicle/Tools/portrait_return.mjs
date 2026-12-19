import * as THREE from 'three'

const round = v => Math.round(v*10000)/10000
const vector = v => v.toArray().map(round)

function inventory(gl, programs) {
  const samplers = new Set([gl.SAMPLER_2D,gl.SAMPLER_2D_SHADOW,gl.SAMPLER_3D,gl.SAMPLER_CUBE,
    gl.SAMPLER_CUBE_SHADOW,gl.SAMPLER_2D_ARRAY,gl.SAMPLER_2D_ARRAY_SHADOW])
  let count = 0, peak = 0
  for (const {program} of programs) {
    const n = gl.getProgramParameter(program,gl.ACTIVE_UNIFORMS)
    let total = 0, district = false
    for (let i=0; i<n; i++) {
      const uniform = gl.getActiveUniform(program,i)
      if (uniform.name === 'portraitSky') district = true
      if (samplers.has(uniform.type)) total += uniform.size
    }
    if (district) {
      count++
      peak = Math.max(peak,total)
    }
  }
  // All active samplers including bone textures. This is a conservative
  // upper bound for the fragment stage in this fixture.
  return { count, peak, limit:gl.getParameter(gl.MAX_TEXTURE_IMAGE_UNITS) }
}

function subjects(stage,w,h) {
  const {camera,cast} = stage
  const records = {}
  for (const [id,actor] of Object.entries(cast.actors)) {
    if (!actor?.object?.visible || !actor.eyes) continue
    const eye = actor.eyes.getWorldPosition(new THREE.Vector3())
    const dist = eye.distanceTo(camera.position)
    const p = eye.clone().project(camera)
    if (dist>14 || Math.max(Math.abs(p.x),Math.abs(p.y),Math.abs(p.z))>1) continue
    records[id] = {
      eye:vector(eye), at:[w*(p.x+1)*.5,h*(1-p.y)*.5,p.z].map(round),
      distance:round(dist), pixels:round(.17*camera.projectionMatrix.elements[5]*h/(2*dist)),
      garment:stage.portraits.outdoors.slots.get(id)?.water.value.toArray().map(round)
    }
  }
  return records
}

// The classic shader shares all textures, wet history and baked sky.
// Timings use a fresh copy on each side, putting both after the same
// district geometry in the opaque sort. The return copy is first checked
// against the production material. Never time setup or material swaps.
function alternate(stage,timing) {
  const u = stage.portraits.returnLight
  const copies = new Map(), meshes = []
  function duplicate(m) {
    const copy = m.clone()
    copy.customProgramCacheKey = m.customProgramCacheKey
    copy.onBeforeCompile = m.onBeforeCompile
    return copy
  }
  function visit(node) {
    const m = node.material
    if (!node.isSkinnedMesh || !m?.isMaterial || !m.customProgramCacheKey().endsWith('-district')) return
    meshes.push([node,m])
  }
  stage.scene.traverseVisible(visit)
  if (stage.cast.showHands) stage.cast.hands.traverseVisible(visit)
  // Opaque draw order includes material IDs. Preserve the relative order
  // of layered meshes, especially the hairline on the skin.
  for (const row of meshes.sort((a,b)=>a[1].id-b[1].id)) {
    const m = row[1]
    if (!copies.has(m)) copies.set(m,timing ? [duplicate(m),duplicate(m)] : [duplicate(m)])
    row.push(...copies.get(m))
  }
  if (u && !meshes.length) throw Error('Expected at least one visible actor with baked sky access')
  function choose(mode) {
    const classic = mode === 'base'
    stage.portraits.returnLight = classic ? null : u
    if (u) u.portraitGain.value = mode === 'zero' ? 0 : 1
    for (const [node,m,base,copy] of meshes) node.material = classic ? base : mode === 'copy' ? copy : m
  }
  function release() {
    choose('return')
    for (const set of copies.values()) for (const copy of set) copy.dispose()
  }
  return {choose,release,meshes:meshes.length}
}

export async function compare({name,hour,weather,practice,steps,zoom,focus,node,first,classic}) {
  const stage = practice ? window.chronicle.stage : window.blocking.stage
  const {renderer:r,finish:f,camera:c,lighting:l,rain,scene} = stage
  if (!practice) {
    await rain.set(weather)
    rain.clock.paused = true
    await window.shot(name,{node,hour,time:.58,attack:'light',first})
  }
  if (!!stage.portraits.returnLight === classic) throw Error('Unexpected return light mode')
  if (zoom) {
    const actor = stage.cast.actors[focus || (practice ? 'leon' : name)]
    if (!actor?.eyes) throw Error('Choose an actor to focus on')
    c.lookAt(actor.eyes.getWorldPosition(new THREE.Vector3()))
    c.fov = zoom
    c.updateProjectionMatrix()
    f.tune({aperture:0})
  }
  c.updateMatrixWorld()
  const gl = r.getContext(), w = gl.drawingBufferWidth, h = gl.drawingBufferHeight
  const u = l.uniforms, images = {}, metrics = {}, samples = []
  const info = {w,h, subjects:subjects(stage,w,h), camera:vector(c.position), exposure:r.toneMappingExposure,
    day:vector(u.air), sun:vector(u.sun), circuit:vector(u.circuits), wet:rain.clock.current.wetness}
  const pixel = new Uint8Array(4), previous = r.info.autoReset
  const pair = alternate(stage,steps>0)
  info.meshes = pair.meshes
  r.info.autoReset = false
  function draw(mode,capture) {
    pair.choose(mode)
    r.info.reset()
    const start = performance.now()
    f.render(scene,c)
    stage.cast.renderArms(r,c,l)
    gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,pixel)
    const elapsed = performance.now()-start
    if (capture) {
      images[mode] = r.domElement.toDataURL('image/png').split(',')[1]
      metrics[mode] = {calls:r.info.render.calls,triangles:r.info.render.triangles}
    }
    return elapsed
  }
  try {
    // Warm both paths before capturing. Async uploads and shader setup
    // must have completed before the first comparison.
    if (!classic) draw('return',false)
    draw('base',false)
    for (const mode of classic ? ['base'] : ['base','return','zero','repeat']) draw(mode,true)
    if (steps && !classic) draw('copy',true)
    info.samplers = inventory(gl,r.info.programs)
    if (steps && !classic) {
      for (let i=-12; i<steps; i++) {
        const frame = {}
        for (const mode of i%2 ? ['return','base'] : ['base','return']) {
          frame[mode] = draw(mode === 'return' ? 'copy' : mode,false)
        }
        if (i>=0) samples.push(frame)
      }
    }
    info.error = gl.getError()
    return {images,metrics,info,samples}
  } finally {
    pair.release()
    r.info.autoReset = previous
  }
}

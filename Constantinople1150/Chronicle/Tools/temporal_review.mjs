import * as THREE from 'three'
import { Finish } from '../Engine/finish.mjs'

const round = x => Math.round(x*10000)/10000
const mean = list => list.reduce((a,v) => a+v,0)/list.length
const quantile = (list,p) => list.slice().sort((a,b)=>a-b)[Math.floor((list.length-1)*p)]
const encode = r => r.domElement.toDataURL('image/png').split(',')[1]
const tick = () => new Promise(done => requestAnimationFrame(done))

function read(gl,w,h) {
  const bytes = new Uint8Array(w*h*4), luma = new Float32Array(w*h)
  gl.readPixels(0,0,w,h,gl.RGBA,gl.UNSIGNED_BYTE,bytes)
  for (let i=0; i<luma.length; i++) {
    const j = 4*i
    luma[i] = .2126*bytes[j] + .7152*bytes[j+1] + .0722*bytes[j+2]
  }
  return luma
}

// Temporal error uses the change of the signed error from the reference.
// Ordinary change of the frame itself would reward smearing and long trails.
class Metrics {
  constructor() {
    this.n = this.sum = this.squares = this.edges = this.edgeError = this.energy = this.reference = 0
    this.delta = this.deltaPixels = this.moves = this.motion = this.trail = this.outliers = 0
    this.peaks = []
  }

  add(w,h,image,truth,old,prior,eyes) {
    let peak = 0, target = 0
    for (let y=3; y<h-3; y++) for (let x=3; x<w-3; x++) {
      const i = y*w+x
      const error = image[i]-truth[i], absolute = Math.abs(error)
      this.n++
      this.sum += absolute
      this.squares += error*error
      const gradient = Math.abs(truth[i+1]-truth[i-1])+Math.abs(truth[i-w]-truth[i+w])
      if (gradient>23) {
        this.edges++
        this.edgeError += absolute
        this.energy += Math.abs(image[i+1]-image[i-1])+Math.abs(image[i-w]-image[i+w])
        this.reference += gradient
      }
      if (prior) {
        this.delta += Math.abs(error-(old[i]-prior[i]))
        this.deltaPixels++
        const movement = truth[i]-prior[i]
        if (Math.abs(movement)>14) {
          this.moves++
          this.motion += absolute
          if (absolute>20) {
            this.outliers++
            if (error*movement<0) this.trail++
          }
        }
      }
      if (eyes && Math.abs(Math.abs(x/w-.5)-.097)<.022 && Math.abs(y/h-eyes)<.028) {
        peak = Math.max(peak,image[i])
        target = Math.max(target,truth[i])
      }
    }
    if (eyes) this.peaks.push([peak,target])
  }

  result() {
    const result = {
      mae:round(this.sum/this.n), rms:round(Math.sqrt(this.squares/this.n)),
      edge:round(this.edgeError/Math.max(1,this.edges)), energy:round(this.energy/Math.max(1,this.reference)),
      delta:round(this.delta/Math.max(1,this.deltaPixels)), moves:this.moves,
      movingError:round(this.motion/Math.max(1,this.moves)),
      outliers:round(this.outliers/Math.max(1,this.moves)), trail:round(this.trail/Math.max(1,this.moves))
    }
    if (this.peaks.length) {
      result.catchlight = round(mean(this.peaks.map(p=>p[0])))
      result.referencePeak = round(mean(this.peaks.map(p=>p[1])))
    }
    return result
  }
}

async function quality(stage,trial,name,steps) {
  const {camera:c,renderer:r,scene,finish:base} = stage
  const gl = r.getContext(), w = gl.drawingBufferWidth, h = gl.drawingBufferHeight
  const {game,state} = window.blocking
  const target = new THREE.Vector3()
  const iris = trial === 'eyes'
  if (iris) stage.cast.actors[name].eyes.getWorldPosition(target)
  const method = trial === 'tripod' ? 'tripod' : 'motion'
  const reference = method === 'motion' ? 'tripod' : 'reference'
  const previous = new Metrics(), resolved = new Metrics()
  const images = {}, cuts = {}
  const candidate = new Finish(r,true)
  const shadows = r.shadowMap.autoUpdate
  let prior = {}, draws = 0
  const originalMode = base.temporalMode
  try {
    // Keep the test camera, clocks, animation, light, depth and pose shared.
    // A second Finish holds independent history across the reference draws.
    base.temporalMode = 'off'
    for (let i=0; i<steps; i++) {
      if (iris || trial === 'action' || trial === 'mixed') {
        game.step(1/30)
        stage.paint(game,1/30,state)
        if (iris) {
          c.fov = 6.8
          c.lookAt(target)
          c.setViewOffset(w,h,.17*i,0,w,h)
          base.tune({aperture:0})
        } else if (trial === 'mixed') c.setViewOffset(w,h,.71*i,0,w,h)
      } else if (trial === 'walk') {
        c.translateX(.0297)
        c.rotateY(.0066)
      } else if (trial === 'turn' || trial === 'whip') {
        const angle = (trial==='turn' ? 5.7 : 8.3)*Math.PI/180
        c.rotateY(i<steps/2 ? angle : -angle)
      } else if (trial === 'tripod') c.setViewOffset(w,h,.29*i,0,w,h)
      c.updateMatrixWorld()
      const frame = {}
      const keep = i === steps-1 || i === Math.floor(steps/2)
      const save = label => {
        frame[label] = read(gl,w,h)
        if (keep) images[label+'-'+i] = encode(r)
      }
      candidate.tune(base.settings)
      candidate.render(scene,c,{sampling:method,baseline:() => save('base')})
      // The offline reference renders nine extra full frames. Exclude that
      // artificial pause only here. The cut trial checks the real timeout.
      candidate.temporal.delay = 5000
      save(method)
      const reason = candidate.temporal.reason
      if (i>0 && reason && method==='motion') cuts[reason] = (cuts[reason]||0)+1
      draws = Math.max(draws,candidate.temporal.bodies.draws||0)
      r.shadowMap.autoUpdate = false
      base.render(scene,c,{sampling:reference})
      save(reference)
      r.shadowMap.autoUpdate = shadows
      if (i>1 || method === 'tripod') {
        const eyes = iris ? (name==='anna' ? .43 : .485) : 0
        previous.add(w,h,frame.base,frame[reference],prior.base,prior[reference],eyes)
        resolved.add(w,h,frame[method],frame[reference],prior[method],prior[reference],eyes)
      }
      prior = frame
      await tick()
    }
  } finally {
    base.temporalMode = originalMode
    base.resetTemporal('review')
    r.shadowMap.autoUpdate = shadows
    c.clearViewOffset()
    candidate.release()
  }
  if (trial==='whip' && cuts.turn!==steps-1) throw Error('Fast turn reused history')
  return {images, detail:{baseline:previous.result(), [method]:resolved.result(), reference, cuts, draws}}
}

function cuts(stage) {
  const {scene,camera:c,finish:f,renderer:r} = stage
  const gl = r.getContext(), w = gl.drawingBufferWidth, h = gl.drawingBufferHeight
  const detail = {}
  let cut = 'a'
  const draw = () => f.render(scene,c,{sampling:'motion',cut})
  const originalSize = r.getSize(new THREE.Vector2())
  const readFrame = () => read(gl,gl.drawingBufferWidth,gl.drawingBufferHeight)
  function check(reason) {
    let ref
    f.render(scene,c,{sampling:'motion',cut,baseline:() => { ref = readFrame() }})
    const frame = readFrame()
    let peak = 0
    for (let i=0; i<frame.length; i++) peak = Math.max(peak,Math.abs(frame[i]-ref[i]))
    if (f.temporal.reason!==reason || f.temporal.frames!==1 || peak>1) {
      throw Error('Expected '+reason+' reset, saw '+f.temporal.reason+' with peak '+peak)
    }
    detail[reason] = {peak}
  }
  draw()
  f.temporal.delay = 5000
  draw()
  c.translateX(1.1)
  check('move')
  c.rotateY(.16)
  check('turn')
  c.fov *= .75
  c.updateProjectionMatrix()
  check('lens')
  c.setViewOffset(w,h,.15*w,0,w,h)
  check('shift')
  cut = 'b'
  check('cut')
  f.temporal.last -= 6000
  check('pause')
  r.toneMappingExposure *= .5
  check('exposure')
  r.setSize(originalSize.x-12,originalSize.y-8,false)
  check('size')
  r.setSize(originalSize.x,originalSize.y,false)
  c.clearViewOffset()
  draw()
  f.preview('limits')
  draw()
  f.preview('final')
  check('diagnostic')
  r.toneMappingExposure *= 2
  return {images:{},detail}
}

// Wall time through one synchronous readback. This includes driver and CPU
// work and should be compared only against the paired baseline on this GPU.
async function timing(stage,steps) {
  const {camera:c,scene,renderer:r,finish:f} = stage
  const gl = r.getContext(), w = gl.drawingBufferWidth, h = gl.drawingBufferHeight
  const pixel = new Uint8Array(4)
  const candidate = new Finish(r,true)
  candidate.tune(f.settings)
  const old = r.info.autoReset, samples = [], calls = {}
  let resets = 0
  function run(method) {
    const pipeline = method === 'motion' ? candidate : f
    r.info.reset()
    const start = performance.now()
    pipeline.render(scene,c,{sampling:method})
    gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,pixel)
    const elapsed = performance.now()-start
    calls[method] = r.info.render.calls
    return elapsed
  }
  try {
    r.info.autoReset = false
    for (let i=-10; i<steps; i++) {
      c.setViewOffset(w,h,Math.sin(i*.115)*8.1,0,w,h)
      const row = {}
      const order = i%2 ? ['motion','off'] : ['off','motion']
      for (const method of order) row[method] = run(method)
      if (i>=0) {
        samples.push(row)
        if (candidate.temporal.reason) resets++
      }
      await tick()
    }
    const baseline = samples.map(p=>p.off)
    const result = samples.map(p=>p.motion)
    const delta = samples.map(p=>p.motion-p.off)
    const stats = values => ({median:round(quantile(values,.5)), p95:round(quantile(values,.95))})
    const detail = { width:w, height:h, frames:samples.length,
      off:stats(baseline), motion:stats(result), difference:stats(delta),
      calls, skeletons:candidate.temporal.bodies.snapshots.size, resets }
    return {images:{}, detail, samples}
  } finally {
    r.info.autoReset = old
    c.clearViewOffset()
    candidate.release()
  }
}

export async function run({name,trial,steps,weather,hour}) {
  await window.shot(name,{time:.58,attack:'light',hour})
  const {stage:s,game} = window.blocking
  const {camera:c,district:d,finish:f,rain} = s
  if (!await rain.set(weather)) throw rain.error
  rain.clock.paused = true
  rain.update(c,0)
  s.portraits.weather(s.cast.actors,rain,game.player)
  d.update(c,0,true)
  if (d.stats.missing || d.stats.errors) throw Error('Incomplete district')
  if (!f.enabled) {
    if (f.temporal || f.temporalMode!=='off') throw Error('History enabled without HDR')
    return {images:{off:encode(s.renderer)}, detail:{bypass:true}}
  }
  if (f.temporalMode!=='motion') throw Error('Motion trial disabled')
  if (trial==='cuts') return cuts(s)
  if (trial==='timing') return timing(s,steps)
  return quality(s,trial,name,steps)
}

import * as THREE from 'three'
import { galleryShot } from '../Engine/letter-lift.mjs'
import { witnesses } from '../Engine/witnesses.mjs'
import { lampBatches } from '../Engine/lamp-glass.mjs'

const stills = {
  cone: [[-172.93348, 1.76, 165.72944], [.24,.015,-.25], 35],
  wick: [[-172.93348, 1.79, 165.72944], [.093,.155,-.21], 32],
  porch: [[-172.93348, 1.76, 165.72944], [2.95,-.7,-3.51], 30],
  nave: [[9.409, 3.233, 17.206], [-.32,-.06,-.52], 38],
  silver: [[-40.7805, 3.19, -33.546], [.22,-.13,.52], 38],
  cup: [[-40.7805, 3.20, -33.546], [.15,.23,.34], 38],
  disc: [[7.021, 3.391, 25.85], [.42,-.33,-1.25], 42],
  cross: [[-27.028, 3.906, -25.841], [.35,-.44,1.48], 42]
}

function frame(s, name) {
  const c = s.camera
  s.renderer.setPixelRatio(1)
  const [width,height] = name === 'gallery' ? [390,844] : [896,560]
  s.renderer.setSize(width,height,false)
  c.aspect = width/height
  if (name === 'gallery') {
    const shot = galleryShot({reader:witnesses.well,time:.84}, c.aspect, -1, false)
    c.position.set(shot.x,shot.z,shot.y)
    s.face(shot.yaw,shot.pitch,shot.fov)
    s.finish.tune({focus:shot.depth,aperture:.85})
  } else {
    const [target,offset,fov] = stills[name]
    c.position.fromArray(target).add(new THREE.Vector3(...offset))
    c.lookAt(...target)
    c.fov = fov
    s.finish.tune({aperture:0})
  }
  c.updateProjectionMatrix()
  c.updateMatrixWorld()
}

// Extend Finish's focus picker across the frame. Compare all opaque depths
// with and without the glass batches, using the same millimetre precision.
function depthPass(f) {
  if (!f.enabled) return
  const { x:w, y:h } = f.size
  const target = new THREE.WebGLRenderTarget(w,h,{depthBuffer:false})
  const probe = new THREE.ShaderMaterial({
    vertexShader:f.distancePass.vertexShader, uniforms:f.distancePass.uniforms,
    fragmentShader:f.distancePass.fragmentShader.replace('metric(coordinate)','metric(at)'),
    depthTest:false, depthWrite:false
  })
  return {
    read() {
      const data = new Uint8Array(w*h*4)
      f.present(probe,target)
      f.renderer.readRenderTargetPixels(target,0,0,w,h,data)
      f.renderer.setRenderTarget(null)
      return new Uint32Array(data.buffer)
    },
    dispose() { probe.dispose(); target.dispose() }
  }
}

// Freeze lights, animation and weather. Shift the projection by exactly
// one pixel each frame and undo that shift before comparing the images.
function pan(s,name) {
  const c = s.camera, r = s.renderer, gl = r.getContext()
  const w = gl.drawingBufferWidth, h = gl.drawingBufferHeight
  const [x,y,m,n] = name === 'gallery' ? [266,21,32,61] : [w/2-65,h/2-96,130,192]
  const prior = new Uint8Array(m*n*4), data = new Uint8Array(prior.length)
  const histogram = new Uint32Array(256), steps = 8
  let sum = 0, count = 0
  const origin = c.projectionMatrix.elements[8]
  for (let i=0; i<=steps; i++) {
    c.projectionMatrix.elements[8] = origin + i*2/w
    c.projectionMatrixInverse.copy(c.projectionMatrix).invert()
    s.finish.render(s.scene,c)
    gl.readPixels(x-i,h-y-n,m,n,gl.RGBA,gl.UNSIGNED_BYTE,data)
    if (i) for (let j=0; j<data.length; j+=4) {
      const d = Math.round(Math.abs(.2126*(prior[j]-data[j]) +
        .7152*(prior[j+1]-data[j+1]) + .0722*(prior[j+2]-data[j+2])))
      sum += d
      histogram[d]++
      count++
    }
    prior.set(data)
  }
  c.updateProjectionMatrix()
  let p95 = 0, hits = histogram[0]
  while (hits < count*.95) hits += histogram[++p95]
  return { mean:sum/count, p95, steps, area:[x,y,m,n] }
}

export async function check({ name, weather, motion }) {
  const { stage:s, game, state } = window.blocking
  const { district:d, renderer:r, camera:c, finish:f } = s
  frame(s,name)
  s.lighting.adapted = null
  s.lighting.select = 0
  s.rain.clock.paused = true
  if (!await s.rain.set(weather)) throw s.rain.error
  await Promise.all([d.warm(c),s.crowd?.warm(game,c)])
  s.crowd?.update(game,c,0,state.speaker)
  s.rain.update(c,0)
  s.portraits.weather(s.cast.actors,s.rain,game.player)
  d.update(c,0,true)
  const shells = lampBatches(d.data,'glass').glass
  const panes = d.levels.filter(l => l.count && shells.has(l.model)).map(l => l.mesh)
  if (!panes.length || d.stats.missing || d.stats.errors) throw Error('Incomplete district or missing lamps')
  const draw = () => {
    r.info.reset()
    f.render(s.scene,c)
    return r.domElement.toDataURL('image/png').split(',')[1]
  }
  draw()
  const capture = draw()
  const calls = r.info.render.calls
  const depth = depthPass(f), first = depth?.read()
  for (const pane of panes) pane.visible = false
  const bare = draw()
  const second = depth?.read()
  for (const pane of panes) pane.visible = true
  depth?.dispose()
  const changedDepth = first?.reduce((n,q,i) => n + (q !== second[i]),0)
  const sweep = motion ? pan(s,name) : null
  const final = draw(), repeat = final === capture
  return { capture, bare, final:repeat ? null : final, calls, changedDepth, sweep, repeat, stats:d.stats,
    panes:panes.map(p => [p.name,p.count,p.material.transparent,p.castShadow]) }
}

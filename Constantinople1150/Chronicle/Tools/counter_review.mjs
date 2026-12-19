import * as THREE from 'three'

// Compare the resolved depth at the same precision as the focus picker.
function depth(f) {
  if (!f.enabled) return
  const { x:w, y:h } = f.size
  const target = new THREE.WebGLRenderTarget(w,h,{depthBuffer:false})
  const probe = new THREE.ShaderMaterial({
    vertexShader:f.distancePass.vertexShader, uniforms:f.distancePass.uniforms,
    fragmentShader:f.distancePass.fragmentShader.replace('metric(coordinate)','metric(at)'),
    depthTest:false, depthWrite:false
  })
  const data = new Uint8Array(w*h*4)
  f.present(probe,target)
  f.renderer.readRenderTargetPixels(target,0,0,w,h,data)
  f.renderer.setRenderTarget(null)
  probe.dispose()
  target.dispose()
  return new Uint32Array(data.buffer)
}

// Alternate the order, drain the queue with a one-pixel read and exclude
// the first pair. Include the complete district, lighting and final grading.
async function timings({ renderer:r, camera:c, finish:f, scene, lighting:l }, frames) {
  const gl = r.getContext(), pixel = new Uint8Array(4)
  const draw = () => f.render(scene,c)
  const sync = () => gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,pixel)
  const result = { source:[], table:[] }
  for (let i=0; i<7; i++) {
    for (const counter of i%2 ? [.8,0] : [0,.8]) {
      await new Promise(resolve=>requestAnimationFrame(resolve))
      l.tune({counter})
      draw()
      sync()
      const start = performance.now()
      for (let j=0; j<frames; j++) draw()
      sync()
      if (i) result[counter ? 'table' : 'source'].push((performance.now()-start)/frames)
      if (gl.getError()) throw Error('WebGL timing error')
    }
  }
  return result
}

// Shift the projection by one physical pixel and compare just the effect of
// the contact layer after cancelling the translation. A changing flame or
// material dither must not count as unstable shadowing.
function sweep({ renderer:r, camera:c, finish:f, scene, lighting:l }) {
  const gl = r.getContext(), w = gl.drawingBufferWidth, h = gl.drawingBufferHeight
  const pixels = [new Uint8Array(w*h*4), new Uint8Array(w*h*4)]
  const previous = new Float32Array(w*h), hist = new Uint32Array(512)
  let count = 0, sum = 0
  try {
    for (let i=0; i<=6; i++) {
      c.setViewOffset(w,h,i,0,w,h)
      for (let k=0; k<2; k++) {
        l.tune({counter:k*.8})
        f.render(scene,c)
        gl.readPixels(0,0,w,h,gl.RGBA,gl.UNSIGNED_BYTE,pixels[k])
      }
      for (let j=0; j<h; j++) for (let x=10; x<w-10; x++) {
        const a = j*w+x, q = 4*(a-i)
        const delta = pixels[0][q+1] - pixels[1][q+1]
        if (i && Math.max(delta,previous[a]) > 3) {
          const d = Math.abs(delta-previous[a])
          sum += d
          hist[d]++
          count++
        }
        previous[a] = delta
      }
    }
  } finally { c.clearViewOffset() }
  let p95 = 0, total = hist[0]
  while (total < .95*count) total += hist[++p95]
  return { count, mean:sum/Math.max(1,count), p95 }
}

export async function review({name, pose, motion, frames}) {
  const s = window.inspection
  const {renderer:r, camera:c, finish:f, scene, lighting:l, district:d, rain} = s
  if (pose) {
    const [target, offset, angle] = pose
    c.position.fromArray(target).add(new THREE.Vector3(...offset))
    c.lookAt(...target)
    c.fov = angle
    c.updateProjectionMatrix()
    c.updateMatrixWorld()
  } else {
    c.fov = 61
    c.updateProjectionMatrix()
    await window.view(name,l.hour)
  }
  l.adapted = null
  l.select = 0
  rain.clock.paused = true
  rain.update(c,0)
  await d.warm(c)
  d.update(c,0,true)
  const draw = counter => {
    l.tune({counter})
    r.info.reset()
    f.render(scene,c)
    return r.domElement.toDataURL('image/png').split(',')[1]
  }
  draw(0)
  const source = draw(0)
  const bare = r.info.render.calls
  const original = depth(f)
  const table = draw(.8)
  const extra = r.info.render.calls - bare
  const after = depth(f)
  const changedDepth = original?.reduce((n,x,i)=>n+(x!==after[i]),0)
  const meshes = scene.children.filter(m=>m.isMesh && m.visible && m.material === l.uniforms.tableMaterial)
  const triangles = meshes.reduce((n,m)=>n + m.geometry.drawRange.count/3,0)
  const max = draw(1)
  const repeat = draw(0)
  const pan = motion ? sweep(s) : null
  const timing = frames ? await timings(s,frames) : null
  l.tune({counter:.8})
  return { frames:{source,table,max,repeat}, extra, triangles, meshes:meshes.map(m=>m.name),
    changedDepth, pan, timing, stats:d.stats, packed:!!d.contacts }
}

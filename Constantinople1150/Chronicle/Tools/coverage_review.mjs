import * as THREE from 'three'
import { check as lamp } from './lamp_glass.mjs'

// Read resolved, linear colour before the grade or any bloom clamp can hide
// an invalid interpolant. The raw one-sample readback is a control for changes
// unrelated to multisample coverage.
async function linear(r,target,retain = false) {
  const {width:w,height:h} = target
  const pixels = new Uint16Array(w*h*4)
  r.readRenderTargetPixels(target,0,0,w,h,pixels)
  let negative = 0, invalid = 0, minimum = 0, peak = 0
  const examples = []
  for (let i=0;i<pixels.length;i++) {
    if (i%4 === 3) continue
    const v = THREE.DataUtils.fromHalfFloat(pixels[i])
    if (!Number.isFinite(v)) invalid++
    else if (v < 0) {
      negative++
      if (examples.length < 8) examples.push([(i>>2)%w,h-1-Math.floor(i/(w*4)),i%4,v])
    }
    minimum = Math.min(minimum,v)
    peak = Math.max(peak,v)
  }
  const digest = await crypto.subtle.digest('SHA-256',pixels)
  const hash = Array.from(new Uint8Array(digest),b=>b.toString(16).padStart(2,'0')).join('')
  const summary = {negative,invalid,minimum,peak,examples,hash}
  if (retain) {
    const bytes = new Uint8Array(pixels.buffer)
    let raw = ''
    for (let i=0;i<bytes.length;i+=16384) raw += String.fromCharCode(...bytes.subarray(i,i+16384))
    summary.data = btoa(raw)
  }
  return summary
}

export async function sample({name,weather,hour}) {
  if (name === 'gallery' || name === 'cone') {
    await window.shot('well',{ node:'message',hour })
    return lamp({name,weather,motion:true})
  }
  await window.shot(name,{ time:.58, attack:'light', hour })
  const { stage:s, game } = window.blocking
  const { renderer:r, scene, camera:c, finish:f, district:d, rain } = s
  if (!await rain.set(weather)) throw rain.error
  rain.clock.paused = true
  rain.update(c,0)
  s.portraits.weather(s.cast.actors,rain,game.player)
  d.update(c,0,true)
  const gl = r.getContext(), w = gl.drawingBufferWidth, h = gl.drawingBufferHeight
  const single = new THREE.WebGLRenderTarget(w,h,{type:THREE.HalfFloatType,samples:0})
  const reset = r.info.autoReset
  try {
    f.render(scene,c)
    r.info.autoReset = false
    r.info.reset()
    f.render(scene,c)
    const capture = r.domElement.toDataURL('image/png').split(',')[1]
    const calls = r.info.render.calls, programs = r.info.programs.length
    const samples = f.enabled ? f.hdr.samples : gl.getParameter(gl.SAMPLES)
    const hdr = f.enabled ? await linear(r,f.hdr) : null
    r.setRenderTarget(single)
    r.render(scene,c)
    const control = await linear(r,single,true)
    // Three adds a final +/- .5/255 dither to the city and people.
    // Probe the linear light separately without this signed offset.
    const materials = new Set(), clean = {}
    scene.traverseVisible(o => {
      if (o.material?.dithering) materials.add(o.material)
    })
    try {
      for (const m of materials) { m.dithering=false; m.needsUpdate=true }
      r.setRenderTarget(single)
      r.render(scene,c)
      clean.control = await linear(r,single)
      if (f.enabled) {
        r.setRenderTarget(f.hdr)
        r.render(scene,c)
        clean.hdr = await linear(r,f.hdr)
      }
    } finally {
      for (const m of materials) { m.dithering=true; m.needsUpdate=true }
    }
    return { capture, samples, calls, programs, hdr, control, clean, stats:d.stats }
  } finally {
    r.setRenderTarget(null)
    single.dispose()
    r.info.autoReset = reset
  }
}

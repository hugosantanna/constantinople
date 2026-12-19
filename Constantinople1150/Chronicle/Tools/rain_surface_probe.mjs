// Freeze the camera, lights, cast and weather system. These measurements
// isolate the surface response from the rain in the air.
import { asset } from '../Engine/assets.mjs'
import { rainRoofs } from '../Engine/rain-roofs.mjs'
import { fronts, passing, period } from '../Engine/weather.mjs'
import { bindRainSurface, setRainSurface } from '../Engine/rain-surface.mjs'
import { invalidPixels, stability } from './stone_probe.mjs'
import { benchmark, measure } from './light_probe.mjs'

const { data, scene, camera, renderer, finish, district } = window.inspection
const gl = renderer.getContext()
const roofs = await rainRoofs(data, asset)
if (!roofs || !district.textures.stone) throw Error('Prepare the shelter and stone caches before the study')
const { surfaces } = data

export function device() {
  const ext = gl.getExtension('WEBGL_debug_renderer_info')
  return {
    gpu: gl.getParameter(ext?.UNMASKED_RENDERER_WEBGL || gl.RENDERER),
    width: gl.drawingBufferWidth, height: gl.drawingBufferHeight,
    hdr: finish.enabled, source: data.source, atlas: data.rain.path, presets: fronts,
    samplers: gl.getParameter(gl.MAX_TEXTURE_IMAGE_UNITS),
    attributes: gl.getParameter(gl.MAX_VERTEX_ATTRIBS)
  }
}

function resources() {
  const prog = renderer.properties.get(district.materials.lit).currentProgram.program
  const count = gl.getProgramParameter(prog, gl.ACTIVE_UNIFORMS)
  const types = [gl.SAMPLER_2D, gl.SAMPLER_2D_ARRAY, gl.SAMPLER_3D, gl.SAMPLER_CUBE,
    gl.SAMPLER_2D_SHADOW, gl.SAMPLER_2D_ARRAY_SHADOW, gl.SAMPLER_CUBE_SHADOW]
  const units = []
  for (let i = 0; i < count; i++) {
    const row = gl.getActiveUniform(prog, i)
    if (types.includes(row.type)) for (let j = 0; j < row.size; j++) units.push(row.name)
  }
  return units
}

export async function capture({ name, state, motion, bench }) {
  bindRainSurface(surfaces, state ? roofs : null)
  setRainSurface(surfaces, state ?? {})
  renderer.info.reset()
  finish.render(scene, camera)
  const draw = renderer.info.render
  const results = { ...measure(), calls:draw.calls, triangles:draw.triangles,
    roof: roofs.sample(camera.position.x, camera.position.z), samplers: resources() }
  const invalid = invalidPixels()
  if (invalid?.count) throw Error('Invalid half floats ' + JSON.stringify(invalid))
  if (results.samplers.includes('cityRainRoofs') !== Boolean(state)) throw Error('Wrong material variant')
  if (motion) results.motion = await stability(name)
  if (bench) results.timing = await benchmark()
  return results
}

// Sample the same lower half of the image at one-second intervals during a
// passing shower. Leave lighting and airborne drops fixed, so even a small
// jump in the material survives the comparison.
export async function cycle() {
  const { rain } = window.inspection
  const width = gl.drawingBufferWidth, height = Math.floor(gl.drawingBufferHeight / 2)
  const n = width * height
  const pixels = new Uint8Array(4 * n), dry = new Uint8Array(4 * n)
  const last = new Float32Array(n)
  const bins = new Uint32Array(256)
  const { lit } = district.materials
  const trace = []
  let program
  try {
    bindRainSurface(surfaces, roofs)
    for (let second = 0; second <= period; second++) {
      const water = passing(second)
      setRainSurface(surfaces, water)
      finish.render(scene, camera)
      gl.readPixels(0, 0, width, height, gl.RGBA, gl.UNSIGNED_BYTE, pixels)
      if (gl.getError() !== gl.NO_ERROR) throw Error('Cannot read the rain cycle')
      const active = renderer.properties.get(lit).currentProgram
      if (!second) {
        program = active
        dry.set(pixels)
      }
      if (active !== program) throw Error('A wetness change replaced the district program')
      let square = 0, change = 0
      bins.fill(0)
      for (let i=0; i<n; i++) {
        const j = i * 4
        const y = pixels[j]*.2126 + pixels[j+1]*.7152 + pixels[j+2]*.0722
        const base = dry[j]*.2126 + dry[j+1]*.7152 + dry[j+2]*.0722
        const d = second ? Math.abs(y - last[i]) : 0
        bins[Math.round(d)]++
        square += d*d
        change += Math.abs(y - base)
        last[i] = y
      }
      let p99 = 0, below = 0
      while (below + bins[p99] < n * .99) below += bins[p99++]
      trace.push({ second, rain:water.rain, wetness:water.wetness, p99,
        rms:+Math.sqrt(square/n).toFixed(4), fromDry:+(change/n).toFixed(4) })
      if (second % 5 === 0) await new Promise(requestAnimationFrame)
    }
    if (dry.some((channel,i) => channel !== pixels[i])) throw Error('Surface did not dry completely')
    return { width, height, trace, peak:Math.max(...trace.map(t => t.rms)),
      p99:Math.max(...trace.map(t => t.p99)), fromDry:Math.max(...trace.map(t => t.fromDry)) }
  } finally {
    bindRainSurface(surfaces, rain.roofs)
    setRainSurface(surfaces, rain.clock.current)
    finish.render(scene, camera)
  }
}

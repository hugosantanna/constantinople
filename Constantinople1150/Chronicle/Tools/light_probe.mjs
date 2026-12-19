// Test-only measurements for Tools/views.html?inspect=1
const { camera, renderer, data, scene, lighting, district, finish } = window.inspection

export function measure() {
  return {
    exposure: renderer.toneMappingExposure,
    azimuth: lighting.azimuth,
    altitude: lighting.altitude,
    lamps: lighting.lamps.map(l => ({ id: l.userData.source ?? lighting.candidates.find(s => s.position.equals(l.position))?.id,
      intensity: +l.intensity.toFixed(4) }))
  }
}

function frame(dt) {
  district.update(camera, dt)
  lighting.update(camera, dt)
  renderer.info.reset()
  finish.render(scene, camera)
}

function percentile(values, p) {
  const copy = values.slice().sort((a, b) => a - b)
  return +copy[Math.floor(p * (copy.length - 1))].toFixed(3)
}

function synchronise() {
  const gl = renderer.getContext()
  gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(4))
}

export async function benchmark() {
  const batches = []
  for (let batch = 0; batch < 9; batch++) {
    await new Promise(resolve => requestAnimationFrame(resolve))
    synchronise()
    const start = performance.now()
    for (let n = 0; n < 8; n++) frame(1 / 60)
    synchronise()
    batches.push((performance.now() - start) / 8)
  }
  return { medianMs: percentile(batches, .5), p90Ms: percentile(batches, .9), samples: batches.length * 8 }
}

// Read during the draw callback, before WebGL recycles the back buffer.
function keyframe(frames, index) {
  frames.push({ index, png: renderer.domElement.toDataURL('image/png') })
}

export async function motion(capture = false) {
  const marks = ['Shade', 'Lintel', 'Portico', 'Inside', 'Worktop', 'Hearth'].map(k => data.routes.WalkFilm[k])
  const trace = [], frames = []
  const jumps = [], exposure = []
  await window.view('WalkFilm.Shade', lighting.hour)
  for (let i = 1; i < marks.length; i++) {
    const a = marks[i - 1], b = marks[i]
    const count = Math.ceil(Math.hypot(a[0] - b[0], a[1] - b[1]) * 15)
    for (let tick = 1; tick <= count; tick++) {
      const t = tick / count
      const [x, y, z, pitch, yaw] = b.map((n, k) => a[k] * (1 - t) + n * t)
      const theta = yaw * Math.PI / 180
      camera.position.set(x, z + 1.64, y)
      camera.lookAt(x + Math.cos(theta), z + 1.64 + Math.tan(pitch * Math.PI / 180), y + Math.sin(theta))
      frame(1 / 30)
      const stats = measure()
      if (trace.length) {
        const prev = trace.at(-1)
        const diff = new Map()
        for (const {id, intensity} of prev.lamps) diff.set(id, intensity)
        for (const {id, intensity} of stats.lamps) diff.set(id, (diff.get(id) ?? 0) - intensity)
        jumps.push(Math.max(...Array.from(diff.values(), Math.abs)))
        exposure.push(Math.abs(stats.exposure - prev.exposure))
      }
      trace.push({ x, y, ...stats, missing: district.stats.missing, loading: district.stats.loading })
      if (capture && (tick === count || (tick === 1 && i === 1))) keyframe(frames, trace.length)
      if (tick % 4 === 0) await new Promise(resolve => requestAnimationFrame(resolve))
    }
  }
  return {
    summary: { frames: trace.length, lampMax: percentile(jumps, 1), lampP95: percentile(jumps, .95),
      exposureMax: percentile(exposure, 1), exposureP95: percentile(exposure, .95) },
    trace, frames
  }
}

export async function transition(stop, from, to, capture = false) {
  await window.view(stop, from)
  const trace = [measure()], frames = []
  if (capture) {
    frame(0)
    keyframe(frames, 0)
  }
  const steps = 96
  lighting.setHour(to, 1.55)
  for (let i = 1; i <= steps; i++) {
    frame(1 / 60)
    trace.push(measure())
    if (capture && i % 24 === 0) keyframe(frames, i)
    if (i % 4 === 0) await new Promise(resolve => requestAnimationFrame(resolve))
  }
  const diffs = []
  for (let i = 1; i < trace.length; i++) {
    const delta = Math.abs(trace[i].azimuth - trace[i - 1].azimuth) % 360
    diffs.push(Math.min(delta, 360 - delta))
  }
  return {
    summary: { stop, from, to, frames: trace.length, maxTurn: percentile(diffs, 1), complete: !lighting.transition },
    trace, frames
  }
}

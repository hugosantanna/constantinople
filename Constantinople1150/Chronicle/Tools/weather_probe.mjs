// Measure the real stage on a fixed camera. Include the scene, cast,
// finish pass, shelter checks, particles and surface program. Exclude the
// studio's DOM and canvas copy, navigation, shader compilation and download.
export async function timeStorm(stage, redraw) {
  const {renderer, rain} = stage
  const gl = renderer.getContext()
  const fence = new Uint8Array(4)
  const flush = () => gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,fence)
  const tick = () => new Promise(resolve => requestAnimationFrame(resolve))
  const median = rows => rows.slice().sort((a,b)=>a-b)[Math.floor(rows.length/2)]
  const ms = value => Number(value.toFixed(3))
  const runs = []
  const start = performance.now()
  for (const state of ['dry','storm','storm','return','dry']) {
    if (!await rain.set(state === 'storm' ? 'downpour' : 'clear')) throw rain.error
    if (state === 'dry' && rain.roofs) rain.release()
    for (let i=0; i<9; i++) {
      redraw(1/60)
      if (i % 3 === 2) await tick()
    }
    const batches = []
    for (let batch=0; batch<9; batch++) {
      await tick()
      flush()
      const begin = performance.now()
      for (let n=0; n<8; n++) redraw(1/60)
      flush()
      batches.push((performance.now()-begin)/8)
    }
    runs.push({state,calls:renderer.info.render.calls,medianMs:ms(median(batches)),batches:batches.map(ms)})
  }
  const time = key => median(runs.filter(r => r.state===key).flatMap(r => r.batches))
  const dryMs = time('dry'), stormMs = time('storm')
  return {size:[gl.drawingBufferWidth,gl.drawingBufferHeight],dryMs,stormMs,extraMs:ms(stormMs-dryMs),
    cachedMs:time('return'),runs,error:gl.getError(),seconds:(performance.now()-start)/1000}
}

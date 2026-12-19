// For the district inspection page only. Keep light positions, time, sun and
// culling fixed while shifting the image plane a fraction of a pixel.
const { scene, camera, renderer, finish } = window.inspection
const gl = renderer.getContext()
const w = gl.drawingBufferWidth, h = gl.drawingBufferHeight

export function invalidPixels() {
  if (!finish.enabled) return null
  const values = new Uint16Array(w*h*4)
  renderer.readRenderTargetPixels(finish.hdr, 0, 0, w, h, values)
  if (gl.getError() !== gl.NO_ERROR) throw Error('Cannot read the district HDR buffer')
  let count = 0
  const first = []
  for (let i = 0; i < values.length; i += 4) {
    if ((values[i] & 0x7c00) !== 0x7c00 && (values[i+1] & 0x7c00) !== 0x7c00 &&
        (values[i+2] & 0x7c00) !== 0x7c00) continue
    count++
    if (first.length < 6) first.push([i/4 % w, h-1-Math.floor(i/(w*4))])
  }
  return { count, first }
}

function capture(x, y, box) {
  camera.setViewOffset(w,h,x,y,w,h)
  finish.render(scene, camera)
  const [left, top, width, height] = box
  const bytes = new Uint8Array(width * height * 4)
  gl.readPixels(left, h-top-height, width, height, gl.RGBA, gl.UNSIGNED_BYTE, bytes)
  const y709 = new Float32Array(bytes.length/4)
  for (let i=0; i<y709.length; i++) {
    y709[i] = bytes[i*4]*.2126 + bytes[i*4+1]*.7152 + bytes[i*4+2]*.0722
  }
  return y709
}

export async function stability(name) {
  const crop = name === 'West' ? [.363,.516,.22,.081] :
    name === 'Pier' ? [.265,.61,.47,.34] :
    name === 'Cut' ? [.14,.14,.72,.72] :
    name === 'Road' ? [.06,.61,.36,.34] :
    name === 'Baker' ? [.23,.825,.51,.139] : [.4,.60,.36,.36]
  const box = crop.map((x,i) => Math.round(x * (i % 2 ? h : w)))
  const result = { box }
  try {
    for (const [key, x, y] of [['across',1,0], ['along',0,1]]) {
      const first = capture(0,0,box)
      const last = capture(x,y,box)
      const bins = new Uint32Array(256)
      let total = 0, square = 0, noisy = 0
      for (let i=1; i<8; i++) {
        const portion = i/8
        const sample = capture(x*portion,y*portion,box)
        for (let p=0; p<sample.length; p++) {
          const error = Math.abs(sample[p] - first[p]*(1-portion) - last[p]*portion)
          bins[Math.round(error)]++
          total++
          square += error*error
          if (error > 12) noisy++
        }
        await new Promise(requestAnimationFrame)
      }
      let p99 = 0, n = 0
      while (n+bins[p99] < total*.99) n+=bins[p99++]
      result[key] = { rms: +Math.sqrt(square / total).toFixed(3), p99, above12Pct: +(100*noisy/total).toFixed(4) }
    }
  } finally {
    camera.clearViewOffset()
    finish.render(scene, camera)
  }
  return result
}

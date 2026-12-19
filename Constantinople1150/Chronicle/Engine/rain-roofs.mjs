import * as THREE from 'three'

// The district survey uses metres and puts height last. Rows run in +Y
// (Three's +Z). CPU impacts and surface shading read the same half floats.
const cache = new WeakMap()
const half = THREE.DataUtils.fromHalfFloat
const valid = ({ version, x, y, width: w, height: h, pitch }) =>
  version === 1 && [x, y, pitch].every(Number.isFinite) && pitch > .01 && pitch < 2 &&
  [w, h].every(n => Number.isInteger(n) && n > 0 && n <= 8192)

export function decodeRoofs(config, buffer) {
  if (!config || !valid(config) || buffer?.byteLength !== config.width * config.height * 8)
    throw Error('Unexpected shelter survey. Run Develop.cmd PrepareRPG.')
  const { x, y, pitch, width, height } = config
  const field = new Uint16Array(buffer)
  const grid = new THREE.Vector4(x, y, width * pitch, height * pitch)
  const texture = new THREE.DataTexture(field, width, height, THREE.RGBAFormat, THREE.HalfFloatType)
  texture.name = 'District rain shelter'
  // Reflections integrate a continuous footprint. Strikes use texelFetch
  // so the underside sentinel is never interpolated across an eave.
  texture.minFilter = texture.magFilter = THREE.LinearFilter
  texture.needsUpdate = true
  function sample(east, south, out = {}) {
    const i = Math.floor((east - x) / pitch), j = Math.floor((south - y) / pitch)
    if (!(i >= 0 && j >= 0 && i < width && j < height)) return null
    const k = (j * width + i) * 4
    out.top = half(field[k])
    out.under = half(field[k+1])
    out.light = half(field[k+2])
    out.cover = half(field[k+3])
    return out
  }
  return { grid, texture, sample, pitch, width, height }
}

export async function rainRoofs(data, asset) {
  const config = data?.rain
  if (!config) return null
  if (!valid(config) || !/^roofs-[a-f0-9]{24}\.bin$/.test(config.path))
    throw Error('Update the shelter survey with Develop.cmd PrepareRPG.')
  if (!cache.has(data)) {
    const task = (async () => decodeRoofs(config, await (await asset(config.path)).arrayBuffer()))()
    cache.set(data, task)
    task.catch(() => cache.delete(data))
  }
  return cache.get(data)
}

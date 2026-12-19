// Check district visibility decisions without starting Chrome or decoding meshes.
// node Tools/light_reach.mjs light Zeuxippos.Church Headway.Mile WalkFilm.Road
import { readFileSync } from 'node:fs'
import { gunzipSync } from 'node:zlib'
import * as THREE from 'three'
import { District, profiles } from '../Engine/district.mjs'

const [profile = 'light', ...stops] = process.argv.slice(2)
if (!Object.hasOwn(profiles, profile)) throw Error('Choose light, high or study.')
const source = new URL('../../../Work/Chronicle/District/district.json.gz', import.meta.url)
const data = JSON.parse(gunzipSync(readFileSync(source)))
const district = new District(new THREE.Scene(), data, profile)
// Leave every level unloaded. The streaming queue then lists each unique
// geometry buffer requested by the camera and shadow passes together.
district.startJobs = () => {}
const camera = new THREE.PerspectiveCamera(61, 16 / 9, .06, 395)

const rows = []
for (const [route, marks] of Object.entries(data.routes)) {
  for (const [stop, [x, y, z, pitch, yaw]] of Object.entries(marks)) {
    const name = route + '.' + stop
    if (stops.length && !stops.includes(name)) continue
    const a = THREE.MathUtils.degToRad(yaw)
    camera.position.set(x, z + 1.64, y)
    camera.lookAt(x + Math.cos(a), camera.position.y + Math.tan(THREE.MathUtils.degToRad(pitch)), y + Math.sin(a))
    district.update(camera, 0, true)
    const levels = district.queue
    const bytes = levels.reduce((sum, level) => sum + level.bytes, 0)
    rows.push({
      name, levels: levels.length, MiB: +(bytes / 1048576).toFixed(3),
      dome: levels.some(level => level.name === 'GreatDome'),
      column: levels.some(level => level.name === 'ImperialBronze')
    })
  }
}
for (const stop of stops) if (!rows.some(row => row.name === stop)) throw Error('Unknown camera ' + stop)
rows.sort((a, b) => b.MiB - a.MiB)
const cacheMiB = profiles[profile].memory
console.log(JSON.stringify({
  profile, cameras: rows.length, cacheMiB, overBudget: rows.filter(row => row.MiB > cacheMiB).length,
  views: stops.length ? rows : rows.slice(0, 10)
}, null, 2))

import * as THREE from 'three'
import { asset, matrixFor, loadGeometry, geometryBytes, textures } from './assets.mjs'
import { surfaceMaterials, illuminationFor } from './surfaces.mjs'
import { counterContacts } from './counter-contact.mjs'
import { lampBatches } from './lamp-glass.mjs'

export const profiles = {
  light: { resolution: 1, near: 0, range: 64, memory: 210, shadow: 1024, small: 10, lamps: 2 },
  high: { resolution: 1.25, near: 11, range: 128, memory: 525, shadow: 2048, small: 3.4, lamps: 5 },
  study: { resolution: 2, near: 24, range: 240, memory: 990, shadow: 4096, small: 1.3, lamps: 8 }
}

function detailRange(profile, model, count, radius, surfaces) {
  if (profile !== profiles.light) return profile.near
  // The reduced paving and interior meshes can lose entire corners of
  // stones and turn a lit flag into a dark triangle. Preserve the street
  // underfoot and small, unique room batches. Keep the trees, repeated
  // props and multi-block meshes on the low-cost path.
  if (model.materials.some(i => surfaces[i].name === 'RegiaVia')) return 8
  return count <= 2 && radius < 16 && model.levels[0].triangles < 70000 ? 4.5 : 0
}

// Distant exterior batches from the authored Hagia Sophia precinct. The
// upper walls, gallery roofs and supporting stonework must appear together.
// Keep the short street range for the interior and all surrounding blocks.
const churchShell = new Set([
  'GreatDome', 'DrumLattices', 'Axial0', 'Axial180', 'LightWall', 'Lattices',
  'Tower_WN', 'Tower_WS', 'Tower_EN', 'Tower_ES', 'Sanctuary', 'WestWindow',
  'UpperWesternWindows', 'EntranceFront', 'SouthPorch', 'WindowReturns0', 'WindowReturns1'
])
const churchSides = new Set([
  'StoneAisles', 'SouthernGalleries0', 'SouthernGalleries180', 'CrownHall0', 'CrownHall180',
  'OuterBayWestSouth', 'OuterBayEastSouth', 'OuterBayWestNorth', 'OuterBayEastNorth',
  'CrownWN', 'CrownWS', 'CrownEN', 'CrownES'
])
const forecourt = new Set([
  'ImperialBronze', 'PatriarchalSteps', 'CivicPale', 'CivicGreen',
  'Stoa_0', 'Stoa_1', 'Stoa_2', 'Stoa_3'
])

// These silhouettes frame the two long views along the Mese. The slope
// beyond the roadworks shares one model with the paving underfoot, while
// each of its flanking arcades is instanced separately. Keep the bend and
// its roofline together, using the small authored bays at their far level.
function vistaRange(name) {
  if (name==='StreetEnd' || /^FarMese\d+(?:_Join\d+)?$/.test(name)) return 240
  // Looking east through the Milion, the brick wall, arcade and paving
  // form one backdrop. Without them the sky shows through at street level.
  if (name==='Milion' || name==='ImperialBronze') return 218
  if (name==='OuterHouse' || name==='Stoa_3' || name==='SouthStoaStreet') return 184
  return 0
}

function sightline(routes) {
  const mile = routes?.Headway?.Mile
  const stalls = routes?.Exchange?.Stalls
  if (!mile || !stalls) return null
  const dx = stalls[0]-mile[0], dy = stalls[1]-mile[1]
  const length = Math.hypot(dx,dy)
  if (length < 1) return null
  return eye => {
    const x=eye.x-mile[0], y=eye.z-mile[1]
    const along=(x*dx+y*dy)/length
    return along>=-26 && along<=length+64 && Math.abs(x*dy-y*dx)<length*21
  }
}

function placements(model, light) {
  const [lo, hi] = model.bounds
  const box = new THREE.Box3(new THREE.Vector3(lo[0], lo[2], lo[1]), new THREE.Vector3(hi[0], hi[2], hi[1]))
  return model.instances.map((row, slot) => {
    const matrix = matrixFor(row)
    const hull = box.clone().applyMatrix4(matrix)
    const size = hull.getSize(new THREE.Vector3())
    return { slot, matrix, hull, radius: size.length() * .5, limit: row[7] || 1000, tag: row[8] }
  }).filter(instance => instance.tag !== 'Interpretation' && !(light && instance.tag === 'Dust'))
}

export class District {
  constructor(scene, data, profile = 'high') {
    this.scene = scene
    this.data = data
    this.profile = profiles[profile]
    this.lamps = lampBatches(data)
    this.onMese = sightline(data.routes)
    this.levels = []
    this.models = []
    this.queue = []
    this.pending = 0
    this.bytes = 0
    this.faults = []
    this.clock = 0
    this.frustum = new THREE.Frustum()
    this.eye = new THREE.Matrix4()
    this.position = new THREE.Vector3(Infinity, 0, 0)
    this.aim = new THREE.Quaternion()
    this.dirty = true
    this.stats = {}
    for (const [name, model] of Object.entries(data.models)) {
      const items = placements(model, this.profile === profiles.light)
      if (!items.length) continue
      const levels = model.levels.map(info => ({
        name, info, model, capacity: items.length, bytes: geometryBytes(info),
        last: -1, needed: Infinity, count: 0, mesh: null, loading: false
      }))
      this.levels.push(...levels)
      // The reduced wheels and dishes drop their wicks. Keep them at
      // conversation distance on Light, including the matching vessel.
      const nearLamp = this.lamps.fixtures.has(model) || this.lamps.glass.has(model)
      const detail = nearLamp && this.profile === profiles.light ? 5.5 :
        detailRange(this.profile, model, items.length, items[0].radius, data.surfaces)
      if (this.profile === profiles.light && name === 'GreatDome') {
        this.crown = items[0].hull.getCenter(new THREE.Vector3())
      }
      this.models.push({ name, items, levels, detail, vista:vistaRange(name),
        shell: churchShell.has(name), side: churchSides.has(name), court: forecourt.has(name) })
    }
  }

  async init(onProgress) {
    const state = illuminationFor(this.data.surfaces)
    const [maps, contacts] = await Promise.all([
      textures(this.data, this.profile === profiles.light, onProgress),
      counterContacts(this.data, asset, state, this.scene, this.models)
    ])
    this.textures = maps
    this.contacts = contacts
    this.materials = surfaceMaterials(this.textures, this.lamps)
    return this
  }

  startJobs() {
    while (this.pending < 6 && this.queue.length) {
      const level = this.queue.shift()
      if (level.mesh || level.loading || level.error) continue
      level.loading = true
      this.pending++
      loadGeometry(level.model, level.info).then(geometry => {
        if (this.closed) return geometry.dispose()
        this.materials.prepare(geometry, level.model)
        const pane = this.lamps.glass.has(level.model)
        const mesh = new THREE.InstancedMesh(geometry, pane ? this.materials.glass : this.materials.lit, level.capacity)
        mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage)
        mesh.name = level.name
        if (!pane && this.materials.needsDepth(level.model)) mesh.customDepthMaterial = this.materials.depth
        mesh.visible = false
        mesh.boundingSphere = new THREE.Sphere()
        level.extent = new THREE.Box3()
        mesh.receiveShadow = true
        this.scene.add(mesh)
        level.mesh = mesh
        this.bytes += level.bytes
        if (this.contacts) this.bytes += this.contacts.prepare(level)
      }).catch(error => {
        level.error = error
        this.faults.push(level.name)
        console.error(level.name, error)
      }).finally(() => {
        this.dirty = true
        this.pending--
        level.loading = false
        this.startJobs()
      })
    }
  }

  discard(level) {
    if (this.contacts) this.bytes -= this.contacts.discard(level)
    this.scene.remove(level.mesh)
    level.mesh.geometry.dispose()
    level.mesh.dispose()
    this.bytes -= level.bytes
    level.mesh = null
  }

  release() {
    this.closed = true
    this.queue = []
    for (const level of this.levels) if (level.mesh) this.discard(level)
    for (const map of Object.values(this.textures || {})) map?.dispose?.()
    this.materials?.lit.dispose()
    this.materials?.glass.dispose()
    this.materials?.depth.dispose()
    this.contacts?.release()
  }

  update(camera, dt, force = false) {
    const eye = camera.position
    this.clock += dt
    if (this.materials) this.materials.flame.value = 1 + .032 * Math.sin(this.clock * 21) + .062 * Math.sin(this.clock * 13)
    if (!force && !this.dirty && !this.contacts?.changed() && this.position.distanceToSquared(eye) < .1 &&
        Math.abs(this.aim.dot(camera.quaternion)) > .99962) return
    camera.updateMatrixWorld()
    this.eye.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse)
    this.frustum.setFromProjectionMatrix(this.eye)
    this.position.copy(eye)
    this.aim.copy(camera.quaternion)
    this.dirty = false
    const { range, small, memory } = this.profile
    const light = this.profile === profiles.light
    const shadowRange = light ? 10 : 21
    const buildingRange = light ? 40 : 48
    const buildingRadius = light ? 4 : 2.5
    const crown = this.crown
    // Begin streaming before the doorway of the Zeuxippos vestibule
    // frames the church. Use one range for all parts of the silhouette.
    const approach = crown && Math.hypot(eye.x - crown.x, eye.z - crown.z) < 182
    // The nave hides the far side from the square. Looking down the nave
    // axis, the entrance front hides both flanks behind its 72 m span.
    const side = approach ? eye.z - crown.z : 0
    const flank = Math.abs(side) > 32
    const longView = this.onMese?.(eye)
    for (const l of this.levels) {
      l.needed = Infinity
      l.count = 0
      l.casts = false
      l.extent?.makeEmpty()
    }
    let visible = 0, missing = 0, draws = 0, triangles = 0
    this.contacts?.begin()
    for (const entry of this.models) {
      const full = entry.levels[0], distant = entry.levels.at(-1)
      const church = approach && (entry.shell || (entry.side && flank))
      // From the Milion, keep both the railings and their supporting arches
      // across the far side of the square.
      const reach = Math.max(range,longView ? entry.vista : 0,approach && entry.court ? 152 : 0)
      for (const item of entry.items) {
        const { hull, radius, limit } = item
        const dist = hull.distanceToPoint(eye)
        // Tiny, emissive wicks are visible well beyond their projected size.
        if (dist > limit || (item.tag !== 'Wick' && radius * 900 < small * dist)) continue
        if (dist > reach) {
          if (!church) continue
          if ((side > 40 && hull.max.z < crown.z) || (side < -40 && hull.min.z > crown.z)) continue
        }
        const cast = full.model.casts && ((dist < shadowRange && radius > .075) ||
          (dist < buildingRange && radius > buildingRadius))
        if (!cast && !this.frustum.intersectsBox(hull)) continue
        const want = dist < entry.detail * Math.min(1, radius + .38) ? full : distant
        const fallback = want === full ? distant : full
        want.needed = Math.min(want.needed, dist - Math.min(8, radius) * .75)
        let active = want
        if (!active.mesh && fallback.mesh) active = fallback
        if (!active.mesh) { missing++; continue }
        active.casts ||= cast
        active.extent.union(hull)
        active.mesh.setMatrixAt(active.count++, item.matrix)
        if (item.contactLevel !== undefined) item.contactLevel = active
        visible++
      }
    }
    this.queue.length = 0
    for (const l of this.levels) {
      if (isFinite(l.needed) && !l.mesh && !l.error && !l.loading) this.queue.push(l)
      if (!l.mesh) continue
      l.mesh.visible = l.count > 0
      if (!l.count) continue
      l.last = this.clock
      l.mesh.count = l.count
      // Test each visible batch against both the main camera and each
      // sun cascade. Leave room for awning and flame displacement.
      l.extent.getBoundingSphere(l.mesh.boundingSphere)
      l.mesh.boundingSphere.radius += .22
      l.mesh.castShadow = l.casts
      l.mesh.instanceMatrix.needsUpdate = true
      draws++
      triangles += l.count * l.info.triangles
    }
    this.queue.sort((a, b) => a.needed - b.needed)
    const maxBytes = memory * 1048576
    if (this.bytes > maxBytes) {
      const unused = this.levels.filter(l => l.mesh && !l.count).sort((a, b) => a.last - b.last)
      for (const l of unused) {
        this.discard(l)
        if (this.bytes <= maxBytes) break
      }
    }
    this.startJobs()
    this.stats = {
      visible, draws, triangles, missing, loading: this.queue.length + this.pending,
      memory: Math.round(this.bytes / 1048576), errors: this.faults.length
    }
    this.contacts?.draw(eye, this.frustum, this.stats)
  }

  async warm(camera, progress) {
    this.update(camera, 0, true)
    const initial = Math.max(1, this.stats.loading)
    while (this.stats.loading) {
      await new Promise(resolve => setTimeout(resolve, 24))
      this.update(camera, 0)
      progress?.(1 - this.stats.loading / initial)
    }
    if (this.faults.length) throw Error('Missing models ' + this.faults.slice(0, 3).join(', '))
  }
}

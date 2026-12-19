import * as THREE from 'three'

export const tableDefault = .8

// The grading wipe changes the lighting between two renders of one frame.
// A stationary camera must see the change without another visibility pass.
export function setTableContact(state, value) {
  state.tableStrength ??= { value: tableDefault }
  state.tableStrength.value = value
  if (state.tableMaterial) state.tableMaterial.visible = value > 0
}

function coating(texture, state) {
  const strength = state.tableStrength ??= { value: tableDefault }
  const material = new THREE.ShaderMaterial({
    transparent: true, depthTest: true, depthWrite: false, visible: strength.value > 0,
    polygonOffset: true, polygonOffsetUnits: -2, polygonOffsetFactor: -.025,
    uniforms: { strength, shade: { value: texture } },
    vertexShader: `
      attribute vec4 contact;
      varying vec4 stamp;
      varying vec3 offset;
      void main() {
        stamp = contact;
        offset = cameraPosition - position;
        gl_Position = projectionMatrix * viewMatrix * vec4(position, 1.);
      }
    `,
    fragmentShader: `
      uniform highp sampler2DArray shade;
      uniform float strength;
      varying vec4 stamp;
      varying vec3 offset;
      void main() {
        float blocked = texture(shade, stamp.xyz).r;
        float plane = 1. - smoothstep(.005, .013, abs(stamp.w));
        float near = 1. - smoothstep(4., 7., length(offset));
        float alpha = 1. - pow(max(.02, 1. - blocked * plane), strength);
        alpha = min(.86, alpha) * near;
        #ifdef TONE_MAPPING
          // Direct canvas output blends after tone mapping and encoding.
          alpha = 1. - sqrt(1. - alpha);
        #endif
        gl_FragColor = vec4(0., 0., 0., alpha);
      }
    `
  })
  state.tableMaterial = material
  return material
}

// Project only onto authored tables, boards and their coverings. Avoid lip
// geometry on dishes, utensils, nearby walls and objects standing on top.
const finishes = new Set(['MilkCloth', 'Flax', 'Cinnabar', 'Pine', 'Wood', 'Cedar', 'Lapis', 'Bark',
  'Indigo', 'PeelWood', 'LeatherRed', 'FloorBoard'])

// Clip in the receiver's plane so the contact cannot cross a gap or turn a
// whole plank into overdraw. Contact.w records rise above the base.
function clip(input, out, n, axis, bound, sign) {
  if (!n) return 0
  let a = input[n-1], da = sign*(a[axis] - bound), count = 0
  for (let k=0; k<n; k++) {
    const b = input[k], db = sign*(b[axis] - bound)
    if ((da < 0) !== (db < 0)) {
      const t = da / (da-db), v = out[count++]
      for (let j=0; j<7; j++) v[j] = a[j] + (b[j]-a[j])*t
    }
    if (db >= 0) out[count++].set(b)
    a = b
    da = db
  }
  return count
}

function projector() {
  // A triangle clipped against four boundaries has seven corners at most.
  const polygon = () => Array.from({length:8}, () => new Float64Array(7))
  const source = polygon(), temp = polygon()
  const emit = (a,v) => a.push(v[0],v[1],v[2],v[3],v[4],v[5],v[6])
  return (points, shape) => {
    const { center:p, sizeX, sizeZ, sin, cos, layer, vertices } = shape
    let crop = false
    for (let j=0; j<3; j++) {
      const q = points[j], v = source[j], x = q.x - p.x, z = q.z - p.z
      v[0] = q.x
      v[1] = q.y
      v[2] = q.z
      v[3] = .5 + (x*cos + z*sin) / sizeX
      v[4] = .5 + (z*cos - x*sin) / sizeZ
      v[5] = layer
      v[6] = q.y - p.y
      if (v[3] < 0 || v[3] > 1 || v[4] < 0 || v[4] > 1) crop = true
    }
    let n = 3
    if (crop) for (let axis=3; axis<=4; axis++) {
      n = clip(source,temp,n,axis,0,1)
      n = clip(temp,source,n,axis,1,-1)
    }
    for (let i=2; i<n; i++) {
      emit(vertices,source[0])
      emit(vertices,source[i-1])
      emit(vertices,source[i])
    }
  }
}

// Origin and horizontal axes are stored in the receiver matrix. District
// placements have yaw and independent scale, with no pitch or roll.
function traceReceiver(g, table, footprints, allowed, reverse = false) {
  const { position, aSurface } = g.attributes, index = g.index.array
  const m = table.matrix.elements, xyz = position.array, ids = aSurface.array
  const height = i => xyz[i*3+1] * m[5] + m[13]
  const x = i => xyz[i*3] * m[0] + xyz[i*3+2] * m[8] + m[12]
  const z = i => xyz[i*3] * m[2] + xyz[i*3+2] * m[10] + m[14]
  footprints.sort((a,b) => a.center.y - b.center.y)
  const floor = footprints[0].center.y, top = footprints.at(-1).center.y
  const project = projector()
  const points = [new THREE.Vector3(),new THREE.Vector3(),new THREE.Vector3()]
  for (let i=0; i<index.length; i+=3) {
    const a = index[i]
    if (!allowed[ids[a]]) continue
    const b = index[i+(reverse ? 2 : 1)], c = index[i+(reverse ? 1 : 2)]
    const ay = height(a), by = height(b), cy = height(c)
    const low = Math.min(ay,by,cy) - .013, high = Math.max(ay,by,cy) + .013
    if (low > top || high < floor) continue
    const ax = x(a), bx = x(b), cx = x(c), az = z(a), bz = z(b), cz = z(c)
    if ((bz-az)*(cx-ax) - (bx-ax)*(cz-az) <= 1e-8) continue
    const left = Math.min(ax,bx,cx), right = Math.max(ax,bx,cx)
    const back = Math.min(az,bz,cz), front = Math.max(az,bz,cz)
    for (const shape of footprints) {
      const { center:p, radius:r } = shape
      if (p.y > high) break
      if (p.y < low || p.x+r < left || p.x-r > right || p.z+r < back || p.z-r > front) continue
      points[0].set(ax,ay,az)
      points[1].set(bx,by,bz)
      points[2].set(cx,cy,cz)
      project(points,shape)
    }
  }
}

// An item can stream in after its table or be culled at a different distance.
// The compact index buffer selects only the goods actually on the table
// and the exact geometry level currently shown for the receiver.
function receiverGeometry(level, tables, allowed) {
  const blocks = []
  let total = 0
  for (const [table, items] of tables) {
    const shapes = items.map(row => ({ ...row, vertices: [] }))
    traceReceiver(level.mesh.geometry, table, shapes, allowed)
    // A few double-sided cedar shelves have reversed winding. Seek a
    // reverse face only if no front face supports this placement. Both
    // sides of a lined cloth must never darken the same texel twice.
    const backs = shapes.filter(row => !row.vertices.length)
    if (backs.length) traceReceiver(level.mesh.geometry, table, backs, allowed, true)
    for (const shape of shapes) {
      if (!shape.vertices.length) continue
      const count = shape.vertices.length / 7
      blocks.push({ ...shape, table, start: total, count, active:false })
      total += count
    }
  }
  if (!total) return
  const array = new Float32Array(total * 7)
  for (const block of blocks) {
    array.set(block.vertices, block.start * 7)
    delete block.vertices
  }
  const storage = new THREE.InterleavedBuffer(array, 7)
  const geometry = new THREE.BufferGeometry()
  geometry.setAttribute('position', new THREE.InterleavedBufferAttribute(storage, 3, 0))
  geometry.setAttribute('contact', new THREE.InterleavedBufferAttribute(storage, 4, 3))
  const Index = total > 65534 ? Uint32Array : Uint16Array
  const index = new THREE.BufferAttribute(new Index(total), 1).setUsage(THREE.DynamicDrawUsage)
  geometry.setIndex(index)
  geometry.setDrawRange(0,0)
  geometry.computeBoundingSphere()
  return { geometry, blocks, bytes:array.byteLength + index.array.byteLength }
}

function draw(group, eye, frustum) {
  const { level, blocks, mesh } = group
  let dirty = false
  for (const block of blocks) {
    // District visibility may reuse a camera within .32 m and .055 rad.
    const distance = block.center.distanceTo(eye)
    block.hull.radius = block.radius + .33 + distance * .056
    const active = block.table.contactLevel === level && !!block.good.contactLevel &&
      distance < 7.5 + block.radius && frustum.intersectsSphere(block.hull)
    if (active !== block.active) {
      dirty = true
      block.active = active
    }
  }
  if (dirty) {
    const g = mesh.geometry, index = g.index
    let n = 0
    for (const b of blocks) if (b.active) {
      for (let j=0; j<b.count; j++) index.array[n++] = b.start+j
    }
    g.setDrawRange(0,n)
    index.needsUpdate = true
    mesh.visible = n > 0
  }
}

function collect(config, models) {
  const byName = new Map(models.map(m => [m.name, m]))
  const groups = new Map(), marked = new Set()
  for (const [name, rows] of Object.entries(config.tables)) {
    const owner = byName.get(name)
    if (!owner) continue
    const tables = new Map()
    for (const [instance, layer, slot, y] of rows) {
      const table = owner.items.find(q => q.slot === instance)
      const [key, span] = config.shapes[layer]
      const object = byName.get(key)
      const good = object?.items.find(q => q.slot === slot)
      if (!good || !table) continue
      const [x,z,,degrees,sx,sz] = object.levels[0].model.instances[slot]
      const angle = degrees * Math.PI / 180
      const center = new THREE.Vector3(x,y,z), sizeX = sx * span, sizeZ = sz * span
      const radius = .5 * Math.hypot(sizeX,sizeZ)
      const hull = new THREE.Sphere(center, radius)
      const shape = { good, center, sizeX, sizeZ, layer, radius, hull, sin: Math.sin(angle), cos: Math.cos(angle) }
      if (!tables.has(table)) tables.set(table, [])
      tables.get(table).push(shape)
      marked.add(table)
      marked.add(good)
    }
    if (tables.size) groups.set(name, tables)
  }
  return { groups, marked }
}

export async function counterContacts(data, asset, state, scene, models) {
  const cfg = data.contacts
  if (!cfg) return null
  if (cfg.version !== 1 || !cfg.shapes?.length || cfg.size !== 96) {
    throw Error('Rebuild tabletop contact with Develop.cmd PrepareRPG.')
  }
  const { groups, marked } = collect(cfg, models)
  if (!groups.size) return null
  const buffer = await (await asset(cfg.path)).arrayBuffer()
  if (buffer.byteLength !== cfg.size**2 * cfg.shapes.length) throw Error('Damaged tabletop contact.')
  const map = new THREE.DataArrayTexture(new Uint8Array(buffer), cfg.size, cfg.size, cfg.shapes.length)
  map.format = THREE.RedFormat
  map.magFilter = THREE.LinearFilter
  map.minFilter = THREE.LinearMipmapLinearFilter
  map.generateMipmaps = true
  map.anisotropy = 2
  map.needsUpdate = true
  const material = coating(map, state)
  const allowed = data.surfaces.map(row => finishes.has(row.name))
  const loaded = new Map()
  let last = material.visible
  return {
    changed: () => last !== material.visible,
    prepare(level) {
      const tables = groups.get(level.name)
      if (!tables) return 0
      const part = receiverGeometry(level, tables, allowed)
      if (!part) return 0
      const mesh = new THREE.Mesh(part.geometry, material)
      mesh.name = 'Tabletop · ' + level.name
      mesh.renderOrder = -2
      mesh.visible = false
      scene.add(mesh)
      loaded.set(level, { mesh, level, blocks:part.blocks, bytes:part.bytes })
      return part.bytes
    },
    discard(level) {
      const group = loaded.get(level)
      if (!group) return 0
      scene.remove(group.mesh)
      group.mesh.geometry.dispose()
      loaded.delete(level)
      return group.bytes
    },
    begin() {
      for (const item of marked) item.contactLevel = null
    },
    draw(eye, frustum, stats) {
      last = material.visible
      for (const group of loaded.values()) {
        draw(group, eye, frustum)
        if (group.mesh.visible && material.visible) {
          stats.draws++
          stats.triangles += group.mesh.geometry.drawRange.count / 3
        }
      }
    },
    release() {
      for (const level of loaded.keys()) this.discard(level)
      if (state.tableMaterial === material) delete state.tableMaterial
      material.dispose()
      map.dispose()
    }
  }
}

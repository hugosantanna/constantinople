import * as THREE from 'three'
import { asset } from './assets.mjs'
import { readTakes, sample, writePose } from './streets.mjs'

const profiles = {
  light: { range: 43, near: 0, medium: 5, low: 16, shadow: 0 },
  high: { range: 76, near: 6, medium: 16, low: 36, shadow: 25 },
  study: { range: 95, near: 12, medium: 27, low: 53, shadow: 42 }
}
const skin = `
uniform highp sampler2D crowdBones;
attribute float aResident;
attribute vec4 aJoints0;
attribute vec4 aWeights0;
#ifdef FINE_SKIN
  attribute vec4 aJoints1;
  attribute vec4 aWeights1;
#endif
mat3x4 joint(float index) {
  ivec2 p = ivec2(int(index) * 3, int(aResident));
  return mat3x4(texelFetch(crowdBones, p, 0),
                texelFetch(crowdBones, p + ivec2(1,0), 0),
                texelFetch(crowdBones, p + ivec2(2,0), 0));
}
mat3x4 deformation() {
  vec4 w = aWeights0;
  #ifndef FINE_SKIN
    w /= max(.001, dot(w, vec4(1.)));
  #endif
  mat3x4 pose = joint(aJoints0.x) * w.x;
  if (w.y > 0.) pose += joint(aJoints0.y) * w.y;
  if (w.z > 0.) pose += joint(aJoints0.z) * w.z;
  if (w.w > 0.) pose += joint(aJoints0.w) * w.w;
  #ifdef FINE_SKIN
    if (aWeights1.x > 0.) pose += joint(aJoints1.x) * aWeights1.x;
    if (aWeights1.y > 0.) pose += joint(aJoints1.y) * aWeights1.y;
    if (aWeights1.z > 0.) pose += joint(aJoints1.z) * aWeights1.z;
    if (aWeights1.w > 0.) pose += joint(aJoints1.w) * aWeights1.w;
  #endif
  return pose;
}
`

function poseMaterial(base, bones, fine) {
  const mat = base ? base.clone() : new THREE.MeshDepthMaterial({
    depthPacking: THREE.RGBADepthPacking, side: THREE.DoubleSide
  })
  // Reuse the district's atlas and current light volumes. Calculate the
  // same deformation in the colour pass and in each sun cascade.
  mat.defines = { ...base?.defines }
  if (fine) mat.defines.FINE_SKIN = 1
  mat.customProgramCacheKey = () => 'people-' + (base?.customProgramCacheKey() || 'depth') + '-' + fine
  mat.onBeforeCompile = (shader, renderer) => {
    base?.onBeforeCompile(shader, renderer)
    shader.uniforms.crowdBones = { value: bones }
    shader.vertexShader = skin + shader.vertexShader
      .replace('attribute float aLoose;', 'const float aLoose = 0.;')
      .replace('attribute float aLined;', 'const float aLined = 0.;')
      .replace(/void main\(\s*\)\s*\{/, 'void main() { mat3x4 activePose = deformation();')
      .replace('#include <beginnormal_vertex>', 'vec3 objectNormal = normalize(vec4(normal, 0.) * activePose);')
      .replace('#include <begin_vertex>', 'vec3 transformed = vec4(position, 1.) * activePose;')
  }
  return mat
}

export function unpackPerson(buffer, model, level, capacity) {
  const { vertices: n, triangles: m } = level
  const Index = n <= 65535 ? Uint16Array : Uint32Array
  if (buffer.byteLength !== n * 40 + m * 3 * Index.BYTES_PER_ELEMENT) throw Error('Invalid skin ' + level.path)
  const bytes = new Uint8Array(buffer), words = new Uint16Array(buffer), signed = new Int8Array(buffer)
  const xyz = new Float32Array(n*3), source = new Float32Array(buffer, 0, n*10)
  const rgb = new Uint8Array(n*3), normals = new Int8Array(n*3)
  const tex = new Uint16Array(n*2), surfaces = new Uint16Array(n)
  const sets = level.fine ? 2 : 1
  const joints = Array.from({ length: sets }, () => new Uint8Array(n*4))
  const weights = joints.map(() => new Uint8Array(n*4))
  for (let i=0; i<n; i++) {
    const b = i*40
    for (let k=0; k<3; k++) {
      xyz[i*3+k] = source[10*i+k]
      normals[i*3+k] = signed[b+16+k]
      rgb[i*3+k] = bytes[b+20+k]
    }
    tex[i*2] = words[20*i+6]
    tex[i*2+1] = words[20*i+7]
    surfaces[i] = model.palette[bytes[b+19]]
    for (let g=0; g<sets; g++) for (let k=0; k<4; k++) {
      joints[g][4*i+k] = bytes[b+24+g*4+k]
      weights[g][4*i+k] = bytes[b+32+g*4+k]
    }
  }
  const geo = new THREE.BufferGeometry()
  geo.setAttribute('position', new THREE.BufferAttribute(xyz, 3))
  geo.setAttribute('color', new THREE.BufferAttribute(rgb, 3, true))
  geo.setAttribute('normal', new THREE.BufferAttribute(normals, 3, true))
  geo.setAttribute('uv', new THREE.Float16BufferAttribute(tex, 2))
  geo.setAttribute('aSurface', new THREE.BufferAttribute(surfaces, 1))
  for (let i=0; i<sets; i++) {
    geo.setAttribute('aJoints' + i, new THREE.BufferAttribute(joints[i], 4))
    geo.setAttribute('aWeights' + i, new THREE.BufferAttribute(weights[i], 4, true))
  }
  const rows = new THREE.InstancedBufferAttribute(new Float32Array(capacity), 1)
  rows.setUsage(THREE.DynamicDrawUsage)
  geo.setAttribute('aResident', rows)
  geo.setIndex(new THREE.BufferAttribute(new Index(buffer, n*40), 1))
  return geo
}

const binary = async path => (await asset(path)).arrayBuffer()
const origin = new THREE.Vector3(), rotation = new THREE.Quaternion()
const scale = new THREE.Vector3(), matrix = new THREE.Matrix4(), up = new THREE.Vector3(0,1,0)
const viewProjection = new THREE.Matrix4()
const body = new THREE.Sphere()

export class Crowd {
  constructor(scene, district, profile) {
    this.scene = scene
    this.district = district
    this.quality = profiles[profile] || profiles.high
    const data = district.data.residents
    this.pose = {}
    this.width = Math.max(...Object.values(data.models).map(m => m.joints)) * 12
    const height = data.paths.length
    this.storage = new Float32Array(this.width * height)
    this.bones = new THREE.DataTexture(this.storage, this.width/4, height, THREE.RGBAFormat, THREE.FloatType)
    this.bones.needsUpdate = true
    this.frustum = new THREE.Frustum()
    this.materials = [false,true].map(fine => ({
      lit: poseMaterial(district.materials.lit, this.bones, fine),
      depth: poseMaterial(null, this.bones, fine)
    }))
    this.jobs = new Set()
    this.errors = []
    this.groups = {}
    this.on = true
    this.stats = {}
    for (const [key, info] of Object.entries(data.models)) {
      const capacity = data.paths.filter(p => p.name === key).length
      const levels = info.levels.map((l, index) => ({
        ...l, fine: index === 0, key, capacity, box: new THREE.Box3()
      }))
      this.groups[key] = { key, info, capacity, levels }
    }
  }

  request(record, target, path, build) {
    if (record[target] || record.failed || this.disposed) return
    const task = binary(path).then(bytes => {
      if (!this.disposed) {
        build(bytes)
        this.district.dirty = true
      }
    }).catch(error => {
      record.failed = true
      this.errors.push(error.message)
      console.warn('Skipping incomplete resident', error.message)
    }).finally(() => this.jobs.delete(task))
    record[target] = task
    this.jobs.add(task)
  }

  need(group, level) {
    this.request(group, 'animation', group.info.motion, bytes => { group.tracks = readTakes(bytes, group.info) })
    this.request(level, 'loading', level.path, bytes => {
      const geometry = unpackPerson(bytes, group.info, level, group.capacity)
      const shading = this.materials[Number(level.fine)]
      const mesh = level.mesh = new THREE.InstancedMesh(geometry, shading.lit, level.capacity)
      mesh.name = 'Resident · ' + group.key
      mesh.customDepthMaterial = shading.depth
      mesh.receiveShadow = true
      mesh.visible = false
      mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage)
      mesh.boundingSphere = new THREE.Sphere()
      this.scene.add(mesh)
    })
  }

  async warm(c, camera) {
    this.update(c, camera, 0)
    await Promise.all([...this.jobs])
    this.update(c, camera, 0)
  }

  update(c, camera, dt = 0) {
    const profile = this.quality
    this.sim = c.street
    this.sim.advance(dt, c)
    this.frustum.setFromProjectionMatrix(viewProjection.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse))
    for (const group of Object.values(this.groups)) for (const level of group.levels) {
      level.count = 0
      level.casts = false
      level.box.makeEmpty()
    }
    let visible = 0, missing = 0, calls = 0, triangles = 0
    if (this.on) for (const actor of this.sim.people) {
      if (!actor.enabled) continue
      const group = this.groups[actor.name]
      const n = sample(actor, this.sim.alpha, this.pose)
      const d = Math.hypot(n.x-camera.position.x, n.y-camera.position.z, n.z+.92-camera.position.y)
      if (d > profile.range) continue
      body.center.set(n.x, n.z+.98, n.y)
      body.radius = actor.role === 2 ? 4.8 : 1.38 * actor.scale
      const casts = d < profile.shadow
      if (!casts && !this.frustum.intersectsSphere(body)) continue
      const last = group.levels.length - 1
      const lod = Math.min(last, d < profile.near ? 0 : d < profile.medium ? 1 : d < profile.low ? 2 : 3)
      const target = group.levels[lod]
      if (!target.mesh) this.need(group, target)
      const level = target.mesh ? target : group.levels.find(l => l.mesh)
      if (!group.tracks || !level) { missing++; continue }
      const row = visible++
      writePose(this.storage, this.width*row, n, group.tracks)
      const mesh = level.mesh
      level.casts ||= casts
      level.box.expandByPoint(body.center)
      const attr = mesh.geometry.attributes.aResident
      attr.setX(level.count, row)
      origin.set(n.x, n.z, n.y)
      rotation.setFromAxisAngle(up, Math.PI/2 - n.a)
      scale.setScalar(actor.scale)
      mesh.setMatrixAt(level.count++, matrix.compose(origin, rotation, scale))
      triangles += level.triangles
    }
    for (const group of Object.values(this.groups)) for (const level of group.levels) {
      if (!level.mesh) continue
      const mesh = level.mesh
      mesh.visible = level.count > 0
      if (!mesh.visible) continue
      calls++
      mesh.count = level.count
      mesh.castShadow = level.casts
      level.box.getBoundingSphere(mesh.boundingSphere)
      mesh.boundingSphere.radius += group.info.joints > 65 ? 4.8 : 1.65
      mesh.instanceMatrix.needsUpdate = true
      mesh.geometry.attributes.aResident.needsUpdate = true
    }
    if (visible) this.bones.needsUpdate = true
    this.stats = { visible, loading: this.jobs.size, missing, calls, triangles, errors: this.errors.length }
  }

  release() {
    this.disposed = true
    this.bones.dispose()
    for (const pair of this.materials) { pair.lit.dispose(); pair.depth.dispose() }
    for (const group of Object.values(this.groups)) for (const { mesh } of group.levels) {
      if (!mesh) continue
      mesh.removeFromParent()
      mesh.geometry.dispose()
      mesh.dispose()
    }
  }
}

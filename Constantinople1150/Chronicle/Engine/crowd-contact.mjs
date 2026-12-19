import * as THREE from 'three'

const {smoothstep, clamp} = THREE.MathUtils
const left = new THREE.Vector3(), right = new THREE.Vector3()
const heel = new THREE.Vector3(), toe = new THREE.Vector3(), size = new THREE.Vector3()
const matrix = new THREE.Matrix4()

// The pose rows already contain the inverse rest transform. Apply the
// relevant bone to a measured rest-space landmark exactly as the GPU does.
export function landmark(point, poses, offset, world, result) {
  const i = offset + 12 * point[0], x = point[1], y = point[2], z = point[3]
  return result.set(
    poses[i]*x + poses[i+1]*y + poses[i+2]*z + poses[i+3],
    poses[i+4]*x + poses[i+5]*y + poses[i+6]*z + poses[i+7],
    poses[i+8]*x + poses[i+9]*y + poses[i+10]*z + poses[i+11]
  ).applyMatrix4(world)
}

function paving(ground, x, z, base) {
  const y = ground.height(x, z) ?? base
  return Math.abs(y - base) < .37 ? y : base
}

// One draw for the whole street. Each foot follows the animated toes and
// heel, and the wider shadow fades at a greater distance than the soles.
export class StreetContact {
  constructor(scene, capacity, light) {
    this.feet = light ? 7 : 15
    this.reach = light ? 15 : 24
    const geometry = new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2)
    this.cover = new THREE.InstancedBufferAttribute(new Float32Array(3*capacity), 1)
    this.cover.setUsage(THREE.DynamicDrawUsage)
    geometry.setAttribute('aCover', this.cover)
    const material = new THREE.ShaderMaterial({
      transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetUnits: -1,
      vertexShader: `
        attribute float aCover;
        varying vec3 vPad;
        void main() {
          vPad = vec3(uv * 2. - 1., aCover);
          gl_Position = projectionMatrix * modelViewMatrix * instanceMatrix * vec4(position,1.);
        }`,
      fragmentShader: `
        varying vec3 vPad;
        void main() {
          float d = max(0., 1. - dot(vPad.xy, vPad.xy));
          gl_FragColor = vec4(.001, .001, .001, vPad.z * d * d);
          #include <colorspace_fragment>
        }`
    })
    const mesh = this.mesh = new THREE.InstancedMesh(geometry, material, 3*capacity)
    mesh.name = 'Street · boot contact'
    mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage)
    mesh.frustumCulled = mesh.visible = false
    mesh.renderOrder = -1
    mesh.count = 0
    scene.add(mesh)
  }

  clear() {
    this.mesh.count = 0
  }

  pad(x, y, z, yaw, width, length, opacity) {
    if (opacity < .009) return
    const i = this.mesh.count++
    this.cover.setX(i, opacity)
    matrix.makeRotationY(yaw).scale(size.set(width, 1, length)).setPosition(x, y + .028, z)
    this.mesh.setMatrixAt(i, matrix)
  }

  sole(back, front, center, world, poses, offset, scale, ground, base, opacity) {
    landmark(back, poses, offset, world, heel)
    landmark(front, poses, offset, world, toe)
    center.lerpVectors(heel, toe, .48)
    if (opacity < .01) return
    const floor = paving(ground, center.x, center.z, base)
    const yaw = Math.atan2(toe.x - heel.x, toe.z - heel.z)
    const lift = clamp(Math.min(heel.y, toe.y) - floor, 0, .2)
    this.pad(center.x, floor, center.z, yaw, scale * .32 + lift, scale * .55 + lift,
      .59 * opacity * (1 - lift / .2) ** 2)
  }

  add(ground, actor, pose, distance, marks, poses, offset, world, opacity) {
    if (distance >= this.reach || actor.seated) return
    const s = actor.scale
    let x = pose.x, z = pose.y
    if (marks && (distance < this.feet || actor.role === 2)) {
      const weight = opacity * (1 - smoothstep(distance, this.feet * .68, this.feet))
      this.sole(marks.heel_l, marks.toe_l, left, world, poses, offset, s, ground, pose.z, weight)
      this.sole(marks.heel_r, marks.toe_r, right, world, poses, offset, s, ground, pose.z, weight)
      // Only the stationed work cycles displace the whole root. For walking
      // residents keep the broad pad centred so it does not sway with gait.
      if (actor.role === 2) {
        x = (left.x + right.x) * .5
        z = (left.z + right.z) * .5
      }
    } else if (actor.role === 2) return
    const broad = opacity * (1 - smoothstep(distance, this.reach * .68, this.reach))
    this.pad(x, paving(ground, x, z, pose.z), z, 0, 1.24 * s, 1.24 * s, .305 * broad)
  }

  commit() {
    const mesh = this.mesh
    mesh.visible = mesh.count > 0
    if (mesh.visible) mesh.instanceMatrix.needsUpdate = this.cover.needsUpdate = true
    return mesh.count
  }

  release() {
    this.mesh.removeFromParent()
    this.mesh.geometry.dispose()
    this.mesh.material.dispose()
    this.mesh.dispose()
  }
}

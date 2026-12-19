import * as THREE from 'three'
import { clamp } from './ground.mjs'

const foot = new THREE.Vector3(), toe = new THREE.Vector3()

// Soft, short-range light loss under boots supplements the directional
// shadow in the deep arcade. Follow each sole independently on uneven paving.
export class FootContact {
  constructor(scene, actors) {
    this.pads = []
    this.geometry = new THREE.PlaneGeometry(1, 1)
    this.geometry.rotateX(-Math.PI / 2)
    const pad = (actor, joint, ball) => {
      const mat = new THREE.ShaderMaterial({
        transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetUnits: -1,
        uniforms: { amount: { value: joint ? .56 : .32 } },
        vertexShader: `
          varying vec2 st;
          void main() {
            st = 2. * uv - 1.;
            gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.);
          }`,
        fragmentShader: `
          varying vec2 st;
          uniform float amount;
          void main() {
            float d = max(0., 1. - dot(st, st));
            gl_FragColor = vec4(.001,.001,.001,amount * d * d);
            #include <colorspace_fragment>
          }`
      })
      const mesh = new THREE.Mesh(this.geometry, mat)
      mesh.visible = false
      this.pads.push({ mesh, actor, joint, ball })
      scene.add(mesh)
    }
    for (const actor of Object.values(actors)) {
      pad(actor)
      for (const s of ['l', 'r']) {
        const ankle = actor.object.getObjectByName('foot_' + s)
        const toeBase = actor.object.getObjectByName('ball_' + s)
        if (ankle && toeBase) pad(actor, ankle, toeBase)
      }
    }
  }

  update(ground, camera) {
    for (const { mesh, actor, joint, ball } of this.pads) {
      const body = actor.object
      mesh.visible = body.visible && body.position.distanceToSquared(camera.position) < 32 ** 2
      if (!mesh.visible) continue
      if (!joint) {
        mesh.position.copy(body.position)
        mesh.position.y += .039
        mesh.scale.set(1.33, 1, 1.24)
        continue
      }
      foot.setFromMatrixPosition(joint.matrixWorld)
      toe.setFromMatrixPosition(ball.matrixWorld)
      mesh.rotation.y = Math.atan2(toe.x - foot.x, toe.z - foot.z)
      mesh.position.lerpVectors(foot, toe, .42)
      const floor = ground.height(mesh.position.x, mesh.position.z) ?? body.position.y
      const elevation = Math.abs(floor - body.position.y) > .48 ? body.position.y : floor
      const raised = clamp(Math.min(foot.y - .084, toe.y - .045) - elevation, 0, .35)
      mesh.position.y = elevation + .035
      mesh.material.uniforms.amount.value = .68 * Math.pow(1 - raised / .35, 2.3)
      mesh.scale.set(.32 + raised, 1, .57 + raised)
    }
  }

  release() {
    for (const { mesh } of this.pads) {
      mesh.material.dispose()
      mesh.removeFromParent()
    }
    this.geometry.dispose()
  }
}

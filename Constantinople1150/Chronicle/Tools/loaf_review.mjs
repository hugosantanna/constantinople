import * as THREE from 'three'

// along the original view, height above the loaf, lateral offset (metres), FOV
const views = {
  offer:[.48,.45,0,27],
  crown:[.095,.48,0,29],
  side:[.40,.18,.22,28],
  rim:[.48,.035,-.04,26],
  under:[.45,-.179,0,25]
}

export async function review({hour,weather,pose}) {
  const {rain,camera,finish,renderer,scene} = window.blocking.stage
  await rain.set(weather)
  rain.clock.paused = true
  await window.shot('anna',{hour,time:pose})
  let crust
  scene.traverseVisible(part => {
    if (part.name === 'loaf_HotCrust') crust = part
  })
  if (!crust) throw Error('Expected Anna to present the bread')
  const target = new THREE.Vector3(0,.062,0).applyMatrix4(crust.matrixWorld)
  const up = new THREE.Vector3(0,1,0).transformDirection(crust.matrixWorld)
  const front = camera.position.clone().sub(target).projectOnPlane(up).normalize()
  const side = front.clone().cross(up)
  const gl = renderer.getContext(), old = renderer.info.autoReset
  const captures = {}
  function take(name) {
    camera.updateMatrixWorld()
    renderer.info.reset()
    finish.render(scene,camera)
    const {calls,triangles} = renderer.info.render
    const png = renderer.domElement.toDataURL('image/png').split(',')[1]
    captures[name] = {calls,triangles,png,eye:camera.position.toArray(),fov:camera.fov}
  }
  try {
    renderer.info.autoReset = false
    take('wide')
    finish.tune({aperture:0})
    for (const [name,[along,height,across,fov]] of Object.entries(views)) {
      camera.position.copy(target).addScaledVector(up,height)
        .addScaledVector(front,along).addScaledVector(side,across)
      camera.fov = fov
      camera.lookAt(target)
      camera.updateProjectionMatrix()
      take(name)
    }
    return {captures,gl:gl.getError(),target:target.toArray(),up:up.toArray()}
  } finally {
    renderer.info.autoReset = old
  }
}

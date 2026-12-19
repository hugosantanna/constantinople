import { Vector3 } from 'three'
import { controls } from './face-field.mjs'

const v=new Vector3()
const dimension=controls.length*3

// For each control remember a surface sample on each side of the face.
// Find it from the response of the real bind geometry, without hardcoded
// vertex indices. The position on screen follows the posed skin in a blink.
export function pinsFor(face) {
  const head=face.parts.find(p=>p.mesh.userData.finish.startsWith('Portrait'))
  if (!head) return null
  const {ids,terms,points}=head.field
  const marks=controls.map(()=>[null,null])
  for(let j=0;j<ids.length;j++) {
    const side=points[3*j]<0?0:1
    for(let k=0;k<controls.length;k++) {
      const start=j*dimension*4+3*k
      const power=terms[start]**2+terms[start+1]**2+terms[start+2]**2
      if (power>(marks[k][side]?.power??0)) marks[k][side]={power,id:ids[j]/3}
    }
  }
  return (key,camera,canvas)=>{
    let closest
    for(const sample of marks[controls.indexOf(key)]) {
      if (!sample) continue
      head.mesh.getVertexPosition(sample.id,v)
      v.applyMatrix4(head.mesh.matrixWorld)
      const distance=camera.position.distanceToSquared(v)
      if (distance>=(closest?.distance??Infinity)) continue
      v.project(camera)
      if (Math.abs(v.z)>1) continue
      closest={distance,x:(v.x+1)*.5*canvas.clientWidth,y:(1-v.y)*.5*canvas.clientHeight}
    }
    return closest
  }
}

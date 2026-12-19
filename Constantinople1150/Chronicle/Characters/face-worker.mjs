import { makeField } from './face-field.mjs'

// Build the differential basis off the drawing thread. The arrays sent in
// are copies of the bind pose. Editing never detaches a render buffer.
self.onmessage=event=>{
  const {meshes,profile,controls}=event.data
  try {
    const transfers=[]
    const fields=meshes.map(({position,normal},index)=>{
      const f=makeField(position,normal,profile,controls)
      for(const v of [f.ids,f.points,f.neutralNormals,f.terms]) transfers.push(v.buffer)
      postMessage({loaded:index+1,total:meshes.length})
      return f
    })
    postMessage({fields},transfers)
  } catch(error) {
    postMessage({error:error.message})
  }
}

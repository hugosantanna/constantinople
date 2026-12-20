import { fire } from './water-slip.mjs'

// Bake row zero at UV v = 0 once. ImageData writes bypass the canvas
// transform in GLTFExporter, so relying on upload-time flipY would invert
// the fish and slip after export.
function orient(bytes,width,height) {
  const stride=width*4,row=new Uint8Array(stride)
  for(let y=0;y<height>>1;y++) {
    const a=y*stride,b=(height-1-y)*stride
    row.set(bytes.subarray(a,a+stride))
    bytes.copyWithin(a,b,b+stride)
    bytes.set(row,b)
  }
}
self.onmessage=({data:names})=>{
  for(const name of names) {
    const m=fire(name)
    for(const a of [m.base,m.normal,m.orm]) orient(a,m.w,m.h)
    self.postMessage(m,[m.base.buffer,m.normal.buffer,m.orm.buffer])
  }
  self.close()
}

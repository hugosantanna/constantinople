import * as THREE from 'three'
import { lensLimit, lensRadius } from '../Engine/lens.mjs'

const quad=(basis,fs,more={},toneMapped=false)=>new THREE.ShaderMaterial({
    vertexShader:basis.vertexShader,fragmentShader:fs,uniforms:{...basis.uniforms,...more},
    depthTest:false,depthWrite:false,toneMapped
})

// Actual meshes at three depths. Bright pinpoints, fine wires, occluded
// horizontal lines and near bars expose different one-layer errors.
function board(width,height) {
    const scene = new THREE.Scene()
    const camera = new THREE.PerspectiveCamera(27,width/height,.045,100)
    const [X,,,,,Y] = camera.projectionMatrix.elements
    const geo = new THREE.PlaneGeometry()
    const rect = (z,u,v,w,h,rgb,angle=0)=>{
        const m = new THREE.MeshBasicMaterial({ color:new THREE.Color(...rgb), toneMapped:false })
        const o = new THREE.Mesh(geo,m)
        o.scale.set(w*2*z/X,h*2*z/Y,1)
        o.position.set((2*u-1)*z/X,(1-2*v)*z/Y,-z)
        o.rotation.z=angle
        scene.add(o)
        return o
    }
    const ink=[.004,.007,.013], pale=[.95,.76,.5], orange=[.65,.078,.035], sky=[.29,.62,.96]
    rect(8,.5,.5,1.1,1.2,[.022,.041,.069])
    for (let i=0;i<14;i++) rect(7.96,.038+i*.039,.34,.0024,.55,i%2?sky:pale)
    for (let i=0;i<10;i++) {
        const side=1+i%5
        rect(7.96,.06+i*.098,.90,side/width,side/height,[5.8,2,.22])
    }
    rect(7.97,.75,.34,.45,.54,pale)
    rect(7.94,.246,.64,.45,.014,[1.6,1.6,1.6])
    rect(7.96,.5,.753,.9,.108,[.18,.23,.26])
    rect(1.3,.20,.36,.194,.58,ink,.04)
    rect(1.296,.20,.36,.15,.43,[.112,.167,.202],.04)
    for(let j=0;j<16;j++) rect(1.289,.19,.196+j*.021,.071,.003, j%2?orange:pale,.04)
    for(let i=0;i<6;i++) rect(1.3,.366+i*.011,.32,.00165,.51,i%2?ink:orange)
    rect(1.3,.75,.316,.41,.39,[.056,.139,.21])
    for(let i=0;i<16;i++) rect(1.297,.565+.024*i,.32,.003,.311,sky,.05)
    rect(.69,.672,.45,.104,.724,ink,-.044)
    rect(.685,.87,.438,.112,.669,orange)
    rect(.69,.485,.44,.004,.69,[.96,.97,1.])
    rect(.685,.322,.584,.004,.56,[2.3,.73,.12],1.08)
    scene.updateMatrixWorld()
    return {scene,camera,dispose(){
        for(const o of scene.children)o.material.dispose()
        geo.dispose()
    }}
}

const shot=(r)=>r.domElement.toDataURL('image/png').split(',')[1]

// Shift the entrance pupil around the actual scene. Offset each projection
// back onto the same focus plane. Average linear light into float32 targets
// before encoding, with no bloom, vignette or artificial grain in this test.
async function pupil(r,f,scene,camera,count) {
    const size=f.size, u=f.grade.uniforms
    const lens=u.lens.value, limit=u.limit.value, distance=f.settings.focus
    const M=camera.projectionMatrix.clone(), P=camera.position.clone()
    const radius=2*lens*distance/(size.y*M.elements[5])
    const original=f.present
    const previous={value:null}, weight={value:1}
    const base=f.grade.fragmentShader
    const prefix=base.slice(0,base.lastIndexOf('void main()'))
    if (!prefix.includes('vec3 resolvedAt(')) throw Error('Recheck the linear HDR capture')
    const average=quad(f.grade, prefix+`
    uniform sampler2D previous;
    uniform float contribution;
    void main() {
    float z = metric(at);
    vec3 hdr = resolvedAt(z,occlusion(z));
    vec3 prior = textureLod(previous,at,0.).rgb;
    gl_FragColor = vec4(mix(prior,hdr,contribution),1.);
    }`,{previous,contribution:weight})
    const display=quad(f.grade,prefix+`
    uniform sampler2D previous;
    void main() {
        vec3 hdr = textureLod(previous,at,0.).rgb;
        gl_FragColor=vec4(grade(hdr),1.);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
    }`,{previous},true)
    const depth=quad(f.grade,prefix+`
    void main() {
        float z=metric(at);
        float r=lens*(1.-focus/z);
        gl_FragColor=vec4(.5+.5*clamp(r/limit,-1.,1.),min(1.,.5/z),step(limit,abs(r)),1.);
    }`)
    original.call(f,depth,null)
    const map=shot(r)
    const targets=[0,1].map(()=>new THREE.WebGLRenderTarget(size.x,size.y,{
        type:THREE.FloatType,depthBuffer:false,minFilter:THREE.NearestFilter,magFilter:THREE.NearestFilter
    }))
    r.setRenderTarget(targets[0])
    r.clear()
    let dst=1, half, error=0
    const anchor=P.clone().addScaledVector(camera.getWorldDirection(new THREE.Vector3()),distance)
    const pin=anchor.clone().project(camera)
    const m=new THREE.Vector3()
    f.present=function(material,target){
        if(material!==this.grade || target!==null)return original.call(this,material,target)
        previous.value=targets[1-dst].texture
        original.call(this,average,targets[dst])
        previous.value=targets[dst].texture
        dst=1-dst
    }
    try {
        for(let i=0;i<count;i++){
            const pair=Math.floor(i/2), j=(pair*2)%(count/2)+Math.floor(pair/(count/4))
            const a=pair*1.9416110387254666, b=radius*Math.sqrt((j+.5)/(count/2))*(i%2?-1:1)
            const dx=Math.cos(a)*b,dy=Math.sin(a)*b
            camera.position.copy(P)
            camera.translateX(dx)
            camera.translateY(dy)
            camera.projectionMatrix.elements[8]=M.elements[8]-M.elements[0]*dx/distance
            camera.projectionMatrix.elements[9]=M.elements[9]-M.elements[5]*dy/distance
            camera.projectionMatrixInverse.copy(camera.projectionMatrix).invert()
            camera.updateMatrixWorld()
            error=Math.max(error,m.copy(anchor).project(camera).distanceTo(pin)*Math.max(size.x,size.y))
            weight.value=1/(i+1)
            f.render(scene,camera)
            if(i+1===count/2){
                original.call(f,display,null)
                half=shot(r)
            }
            if(i%8===7)await new Promise(resolve=>requestAnimationFrame(resolve))
        }
        original.call(f,display,null)
        return {frames:{half,reference:shot(r),coc:map},radius,lens,limit,distance,error}
    }finally{
        camera.position.copy(P)
        camera.projectionMatrix.copy(M)
        camera.projectionMatrixInverse.copy(M).invert()
        camera.updateMatrixWorld()
        f.present=original
        for(const item of [average,display,depth,...targets])item.dispose()
        r.setRenderTarget(null)
    }
}

// Repeat both lens paths against exactly the same resolved HDR attachment.
// Full-frame timings also include the district, shadows and shared passes.
async function timing(renderer, f, scene, camera, frames) {
  const gl = renderer.getContext()
  const pixel = new Uint8Array(4)
  const sync = () => {
    gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,pixel)
    const code = gl.getError()
    if (code) throw Error('WebGL ' + code)
  }
  const {width,height} = renderer.domElement
  const result = {}
  for (const full of [false,true]) {
    const batches = [[],[]]
    for (let i=0; i<7; i++) {
      for (const method of i%2 ? [1,0] : [0,1]) {
        await new Promise(resolve=>requestAnimationFrame(resolve))
        f.tune({layered:method})
        const draw = full ? () => f.render(scene,camera) : method ?
          () => f.drawLens(width,height) : () => f.present(f.grade,null)
        draw()
        sync()
        const start = performance.now()
        for (let j=0; j<frames; j++) draw()
        sync()
        if (i) batches[method].push((performance.now()-start)/frames)
      }
    }
    result[full ? 'frame' : 'lens'] = {classic:batches[0], layered:batches[1]}
  }
  return result
}

// Offset projection, leaving light coordinates and all motion frozen.
// Every second frame should match its predecessor two frames back
// after compensating for exactly one pixel of horizontal camera travel.
function pan(renderer, f, scene, camera, method) {
  const gl = renderer.getContext(), w = gl.drawingBufferWidth, h = gl.drawingBufferHeight
  const rgb = new Uint8Array(w*h*4), hist = new Uint32Array(256)
  let older = new Float32Array(w*h), last = older.slice(), next = older.slice()
  let integer = 0, half = 0, count = 0
  f.tune({layered:method})
  const old = camera.view && {...camera.view}, aspect = camera.aspect
  try {
    for (let i=0; i<10; i++) {
      camera.setViewOffset(w,h,.5*i,0,w,h)
      camera.updateMatrixWorld()
      f.render(scene,camera)
      gl.readPixels(0,0,w,h,gl.RGBA,gl.UNSIGNED_BYTE,rgb)
      for (let k=0; k<next.length; k++) {
        const j=k*4
        next[k]=.2126*rgb[j]+.7152*rgb[j+1]+.0722*rgb[j+2]
      }
      if (i>1) for (let y=12;y<h-12;y++) for (let x=12;x<w-13;x++) {
        const k=y*w+x
        const e=Math.abs(next[k]-older[k+1])
        integer+=e
        hist[Math.min(255,Math.round(e))]++
        half+=Math.abs(next[k]-.5*(last[k]+last[k+1]))
        count++
      }
      const temp=older
      older=last
      last=next
      next=temp
    }
    let cumulative=0, p95=0
    while (p95<255 && (cumulative+=hist[p95])<.95*count) p95++
    return {integer:integer/count, half:half/count, p95}
  } finally {
    camera.view=old
    camera.aspect=aspect
    camera.updateProjectionMatrix()
    camera.updateMatrixWorld()
  }
}

export async function render({name,count,bench,motion,focus,aperture}) {
    const {stage:s}=window.blocking
    const {renderer:r,finish:f}=s
    const {width,height}=r.domElement
    const test=name==='board'?board(width,height):null
    const {scene,camera}=test||s
    const restore={...f.settings}, auto=r.shadowMap.autoUpdate
    const saved=r.toneMappingExposure
    if(!f.enabled)throw Error('HDR is required for the study')
    const gl = r.getContext(), driver = gl.getExtension('WEBGL_debug_renderer_info')
    const result={frames:{}, gpu:gl.getParameter(driver?.UNMASKED_RENDERER_WEBGL || gl.RENDERER),
        size:[gl.drawingBufferWidth,gl.drawingBufferHeight],samples:f.hdr.samples}
    try {
        const tune={bloom:0,vignette:0,grain:0,layered:0}
        if(test){
            const distance=1.3
            const strength=.95*lensLimit(height)/lensRadius(camera.projectionMatrix.elements[5],height,distance,1)
            Object.assign(tune,{focus:distance,aperture:strength,contact:0,antialias:0,sharpness:0})
            r.toneMappingExposure=1
        }
        if(focus) tune.focus=focus
        if(aperture) tune.aperture=aperture
        f.tune(tune)
        f.render(scene,camera)
        r.shadowMap.autoUpdate=false
        f.render(scene,camera)
        result.frames.classic=shot(r)
        result.settings={...f.settings}
        if(count){
            const {frames,...props}=await pupil(r,f,scene,camera,count)
            Object.assign(result.frames,frames)
            result.optics=props
        }
        f.tune({aperture:0})
        f.render(scene,camera)
        result.frames.pinhole=shot(r)
        f.tune({...result.settings,layered:1})
        f.render(scene,camera)
        result.frames.layered=shot(r)
        if(motion){
            result.motion={classic:pan(r,f,scene,camera,0),layered:pan(r,f,scene,camera,1)}
        }
        if(bench){
            f.tune({bloom:restore.bloom,vignette:restore.vignette,grain:restore.grain})
            r.shadowMap.autoUpdate=auto
            f.render(scene,camera)
            result.timing=await timing(r,f,scene,camera,bench)
        }
        return result
    }finally{
        f.tune(restore)
        r.shadowMap.autoUpdate=auto
        r.toneMappingExposure=saved
        test?.dispose()
    }
}

import * as THREE from 'three'
import { ActorMotion } from './temporal-actors.mjs'

// No persistent preference. Only the explicit experiment flag opens this path.
export function temporalMode(enabled, params = new URLSearchParams(globalThis.location?.search)) {
  return enabled && params.get('temporal') === 'motion' ? 'motion' : 'off'
}

const vertexShader = `
varying vec2 at;
void main() {
  at = uv;
  gl_Position = vec4(position.xy,0.,1.);
}`

const fragmentShader = `
varying vec2 at;
uniform highp sampler2D source;
uniform highp sampler2D depth;
uniform highp sampler2D past;
uniform highp sampler2D velocity;
uniform bool useActors;
uniform vec2 planes;
uniform vec2 pixel;
uniform float exposure;
uniform mat4 reprojection;
uniform float confidence;
uniform float scale;
uniform float average;

vec3 compressColor(vec3 c) {
  float y = dot(c,vec3(.25,.5,.25));
  return vec3(y,.5*(c.r-c.b),c.g-y) / (1. + abs(y));
}
vec3 expandColor(vec3 c) {
  float y = c.x, co = c.y, cg = c.z;
  return vec3(y+co-cg,y+cg,y-co-cg) / max(.00001,1.-abs(y));
}
float distanceToCamera(float z) {
  return planes.x*planes.y / (planes.y - z*(planes.y-planes.x));
}

vec3 combine(vec3 current, float z, float d) {
  // The unjittered pixel centre maps to a previous view-space depth d*p.w.
  vec4 p = reprojection * vec4(at*2.-1.,2.*z-1.,1.);
  if (p.w <= 0. || abs(p.z) > p.w*1.00001) return current;
  vec2 from = p.xy * .5/p.w + .5;
  float predicted = d * p.w;
  // An opaque actor can pass behind a wall, or a blade can pass in front
  // of the actor. Accept skeletal motion only where the main depth agrees.
  bool activeBody=false, iris=false;
  if(useActors) {
    vec4 tracked=textureLod(velocity,at,0.);
    if(tracked.z!=0. && abs(tracked.w - d) < .0025 + .0025*d) {
      from=at+tracked.xy*pixel;
      predicted=abs(tracked.z);
      iris=tracked.z<0.;
      activeBody=true;
    }
  }
  if (any(lessThan(from,.5*pixel)) || any(greaterThan(from,1.-.5*pixel))) return current;
  float pixelSpeed=length((from-at)/pixel);
  // A static camera adds no new spatial samples of the district. Let moving
  // flags, flames and rain use their current colour in a stationary shot.
  if(!activeBody && pixelSpeed<.01) return current;
  vec2 old = from / pixel - .5;
  vec2 pos = floor(old), f = old-pos;
  vec2 dx = vec2(pixel.x,0.), dy = vec2(0.,pixel.y);
  // Near a silhouette, estimate the surface slope using the closer of
  // each pair of depth differences. Bilinear history taps are tested
  // independently so a newly revealed surface inherits no foreground.
  float hx = min(abs(distanceToCamera(textureLod(depth,at-dx,0.).r)-d),
                 abs(distanceToCamera(textureLod(depth,at+dx,0.).r)-d));
  float hy = min(abs(distanceToCamera(textureLod(depth,at-dy,0.).r)-d),
                 abs(distanceToCamera(textureLod(depth,at+dy,0.).r)-d));
  float tolerance = .0018 + predicted * (.0025 + .6 * scale) + min(.025 * predicted,1.15*(hx+hy));
  vec4 oldColor = vec4(0.);
  ivec2 bounds = textureSize(past,0)-1;
  for(int y=0;y<2;y++) for(int x=0;x<2;x++) {
    ivec2 q=clamp(ivec2(pos)+ivec2(x,y),ivec2(0),bounds);
    vec4 h=texelFetch(past,q,0);
    float gate=1.-smoothstep(.66,1.2,abs(h.a-predicted)/tolerance);
    float w=(x==0?1.-f.x:f.x)*(y==0?1.-f.y:f.y)*gate;
    oldColor += vec4(h.rgb,1.)*w;
  }
  if(oldColor.a<=.83) return current;

  // Clamp history along its colour vector, preserving hue near bright glass
  // and beneath rapidly moving faces. Work in a luma-compressed space.
  vec3 oldC=compressColor(oldColor.rgb/oldColor.a);
  vec3 center=compressColor(current), lo=center, hi=center, sum=vec3(0.), squares=vec3(0.);
  for(int y=-1;y<=1;y++) for(int x=-1;x<=1;x++) {
    vec3 c=compressColor(textureLod(source,at+pixel*vec2(x,y),0.).rgb);
    lo=min(lo,c); hi=max(hi,c);
    sum+=c; squares+=c*c;
  }
  vec3 mu=sum/9.;
  vec3 sigma=sqrt(max(vec3(0.),squares/9.-mu*mu));
  // Dark, nearly flat walls can contain more signed display dither than
  // actual scene detail. The 1:2:1 luminance cancels that RGB offset.
  if (sigma.x<=.00045) return current;
  vec3 width=1.25*sigma+vec3(.001,.00055,.00055);
  lo=min(center,max(lo,mu-width));
  hi=max(center,min(hi,mu+width));
  vec3 mid=.5*(lo+hi), span=.5*(hi-lo)+.0001;
  vec3 rel=abs((oldC-mid)/span);
  float outside=max(max(rel.x,rel.y),rel.z);
  vec3 clipped=mid+(oldC-mid)/max(1.,outside);
  float reject=smoothstep(.014,.122,length(oldC-clipped));
  float motion=smoothstep(2.,24.,pixelSpeed);
  float keep=confidence*(1.-.24*motion)*(1.-.84*reject)*smoothstep(.83,1.,oldColor.a);
  keep*=smoothstep(.00045,.0025,sigma.x);
  if (iris) {
    // A catchlight can move over a nearly stationary eye. Preserve both
    // its leading edge and the dark iris immediately behind it.
    float toe=.32/max(.1,exposure);
    float a=dot(current,vec3(.25,.5,.25));
    float b=dot(oldColor.rgb/oldColor.a,vec3(.25,.5,.25));
    float peak=max(0.,max(a,b));
    keep*=1.-.95*smoothstep(.4,.72,sqrt(peak/(peak+toe)));
  }
  if (!activeBody) {
    // Colour agreement matters most near integer offsets. Half-pixel shifts
    // sample different sides of a real edge even with correct reprojection.
    float toe=.32/max(.1,exposure);
    vec3 ca=max(vec3(0.),current), cb=max(vec3(0.),oldColor.rgb/oldColor.a);
    float change=length(sqrt(ca/(ca+toe))-sqrt(cb/(cb+toe)));
    vec2 fraction=f*(1.-f);
    float phase=clamp(4.*(fraction.x+fraction.y),0.,1.);
    float speed=smoothstep(.01,.17,pixelSpeed);
    float strength=1.-smoothstep(.011,.03+.133*phase*speed,change);
    keep*=speed*max(strength,.43);
  }
  return expandColor(mix(center,clipped,keep));
}
void main() {
  vec3 cur=textureLod(source,at,0.).rgb;
  float z=textureLod(depth,at,0.).r;
  float d=distanceToCamera(z);
  if (average > 0.) cur = mix(cur,textureLod(past,at,0.).rgb,average);
  else if (confidence > 0.) cur=combine(cur,z,d);
  gl_FragColor=vec4(cur,d);
}`

// Each history target stores linear HDR colour and distance in metres.
// Depth for lens, focus picker and contact shading stays in Finish.hdr.
export class Temporal {
  constructor(finish) {
    this.finish = finish
    this.frames = 0
    this.reason = 'first'
    this.delay = 200
    this.prior = new THREE.Matrix4()
    this.projection = new THREE.Matrix4()
    this.position = new THREE.Vector3()
    this.orientation = new THREE.Quaternion()
    this.bodies = new ActorMotion()
    this.pair = [0,1].map(() => new THREE.WebGLRenderTarget(1,1,{
      type:THREE.HalfFloatType, depthBuffer:false
    }))
    const uniforms = this.inputs = {
      velocity:{value:null}, useActors:{value:false}, past:{value:null},
      source:{value:finish.hdr.texture}, depth:{value:finish.hdr.depthTexture},
      pixel:{value:new THREE.Vector2()}, planes:{value:new THREE.Vector2()}, exposure:{value:1},
      reprojection:{value:new THREE.Matrix4()}, confidence:{value:0}, scale:{value:0}, average:{value:0}
    }
    this.pass = new THREE.ShaderMaterial({uniforms,vertexShader,fragmentShader,depthWrite:false,depthTest:false})
  }

  reset(reason = 'cut') {
    this.frames = 0
    this.reason = reason
  }

  discontinuity(scene,camera,cut,now) {
    if (!this.frames) return this.reason
    if (this.camera!==camera || this.scene!==scene) return 'scene'
    if (this.cut!==cut) return 'cut'
    if (now-this.last>this.delay) return 'pause'
    if (this.position.distanceToSquared(camera.position)>.65**2) return 'move'
    if (Math.abs(this.orientation.dot(camera.quaternion))<.998) return 'turn'
    const p = camera.projectionMatrix.elements, q = this.projection.elements
    if (Math.abs(p[0]/q[0]-1)>.047 || Math.abs(p[5]/q[5]-1)>.047 ||
        p[10]!==q[10] || p[14]!==q[14]) return 'lens'
    if (Math.abs(p[8]-q[8])>.15 || Math.abs(p[9]-q[9])>.15) return 'shift'
    if (Math.abs(Math.log2(this.inputs.exposure.value/this.exposure))>.5) return 'exposure'
    return ''
  }

  store() {
    this.inputs.past.value = this.pair[0].texture
    this.finish.present(this.pass,this.pair[1])
    this.pair.reverse()
    return this.pair[0]
  }

  // Freeze the pose and illumination. Integrate a regular subpixel grid in
  // linear light. A centre sample last leaves the ordinary depth available
  // to the post effects, comparison wipe and focus picker. The larger grid
  // is the offline convergence check used by Tools/temporal_review.
  tripod(scene,camera,w,h,side) {
    this.reset('tripod')
    const u = this.inputs, f = this.finish, r = f.renderer
    u.confidence.value = 0
    u.velocity.value = null
    u.useActors.value = false
    const shadow = r.shadowMap, update = shadow.autoUpdate
    const p = camera.projectionMatrix.elements
    const px = p[8], py = p[9]
    const samples = side*side
    try {
      for (let i=0; i<samples; i++) {
        const k = (i+1+Math.floor(samples/2))%samples
        // Keep the unshifted inverse projection for shadow fitting.
        p[8] = px + 2*(((k%side)+.5)/side-.5)/w
        p[9] = py + 2*((Math.floor(k/side)+.5)/side-.5)/h
        r.setRenderTarget(f.hdr)
        r.render(scene,camera)
        shadow.autoUpdate = false
        u.average.value = i/(i+1)
        this.store()
      }
    } finally {
      p[8] = px
      p[9] = py
      shadow.autoUpdate = update
    }
    return this.pair[0]
  }

  render(scene,camera,w,h,mode,cut) {
    const f = this.finish, r = f.renderer, u = this.inputs
    if (this.pair[0].width!==w || this.pair[0].height!==h) {
      this.reset('size')
      for (const target of this.pair) target.setSize(w,h)
    }
    u.pixel.value.set(1/w,1/h)
    u.planes.value.set(camera.near,camera.far)
    u.exposure.value = Math.max(.0001,r.toneMappingExposure)
    u.scale.value = 2/(h*camera.projectionMatrix.elements[5])
    if (mode==='tripod' || mode==='reference') return this.tripod(scene,camera,w,h,mode==='tripod'?3:5)

    camera.updateMatrixWorld()
    this.reason = this.discontinuity(scene,camera,cut,performance.now())
    if (this.reason) this.reset(this.reason)
    u.average.value = 0
    u.confidence.value = this.frames ? .47 : 0
    u.reprojection.value.copy(this.prior).multiply(camera.matrixWorld).multiply(camera.projectionMatrixInverse)

    // Use natural camera motion. A projection offset on every live frame
    // introduced shimmer on fine locks, even after reprojection.
    r.setRenderTarget(f.hdr)
    r.render(scene,camera)
    u.velocity.value = this.bodies.render(r,scene,camera,w,h,!this.frames)
    u.useActors.value = !!u.velocity.value
    const output = this.store()
    this.frames++
    this.scene = scene
    this.camera = camera
    this.cut = cut
    this.position.copy(camera.position)
    this.orientation.copy(camera.quaternion)
    this.projection.copy(camera.projectionMatrix)
    this.prior.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse)
    this.last = performance.now()
    this.exposure = u.exposure.value
    return this.frames===1 ? f.hdr : output
  }

  release() {
    this.bodies.release()
    this.pass.dispose()
    for (const target of this.pair) target.dispose()
  }
}

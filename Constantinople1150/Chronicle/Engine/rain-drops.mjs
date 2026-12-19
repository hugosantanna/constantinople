import * as THREE from 'three'
import { Eaves } from './eaves.mjs'

// Each instance has an arrival point, time and speed. The same hash drives
// the flight, the small water crown and the expanding wave on the stone.
// Recentring the volume only wraps points beyond its transparent fringe.
const vertex = `
attribute vec4 seed;
#ifdef EAVE
  attribute vec4 eave;
  uniform float drip;
#endif
uniform highp sampler2D roofs;
uniform vec4 region;
uniform vec4 fall;       // time, rain, wetness, wind
uniform vec3 sky;
uniform float night;
uniform vec2 pixels;
uniform vec4 lamps[4];
uniform float span;
varying vec2 uvLocal;
varying vec3 tint;
varying float strength;
varying float life;
const vec2 wind = vec2(.854,-.52);

vec2 hash(vec2 p) {
  vec3 a = fract(p.xyx * vec3(.0973,.1031,.1030));
  a += dot(a, a.yzx + 33.33);
  return fract((a.xx+a.yz)*a.zy);
}

float heightAt(vec2 loc) {
  vec2 uv = (loc - region.xy) / region.zw;
  ivec2 size = textureSize(roofs, 0);
  ivec2 ij = clamp(ivec2(floor(uv*vec2(size))), ivec2(0), size-1);
  return texelFetch(roofs, ij, 0).r;
}

void main() {
  gl_Position = vec4(2.,2.,2.,1.);
  uvLocal = position.xy;
  tint = vec3(0.);
  strength = life = 0.;
  float seconds = fall.x;
  #ifdef EAVE
    // A large drop leaves a fixed site under an overhang. Free fall
    // covers the distance to the street in sqrt(2h/g) seconds.
    vec2 xy = eave.xy;
    vec2 tag = hash(floor(xy*15.7));
    float radius = length(xy-cameraPosition.xz);
    float fade = 1.-smoothstep(6.,8.5,radius);
    if (fade<=0. || drip<.002) return;
    float h = eave.z-eave.w;
    float flight = sqrt(max(.01,h)/4.905);
    float duration = flight + .07 + .65*tag.y;
    float phase = seconds/duration + tag.x;
    float t = fract(phase)*duration;
    float gate = hash(vec2(17.74*tag.x, floor(phase))).y;
    if (t >= flight || gate > min(1.,drip*1.6)) return;
    float older = max(0.,t-.022);
    float tailHeight = min(h,4.905*(t*t-older*older) + .013);
    float z = max(eave.w,eave.z-4.905*t*t);
    vec3 p = vec3(xy.x,z,xy.y);
    vec4 v = viewMatrix*vec4(p,1.);
    if (v.z>-.28) return;
    vec4 head = projectionMatrix*v;
    vec4 tail = projectionMatrix*(v+viewMatrix*vec4(0.,tailHeight,0.,0.));
    vec2 along = (head.xy/head.w - tail.xy/tail.w) * pixels;
    vec2 across = normalize(vec2(-along.y,along.x)+vec2(1.e-7));
    vec4 point = mix(tail,head,position.y*.5+.5);
    point.xy += across*(position.x*clamp(9./(-v.z),2.2,4.4))*point.w/pixels;
    gl_Position = point;
    strength = (.26+.18*tag.x)*fade*smoothstep(.0,.036,t)*smoothstep(.3,1.3,-v.z);
  #else
  float speed = 5.7 + seed.z*3.1;
  float period = 11.6 / speed;
  float phase = seconds / period + seed.w;
  float cycle = floor(phase);
  float since = fract(phase)*period;
  #ifdef IMPACT
    if (since > .265) return;
    cycle -= 1.;
  #endif

  vec2 byteSeed = seed.xy*512. + vec2(9.37,-13.16)*cycle;
  vec2 cell = hash(byteSeed);
  vec2 relative = mod(cell*span - cameraPosition.xz + .5*span,span) - .5*span;
  vec2 anchor = cameraPosition.xz + relative;
  float radius = length(relative);
  float fade = 1. - smoothstep(.365*span, .493*span, radius);
  if (fade <= 0.) return;

  float surface = heightAt(anchor);
  if (surface > cameraPosition.y + 7.) return;
  float offset = (.61 + .68*seed.z) * fade;
  vec3 p = vec3(anchor.x, surface, anchor.y);
  #ifdef IMPACT
    if (radius>7.8 || surface>=cameraPosition.y-.08) return;
    float a = heightAt(anchor + vec2(.119,0.));
    float b = heightAt(anchor - vec2(.119,0.));
    float c = heightAt(anchor + vec2(0.,.119));
    float d = heightAt(anchor - vec2(0.,.119));
    if (max(max(abs(a-b),abs(c-d)),max(abs(a-surface),abs(c-surface)))>.075) return;
    fade *= 1. - smoothstep(4.,7.8,radius);
    #ifdef CROWN
      if (since>.122) return;
      float up = .71 + seed.y * .46;
      life = clamp(since/.122,0.,1.);
      vec2 right = vec2(viewMatrix[0].x,viewMatrix[2].x);
      p.xz += right*position.x*(.009 + .028*life);
      p.y += .004 + (position.y*.5+.5)*max(.008,since*(up-4.9*since));
      strength = .51 * fade * offset * (1.-life*life);
    #else
      life = since/.265;
      vec2 q = position.xy*(.009+(.041+seed.z*.04)*life);
      p.xz += q;
      p.y += .005 + dot(q,vec2(a-b,c-d))/.238;
      float basin = smoothstep(-.009,.01,(a+b+c+d)*.25-surface);
      strength = (.04 + .42*fall.z) * (.3+.7*basin) * fade * offset * (1.-life) * smoothstep(0.,.08,life);
    #endif
    gl_Position = projectionMatrix * viewMatrix * vec4(p,1.);
  #else
    float until = period-since;
    float gust = fall.w*(1.21+.27*sin(seconds*1.51)+.22*sin(.652*seconds));
    // Land at the same stone regardless of the wind. If the trajectory
    // passes above an arcade, check that column too before drawing.
    vec3 velocity = vec3(wind.x*gust, -speed, wind.y*gust);
    p -= velocity*until;
    if (p.y+.012 < heightAt(p.xz) || p.y+1.05 < heightAt(p.xz-velocity.xz*.13)) return;
    vec4 v = viewMatrix * vec4(p,1.);
    if (v.z>-.32) return;
    vec4 head = projectionMatrix * v;
    vec4 tail = projectionMatrix * (v - viewMatrix * vec4(velocity*(.012+.011*seed.z),0.));
    vec2 along = (head.xy/head.w - tail.xy/tail.w) * pixels;
    vec2 across = normalize(vec2(-along.y,along.x)+vec2(1.e-7));
    float thickness = clamp(.0033*pixels.y*projectionMatrix[1].y/-v.z, .74, 1.18);
    vec4 point = mix(tail, head, position.y*.5+.5);
    point.xy += across * (2.*position.x*thickness) * point.w / pixels;
    gl_Position = point;
    strength = offset * (.055 + .192*seed.z*seed.z) * smoothstep(.39,1.8,-v.z)
      * (1.-smoothstep(.57*span, .76*span, -v.z)) * smoothstep(.0,.06,since);
    life = seed.y;
  #endif

  #endif
  float glow = 0.;
  for(int i=0; i<4; i++) {
    vec3 d = lamps[i].xyz - p;
    glow += min(.91,lamps[i].w / (.48+dot(d,d)));
  }
  #ifdef EAVE
    // The edges are repacked when crossing a grid boundary. Keep each
    // highlight tied to its origin instead of its current instance slot.
    float gleam = tag.y * tag.y * .54;
  #else
    float gleam = seed.z * seed.z * .54;
  #endif
  tint = sky * (.73 + gleam) + vec3(1.,.56,.255)*glow*(.38+night*.45);
  strength = clamp(strength * (1. + .4*glow), 0., .83);
}`

const fragment = `
varying vec2 uvLocal;
varying vec3 tint;
varying float strength;
varying float life;
void main() {
  float opacity = strength;
  #ifdef IMPACT
    #ifdef CROWN
      // A few beads rise at different speeds from the same contact.
      vec2 q = uvLocal;
      vec2 d = vec2(abs(q.x)-.54, q.y-.21*sin(6.*q.x+life*1.4));
      float bead = 1.-smoothstep(.02,.4,length(d));
      opacity *= max(bead,.72*(1.-smoothstep(.03,.46,length(q+vec2(0.,.68)))));
    #else
      float r = length(uvLocal);
      float aa = clamp(fwidth(r), .07, .4);
      float rim = (1.-smoothstep(.0,aa*1.2,abs(r-.68))) * clamp(.14/aa,.24,1.);
      opacity *= rim * (.4+.6*abs(uvLocal.y));
    #endif
  #else
    opacity *= (1.-smoothstep(.03,1.,abs(uvLocal.x))) * smoothstep(-1.,.54,uvLocal.y)
      * (1.-smoothstep(.68,1.,uvLocal.y));
  #endif
  if (opacity < .004) discard;
  gl_FragColor = vec4(tint,opacity);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`

function arrivalBuffer(count) {
  const data = new Float32Array(count*4)
  let word = 1150
  for (let i=0; i<data.length; i++) {
    word = (Math.imul(1664525, word) + 1013904223) >>> 0
    data[i] = word/4294967296
  }
  return new THREE.InstancedBufferAttribute(data,4)
}

export class RainDrops {
  constructor(scene, roofs, profile) {
    this.scene = scene
    const reduced = profile === 'light'
    this.count = reduced ? 4700 : profile === 'study' ? 15360 : 11328
    this.edges = new Eaves(roofs)
    const u = this.uniforms = {
      fall: { value:new THREE.Vector4() }, roofs:{ value:roofs.texture }, region:{ value:roofs.grid },
      sky: { value:new THREE.Color() }, night:{ value:0 }, pixels:{ value:new THREE.Vector2() },
      lamps:{ value:Array.from({ length:4 }, () => new THREE.Vector4()) },
      span:{ value:reduced ? 19 : 24 }, drip:{ value:0 }
    }
    const seeds = arrivalBuffer(this.count)
    this.meshes = []
    const make = (name, defines) => {
      const g = new THREE.InstancedBufferGeometry()
      g.setIndex([0,1,2,0,2,3])
      g.setAttribute('position',new THREE.Float32BufferAttribute([-1,-1,0,1,-1,0,1,1,0,-1,1,0],3))
      g.setAttribute('seed',seeds)
      if (defines.EAVE) g.setAttribute('eave', this.edges.attr)
      // Do not write rain into the alpha channel used for character edges.
      const m = new THREE.ShaderMaterial({
        uniforms:u, defines, side:THREE.DoubleSide, forceSinglePass:true,
        vertexShader:vertex, fragmentShader:fragment, transparent:true, depthWrite:false,
        blending:THREE.CustomBlending, blendSrc:THREE.SrcAlphaFactor, blendDst:THREE.OneMinusSrcAlphaFactor,
        blendSrcAlpha:THREE.ZeroFactor, blendDstAlpha:THREE.OneFactor
      })
      m.name = name
      const mesh = new THREE.Mesh(g,m)
      mesh.name = name
      mesh.renderOrder = 300 + this.meshes.length
      mesh.frustumCulled = false
      mesh.visible = false
      scene.add(mesh)
      this.meshes.push(mesh)
    }
    make('Rain streaks', {})
    make('Water on stone', { IMPACT:1 })
    if (!reduced) make('Rain beads', { IMPACT:1, CROWN:1 })
    make('Water off the awnings', { EAVE:1 })
    this.edge = this.meshes.at(-1)
  }

  update(weather, clock, lighting, renderer, camera) {
    const n = Math.round(this.count * weather.rain)
    for (const mesh of this.meshes) {
      mesh.visible = n > 0
      mesh.geometry.instanceCount = n
    }
    const drips = weather.drop > .002 ? this.edges.sample(camera.position.x,camera.position.z) : 0
    this.edge.visible = drips > 0
    this.edge.geometry.instanceCount = drips
    if (!n && !drips) return
    const u = this.uniforms
    u.drip.value = weather.drop
    u.fall.value.set(clock,weather.rain,weather.wetness,weather.gust * lighting.options.wind)
    const daylight = lighting.current.daylight
    u.night.value = 1 - daylight
    // The same scene exposure is applied to the wet surfaces and the drops.
    u.sky.value.copy(lighting.scene.fog.color).multiplyScalar(1.19 + .16*daylight)
      .addScalar(.06 + .1*daylight)
    renderer.getDrawingBufferSize(u.pixels.value)
    for (let i=0; i<4; i++) {
      const lamp = lighting.lamps[i], target = u.lamps.value[i]
      if (!lamp) target.set(0,0,0,0)
      else target.set(lamp.position.x, lamp.position.y, lamp.position.z, lamp.intensity*.095)
    }
  }

  release() {
    for (const mesh of this.meshes) {
      mesh.removeFromParent()
      mesh.geometry.dispose()
      mesh.material.dispose()
    }
  }
}

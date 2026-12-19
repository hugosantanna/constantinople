import * as THREE from 'three'

// One HDR scene, three small light buffers, one full-resolution finish pass.
// The contact term samples metric view space, never screen brightness.
const vertexShader = `
varying vec2 at;
void main() {
  at = uv;
  gl_Position = vec4(position.xy,0.,1.);
}`

const downsample = `
varying vec2 at;
uniform sampler2D source;
uniform vec2 halfTexel;
uniform float threshold;
void main() {
  vec2 d = halfTexel;
  vec3 v = (texture2D(source, at + d).rgb + texture2D(source, at - d).rgb +
    texture2D(source,at + vec2(d.x, -d.y)).rgb + texture2D(source,at - vec2(d.x, -d.y)).rgb) * .25;
  float lum = dot(v, vec3(.213,.715,.072));
  v *= smoothstep(threshold * .55, threshold + .0001, lum);
  gl_FragColor = vec4(min(v, vec3(8.)), 1.);
}`

const finish = `
varying vec2 at;
uniform sampler2D source;
uniform sampler2D depth;
uniform sampler2D glowSmall;
uniform sampler2D glowMedium;
uniform sampler2D glowLarge;
uniform vec2 planes;
uniform vec2 slope;
uniform vec2 pixel;
uniform float bloom;
uniform float contact;
uniform float vignette;
uniform float grain;
uniform float focus;
uniform float aperture;

float metric(vec2 uv) {
  float z = textureLod(depth, uv, 0.).r;
  return planes.x * planes.y / (planes.y - z * (planes.y - planes.x));
}
vec3 point(vec2 uv) {
  float d = metric(uv);
  return vec3((uv * 2. - 1.) * d * slope, -d);
}
float noise(vec2 p) {
  return fract(52.982 * fract(dot(p,vec2(.06711056,.00583715))));
}
float shade(vec3 pos, float angle) {
  if (pos.z < -42. || contact < .001) return 1.;
  vec3 left = pos - point(at - vec2(pixel.x, 0.));
  vec3 right = point(at + vec2(pixel.x, 0.)) - pos;
  vec3 low = pos - point(at - vec2(0., pixel.y));
  vec3 high = point(at + vec2(0., pixel.y)) - pos;
  vec3 n = normalize(cross(abs(left.z) < abs(right.z) ? left : right, abs(low.z) < abs(high.z) ? low : high));
  float obscured = 0.;
  vec2 radius = min(vec2(.18), .38 / max(vec2(.01), -pos.z * slope));
  vec2 spiral = vec2(cos(angle),sin(angle));
  for (int i = 0; i < 14; i++) {
    float along = (float(i) + .85) / 14.;
    vec2 sampleUV = clamp(at + spiral * radius * (.032 + .968 * along * along), pixel, 1. - pixel);
    vec3 v = point(sampleUV) - pos;
    float length2 = dot(v,v) + .00008;
    float fade = max(0., 1. - length2 * 1.4);
    obscured += max(0., dot(n,v) * inversesqrt(length2) - .099) * fade;
    spiral = mat2(-.737369, .67549, -.67549, -.737369) * spiral;
  }
  return 1. - min(.64, contact * obscured * .105 * (1. - smoothstep(22., 42., -pos.z)));
}

vec3 diffuseGlow(sampler2D tex, vec2 delta) {
  return .25 * (texture2D(tex, at - delta).rgb + texture2D(tex, at + delta).rgb
    + texture2D(tex, at + vec2(delta.x, -delta.y)).rgb + texture2D(tex, at - vec2(delta.x, -delta.y)).rgb);
}
void main() {
  vec3 pos = point(at);
  float rand = noise(gl_FragCoord.xy);
  vec3 hdr = texture2D(source, at).rgb;
  if (aperture > .0 && -pos.z > focus) {
    // Background only. Keep hand props and the speaking face in focus.
    float coc = min(5., aperture * max(0., 1. - focus / -pos.z));
    if (coc > .55) {
      vec3 acc = hdr;
      float count = 1.;
      for (int i = 0; i < 12; i++) {
        float phi = 2.4 * float(i) + rand;
        vec2 tap = at + pixel * vec2(cos(phi),sin(phi)) * sqrt((float(i)+1.)/12.) * coc;
        float accept = step(focus, metric(tap));
        acc += textureLod(source, tap, 0.).rgb * accept;
        count += accept;
      }
      hdr = acc / count;
    }
  }
  float ao = shade(pos, rand * 6.2831853);
  hdr *= vec3(ao, ao * .99 + .01, ao * .94 + .06);
  vec3 light = .42 * diffuseGlow(glowSmall, pixel * 2.8)
    + .32 * diffuseGlow(glowMedium, pixel * 8.5) + .26 * diffuseGlow(glowLarge,pixel * 23.);
  hdr += light * bloom;
  vec2 center = at * 2. - 1.;
  hdr *= 1. - vignette * smoothstep(.28, 1.8, dot(center,center));
  hdr += vec3(.004, .006, .009) * (1. - smoothstep(0.,.18, dot(hdr,vec3(.333))));
  gl_FragColor = vec4(hdr,1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  gl_FragColor.rgb += (rand - .5) * grain;
}`

function pass(fragmentShader, uniforms, toneMapped = false) {
  return new THREE.ShaderMaterial({
    vertexShader, fragmentShader, toneMapped, depthTest: false, depthWrite: false,
    uniforms: Object.fromEntries(Object.entries(uniforms).map(([key, value]) => [key, { value }]))
  })
}

export class Finish {
  constructor(renderer, enabled = true) {
    this.renderer = renderer
    this.enabled = enabled && renderer.extensions.has('EXT_color_buffer_float')
    if (!this.enabled) return
    this.hdr = new THREE.WebGLRenderTarget(1, 1, {
      type: THREE.HalfFloatType, depthTexture: new THREE.DepthTexture(1, 1),
      samples: Math.min(4, renderer.capabilities.maxSamples)
    })
    this.pyramid = [4, 12, 32].map(() => new THREE.WebGLRenderTarget(1, 1, {
      type: THREE.HalfFloatType, depthBuffer: false
    }))
    this.scene = new THREE.Scene()
    this.camera = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1)
    this.reduction = pass(downsample, { source: null, halfTexel: new THREE.Vector2(), threshold: 0 })
    this.grade = pass(finish, {
      source: this.hdr.texture, depth: this.hdr.depthTexture,
      glowSmall: this.pyramid[0].texture, glowMedium: this.pyramid[1].texture, glowLarge: this.pyramid[2].texture,
      planes: new THREE.Vector2(), slope: new THREE.Vector2(), pixel: new THREE.Vector2(),
      bloom: .135, contact: 1.1, vignette: .22, grain: .008, focus: 1, aperture: 0
    }, true)
    this.quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), this.grade)
    this.quad.frustumCulled = false
    this.scene.add(this.quad)
    this.size = new THREE.Vector2()
  }

  tune(changes) {
    if (!this.enabled) return
    for (const [key, value] of Object.entries(changes)) {
      if (typeof this.grade.uniforms[key]?.value === 'number') this.grade.uniforms[key].value = value
    }
  }

  render(scene, camera) {
    const r = this.renderer
    if (!this.enabled) return r.render(scene, camera)
    r.getDrawingBufferSize(this.size)
    const { x: w, y: h } = this.size
    if (this.hdr.width !== w || this.hdr.height !== h) {
      this.hdr.setSize(w, h)
      this.pyramid.forEach((rt, i) => rt.setSize(Math.ceil(w / [4, 12, 32][i]), Math.ceil(h / [4, 12, 32][i])))
    }
    r.setRenderTarget(this.hdr)
    r.render(scene, camera)
    this.quad.material = this.reduction
    let prev = this.hdr
    for (const rt of this.pyramid) {
      const u = this.reduction.uniforms
      u.source.value = prev.texture
      u.halfTexel.value.set(.24 / rt.width, .24 / rt.height)
      u.threshold.value = prev === this.hdr ? 1.03 / r.toneMappingExposure : 0
      r.setRenderTarget(rt)
      r.render(this.scene, this.camera)
      prev = rt
    }
    const u = this.grade.uniforms
    u.pixel.value.set(1 / w, 1 / h)
    u.planes.value.set(camera.near, camera.far)
    u.slope.value.set(1 / camera.projectionMatrix.elements[0], 1 / camera.projectionMatrix.elements[5])
    this.quad.material = this.grade
    r.setRenderTarget(null)
    r.render(this.scene, this.camera)
  }

  release() {
    if (!this.hdr) return
    for (const item of [this.hdr, ...this.pyramid, this.grade, this.reduction, this.quad.geometry]) item.dispose()
  }
}

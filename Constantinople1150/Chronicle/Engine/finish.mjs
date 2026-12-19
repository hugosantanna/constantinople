import * as THREE from 'three'
import { chooseLens, layeredGather, lensLimit, lensRadius, lensRegions, lensTile } from './lens.mjs'
import { Temporal, temporalMode } from './temporal.mjs'

// All colour inputs to this pass are linear HDR. Tone-map and encode once,
// after lens effects and grading. The game's HUD stays at native resolution.
function range(en, pt, value, min, max, step) {
  return Object.freeze({ name: Object.freeze({ en, pt }), value, min, max, step })
}

export const filterLimits = Object.freeze({
  contact: range('Contact shade', 'Sombras de contato', 1.02, 0, 2, .01),
  radius: range('Reach of shade (m)', 'Raio da sombra (m)', .46, .08, 1, .01),
  bloom: range('Bloom', 'Difusão de luz', .1, 0, .35, .005),
  threshold: range('Bloom threshold', 'Limiar de luz', .91, .35, 2.5, .01),
  antialias: range('Edge smoothing', 'Suavização de bordas', .64, 0, 1, .01),
  sharpness: range('Fine detail', 'Detalhes finos', .28, 0, 1, .01),
  temperature: range('Warmth', 'Calor da cor', 0, -1, 1, .01),
  contrast: range('Contrast', 'Contraste', 1, .75, 1.25, .01),
  saturation: range('Saturation', 'Saturação', 1, 0, 1.5, .01),
  vignette: range('Vignette', 'Vinheta', .18, 0, .45, .01),
  grain: range('Grain', 'Granulação', .004, 0, .04, .001),
  focus: range('Focus distance (m)', 'Distância de foco (m)', 1, .15, 100, .05),
  layered: range('Lens blur', 'Desfoque', 1, 0, 1, 1),
  aperture: range('Aperture', 'Abertura', 0, 0, 8, .1)
})
export const filterDefaults = Object.freeze(Object.fromEntries(
  Object.entries(filterLimits).map(([key, rule]) => [key, rule.value])
))
export const filterViews = Object.freeze(['final', 'contact', 'focus', 'bloom', 'limits'])

const vertexShader = `
varying vec2 at;
void main() {
  at = uv;
  gl_Position = vec4(position.xy, 0., 1.);
}`

const common = `
varying vec2 at;
uniform vec2 pixel;
uniform vec2 planes;
uniform vec2 slope;
uniform vec2 offset;
uniform highp sampler2D depth;
uniform float exposure;
const vec3 REC709 = vec3(.2126, .7152, .0722);

float metric(vec2 uv) {
  float z = textureLod(depth, uv, 0.).r;
  return planes.x * planes.y / (planes.y - z * (planes.y - planes.x));
}
vec3 point(vec2 uv) {
  float d = metric(uv);
  return vec3((uv * 2. - 1. + offset) * slope * d, -d);
}
float luma(vec3 color) {
  return dot(color, REC709);
}`

// A single pixel on demand. Pack view-space millimetres so even a driver
// without floating-point readback can focus the lens on a selected object.
const distanceShader = common + `
uniform vec2 coordinate;
void main() {
  float mm = round(min(100., metric(coordinate)) * 1000.);
  vec3 bytes = mod(floor(mm / vec3(1., 256., 65536.)), 256.);
  gl_FragColor = vec4(bytes / 255., 1.);
}`

const glowShader = common + `
uniform sampler2D source;
uniform vec2 stepUV;
uniform float threshold;

// Isolate highlights before reduction. One saturated ember should affect
// all four subpixel positions equally, even as the camera moves.
vec3 glowSample(vec2 uv) {
  vec3 v = textureLod(source, uv, 0.).rgb;
  if (threshold == 0.) return v;
  float y = max(luma(v), max(v.r, max(v.g, v.b)) * .47) * exposure;
  float knee = threshold * .55;
  float soft = clamp(y - threshold + knee, 0., 2. * knee);
  float light = max(y - threshold, soft * soft / (4. * knee));
  return v * (light / max(y, 1.e-5)) / (1. + .064 * light);
}
void main() {
  vec2 a = stepUV, b = stepUV * vec2(-1., 1.);
  gl_FragColor = vec4(.25 * (glowSample(at - a) + glowSample(at + a) +
                             glowSample(at - b) + glowSample(at + b)), 1.);
}`

// Near-field ambient visibility. Compare several points along each horizon,
// reconstructing surface directions in metres. Neighbouring rays interleave
// across a small screen tile. There is no previous frame or motion history.
const horizonShader = common + `
uniform float radius;

vec3 tangentAt(vec2 axis, vec3 p) {
  vec3 a = p - point(at - axis);
  vec3 b = point(at + axis) - p;
  return abs(a.z) < abs(b.z) ? a : b;
}

float horizon(vec2 ray, vec3 p, vec3 n, float width, float bias) {
  // Preserve the smallest contacts at the same physical scale as the radius.
  vec2 delta = round(ray * width);
  vec2 uv = at + pixel * delta;
  if (any(lessThan(uv, vec2(0.))) || any(greaterThan(uv, vec2(1.)))) return 0.;
  vec3 v = point(uv) - p;
  float d2 = dot(v, v);
  float falloff = max(0., 1. - d2 / (radius * radius));
  float angle = (dot(v, n) - bias) * inversesqrt(max(d2, 1.e-8));
  return max(0., angle - .035) * falloff * falloff;
}

float visibility() {
  vec3 p = point(at);
  float z = -p.z;
  if (z >= min(38., planes.y * .995)) return 1.;
  vec3 norm = cross(tangentAt(vec2(pixel.x, 0.), p), tangentAt(vec2(0., pixel.y), p));
  float length2 = dot(norm, norm);
  if (length2 < 1.e-20) return 1.;
  vec3 n = norm * inversesqrt(length2);
  float reach = min(112., radius / (2. * pixel.y * slope.y * z));
  float bias = .0015 + z * .00029;
  vec2 cell = mod(floor(gl_FragCoord.xy), 2.);
  float angle = (cell.x + 2. * cell.y + .5) * .19634954;
  vec2 ray = vec2(cos(angle), sin(angle));
  float shadow = 0.;
  for (int i = 0; i < 8; i++) {
    float a = horizon(ray, p, n, max(1., .05 * reach), bias);
    float b = horizon(ray, p, n, max(2., .22 * reach), bias);
    float c = horizon(ray, p, n, max(3., .56 * reach), bias);
    shadow += .68 * max(a, max(b, c)) + .105 * (a + b + c);
    ray = .70710678 * vec2(ray.x - ray.y, ray.y + ray.x);
  }
  return 1. - clamp(.163 * shadow, 0., .69) * (1. - smoothstep(18., 38., z));
}

void main() {
  gl_FragColor = vec4(visibility(), 0., 0., 1.);
}`

const resolvedShader = common + `
uniform sampler2D source;
uniform sampler2D shade;
uniform sampler2D glowSmall;
uniform sampler2D glowMedium;
uniform sampler2D glowLarge;
uniform sampler2D glowWide;
uniform float bloom, contact, vignette, grain;
uniform float focus, lens, limit;
uniform float antialias, sharpness, contrast, saturation, temperature;
uniform int diagnostic;

float occlusion(float z) {
  if (contact <= 0. || z >= 38.) return 0.;
  float sum = 0., coverage = 0.;
  float span = .011 + pixel.y * slope.y * z * 4.;
  for (int j = -1; j <= 1; j++) {
    for (int i = -1; i <= 1; i++) {
      vec2 tap = at + vec2(float(i), float(j)) * pixel;
      float d = (metric(tap) - z) / span;
      float w = float((2 - abs(i)) * (2 - abs(j))) / (1. + d*d);
      sum += textureLod(shade, tap, 0.).r * w;
      coverage += w;
    }
  }
  return min(.74, contact * (1. - sum / max(coverage, .001)));
}

vec3 diffuseGlow(sampler2D tex) {
  vec2 a = .64 / vec2(textureSize(tex, 0));
  vec2 b = a * vec2(1., -1.);
  return .25 * (textureLod(tex, at - a, 0.).rgb + textureLod(tex, at + a, 0.).rgb
              + textureLod(tex, at - b, 0.).rgb + textureLod(tex, at + b, 0.).rgb);
}

// In the highlights, compare brightness in a compressed space so the
// terminator of an oil flame does not turn into a bright one-pixel rim.
float tone(float y) {
  y = max(0., y * exposure);
  return sqrt(y / (y + .34));
}

vec3 resolveDetail(vec3 hdr) {
  if (antialias <= 0. && sharpness <= 0.) return hdr;
  vec2 dx = vec2(pixel.x, 0.), dy = vec2(0., pixel.y);
  float y = luma(hdr);
  vec4 near = vec4(luma(textureLod(source, at - dx, 0.).rgb), luma(textureLod(source, at + dx, 0.).rgb),
                   luma(textureLod(source, at - dy, 0.).rgb), luma(textureLod(source, at + dy, 0.).rgb));
  float lo4 = min(min(near.x, near.y), min(near.z, near.w));
  float hi4 = max(max(near.x, near.y), max(near.z, near.w));
  float lo = min(y, lo4), hi = max(y, hi4);
  float span = tone(hi) - tone(lo);
  float edge = smoothstep(.095, .33, span);
  if (antialias > 0. && edge > 0.) {
    vec2 gradient = vec2(tone(near.y) - tone(near.x), tone(near.w) - tone(near.z));
    vec2 tangent = vec2(-gradient.y, gradient.x) / max(.003, length(gradient));
    vec2 tap = tangent * pixel * .82;
    vec3 sampleA = textureLod(source, at + tap, 0.).rgb;
    vec3 sampleB = textureLod(source, at - tap, 0.).rgb;
    vec3 filtered = .5 * (sampleA + sampleB);
    float delta = abs(tone(luma(filtered)) - tone(y));
    float blend = antialias * edge * (.82 - .39 * smoothstep(.15, .42, delta));
    hdr = mix(hdr, filtered, blend);
  }
  // Distinguish an isolated, low-amplitude spike from a line or a corner.
  // In a shadow penumbra, raising one-pixel noise makes the paving sparkle.
  float extrema = max(y - hi4, lo4 - y) / max(.0004, hi - lo);
  float isolated = smoothstep(.04, .52, extrema) * (1. - smoothstep(.055, .15, span));
  float sharpen = (1. - edge) * sharpness * smoothstep(.008, .065, span);
  float gain = mix(sharpen, -.68, isolated * antialias);
  float delta = (y - .25 * dot(near, vec4(1.))) / max(y, .012);
  return hdr * (1. + gain * clamp(delta, -.21, .21));
}

// Signed circle of confusion in pixels. Negative radii are in front of
// the focal plane. Keep the subject sharp when sampling across a silhouette.
float coc(float z) {
  return clamp(lens * (1. - focus / z), -limit, limit);
}

vec3 resolvedAt(float z, float occ) {
  vec3 hdr = resolveDetail(textureLod(source, at, 0.).rgb);
  float influence = (.8 + .2 * smoothstep(.95, 2.8, z)) *
                    (1. - .58 * smoothstep(.25, 1.6, luma(hdr) * exposure));
  return hdr * (1. - influence * occ);
}`

// Resolve contact and fine detail before gathering. Otherwise every tap
// except the centre reintroduces unshaded colour and unfiltered edges.
const filmShader = resolvedShader + `
void main() {
  float z = metric(at);
  gl_FragColor = vec4(resolvedAt(z, occlusion(z)), coc(z));
}`

const finishShader = resolvedShader + `
#ifdef LAYERED_LENS
${layeredGather}
#else
vec3 defocus(vec3 hdr, float blur) {
  float r = abs(blur);
  if (r < .5) return hdr;
  vec2 ray = vec2(.83205, .55470);
  vec3 sum = hdr;
  float total = 1.;
  for (int i = 0; i < 24; ++i) {
    float dist = r * sqrt((float(i) + .5) / 24.);
    vec2 uv = at + pixel * ray * dist;
    float local = coc(metric(uv)) * sign(blur);
    float weight = smoothstep(-.48, .48, local - dist + .5);
    sum += textureLod(source, uv, 0.).rgb * weight;
    total += weight;
    ray = mat2(-.737369, .67549, -.67549, -.737369) * ray;
  }
  return mix(hdr, sum / total, smoothstep(.5, 1.6, r));
}
#endif

vec3 grade(vec3 hdr) {
  vec3 gains = exp2(temperature * vec3(.29, -.018, -.36));
  hdr *= gains / luma(gains);
  float y = luma(hdr);
  float k = pow(clamp(y * exposure / .18, .08, 16.), contrast - 1.);
  hdr = max(vec3(0.), mix(vec3(y), hdr, saturation)) * k;
  // Small display-referred toe in deep shadows. It should stay neutral as
  // exposure adapts on the way indoors.
  return hdr + vec3(.0041, .0047, .0056) * (1. - smoothstep(0., .115, y * exposure)) / exposure;
}
void main() {
  float z = metric(at);
  #ifdef LAYERED_LENS
  float occ = 0.;
  vec3 hdr = gatherLens();
  #else
  float occ = occlusion(z);
  vec3 hdr = resolvedAt(z, occ);
  if (lens > 0.) hdr = defocus(hdr, coc(z));
  #endif
  vec3 light = vec3(0.);
  if (bloom > 0.) {
    light = .29 * diffuseGlow(glowSmall) + .27 * diffuseGlow(glowMedium)
          + .25 * diffuseGlow(glowLarge) + .19 * diffuseGlow(glowWide);
    hdr += light * bloom;
  }
  vec2 center = at * 2. - 1.;
  hdr *= 1. - vignette * smoothstep(.21, 1.82, dot(center, center));
  gl_FragColor = vec4(grade(hdr), 1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  if (diagnostic > 0) {
    float y = luma(gl_FragColor.rgb);
    if (diagnostic == 1) gl_FragColor.rgb = vec3(1. - occ);
    if (diagnostic == 2) {
      float b = coc(z);
      vec3 code = b < 0. ? vec3(.99, .57, .19) : vec3(.18, .65, 1.);
      gl_FragColor.rgb = mix(vec3(y), code, .23 * smoothstep(.1, .9, abs(b)) + .47 * smoothstep(.2, 3., abs(b)));
    }
    if (diagnostic == 3) gl_FragColor.rgb = sqrt(max(vec3(0.), light * bloom * exposure));
    if (diagnostic == 4) {
      gl_FragColor.rgb = vec3(y);
      if (y <= .02) gl_FragColor.rgb = vec3(.24, .56, 1.);
      if (y >= .98) gl_FragColor.rgb = vec3(1., .32, .15);
    }
    return;
  }
  float noise = fract(52.982 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715))));
  gl_FragColor.rgb += (noise - .5) * grain;
}`

function pass(fragmentShader, uniforms, toneMapped = false) {
  return new THREE.ShaderMaterial({
    vertexShader, fragmentShader, toneMapped, depthTest: false, depthWrite: false, uniforms
  })
}

function parameters(values) {
  return Object.fromEntries(Object.entries(values).map(([key, value]) => [key, { value }]))
}

const scales = [2, 4, 8, 16, 32]

export class Finish {
  constructor(renderer, enabled = true) {
    this.renderer = renderer
    this.enabled = enabled && renderer.extensions.has('EXT_color_buffer_float')
    this.temporalMode = temporalMode(this.enabled)
    this.settings = { ...filterDefaults, layered: this.enabled ? chooseLens(filterDefaults.layered) : 0 }
    if (!this.enabled) return
    this.hdr = new THREE.WebGLRenderTarget(1, 1, {
      type: THREE.HalfFloatType, depthTexture: new THREE.DepthTexture(1, 1),
      samples: Math.min(4, renderer.capabilities.maxSamples)
    })
    this.pyramid = scales.map(() => new THREE.WebGLRenderTarget(1, 1, {
      type: THREE.HalfFloatType, depthBuffer: false
    }))
    this.shade = new THREE.WebGLRenderTarget(1, 1, { format: THREE.RedFormat, depthBuffer: false })
    this.readback = new THREE.WebGLRenderTarget(1, 1, { depthBuffer: false })
    this.scene = new THREE.Scene()
    this.camera = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1)
    const common = parameters({
      planes: new THREE.Vector2(), pixel: new THREE.Vector2(), slope: new THREE.Vector2(),
      offset: new THREE.Vector2(), depth: this.hdr.depthTexture, exposure: 1
    })
    const settings = parameters(this.settings)
    this.reduction = pass(glowShader, {
      ...parameters({ source: null, stepUV: new THREE.Vector2(), threshold: 0 }),
      exposure: common.exposure
    })
    this.horizon = pass(horizonShader, { ...common, radius: settings.radius })
    this.distancePass = pass(distanceShader, { ...common, coordinate: { value: new THREE.Vector2() } })
    this.grade = pass(finishShader, { ...common, ...settings, ...parameters({
      source: this.hdr.texture, shade: this.shade.texture,
      glowSmall: this.pyramid[1].texture, glowMedium: this.pyramid[2].texture,
      glowLarge: this.pyramid[3].texture, glowWide: this.pyramid[4].texture,
      lens: 0, limit: 8, diagnostic: 0
    }) }, true)
    this.quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), this.grade)
    this.quad.frustumCulled = false
    this.scene.add(this.quad)
    this.size = new THREE.Vector2()
  }

  tune(changes) {
    for (const [key, value] of Object.entries(changes || {})) {
      if (!Object.hasOwn(filterLimits, key) || !Number.isFinite(value)) continue
      if (key === 'layered' && value !== 0 && value !== 1) continue
      const { min, max } = filterLimits[key]
      this.settings[key] = THREE.MathUtils.clamp(value, min, max)
      if (this.grade) this.grade.uniforms[key].value = this.settings[key]
    }
  }

  preview(name = 'final') {
    if (!this.enabled || !filterViews.includes(name)) return false
    this.grade.uniforms.diagnostic.value = filterViews.indexOf(name)
    return true
  }

  // Normalized canvas coordinates, measured from its upper left corner.
  distanceAt(u, v) {
    if (!this.enabled || !this.rendered || ![u, v].every(n => Number.isFinite(n) && n >= 0 && n <= 1)) return null
    const bytes = new Uint8Array(4)
    const r = this.renderer, previous = r.getRenderTarget()
    this.distancePass.uniforms.coordinate.value.set(u, 1 - v)
    try {
      this.present(this.distancePass, this.readback)
      r.readRenderTargetPixels(this.readback, 0, 0, 1, 1, bytes)
    } finally { r.setRenderTarget(previous) }
    const mm = bytes[0] + 256 * bytes[1] + 65536 * bytes[2]
    return mm ? mm / 1000 : null
  }

  present(material, target) {
    this.quad.material = material
    this.renderer.setRenderTarget(target)
    this.renderer.render(this.scene, this.camera)
  }

  // These targets are only needed for a shot with an open aperture.
  // Presets and the reference wipe share the same allocation.
  drawLens(w, h) {
    if (!this.layers) {
      const u = this.grade.uniforms
      const film = new THREE.WebGLRenderTarget(1, 1, { type: THREE.HalfFloatType, depthBuffer: false })
      const tiles = new THREE.WebGLRenderTarget(1, 1, { format: THREE.RedFormat, depthBuffer: false })
      const source = { film: { value: film.texture }, tiles: { value: tiles.texture } }
      const prepare = pass(filmShader, u)
      const regions = pass(lensRegions, { film: source.film, limit: u.limit })
      const composite = pass(finishShader, { ...u, ...source }, true)
      composite.defines.LAYERED_LENS = 1
      this.layers = { film, tiles, prepare, regions, composite }
    }
    const { film, tiles, prepare, regions, composite } = this.layers
    if (film.width !== w || film.height !== h) {
      film.setSize(w, h)
      tiles.setSize(Math.ceil(w / lensTile), Math.ceil(h / lensTile))
    }
    this.present(prepare, film)
    this.present(regions, tiles)
    this.present(composite, null)
  }

  resetTemporal(reason) {
    this.temporal?.reset(reason)
  }

  render(scene, camera, review) {
    const r = this.renderer
    if (!this.enabled) return r.render(scene, camera)
    r.getDrawingBufferSize(this.size)
    const { x: w, y: h } = this.size
    if (!w || !h) return
    if (this.hdr.width !== w || this.hdr.height !== h) {
      this.hdr.setSize(w, h)
      this.shade.setSize(w, h)
      this.pyramid.forEach((rt, i) => rt.setSize(Math.ceil(w / scales[i]), Math.ceil(h / scales[i])))
    }
    const u = this.grade.uniforms
    const projection = camera.projectionMatrix.elements
    u.pixel.value.set(1 / w, 1 / h)
    u.planes.value.set(camera.near, camera.far)
    u.slope.value.set(1 / projection[0], 1 / projection[5])
    u.offset.value.set(projection[8], projection[9])
    u.exposure.value = Math.max(.0001, r.toneMappingExposure)
    u.lens.value = lensRadius(projection[5], h, this.settings.focus, this.settings.aperture)
    u.limit.value = lensLimit(h)
    const mode = review?.sampling ?? this.temporalMode
    const active = !u.diagnostic.value && (mode === 'motion' || mode === 'tripod' || mode === 'reference')
    let source = this.hdr
    if (active) {
      this.temporal ??= new Temporal(this)
      source = this.temporal.render(scene,camera,w,h,mode,review?.cut)
    } else {
      this.resetTemporal(u.diagnostic.value ? 'diagnostic' : 'off')
      r.setRenderTarget(this.hdr)
      r.render(scene, camera)
    }
    if (this.settings.contact > 0) this.present(this.horizon, this.shade)
    // Compare both resolves of the identical pose and depth. The studio
    // copies the baseline while its drawing buffer is still valid.
    if (active && review?.baseline) {
      this.finishSource(this.hdr,w,h)
      review.baseline()
    }
    this.finishSource(source,w,h,active && mode !== 'motion')
    this.rendered = true
  }

  finishSource(source,w,h,tripod = false) {
    const u = this.grade.uniforms
    u.source.value = source.texture
    u.antialias.value = this.settings.antialias * (tripod ? .38 : 1)
    if (this.settings.bloom > 0) {
      let prev = source
      for (const rt of this.pyramid) {
        const down = this.reduction.uniforms
        down.source.value = prev.texture
        const first = prev === source
        const spread = first ? .5 : .77
        down.stepUV.value.set(spread / prev.width, spread / prev.height)
        down.threshold.value = first ? this.settings.threshold : 0
        this.present(this.reduction, rt)
        prev = rt
      }
    }
    const view = u.diagnostic.value
    if (this.settings.layered && u.lens.value > 0 && view !== 1 && view !== 3) this.drawLens(w, h)
    else this.present(this.grade, null)
  }

  release() {
    if (!this.hdr) return
    this.rendered = false
    this.temporal?.release()
    if (this.layers) for (const resource of Object.values(this.layers)) resource.dispose()
    for (const item of [this.hdr, ...this.pyramid, this.shade, this.grade, this.horizon, this.readback, this.distancePass,
      this.reduction, this.quad.geometry]) item.dispose()
  }
}

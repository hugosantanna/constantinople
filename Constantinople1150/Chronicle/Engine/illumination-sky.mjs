import * as THREE from 'three'

const vertexShader = `
varying vec3 ray;
void main() {
  ray = position;
  vec4 projected = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
  gl_Position = projected.xyww;
}`

const fragmentShader = `
uniform vec3 sunDir;
uniform vec3 sunTint;
uniform vec3 topColor;
uniform vec3 horizon;
uniform float daylight;
uniform float cover;
uniform float time;
varying vec3 ray;

float hash21(vec2 p) {
  vec3 v = fract(p.xyx * vec3(.1031,.1030,.0973));
  v += dot(v, v.yzx + 33.33);
  return fract((v.x + v.y) * v.z);
}
float noise(vec2 u) {
  vec2 p = floor(u), f = fract(u);
  f = f * f * (3. - 2. * f);
  return mix(mix(hash21(p),hash21(p + vec2(1,0)),f.x),
             mix(hash21(p + vec2(0,1)),hash21(p + vec2(1,1)),f.x),f.y);
}
float weather(vec2 p) {
  // Smoothly rotate the grain between octaves to hide the lattice.
  mat2 twist = mat2(1.70,1.18,-1.18,1.70);
  float bank = noise(p) * .47;
  p = twist * p;
  bank += noise(p + .37) * .26;
  p = twist * p;
  bank += noise(p + 1.19) * .14;
  p = twist * p;
  bank += noise(p - 2.03) * .08;
  return bank + noise(twist * p) * .05;
}
void main() {
  vec3 dir = normalize(ray);
  float height = max(dir.y, 0.);
  float cosine = dot(dir, sunDir);
  float angle = max(1.e-6, 1. - cosine);
  float extinction = exp(-.22 / max(.04, height + .02));
  float halo = .0085 / (.013 + angle) + .00042 / (.00048 + angle);
  vec3 base = mix(horizon,topColor,smoothstep(0.,1.,pow(height,.61)));
  base *= .95 + .08 * cosine * cosine;
  vec2 uv = dir.xz / (.084 + height) * vec2(1.42, 2.25) + vec2(.0023,-.0011) * time;
  float bank = weather(uv + vec2(12.2,-6.0));
  float mask = smoothstep(.4, .79, bank) * smoothstep(.02,.32,height);
  float cloud = clamp(cover * mask,0.,.96);
  vec3 rim = mix(horizon, sunTint * (1. + 2. * halo), .35) * daylight;
  vec3 vapor = mix(rim, horizon * .66, smoothstep(.42,.74,bank));
  vec3 sky = mix(base, vapor, cloud);
  sky += sunTint * halo * mix(.09, .72, daylight) * (1. - .42 * cloud);
  float width = max(.000009, fwidth(cosine));
  float radius = mix(.000022, .000032, daylight);
  float disc = 1. - smoothstep(radius - width, radius + width, angle);
  sky += sunTint * disc * (1.35 + daylight * 29.) * (.57 + .43 * extinction) * exp(-1.7 * cloud);
  gl_FragColor = vec4(sky, 1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`

export function atmosphere(direction, color) {
  const material = new THREE.ShaderMaterial({
    uniforms: {
      sunDir: { value: direction }, sunTint: { value: color },
      topColor: { value: new THREE.Color() }, horizon: { value: new THREE.Color() },
      daylight: { value: 1 }, cover: { value: 1 }, time: { value: 0 }
    },
    side: THREE.BackSide, depthWrite: false, vertexShader, fragmentShader
  })
  const mesh = new THREE.Mesh(new THREE.SphereGeometry(24, 32, 16), material)
  mesh.name = 'Dome of the sky'
  mesh.frustumCulled = false
  mesh.renderOrder = 200
  return mesh
}

// Broad off-axis highlights catch on worn marble, bronze and the iris. The
// disc itself is omitted so the directional light remains the single source
// of a hard solar highlight. Three generates a prefiltered map on first use.
export function reflectionSky() {
  const w = 128, h = 64, pixels = new Float32Array(w * h * 4)
  const zenith = new THREE.Color(0x9ebfe4)
  const earth = new THREE.Color(0x8b7458)
  const air = new THREE.Color(0xffebd6)
  const color = new THREE.Color()
  for (let j = 0; j < h; j++) {
    const lat = ((j + .5) / h - .5) * Math.PI
    const y = Math.sin(lat)
    const ground = THREE.MathUtils.smoothstep(y, -.12, .11)
    color.copy(earth).lerp(air, ground).lerp(zenith, Math.sqrt(Math.max(0, y)))
    for (let i = 0; i < w; i++) {
      const az = ((i + .5) / w - .5) * Math.PI * 2
      const v = (j * w + i) * 4
      const lobe = Math.exp(-5.5 * (1. - Math.cos(az) * Math.cos(lat - .42))) * ground
      const intensity = .33 + ground * .52 + .11 * Math.sin(az * 3 + lat * 5) + lobe * 1.74
      pixels[v] = color.r * intensity
      pixels[v + 1] = color.g * intensity
      pixels[v + 2] = color.b * intensity
      pixels[v + 3] = 1
    }
  }
  const map = new THREE.DataTexture(pixels, w, h, THREE.RGBAFormat, THREE.FloatType)
  map.mapping = THREE.EquirectangularReflectionMapping
  map.needsUpdate = true
  return map
}

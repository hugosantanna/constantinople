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
uniform float storm;
uniform float time;
uniform bool coastal;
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

vec3 districtSky(vec3 dir, float height, float cosine, float halo, out float cloud) {
  vec3 base = mix(horizon,topColor,smoothstep(0.,1.,pow(height,.61)));
  base *= .95 + .08 * cosine * cosine;
  vec2 uv = dir.xz / (.084 + height) * vec2(1.42, 2.25) + vec2(.0023,-.0011) * time;
  float bank = weather(uv + vec2(12.2,-6.0));
  float mask = smoothstep(.4, .79, bank) * smoothstep(.02,.32,height);
  cloud = clamp(cover * mask,0.,.96);
  vec3 rim = mix(horizon, sunTint * (1. + 2. * halo), .35) * daylight;
  vec3 vapor = mix(rim, horizon * .66, smoothstep(.42,.74,bank));
  vec3 sky = mix(base, vapor, cloud);
  return sky + sunTint * halo * mix(.09, .72, daylight) * (1. - .42 * cloud);
}

// Stereographic projection avoids the polar seam on an upward camera.
// Keep points still in world space while the cloud field moves over them.
vec3 stars(vec3 dir, float height) {
  vec2 field = dir.xz * 117. / (1. + height);
  vec2 cell = floor(field);
  vec2 seed = vec2(hash21(cell + 17.15), hash21(cell + 51.7));
  vec2 offset = fract(field) - (.2 + .6 * seed);
  float px = max(.035, .5 * length(fwidth(field)));
  float star = exp(-dot(offset, offset) / (.29 * px * px));
  float magnitude = smoothstep(.976, 1., hash21(cell));
  vec3 pale = mix(vec3(.81,.89,1.), vec3(1.,.92,.77), seed.y);
  return pale * (.24 * star * magnitude) * smoothstep(.1, .51, height);
}

vec3 coastalSky(vec3 dir, float height, float cosine, float halo, out float cloud) {
  // Bend the sample coordinates first. Otherwise the finest layer exposes
  // a regular grid against the smoother banks, especially in a slow pan.
  vec2 p = dir.xz / (.147 + height) * vec2(1.43,2.34) + vec2(.0023,-.0011) * time;
  p += vec2(12.2,-6.);
  p += .121 * (vec2(noise(p * 2.61 + 3.42), noise(p * 2.61 + 17.3)) - .5);
  float broad = weather(p);
  float detail = weather(p * 4.71 + vec2(17.4,8.5) + time * vec2(.003,-.001));
  float fine = noise(p * 31.8 + vec2(4.95,2.17));
  float billow = .739 * broad + .25 * detail + .011 * fine;
  // A second sample toward the sun estimates how much cloud shades a rim.
  vec2 toward = normalize(sunDir.xz + vec2(.00001));
  float upwind = .74 * weather(p + toward * .156) + .26 * detail;
  float lightSide = smoothstep(-.19, .17, billow - upwind);
  float lowSun = 1. - smoothstep(.27, .54, sunDir.y);
  float forward = smoothstep(-.27, .99, cosine);
  vec3 fogBank = mix(horizon, vec3(.73,.9,1.08), daylight * .79 * (1. - forward));
  vec3 middle = mix(horizon, vec3(.41,.58,.83), .83 * daylight);
  vec3 highSky = mix(topColor, middle, exp(-height * 3.5));
  vec3 base = mix(highSky, fogBank, exp(-height * 5.4));
  base *= .92 + .09 * cosine * cosine;
  float fringe = smoothstep(.38, .61, billow - .022);
  float body = smoothstep(.49, .74, billow);
  float thickness = mix(fringe, body, .52);
  float edge = smoothstep(.31, .86, lightSide) * (1. - body * .83);
  cloud = min(.97, cover * thickness * 1.28) * smoothstep(.03, .28, height);
  vec3 rim = mix(vec3(1.13,1.21,1.29), sunTint * vec3(1.71,1.74,1.79), .29 + .53 * lowSun);
  vec3 shade = mix(vec3(.44,.54,.69), vec3(.32,.32,.42), lowSun * .81);
  vec3 dayCloud = mix(shade, rim, .19 + .73 * edge + .067 * forward);
  dayCloud += sunTint * halo * (.28 + .18 * lightSide);
  vec3 nightCloud = mix(topColor, horizon, .38 + .38 * lightSide);
  vec3 sky = mix(base, mix(nightCloud, dayCloud, daylight), cloud);
  sky += sunTint * halo * mix(.09, .72, daylight) * (1. - .52 * cloud);
  if (daylight < .24) {
    sky += stars(dir, height) * (1. - smoothstep(0., .24, daylight)) * (1. - .95 * cloud);
  }
  return sky;
}

void main() {
  vec3 dir = normalize(ray);
  float height = max(dir.y, 0.);
  float cosine = dot(dir, sunDir);
  float angle = max(1.e-6, 1. - cosine);
  float extinction = exp(-.22 / max(.04, height + .02));
  float halo = .0085 / (.013 + angle) + .00042 / (.00048 + angle);
  vec3 sky;
  float cloud;
  if (coastal) sky = coastalSky(dir, height, cosine, halo, cloud);
  else sky = districtSky(dir, height, cosine, halo, cloud);
  float width = max(.000009, fwidth(cosine));
  float radius = mix(.000022, .000032, daylight);
  float disc = 1. - smoothstep(radius - width, radius + width, angle);
  if (storm > 0.) {
    // Two moving strata. The lower scud interrupts the lighter bank on
    // the side facing the sun. Air at the horizon takes its colour.
    vec2 cloudXY = dir.xz / (.17 + height);
    vec2 drift = vec2(-.0042,.0024)*time;
    float bank = weather(cloudXY * vec2(1.39,1.08) + drift);
    float wisp = weather(cloudXY * vec2(3.71,5.04) + drift * 2.7 - 8.31);
    float vapor = smoothstep(.22,.84,bank*.74 + wisp*.26);
    float opening = smoothstep(.04,.95,cosine) * (1. - .8 * vapor);
    vec3 grey = mix(vec3(.034,.052,.096),vec3(.47,.566,.662),daylight);
    vec3 bankLight = grey * (.63 - .37*vapor + .61*opening + .14*wisp);
    vec3 gap = mix(horizon,grey * 1.07,.77);
    vec3 clouds = mix(gap, bankLight, smoothstep(.0,.52,height));
    float mask = smoothstep(.04,1.04,storm * (.88 + .39*vapor));
    sky = mix(sky, clouds, mask);
    disc *= 1. - smoothstep(.21,.65,storm);
  }
  sky += sunTint * disc * (1.35 + daylight * 29.) * (.57 + .43 * extinction) * exp(-1.7 * cloud);
  gl_FragColor = vec4(sky, 1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`

// City materials can sample sky exposure and both ends of the sightline.
// Keep more mist at street level, warmer in the direction of the sun. The
// ordinary scene fog still applies nearby and after dark.
export const districtFog = `
  #if defined(USE_FOG) && defined(FOG_EXP2)
    if (cityCoastal && cityAir.y > 0.) {
      float airRange = vFogDepth * fogDensity;
      float lit = smoothstep(-.2, .94, dot(normalize(look), citySun.xyz));
      float airDepth = max(0., vCityWorld.y) + max(0., cameraPosition.y);
      float coast = smoothstep(12., 32., vFogDepth) * smoothstep(0., .8, cityAir.y);
      float thickness = mix(1., (.67 + .19 * openness) / (1. + .028 * airDepth), coast);
      float amount = 1. - exp(-airRange * airRange * thickness);
      float gray = dot(fogColor, vec3(.2126,.7152,.0722));
      vec3 distant = mix(fogColor, gray * vec3(.70,.98,1.23), coast * cityAir.y * .94 * (1. - lit));
      gl_FragColor.rgb = mix(gl_FragColor.rgb, distant, amount);
    } else
  #endif
  {
    #include <fog_fragment>
  }
`

export function atmosphere(direction, color, coastal = { value: false }) {
  const material = new THREE.ShaderMaterial({
    uniforms: {
      sunDir: { value: direction }, sunTint: { value: color },
      topColor: { value: new THREE.Color() }, horizon: { value: new THREE.Color() },
      daylight: { value: 1 }, cover: { value: 1 }, storm: { value: 0 }, time: { value: 0 }, coastal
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

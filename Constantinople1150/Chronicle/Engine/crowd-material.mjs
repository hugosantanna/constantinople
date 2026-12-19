import * as THREE from 'three'
import { coveredSample } from './coverage.mjs'

// Local classifications only. The district's palette IDs also serve walls,
// other actors and props, and are free to change whenever art is repacked.
const kinds = { Iris: 3, Lock: 4, Homespun: 5, Brocade: 6, WovenBands: 6, Cobbler: 7, CopperThin: 8 }

export function residentKind(name = '') {
  if (/^Portrait[0-9]+_Near$/.test(name)) return 2
  if (/^Portrait[0-9]+$/.test(name)) return 1
  return kinds[name] || 0
}

// A single neutral texel per layer also lets a pending or missing pore
// chart fall back to the district material while geometry keeps streaming.
export function complexionMap(bytes, size = 1) {
  const data = bytes ? new Uint8Array(bytes) : new Uint8Array([
    128,128,255,123, 128,128,36,49, 107,255,255,255
  ])
  if (size <= 0 || size > 1024 || data.length !== size * size * 12) throw Error('Invalid resident complexion')
  const maps = new THREE.DataArrayTexture(data, size, size, 3)
  maps.wrapS = maps.wrapT = THREE.RepeatWrapping
  maps.minFilter = THREE.LinearMipmapLinearFilter
  maps.magFilter = THREE.LinearFilter
  maps.generateMipmaps = true
  maps.needsUpdate = true
  return maps
}

// The second chart and the complexion mask follow exactly the same posed
// vertices as the base portrait. All texture channels here are linear.
// See District/Tools/install.py's face branch for the authored coefficients.
const skin = `
  if (portrait && residentDistance < 5.5) {
    float close = 1. - smoothstep(1.8, 5.5, residentDistance);
    vec4 pores = texture(crowdCharts, vec3(vUv * 17.3, 0.));
    float poreMix = close * (kind == 2 ? 1. : .46);
    vec2 detailNormal = pores.rg * 2. - 1.;
    diffuseColor.rgb *= mix(1., .918 + .17 * pores.a, poreMix);
    roughnessFactor *= mix(1., pores.b, poreMix);
    #ifndef FINE_SKIN
    if (kind == 2)
    #endif
    {
      float k = vChart.w * close;
      vec4 marks = texture(crowdCharts, vec3(vChart.xy, 1.));
      float gloss = texture(crowdCharts, vec3(vChart.xy, 2.)).r;
      vec3 shading = (marks.b - .14) * vec3(-.946, -1., -1.);
      vec3 flush = (marks.a - .19) * vec3(-.082, -.619, -.718);
      diffuseColor.rgb *= clamp(1. + (shading + flush) * k, 0., 1.);
      detailNormal += (marks.rg * 2. - 1.) * (.488 * vChart.w);
      roughnessFactor = clamp(roughnessFactor - .636 * k * (gloss - .42), .32, .96);
    }
    #ifdef USE_NORMALMAP_TANGENTSPACE
      slopes = mix(slopes, detailNormal, poreMix);
    #endif
  }
`

const tailoring = `
  int kind = int(vTailor.x + .5);
  bool portrait = kind == 1 || kind == 2;
  float residentDistance = length(vViewPosition);
  float tiny = smoothstep(2., 17., residentDistance);
  // In the distance an eye or a copper thread can be smaller than a
  // sample. Limit its highlight instead of smearing the whole frame.
  if (kind == 3 || kind >= 6) roughnessFactor = max(roughnessFactor, .23 + .33 * tiny);
  if (kind == 3) diffuseColor.rgb *= 1. - .105 * smoothstep(.28, .92, diffuseColor.g);
  if (kind == 4) roughnessFactor = max(.51, .84 * roughnessFactor);
`

// Only bias the samples once several fibres fit inside a pixel. This
// keeps the close hem clear while reducing crawl in more distant weaves.
const thread = `
  vec2 weave = fwidth(vUv) * vec2(textureSize(cityColor, 0).xy);
  float threadMip = vTailor.x >= 4. && vTailor.x <= 7.
    ? .41 * smoothstep(.55, 1.65, max(weave.x, weave.y)) : 0.;
  vec4 surfaceColor = texture(cityColor, coord, threadMip);
`

// Coarse triangles can span both sides of a narrow braid or fold. Correct
// only normals pointing away from that polygon, before forming its TBN.
const repair = `
  vec3 faceArea = cross(dFdx(vViewPosition), dFdy(vViewPosition));
  float size2 = dot(faceArea, faceArea);
  if (size2 > 1.e-16) {
    vec3 face = faceArea * inversesqrt(size2);
    float align = dot(normal, face);
    normal = normalize(mix(face, normal, smoothstep(-.22, .18, align)));
  }
`

const shade = `
  float localLoss = 1. - vChart.z;
  reflectedLight.indirectDiffuse *= 1. - .65 * localLoss;
  reflectedLight.indirectSpecular *= 1. - .88 * localLoss;
  float grazing = 1. - clamp(dot(nonPerturbedNormal, normalize(vViewPosition)), 0., 1.);
  if (portrait) {
    // Approximate the short warm shoulder of the native skin response
    // from *incident* light. Never inject unshadowed sun in the bakery.
    vec3 scatter = vec3(.59,.189,.102) * (.10 + .21 * grazing);
    reflectedLight.indirectDiffuse *= 1. + scatter;
    reflectedLight.directSpecular *= .652;
    reflectedLight.indirectSpecular *= .652;
  } else if (kind >= 4 && kind <= 6) {
    // A soft grazing lobe on hair, homespun and brocade. It inherits the
    // colour and existing shadowing of the fibres, including lanterns.
    float nap = kind == 5 ? .46 : .28;
    float rim = nap * grazing * grazing;
    reflectedLight.indirectDiffuse *= 1. + rim;
    reflectedLight.directDiffuse *= 1. + rim * .63;
    reflectedLight.directSpecular *= 1. - nap * .75;
    if (kind == 4) {
      // A wider reflection along dark hair catches the local sky and warm
      // windows. Bound the estimate as the underlying pigment tends to zero.
      vec3 incident = reflectedLight.indirectDiffuse / (.035 + diffuseColor.rgb);
      reflectedLight.indirectSpecular += incident * (.016 + .045 * rim) * vec3(1.,.95,.9);
    }
  }
`

export function surfacePass(shader, charts, fine) {
  if (charts) shader.uniforms.crowdCharts = charts
  shader.vertexShader = `
    attribute vec2 aChart;
    attribute vec3 aTailor;
    ${coveredSample} vec4 vChart;
    flat out vec2 vTailor;
  ` + shader.vertexShader.replace('#include <project_vertex>', `
    vChart = vec4(aChart, aTailor.xy / 255.);
    vTailor = vec2(aTailor.z, aResident.y);
    #include <project_vertex>`)
  const normals = fine ? '#include <normal_fragment_begin>' :
    THREE.ShaderChunk.normal_fragment_begin.replace('normal *= faceDirection;', 'normal *= faceDirection;' + repair)
  shader.fragmentShader = `
    ${coveredSample} vec4 vChart;
    flat in vec2 vTailor;
    ${charts ? 'uniform highp sampler2DArray crowdCharts;' : ''}
  ` + shader.fragmentShader
    .replace('vec4 surfaceColor = texture(cityColor, coord);', thread)
    .replace('vec4 rma = texture(cityNormal, coord);', 'vec4 rma = texture(cityNormal, coord, threadMip);')
    .replace('#include <normal_fragment_begin>', tailoring + (charts ? skin : '') + normals)
    .replace('vec3 totalDiffuse =', shade + '\nvec3 totalDiffuse =')
    .replace('#include <dithering_fragment>', '#include <dithering_fragment>\n gl_FragColor.a = vTailor.y;')
}

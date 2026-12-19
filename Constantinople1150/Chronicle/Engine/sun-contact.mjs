import { REVISION } from 'three'
import { districtShadows } from './illumination-shadows.mjs'

// SunLight.shadow.radius on the district's neutral dawn rig. The softness
// slider, time of day and cloud bank all scale this same quantity.
export const sunSpread = 1.52

// Make the sampling pattern deterministic in the shadow atlas. None of the
// rings rotates with screen position. Emit constant offsets so a low-end
// driver need not index an array or run sin and cos for every fragment.
function ring(n, radius, phase) {
  return Array.from({length:n}, (_,i) => {
    const angle = phase + 2*Math.PI*i/n
    return [radius*Math.cos(angle), radius*Math.sin(angle)]
  })
}

const search = [[0,0], ...ring(4,.305,.37), ...ring(4,.83,-.38)]
// Select the only available level explicitly. The disk size can vary even
// across adjacent fragments and the atlas has no mip chain.
function disk(...rings) {
  const samples = ['textureLod(atlas,point,0.)']
  for (const [x,y] of rings.flat()) {
    samples.push(`textureLod(atlas, point + du * (${x.toFixed(5)}) + dv * (${y.toFixed(5)}),0.)`)
  }
  return '(' + samples.join(' +\n    ') + ') * ' + (1/samples.length).toFixed(9)
}

const probes = search.map(([x,y]) =>
  `sum += cityBlocker(point,gradient,size,limit,vec2(${x.toFixed(5)},${y.toFixed(5)}),scales);`
).join('\n  ')

// r187 already renders the colour attachment alongside its comparison
// depth texture. Its default MeshDepthMaterial writes inverse grey depth.
// The district's cutouts and skinned crowd use RGBADepthPacking. For the
// blocker estimate the top two bytes are enough. All light tests below
// use hardware PCF against the full precision depth attachment.
const condition = 'defined(SHADOWMAP_TYPE_PCF) && !defined(USE_REVERSED_DEPTH_BUFFER)'
const helper = `
#if ${condition}
uniform sampler2D cityCasterMap;
float cityIncidence = 1.;

vec2 cityBlocker(vec3 point, vec2 gradient, vec2 size, float limit, vec2 tap, vec2 scales) {
  vec2 center = point.xy * size;
  vec2 pixel = floor(center + tap * limit);
  vec4 raw = texelFetch(cityCasterMap, ivec2(pixel), 0);
  bool basic = raw.a == 1. && all(equal(raw.rgb, raw.rrr));
  if (basic && raw.r == 1.) return vec2(0.);
  float depth = basic ? 1. - raw.r : dot(raw.rg, vec2(255./256., 255./65536.));

  // The centre of the sampled texel may lie farther up a sloping street.
  // Reject the receiver's own quantisation error before counting blockers.
  vec2 offset = pixel + .5 - center;
  float gap = (point.z + dot(gradient,offset) - depth) / scales.y;
  float margin = basic ? .0022/scales.y : .023;
  float blocked = smoothstep(margin, margin+.06, gap);
  float reach = min(limit, max(.55, gap*scales.x));
  float weight = blocked * (1.-smoothstep(reach-.39, reach+1.37, length(offset)));
  return vec2(min(gap,40.)*weight, weight);
}

float citySunShadow(sampler2DShadow atlas, vec2 size, float strength, float bias,
                    float spread, mat4 transform, float tile) {
  // Use the original position. Translating along the normal moves the
  // cast silhouette several centimetres across the paving at low sun.
  vec3 point = (transform * vec4(vSunShadowWorldPosition.xyz, 1.)).xyz;
  mat3 axis = mat3(transform) * transpose(mat3(viewMatrix));
  vec3 dx = axis*dFdx(vViewPosition), dy = axis*dFdy(vViewPosition);
  // Evaluate derivatives before testing the perturbed normal. Adjacent
  // fragments can face different directions on the same triangle.
  if (cityIncidence <= 0.) return 1.;
  vec3 plane = cross(dx,dy);
  vec2 gradient = abs(plane.z) > 1.e-13 ?
    clamp(-plane.xy / (plane.z * size), vec2(-.003), vec2(.003)) : vec2(0.);
  point.z += bias - min(.0032, .89*dot(abs(gradient),vec2(1.)));

  // Row lengths give shadow texels and depth units per world metre.
  // Recompute from each cascade to follow its fitted projection.
  float density = length(vec3(transform[0].y, transform[1].y, transform[2].y)) * size.y;
  float zScale = length(vec3(transform[0].z, transform[1].z, transform[2].z));
  float softness = spread / ${sunSpread};
  vec2 scales = vec2(.0057 * density * softness, zScale);
  float limit = 3.86 * clamp(density / 52., .4, 1.6);
  // SunLightShadow lays the two cascades side by side.
  vec2 edge = (vec2(.25,.5) - abs(point.xy - vec2(.25 + .5*tile, .5))) * size;
  if (min(edge.x,edge.y)<1. || point.z<0. || point.z>1.) return 1.;
  limit = min(limit, min(edge.x,edge.y) - .92);

  vec2 sum = vec2(0.);
  ${probes}
  float gap = sum.x / max(.16,sum.y);
  float width = min(limit, scales.x*gap);
  // A thin cord can project to less than one screen pixel. Open the
  // minimum footprint where one pixel already spans a shadow texel.
  vec2 pixelSpan = max(abs(dx.xy*size),abs(dy.xy*size));
  float base = .6 * clamp(sqrt(softness),.74,1.63)
    + .36 * smoothstep(.15,1.1,max(pixelSpan.x,pixelSpan.y));
  float radius = min(limit, sqrt(base*base + width*width));
  vec3 du = vec3(1./size.x,0.,gradient.x) * radius;
  vec3 dv = vec3(0.,1./size.y,gradient.y) * radius;
  float light = 1.;
  if (radius < 1.15) light = ${disk(ring(4,.81,.318))};
  else if (radius < 3.5) light = ${disk(ring(4,.445,.391), ring(8,.837,.061))};
  else light = ${disk(ring(4,.296,.35), ring(8,.617,.056), ring(12,.913,.38))};
  return mix(1., light, strength);
}
#endif
`

// Leave Three's split selection, fade, depth pass and every other type
// of light intact. Keep the existing helper on unsupported renderers.
const declaration = 'float getSunShadow('
const call = /float cascadeShadow = getShadow\([\s\S]*?shadowWorldPosition\s*\);/
const supported = REVISION === '187' && districtShadows.includes(declaration) && call.test(districtShadows)
let contactChunk
export function contactShadows() {
  if (!supported) return districtShadows
  contactChunk ??= districtShadows.replace(declaration, helper + declaration)
    .replace(call, original => `#if ${condition}
      float cascadeShadow = citySunShadow(shadowMap, sunLightShadow.shadowMapSize,
        sunLightShadow.shadowIntensity, sunLightShadow.shadowBias, sunLightShadow.shadowRadius,
        sunShadowMatrix[ cascadeOffset + i ], float(i));
      #else
        ${original}
      #endif`)
  return contactChunk
}

// MeshStandardMaterial multiplies both direct lobes by this clamped
// cosine. On a face receiving no direct sun, visibility has no effect.
// Use the final normal after stone relief and rain. A clear coat can
// have its own normal, so keep the ordinary path for that material.
export function contactLighting(chunk) {
  if (!supported) return chunk
  return chunk.replace('getSunLightInfo( sunLight, directLight );', `$&
    #if defined(USE_SHADOWMAP) && NUM_SUN_LIGHT_SHADOWS > 0 && ${condition} && !defined(USE_CLEARCOAT)
      cityIncidence = dot(geometryNormal,directLight.direction);
    #endif`)
}

// One immutable choice per scene. Three allocates its shadow map during
// rendering and can replace it when the context is restored.
export function sunContact(sun, mode = new URLSearchParams(globalThis.location?.search).get('penumbra')) {
  if (mode !== 'contact' || !supported || !sun?.isSunLight) return null
  return { get value() { return sun.shadow.map?.texture ?? null } }
}

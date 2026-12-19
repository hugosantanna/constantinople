import { ShaderChunk } from 'three'

// The default disk rotates in screen space. On a low sun, adjacent pixels
// can compare the paving against a higher patch of the same paving. Move
// each tap along the receiver plane in shadow space instead. One centre
// and two tilted axes give a symmetric footprint with five hardware taps.
const receiver = `
float getShadow(sampler2DShadow atlas, vec2 size, float strength, float bias, float spread, vec4 projected) {
  vec3 point = projected.xyz / projected.w;
  vec3 plane = cross(dFdx(point), dFdy(point));
  #ifdef USE_REVERSED_DEPTH_BUFFER
    point.z -= bias;
  #else
    point.z += bias;
  #endif
  if (point.x < 0. || point.y < 0. || point.x > 1. || point.y > 1. || point.z > 1.) return 1.;
  vec2 radius = spread / size;
  // Degenerate or edge-on triangles must not cast an offset spike along
  // a silhouette. Keep the centre sample at the ordinary biased depth.
  vec2 gradient = abs(plane.z) > 1.e-13 ?
    clamp(-plane.xy * radius / plane.z, vec2(-.003), vec2(.003)) : vec2(0.);
  vec2 u = vec2(.76, .25), v = vec2(-.25, .76);
  vec3 a = vec3(u * radius, dot(u, gradient));
  vec3 b = vec3(v * radius, dot(v, gradient));
  float visibility = texture(atlas,point) +
    texture(atlas,point + a) + texture(atlas,point - a) +
    texture(atlas,point + b) + texture(atlas,point - b);
  return mix(1., visibility * .2, strength);
}
`

// Patch only the PCF helper in this material, leaving Three's light and
// cascade selection, shadow transforms and other material programs intact.
const source = ShaderChunk.shadowmap_pars_fragment
const start = source.indexOf('float getShadow( sampler2DShadow ')
const end = source.indexOf('#elif defined( SHADOWMAP_TYPE_VSM )', start)
export const districtShadows = start >= 0 && end > start ?
  source.slice(0, start) + receiver + source.slice(end) : source

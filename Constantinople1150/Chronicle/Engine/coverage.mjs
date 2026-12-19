import { ShaderChunk } from 'three'

// With MSAA a pixel centre can lie well outside the thin face that covers
// one sample. Extrapolating pigment there produced negative HDR values on
// locks, braids and distant reliefs. Sample on the covered part instead.
// Leave the main UVs, normals, alpha tests and Three's global chunks intact.
export const coveredSample = 'centroid varying'
const pigment = chunk => chunk.replace('varying vec4 vColor;', coveredSample + ' vec4 vColor;')
const vertex = pigment(ShaderChunk.color_pars_vertex)
const fragment = pigment(ShaderChunk.color_pars_fragment)

export function samplePigment(shader) {
  shader.vertexShader = shader.vertexShader.replace('#include <color_pars_vertex>', vertex)
  shader.fragmentShader = shader.fragmentShader.replace('#include <color_pars_fragment>', fragment)
}

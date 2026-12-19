import * as THREE from 'three'

// The palette stores physical constants once per original material. A layer
// index arrives at each corner. Multi-surface houses remain one draw call.
const attributes = `
attribute float aSurface;
uniform highp sampler2D cityPalette;
flat out vec4 vCityTint;
flat out vec4 vCityPhysical;
flat out vec3 vCityGlow;
varying vec3 vCityWorld;
`
const lookup = `
  int surfaceID = int(aSurface + 0.5);
  vCityTint = texelFetch(cityPalette, ivec2(0, surfaceID), 0);
  vCityPhysical = texelFetch(cityPalette, ivec2(1, surfaceID), 0);
  vCityGlow = texelFetch(cityPalette, ivec2(2, surfaceID), 0).rgb;
  vCityWorld = (modelMatrix * instanceMatrix * vec4(transformed, 1.)).xyz;
`
const samples = `
uniform highp sampler2DArray cityColor;
uniform highp sampler2DArray cityNormal;
uniform highp sampler2D citySky;
uniform vec4 cityGrid;
uniform float flameStrength;
flat in vec4 vCityTint;
flat in vec4 vCityPhysical;
flat in vec3 vCityGlow;
varying vec3 vCityWorld;
`
const cut = `
  vec3 coord = vec3(vUv, vCityTint.a);
  vec4 surfaceColor = texture(cityColor, coord);
  int cityMask = int(vCityPhysical.b + 0.5);
  if ((cityMask & 1) != 0 && surfaceColor.a < .39) discard;
`
const glass = `
  // Very thin windows share draw calls with their stone surrounds. Dither
  // only those pixels so depth remains valid for opaque surfaces and fog.
  if ((cityMask & 4) != 0 && vCityPhysical.a < .999) {
    float d = fract(52.982 * fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
    if (d > vCityPhysical.a) discard;
  }
`
const shading = `
  vec2 gridUV = (vCityWorld.xz - cityGrid.xy) / cityGrid.zw;
  vec4 heights = texture2D(citySky, gridUV);
  float z = vCityWorld.y;
  float openness = mix(heights.r, heights.g, smoothstep(.35, 2.4, z));
  openness = mix(openness, heights.b, smoothstep(2.4, 5.8, z));
  openness = mix(openness, heights.a, smoothstep(5.8, 12., z));
  openness = mix(openness, 1., smoothstep(12., 27., z));
  float ambient = .19 + .93 * smoothstep(.05, .9, openness);
  reflectedLight.indirectDiffuse *= ambient;
  reflectedLight.indirectSpecular *= ambient;
  if ((cityMask & 2) != 0) {
    reflectedLight.indirectDiffuse += .092 * diffuseColor.rgb * openness;
  }
  totalEmissiveRadiance += vCityGlow * flameStrength;
`

function customize(shader, maps, flame, isDepth) {
  Object.assign(shader.uniforms, {
    cityPalette: { value: maps.palette }, cityColor: { value: maps.pigments },
    cityNormal: { value: maps.relief }, citySky: { value: maps.sky },
    cityGrid: { value: maps.grid }, flameStrength: flame
  })
  shader.vertexShader = attributes + shader.vertexShader
    .replace('#include <begin_vertex>', '#include <begin_vertex>\n' + lookup)
  shader.fragmentShader = samples + shader.fragmentShader
    .replace('#include <map_fragment>', cut + (isDepth ?
      'if ((cityMask & 4) != 0) discard;' : glass + 'diffuseColor.rgb *= surfaceColor.rgb * vCityTint.rgb;'))
  if (isDepth) return
  shader.fragmentShader = shader.fragmentShader
    .replace('#include <roughnessmap_fragment>', (maps.relief ?
      'vec4 rma = texture(cityNormal, coord);' : 'vec4 rma = vec4(.5, .5, .91, .1);') +
      'float roughnessFactor = clamp(vCityPhysical.r * rma.b, .09, 1.);')
    .replace('#include <metalnessmap_fragment>', 'float metalnessFactor = clamp(vCityPhysical.g * rma.a, 0., 1.);')
    .replace('#include <normal_fragment_maps>', maps.relief ? `
      vec2 slopes = (rma.rg * 2.0 - 1.0) * vec2(.81, -.81);
      vec3 localNormal = vec3(slopes, sqrt(max(.005, 1.0 - dot(slopes, slopes))));
      normal = normalize(tbn * localNormal);
    ` : '')
    .replace('#include <aomap_fragment>', shading)
}

export function surfaceMaterials(maps) {
  const common = { side: THREE.DoubleSide, shadowSide: THREE.DoubleSide }
  const lit = new THREE.MeshStandardMaterial({ ...common, vertexColors: true, dithering: true })
  const depth = new THREE.MeshDepthMaterial({ side: THREE.DoubleSide, depthPacking: THREE.RGBADepthPacking })
  const flame = { value: 1 }
  for (const mat of [lit, depth]) {
    mat.defines = { ...mat.defines, USE_UV: 1 }
    if (mat === lit && maps.relief) mat.defines.USE_NORMALMAP_TANGENTSPACE = 1
    mat.onBeforeCompile = shader => customize(shader, maps, flame, mat === depth)
    mat.customProgramCacheKey = () => 'regia-' + (mat === depth ? 'depth' : 'lit') + Boolean(maps.relief)
  }
  return { lit, depth, flame }
}

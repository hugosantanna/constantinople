import * as THREE from 'three'
import { districtShadows } from './illumination-shadows.mjs'
import { contactLighting, contactShadows } from './sun-contact.mjs'
import { districtFog } from './illumination-sky.mjs'
import { stoneClasses, stoneWork, stoneShift, stonePigment, stoneColor, stoneSample } from './stone.mjs'
import { rainBindings, rainFlags } from './rain-surface.mjs'
import { breadCrust } from './bread-crust.mjs'
import { samplePigment } from './coverage.mjs'
import { lampBatches, markOil, orderVessel, oilLight, wick, glassSurface, glassTint } from './lamp-glass.mjs'
import { rainUniforms, rainWater, rainLevel, rainInterface, rainReflection } from './rain-surface-light.mjs'

// The colour and depth passes must sample the exact same cloth motion, even
// when the depth pass runs before the first visible frame. The shared surface
// table is scoped to a district load. It carries no mutable shader data.
const states = new WeakMap()
export function illuminationFor(surfaces) {
  if (surfaces && states.has(surfaces)) return states.get(surfaces)
  const state = {
    clock: new THREE.Vector4(0, 0, 1, 1),
    air: new THREE.Vector4(1, 1, 1, 1),
    sun: new THREE.Vector4(0, 1, 0, 5),
    circuits: new THREE.Vector4(),
    coastal: { value: false },
    volume: { value: null }
  }
  if (surfaces) states.set(surfaces, state)
  return state
}

// One local class per material, stored in the unused final palette channel.
// The original IDs, textures and material groups are unchanged.
const effects = new Map([
  ['Tongue', 1], ['Flame', 2], ['LinenTension', 3], ['MealDust', 4],
  ['HotCinder', 5], ['CharcoalRed', 5], ['Bay_LampFlame', 6], ['Naos_LampFlame', 6], ['Fit_Flame', 6],
  ['HighGlass', 7], ['CloudGlass', 7], ['Marmara', 8],
  ...['RegiaVia', 'RegiaSilver', 'RegiaPatch', 'RegiaPaving', 'StoaBase', 'StoaCap', 'StoaDark',
    'StoaFoot', 'StoaGrey', 'StoaVeins', 'HearthFlag', 'DoorStone', 'PaleBrick', 'OldBrick',
    'ArchBrick', 'Limestone', 'RedBrick', 'Naos_MarbleWhite'].map(name => [name, 9]),
  ...['Shade0', 'Shade1', 'Shade2', 'LampWall'].map(name => [name, 10]),
  ...['WindowLight0', 'WindowLight1', 'WindowLight2'].map(name => [name, 11]),
  ['FallenLime', 13], ['WhiteDust', 14], ['SootTrack', 15], ['Fit_SodaGlass', 25]
])

// bakehouse.py cloth_edge() emits the two sides of a hem as paired quads
// with distinct tints and UVs. Rendering the reverse over the front creates
// a patchwork. Mark only matching, opposed quads so unlined cloth, baskets
// and clothing using those same materials remain double sided. aLined
// is 1 for lined cloth, 20–23 for selected stones, 24 for lit oil. Keep it in sync with
// crowd.mjs, which frees this attribute for the resident's second skin set.
const woven = new Set(['Flax', 'MilkCloth', 'Indigo', 'Cinnabar'])
function lineFabric(geometry, wovenIds) {
  const { position, normal, aSurface } = geometry.attributes
  const xyz = position.array, normals = normal.array, ids = aSurface.array
  const indices = geometry.index.array
  function matches(at) {
    const face = indices[at] * 3, reverse = indices[at + 6] * 3
    const dot = normals[face] * normals[reverse] + normals[face + 1] * normals[reverse + 1] +
      normals[face + 2] * normals[reverse + 2]
    if (dot >= 0) return false
    const id = ids[indices[at]]
    for (let i = 1; i < 12; i++) if (ids[indices[at + i]] !== id) return false
    let matched = 0
    for (let i = 0; i < 6; i++) {
      const a = indices[at + i] * 3
      let found = false
      for (let j = 0; j < 6; j++) {
        const b = indices[at + 6 + j] * 3
        if (xyz[a] === xyz[b] && xyz[a+1] === xyz[b+1] && xyz[a+2] === xyz[b+2]) {
          found = true
          matched |= 1 << j
        }
      }
      if (!found) return false
    }
    return matched === 63 // All six reverse indices refer to positions in the front pair.
  }
  let lined
  for (let i = 0; i + 11 < indices.length; i += 3) {
    if (!wovenIds[ids[indices[i]]] || !matches(i)) continue
    lined ||= new Uint8Array(position.count)
    for (let j = 0; j < 12; j++) lined[indices[i + j]] = 1
    i += 9
  }
  if (lined) geometry.setAttribute('aLined', new THREE.BufferAttribute(lined, 1))
}

const attributes = `
attribute float aSurface;
attribute float aLoose;
attribute float aLined;
uniform highp sampler2D cityPalette;
uniform vec4 cityClock;
flat out vec4 vCityTint;
flat out vec4 vCityPhysical;
flat out vec4 vCityGlow;
varying vec3 vCityWorld;
`

// Adapted in metres from District/Tools/breeze.py and install.py. Only assets
// with authored loose vertices can move. The weighted edge remains attached.
const lookup = `
  int surfaceID = int(aSurface + 0.5);
  vCityTint = texelFetch(cityPalette, ivec2(0, surfaceID), 0);
  vCityPhysical = texelFetch(cityPalette, ivec2(1, surfaceID), 0);
  vCityGlow = texelFetch(cityPalette, ivec2(2, surfaceID), 0);
  int motion = int(vCityGlow.w + .5);
  if (aLined > .5) vCityGlow.w = aLined == 1. ? 12. : aLined;
  float tick = cityClock.x;
  vCityWorld = (modelMatrix * instanceMatrix * vec4(transformed, 1.)).xyz;
  if (motion == 2 && aLoose < .5) vCityGlow.w = 6.; // permanently burning altar or cinder
  ${wick}
  if (motion == 1) {
    float a = sin(dot(vCityWorld, vec3(25.76,-5.87,-11.44)) + tick * 17.49);
    float b = sin(dot(vCityWorld, vec3(-38.96,-7.6,23.25)) + tick * 26.14);
    float c = sin(dot(vCityWorld, vec3(-8.17,-1.45,13.19)) + tick * 8.66);
    transformed += aLoose * (vec3(.025,.047,.006) * a + vec3(-.009,.018,.016) * b + vec3(.017,.034,.011) * c);
  } else if (motion == 3 && aLoose > .0) {
    float breeze = tick * 2.187 + dot(vCityWorld, vec3(1.005,.471,.754));
    float curl = tick * 5.25 + dot(vCityWorld, vec3(2.972,-1.99,-2.061));
    float hem = tick * 7.31 + dot(vCityWorld, vec3(8.57,-2.934,-4.436));
    float gust = .743 + .251 * sin(tick * .81 + dot(vCityWorld, vec3(.17,.102,.055)));
    vec3 drift = (sin(breeze) * vec3(.031,.029,.077) + sin(curl) * vec3(-.011,.02,.022)) * gust;
    drift += sin(hem) * vec3(.004,.01,.014);
    transformed += aLoose * cityClock.w * drift;
  } else if (motion == 4) {
    float t = tick * .97 + aLoose * 17.;
    transformed += (.52 + aLoose * .45) * vec3(.11*sin(t), .09*cos(t*1.17), .075*sin(t*.72));
  }
`

const samples = `
uniform highp sampler2DArray cityColor;
uniform highp sampler2DArray cityNormal;
uniform highp sampler2D citySky;
uniform highp sampler3D cityVolume;
uniform vec4 cityCircuits;
uniform vec4 cityGrid;
uniform vec4 cityClock;
uniform vec4 cityAir;
uniform vec4 citySun;
uniform bool cityCoastal;
uniform float flameStrength;
flat in vec4 vCityTint;
flat in vec4 vCityPhysical;
flat in vec4 vCityGlow;
varying vec3 vCityWorld;
`
const cut = `
  vec3 coord = vec3(vUv, vCityTint.a);
  int cityMask = int(vCityPhysical.b + 0.5);
  int surfaceClass = int(vCityGlow.w + .5);
  if (surfaceClass == 12 && !gl_FrontFacing) discard;
  if ((surfaceClass == 1 || surfaceClass == 6 || surfaceClass == 24) && cityClock.z < .008) discard;
  if (surfaceClass == 2 && cityClock.y < .008) discard;
  if (surfaceClass == 4 && cityAir.z < .001) discard;
`
const pigment = `
  vec4 surfaceColor = texture(cityColor, coord);
  if ((cityMask & 1) != 0 && surfaceColor.a < .39) discard;
  // The browser clears RGB at zero alpha during canvas decode. Restore
  // partial texels along the edges of the powder and ash masks.
  if (surfaceClass >= 13 && surfaceClass <= 15) {
    surfaceColor.rgb /= max(surfaceColor.a, .45);
    if (surfaceClass == 13) surfaceColor.rgb *= vec3(1.45,1.52,1.61);
    if (surfaceClass == 15) surfaceColor.rgb *= 2.12;
  }
  #ifdef CITY_GLASS
  diffuseColor.a = vCityPhysical.a;
  #else
  // Water and any mixed batches still share draws with opaque geometry.
  if ((cityMask & 4) != 0 && vCityPhysical.a < .999) {
    float d = fract(52.982 * fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
    if (d > vCityPhysical.a) discard;
  }
  #endif
  diffuseColor.rgb *= surfaceColor.rgb * vCityTint.rgb;
  if (surfaceClass == 24) diffuseColor.rgb = vec3(0.);
`
const shadow = `
  if ((cityMask & 4) != 0 || surfaceClass == 1 || surfaceClass == 2 ||
      surfaceClass == 6 || surfaceClass == 24 || surfaceClass == 4) discard;
  if ((cityMask & 1) != 0 && texture(cityColor, coord).a < .39) discard;
`

const relief = `
  vec4 rma = texture(cityNormal, coord);
  // UV v points down in the packed maps and the metric height derivatives
  // in fabric.py. The cotangent frame follows v, so both signs are positive.
  vec2 slopes = (rma.rg * 2. - 1.) * .96;
  if (surfaceClass == 8) {
    vec2 ripples = vUv + vec2(.0047, .0082) * cityClock.x;
    vec2 crossWaves = vUv * vec2(1.963,1.474) - vec2(.0164, -.0061) * cityClock.x;
    slopes = (texture(cityNormal, vec3(ripples, coord.z)).rg * 2. - 1.)
      + .46 * (texture(cityNormal, vec3(crossWaves, coord.z)).rg * 2. - 1.);
  }
  if (surfaceClass == 9) {
    // Reuse the stone's own finish for close-range grain. Mip filtering
    // attenuates fine variations under grazing views and in the distance.
    vec2 grainUV = vec2(-vUv.y, vUv.x) * 4.75 + .27;
    vec4 grain = texture(cityNormal, vec3(grainUV, coord.z));
    float detail = 1. - smoothstep(1.5, 8., length(vViewPosition));
    slopes += vec2(grain.g-.5, .5-grain.r) * .37 * detail;
    rma.b = mix(rma.b, grain.b, .13 * detail);
  }
`

// Approximate a finite source at oil lamps and window apertures to suppress
// pinprick specular clipping. A small fraction returns from the near masonry.
const punctual = 'getPointLightInfo( pointLight, geometryPosition, directLight );'
const lightingChunk = THREE.ShaderChunk.lights_fragment_begin.replace(punctual, punctual + `
  directLight.color /= 1. + .051 * max(max(directLight.color.r, directLight.color.g), directLight.color.b);
  localSpill += directLight.color;
`)

const shading = `
  vec2 gridUV = (vCityWorld.xz - cityGrid.xy) / cityGrid.zw;
  vec3 wallNormal = transformNormalByInverseViewMatrix(nonPerturbedNormal, viewMatrix);
  vec4 heights = texture2D(citySky, gridUV + wallNormal.xz * .5 / cityGrid.zw);
  float z = vCityWorld.y;
  float openness = mix(heights.r, heights.g, smoothstep(.35, 2.4, z));
  openness = mix(openness, heights.b, smoothstep(2.4, 5.8, z));
  openness = mix(openness, heights.a, smoothstep(5.8, 12., z));
  openness = mix(openness, 1., smoothstep(12., 27., z));
  float ambient = .35 + .69 * smoothstep(.08, .86, openness);
  reflectedLight.indirectDiffuse *= ambient;
  reflectedLight.indirectSpecular *= ambient;
  float skyToWall = (1. - max(0., wallNormal.y)) * smoothstep(.08,.72,openness);
  float front = clamp(dot(-wallNormal, citySun.xyz), 0., 1.);
  vec3 paving = vec3(1.,.77,.55) * citySun.w * skyToWall * (.014 + .016 * front);
  vec3 diffuseSpill = min(vec3(.31), localSpill * .027);
  // Inverse of the logarithmic height spacing in lampVolume. Sample a
  // little way out from each wall and damp light escape into the open air.
  float tier = 3. * log2((max(-1., z + wallNormal.y * .35) + 2.5) / 1.5);
  vec3 point = vec3(gridUV + wallNormal.xz * .41 / cityGrid.zw, (tier + .5) / 18.);
  vec4 watts = texture(cityVolume, point) * cityCircuits;
  vec3 warm = vec3(1., .335, .108) * (watts.r + watts.g) + vec3(1.,.231,.059) * watts.a;
  vec3 cool = vec3(1., .925, .87) * watts.b;
  vec3 rooms = warm * (.177 - .105 * openness) + cool * .091;
  #ifdef CITY_REDUCED
    // The two direct slots can both be occupied by evening lamps. Keep
    // some broad glow around the hearth while it trades places with them.
    float coals = min(1., watts.a * watts.a);
    rooms += vec3(.72,.195,.053) * coals;
    totalEmissiveRadiance += vec3(.032,.009,.003) * coals * cityAir.x;
  #endif
  reflectedLight.indirectDiffuse += cityAir.x * diffuseColor.rgb * (paving + diffuseSpill + rooms);
  if ((cityMask & 2) != 0 || surfaceClass == 3) {
    float back = max(0., -dot(normal, (viewMatrix * vec4(citySun.xyz,0.)).xyz));
    reflectedLight.indirectDiffuse += diffuseColor.rgb * openness * (.025 + citySun.w * (.012 + back * .032));
  }
  // Warm low haze visible only beyond the viewer, strongest toward the sun.
  vec3 look = vCityWorld - cameraPosition;
  float sunward = pow(max(0.,dot(normalize(look),citySun.xyz)), 7.);
  float haze = smoothstep(1.7,35.,length(look)) * (.3+.7*openness) * sunward * cityAir.w;
  totalEmissiveRadiance += vec3(1.,.755,.49) * haze * citySun.w * .013;
  vec3 emission = vCityGlow.rgb;
  if (surfaceClass == 1) {
    float wave = .16 * sin(cityClock.x * 17.49 + dot(vCityWorld, vec3(25.76,-5.87,-11.44)));
    float pulse = .26 * sin(cityClock.x * 8.66 + dot(vCityWorld, vec3(-8.17,-1.45,13.19)));
    float heat = max(.0, vColor.r * (1. + wave + pulse));
    emission = (vec3(2.86,.23,.018)*heat + vec3(2.92,1.37,.116)*heat*heat) * cityClock.z;
  } else if (surfaceClass == 2) emission *= min(1.,cityClock.y * 1.85) * flameStrength;
  else if (surfaceClass == 4) emission = vColor.rgb * cityAir.z * (.04 + cityAir.y * .43) * openness;
  else if (surfaceClass == 5 || surfaceClass == 6) emission *= flameStrength * cityClock.z;
  else if (surfaceClass == 7) emission *= .08 + cityAir.y;
  else if (surfaceClass == 10) emission *= surfaceColor.rgb * vColor.rgb;
  else if (surfaceClass == 11) emission *= 1. - .81 * cityAir.y;
  ${oilLight}
  totalEmissiveRadiance += emission;
`

function customize(shader, maps, flame, state, isDepth, rain, isGlass) {
  Object.assign(shader.uniforms, {
    cityPalette: { value: maps.palette }, cityColor: { value: maps.pigments },
    cityNormal: { value: maps.relief }, citySky: { value: maps.sky },
    cityVolume: state.volume, cityCircuits: { value: state.circuits }, cityCoastal: state.coastal,
    cityGrid: { value: maps.grid }, flameStrength: flame,
    cityClock: { value: state.clock }, citySun: { value: state.sun }, cityAir: { value: state.air }
  })
  const stone = maps.stone && !isDepth && !isGlass
  const coating = isGlass && maps.coating
  if (coating) shader.uniforms.cityCoating = { value: coating }
  if (stone) shader.uniforms.stoneMasks = { value: maps.stone }
  if (rain) Object.assign(shader.uniforms, rain)
  shader.vertexShader = attributes + shader.vertexShader
    .replace('#include <begin_vertex>', '#include <begin_vertex>\n' + lookup + (stone ? stoneShift : ''))
  shader.fragmentShader = samples + (stone ? 'uniform highp sampler2DArray stoneMasks;\n' : '') +
    (coating ? 'uniform sampler2D cityCoating;\n' : '') + (rain ? rainUniforms : '') + shader.fragmentShader
    .replace('#include <map_fragment>', cut + (isDepth ? shadow : pigment))
  if (isDepth) return
  if (!isGlass) samplePigment(shader)
  if (state.sunCaster) shader.uniforms.cityCasterMap = state.sunCaster
  if (stone) shader.fragmentShader = shader.fragmentShader
    .replace('diffuseColor.rgb *= surfaceColor.rgb', stonePigment + 'diffuseColor.rgb *= surfaceColor.rgb')
    .replace('#include <color_fragment>', stoneColor)
  shader.fragmentShader = shader.fragmentShader
    .replace('#include <roughnessmap_fragment>', (maps.relief ? relief : 'vec4 rma = vec4(.5, .5, .91, .1); vec2 slopes = vec2(0.);') +
      (stone ? stoneSample(rain) : '') + (coating ? glassSurface : '') +
      'float roughnessFactor = clamp(vCityPhysical.r * rma.b, .09, 1.);' + (rain ? rainWater : ''))
    .replace('#include <metalnessmap_fragment>', 'float metalnessFactor = clamp(vCityPhysical.g * rma.a, 0., 1.);')
    .replace('#include <normal_fragment_maps>', maps.relief || coating ? `
      vec3 localNormal = vec3(slopes, sqrt(max(.005, 1.0 - dot(slopes, slopes))));
      normal = normalize(tbn * localNormal);
    ` : '')
    .replace('#include <shadowmap_pars_fragment>', state.sunCaster ? contactShadows() : districtShadows)
    .replace('#include <lights_physical_fragment>', (rain ? rainLevel : '') +
      '#include <lights_physical_fragment>\n' + (rain ? rainInterface : ''))
    .replace('#include <lights_fragment_maps>', '#include <lights_fragment_maps>\n' + (rain ? rainReflection : ''))
    .replace('#include <lights_fragment_begin>', 'vec3 localSpill = vec3(0.);\n' +
      (state.sunCaster ? contactLighting(lightingChunk) : lightingChunk))
    .replace('#include <aomap_fragment>', shading + (isGlass ? glassTint : ''))
    .replace('#include <fog_fragment>', districtFog)
    // Direct output skips Finish's shadow tone adjustment. Use a similar
    // neutral curve here for Light and devices without HDR render targets.
    .replace('#include <tonemapping_fragment>', `
      #ifdef TONE_MAPPING
        float meter = dot(gl_FragColor.rgb, vec3(.2126,.7152,.0722)) * toneMappingExposure;
        gl_FragColor.rgb += vec3(.0052,.0059,.0066) * (1. - smoothstep(.0,.115,meter)) / max(.001,toneMappingExposure);
      #endif
      #include <tonemapping_fragment>
    `)
}

export function surfaceMaterials(maps, lamps = lampBatches(maps)) {
  const state = illuminationFor(maps.surfaces)
  for (const [index, row] of (maps.surfaces || []).entries()) {
    maps.palette.image.data[index * 12 + 11] = (maps.stone && stoneClasses.get(row.name)) || effects.get(row.name) || 0
    if (maps.stone) maps.palette.image.data[index * 12 + 6] |= rainFlags(row.name)
  }
  maps.palette.needsUpdate = true
  const common = { side: THREE.DoubleSide, shadowSide: THREE.DoubleSide }
  const lit = new THREE.MeshStandardMaterial({ ...common, vertexColors: true, dithering: true })
  const glass = new THREE.MeshStandardMaterial({ vertexColors: true, dithering: true,
    transparent: true, depthWrite: false, side: THREE.FrontSide })
  const depth = new THREE.MeshDepthMaterial({ side: THREE.DoubleSide, depthPacking: THREE.RGBADepthPacking })
  const flame = { value: 1 }
  const weather = maps.stone && maps.surfaces ? rainBindings(maps.surfaces, lit, maps.models) : () => null
  for (const mat of [lit, depth, glass]) {
    mat.defaultAttributeValues = { aLoose: [0], aLined: [0] }
    mat.defines = { ...mat.defines, USE_UV: 1 }
    if (mat === glass) mat.defines.CITY_GLASS = 1
    if (mat !== depth && (maps.relief || (mat === glass && maps.coating))) mat.defines.USE_NORMALMAP_TANGENTSPACE = 1
    if (mat !== depth && !maps.relief) mat.defines.CITY_REDUCED = 1
    mat.onBeforeCompile = shader => customize(shader, maps, flame, state, mat === depth, mat === lit && weather(), mat === glass)
    const pass = mat === depth ? 'depth' : mat === glass ? 'glass' : 'lit'
    mat.customProgramCacheKey = () => 'regia-' + pass + Boolean(maps.relief) + Boolean(maps.stone) +
      (mat === glass && maps.coating ? '-coated' : '') + (mat === lit && weather() ? '-wet' : '') +
      (mat !== depth && state.sunCaster ? '-sun' : '')
  }
  // Solid masonry can use Three's cheaper built-in shadow shader. The other
  // batches need the animated vertices or pixel coverage of the colour pass.
  function needsDepth(model) {
    return model.materials.some(i => {
      const row = maps.surfaces?.[i]
      if (!row || (row.flags & 5)) return true
      const effect = effects.get(row.name)
      return effect <= 4 || effect === 6
    })
  }
  const wovenIds = (maps.surfaces || []).map(row => woven.has(row.name))
  const applyStone = stoneWork(maps)
  const applyCrust = breadCrust(maps)
  function prepare(geometry, model) {
    applyStone?.(geometry, model)
    applyCrust?.(geometry, model)
    if (model.materials.some(i => wovenIds[i])) lineFabric(geometry, wovenIds)
    if (lamps.fixtures.has(model)) markOil(geometry, lamps.flame)
    if (lamps.glass.has(model)) orderVessel(geometry)
  }
  return { lit, glass, depth, flame, needsDepth, prepare }
}

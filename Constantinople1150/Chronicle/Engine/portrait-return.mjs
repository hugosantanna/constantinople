// Reuse the district-owned images and mutable light vectors. A library in
// the fitting room or the portrait atelier has no district to bind.
export function portraitReturn(maps, rig, query = new URLSearchParams(globalThis.location?.search)) {
  if (query.get('portraitLight') === 'classic' || !maps?.sky?.isTexture ||
      !maps.grid?.isVector4 || !rig?.volume?.value?.isData3DTexture ||
      !rig.circuits?.isVector4 || !rig.air?.isVector4 || !rig.sun?.isVector4) return null
  return {
    portraitSky:{ value:maps.sky }, portraitGrid:{ value:maps.grid },
    portraitRooms:rig.volume, portraitPower:{ value:rig.circuits },
    portraitAir:{ value:rig.air }, portraitSun:{ value:rig.sun }, portraitDamp:{ value:0 },
    portraitGain:{ value:1 } // one-pose comparison in the lighting review
  }
}

const declarations = `
  uniform highp sampler2D portraitSky;
  uniform highp sampler3D portraitRooms;
  uniform vec4 portraitGrid;
  uniform vec4 portraitPower;
  uniform vec4 portraitAir;
  uniform vec4 portraitSun;
  uniform float portraitDamp;
  uniform float portraitGain;
`

// The current pose already includes the head and clothing bones. Recover a
// world position from its view-space vector, avoiding a new mesh attribute.
const room = `
  vec3 point = cameraPosition - (vec4(vViewPosition,0.) * viewMatrix).xyz;
  vec3 surface = transformNormalByInverseViewMatrix(nonPerturbedNormal,viewMatrix);
  vec3 outside = point + .47 * surface;
  vec2 cell = (outside.xz-portraitGrid.xy)/portraitGrid.zw;
  vec4 height = texture2D(portraitSky,cell);
  float z = outside.y;
  float access = mix(height.r,height.g,smoothstep(.35,2.4,z));
  access = mix(access,height.b,smoothstep(2.4,5.8,z));
  access = mix(access,height.a,smoothstep(5.8,12.,z));
  access = mix(access,1.,smoothstep(12.,27.,z));

  // Same spatial tiers and four independent circuits as lampVolume.
  float tier = 3.*log2((max(-1.,z)+2.5)/1.5);
  vec4 watts = texture(portraitRooms,vec3(cell,(tier+.5)/18.))*portraitPower;
  vec3 warm = vec3(1.,.335,.108)*(watts.r+watts.g) + vec3(1.,.231,.059)*watts.a;
  vec3 rooms = warm*(.177-.105*access) + vec3(1.,.925,.87)*watts.b*.091;
  vec3 spill = min(vec3(.17),portraitNearSpill*.051);

  float openSky = smoothstep(.12,.87,access);
  float day = portraitAir.y, night = 1.-day;
  // Wet stone alters the broad street return. Moisture on the individual
  // actor is still controlled by the separate garment and roof history.
  float damp = portraitDamp*smoothstep(.52,.91,height.r)*openSky;
  float front = clamp(dot(-surface,portraitSun.xyz),0.,1.);
  float fromBelow = clamp(.75-.67*surface.y,.08,1.);
  vec3 stone = mix(vec3(1.,.79,.57),vec3(.77,.89,1.),damp);
  vec3 paving = stone*portraitSun.w*day*openSky*fromBelow*(.007+.011*front)*.61;
  vec3 sky = vec3(0.);
  #if NUM_HEMI_LIGHTS > 0
    sky = hemisphereLights[0].skyColor;
  #endif
  vec3 cold = sky*openSky*fromBelow*night*.36*(.68+.58*damp);
  float energy = portraitAir.x*portraitFinish.x*portraitGain;
  float exposed = energy*(1.-.82*cavity);
  reflectedLight.indirectDiffuse *= 1.-energy*(1.-access)*.17;
  reflectedLight.indirectDiffuse += material.diffuseColor*(rooms+paving+cold+spill)*exposed*DIFFUSE_SHARE;
`

// A broad source above the street is visible in wet skin and dark hair.
// Bound the grazing peak so the forehead and each lock retain their colour.
const overhead = `
  #if NUM_HEMI_LIGHTS > 0
    vec3 eye = normalize(vViewPosition);
    vec3 field = normalize(mix(normal,nonPerturbedNormal,.61));
    CROWN_FIELD
    vec3 ray = reflect(-eye,field);
    float visibleSky = smoothstep(-.52,.84,dot(hemisphereLights[0].direction,ray));
    float grazing = 1.-saturate(dot(field,eye));
    float fresnel = .037+.116*grazing*grazing*grazing;
    float source = .26+.74*visibleSky;
    float sunward = max(0.,dot(mat3(viewMatrix)*portraitSun.xyz,ray));
    source *= 1.+.36*sunward*sunward*sunward*sunward;
    float amount = 1.95*openSky*exposed*GLOSS_SHARE*(night+.139*day)*(.56+.66*damp);
    vec3 reflection = mix(sky,vec3(dot(sky,vec3(.25,.5,.25))),.45);
    reflectedLight.indirectSpecular += reflection*amount*fresnel*source;
  #endif
`

const crown = 'field = normalize(mix(field,normalize(vCrown.xyz),.71*saturate(vCrown.w)));'
const response = {
  skin: [1,1], hair: [.76,.28], eye: [.34,.14], cloth: [.74,.079]
}
const normal = 'vec3 geometryNormal = normal;'
const point = 'getPointLightInfo( pointLight, geometryPosition, directLight );'
const output = 'vec3 totalDiffuse ='

// Apply only to skinned actors with baked sky access. The physical point
// light and its current attenuation are left intact. A bounded fraction
// represents the local diffuse reflection off surrounding stone.
export function shadeReturn(shader, kind, uniforms) {
  const source = shader.fragmentShader
  if (![normal,point,output].every(anchor => source.includes(anchor))) {
    throw Error('Recheck the district return against Three and the portrait lighting pass')
  }
  Object.assign(shader.uniforms,uniforms)
  const [diffuse,gloss] = response[kind] ?? response.cloth
  const diffuseLight = room.replace('DIFFUSE_SHARE',diffuse.toFixed(3))
  const reflection = overhead.replace('GLOSS_SHARE',gloss.toFixed(3))
    .replace('CROWN_FIELD',kind === 'hair' ? crown : '')
  shader.fragmentShader = declarations + source
    .replace(normal,normal+'\n  vec3 portraitNearSpill = vec3(0.);')
    .replace(point,point+'\n  portraitNearSpill += directLight.color/(1.+.073*max3(directLight.color));')
    .replace(output,'{\n'+diffuseLight+reflection+'\n}\n'+output)
}

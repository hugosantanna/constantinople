import * as THREE from 'three'
import { RainCast } from './rain-cast.mjs'
import { rainPortrait } from './rain-cast-light.mjs'
import { portraitReturn, shadeReturn } from './portrait-return.mjs'
import { samplePigment } from './coverage.mjs'

// All lengths in this module are metres in the original, Y-up rest rig.
// Skin, character and camera are independent: a glance cannot slide a
// line across the forehead, and zooming changes only the sampled mip.
export function portraitKind(name) {
  if (/^Portrait\d+$/.test(name)) return 'skin'
  if (name === 'Iris') return 'eye'
  if (name === 'Lock') return 'hair'
  if (name === 'Homespun' || name === 'MadderWool') return 'cloth'
  if (name === 'Brocade' || name === 'WovenBands') return 'trim'
  return null
}

function edit(source, anchor, body) {
  if (!source.includes(anchor)) throw Error('Recheck Three.js portrait shader at ' + anchor)
  return source.replace(anchor, () => body)
}

const faceUV = `
  uniform vec4 restHead;
  varying vec3 headChart;
`
const base = `
  uniform vec4 portraitFinish;
  uniform float eyeSpacing;
`

// Adapt the district's two charts. The actor bake already includes a
// vertex sample of the flush around the cheeks. Only add fine pigment
// and relief here. The GLB's tangent basis uses the opposite green axis
// to the original Unreal textures.
const detail = `
  float nearSkin = 1. - smoothstep(1.7, 5.8, length(vViewPosition));
  float skinMix = portraitFinish.x * nearSkin;
  vec2 cheek = vec2(.5, .358) + headChart.xy * vec2(1., -1.) / .194;
  float coverage = smoothstep(-.031,.015,headChart.z)
                 * (1. - smoothstep(.067,.096,abs(headChart.x)))
                 * smoothstep(-.119,-.088,headChart.y)
                 * (1. - smoothstep(.052,.069,headChart.y));
  vec4 relief = texture(performerCharts, vec3(vNormalMapUv * 17.3, 0.));
  vec4 marks = texture(performerCharts, vec3(cheek, 1.));
  float polish = texture(performerCharts, vec3(cheek, 2.)).r;
  vec2 pores = (relief.rg * 2. - 1.) * vec2(1., -1.);
  vec2 folds = (marks.rg * 2. - 1.) * vec2(1., -1.);
  vec2 slope = pores * portraitFinish.y + folds * (.63 * coverage);
  float tint = (.85 + .31 * relief.a) * (1. - coverage * .52 * (marks.b - .14));
  diffuseColor.rgb *= mix(1., tint, skinMix);
  float sheen = roughnessFactor * (relief.b + .11) - .503 * coverage * (polish - .42);
  roughnessFactor = mix(roughnessFactor, clamp(sheen, .386, .92), skinMix);
`

const eyes = `
  // Only the two globes. A turquoise clasp can use the same material.
  vec2 orbit = vec2(abs(headChart.x) - eyeSpacing, headChart.y + .00248);
  float radial = length(orbit);
  float globe = (1. - smoothstep(.014, .019, radial)) * portraitFinish.x;
  float iris = (1. - smoothstep(.0056,.0069,radial)) * globe;
  float shadeTop = smoothstep(-.0025,.0062, orbit.y + 26. * orbit.x * orbit.x);
  float margin = smoothstep(.006, .014, abs(orbit.x));
  float tear = smoothstep(.003,.008,-orbit.y);
  float shade = (1. - .57 * shadeTop) * (1. - .47 * margin) * (1. - .13 * tear);
  diffuseColor.rgb *= mix(1., shade, globe);
  diffuseColor.rgb *= mix(vec3(1.), vec3(.84,.85,.86), globe - iris);
  diffuseColor.rgb *= 1. + iris * .26;
  // Suppress subpixel highlights when seen across the square.
  float smallEye = smoothstep(1.9, 9., length(vViewPosition));
  roughnessFactor = mix(roughnessFactor, .145 + .32 * smallEye, globe);
`

// Soften only the diffuse terminator. Integrating the wrapped cosine
// over the sphere introduces the square in the denominator. The direct
// light has already passed shadow testing and distance attenuation.
const wrap = `
  float facingSkin = dot(geometryNormal, directLight.direction);
  vec3 reach = vec3(.31, .125, .066) * portraitFinish.z;
  vec3 band = max(vec3(0.), facingSkin + reach) / ((1. + reach) * (1. + reach));
  vec3 softened = mix(irradiance, band * directLight.color, .69 * portraitFinish.x);
  reflectedLight.directDiffuse += softened * diffuseBRDF * (1.0 - F);
`

const skinLight = `
  float cheekAngle = 1. - saturate(dot(nonPerturbedNormal, normalize(vViewPosition)));
  reflectedLight.directDiffuse *= mix(vec3(1.), vec3(.864,.90,.937), portraitFinish.x);
  reflectedLight.indirectDiffuse *= 1. + vec3(.59,.189,.102) * (.055 + .17 * cheekAngle) * portraitFinish.x;
  reflectedLight.directSpecular *= 1. - .348 * portraitFinish.x;
  reflectedLight.indirectSpecular *= 1. - .348 * portraitFinish.x;
`
const eyeLight = `
  // Only the coloured annulus catches this diffuse bounce. The pupil,
  // limbal ring, sclera and the two small modelled catchlights stay intact.
  float annulus = smoothstep(.0025,.0034,radial)*(1.-smoothstep(.0049,.0058,radial));
  float lower = 1.-smoothstep(-.0024,.0028,orbit.y);
  #if defined(USE_COLOR) || defined(USE_COLOR_ALPHA)
    annulus *= 1.-smoothstep(.7,.85,vColor.r);
  #endif
  float inward = max3(reflectedLight.indirectDiffuse);
  float forward = max3(reflectedLight.directDiffuse);
  float inShade = 1.-smoothstep(.26,.74,forward/max(.001,inward+forward));
  float resolved = 1.-smoothstep(.0014,.0048,length(fwidth(orbit)));
  reflectedLight.indirectDiffuse *= 1.+iris*annulus*(.28+1.12*lower)*portraitOptics*inShade*resolved;
  reflectedLight.directSpecular *= 1. - globe * (.29 + .48 * shadeTop + .14 * margin);
  reflectedLight.indirectSpecular *= 1. - globe * (.14 + .51 * shadeTop);
`

// Estimate the broad contour from the rest head. Transform its direction
// with the hair bones so the rim follows a nod. The narrow brow, lashes
// and beard share this material but transmit much less light than the cap.
const crown = `
  #include <skinnormal_vertex>
  vec3 scalp = (position-restHead.xyz)*restHead.w;
  vec3 field = (scalp + vec3(0.,.019,.096))*vec3(1.33,.93,1.);
  #ifdef USE_SKINNING
    field = (skinMatrix * vec4(field,0.)).xyz;
  #endif
  float cap = smoothstep(.022,.047,scalp.y) + 1. - smoothstep(-.1,-.02,scalp.z);
  float jaw = (1.-smoothstep(-.046,-.026,scalp.y))*smoothstep(-.068,-.027,scalp.z);
  vCrown = vec4(normalize(normalMatrix*field), min(1.,cap)-jaw);
`

// The groom has subpixel tapered ribbons. At grazing incidence a single
// facet can return a white point while the next one goes dark. Keep the
// ordinary reflection toward the light. For backlighting, bound that peak
// and spread some of the light along the curve of the individual lock.
const coat = `
  vec3 glint = irradiance * specularBRDF * material.multiScatteringCompensation;
  float back = smoothstep(.31,.93,-dot(geometryViewDir,directLight.direction));
  if (back > 0. && directLight.visible && portraitOptics*portraitFinish.x > 0.) {
    vec3 field = normalize(vCrown.xyz);
    float reach = smoothstep(-.46,.16,dot(field,directLight.direction));
    float cap = saturate(vCrown.w);
    float rim = cap*(1.-smoothstep(0.,.72,dot(field,geometryViewDir)));
    float farLock = smoothstep(.50,1.81,length(geometryPosition));
    float peak = mix(.092,.045,farLock);
    vec3 bounded = glint * (.34*reach / (1. + max3(glint)/peak));
    float alignment = 1.;
    #ifdef USE_TANGENT
      // The longitudinal chart coordinate follows each shaft. The cosine
      // of the sum of the two longitudinal angles gives a broad lobe.
      vec3 lock = normalize(vBitangent);
      float tv = clamp(dot(lock,geometryViewDir),-.999,.999);
      float tl = clamp(dot(lock,directLight.direction),-.999,.999);
      alignment = pow(max(0.,sqrt((1.-tv*tv)*(1.-tl*tl))-tv*tl),8.);
    #endif
    float fine = .0068*mix(.18,1.,cap)*(.42+.58*alignment);
    float broad = .034*rim*(.64+.36*alignment);
    vec3 through = directLight.color*reach*(fine+broad)*vec3(1.,.65,.39);
    glint = mix(glint,bounded*vec3(1.,.84,.74)+through,back*portraitOptics*portraitFinish.x);
  }
  reflectedLight.directSpecular += glint;
`

function fibres(kind) {
  const nap = { hair: .22, cloth: .46, trim: .29 }[kind]
  return `
    float grazingFibre = 1. - saturate(dot(nonPerturbedNormal, normalize(vViewPosition)));
    float nap = ${nap} * portraitFinish.w * portraitFinish.x;
    float backlit = nap * grazingFibre * grazingFibre;
    reflectedLight.indirectDiffuse *= 1. + backlit;
    reflectedLight.directDiffuse *= 1. + backlit * .63;
    reflectedLight.directSpecular *= 1. - nap * .75;
  `
}

const skyDirections = `
  attribute vec4 _sky;
  varying vec4 vSkyAccess;
`
const skyVertex = `
  #include <skinnormal_vertex>
  vec3 openNormal = 2. * _sky.xyz - 1.;
  #ifdef USE_SKINNING
    openNormal = (skinMatrix * vec4(openNormal, 0.)).xyz;
  #endif
  vSkyAccess = vec4(normalMatrix * openNormal, _sky.w);
`
const incoming = `
  float cavity = clamp(1. - vSkyAccess.w, 0., 1.) * localShade * portraitFinish.x;
  vec3 skyNormal = normalize(mix(geometryNormal, vSkyAccess.xyz, cavity * .44));
`
const ambient = `
  reflectedLight.indirectDiffuse *= 1. - .82 * cavity;
  reflectedLight.indirectSpecular *= 1. - .94 * cavity;
`

export function shadePortrait(shader, kind, { finish, charts, occlusion, optics }, head, spacing,
                              useDetail, skylight, stubble = false) {
  samplePigment(shader)
  shader.uniforms.portraitFinish = finish
  let vs = shader.vertexShader
  let fs = shader.fragmentShader
  let light = ''
  if (kind === 'hair' || kind === 'eye') {
    shader.uniforms.portraitOptics = optics
    fs = 'uniform float portraitOptics;\n' + fs
  }
  if (kind === 'hair') {
    // A short whisker covers only part of a pixel. Let a little of the
    // lighter undertone through the thinnest strands. A full beard instead
    // has a second dark surface underneath and must retain its pigment.
    shader.uniforms.shortWhiskers = { value: stubble ? 1 : 0 }
    fs = 'uniform float shortWhiskers;\n' + edit(fs, '#include <normal_fragment_maps>', `
      #include <normal_fragment_maps>
      float thin = smoothstep(.69,3.3,length(fwidth(nonPerturbedNormal)));
      float beard = saturate(-vCrown.w);
      float lift = (.25*(1.-saturate(vCrown.w))+.51*beard)*thin*portraitFinish.x*portraitOptics*shortWhiskers;
      diffuseColor.rgb = mix(diffuseColor.rgb,sqrt(max(vec3(0.),diffuseColor.rgb)),lift);
    `)
    shader.uniforms.restHead = { value: head }
    vs = 'uniform vec4 restHead;\nvarying vec4 vCrown;\n' + edit(vs, '#include <skinnormal_vertex>', crown)
    fs = 'varying vec4 vCrown;\n' + edit(fs, '#include <lights_physical_pars_fragment>',
      edit(THREE.ShaderChunk.lights_physical_pars_fragment,
        'reflectedLight.directSpecular += irradiance * specularBRDF * material.multiScatteringCompensation;', coat))
  }
  if (kind === 'eye' || kind === 'skin') {
    shader.uniforms.restHead = { value: head }
    shader.uniforms.eyeSpacing = { value: spacing }
    vs = faceUV + edit(vs, '#include <begin_vertex>', `
      #include <begin_vertex>
      headChart = (position - restHead.xyz) * restHead.w;
    `)
    fs = faceUV + fs
    if (kind === 'skin') {
      if (useDetail) {
        shader.uniforms.performerCharts = charts
        fs = 'uniform highp sampler2DArray performerCharts;\n' + edit(fs, '#include <normal_fragment_maps>',
          detail + edit(THREE.ShaderChunk.normal_fragment_maps, 'mapN.xy *= normalScale;', `
            mapN.xy *= normalScale;
            mapN = mix(mapN, vec3(slope, 1.), skinMix);
          `))
      }
      fs = edit(fs, '#include <lights_physical_pars_fragment>',
        edit(THREE.ShaderChunk.lights_physical_pars_fragment,
          'reflectedLight.directDiffuse += irradiance * diffuseBRDF * ( 1.0 - F );', wrap))
      light = skinLight
    } else {
      fs = edit(fs, '#include <normal_fragment_begin>', eyes + '#include <normal_fragment_begin>')
      light = eyeLight
    }
  } else if (kind) light = fibres(kind)
  if (skylight) {
    shader.uniforms.localShade = occlusion
    vs = skyDirections + edit(vs, '#include <skinnormal_vertex>', skyVertex)
    fs = 'varying vec4 vSkyAccess;\nuniform float localShade;\n' + fs
    const hemisphere = 'getHemisphereLightIrradiance( hemisphereLights[ i ], geometryNormal )'
    let direct = edit(THREE.ShaderChunk.lights_fragment_begin,
      'vec3 geometryNormal = normal;', 'vec3 geometryNormal = normal;\n' + incoming)
    direct = edit(direct, hemisphere, hemisphere.replace('geometryNormal', 'skyNormal'))
    fs = edit(fs, '#include <lights_fragment_begin>', direct)
    fs = edit(fs, '#include <lights_fragment_maps>',
      edit(THREE.ShaderChunk.lights_fragment_maps, 'getIBLIrradiance( geometryNormal )', 'getIBLIrradiance( skyNormal )'))
    // Orbital shade above already accounts for most of the lid. The
    // sclera under the hood must stay readable in diffuse light.
    light += kind === 'eye' ? 'cavity *= .22;\n' + ambient : ambient
  }
  shader.vertexShader = vs
  shader.fragmentShader = base + edit(fs, 'vec3 totalDiffuse =', light + '\nvec3 totalDiffuse =')
}

export const portraitSettings = {
  amount: { start: 1, max: 1, name: ['Character detail', 'Detalhe dos personagens'] },
  relief: { start: 1.21, max: 2, name: ['Skin relief', 'Relevo da pele'] },
  scatter: { start: .79, max: 1.5, name: ['Soft light', 'Luz suave'] },
  cloth: { start: 1, max: 2, name: ['Cloth sheen', 'Brilho do tecido'] },
  shade: { start: .74, max: 1, name: ['Local shade', 'Sombra local'] }
}

const fields = Object.keys(portraitSettings)

export class PortraitLight {
  constructor() {
    // New renders share these controls, including the equipment preview.
    this.finish = { value: new THREE.Vector4() }
    this.occlusion = { value: 0 }
    // Isolate the optical changes for paired renders of the same take.
    this.optics = { value: 1 }
    this.outdoors = new RainCast()
    this.reset()
    this.used = new WeakSet()
  }

  reset() {
    this.tune(Object.fromEntries(fields.map(k => [k, portraitSettings[k].start])))
  }

  get settings() {
    const values = [...this.finish.value, this.occlusion.value]
    return Object.fromEntries(fields.map((field, index) => [field, values[index]]))
  }

  tune(values) {
    if (!values || Array.isArray(values) || typeof values !== 'object' ||
        !Object.entries(values).every(([key, n]) => fields.includes(key) &&
        Number.isFinite(n) && n >= 0 && n <= portraitSettings[key].max)) return false
    const { amount, relief, scatter, cloth, shade } = { ...this.settings, ...values }
    this.finish.value.set(amount, relief, scatter, cloth)
    this.occlusion.value = shade
    return true
  }

  read(params) {
    if (params.get('complexion') === 'original') return this.tune({ amount: 0 })
    const parts = params.get('portrait')?.split(',')
    if (parts?.length !== fields.length || parts.some(x => !/^\d(?:\.\d{1,3})?$/.test(x))) return false
    return this.tune(Object.fromEntries(fields.map((k, i) => [k, Number(parts[i])])))
  }

  record(params) {
    params.set('portrait', Object.values(this.settings).map(n=>+n.toFixed(3)).join(','))
  }

  // Bind once at Stage.load, before the first material compilation.
  bindDistrict(maps, rig, params) {
    this.returnLight = portraitReturn(maps, rig, params)
  }

  weather(actors, rain, player) {
    this.outdoors.update(actors, rain, player)
    if (this.returnLight) this.returnLight.portraitDamp.value = rain.clock.current.wetness
  }

  mount({ scene, descriptor }) {
    if (!['actor','view','fitting'].includes(descriptor.kind)) {
      // A staff can be thinner than a pixel along its whole length.
      // Retain authored hooks and translucent materials on borrowed props.
      scene.traverse(part => {
        const m = part.material
        if (part.isMesh && m?.isMeshStandardMaterial && m.vertexColors && !m.transparent &&
            m.onBeforeCompile === THREE.Material.prototype.onBeforeCompile) {
          m.onBeforeCompile = samplePigment
        }
      })
      return
    }
    this.outdoors.register(scene, descriptor)
    const marker = scene.getObjectByName('eyes')
    const pos = marker?.getWorldPosition(new THREE.Vector3()) || new THREE.Vector3(0, 8, 0)
    const inv = 1.731 / (descriptor.height || 1.731)
    const head = new THREE.Vector4(pos.x, pos.y, pos.z, inv)
    // Matches Characters/whiskers.py dress(). The other actors have a
    // continuous beard shell or no whiskers at all.
    const stubble = descriptor.file === 'leon.glb'
    const pupil = scene.getObjectByName('globe_l')?.getWorldPosition(new THREE.Vector3())
    const spacing = pupil ? Math.abs(pupil.x - pos.x) * inv : .032
    scene.traverse(part => {
      if (!part.isSkinnedMesh) return
      const m = part.material
      const kind = portraitKind(m.name)
      const skylight = part.geometry.hasAttribute('_sky')
      if ((!kind && !skylight) || this.used.has(m)) return
      if (skylight) this.baked = true
      this.used.add(m)
      const maps = () => kind === 'skin' && !!m.normalMap && !!this.charts
      const binding = this.outdoors.bind(m, descriptor)
      const wet = () => binding && this.outdoors.enabled
      const reflected = () => skylight && this.returnLight
      m.customProgramCacheKey = () => `portrait-2-${kind}-${maps()}-${skylight}` +
        (wet() ? '-wet-'+binding.kind : '') + (reflected() ? '-district' : '')
      m.onBeforeCompile = shader => {
        shadePortrait(shader, kind, this, head, spacing, maps(), skylight, stubble)
        if (wet()) rainPortrait(shader, binding, skylight)
        if (reflected()) shadeReturn(shader, kind, this.returnLight)
      }
      m.needsUpdate = true
    })
  }
}

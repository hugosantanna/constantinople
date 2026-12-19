import * as THREE from 'three'

const lampMode = () => new URLSearchParams(globalThis.location?.search).get('lamp')

export async function lampCoating(settings, asset, mode = lampMode()) {
  if (!settings || mode === 'classic' || mode === 'plain') return null
  if (settings.version !== 1) throw Error('Rebuild the lamp coatings with Develop.cmd PrepareRPG.')
  const buf = await (await asset(settings.path)).arrayBuffer()
  if (buf.byteLength !== 256*256*4) throw Error('Damaged lamp coating. Run Develop.cmd PrepareRPG.')
  const finish = new THREE.DataTexture(new Uint8Array(buf), 256, 256)
  finish.wrapS = THREE.RepeatWrapping
  finish.magFilter = THREE.LinearFilter
  finish.minFilter = THREE.LinearMipmapLinearFilter
  finish.generateMipmaps = true
  finish.needsUpdate = true
  return finish
}

// District/Tools/fixtures.py separates the outer vessels from the hardware,
// wicks and liquid. The nave uses independent meshes in marble.py. A mixed
// batch, water in the font, a future opaque replacement or a shadow caster
// must stay on the original pass.
const vessels = ['Lamp_GlassSingle', 'Lamp_SilverDish', 'Polykandelon_Cross', 'Polykandelon_Disc']

export function lampBatches({ models, surfaces }, mode = lampMode()) {
  const glass = new Set(), fixtures = new Set()
  if (mode === 'classic' || !models || !surfaces) return { glass, fixtures }
  const shell = (model, material) => {
    if (!model || model.casts || !model.materials?.length) return false
    return model.materials.every(id => {
      const row = surfaces[id]
      return row?.name === material && row.flags === 4 && row.alpha > 0 && row.alpha < 1
    })
  }
  const flame = surfaces.findIndex(s => s.name === 'Fit_Flame')
  for (const name of vessels) {
    const pane = models['Glazing_' + name], lamp = models['Fit_' + name]
    if (!shell(pane, 'Fit_SodaGlass')) continue
    glass.add(pane)
    if (flame >= 0 && lamp?.materials.includes(flame)) fixtures.add(lamp)
  }
  if (shell(models.Naos_Glass, 'Naos_LampGlass')) glass.add(models.Naos_Glass)
  return { glass, fixtures, flame }
}

// The left side of the imported atlas maps to the individual flame. The
// right side runs up the filled bowl. A simplified fixture may retain only
// the latter. Leave unknown UV layouts and other uses of Fit_Flame alone.
export function markOil(geometry, flame) {
  const { aSurface, aLined, uv } = geometry.attributes
  if (!aSurface || !uv || aLined) return
  const ids = new Uint8Array(aSurface.count)
  for (let i = 0; i < ids.length; i++) {
    if (aSurface.getX(i) !== flame) continue
    const u = uv.getX(i), v = uv.getY(i)
    if (!(u >= .049 && u <= .951 && Math.abs(u - .5) >= .049 && v >= -.001 && v <= 1.001)) return
    ids[i] = 24
  }
  geometry.setAttribute('aLined', new THREE.BufferAttribute(ids, 1))
  wickDirections(geometry, ids)
}

// On the detailed lamps each section of the oil surface has its own UVs.
// The emitter has no diffuse colour. Reuse those three bytes on the liquid
// for the vector to the nearest wick's luminous core (±64 mm per axis).
// The simplified models without a wick base fall back to the oil gradient.
function wickDirections({attributes:{position,uv,color}}, ids) {
  if (!position || !color?.normalized) return
  const roots = [], point = new THREE.Vector3()
  for (let i=0; i<ids.length; i++) {
    if (!ids[i] || uv.getX(i) >= .5 || uv.getY(i) < .999) continue
    point.fromBufferAttribute(position,i)
    point.y += .010
    if (!roots.some(p => p.equals(point))) roots.push(point.clone())
  }
  for (let i=0; i<ids.length; i++) {
    if (!ids[i] || uv.getX(i) < .5) continue
    color.setXYZ(i,0,0,0)
    if (uv.getY(i) > .141) continue
    point.fromBufferAttribute(position,i)
    let core, best = .06**2
    for (const p of roots) {
      const d = point.distanceToSquared(p)
      if (d < best) { core=p; best=d }
    }
    if (!core) continue
    point.subVectors(core,point).divideScalar(.128).addScalar(.5)
    color.setXYZ(i,point.x,point.y,point.z)
  }
}

// Winding in the lathed vessel's UVs reverses past the lip. All inside
// faces live in its top half. Draw the far inner wall before the near outer
// wall. Keep the original ordering within each part, and leave simplified
// meshes alone when collapsed triangles no longer obey that convention.
export function orderVessel(geometry) {
  const { index, attributes:{ uv } } = geometry
  if (!index || !uv) return
  const inner = [], outer = []
  for (let i = 0; i < index.count; i += 3) {
    const a = index.getX(i), b = index.getX(i+1), c = index.getX(i+2)
    const x = uv.getX(a), y = uv.getY(a)
    const signed = (uv.getX(b)-x)*(uv.getY(c)-y) - (uv.getX(c)-x)*(uv.getY(b)-y)
    if (signed > 0) {
      if (Math.max(y,uv.getY(b),uv.getY(c)) > .5) return
      inner.push(a,b,c)
    } else outer.push(a,b,c)
  }
  index.array.set(inner)
  index.array.set(outer, inner.length)
}

// A cone's flame is 37 mm tall. Bend only the tip by a few millimetres.
// Clock time and the placed fixture anchor remain stable across LOD changes.
export const wick = `
  if (aLined == 24. && vUv.x < .5) {
    float phase = dot(instanceMatrix[3].xz + position.xz, vec2(9.3,13.2));
    float height = clamp(1. - vUv.y, 0., 1.);
    float lean = height * height * min(1.5, cityClock.w);
    transformed.x += lean * (.0017 * sin(tick*13.7+phase) + .0007 * sin(tick*22.4-phase));
    transformed.z += lean * .0013 * sin(tick*11.7-phase);
  }
  #ifdef USE_COLOR
  if (aLined == 24. && vUv.x > .5) {
    vColor.rgb = color.r > 0. ? mat3(modelViewMatrix * instanceMatrix) * (color.rgb - .5) : vec3(0.);
  }
  #endif
`

// Reconstruct the two vertical gradients from Furnishings/Lighting/Source/
// make_textures.py flame(). UVs in the glTF already run top to bottom.
// kit.py reads the texture as sRGB and multiplies linear emission by nine.
export const oilLight = `
  if (surfaceClass == 24) {
    float h = 1. - vUv.y;
    vec3 light;
    if (vUv.x < .5) {
      light = mix(vec3(.10,.20,.55), vec3(1.,.86,.50), smoothstep(.03,.22,h));
      light = mix(light, vec3(1.,.62,.20), smoothstep(.40,.75,h));
      light = mix(light, vec3(.85,.30,.06), smoothstep(.75,1.,h));
    } else {
      light = mix(vec3(.10,.11,.05), vec3(.30,.30,.13), smoothstep(0.,.45,h));
      light = mix(light, vec3(.05,.03,.01), smoothstep(.43,.47,h));
      light = mix(light, vec3(.42,.21,.035), smoothstep(.49,.56,h));
      light = mix(light, vec3(.50,.28,.06), smoothstep(.80,1.,h));
    }
    emission = sRGBTransferEOTF(vec4(light,1.)).rgb * 9. * flameStrength * cityClock.z;
    // At the edge we look through a thinner column of glowing liquid.
    // The cosine estimates the chord length through each circular slice.
    vec3 eye = normalize(vViewPosition);
    float path = clamp(abs(dot(nonPerturbedNormal, eye)),0.,1.);
    float through = mix(.11,1.,path*path);
    if (vUv.x > .5) {
      // Water below the tide line receives less of the warm oil glow.
      emission *= through * mix(vec3(.39,.27,.19),vec3(1.,.83,.65),smoothstep(.43,.54,h));
      if (h > .858 && dot(vColor.rgb,vColor.rgb) > .0001) {
        vec3 toward = normalize(vColor.rgb);
        float falloff = max(0.,dot(nonPerturbedNormal,toward));
        float reflected = max(0.,dot(reflect(-eye,nonPerturbedNormal),toward));
        emission *= mix(vec3(.14,.085,.047),vec3(1.,.82,.64),falloff*falloff);
        emission += vec3(1.65,.96,.43) * pow(reflected,31.) * flameStrength * cityClock.z;
      }
    } else {
      emission *= mix(.18,1.06,path*path) * (1. - .64*smoothstep(.48,1.,h));
    }
  }
`

// Only the lighting kit maps this coating onto its own glass. Keep the
// separate nave artwork on its authored colours and roughness.
export const glassSurface = `
  if (surfaceClass == 25) {
    vec4 layer = texture(cityCoating,vUv);
    slopes = layer.rg * 2. - 1.;
    rma.b = layer.b / max(.001,vCityPhysical.r);
    float soot = smoothstep(.18,.54,layer.b);
    diffuseColor.rgb *= mix(vec3(.74,.86,.72), vec3(.033,.018,.016), soot);
    diffuseColor.a = mix(vCityPhysical.a,layer.a,.66);
  }
`

// A single front-facing pass through the original thin shell. Its open
// rim and inside wall have their own outward-facing geometry. Near grazing
// incidence let the reflected colour cover more of the transmitted light.
export const glassTint = `
  float incidence = clamp(abs(dot(nonPerturbedNormal, normalize(vViewPosition))), 0., 1.);
  float grazing = pow(1. - incidence, 5.);
  diffuseColor.a = mix(diffuseColor.a,1.,grazing);
`

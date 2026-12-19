import * as THREE from 'three'
import { cutMilion } from './stone-floor.mjs'

// Four narrow panels plus three detail layers occupy one fragment sampler.
// Textures from District/Art/Textures are linear masks, including normal XY.
export async function stoneTexture(charts, reduced, asset) {
  if (!charts || new URLSearchParams(globalThis.location?.search).get('stone') === 'source') return null
  const size = reduced ? 256 : 512
  if (charts.version !== 1) throw Error('Please prepare this district again for the current stone materials.')
  const raw = await (await asset(reduced ? charts.light : charts.high)).arrayBuffer()
  if (raw.byteLength !== 7 * size * size * 4) throw Error('Damaged stone masks. Run Develop.cmd PrepareRPG.')
  const texture = new THREE.DataArrayTexture(new Uint8Array(raw), size, size, 7)
  texture.magFilter = THREE.LinearFilter
  texture.minFilter = THREE.LinearMipmapLinearFilter
  texture.generateMipmaps = true
  texture.wrapS = texture.wrapT = THREE.RepeatWrapping
  texture.anisotropy = 2
  texture.needsUpdate = true
  return texture
}

// Material IDs 16–19 and 22 are unique to the approach to the Milion,
// working bakery and market. Only identified geometry receives 20 or 21.
export const stoneClasses = new Map([
  ['RegiaVia', 16], ['RegiaSilver', 16],
  ['RegiaPatch', 17], ['RegiaPaving', 17],
  ['HearthFlag', 18], ['HearthChalk', 18], ['HearthDark', 18], ['DoorStone', 18],
  ['ShopPlaster', 19], ['Reddle', 19],
  ['Road', 22], ['Causeway', 22]
])

export function stoneWork(maps) {
  if (!maps.stone || !maps.models) return
  const marble = maps.surfaces.findIndex(row => row.name === 'Proconnesian')
  const foot = maps.surfaces.findIndex(row => row.name === 'MarbleCut')
  const courses = maps.surfaces.findIndex(row => row.name === 'Blocks')
  const shafts = new Set(['CivicPale','OldArcade','MarkerWhite','ExchangePale'].map(name => maps.models[name]))
  return (geometry, model) => {
    const marker = model === maps.models.Milion
    if (!marker && !shafts.has(model)) return
    if (marker) cutMilion(geometry, marble)
    const { position, color, aSurface, aLined } = geometry.attributes
    const finishes = marker ? null : new Uint8Array(position.count)
    for (let i = 0; i < position.count; i++) {
      const id = aSurface.getX(i)
      if (finishes && id === marble) finishes[i] = 21
      if (marker && aLined && id === courses) aLined.setX(i, 23)
      if (id !== foot) continue
      const height = position.getY(i) + (marker ? .369 : 0)
      const occlusion = .46 * Math.exp(-Math.max(0, height) * 24)
      color.setXYZ(i, color.getX(i) * (1-occlusion), color.getY(i) * (1-1.1*occlusion), color.getZ(i) * (1-1.21*occlusion))
    }
    if (finishes) geometry.setAttribute('aLined', new THREE.BufferAttribute(finishes, 1))
  }
}

export const stoneShift = `
  // Use the placed shaft's origin rather than the instance slot. Streaming
  // can reorder slots on every turn. Keep wall revetments and inlays intact.
  if (aLined == 21.) {
    vec2 base = instanceMatrix[3].xz;
    vec2 offset = fract(mat2(.3571,.2297,.2579,.4893) * base);
    vUv += offset + vec2(0., dot(position.xz, offset - .5) * .27);
    vCityTint.rgb *= mix(vec3(.83,.78,.69), vec3(.958,.948,.926), offset.x);
  }
`

export const stoneColor = `
  if (surfaceClass == 20) diffuseColor.rgb *= vColor.b * vec3(1.078,.964,.804);
  else {
    #include <color_fragment>
  }
`

export const stonePigment = `
  // Limestone has a dense spotted patina. Road is a scanned run of pavers,
  // whose own joints can read as a second grid across the modelled stones.
  // Retain the source pigment but let the dressed edges describe the cuts.
  if (surfaceClass == 16 || surfaceClass == 22) {
    surfaceColor.rgb = mix(vec3(.269), surfaceColor.rgb, .69);
  } else if (surfaceClass == 17 || surfaceClass == 18) {
    surfaceColor.rgb = mix(vec3(.546,.469,.337), surfaceColor.rgb, .63);
  } else if (surfaceClass == 20) {
    float keep = 1. - smoothstep(.008,.262, max(fwidth(vCityWorld.x), fwidth(vCityWorld.z)));
    surfaceColor.rgb = mix(vec3(.634), surfaceColor.rgb, .32 + .53 * keep);
  }
`

export function stoneSample(rain) {
  return `${rain ? 'vec2 roadDrainage = vec2(1.);' : ''}
  if (surfaceClass >= 16 && surfaceClass <= 23) {
    vec2 floorUV = vCityWorld.xz;
    vec2 plasterUV = vec2(dot(floorUV, vec2(.0684,.0719)),
        dot(floorUV, vec2(.0014,-.0017)) - .1071 * vCityWorld.y);
    float detailRange = 1. - smoothstep(1.5, 11., length(vViewPosition));
    if (surfaceClass == 19 || surfaceClass == 23) {
      // Mottling on the bakery walls and Milion, calibrated in metres in install.py.
      vec3 salt = texture(stoneMasks, vec3(plasterUV, 2.)).rgb;
      diffuseColor.rgb *= .707 + salt.r * .471 + salt.g * vec3(.055,.076,.091);
      rma.b += (salt.b - .5) * .16;
      if (surfaceClass == 23) {
        // Lime wash collects in the recessed mortar and broken faces.
        float lime = (.29 + .71 * salt.g) * (1. - smoothstep(.045, .26, surfaceColor.g));
        diffuseColor.rgb += vec3(.052,.044,.034) * lime;
        slopes *= .78;
      }
    } else {
      bool fineStone = surfaceClass == 20 || surfaceClass == 21;
      float repeatDetail = fineStone ? 5.15 : 4.97;
      vec4 wear = texture(stoneMasks, vec3(vUv * repeatDetail, fineStone ? 1. : 0.));
      vec2 grain = (wear.rg * 2. - 1.) * detailRange;
      if (surfaceClass == 16 || surfaceClass == 22) slopes *= .67;
      float roughDust = wear.b - .51;
      float fleck = (wear.a - .5) * detailRange;
      if (surfaceClass == 16 || surfaceClass == 17) {
        // Invert street.streetFrame (-16.15 degrees). This reproduces the
        // second UV set on wearing.cobble without another mesh attribute.
        vec2 axial = mat2(.96053679, .27815299, -.27815299, .96053679) * (floorUV - vec2(-128.,116.));
        vec2 uv = (axial + vec2(96.2,9.65)) / vec2(85.4,19.3) * vec2(4.,1.);
        float section = clamp(floor(uv.x), 0., 3.);
        vec2 panel = (uv - vec2(section, 0.)) * .9375 + .03125;
        // Differentiate the continuous coordinate so the panel seam cannot
        // select a coarse mip. The neighbouring sixteen texels are padded.
        vec3 track = textureGrad(stoneMasks, vec3(panel, 3.+section),
          dFdx(uv) * .9375, dFdy(uv) * .9375).rgb;
        ${rain ? 'roadDrainage = track.rg;' : ''}
        float scuff = clamp(track.g + roughDust * .407, .0, 1.);
        vec3 silt = track.r * (1. - vec3(.125, .166, .293) * track.b);
        diffuseColor.rgb *= mix(vec3(1.), silt, .68) * (1. + fleck * .28);
        slopes += grain * (.42 * scuff);
        rma.b = .057 + rma.b * mix(1.,scuff,.581);
      } else if (fineStone) {
        vec2 pos = surfaceClass == 20 ? floorUV * .148 : plasterUV;
        vec3 salt = texture(stoneMasks, vec3(pos, 2.)).rgb;
        diffuseColor.rgb *= (.802 + .296 * salt.r + vec3(.068,.035,.016) * salt.g) * (1. + .26 * fleck);
        slopes += grain * 1.45;
        rma.b += .097 + roughDust * .37 + (salt.b-.42) * .154;
        if (surfaceClass == 20) {
          vec2 local = abs(mat2(.9945219,.1045285,-.1045285,.9945219) * (floorUV - vec2(-128.,116.)));
          // Distance to the square piers and the eight smaller column bases.
          vec2 pier = max(abs(local - 4.546) - 1.535, 0.);
          vec2 foot = max(abs(vec2(min(local.x,local.y),max(local.x,local.y)) - vec2(3.468,6.444)) - .535, 0.);
          float shade = exp2(-16. * min(length(pier), length(foot)));
          // Integrate the gap over the pixel footprint. This keeps both
          // margins legible at a grazing angle without a crawling hard line.
          vec2 flags = vec2(local.x < 3.011 ? .753 : 1.505, 1.505);
          vec2 span = max(fwidth(vColor.rg) * flags, .0001);
          // With MSAA, a covered subsample can lie inside a narrow triangle
          // even when the pixel centre is outside it. Mirror the extrapolated
          // distance so the dirt falloff cannot overflow a half-float target.
          vec2 inset = abs(min(vColor.rg, 1. - vColor.rg)) * flags;
          vec3 fines = texture(stoneMasks, vec3(floorUV * .812, 2.)).rgb;
          float chip = smoothstep(.62,.89,wear.a) * smoothstep(.34,.71,fines.b);
          float edge = .0039 + chip * .0078 + (salt.r-.5) * .0028;
          vec2 blur = .0018 + span * 1.06;
          vec2 arc = smoothstep(-blur, blur, edge - inset) - smoothstep(-blur, blur, -edge - inset);
          float cut = max(arc.x, arc.y);
          vec2 line = .019 + span * .7;
          vec2 bed = exp2(-inset / line) * (.019 / line);
          float dust = max(bed.x,bed.y) * (.045 + .185 * fines.r);
          // Scuff the crossing, leave ochre deposits at the covered edges.
          float shelter = smoothstep(.8,3.2,min(local.x,local.y));
          float deposits = (.47 + .53 * shelter) * (.42 + .58 * salt.g) * (1. - fines.r);
          diffuseColor.rgb *= (1. - .68 * shade) * (1. - .57 * cut - dust) * (1. - vec3(.2,.32,.46)*deposits);
          rma.b += shade * .138 + cut * .173 + dust + .18 * deposits - .043 * (1. - shelter);
        }
      } else {
        vec3 salt = texture(stoneMasks, vec3(floorUV * .134, 2.)).rgb;
        diffuseColor.rgb *= (.812 + salt.r * .314 + salt.g * vec3(.055,.061,.069)) * (1. + .262 * fleck);
        slopes += grain * .49;
        rma.b += roughDust * .27 + (salt.b - .5) * .14;
      }
    }
  }
`
}

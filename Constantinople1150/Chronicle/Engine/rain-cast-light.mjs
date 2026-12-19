// Keep the water pattern on the wearer. Position and normal are the
// original metre-scale garment, before skinning. Only the fresh sheen
// depends on the current slope of the moving surface.
const chart = 'varying vec2 vGarment;\n'
const facing = `
  vec3 rainPath = normalize(mat3(viewMatrix)*vec3(-.176*garmentWater.w,1.,.107*garmentWater.w));
  float turned = smoothstep(-.17,.81,dot(nonPerturbedNormal,rainPath));
  float facingRain = garmentWater.y*turned;
`

const fabric = {
  linen:   { loss:.61, gloss:.52, tissue:.495, scale:7.8 },
  wool:    { loss:.53, gloss:.58, tissue:.505, scale:8.2 },
  padded:  { loss:.56, gloss:.55, tissue:.735, scale:16 },
  trim:    { loss:.35, gloss:.37 },
  leather: { loss:.57, gloss:.29, tissue:.48, scale:5.1 }
}

function material(kind) {
  if (kind === 'skin') return `
    float bead = garmentWater.y*mix(.19,1.,sqrt(turned))*access;
    shine = .89*bead;
    // A few irregular beads on the upward planes of the bare face.
    vec2 w = (headChart.xy+vec2(.253,.167))*vec2(92.,69.)+headChart.z*vec2(24.,-11.);
    float pixel = length(fwidth(w));
    float resolved = 1.-smoothstep(.067,.16,pixel);
    float zone = smoothstep(-.057,-.039,headChart.y)*(1.-smoothstep(.049,.076,abs(headChart.x)));
    zone *= smoothstep(-.039,.013,headChart.z);
    vec2 orbit = vec2(abs(headChart.x)-eyeSpacing,headChart.y+.0025);
    zone *= smoothstep(.012,.024,length(orbit*vec2(1.,1.58)));
    if (resolved*zone > 0. && bead > 0.) {
      vec3 s = fract(floor(w).xyx*vec3(.0973,.1031,.1030));
      s += dot(s,s.yzx+33.33);
      vec3 cell = fract((s.xxy+s.yzx)*s.zyx);
      float bias = fract(cell.x*71.+cell.y*9.);
      // Integral periods keep the pinned storm and its next loop continuous.
      float age = fract(garmentCycle*(59.+floor(39.*cell.x)) + cell.y*8.03);
      float filmLife = smoothstep(.01,.28,age)*(1.-smoothstep(.78,.99,age));
      float slip = smoothstep(.62,.97,age);
      vec2 q = fract(w)-vec2(.193,.24)-vec2(.61,.49)*cell.xy;
      q.y += .117*(slip-.25);
      float height = max(q.y,0.);
      q.x = (q.x + (bias-.5)*height*.31)*(1.21+height*4.);
      q.y /= 1.+bias*height*5.;
      float r = .039+.058*cell.z*cell.z;
      float aa = max(.010,.49*pixel);
      float rim = length(q);
      float shade = 1.-smoothstep(r-aa,r+aa,rim);
      float dome = shade*resolved*zone*bead*smoothstep(.27,.59,bias)*filmLife;
      float lift = length(q-vec2(-.12,.54)*r);
      float white = 1.-smoothstep(.31*r-aa,.51*r+aa,lift);
      float dim = smoothstep(-.05*r,.62*r,-q.y);
      diffuseColor.rgb *= 1.-.23*dim*dome;
      shine += dome*(.45+20.*white+.41*dim);
    }
    diffuseColor.rgb *= 1.-.058*bead;
    roughnessFactor *= 1.-.29*bead;
  `
  if (kind === 'hair') return `
    float exposed = smoothstep(-.16,.74,vGarment.y);
    float coat = max(.64*garmentWater.x,facingRain)*access*(.31+.69*exposed);
    diffuseColor.rgb *= 1.-.43*coat;
    roughnessFactor *= 1.-.32*coat;
    shine = .31*coat;
    matting = coat;
  `
  const {loss, gloss, tissue, scale} = fabric[kind]
  // The same cloth chart at a coarser mip carries broad variations in
  // absorption without a second texture. Gold bands and bare leather
  // have no neutral cloth pigment and must use the cut alone.
  const sample = tissue ? `
    #ifdef USE_MAP
      stain = clamp((${tissue}-textureLod(map,vMapUv,4.75).g)*${scale.toFixed(1)},-1.,1.);
    #endif` : ''
  return `
    float stain = 0.;${sample}
    float up = smoothstep(-.19,.75,vGarment.y);
    float shoulder = smoothstep(1.10,1.49,vGarment.x);
    float run = (.27+.43*shoulder+.55*up+.31*stain)*mix(.33,1.,access);
    float wick = saturate(garmentWater.x*run);
    float line = .09+.28*garmentWater.z+.056*stain;
    float hem = garmentWater.z*(1.-smoothstep(line-.086,line+.08,vGarment.x));
    float film = max(facingRain*access,hem*.78);
    float soaked = max(max(wick,hem),film*.61);
    diffuseColor.rgb *= 1.-${loss}*soaked;
    float wet = saturate(.64*soaked+.53*film);
    roughnessFactor = mix(roughnessFactor,min(roughnessFactor,${gloss}),wet);
    normal = normalize(mix(normal,nonPerturbedNormal,film*.21));
    shine = ${kind === 'leather' ? '.9*film' : '.14*film'};
    matting = soaked;
  `
}

export function rainPortrait(shader, {kind,water,lift,cycle}, skylight) {
  const vertex = '#include <begin_vertex>'
  const lighting = '#include <lights_physical_fragment>'
  const output = 'vec3 totalDiffuse ='
  if (!shader.vertexShader.includes(vertex) || !shader.fragmentShader.includes(lighting) ||
      !shader.fragmentShader.includes(output)) {
    throw Error('Check the portrait wet material anchors against Three.')
  }
  if (kind === 'skin') {
    shader.uniforms.garmentCycle = cycle
    shader.fragmentShader = 'uniform float garmentCycle;\n' + shader.fragmentShader
  }
  shader.uniforms.garmentWater = water
  shader.uniforms.garmentLift = lift
  shader.vertexShader = chart + 'uniform float garmentLift;\n' + shader.vertexShader.replace(vertex,
    vertex+'\n vGarment = vec2(position.y+garmentLift,normal.y);')
  shader.fragmentShader = chart + 'uniform vec4 garmentWater;\n' + shader.fragmentShader
    .replace(lighting, `
      float shine = 0.;
      float matting = 0.;
      if (max(max(garmentWater.x,garmentWater.y),garmentWater.z) > 0.) {
        float access = ${skylight ? 'smoothstep(.07,.84,vSkyAccess.w)' : '1.'};
        ${facing}
        ${material(kind)}
      }
      ${lighting}
    `)
    .replace(output, `
  #if NUM_HEMI_LIGHTS > 0
    // Redirect a fraction of the existing response into sky reflection.
    // Use a water-air interface at normal incidence and cap grazing peaks.
    if (shine > 0.) {
      vec3 eye = normalize(vViewPosition);
      vec3 ray = reflect(-eye,normal);
      vec3 sky = hemisphereLights[0].skyColor*RECIPROCAL_PI;
      float skyReach = smoothstep(-.14,.53,dot(ray,hemisphereLights[0].direction));
      float facing = 1. - saturate(dot(eye,normal));
      float reflectance = min(.112,.0204+.9796*pow(facing,5.));
      float glaze = min(.27,shine*reflectance*mix(.18,1.,skyReach));
      reflectedLight.indirectDiffuse *= 1.-glaze;
      reflectedLight.directDiffuse *= 1.-glaze;
      reflectedLight.indirectSpecular = mix(reflectedLight.indirectSpecular,sky,glaze);
    }
  #endif
  ${output}`)
    .replace('float backlit = nap', 'nap *= 1.-.79*matting;\n float backlit = nap')
}

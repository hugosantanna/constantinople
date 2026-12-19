// The roof chart uses district x/y and altitude in metres. Exposure reads
// only the supersampled area, never a filtered sentinel at an eave.
export const rainUniforms = `
uniform highp sampler2D cityRainRoofs;
uniform vec4 cityRainGrid;
uniform vec2 cityRain;

float rainExposure(vec2 uv) {
  float cover = textureLod(cityRainRoofs, uv, 0.).a;
  // A narrow margin of tracked damp reaches just inside the arcade.
  vec2 rim = .57 / cityRainGrid.zw;
  float adjacent = textureLod(cityRainRoofs, uv + vec2(rim.x, 0.), 0.).a +
                   textureLod(cityRainRoofs, uv - vec2(rim.x, 0.), 0.).a +
                   textureLod(cityRainRoofs, uv + vec2(0., rim.y), 0.).a +
                   textureLod(cityRainRoofs, uv - vec2(0., rim.y), 0.).a;
  return 1. - min(.77 * cover + .23 * adjacent * .25, cover);
}

#ifndef CITY_REDUCED
uniform vec4 cityStoa[16];
vec2 columnAt(int i, float side) {
  return side > 0. ? cityStoa[i].zw : cityStoa[i].xy;
}

// An oblique ray can miss every narrow shaft in the height field. Intersect
// the rank of columns in the street frame, then find the nearest cylinder.
vec2 wetColumn(vec3 origin, vec3 ray, float blur) {
  mat2 frame = mat2(.96053679,.27815299,-.27815299,.96053679);
  vec2 start = frame * (origin.xz - vec2(-128.,116.));
  vec2 travel = frame * ray.xz;
  float side = sign(travel.y);
  float t = (6.066 - start.y * side) / max(.012,abs(travel.y));
  if (t <= 0. || t >= 23. || abs(start.y) > 6.1 || cityStoa[0].x < -100.) return vec2(0.);
  float u = start.x + t * travel.x;
  int i = 0;
  for (int stride = 8; stride > 0; stride /= 2) {
    int j = i + stride;
    if (u > .5 * (columnAt(j,side).x + columnAt(j-1,side).x)) i = j;
  }
  vec2 support = columnAt(i,side);
  float z = origin.y + .448 + ray.y * t;
  float cap = support.x < -54. ? 4.103 : 5.473;
  float radius = support.x < -54. ? .291 : .331;
  float width = radius * (.956 + .565 * (1. - smoothstep(.16,.57,min(z,cap-z))));
  vec2 axis = travel / max(.03,length(travel));
  float signedGap = (u - support.x) * abs(axis.y);
  float edge = .055 + t * (.009 + .273 * blur * blur);
  float hit = 1. - smoothstep(width-edge,width+edge,abs(signedGap));
  hit *= 1. - smoothstep(cap-edge,cap+edge,z);
  hit *= (1. - smoothstep(12.,23.,t)) * smoothstep(.03,.18,abs(travel.y));
  float across = clamp(signedGap / width,-1.,1.);
  vec2 radial = across * vec2(axis.y,-axis.x) * side - sqrt(max(0.,1.-across*across)) * axis;
  float facing = max(0.,dot(radial,frame * citySun.xz));
  return vec2(hit, support.y * (.79 + .65 * facing));
}

// Interpolate visibility *after* comparing height. A raw height mix of a
// valid 5 m soffit and the -120 m sentinel crosses an entire arch within
// a fraction of a texel and leaves a moving black line in the reflection.
vec2 wetHit(ivec2 p, float elevation, float spread) {
  vec4 h = texelFetch(cityRainRoofs, p, 0);
  float above = smoothstep(-spread,spread,h.r-elevation);
  float tall = smoothstep(.93,3.56,h.r-h.g) * (1. - smoothstep(4.87,7.26,h.g));
  float below = mix(tall, 1., smoothstep(-spread,spread,elevation-h.g));
  float opacity = h.a * step(-5.,h.g) * above * below;
  return vec2(opacity,opacity*h.b);
}

// March a widening cone over the street survey. A thin canopy has an open
// underside. A continuous rise spanning multiple floors reads as a facade.
// Integrate partial coverage instead of trusting a single threshold hit.
vec3 wetHorizon(vec3 origin, vec3 direction) {
  vec3 hit = vec3(0.);
  vec2 size = vec2(textureSize(cityRainRoofs, 0));
  float reach = .77;
  for (int i = 0; i < 12; ++i) {
    vec3 at = origin + direction * reach;
    vec2 uv = (at.xz - cityRainGrid.xy) / cityRainGrid.zw;
    vec2 cell = clamp(uv * size - .5, vec2(0.), size - 2.);
    vec2 f = fract(cell);
    ivec2 p = ivec2(cell);
    float spread = .22 + reach * .16;
    vec2 cover = mix(
      mix(wetHit(p,at.y,spread), wetHit(p+ivec2(1,0),at.y,spread), f.x),
      mix(wetHit(p+ivec2(0,1),at.y,spread), wetHit(p+1,at.y,spread), f.x), f.y);
    hit += vec3(cover, cover.x * reach) * (1. - hit.x) * .724;
    reach = 1.244 * reach + .47;
  }
  return hit;
}
#endif
`

export const rainWater = `
  float glaze = 0.;
  float pool = 0.;
  vec2 disturbance = vec2(0.);
  int substrate = surfaceClass == 20 ? 2 : cityMask >> 3;
  if (cityRain.y > 0. && substrate > 0 && vCityWorld.y < .78) {
    vec2 positionUV = (vCityWorld.xz - cityRainGrid.xy) / cityRainGrid.zw;
    vec3 upNormal = transformNormalByInverseViewMatrix(normalize(vNormal), viewMatrix);
    float upper = smoothstep(.55, .975, upNormal.y);
    float range = length(vViewPosition);
    float exposure = rainExposure(positionUV);
    float height = 1. - smoothstep(-.07,.78,vCityWorld.y);
    float water = cityRain.y * exposure * height;
    vec3 speck = texture(stoneMasks, vec3(vCityWorld.xz * .318, 2.)).rgb;
    vec4 grit = texture(stoneMasks, vec3(vCityWorld.xz * 1.127, 0.));
    float dark = dot(surfaceColor.rgb, vec3(.2126,.7152,.0722));
    float low = 1. - smoothstep(.035,.43,dark);
    float basin = .18 * low + .21 * speck.r + .285 * speck.b;
    if (substrate == 1) {
      // The Mese falls 37 mm from crown to gutter. Compare a point to
      // the local grade, so an actual hollow can collect a shallow film.
      float side = abs(dot(vCityWorld.xz - vec2(-128.,116.), vec2(.27815299,.96053679)));
      float grade = side > 5.4 ? -.447 : -.486 - .037 * side * side / 24.01;
      float dish = smoothstep(.001,.016, grade-vCityWorld.y);
      basin = .305 * dish + .209 * speck.b + .121 * speck.r
        + .49 * (1. - roadDrainage.g) + .12 * (1. - roadDrainage.r);
    } else if (substrate == 3) basin = .692 + .35 * basin;
    else if (substrate == 4) basin *= .52;
    else if (substrate == 5) basin *= .68;
    basin = clamp(basin + .18 * (grit.a-.5), 0., 1.);
    float soak = smoothstep(.0,.34,water) * smoothstep(.29,.893,water+.73*basin);
    float film = smoothstep(.48,1.135,.62*water+.86*basin);
    float level = upper * soak;
    glaze = film * level;
    pool = smoothstep(.84,1.12,.60*water+.83*basin) * level;
    if (substrate == 4 || substrate == 5) glaze *= .36;
    float damp = soak * mix(.36,1.,upper);
    // The dry Mese already includes some scuffed, silted low spots from
    // wearing.py. Only add the remaining attenuation of the mineral here.
    float porous = substrate == 1 ? mix(.144,.448,roadDrainage.r) :
                   substrate == 4 ? .571 : substrate == 3 ? .27 : .398;
    diffuseColor.rgb *= 1. - damp * porous * vec3(.958,.987,1.014);
    float blur = .31 + .097 * (grit.b-.5) + .052 * cityRain.x;
    roughnessFactor = mix(roughnessFactor, min(roughnessFactor, blur), glaze);
    roughnessFactor = mix(roughnessFactor, .151 + .042 * cityRain.x, pool);
    float detail = 1. - smoothstep(5.,20.,range);
    vec2 fold = texture(stoneMasks, vec3(vCityWorld.xz * .187, 0.)).rg - .5;
    disturbance = (grit.rg - .5) * (.057 - .048 * pool) * detail + fold * (.17 - pool * .123);
    if (cityRain.x > 0.) {
      vec2 wind = vec2(.046,-.059) * cityClock.x;
      vec2 drops = texture(stoneMasks, vec3(vCityWorld.xz * 1.77 + wind, 0.)).rg;
      disturbance += (drops - .5) * .135 * cityRain.x * pool * detail;
    }
  }
`

// As the hollows fill, the water departs from the cut of each stone.
// The normal used for direct specular and broad reflections must agree.
export const rainLevel = `
  if (glaze > 0.) {
    vec3 sheet = normalize(vec3(disturbance.x, 1., disturbance.y));
    vec3 liquid = transformDirection(sheet, viewMatrix);
    normal = normalize(mix(normal, liquid, min(.988, .74 * glaze + .36 * pool)));
  }
`

// A water film moderates the stone's dielectric response. Retain the
// existing direct lights, microfacet model and surface roughness filtering.
export const rainInterface = `
  if (glaze > 0.) {
    material.specularColor = mix(material.specularColor, vec3(.0204), glaze);
    material.specularColorBlended = material.specularColor;
  }
`

export const rainReflection = `
  #if defined(USE_ENVMAP) && defined(RE_IndirectSpecular)
  if (glaze > .005 && length(vViewPosition) < 32.) {
    vec3 toward = normalize(vCityWorld - cameraPosition);
    vec3 wetNormal = transformNormalByInverseViewMatrix(normal, viewMatrix);
    vec3 ray = reflect(toward, wetNormal);
    float reach = 1. - smoothstep(11.,32.,length(vViewPosition));
    vec3 sky = radiance * .98;
    #ifdef USE_FOG
      sky += fogColor * envMapIntensity * (2.22 + 1.28 * pool);
    #endif
    #ifdef CITY_REDUCED
    // A single tap in the existing skylight probe approximates the lobe
    // under the near portico. Light skips the multi-step reflection ray.
    vec2 sampleUV = (vCityWorld.xz + ray.xz * 7. - cityGrid.xy) / cityGrid.zw;
    vec2 openings = textureLod(citySky, sampleUV, 0.).gb;
    float vault = mix(openings.x, openings.y, smoothstep(2.4,5.8,7.*ray.y));
    radiance = mix(radiance, sky * (.19 + .668 * vault), reach * glaze);
    #else
    vec3 screen = wetHorizon(vCityWorld, ray);
    float density = 1. / max(.001, screen.x);
    float pale = screen.y * density;
    vec3 at = vCityWorld + ray * screen.z * density;
    float tierRain = 3. * log2((max(-1., at.y) + 2.5) / 1.5);
    vec3 sampleVolume = vec3((at.xz-cityGrid.xy)/cityGrid.zw, (tierRain+.5)/18.);
    vec4 lamps = textureLod(cityVolume, sampleVolume, 0.) * cityCircuits;
    vec3 aperture = vec3(1.,.397,.139) * (lamps.r + lamps.g + lamps.a) + vec3(1.,.91,.79) * lamps.b;
    vec3 front = sky * (.086 + .48 * pale) * vec3(1.,.853,.719) + .141 * aperture;
    vec3 vista = mix(sky, front, screen.x);
    if (substrate == 1 || substrate == 3) {
      vec2 shaft = wetColumn(vCityWorld, ray, roughnessFactor);
      vec3 reflectedShaft = sky * (.061 + .52 * shaft.y) * vec3(1.,.931,.847);
      vista = mix(vista, reflectedShaft, shaft.x);
    }
    radiance = mix(radiance, vista, reach * glaze);
    #endif
  }
  #endif
`

// The focal plane, aperture and signed circle of confusion are common to
// both lens models. Keep the maximum footprint inside an adjacent tile.
export const lensTile = 12
export const lensLimit = height => Math.min(lensTile - 1, height / 85)

export function lensRadius(projectionY, height, focus, aperture) {
  // Vertical 24 mm gate. At ƒ/2 the aperture slider reads four.
  const f = .012 * projectionY
  return (f * f * height * aperture) / (.384 * Math.max(.002, focus - f))
}

export function chooseLens(fallback, params = new URLSearchParams(globalThis.location?.search)) {
  switch (params.get('lens')) {
    case 'layered': return 1
    case 'classic': return 0
    default: return fallback
  }
}

// A sharp pixel can still receive a blurred foreground sleeve. Reduce the
// largest negative circle to a single byte per tile, including partial tiles.
export const lensRegions = `
uniform highp sampler2D film;
uniform float limit;
void main() {
  ivec2 high = textureSize(film,0) - ivec2(1);
  ivec2 corner = ivec2(gl_FragCoord.xy) * ${lensTile};
  float reach = 0.;
  for (int y = 0; y < ${lensTile}; y++) for (int x = 0; x < ${lensTile}; x++) {
    float r = texelFetch(film, min(corner + ivec2(x,y), high), 0).a;
    reach = max(reach, -r);
  }
  gl_FragColor = vec4(reach / limit, 0., 0., 1.);
}`

export const layeredGather = `
uniform sampler2D film, tiles;

float nearReach() {
  ivec2 high = textureSize(tiles,0) - ivec2(1);
  ivec2 tile = ivec2(gl_FragCoord.xy) / ${lensTile};
  float reach = 0.;
  for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) {
    ivec2 cell = clamp(tile + ivec2(i,j), ivec2(0), high);
    reach = max(reach, texelFetch(tiles, cell, 0).r);
  }
  return reach * limit;
}

// Below a couple of pixels the variance in one direction of a uniform
// disc is r²/4. Match that with a three-tap kernel on each axis. Keep
// the sharp centre in the rear layer when a fingertip crosses it.
float smallWeight(vec2 delta, float r) {
  float d = min(.64, .24 * r * r);
  vec2 w = mix(vec2(1. - d), vec2(.5 * d), abs(delta));
  return w.x * w.y;
}

vec3 narrowLens(vec4 centre) {
  vec4 front = vec4(0.), back = vec4(0.);
  float fill = 1. - smoothstep(-1.2, -.38, centre.a);
  for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) {
    vec2 delta = vec2(float(i), float(j));
    vec4 t = textureLod(film, at + pixel * delta, 0.);
    float mask = 1. - smoothstep(-.91, -.39, t.a);
    float nearWeight = smallWeight(delta, min(t.a, 0.));
    float farWeight = smallWeight(delta, min(centre.a, max(t.a, 0.)));
    front += vec4(t.rgb, 1.) * (mask * nearWeight);
    back += vec4(t.rgb, 1.) * (1. - mask) * mix(farWeight, .11, fill);
  }
  vec3 nearColour = front.a > .0001 ? front.rgb / front.a : centre.rgb;
  vec3 farColour = back.a > .0001 ? back.rgb / back.a : nearColour;
  return mix(farColour, nearColour, min(1., front.a));
}

vec3 gatherLens() {
  vec4 centre = textureLod(film, at, 0.);
  float radius = max(nearReach(), abs(centre.a));
  if (radius < .19) return centre.rgb;
  if (radius < 1.52) return narrowLens(centre);

  float fill = 1. - smoothstep(-1., -.28, centre.a);
  float change = smoothstep(.35, 1.15, abs(centre.a));
  vec4 front = vec4(0.), back = vec4(0.);
  vec2 ray = vec2(.83205, .55470);
  const int taps = 48;
  for (int i = 0; i < taps; i++) {
    float dist = radius * sqrt((float(i) + .5) / float(taps));
    vec4 t = textureLod(film, at + pixel * ray * dist, 0.);
    float nearPart = 1. - smoothstep(-.97, -.23, t.a);
    // A smaller disc has a higher sample density. Limit the correction
    // for mixed-depth texels along a bright edge.
    float density = min(1.28, radius * radius / max(.45, t.a * t.a));
    float foreground = nearPart * smoothstep(-.53, .53, -t.a - dist + .44) * density;
    front += vec4(t.rgb, 1.) * foreground;
    // A front-facing pixel needs an estimate of the colour behind it.
    // Only borrow visible samples on the other side of the focal plane.
    float allow = smoothstep(-.42, .58, min(centre.a, t.a) - dist + .19);
    back += vec4(t.rgb, 1.) * (1. - nearPart) * mix(allow, 1., fill);
    ray = mat2(-.737369, .67549, -.67549, -.737369) * ray;
  }
  vec3 nearColour = front.a > .01 ? front.rgb / front.a : centre.rgb;
  vec3 farColour = back.a > .2 ? back.rgb / back.a : mix(centre.rgb, nearColour, fill);
  return mix(mix(centre.rgb, farColour, change), nearColour, clamp(front.a / float(taps), 0., 1.));
}`

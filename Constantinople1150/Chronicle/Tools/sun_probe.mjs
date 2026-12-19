import * as THREE from 'three'
import { districtShadows } from '../Engine/illumination-shadows.mjs'
import { contactShadows, sunSpread } from '../Engine/sun-contact.mjs'

// Projector calibration for a private inspection page. Read linear shadow
// visibility, measured gap and sample radius into RGB after tone mapping.
// The probes use exactly the cascade selection and sampling in the game.
function measuringSurface(binding) {
  const source = binding ? contactShadows() : districtShadows
  const probe = source
    .replace('return mix(1., light, strength);',
      'reading.gb = vec2(gap / 32., radius / 12.); return mix(1., light, strength);')
    .replace(/return shadow;(\s*}\s*#endif\s*#if NUM_POINT_LIGHT_SHADOWS > 0)/,
      'reading.r = shadow; return shadow;$1')
  if (!probe.includes('reading.r') || (binding && !probe.includes('reading.gb'))) {
    throw Error('Check the sun probe against the current shadow shader.')
  }
  const mat = new THREE.MeshStandardMaterial()
  mat.onBeforeCompile = shader => {
    if (binding) shader.uniforms.cityCasterMap = binding
    shader.fragmentShader = 'vec3 reading = vec3(1.,0.,0.);\n' + shader.fragmentShader
      .replace('#include <shadowmap_pars_fragment>', probe)
      .replace('#include <dithering_fragment>', 'gl_FragColor = vec4(reading,1.);')
  }
  mat.customProgramCacheKey = () => 'measure-sun-'+Boolean(binding)
  return mat
}

function readEdge(bytes, width, height, pitch, contact) {
  const line = new Float64Array(width)
  let measured = 0, radius = 0
  const scale = 2 / (height*255)
  for (let y=height/4; y<3*height/4; y++) {
    for (let x=0; x<width; x++) line[x] += bytes[(x+width*y)*4] * scale
    const i = (width/2 + 65 + width*y)*4
    measured += bytes[i+1] * scale * 32
    radius += bytes[i+2] * scale * 12
  }
  function crossing(level) {
    // Samples lie at pixel centres. If the gap is below the receiver
    // allowance a nearly touching caster may never reach 90% shadow.
    const i = line.findIndex((v,k) => k > width*.28 && v < level)
    if (i<0 || line[i-1] <= line[i]) return null
    const x = i+.5-(level-line[i])/(line[i-1]-line[i])
    return (x - width/2) * pitch
  }
  const left = crossing(.9), right = crossing(.1)
  return {
    exposed: line[width/2-140], blocked: line[width/2+65],
    centerM: crossing(.5), widthM: left === null || right === null ? null : right-left,
    estimateM: contact ? measured : null, radiusTexels: contact ? radius : null
  }
}

const distances = [.04,.12,.5,1,2,3,4,6,9,12,16,24]
export function panel(grid = false) {
  const { renderer, lighting, camera:eye } = window.inspection
  const sun = lighting.sun
  if (!sun.isSunLight) return null
  const { shadow } = sun, saved = {
    parent:sun.parent, direction:sun.position.clone(), target:renderer.getRenderTarget(), radius:shadow.radius
  }
  const binding = lighting.uniforms.sunCaster
  const scene = new THREE.Scene(), camera = eye.clone()
  camera.position.set(0,1.36,0)
  camera.up.set(0,0,-1)
  camera.lookAt(0,0,0)
  camera.updateProjectionMatrix()
  const width = 1024, height = 256
  const pitch = 2*camera.position.y*Math.tan(camera.fov*Math.PI/360)*camera.aspect/width
  const target = new THREE.WebGLRenderTarget(width,height)
  const raw = new Uint8Array(width*height*4)
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(18,18), measuringSurface(binding))
  floor.rotation.x = -Math.PI/2
  floor.receiveShadow = floor.castShadow = true
  const blade = new THREE.Mesh(new THREE.PlaneGeometry(2.2,6), new THREE.MeshBasicMaterial({
    side:THREE.DoubleSide, shadowSide:THREE.DoubleSide, colorWrite:false, depthWrite:false
  }))
  blade.rotation.x = -Math.PI/2
  blade.castShadow = true
  const cutout = new THREE.MeshDepthMaterial({depthPacking:THREE.RGBADepthPacking, side:THREE.DoubleSide})
  const cases = []
  function sweep(turn, slope, packed) {
    sun.position.set(Math.cos(turn), slope, Math.sin(turn)).normalize()
    blade.customDepthMaterial = packed ? cutout : undefined
    const row = {turn, slope, packed, samples:[]}
    for (const distanceM of distances) {
      // Translating the caster parallel to the beam holds the expected
      // shadow edge at world x = 0 for every distance and direction.
      blade.position.copy(sun.position).multiplyScalar(distanceM)
      blade.position.x += 1.1
      renderer.render(scene,camera)
      renderer.readRenderTargetPixels(target,0,0,width,height,raw)
      const m = shadow.getMatrix(0).elements
      row.density = shadow.mapSize.y * Math.hypot(m[1],m[5],m[9])
      row.samples.push({distanceM, ...readEdge(raw,width,height,pitch,Boolean(binding))})
    }
    cases.push(row)
  }
  // Reuse this page's sun and its map. A second Study atlas alone could
  // take another quarter of a GiB while testing a memory-limited GPU.
  try {
    scene.add(sun, floor, blade)
    shadow.radius = sunSpread
    renderer.setRenderTarget(target)
    sweep(.37,.72,false)
    sweep(.37,.72,true)
    if (grid) for (const slope of [.29,.72,1.68]) for (const turn of [.03,.74,1.55]) sweep(turn,slope,false)
    return {pitch, contact:Boolean(binding), cases}
  } finally {
    saved.parent.add(sun)
    sun.position.copy(saved.direction)
    shadow.radius = saved.radius
    renderer.setRenderTarget(saved.target)
    target.dispose()
    for (const mesh of [floor,blade]) {
      mesh.geometry.dispose()
      mesh.material.dispose()
    }
    cutout.dispose()
  }
}

export function resources(renderer) {
  const gl = renderer.getContext()
  const ext = gl.getExtension('WEBGL_debug_renderer_info')
  const kinds = [gl.SAMPLER_2D,gl.SAMPLER_2D_ARRAY,gl.SAMPLER_3D,gl.SAMPLER_2D_SHADOW,gl.SAMPLER_CUBE]
  const programs = renderer.info.programs.map(({program}) => {
    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(program))
    const names = []
    const count = gl.getProgramParameter(program,gl.ACTIVE_UNIFORMS)
    for (let i=0; i<count; i++) {
      const u = gl.getActiveUniform(program,i)
      if (kinds.includes(u.type)) names.push(u.name)
    }
    return names
  })
  return {
    gpu: gl.getParameter(ext?.UNMASKED_RENDERER_WEBGL || gl.RENDERER),
    size: [gl.drawingBufferWidth,gl.drawingBufferHeight],
    fragmentLimit: gl.getParameter(gl.MAX_TEXTURE_IMAGE_UNITS),
    combinedLimit: gl.getParameter(gl.MAX_COMBINED_TEXTURE_IMAGE_UNITS),
    programs: programs.filter(names => names.includes('sunShadowMap[0]'))
  }
}

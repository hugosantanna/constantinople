import { test } from 'node:test'
import assert from 'node:assert/strict'
import * as THREE from 'three'
import { Finish, filterDefaults } from '../Engine/finish.mjs'
import { chooseLens, lensLimit, lensRadius, lensTile } from '../Engine/lens.mjs'
import { gradeFor, parseGrade, schema } from '../Interface/filter-state.mjs'

test('the film gate sets the projected disc in pixels and limits reach to adjacent tiles', () => {
  const camera = new THREE.PerspectiveCamera(27,16/9,.05,200)
  const projection = camera.projectionMatrix.elements[5]
  const focal = .012*projection, focus = 1.2
  const pupilRadius = focal/4
  const imageDistance = focus*focal/(focus-focal)
  const infinity = 720/.024 * pupilRadius * (imageDistance/focal-1)
  assert.ok(Math.abs(infinity-lensRadius(projection,720,focus,4)) < 1e-9)
  assert.equal(lensRadius(projection,720,focus,0),0)
  assert.equal(lensRadius(projection,1440,focus,2),lensRadius(projection,720,focus,4))
  assert.equal(lensLimit(850),10)
  assert.ok(lensLimit(4000)<lensTile)
})

test('new studies validate the lens choice and older files retain their original defocus', () => {
  const study = gradeFor('portrait','day')
  assert.equal(study.schema,schema)
  const read = query => chooseLens(0,new URLSearchParams(query))
  assert.equal(read('lens=layered'),1)
  assert.equal(read('lens=unknown'),0)
  assert.equal(chooseLens(1,new URLSearchParams('lens=classic')),0)
  study.filters.layered=1
  assert.deepEqual(parseGrade(JSON.stringify(study)),study)
  for (const invalid of [null,.5,'1',2,{},NaN]) {
    assert.throws(()=>parseGrade({...study,filters:{...study.filters,layered:invalid}}))
  }
  delete study.filters.layered
  assert.throws(()=>parseGrade(study))
  for (const version of ['chronicle.light.v2','chronicle.light.v1']) {
    study.schema=version
    if (version.endsWith('1')) delete study.weather
    const converted=parseGrade(study)
    assert.equal(converted.filters.layered,0)
    assert.equal(converted.filters.aperture,3.4)
    assert.equal(converted.schema,schema)
    assert.ok(!Object.hasOwn(study.filters,'layered'))
    const broken=structuredClone(study)
    delete broken.filters.contact
    assert.throws(()=>parseGrade(broken))
  }
})

function device(hdr=true) {
  return {
    commands:[], width:817, height:463,
    extensions:{has:name=>name==='EXT_color_buffer_float' && hdr},
    capabilities:{maxSamples:4}, toneMappingExposure:1,
    getDrawingBufferSize(size) { return size.set(this.width,this.height) },
    setRenderTarget(target) { this.target=target },
    render(scene) { this.commands.push([this.target,scene.children[0]?.material]) }
  }
}

test('a closed aperture, Classic, direct rendering and contact diagnostics skip the lens targets', () => {
  const camera=new THREE.PerspectiveCamera(), scene=new THREE.Scene()
  for (const [hdr,enabled] of [[true,false],[false,true]]) {
    const renderer=device(hdr), finish=new Finish(renderer,enabled)
    finish.tune({aperture:4, layered:1})
    finish.render(scene,camera)
    assert.equal(renderer.commands.length,1)
    assert.equal(finish.layers,undefined)
  }
  const renderer=device(), f=new Finish(renderer)
  assert.deepEqual(f.settings,filterDefaults)
  f.tune({layered:1,aperture:0,bloom:0,contact:0})
  f.render(scene,camera)
  assert.equal(renderer.commands.length,2)
  assert.equal(f.layers,undefined)
  f.tune({layered:0,aperture:3.1})
  f.render(scene,camera)
  assert.equal(f.layers,undefined)
  f.tune({layered:1})
  f.tune({layered:.5})
  assert.equal(f.settings.layered,1)
  for (const diagnostic of ['contact','bloom']) {
    f.preview(diagnostic)
    f.render(scene,camera)
    assert.equal(f.layers,undefined)
  }
  f.release()
})

test('the aperture sweep reads resolved colour, preserves the depth picker and releases every target', () => {
  const camera=new THREE.PerspectiveCamera(), scene=new THREE.Scene()
  const renderer=device(), f=new Finish(renderer)
  f.tune({layered:1,aperture:3.4,focus:1.45,bloom:0,contact:1})
  f.render(scene,camera)
  const {film,tiles,prepare,regions,composite}=f.layers
  assert.equal(renderer.commands.length,5)
  const expected=[[f.hdr,undefined],[f.shade,f.horizon],[film,prepare],[tiles,regions],[null,composite]]
  renderer.commands.forEach(([target,material],i)=>{
    assert.equal(target,expected[i][0])
    assert.equal(material,expected[i][1])
  })
  assert.equal(prepare.uniforms.shade.value,f.shade.texture)
  assert.equal(regions.uniforms.film.value,film.texture)
  assert.equal(composite.uniforms.tiles.value,tiles.texture)
  assert.equal(composite.uniforms.focus,f.grade.uniforms.focus)
  assert.equal(f.distancePass.uniforms.depth.value,f.hdr.depthTexture)
  assert.equal(film.texture.type,THREE.HalfFloatType)
  assert.equal(tiles.texture.format,THREE.RedFormat)
  assert.equal(composite.defines.LAYERED_LENS,1)
  assert.equal(prepare.toneMapped,false)
  assert.equal(composite.toneMapped,true)
  renderer.width=1591
  renderer.height=833
  f.preview('focus')
  f.render(scene,camera)
  assert.equal(f.layers.film,film)
  assert.equal(film.width,1591)
  assert.equal(tiles.width,Math.ceil(1591/lensTile))
  assert.equal(tiles.height,Math.ceil(833/lensTile))
  f.preview('final')
  f.tune({aperture:0})
  f.render(scene,camera)
  assert.equal(renderer.commands.at(-1)[1],f.grade)
  const disposed=new Set()
  for (const item of Object.values(f.layers)) item.addEventListener('dispose',()=>disposed.add(item))
  f.release()
  assert.equal(disposed.size,5)
})

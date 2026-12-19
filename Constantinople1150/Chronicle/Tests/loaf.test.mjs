import { test } from 'node:test'
import assert from 'node:assert/strict'
import * as THREE from 'three'
import { BasketProp } from '../Engine/basket-prop.mjs'

function fixture(crustUV) {
  const root = new THREE.Group()
  const geometry = new THREE.SphereGeometry(.15,12,8)
  const mesh = new THREE.Mesh(geometry,new THREE.MeshStandardMaterial())
  mesh.name = 'loaf_HotCrust'
  root.add(mesh)
  return {
    library:{loaded:new Map([['loaf',{descriptor:{crustUV}}]]),copy:()=>root.clone()},
    mesh,geometry
  }
}

test('only a mapped display loaf can use the same geometry on its side', () => {
  for (const mode of [undefined,0,'1',1]) {
    const {library,mesh,geometry} = fixture(mode)
    const uv = geometry.attributes.uv.array.slice()
    let sharedDisposals = 0, localDisposals = 0
    geometry.addEventListener('dispose',()=>sharedDisposals++)
    const full = {loaves:3, seam:2, tucked:false, marked:false}
    const basket = new BasketProp(library).set(full)
    assert.equal(basket.bread.length,3)
    const crusts = basket.bread.map(seat=>seat.getObjectByName('loaf_HotCrust').geometry)
    assert.ok(crusts.every(g=>g===crusts[0]))
    assert.equal(crusts[0]===geometry,mode===1)
    if (mode!==1) {
      assert.notDeepEqual(crusts[0].attributes.uv.array,uv)
      assert.ok(crusts[0].attributes.tangent.array.every(Number.isFinite))
      crusts[0].addEventListener('dispose',()=>localDisposals++)
    }
    assert.deepEqual(basket.bread.map(s=>s.position.z),[-.079,0,.079])
    assert.deepEqual(basket.bread.map(s=>s.children[0].scale.x),[.61,.67,.61])
    basket.release()
    assert.equal(sharedDisposals,0)
    assert.equal(localDisposals,mode===1 ? 0 : 1)
    assert.deepEqual(geometry.attributes.uv.array,uv)
    geometry.dispose()
    mesh.material.dispose()
  }
})

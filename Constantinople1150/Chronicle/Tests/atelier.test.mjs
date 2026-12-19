import { test } from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import * as THREE from 'three'
import { availableProps } from '../Engine/atelier.mjs'
import { checkRecipe, Dyes, Recipes } from '../Engine/dyes.mjs'

const source = JSON.parse(readFileSync(new URL('../Characters/cast.json', import.meta.url)))

test('older recipes keep edits while the workshop adds the three market actors',()=>{
  const actors=JSON.parse(readFileSync(new URL('../Characters/exchange.json',import.meta.url)))
  const full={...source,...actors}
  assert.deepEqual(checkRecipe(full,full),full)
  for(const old of [source,Object.fromEntries(Object.entries(source).filter(([id])=>!['zoe','stranger'].includes(id)))]){
    const trial=structuredClone(old)
    trial.anna.trim='#123456'
    const expanded=checkRecipe(trial,full)
    assert.equal(expanded.anna.trim,'#123456')
    assert.deepEqual(expanded.maria,actors.maria)
    assert.notEqual(expanded.maria,actors.maria)
  }
  assert.throws(()=>checkRecipe({...source,maria:actors.maria},full))
  assert.deepEqual(availableProps({clips:{ready:{},shove:{}}},'ready',{staff:{kind:'weapon'}}),[])
})

test('a complete first-edition wardrobe borrows only the new witnesses', () => {
  const trial = structuredClone(source)
  delete trial.zoe
  delete trial.stranger
  trial.irene.hair = '#181211'
  const expanded = checkRecipe(trial, source)
  assert.equal(expanded.irene.hair, '#181211')
  assert.deepEqual(expanded.zoe, source.zoe)
  assert.notEqual(expanded.stranger, source.stranger)
  assert.throws(() => checkRecipe({ ...trial, zoe: source.zoe }, source))
  delete trial.anna
  assert.throws(() => checkRecipe(trial, source))
})

test('cast recipes are reversible and never replace the base through shared references', () => {
  const book = new Recipes(source)
  const first = source.anna.dye
  book.data.anna.dye = '#117799'
  assert.equal(book.record(), true)
  assert.equal(book.record(), false)
  assert.equal(source.anna.dye, first)
  assert.equal(book.seek(-1), true)
  assert.equal(book.data.anna.dye, first)
  assert.equal(book.seek(1), true)
  assert.equal(book.data.anna.dye, '#117799')
  const trial = checkRecipe(book.data, source)
  trial.anna.dye = 'invalid'
  assert.throws(() => book.load(trial))
  assert.equal(book.data.anna.dye, '#117799')
  book.seek(-1)
  book.data.anna.dye = '#493773'
  book.record()
  assert.equal(book.seek(1), false)
})

test('reject invalid roles, shape targets and out-of-range generator values', () => {
  assert.deepEqual(checkRecipe(source, source), source)
  for (const patch of [{ mass: 12 }, { gesture: '1' }, { portrait: 1.2 }, { form: [1,1,1] },
    { age: 16 }, { height: NaN }, { features: { 'unknown-target': 0 } }, { extra: 'unexpected' }]) {
    const trial = structuredClone(source)
    Object.assign(trial.anna, patch)
    assert.throws(() => checkRecipe(trial, source))
  }
  assert.throws(() => checkRecipe({ ...source, added: {} }, source))
})

test('dye preview edits an isolated copy and leaves the original vertex bytes intact', () => {
  const raw = new THREE.Color(source.anna.dye)
  const geometry = new THREE.BufferGeometry()
  const data = new Uint8Array([...raw.toArray().map(n => Math.round(255*n)), 255, 245, 245, 241, 255])
  geometry.setAttribute('color', new THREE.BufferAttribute(data, 4, true))
  const original = data.slice()
  const mesh = new THREE.Mesh(geometry, new THREE.MeshStandardMaterial({ name: 'Homespun' }))
  const preview = new Dyes(mesh, source.anna)
  preview.apply({ ...source.anna, dye: '#113c49' })
  assert.equal(preview.totals.dye, 1)
  assert.notEqual(mesh.geometry.attributes.color.getX(0), geometry.attributes.color.getX(0))
  assert.deepEqual(data, original)
  preview.apply(source.anna)
  assert.deepEqual(mesh.geometry.attributes.color.array, original)
  preview.release()
  assert.equal(mesh.geometry, geometry)
})

test('motion picker limits evidence and combat takes to compatible objects', () => {
  const actor = { clips: { show_loaf: { props: ['loaf', 'not_built'] }, guard: {}, staff_guard: {} } }
  const assets = { loaf: {}, staff: { kind: 'weapon' }, sword: { kind: 'weapon' } }
  assert.deepEqual(availableProps(actor, 'show_loaf', assets), ['loaf'])
  assert.deepEqual(availableProps(actor, 'guard', assets), ['staff','sword'])
  assert.deepEqual(availableProps(actor, 'staff_guard', assets), ['staff'])
  assert.deepEqual(availableProps(actor, 'idle', assets), [])
})

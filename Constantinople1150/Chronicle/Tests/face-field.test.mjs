import { test } from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { applyField,facePart,field,makeField,neutral,scaleValues,validateRecipe } from '../Characters/face-field.mjs'
import { tangents } from '../Characters/face-export.mjs'
import { Draft } from '../Characters/face-session.mjs'

const stock=JSON.parse(readFileSync(new URL('../Characters/faces.json',import.meta.url)))
const spec=stock.controls
const zero=neutral()
const anchors={tip:-32,wing:-39,lip:-66,spacing:31}

test('only the named skin, hair and mouth partitions can move',()=>{
  assert.ok(facePart({view:'head',finish:'Portrait12'}))
  assert.ok(facePart({view:'head',finish:'Mouth'}))
  assert.ok(facePart({view:'head',finish:'Lock'}))
  assert.equal(facePart({view:'head',finish:'Iris'}),false)
  assert.equal(facePart({view:'arms',finish:'Portrait1'}),false)
  const values=scaleValues(spec,Object.fromEntries(spec.map(k=>[k.id,1])))
  for(const p of [[0,100,45],[32,0,3],[-35,-10.2,0],[0,-140,29],[90,-22,5]]) {
    assert.deepEqual(field(p,anchors,values),[0,0,0])
  }
  assert.ok(field([0,-32,34],anchors,values)[2]>0)
})

test('moving and unsetting a fitted head preserves the authored normal and bind coordinates',()=>{
  const profile={version:1,field:2,anchors,mm:.001,origin:[0,1.55,.1],values:zero}
  const position=Float32Array.of(.002,1.52,.136, .035,1.52,.113, -.009,1.484,.121, 0,1.7,0)
  const normals=Float32Array.of(0,0,1, 0,.6,.8, -.8,.6,0, 0,1,0)
  const data=makeField(position,normals,profile,spec)
  assert.equal(data.ids.length,3)
  for(const values of Object.values(stock.faces)) {
    const p=position.slice(),n=normals.slice()
    const fit=applyField(data,p,n,scaleValues(spec,values))
    assert.ok(fit.travel>0 && fit.determinant>=.34)
    const reverse=makeField(p,n,{...profile,values},spec)
    applyField(reverse,p,n,scaleValues(spec,zero))
    assert.ok(n.every((v,i)=>Math.abs(v-normals[i])<.0001))
    assert.ok(p.every((v,i)=>Math.abs(v-position[i])<.000001))
  }
})

test('a degenerate UV chart still exports a finite, perpendicular tangent',()=>{
  const position=[0,0,0,1,0,0,0,1,0],normals=[0,0,1,0,0,1,0,0,1]
  for(const uv of [[0,0,1,0,0,1],[0,0,0,1,1,0],Array(6).fill(0)]) {
    const t=tangents(position,normals,uv,[0,1,2],new Float32Array(12))
    for(let i=0;i<12;i+=4) {
      assert.equal(Math.hypot(t[i],t[i+1]),1)
      assert.ok(t[i+2]===0)
      assert.equal(Math.abs(t[i+3]),1)
    }
  }
})

test('editing one recipe preserves the rest and malformed input leaves the current draft intact',()=>{
  const draft=new Draft(stock)
  const first=draft.recipe
  assert.ok(draft.record({anna:zero}))
  assert.deepEqual(draft.changed,['anna'])
  const next=draft.recipe
  assert.deepEqual(next.faces.leon,first.faces.leon)
  for(const bad of [{...zero,wing:10},{...zero,jaw:NaN},{...zero,chin:1.1},{},{...zero,tip:'1'}])
    assert.throws(()=>draft.record({anna:bad}))
  assert.throws(()=>draft.record({unknown:zero}))
  assert.throws(()=>validateRecipe({...next,version:2},stock))
  const invert=record=>Object.fromEntries(Object.entries(record).reverse())
  const reordered={...next,controls:next.controls.map(invert),faces:{anna:invert(zero)}}
  assert.equal(draft.record(validateRecipe(reordered,stock)),false)
  reordered.controls[1].range+=.2
  assert.throws(()=>validateRecipe(reordered,stock))
  assert.deepEqual(draft.recipe,next)
  draft.move(-1)
  assert.deepEqual(draft.recipe,first)
  draft.move(1)
  assert.deepEqual(draft.recipe,next)
  draft.move(-1)
  draft.record({leon:zero})
  assert.equal(draft.canRedo,false)
})

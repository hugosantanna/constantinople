import {test} from 'node:test'
import assert from 'node:assert/strict'
import {Vector3} from 'three'
import {forms,joint,levelAtJoint,ribbon,vessel} from '../Engine/water-vessels.mjs'
import {beadRadius,equilibrium,jarFraction,liquid,measure} from '../Engine/water-level.mjs'
import {waterBeat,waterCue,drops} from '../Story/water-motion.mjs'

test('the three sections have real walls with continuous rear seams and outward normals',()=>{
  for(const name of Object.keys(forms)) {
    const body=vessel(name)
    for(const g of [body,...name==='pan'?[]:[ribbon(name),ribbon(name,-1)]]) {
      const {position,normal,uv,tangent}=g.attributes
      assert.equal(position.count,normal.count)
      assert.equal(position.count,uv.count)
      assert.ok(position.array.every(Number.isFinite))
      assert.ok(uv.array.every(u=>u>=0 && u<=1))
      const n=new Vector3(),dir=new Vector3()
      for(let i=0;i<normal.count;i++) {
        assert.ok(Math.abs(n.fromBufferAttribute(normal,i).length()-1)<1e-5)
        assert.ok(Math.abs(dir.fromBufferAttribute(tangent,i).length()-1)<1e-5)
        assert.ok(Math.abs(dir.dot(n))<1e-5)
        assert.equal(tangent.getW(i),-1)
      }
      const segments=g===body?forms[name].segments:32
      const v=new Vector3()
      for(let row=0;row<position.count;row+=segments+1) for(const attr of [position,normal,tangent]) {
        assert.ok(n.fromBufferAttribute(attr,row).distanceTo(v.fromBufferAttribute(attr,row+segments))<1e-6)
      }
    }
    assert.equal(body.attributes.normal.getY(0),-1)
    assert.equal(body.attributes.normal.getY(body.attributes.normal.count-1),1)
    const {segments,rows,wall}=forms[name]
    const outside=rows.reduce((best,p,i)=>i<wall*3 && p.point.x>rows[best].point.x?i:best,0)
    assert.ok(body.attributes.normal.getZ(outside*(segments+1)+segments/2)>.93)
  }
})

test('the same amount of water leaves the right seam wet on just one lift',()=>{
  const volume=measure('jar',forms.jar.mark)
  assert.ok(volume>8800 && volume<9200)
  for(const hand of ['left','right']) {
    const cue=waterCue('lift',hand)
    for(let i=0;i<=280;i++) {
      const b=waterBeat(cue,i/100)
      const fill=jarFraction(b.fill),height=equilibrium('jar',fill,b.tilt)
      assert.ok(Math.abs(measure('jar',height,b.tilt)-volume*fill)<.002)
      if (b.leak || hand==='right' || !b.tilt)
        assert.equal(levelAtJoint(b.tilt,height)>0,!!b.leak)
      assert.ok(height+Math.abs(Math.tan(b.tilt))*78<310)
    }
    const result=waterBeat(cue,2.8)
    const lost=(1-jarFraction(result.fill))*volume
    assert.ok(Math.abs(lost-(hand==='left'?drops.length*4*Math.PI*beadRadius**3/3000:0))<1e-8)
    assert.ok(levelAtJoint(result.tilt,forms.jar.mark)<0)
  }
  assert.ok(joint[0]>.063 && joint[2]>.02)
})

test('the free surface remains level in world space up to the curved meniscus',()=>{
  for(const name of ['jar','cup','pan']) {
    const {place,geometry}=liquid(name)
    for(const angle of name==='jar'?[-.18,-.071,0,.18]:[0]) {
      const axis=place(1,angle)
      const {position,normal}=geometry.attributes
      const point=new Vector3(),z=new Vector3(0,0,1)
      for(let j=0;j<position.count;j++) {
        const y=point.fromBufferAttribute(position,j).applyAxisAngle(z,angle).y
        assert.ok(Math.abs(y-axis*.001*Math.cos(angle))<.00091)
      }
      assert.ok(normal.getY(0)>.97)
    }
  }
})

test('filling the drinking cup gains volume steadily and stops below the rim',()=>{
  const cue=waterCue('pour')
  let before=0
  for(let i=0;i<260;i++) {
    const {cup}=waterBeat(cue,i/100)
    const volume=measure('cup',equilibrium('cup',cup))
    assert.ok(volume>=before && volume<351)
    before=volume
  }
  assert.ok(before>340)
})

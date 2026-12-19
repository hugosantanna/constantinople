import test from 'node:test'
import assert from 'node:assert/strict'
import { existsSync, readFileSync } from 'node:fs'
import { gunzipSync } from 'node:zlib'
import { PerspectiveCamera, Scene } from 'three'
import { District } from '../Engine/district.mjs'
import { unpack } from '../Engine/assets.mjs'

test('stream the Mese bend and both monuments only on the open street', () => {
  // Deliberately rotate and translate the street to catch absolute coordinates.
  const routes = {Headway:{Mile:[80,-10]},Exchange:{Stalls:[80,-98]}}
  const model = (z, limit=0) => ({
    bounds:[[-2,-2,0],[2,2,12]],materials:[],
    instances:[[80,z,0,0,1,1,1,limit,'']], levels:[{vertices:104,triangles:204}]
  })
  const models = {
    FarMese2:model(-205), FarMese1_Join2:model(-221), StreetEnd:model(-200),
    Milion:model(70), ImperialBronze:model(110), Stoa_3:model(87), OuterHouse:model(86),
    SouthStoaStreet:model(85), Lamp:model(-210), Chair:model(88),
    FarMese3:model(-201,75)
  }
  function loads(profile, x, toward) {
    const district = new District(new Scene(),{routes,models,surfaces:[]},profile)
    district.startJobs = () => {}
    const lens = new PerspectiveCamera(61,16/9,.052,395)
    lens.position.set(x,1.64,-77)
    lens.lookAt(80,6,toward)
    district.update(lens,0)
    return district.queue.map(row=>row.name).sort()
  }
  for(const profile of ['light','high']) {
    const beyond=loads(profile,80,-200)
    assert.deepEqual(beyond,['FarMese1_Join2','FarMese2','StreetEnd'])
    assert.deepEqual(loads(profile,80,70),['ImperialBronze','Milion','OuterHouse','SouthStoaStreet','Stoa_3'])
    assert.deepEqual(loads(profile,108,70),[])
    assert.ok(!loads(profile,108,-200).includes('FarMese1_Join2'))
  }
  assert.ok(loads('study',80,-200).includes('Lamp'))
})

const root = new URL('../../../Work/Chronicle/District/',import.meta.url)
const file = new URL('district.json.gz',root)
const read = path => gunzipSync(readFileSync(new URL(path,root)))
test('each flag above the setts keeps the same corners and material at every distance', {
  skip:!existsSync(file) && 'Prepare the district before checking low detail flags.'
},async()=>{
  const data=JSON.parse(read('district.json.gz'))
  const model=data.models.StreetEnd
  const keep = new Set(['Road','Causeway','SlabLight','SlabGrey','Setts'])
  const levels=[]
  for(const level of model.levels) {
    const bytes=read(`models/${level.id}.bin.gz`)
    const geometry=await unpack(bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.length),model,level)
    const {position,aSurface}=geometry.attributes
    const index=geometry.index.array
    const faces=[]
    const corner=n=>[position.getX(n),position.getY(n),position.getZ(n)].join(',')
    for(let i=0;i<index.length;i+=3) {
      const surface=data.surfaces[aSurface.getX(index[i])].name
      if(!keep.has(surface)) continue
      const row=[corner(index[i]),corner(index[i+1]),corner(index[i+2])]
      // Meshoptimizer can rotate a triangle while preserving winding.
      const k=row.indexOf(row.slice().sort()[0])
      faces.push([surface,row[k],row[(k+1)%3],row[(k+2)%3]].join('|'))
    }
    geometry.dispose()
    levels.push(faces.sort())
  }
  assert.ok(levels[0].length>0)
  for(const other of levels.slice(1)) {
    assert.equal(other.length,levels[0].length,'Rebuild with Develop.cmd PrepareRPG to keep both road surfaces')
    const i=other.findIndex((key,i)=>key!==levels[0][i])
    assert.equal(i,-1,'Road surface changed at '+levels[0][i])
  }
})

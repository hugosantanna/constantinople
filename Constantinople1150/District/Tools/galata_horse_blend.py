"""blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 2 -P galata_horse_blend.py

Rebuild Checks/GalataMount/GT_RidingHorse.blend from the exported .person: an armature with
the 49 named joints, four skinned LOD meshes and the vertex pigments. Reopens
the file and compares Blender's deformation with the exported weights. No render.
"""
import json,struct
from pathlib import Path
import bpy
import numpy as np
from mathutils import Matrix,Vector

OUT=Path(__file__).resolve().parents[1]/'Checks/GalataMount'
KEY='GT_RidingHorse'
PERSON=np.dtype([('pos','<3f'),('normal','<3f'),('uv','<2f'),('detail','<2f'),('rgba','4u1'),
                 ('bones','8u1'),('weights','8u1')])
report=json.loads((OUT/'report.json').read_text())
data=(OUT/(KEY+'.person')).read_bytes()
_,nb,nm,nl=struct.unpack_from('<4i',data)
at=16
joints=[]
for _ in range(nb):
    name,parent,*p=struct.unpack_from('<32si3f',data,at)
    joints.append((name.rstrip(b'\0').decode(),Vector(p)*.01))
    at+=48
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
arm=bpy.data.armatures.new('GT_RidingHorse_Rig')
rig=bpy.data.objects.new('GT_RidingHorse_Rig',arm)
scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig
bpy.ops.object.mode_set(mode='EDIT')
for name,p in joints:
    b=arm.edit_bones.new(name)
    b.head=p
    b.tail=p+Vector((0,.05,0))
    if name!='Root':
        b.parent=arm.edit_bones['Root']
bpy.ops.object.mode_set(mode='OBJECT')
materials=[]
for key in report['record']['materials']:
    m=bpy.data.materials.new(key)
    rec=report['materials'][key]
    if m.node_tree is None:
        m.use_nodes=True
    shader=m.node_tree.nodes['Principled BSDF']
    shader.inputs['Roughness'].default_value=rec['rough']
    shader.inputs['Metallic'].default_value=rec['metal']
    colour=m.node_tree.nodes.new('ShaderNodeVertexColor')
    colour.layer_name='Col'
    m.node_tree.links.new(colour.outputs['Color'],shader.inputs['Base Color'])
    m['surface']=json.dumps(rec)
    materials.append(m)
lods=[]
for level in range(nl):
    n,k=struct.unpack_from('<2i',data,at)
    at+=8
    v=np.frombuffer(data,PERSON,n,at);at+=v.nbytes
    f=np.frombuffer(data,'<i4',4*k,at).reshape(-1,4);at+=f.nbytes
    me=bpy.data.meshes.new(f'{KEY}_LOD{level}')
    me.from_pydata(v['pos'].tolist(),[],f[:,[0,2,1]].tolist())
    for m in materials:
        me.materials.append(m)
    me.polygons.foreach_set('material_index',f[:,3].copy())
    col=me.color_attributes.new('Col','FLOAT_COLOR','POINT')
    col.data.foreach_set('color',(v['rgba']/255.).astype('f').ravel())
    uv=me.uv_layers.new(name='UVMap')
    loops=np.empty(len(me.loops),'i')
    me.loops.foreach_get('vertex_index',loops)
    uv.data.foreach_set('uv',(v['uv'][loops]*[1,-1]).astype('f').ravel())
    me.normals_split_custom_set_from_vertices(v['normal'].tolist())
    me.update()
    ob=bpy.data.objects.new(me.name,me)
    scene.collection.objects.link(ob)
    ob.parent=rig
    for j,(name,_) in enumerate(joints):
        g=ob.vertex_groups.new(name=name)
        for slot in range(8):
            pick=np.flatnonzero((v['bones'][:,slot]==j)&(v['weights'][:,slot]>0))
            w=v['weights'][pick,slot]
            for value in np.unique(w):
                g.add(pick[w==value].tolist(),float(value)/255.,'REPLACE')
    ob.modifiers.new('Rig','ARMATURE').object=rig
    ob.hide_set(level>0)
    ob.hide_render=level>0
    lods.append((v,f))
path=OUT/(KEY+'.blend')
bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
bpy.ops.wm.open_mainfile(filepath=str(path))
rig=bpy.data.objects['GT_RidingHorse_Rig']
assert [b.name for b in rig.data.bones]==[j[0] for j in joints]
rng=np.random.default_rng(4)
want=[]
for name,p in joints:
    turn=Matrix.Identity(4) if name=='Root' else Matrix.Rotation(rng.uniform(-.4,.4),4,'X')@Matrix.Rotation(rng.uniform(-.2,.2),4,'Z')
    want.append(Matrix.Translation(p)@turn@Matrix.Translation(-p))
for (name,_),m in zip(joints,want):
    b=rig.pose.bones[name]
    b.matrix_basis=b.bone.matrix_local.inverted()@m@b.bone.matrix_local
bpy.context.view_layer.update()
M=np.array([np.array(m) for m in want])
worst=0.
for level in (0,3):
    ob=bpy.data.objects[f'{KEY}_LOD{level}']
    ob.hide_set(False)
    ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    got=np.empty(len(ev.vertices)*3,'f')
    ev.vertices.foreach_get('co',got)
    v=lods[level][0]
    h=np.column_stack((v['pos'],np.ones(len(v))))
    calc=sum((v['weights'][:,s,None]/255.)*np.einsum('nij,nj->ni',M[v['bones'][:,s]],h)[:,:3] for s in range(8))
    worst=max(worst,float(np.abs(got.reshape(-1,3)-calc).max()))
print('BLENDER OK joints',len(joints),'lods',[len(f) for _,f in lods],'skin difference mm',round(worst*1000,5))
assert worst<.0001

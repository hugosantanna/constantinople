"""Transfer files from the reopened master. Export/ is derived: the .blend stays the master."""
import bpy, os, json, sys
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); E=os.path.join(ROOT,'Export'); os.makedirs(E,exist_ok=True); C=bpy.data.collections; dg=bpy.context.evaluated_depsgraph_get()
isrc=lambda o:o.name.startswith(('SRC_','INST_')); T={}; names={}
def rec(o,M,n=None):
    l,q,s=M.decompose(); T.setdefault(o.data.name,[]).append([round(v,5) for v in (*l,q.w,q.x,q.y,q.z,*s)]); names.setdefault(o.data.name,[]).append(n) if n else None
farm=[o for c in C['FARM_MASTER'].children for o in c.objects if o.type=='MESH' and not isrc(o)]; single=[o for o in farm if o.data.users==1]; multi=[o for o in farm if o.data.users>1]
for i in dg.object_instances:
    if i.is_instance and i.parent.name.startswith('INST_') and 'PREVIEW' not in i.parent.name: rec(i.object,i.matrix_world)
for o in multi: rec(o,o.matrix_world,o.name)
json.dump(dict(format='x,y,z,qw,qx,qy,qz,sx,sy,sz',frame='Blender metres, right handed, Z up. Unreal centimetres: X=100x, Y=-100y, Z=100z; quaternion x,y,z,w = (-qx, qy, -qz, qw)',source_meshes='SpringLane_InstanceSources.fbx',instances=T,object_names=names),open(os.path.join(E,'Instances.json'),'w'),separators=(',',':')); print({k:len(v) for k,v in T.items()})
H=[dict(name=o.name,mesh=o.data.name,kind=o['kind'],schedule_index=o['schedule_index'],pin_xyz=[round(v,4) for v in o.location],closed_z_deg=round(o['closed_rot_z_deg'],3),open_delta_z_deg=o['open_delta_deg'],saved_state=o['saved_state']) for o in C['06_Doors_Shutters'].objects]
json.dump(dict(note='Blender frame. Rotation about +Z through the pin. Negate angles for Unreal yaw.',leaves=H),open(os.path.join(E,'Hinges.json'),'w'),indent=1)
def fbx(name,obs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.hide_set(False); o.hide_viewport=False; o.select_set(True)
    bpy.context.view_layer.objects.active=obs[0]
    bpy.ops.export_scene.fbx(filepath=os.path.join(E,name),use_selection=True,object_types={'MESH','EMPTY'},axis_forward='-Z',axis_up='Y',apply_unit_scale=True,bake_space_transform=False,mesh_smooth_type='FACE',colors_type='LINEAR',use_tspace=False,path_mode='RELATIVE',add_leaf_bones=False,bake_anim=False,use_custom_props=False); print('EXPORT',name,len(obs),os.path.getsize(os.path.join(E,name)),flush=True)
fbx('SpringLane_Farm.fbx',single+[o for o in C['REVIEW_Guides'].objects if o.type=='EMPTY'])
seen=set(); src=[]
for k in T:     # one clean source object at the origin per repeated mesh
    o=bpy.data.objects.new('SRC_'+k,bpy.data.meshes[k].copy()); bpy.context.scene.collection.objects.link(o); src.append(o)
fbx('SpringLane_InstanceSources.fbx',src)

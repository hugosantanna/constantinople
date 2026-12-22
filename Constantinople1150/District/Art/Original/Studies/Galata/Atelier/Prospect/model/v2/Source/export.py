"""Exports only the two ties as FBX, with a small linkable .blend beside it, then reimports the FBX and compares it.
blender -b GoldenHorn_v2.blend -t 2 --python-exit-code 1 --python Source/export.py"""
import bpy, sys, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
out=os.path.join(ROOT,'Export'); os.makedirs(out,exist_ok=True); p=os.path.join(out,'GoldenHorn_Ties.fbx'); bpy.ops.object.select_all(action='DESELECT'); want={}
for o in bpy.data.collections[TIES].objects: o.select_set(True); want[o.name]=(np.array([q.co[:] for q in o.data.vertices]),len(o.data.polygons),np.array([c.color[:] for c in o.data.color_attributes['Tint'].data]).mean(0))
bpy.ops.export_scene.fbx(filepath=p,use_selection=True,object_types={'MESH'},axis_forward='-Z',axis_up='Y',apply_unit_scale=True,bake_space_transform=False,mesh_smooth_type='FACE',colors_type='LINEAR',use_tspace=False,path_mode='RELATIVE',add_leaf_bones=False,bake_anim=False,use_custom_props=False)
bpy.data.libraries.write(os.path.join(out,'GoldenHorn_Ties.blend'),{bpy.data.collections[TIES]},path_remap='RELATIVE',compress=True)
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=p,colors_type='LINEAR'); bpy.context.view_layer.update(); got={o.name:o for o in bpy.data.objects}; assert set(got)==set(want); e=c=0
for n,(v,t,k) in want.items(): o=got[n]; w=np.array([(o.matrix_world@q.co)[:] for q in o.data.vertices]); e=max(e,np.abs(w.min(0)-v.min(0)).max(),np.abs(w.max(0)-v.max(0)).max()); c=max(c,np.abs(np.array([q.color[:] for q in o.data.color_attributes[0].data]).mean(0)-k).max()); assert len(o.data.polygons)==t and o.data.uv_layers
print('bound error',float(e),'colour error',float(c)); assert e<.002 and c<.01; print('EXPORT',sorted(got),'triangles',sum(w[1] for w in want.values()),'bound error m',round(float(e),6),'mean colour error',round(float(c),6),{f:os.path.getsize(os.path.join(out,f)) for f in os.listdir(out)})

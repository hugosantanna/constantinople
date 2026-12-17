"""Verify the packed project and re-import the portable mesh, in a fresh process."""
import bpy, json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root/'Hagia Sophia.blend'))
cameras=[o.name for o in bpy.context.scene.objects if o.type=='CAMERA']
assert len(cameras)==9 and all((root/'Preview'/(k+'.png')).is_file() for k in cameras)
packed=[im for im in bpy.data.images if im.packed_file]
assert len(packed)==36
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(root/'Hagia Sophia.glb'))
objects=[o for o in bpy.context.scene.objects if o.type=='MESH']
assert len(objects)==14
assert all(o.data.uv_layers and len(o.data.materials) for o in objects)
assert all(im.has_data or im.packed_file for im in bpy.data.images if im.source=='FILE')
def bounds(axis):return [round(f(v[axis] for o in objects for v in o.bound_box),3) for f in [min,max]]
info={'metres':[bounds(i) for i in range(3)],'triangles':sum(len(o.data.loop_triangles) for o in objects),'materials':len(bpy.data.materials),'objects':[o.name for o in objects],'cameras':cameras,'packed_maps':len(packed)}
assert 59<info['metres'][2][1]<60
print(json.dumps(info))
(root/'Source/verified.json').write_text(json.dumps(info,indent=2))

"""Export the nine rebuilt groups with lightweight material references."""
from pathlib import Path
import bpy
from mathutils import Matrix
root=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root/'Augustaion.blend'))
names=['03','06','07','09','13','AG03','AG04','AG05','AG06']
mats={}
for ob in list(bpy.context.scene.objects):
    key=ob.name.split(' ')[0]
    ob.select_set(ob.type=='MESH' and key in names)
    if not ob.select_get():continue
    names.remove(key)
    ob.name=ob.data.name='Fix'+key
    m=ob.matrix_world.copy()
    ob.parent=None
    ob.matrix_world=Matrix.Identity(4)
    ob.data.transform(m)
    for slot in ob.material_slots:
        name=slot.material.name.replace(' ','_')
        if name not in mats:mats[name]=bpy.data.materials.new('J_'+name)
        slot.material=mats[name]
print('Missing',names,'Materials',list(mats))
assert not names
bpy.context.view_layer.update()
bpy.ops.export_scene.gltf(filepath=str(root/'Source/Joined.glb'),use_selection=True,export_format='GLB',export_lights=False,export_cameras=False)

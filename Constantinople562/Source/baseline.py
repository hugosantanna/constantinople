"""Use identical camera, materials and illumination to isolate the new church details."""
from pathlib import Path
script=Path(__file__).with_name('render.py')
import runpy
scene=runpy.run_path(str(script))
s,root,bpy=scene['s'],scene['root'],scene['bpy']
for obj in s.objects:
    if obj.name.startswith(('HS01 ','HS02 ','HS03 ')):obj.hide_render=True
for name in ['Narthex','Capital','Nave']:
    s.camera=bpy.data.objects[name]
    s.view_settings.exposure=s.camera['Exposure']
    s.render.filepath=str(root/'Preview'/(name+'-before.png'))
    bpy.ops.render.render(write_still=True)



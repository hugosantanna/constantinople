"""Regenerate the gallery from the self-contained city file."""
import bpy,sys
from mathutils import Vector
from pathlib import Path
root=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root/'Augustaion.blend'))
s=bpy.context.scene
print('CHECK',len([o for o in s.objects if o.type=='MESH']),'meshes',len([i for i in bpy.data.images if i.packed_file]),'packed images',flush=True)
prefs=bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='OPTIX'
prefs.get_devices()
for dev in prefs.devices:dev.use=dev.type=='OPTIX'
s.cycles.device='GPU' if any(dev.use for dev in prefs.devices) else 'CPU'
s.render.use_persistent_data=True
if s.cycles.device=='GPU':s.cycles.denoiser='OPTIX'
sun=bpy.data.objects['West light']
orig=sun.rotation_euler.copy()
order='Procession Augustaion Horseman Narthex Capital Senate Portico Column Nave Peninsula'.split()
if __name__=='__main__':
    for name in (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else order):
        s.camera=bpy.data.objects[name]
        s.view_settings.exposure=s.camera['Exposure']
        sun.rotation_euler=(-Vector((72,-83,53))).to_track_quat('-Z','Y').to_euler() if name in ['Horseman','Column'] else orig
        s.render.filepath=str(root/'Preview'/(name+'.png'))
        bpy.ops.render.render(write_still=True)

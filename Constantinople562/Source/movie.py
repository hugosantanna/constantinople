"""Render the repeating four-second fountain shot with Cycles."""
import bpy,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.open_mainfile(filepath=str(root/'Phiale.blend'))
s=bpy.context.scene
prefs=bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='OPTIX';prefs.get_devices()
for d in prefs.devices:d.use=d.type=='OPTIX'
s.cycles.device='GPU' if any(d.use for d in prefs.devices) else 'CPU'
if s.cycles.device=='GPU':s.cycles.denoiser='OPTIX'
s.render.use_persistent_data=True
s.cycles.samples=22;s.cycles.max_bounces=8;s.cycles.transmission_bounces=7;s.cycles.transparent_max_bounces=14
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8'
s.render.image_settings.compression=15
frames=root/'Checks'/'Water2'
frames.mkdir(exist_ok=True)
if 'draft' in args:
    for cam in ['Phiale','Drops']:
        s.camera=bpy.data.objects[cam]
        s.render.filepath=str(root/'Checks'/(cam+'.png'))
        bpy.ops.render.render(write_still=True)
else:
    s.render.filepath=str(frames/'frame_')
    s.render.use_overwrite=False
    bpy.ops.render.render(animation=True)


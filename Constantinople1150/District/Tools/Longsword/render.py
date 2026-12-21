"""Render stills from the packed master, without writing back to the blend."""
import argparse
from pathlib import Path
import sys

import bpy

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--scene',choices=['Reference','Regia'],default='Regia')
parser.add_argument('--out',type=Path)
parser.add_argument('--width',type=int,default=1800)
parser.add_argument('--samples',type=int,default=48)
parser.add_argument('--frames',type=int,nargs='+',default=[1,2,3,4,5,6,7])
parser.add_argument('--optix',action='store_true')
parser.add_argument('--match',action='store_true',help='Use the five reference camera fits only')
args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
if not bpy.app.background or not bpy.data.filepath:
    raise RuntimeError('Open the packed studio in background Blender')
out=(args.out or Path(bpy.data.filepath).parent/'Stills').resolve()
out.mkdir(parents=True,exist_ok=True)
scene=bpy.data.scenes[args.scene]
bpy.context.window.scene=scene
scene.render.resolution_x=args.width
scene.render.resolution_y=round(args.width*2/3)
# Blender also writes the absolute master path as a PNG text field when
# the visible stamp overlay is off. Keep it out of the portable gallery.
scene.render.use_stamp_filename=False
scene.cycles.samples=args.samples
if args.optix:
    devices=bpy.context.preferences.addons['cycles'].preferences
    devices.compute_device_type='OPTIX'
    devices.refresh_devices()
    for gpu in devices.devices:
        gpu.use=(gpu.type=='OPTIX')
    if any(d.use for d in devices.devices): scene.cycles.device='GPU'
if args.match:
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    import matches
    matches.render(scene,out)
for i in ([] if args.match else args.frames):
    scene.frame_set(i)
    mark=next(m for m in scene.timeline_markers if m.frame==i)
    scene.camera=mark.camera
    target=out/(args.scene+'-'+str(i)+'-'+mark.name.replace(' ','')+'.png')
    scene.render.filepath=str(target)
    bpy.ops.render.render(write_still=True,scene=scene.name)
    print('SAVED',target,flush=True)

"""Close inspection views shared between Blender and the Unreal regression checks."""
from pathlib import Path
import bpy,json,sys
from mathutils import Matrix,Vector
from math import *
root=Path(__file__).resolve().parents[1]
args=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=str(root/('Phiale.blend' if 'live' in args else 'Augustaion.blend')))
s=bpy.context.scene
views={
 'Canopy':((-10.8,12.8,13.95),(0,23,8.8),31.8),
 'Vault':((0,4.8,20.9),(0,30,28.317),18),
 'WestVault':((0,-5,19.64),(0,-30,27.3),19),
 'Tower':((49,-53,14.8),(31,-37,10.856),26.7),
 'Roof':((18,-73,16),(27,-84,8.17),35.3),
 'Porch':((18,-58,19),(26,-45,8.8),37),
 'Street':((21,-17,18),(34.5,-28.76,8.97),38),
 'NaveEast':((0,-13,2),(0,22,13.9),26),
 'Apse':((14,58,38),(0,28,28),33),
}
s.render.use_persistent_data=True
s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100
s.cycles.samples=10;s.cycles.max_bounces=4
prefs=bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='OPTIX';prefs.get_devices()
for d in prefs.devices:d.use=d.type=='OPTIX'
if any(d.use for d in prefs.devices):s.cycles.device='GPU';s.cycles.denoiser='OPTIX'
poses={}
for name,(pos,target,lens) in views.items():
    rot=Matrix.Rotation(radians(-33.5 if name=='Street' else -123.5),3,'Z')
    org=Vector((0,0,0)) if name!='Street' else Vector((-32,-90,-.63))
    pos=rot@(Vector(pos)+org);target=rot@(Vector(target)+org)
    delta=target-pos
    poses[name]=[round(pos.x*100),round(-pos.y*100),round(pos.z*100),round(degrees(atan2(delta.z,hypot(delta.x,delta.y))),2),round(degrees(atan2(-delta.y,delta.x)),2),round(degrees(2*atan(18/lens)))]
    if name not in args and 'all' not in args:continue
    data=bpy.data.cameras.new(name);data.lens=lens
    ob=bpy.data.objects.new(name,data)
    s.collection.objects.link(ob);s.camera=ob
    ob.location=pos;ob.rotation_euler=delta.to_track_quat('-Z','Y').to_euler()
    s.view_settings.exposure=.52 if name in ['Vault','WestVault','NaveEast','Canopy','Apse'] else .08
    s.render.filepath=str(root/'Checks'/(name+'-join.png'))
    bpy.ops.render.render(write_still=True)
(root/'Source/inspection.json').write_text(json.dumps(poses,indent=2))

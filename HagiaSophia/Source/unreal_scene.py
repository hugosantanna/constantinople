"""Run from the standalone Sophia.uproject with ExecutePythonScript."""
import unreal as ue
from pathlib import Path
import math
root=Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir())).parent
target='/Game/GreatChurch'
art='/Game/Architecture'
lib=ue.EditorAssetLibrary
actors=ue.get_editor_subsystem(ue.EditorActorSubsystem)
levels=ue.get_editor_subsystem(ue.LevelEditorSubsystem)
if lib.does_asset_exist(target):raise RuntimeError('The GreatChurch map already exists.')
if not lib.does_directory_exist(art):
    task=ue.AssetImportTask()
    task.set_editor_property('filename',str(root/'Hagia Sophia.glb'))
    task.set_editor_property('automated',True)
    task.set_editor_property('save',True)
    task.set_editor_property('destination_path',art)
    ue.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
meshes=[m for p in lib.list_assets(art) if isinstance((m:=lib.load_asset(p)),ue.StaticMesh)]
ue.log('Sophia | Found '+str(len(meshes))+' meshes')
assert len(meshes)==14
assert levels.new_level(target)
zero=ue.Vector(0,0,0)
for mesh in meshes:
    ob=actors.spawn_actor_from_object(mesh,zero)
    ob.set_actor_enable_collision(False)
    center,extent=ob.get_actor_bounds(False)
    ue.log('Sophia | '+mesh.get_name()+' '+str(center)+' '+str(extent))
    if max(extent.x,extent.y)>8000:
        ax,ay=-center.x/2300,-center.y/2300
if abs(ax)>.95:ax,ay=round(ax),0
else:ax,ay=0,round(ay)
assert abs(ax)+abs(ay)==1
def pos(x,y,z):
    return ue.Vector(100*(ax*y-ay*x),100*(ay*y+ax*x),100*z)
def aim(x,y,z):
    p=pos(x,y,z)
    return ue.Rotator(pitch=math.degrees(math.atan2(z,math.hypot(x,y))),yaw=math.degrees(math.atan2(p.y,p.x)),roll=0)
def spawn(cls,p,rot=ue.Rotator()):
    return actors.spawn_actor_from_class(cls,p,rot)
def lamp(cls,p,rot,strength):
    ob=spawn(cls,p,rot)
    component=ob.get_component_by_class(ue.LightComponentBase)
    component.set_mobility(ue.ComponentMobility.MOVABLE)
    component.set_editor_property('intensity',strength)
    return component
sun=lamp(ue.DirectionalLight,pos(0,0,84),aim(73,44,-75),9.4)
sun.set_editor_property('atmosphere_sun_light',True)
sun.set_editor_property('use_temperature',True)
sun.set_editor_property('temperature',4970)
spawn(ue.SkyAtmosphere,zero)
sky=lamp(ue.SkyLight,pos(0,0,80),ue.Rotator(),1)
sky.set_editor_property('real_time_capture',True)
for x,y,z,r,intensity in [(0,0,32,31,8400),(0,-21,17,23,3200),(0,21,17,23,3200),(0,-37,5,9,430)] + [(i*10,j*12,7,10,320) for i in [-1,1] for j in [-1,0,1]]:
    c=lamp(ue.PointLight,pos(x,y,z),ue.Rotator(),intensity)
    c.set_editor_property('use_temperature',True)
    c.set_editor_property('temperature',3300 if z<10 else 4550)
    c.set_editor_property('attenuation_radius',r*100)
    c.set_editor_property('source_radius',50)
    c.set_editor_property('cast_shadows',False)
start=spawn(ue.PlayerStart,pos(0,-30,1.78),aim(0,32,14))
start.set_actor_label('Imperial Door')
ue.get_editor_subsystem(ue.UnrealEditorSubsystem).set_level_viewport_camera_info(pos(-94,-147,75),aim(94,125,-60))
assert levels.save_current_level()
ue.log('Sophia | Saved GreatChurch')


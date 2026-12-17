"""Import the flattened metric district GLB into the separate Unreal project."""
from pathlib import Path
import json, math
import unreal as ue
root=Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir())).parent
target='/Game/Augustaion'
art='/Game/City'
lib=ue.EditorAssetLibrary
actors=ue.get_editor_subsystem(ue.EditorActorSubsystem)
levels=ue.get_editor_subsystem(ue.LevelEditorSubsystem)
if lib.does_asset_exist(target):raise RuntimeError('Augustaion already exists')
if not lib.does_directory_exist(art):
    task=ue.AssetImportTask()
    task.set_editor_property('filename',str(root/'Augustaion.glb'))
    task.set_editor_property('automated',True)
    task.set_editor_property('save',True)
    task.set_editor_property('destination_path',art)
    ue.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
meshes=[m for p in lib.list_assets(art) if isinstance((m:=lib.load_asset(p)),ue.StaticMesh)]
ue.log('District | Imported '+str(len(meshes)))
assert len(meshes)==34
for mesh in meshes:
    ns=mesh.get_editor_property('nanite_settings')
    ns.set_editor_property('enabled',False)
    ns.set_editor_property('generate_fallback',ue.NaniteGenerateFallback.ENABLED)
    ns.set_editor_property('fallback_target',ue.NaniteFallbackTarget.RELATIVE_ERROR)
    ns.set_editor_property('fallback_relative_error',0)
    mesh.set_editor_property('nanite_settings',ns)
    assert lib.save_loaded_asset(mesh,only_if_is_dirty=False)
assert levels.new_level(target)
zero=ue.Vector(0,0,0)
for mesh in meshes:
    actor=actors.spawn_actor_from_object(mesh,zero)
    actor.set_actor_enable_collision(False)
    center,extent=actor.get_actor_bounds(False)
    ue.log('District | '+mesh.get_name()+' '+str(center))
    if mesh.get_name().startswith('EQ01'):
        assert abs(center.x+8200)<380 and abs(center.y-3330)<380
def spawn(cls,p,rot=ue.Rotator()):
    return actors.spawn_actor_from_class(cls,p,rot)
def lamp(cls,p,rot,strength):
    ob=spawn(cls,p,rot)
    comp=ob.get_component_by_class(ue.LightComponentBase)
    comp.set_mobility(ue.ComponentMobility.MOVABLE)
    comp.set_editor_property('intensity',strength)
    return comp
sun=lamp(ue.DirectionalLight,ue.Vector(0,0,8500),ue.Rotator(pitch=-40,yaw=-10,roll=0),9.4)
sun.set_editor_property('atmosphere_sun_light',True)
sun.set_editor_property('use_temperature',True)
sun.set_editor_property('temperature',4950)
spawn(ue.SkyAtmosphere,zero)
sky=lamp(ue.SkyLight,ue.Vector(0,0,8000),ue.Rotator(),1.12)
sky.set_editor_property('real_time_capture',True)
def point(u,v,z,r,energy):
    ang=math.radians(-33.5)
    c=lamp(ue.PointLight,ue.Vector(100*(u*math.cos(ang)-v*math.sin(ang)),-100*(v*math.cos(ang)+u*math.sin(ang)),z*100),ue.Rotator(),energy)
    c.set_editor_property('use_temperature',True)
    c.set_editor_property('temperature',3500 if z<10 else 4480)
    c.set_editor_property('attenuation_radius',r*100)
    c.set_editor_property('source_radius',61)
    c.set_editor_property('cast_shadows',False)
for a in [(0,0,32,31,7800),(-21,0,17,23,3200),(21,0,17,23,3200)]:point(*a)
for i in [-1,1]:
    for j in [-1,0,1]:point(j*12,i*10,7,10,340)
for j in range(-4,5):point(-37.09,6.1*j,5.44,6.34,265)
cams=json.loads((root/'Source/cameras.json').read_text())
def pose(name):
    x,y,z,pitch,yaw,fov=cams[name]
    return ue.Vector(x,y,z),ue.Rotator(pitch=pitch,yaw=yaw,roll=0)
start=spawn(ue.PlayerStart,*pose('Procession'))
start.set_actor_label('Augustaion | south side')
ue.get_editor_subsystem(ue.UnrealEditorSubsystem).set_level_viewport_camera_info(*pose('Augustaion'))
assert levels.save_current_level()
ue.log('District | Saved Augustaion')


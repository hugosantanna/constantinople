"""Import the revised groups into the running fountain scene's separate copy."""
from pathlib import Path
import unreal as ue
lib=ue.EditorAssetLibrary
actors=ue.get_editor_subsystem(ue.EditorActorSubsystem)
levels=ue.get_editor_subsystem(ue.LevelEditorSubsystem)
def log(s):ue.log("Joins | "+str(s))
assert levels.load_level('/Game/Stone/Augustaion')
def use_nanite(mesh):
    ns=mesh.get_editor_property('nanite_settings')
    ns.set_editor_property('enabled',True)
    ns.set_editor_property('generate_fallback',ue.NaniteGenerateFallback.ENABLED)
    ns.set_editor_property('fallback_target',ue.NaniteFallbackTarget.RELATIVE_ERROR)
    ns.set_editor_property('fallback_relative_error',0.)
    ns.set_editor_property('keep_percent_triangles',1.)
    ns.set_editor_property('trim_relative_error',0.)
    mesh.set_editor_property('nanite_settings',ns)
    assert lib.save_loaded_asset(mesh,False)

root=Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir())).parent
folder='/Game/Stone/Joins'
if not lib.does_directory_exist(folder):
    task=ue.AssetImportTask()
    task.set_editor_property('filename',str(root/'Source/Joined.glb'))
    task.set_editor_property('automated',True)
    task.set_editor_property('save',True)
    task.set_editor_property('destination_path',folder)
    ue.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
new=[m for p in lib.list_assets(folder) if isinstance((m:=lib.load_asset(p)),ue.StaticMesh)]
assert len(new)==9,[m.get_name() for m in new]
special={'Spray':'/Game/Phiale/RemoveRod','Pool':'/Game/CisternWater/SubmergedStone','Terra':'/Game/City/Augustaion/Materials/Clay_ridge'}
all_actors=actors.get_all_level_actors()
assert len([o for o in all_actors if o.get_actor_label().startswith('Phiale FX ')])==10
for mesh in new:
    key=mesh.get_name().removeprefix('Fix')
    ob,=[o for o in all_actors if o.get_actor_label().startswith(key+'_')]
    c=ob.static_mesh_component
    mats=[]
    for slot in mesh.get_editor_property('static_materials'):
        name=slot.get_editor_property('material_interface').get_name().removeprefix('J_')
        mat=lib.load_asset(special.get(name,'/Game/City/Augustaion/Materials/'+name))
        assert mat,name
        mats.append(mat)
    log(key+' '+str([m.get_name() for m in mats]))
    for i,m in enumerate(mats):mesh.set_material(i,m)
    use_nanite(mesh)
    c.set_static_mesh(mesh)
    c.set_editor_property('override_materials',[])
    assert all(c.get_material(i)==m for i,m in enumerate(mats))
assert levels.save_current_level()
log('Level saved')

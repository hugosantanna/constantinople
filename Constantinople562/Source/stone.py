"""Keep the previous game playable while converting the static architecture to Nanite."""
from pathlib import Path
import unreal as ue
lib=ue.EditorAssetLibrary
actors=ue.get_editor_subsystem(ue.EditorActorSubsystem)
levels=ue.get_editor_subsystem(ue.LevelEditorSubsystem)
def log(s):ue.log("Stone | "+str(s))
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
for ob in actors.get_all_level_actors():
    if not isinstance(ob,ue.StaticMeshActor):continue
    c=ob.static_mesh_component
    m=c.get_editor_property('static_mesh')
    name=m.get_name()
    if name.startswith(('WA01','TR01')):
        c.set_editor_property('cast_shadow',False)
        continue
    if not m.get_path_name().startswith('/Game/City/') or name.startswith(('03_','06_','07_','09_','13_','AG03','AG04','AG05','AG06')):continue
    dest='/Game/Stone/Static/'+name
    copy=lib.load_asset(dest) if lib.does_asset_exist(dest) else lib.duplicate_asset(m.get_path_name(),dest)
    if not copy.get_editor_property('nanite_settings').get_editor_property('enabled'):use_nanite(copy)
    c.set_static_mesh(copy)
    log('Converted '+name)
assert levels.save_current_level()
log('Static pass saved')

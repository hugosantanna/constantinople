"""Compile the architectural materials for Nanite before opening the level in game mode."""
import unreal as u
lib=u.EditorAssetLibrary
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
def log(s):u.log('Pigment | '+s)
log(str([s for s in dir(u.MaterialUsage) if 'NANITE' in s]))
paths=['/Game/City/Augustaion/Materials/'+m for m in 'Plinthos Marmara Lead Tessera Indigo Seam Gold Porphyry Bronze Lime Thessaly Onyx Cedar Tile Clay_ridge Paving Flame Cast_bronze Oiled_bronze Deep_cuts Imperial_brass Pale_limestone'.split()]
paths+=['/Game/CisternWater/SubmergedStone','/Game/Phiale/RemoveRod']
copies={}
def prepare(m):
    key=m.get_path_name()
    if key in copies:return copies[key]
    dest='/Game/Stone/Pigments/'+m.get_name()
    clone=lib.load_asset(dest) if lib.does_asset_exist(dest) else lib.duplicate_asset(key,dest)
    assert clone,key
    if isinstance(m,u.MaterialInstanceConstant):
        base=prepare(m.get_editor_property('parent'))
        u.MaterialEditingLibrary.set_material_instance_parent(clone,base)
        # Material is compiled by the renderer at first load.
    else:
        u.MaterialEditingLibrary.set_material_usage(clone,u.MaterialUsage.MATUSAGE_NANITE)
        log('Nanite '+key+' '+str(clone.get_editor_property('used_with_nanite')))
    log(key+' '+str(lib.save_loaded_asset(clone,False)))
    copies[key]=clone
    return clone
for p in paths:
    m=lib.load_asset(p)
    assert m
    prepare(m)
assert levels.load_level('/Game/Basilica/Augustaion')
for ob in actors.get_all_level_actors():
    if not isinstance(ob,u.StaticMeshActor): continue
    c=ob.static_mesh_component
    mesh=c.get_editor_property('static_mesh')
    if mesh and mesh.get_path_name().startswith('/Game/Stone/'):
        for i,m in enumerate(c.get_materials()):
            if m and m.get_path_name() in copies:c.set_material(i,copies[m.get_path_name()])
    if mesh and not mesh.get_editor_property('nanite_settings').get_editor_property('enabled'):
        log(ob.get_actor_label()+' casts '+str(c.get_editor_property('cast_shadow')))
        c.set_editor_property('cast_shadow',False)
log('Saved '+str(levels.save_current_level()))

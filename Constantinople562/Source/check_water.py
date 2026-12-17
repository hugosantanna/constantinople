import unreal as u
def log(x):u.log("Phiale | "+str(x))
for c in [u.MaterialExpressionCustom,u.MaterialExpressionTime,u.MaterialExpressionTextureCoordinate,u.MaterialExpressionWorldPosition,u.CustomInput,u.MaterialEditingLibrary,u.MaterialProperty,u.CustomMaterialOutputType,u.MaterialExpressionVertexColor]:
    log(c.__name__+' '+str([n for n in dir(c) if n[0]!='_'][:90]))
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
    if '07___Atrium' in a.get_actor_label():
        log(a.get_actor_label()+' '+str(a.get_actor_location()))
        log([m.get_name() for m in a.static_mesh_component.get_materials()])
log(u.MaterialExpressionCustom.__doc__[:2000])

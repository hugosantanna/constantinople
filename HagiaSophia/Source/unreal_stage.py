"""A matte display surface under the Unreal model."""
import unreal as u
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
lib=u.EditorAssetLibrary
assert levels.load_level('/Game/GreatChurch')
assert not any(o.get_actor_label()=='Slate display' for o in actors.get_all_level_actors())
mat=u.AssetToolsHelpers.get_asset_tools().create_asset('Slate','/Game/Display',u.Material,u.MaterialFactoryNew())
edit=u.MaterialEditingLibrary
color=edit.create_material_expression(mat,u.MaterialExpressionConstant3Vector,-400,0)
color.set_editor_property('constant',u.LinearColor(.043,.081,.108,1))
assert edit.connect_material_property(color,'',u.MaterialProperty.MP_BASE_COLOR)
assert lib.save_loaded_asset(mat,only_if_is_dirty=False)
floor=actors.spawn_actor_from_object(lib.load_asset('/Engine/BasicShapes/Plane'),u.Vector(0,0,-315))
floor.set_actor_label('Slate display')
floor.set_actor_enable_collision(False)
floor.set_actor_scale3d(u.Vector(8000,8000,1))
floor.static_mesh_component.set_material(0,mat)
assert levels.save_current_level()
u.log('Sophia | Stage saved')

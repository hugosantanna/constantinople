"""Install spatialized, looping water audio and verify mesh overrides."""
import unreal as u
from pathlib import Path
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).parent
lib=u.EditorAssetLibrary
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
current=actors.get_all_level_actors()
for a in current:
    if a.get_actor_label().startswith('Phiale FX '):
        c=a.static_mesh_component
        u.log('Phiale | '+a.get_actor_label()+' '+str([m.get_name() for m in c.get_materials() if m])+' '+str(c.get_material(0)))
    elif a.get_actor_label().startswith('07___Atrium'):
        u.log('Phiale | Original slot '+str(a.static_mesh_component.get_material(12)))
if not lib.does_asset_exist('/Game/Phiale/PhialeCascade'):
    task=u.AssetImportTask()
    task.set_editor_property('filename',str(root/'Source/PhialeCascade.wav'))
    task.set_editor_property('automated',True)
    task.set_editor_property('save',True)
    task.set_editor_property('destination_path','/Game/Phiale')
    u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
wave=lib.load_asset('/Game/Phiale/PhialeCascade')
assert isinstance(wave,u.SoundWave)
wave.set_editor_property('looping',True)
assert lib.save_loaded_asset(wave,False)
for a in current:
    if a.get_actor_label()=='Phiale | Falling water':actors.destroy_actor(a)
sound=actors.spawn_actor_from_class(u.AmbientSound,u.Vector(-5336.87,-3532.4,165))
sound.set_actor_label('Phiale | Falling water')
comp=sound.get_component_by_class(u.AudioComponent)
comp.set_editor_property('sound',wave)
comp.set_editor_property('volume_multiplier',.52)
comp.set_editor_property('auto_activate',True)
settings=u.SoundAttenuationSettings()
settings.set_editor_property('attenuate',True)
settings.set_editor_property('spatialize',True)
settings.set_editor_property('attenuation_shape_extents',u.Vector(560,0,0))
settings.set_editor_property('falloff_distance',1950)
comp.set_editor_property('override_attenuation',True)
comp.set_editor_property('attenuation_overrides',settings)
assert levels.save_current_level()
u.log('Phiale | Audio saved')


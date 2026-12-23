"""Render the installed UE 5.9 assets in an unsaved, isolated Entry map."""
import math
import os
from pathlib import Path
import runpy
import time
import traceback

import unreal as u


cli = u.SystemLibrary.get_command_line().lower()
actors = u.get_editor_subsystem(u.EditorActorSubsystem)
world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
if ('-renderoffscreen' not in cli or '-executepythonscript=' not in cli or
        '-nullrhi' in cli or not world.get_path_name().startswith('/Engine/Maps/Entry.')):
    raise RuntimeError('Run with -ExecutePythonScript and -RenderOffscreen in /Engine/Maps/Entry')

project = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
kit = project / 'Checks' / 'RosetteUE'
os.environ.setdefault('REGIA_ROSETTE_DIR', str(kit / 'Delivery'))
os.environ['REGIA_ROSETTE_VERIFY'] = '1'
verify = runpy.run_path(str(Path(__file__).with_name('unreal_import.py')))
verify['main']()
load, check, edit, log = (verify[k] for k in ('load', 'check', 'set_properties', 'log'))
out = Path(os.getenv('REGIA_ROSETTE_RENDERS', kit / 'Unreal')).resolve()
out.mkdir(parents=True, exist_ok=False)

models = {k: load('SM_Rosette_' + k) for k in ('Regia', 'Reference')}
errors = list(u.MaterialEditingLibrary.recompile_material(load('M_Rosette')))
check(not errors, errors)
log('Material compiled')
V = u.Vector


def spawn(kind, pos, rotation=u.Rotator()):
    obj = actors.spawn_actor_from_class(kind, pos, rotation, transient=True)
    check(obj, kind)
    return obj


def look(pos, target, roll=0):
    rotation = u.MathLibrary.find_look_at_rotation(pos, target)
    rotation.roll = roll
    return rotation


def still(mesh, pos=V(), rot=u.Rotator()):
    actor = spawn(u.StaticMeshActor, pos, rot)
    part = actor.static_mesh_component
    part.set_mobility(u.ComponentMobility.MOVABLE)
    part.set_static_mesh(mesh)
    return actor


def panel(pos, focus, width, height, power, kelvin, shadows=False):
    lamp = spawn(u.RectLight, V(*pos), look(V(*pos), V(*focus)))
    light = lamp.get_component_by_class(u.RectLightComponent)
    light.set_mobility(u.ComponentMobility.MOVABLE)
    edit(light, source_width=width, source_height=height, attenuation_radius=640.,
         use_temperature=True, temperature=kelvin)
    light.set_cast_shadows(shadows)
    light.set_intensity(power)
    return lamp


blade = still(models['Reference'])
item = blade.static_mesh_component
item.set_forced_lod_model(1)
slab = still(u.load_asset('/Engine/BasicShapes/Plane'), V(-1.98, 0, 31), u.Rotator(pitch=-90))
slab.set_actor_scale3d(V(12., 12., 12.))
base = slab.static_mesh_component.create_dynamic_material_instance(
    0, u.load_asset('/Engine/BasicShapes/BasicShapeMaterial'))
base.set_vector_parameter_value('Color', u.LinearColor(.15, .135, .118, 1))

sky = spawn(u.SkyLight, V(0, 0, 110))
fill = sky.get_component_by_class(u.SkyLightComponent)
fill.set_mobility(u.ComponentMobility.MOVABLE)
edit(fill, source_type=u.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP,
     cubemap=u.load_asset('/Engine/EditorMaterials/AssetViewer/EpicQuadPanorama_CC+EV1'))
fill.set_intensity(2.5)
fill.recapture_sky()
lights = [
    panel((65, 81, 30), (0, 0, 29), 68., 210., 20., 5450., True),
    panel((40, -87, 30), (0, 0, 25), 40., 235., 14., 7400.),
    panel((126, -11, 77), (0, 0, 42), 31., 265., 9., 6000.),
    panel((30, 33, -63), (0, 0, -16), 47., 15., 1.9, 4800.)]

camera = spawn(u.SceneCapture2D, V(150., 0, 30.))
capture = camera.get_component_by_class(u.SceneCaptureComponent2D)
target = u.RenderingLibrary.create_render_target2d(
    world, 2048, 1366, u.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
post = capture.get_editor_property('post_process_settings')
edit(post, override_auto_exposure_method=True, auto_exposure_method=u.AutoExposureMethod.AEM_MANUAL,
     override_auto_exposure_bias=True, auto_exposure_bias=-4.35,
     override_auto_exposure_apply_physical_camera_exposure=True,
     auto_exposure_apply_physical_camera_exposure=False,
     override_vignette_intensity=True, vignette_intensity=.24,
     override_bloom_intensity=True, bloom_intensity=.015)
edit(capture, texture_target=target, capture_every_frame=False, capture_on_movement=False,
     capture_source=u.SceneCaptureSource.SCS_FINAL_COLOR_LDR, post_process_settings=post,
     always_persist_rendering_state=True)
if hasattr(u.AutomationLibrary, 'finish_loading_assets'):
    u.AutomationLibrary.finish_loading_assets()

# Along the blade in cm, camera distance, field width, direction, roll.
# The forced LOD property uses 1 for LOD0 and 0 for automatic selection.
hilt = (1.3, 86., 51., (.92, -.34, -.72), -123.)
shots = [
    ('Reference', 'Hilt', 1, hilt),
    ('Regia', 'Hilt', 1, (-7., 111., 62.5, (.92, -.34, -.72), -123.)),
    ('Regia', 'Full', 1, (33.575, 268., 156., (1., 0, 0), -90.)),
    ('Reference', 'Full', 1, (41.7, 232., 139., (1., 0, 0), -90.)),
    ('Regia', 'FromPommel', 1, (22., 210., 146., (1., -.21, -.75), -62.)),
    ('Reference', 'Rosette', 1, (-17.5, 38., 14., (1., .25, -.39), -120.)),
    ('Reference', 'LOD1', 2, hilt),
    ('Reference', 'LOD2', 3, hilt),
    ('Regia', 'FromPoint', 1, (42., 193., 137., (.93, -.28, .78), -119.)),
    ('Regia', 'Comparison', 1, (33.575, 360., 158., (1., 0, 0), -90.))]


def position(variant, label, lod, params):
    centre, distance, span, direction, roll = params
    if label == 'Comparison':
        # Last view only. Line up the two right palms and blade tips.
        blade.set_actor_location(V(0, -19., 0), False, True)
        other = still(models['Reference'], V(0, 19., 0))
        other.static_mesh_component.set_forced_lod_model(1)
    item.set_static_mesh(models[variant])
    item.set_forced_lod_model(lod)
    focus = V(0, 0, centre)
    norm = math.hypot(*direction)
    pos = focus + V(*(x * distance / norm for x in direction))
    camera.set_actor_location_and_rotation(pos, look(pos, focus, roll), False, True)
    capture.set_editor_property('fov_angle', math.degrees(2 * math.atan(.5 * span / distance)))


index = step = 0
stamp = time.monotonic()


def tick(delta):
    global stamp, index, step
    done = False
    try:
        # Allow shaders and light probes to settle, then accumulate three frames per view.
        if time.monotonic() - stamp < (8. if step == index == 0 else .7):
            return
        shot = shots[index]
        if step == 0:
            position(*shot)
        if step < 3:
            capture.capture_scene()
            step += 1
        else:
            path = out / ('-'.join(shot[:2]) + '.png')
            u.RenderingLibrary.export_render_target(world, target, str(out), path.name)
            check(path.stat().st_size > 0, path)
            log('STILL ' + str(path))
            step = 0
            index += 1
        stamp = time.monotonic()
        if index == len(shots):
            done = True
            log('RENDER SUCCESS')
    except Exception:
        done = True
        u.log_error(traceback.format_exc())
    if done:
        u.unregister_slate_post_tick_callback(handle)
        u.EditorPythonScripting.set_keep_python_script_alive(False)


handle = u.register_slate_post_tick_callback(tick)
u.EditorPythonScripting.set_keep_python_script_alive(True)

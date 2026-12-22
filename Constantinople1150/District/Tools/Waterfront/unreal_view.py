"""Check a saved development actor in the editor's empty Entry world."""
from pathlib import Path
import json
import os
import math
import time
import traceback
import unreal as u


label=os.environ['REGIA_PASS']
dest='/Game/WaterfrontDev/'+label
folder=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Saved'/'Waterfront'/os.environ.get('REGIA_VIEW',label)
folder.mkdir(parents=True,exist_ok=True)
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
lib=u.EditorAssetLibrary
V=u.Vector
render=u.RenderingLibrary
unused=[]
poses={}
def log(*args):
    u.log('WATERFRONT '+' '.join(map(str,args)))


def look(a,b):
    return u.MathLibrary.find_look_at_rotation(V(*a),V(*b))


def spawn(cls,pos,rotation=None):
    actor=actors.spawn_actor_from_class(cls,V(*pos),rotation or u.Rotator(),transient=True)
    unused.append(actor)
    return actor


def inspect():
    log('World',world.get_name())
    cls=lib.load_blueprint_class(dest+'/BP_Waterfront')
    hero=spawn(cls,(0.,0.,0.))
    body=hero.get_component_by_class(u.SkeletalMeshComponent)
    log('Body',body.get_name(),body.get_num_bones(),body.get_num_materials(),body.get_animation_mode())
    for i in range(body.get_num_materials()):
        surface=body.get_material(i)
        log('Slot',i,surface.get_name() if surface else 'missing')
        if not surface or not surface.get_path_name().startswith(dest+'/Materials/'):
            raise RuntimeError('Unassigned material '+str(i))
    log('Body bounds',u.SystemLibrary.get_component_bounds(body))
    hair=hero.get_components_by_class(u.GroomComponent)
    for h in hair:
        log('Groom',h.get_name(),h.get_attach_parent().get_name(),h.get_editor_property('groom_asset').get_name(),
            h.get_editor_property('binding_asset').get_name(),h.get_material(0).get_name())
        if h.get_attach_parent()!=body or not h.get_editor_property('binding_asset') or not h.get_material(0):
            raise RuntimeError('Invalid groom '+h.get_name())
    if body.get_num_bones()!=65 or len(hair)!=8:
        raise RuntimeError('Incomplete actor')
    body.set_update_animation_in_editor(True)
    body.set_editor_property('visibility_based_anim_tick_option',u.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
    return hero,body,hair


def light(pos,target,intensity,hue):
    obj=spawn(u.DirectionalLight,pos,look(pos,target))
    lamp=obj.get_component_by_class(u.DirectionalLightComponent)
    lamp.set_mobility(u.ComponentMobility.MOVABLE)
    lamp.set_intensity(intensity)
    lamp.set_light_color(u.LinearColor(*hue,1.))
    lamp.set_editor_property('light_source_angle',4.)
    return lamp


def setup():
    backdrop=None
    for line in ['r.HairStrands.Visibility.MSAA.SamplePerPixel 8',
                 'r.AntiAliasingMethod 2','r.TemporalAACurrentFrameWeight 0.076',
                 'r.TemporalAASamples 16','r.MotionBlurQuality 0','r.BloomQuality 0']:
        u.SystemLibrary.execute_console_command(world,line)
    for pos,scale in [((0.,190.,165.),(20.,.1,15.)),((0.,0.,-5.7),(20.,20.,.1))]:
        shell=spawn(u.StaticMeshActor,pos)
        if pos[1]>0.:
            backdrop=shell
        m=shell.get_component_by_class(u.StaticMeshComponent)
        m.set_mobility(u.ComponentMobility.MOVABLE)
        m.set_static_mesh(lib.load_asset('/Engine/BasicShapes/Cube'))
        m.set_cast_shadow(False)
        shell.set_actor_scale3d(V(*scale))
        wall=m.create_dynamic_material_instance(0,lib.load_asset('/Engine/BasicShapes/BasicShapeMaterial'))
        wall.set_vector_parameter_value('Color',u.LinearColor(.142,.123,.094,1.))
    target=(0.,0.,150.)
    rig=[]
    for pos,power,hue,shadows in [((104.,-176.,224.),1.27,(1.,.994,.972),True),
                                  ((-145.,-173.,175.),.97,(.86,.921,1.),False),
                                  ((-58.,189.,251.),1.32,(1.,.925,.861),True)]:
        lamp=light(pos,target,power,hue)
        lamp.set_cast_shadows(shadows)
        rig.append((lamp.get_owner(),look(pos,target),look((-pos[0],-pos[1],pos[2]),target)))
    location=(8.,-115.,181.)
    softbox=spawn(u.RectLight,location,look(location,(0.,-12.,162.)))
    glow=softbox.get_component_by_class(u.RectLightComponent)
    glow.set_mobility(u.ComponentMobility.MOVABLE)
    glow.set_editor_property('intensity_units',u.LightUnits.CANDELAS)
    glow.set_editor_properties(dict(source_width=14.,source_height=15.,attenuation_radius=311.,specular_scale=4.))
    glow.set_cast_shadows(False)
    glow.set_intensity(.42)
    cap=spawn(u.SceneCapture2D,(0.,-124.,162.))
    comp=cap.get_component_by_class(u.SceneCaptureComponent2D)
    rt=render.create_render_target2d(world,1152,1536,u.TextureRenderTargetFormat.RTF_RGBA8)
    rt.set_editor_property('target_gamma',2.2)
    comp.set_editor_properties(dict(capture_every_frame=False,capture_on_movement=False,
        always_persist_rendering_state=True,capture_source=u.SceneCaptureSource.SCS_FINAL_COLOR_LDR,
        texture_target=rt,fov_angle=12.7))
    pp=comp.get_editor_property('post_process_settings')
    pp.set_editor_properties(dict(override_auto_exposure_min_brightness=True,
        auto_exposure_min_brightness=1.,override_auto_exposure_max_brightness=True,
        auto_exposure_max_brightness=1.,override_motion_blur_amount=True,motion_blur_amount=0.))
    comp.set_editor_property('post_process_settings',pp)
    temporal=u.EngineShowFlagsSetting()
    temporal.set_editor_properties(dict(show_flag_name='TemporalAA',enabled=True))
    comp.set_editor_property('show_flag_settings',[temporal])
    # Keep the key and fill on the same side of the lens on each
    # turnaround. A fixed front fill backlights the nape through the head.
    def turn(rear):
        backdrop.set_actor_location(V(0.,-190. if rear else 190.,165.),False,True)
        for source,front,back in rig:
            source.set_actor_rotation(back if rear else front,False)
        glow.set_intensity(0. if rear else .42)
    return cap,comp,rt,turn


hero,body,hair=inspect()
cap,comp,rt,turn=setup()
clips={k:lib.load_asset(dest+'/'+k) for k in ('Idle','Walk','Portrait')}
for channel in ('Blink_L','Blink_R'):
    value=u.AnimationLibrary.get_float_value_at_time(clips['Idle'],channel,94./60.)
    if abs(value-1.)>.001:
        raise RuntimeError('Missing blink '+channel)
shots=[('Front',(0.,-115.,162.),(0.,-9.,161.64),12.4),
       ('Eye',(1.,-68.,163.5),(1.,-13.6,162.8),10.86),
       ('Quarter',(61.,-96.,163.),(0.,-7.,161.4),13.4),
       ('Full',(61.,-614.,98.),(0.,-3.,87.),14.1),
       ('Blink',(0.,-115.,162.),(0.,-9.,161.64),12.4),
       ('Stride',(376.,-472.,98.),(0.,-3.,87.),14.1),
       ('Return',(376.,-472.,98.),(0.,-3.,87.),14.1)]
if os.environ.get('REGIA_BODY_VIEWS')=='1':
    # Portrait and action shots retain their established framing. Keep a
    # separate set of close cameras for the actual imported garment slots.
    shots.extend([('Back',(0.,613.,98.),(0.,-3.,87.),14.1),
                  ('Belt',(105.,-202.,102.),(8.,-14.,97.),12.3),
                  ('Sleeve',(247.,-151.,124.),(21.,-6.,120.),12.1),
                  ('Hand',(111.,-68.,89.),(28.,-8.,85.),12.5),
                  ('BeltStride',(105.,-202.,102.),(8.,-14.,97.),12.3),
                  ('BackWalk',(-127.,599.,98.),(0.,-3.,87.),14.1),
                  ('Footwear',(117.,-199.,47.),(0.,-6.,20.),12.1)])
motion={'Blink':('Idle',94./60.),'Stride':('Walk',5./60.),'Return':('Walk',37./60.),
        'BeltStride':('Walk',5./60.),'BackWalk':('Walk',37./60.)}
clock=time.monotonic()
ticks=0
started=False
def tick(dt):
    global ticks,started
    try:
        ticks+=1
        if ticks==1 and not started:
            log('First tick')
            u.SystemLibrary.execute_console_command(world,'AssetCompilingManager.FinishAllCompilation')
        if not started:
            if time.monotonic()-clock<14. or ticks<62:
                return
            ticks=0
            started=True
        if ticks%30==0:
            if not shots:
                if math.dist(poses['Stride']['hand_l'],poses['Return']['hand_l'])<3.:
                    raise RuntimeError('Hand did not move on walk')
                (folder/'poses.json').write_text(json.dumps(poses,indent=2),'utf8')
                log('DONE saved viewport',label)
                finish()
                return
            name,pos,pivot,fov=shots[0]
            turn(name.startswith('Back'))
            take,sec=motion.get(name,('Portrait',0.))
            body.set_animation(clips[take])
            body.set_position(sec,False)
            body.stop()
            # Off-screen Entry has no realtime editor viewport. Request
            # evaluation of the single-node instance and bone refresh now.
            body.override_animation_data(clips[take],False,False,sec,0.)
            cap.set_actor_location_and_rotation(V(*pos),look(pos,pivot),False,True)
            comp.set_editor_property('fov_angle',fov)
        if ticks%30<=25:
            comp.capture_scene()
        elif ticks%30==26 and shots:
            name=shots.pop(0)[0]
            pose=poses[name]={}
            for bone in ('head','hand_l','foot_l','foot_r'):
                p=body.get_socket_location(bone)
                pose[bone]=[round(a,4) for a in [p.x,p.y,p.z]]
            log('Pose',name,pose['hand_l'],body.get_position())
            render.export_render_target(world,rt,str(folder),name+'.png')
            log('Captured',name)
    except Exception:
        u.log_error(traceback.format_exc())
        finish()


def finish():
    u.unregister_slate_post_tick_callback(hook)
    for obj in reversed(unused):
        actors.destroy_actor(obj)
    u.EditorPythonScripting.set_keep_python_script_alive(False)


u.EditorPythonScripting.set_keep_python_script_alive(True)
hook=u.register_slate_post_tick_callback(tick)

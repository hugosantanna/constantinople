"""Session-only Blender tools. No startup scripts, preferences or handlers."""
import bpy
import json
import math
from pathlib import Path
import numpy as np
from mathutils import Matrix,Vector
from bpy.props import StringProperty, FloatProperty

MATCHED=(('ProfileLeft','Left profile'),('ThreeQuarterLeft','Left ¾'),('Front','Front'),
         ('ThreeQuarterRight','Right ¾'),('ProfileRight','Right profile'))
EXTRA=('Glance','Detail','Quay','Study','Bust','Reverse','Nape','Stitches','Belt','Hand',
       'Full','Dress','Side','Back','Sleeve','Footwear','Knuckles','Palm')
REST=('Knuckles','Palm')
BODY={'Full':'Front','Side':'Side','Back':'Back'}
LABELS={'Ala_width':'Nostril width','Tip':'Nose tip','Bridge':'Nose bridge','Cheek':'Cheek volume',
        'Furrow':'Brow furrow','Lip_fullness':'Lip volume','Lower_lip':'Lower lip',
        'Temple':'Temple width','Blink_L':'Left eyelid','Blink_R':'Right eyelid'}


def spaces():
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                yield area.spaces.active


def prepare(scene,source):
    """Bake the aligned sources into the cameras and set up a clean viewport."""
    for name in [*dict(MATCHED),*BODY]:
        data=bpy.data.objects[name].data
        member='Body/'+BODY[name] if name in BODY else name
        photo=bpy.data.images.load(str(source/(member+'.png')),check_existing=False)
        photo.name='Study '+member.replace('/',' ')
        photo.pack()
        photo.filepath='//References/'+member+'.png'
        pic=data.background_images.new()
        pic.image=photo
        pic.display_depth='FRONT'
        pic.alpha=.5
        pic.frame_method='FIT'
        if name in BODY:
            pic.scale=.964  # approximate silhouette only
        data.show_background_images=False
    scene['study']='Waterfront 1150 · development'
    scene['use']='Run the local review launcher to enable the Portrait tab. N toggles the sidebar.'
    scene.render.filepath='//Renders/Waterfront_'
    for space in spaces():
        space.region_3d.view_perspective='CAMERA'
        space.region_3d.view_camera_zoom=-15.
        space.region_3d.view_location=(0.,.091,1.61)
        space.region_3d.view_distance=.42
        space.overlay.show_overlays=False
        space.overlay.show_extras=False
        space.shading.type='SOLID'
        space.shading.color_type='MATERIAL'
        space.shading.show_cavity=True
        space.shading.cavity_type='WORLD'
        space.clip_start=.002
        space.clip_end=240.
    for cam in bpy.data.cameras:
        cam.show_passepartout=True
        cam.passepartout_alpha=.971
    for name,color in [('Homespun',(.24,.049,.032)),('Brocade',(.63,.376,.17)),('Cobbler',(.098,.05,.031)),
                       ('Hose',(.089,.058,.038)),('Linen',(.62,.491,.378)),
                       ('CopperThin',(.378,.176,.062)),('Cornea',(.093,.035,.007))]:
        if name in bpy.data.materials:
            bpy.data.materials[name].diffuse_color=(*color,1)
    bpy.ops.object.select_all(action='DESELECT')
    face=bpy.data.objects['Waterfront']
    bpy.context.view_layer.objects.active=face
    face.select_set(True)


def overlay(scene,context):
    for name in [*dict(MATCHED),*BODY]:
        camera=bpy.data.objects.get(name)
        if not camera or not camera.data.background_images:
            continue
        cam=camera.data
        cam.background_images[0].alpha=scene.waterfront_overlay
        cam.show_background_images=scene.waterfront_overlay>0.
    if context.screen:
        for area in context.screen.areas:
            if area.type=='VIEW_3D':
                space=area.spaces.active
                space.overlay.show_overlays=scene.waterfront_overlay>0.
                space.overlay.show_outline_selected=False
                space.overlay.show_object_origins=False
                space.overlay.show_cursor=False
                space.overlay.show_text=False
                space.overlay.show_floor=False
                space.overlay.show_axis_x=False
                space.overlay.show_axis_y=False
                space.overlay.show_bones=False
                area.tag_redraw()


def camera_pose(name):
    bpy.data.objects['Motion'].data.pose_position='REST' if name in REST else 'POSE'


def select_camera(scene,name):
    obj=bpy.data.objects.get(name)
    if not obj or obj.type!='CAMERA':
        raise ValueError(name)
    camera_pose(name)
    scene.camera=obj
    if scene.get('lighting')=='Photo':
        light_position(scene,'Photo')
    for space in spaces():
        space.camera=obj
        space.region_3d.view_perspective='CAMERA'
    if not bpy.app.background:
        fit_view(bpy.context)


def fit_view(context):
    for area in context.screen.areas:
        if area.type!='VIEW_3D':
            continue
        window=next(r for r in area.regions if r.type=='WINDOW')
        tools=next(r for r in area.regions if r.type=='TOOLS')
        side=next(r for r in area.regions if r.type=='UI')
        view=area.spaces.active.region_3d
        aspect=context.scene.render.resolution_x/context.scene.render.resolution_y
        width=max(window.width,window.height)
        h=min(.93*window.height,.94*(window.width-side.width-tools.width)/aspect)
        factor=max(.08,1.235*h/width)
        view.view_camera_zoom=50.*((4.*factor)**.5-2.**.5)
        view.view_camera_offset=((side.width-tools.width)/max(4.55*h,1.),0.)


def open_study():
    # Wait for the first layout pass so the category list and region sizes
    # have been populated. Leave the user's startup file untouched.
    context=bpy.context
    for area in context.screen.areas:
        if area.type=='VIEW_3D':
            region=next(r for r in area.regions if r.type=='UI')
            if hasattr(region,'active_panel_category'):
                with context.temp_override(area=area,region=region):
                    region.active_panel_category='Portrait'
            area.tag_redraw()
    select_camera(context.scene,context.scene.camera.name)


def street_takes(scene,folder):
    """Add fitted player previews in memory. Leave the approved file on disk intact."""
    path=folder/'street.npz'
    if not path.is_file() or 'Motion' not in scene.objects:
        return
    ranges=json.loads(scene['ranges'])
    if 'Street run' in ranges:
        return
    rig=scene.objects['Motion']
    names=json.loads((folder/'body.json').read_text('utf8'))['bones']
    if set(names)!=set(rig.pose.bones.keys()):
        raise ValueError('The gait needs the matching 65-joint body')
    tracks=(('Street idle','Idle',5.8,105),('Street walk','Walk',.83,48),
            ('Jog','Pace50',.69,48),('Street run','Run',.548,48))
    start=scene.frame_end+2
    frames=[]
    samples=[]
    with np.load(path) as data:
        for label,key,seconds,count in tracks:
            take_data=data[key]
            if take_data.shape!=(count,len(names),7) or not np.isfinite(take_data).all():
                raise ValueError('Stale street take '+key)
            length=round(scene.render.fps*seconds/scene.render.fps_base)
            ranges[label]=[start,start+length-1]
            frames.extend(np.linspace(start,start+length,count+1))
            samples.append(take_data[np.arange(count+1)%count])
            start+=length+1
    poses=np.concatenate(samples)
    anim=rig.animation_data
    bag=anim.action.layers[0].strips[0].channelbag(anim.action_slot)
    for i,name in enumerate(names):
        bone=rig.pose.bones[name]
        joint=bone.bone
        bind=joint.head_local.copy()
        if joint.parent:
            bind-=joint.parent.head_local
        q=poses[:,i][:,[3,0,1,2]]
        pos=poses[:,i,4:]*.01-np.asarray(bind)
        if name.startswith(('globe_','lid_')):
            q[:]=(1.,0.,0.,0.)
            pos[:]=0.
        changes=np.sum(q[1:]*q[:-1],axis=1)<0.
        q[1:]*=np.cumprod(np.where(changes,-1.,1.))[:,None]
        for field,values in [('rotation_quaternion',q),('location',pos)]:
            for axis,column in enumerate(values.T):
                curve=bag.fcurves.find(bone.path_from_id(field),index=axis)
                if curve is None:
                    rest=getattr(bone,field)[axis]
                    if np.max(np.abs(column-rest))<1.e-7:
                        continue
                    curve=bag.fcurves.new(bone.path_from_id(field),index=axis,group_name=name)
                    curve.keyframe_points.insert(scene.frame_end+1,rest).interpolation='LINEAR'
                points=curve.keyframe_points
                offset=len(points)
                points.add(len(frames))
                for j,(frame,value) in enumerate(zip(frames,column)):
                    points[offset+j].co=(frame,value)
                    points[offset+j].interpolation='LINEAR'
                curve.update()
    for label,_,_,_ in tracks:
        scene.timeline_markers.new(label,frame=ranges[label][0])
    scene.frame_end=start-2
    scene['ranges']=json.dumps(ranges)
    scene.frame_set(scene.frame_current)


def take(scene,name):
    if scene.camera and scene.camera.name in REST:
        select_camera(scene,'Hand')
    first,last=json.loads(scene['ranges'])[name]
    scene.use_preview_range=True
    scene.frame_preview_end=scene.frame_end
    scene.frame_preview_start=first
    scene.frame_preview_end=last
    scene.frame_set(first)


def light_position(scene,mode):
    """Move the real window for matching shots. Other views use fixed light."""
    pivot=Vector(scene.get('portrait_pivot',(0.,.12832543,1.63566568)))
    pos=scene.camera.location-pivot
    azimuth=0.
    if mode=='Photo' and scene.camera.name in dict(MATCHED):
        azimuth=-.835*math.atan2(pos.x,pos.y)
    angle=azimuth-scene.get('window_angle',0.)
    transform=Matrix.Translation(pivot)@Matrix.Rotation(angle,4,'Z')@Matrix.Translation(-pivot)
    if abs(angle)>.000001:
        for ob in scene.objects:
            if ob.name in ('Doorway','Bounce','Courtyard','Eye light') or ob.name.startswith('Window pane'):
                ob.matrix_world=transform@ob.matrix_world
    scene['lighting']=mode
    scene['window_angle']=azimuth


def light(scene,mode):
    light_position(scene,mode)
    for obj,values in [('Doorway',(55.,17.,48.)),('Bounce',(25.,64.,31.)),
                       ('Courtyard',(17.,29.,17.)),('Eye light',(3.8,2.8,2.97))]:
        bpy.data.objects[obj].data.energy=values[('Window','Evening','Photo').index(mode)]


class WATERFRONT_OT_camera(bpy.types.Operator):
    bl_idname='waterfront.camera'
    bl_label='View this camera'
    name:StringProperty()

    def execute(self,context):
        select_camera(context.scene,self.name)
        return {'FINISHED'}


class WATERFRONT_OT_take(bpy.types.Operator):
    bl_idname='waterfront.take'
    bl_label='Preview motion range'
    name:StringProperty()

    def execute(self,context):
        scene=context.scene
        if context.screen and context.screen.is_animation_playing:
            bpy.ops.screen.animation_cancel(restore_frame=False)
        take(scene,self.name)
        if self.name!='Portrait':
            scene.waterfront_overlay=0.
            if self.name=='Walk':
                select_camera(scene,'Full')
            elif scene.camera.name in ('Detail','Hand','Belt','Stitches'):
                select_camera(scene,'Bust')
        return {'FINISHED'}


class WATERFRONT_OT_reset(bpy.types.Operator):
    bl_idname='waterfront.reset'
    bl_label='Reset to fitted face'
    bl_options={'REGISTER','UNDO'}

    def execute(self,context):
        take(context.scene,'Portrait')
        blocks=bpy.data.objects['Waterfront'].data.shape_keys.key_blocks
        for name in LABELS:
            blocks[name].value=0.
        context.scene.waterfront_overlay=0.
        return {'FINISHED'}


class WATERFRONT_OT_light(bpy.types.Operator):
    bl_idname='waterfront.light'
    bl_label='Change lighting'
    bl_options={'REGISTER','UNDO'}
    name:StringProperty()

    def execute(self,context):
        light(context.scene,self.name)
        return {'FINISHED'}


TONES=(('Homespun','Wool'),('Cobbler','Leather'),('Hose','Hose'))


def tone_property(name,label):
    key='tone_'+name
    def apply(scene,context):
        ob=bpy.data.objects.get(name)
        if ob is None or ob.type!='MESH' or ob.mode!='OBJECT':
            return
        tint=ob.data.color_attributes.get('Tint')
        if tint is None:
            return
        level=getattr(scene,key)
        factor=level/ob.get('pattern_brightness',1.)
        colours=np.empty((len(tint.data),4),'f')
        tint.data.foreach_get('color',colours.ravel())
        colours[:,:3]*=factor
        tint.data.foreach_set('color',colours.ravel())
        ob.data.update()
        ob['pattern_brightness']=level
        material=ob.active_material
        c=material.diffuse_color
        material.diffuse_color=(*[x*factor for x in c[:3]],c[3])
    return FloatProperty(name=label,description='Multiply the pattern brightness, keeping its dye hue',
                         min=.58,max=1.42,default=1.,update=apply,options=set())


class WATERFRONT_OT_colour(bpy.types.Operator):
    bl_idname='waterfront.colour'
    bl_label='Reset garment tones'
    bl_options={'REGISTER','UNDO'}

    def execute(self,context):
        for name,_ in TONES:
            setattr(context.scene,'tone_'+name,1.)
        return {'FINISHED'}


class WATERFRONT_PT_study(bpy.types.Panel):
    bl_label='Waterfront · 1150'
    bl_idname='WATERFRONT_PT_study'
    bl_space_type='VIEW_3D'
    bl_region_type='UI'
    bl_category='Portrait'

    @classmethod
    def poll(cls,context):
        return 'study' in context.scene and 'Waterfront' in bpy.data.objects

    def draw(self,context):
        layout=self.layout
        scene=context.scene
        layout.label(text='Matched cameras',icon='CAMERA_DATA')
        col=layout.column(align=True)
        for pair in [(2,),(1,3),(0,4)]:
            row=col.row(align=True)
            for idx in pair:
                name,caption=MATCHED[idx]
                row.operator('waterfront.camera',text=caption,depress=scene.camera==bpy.data.objects[name]).name=name
        split=layout.column(align=True)
        split.enabled=scene.camera is not None and bool(scene.camera.data.background_images)
        split.prop(scene,'waterfront_overlay',text='Reference',slider=True)
        if scene.waterfront_overlay>.0 and scene.frame_current>60:
            layout.label(text='Compare in Portrait pose',icon='INFO')
        layout.separator()
        layout.label(text='Orbit and details')
        grid=layout.grid_flow(row_major=True,columns=3,even_columns=True,align=True)
        for name in EXTRA:
            if name not in bpy.data.objects:
                continue
            grid.operator('waterfront.camera',text=name,depress=scene.camera==bpy.data.objects[name]).name=name
        layout.separator()
        row=layout.row(align=True)
        row.prop_enum(context.space_data.shading,'type','SOLID',text='Form')
        row.prop_enum(context.space_data.shading,'type','RENDERED',text='Cycles')
        row.operator('render.render',text='Still',icon='RENDER_STILL')
        row=layout.row(align=True)
        for mode,label in [('Photo','Photo'),('Window','Fixed'),('Evening','Side')]:
            row.operator('waterfront.light',text=label,depress=scene.get('lighting','Window')==mode).name=mode
        if scene.camera and scene.camera.name in BODY:
            layout.label(text='Approximate silhouette',icon='INFO')
        if scene.camera and scene.camera.name in REST:
            layout.label(text='Open hand · choose a take to pose',icon='INFO')
        if 'Hose' in bpy.data.objects:
            box=layout.column(align=True)
            box.enabled=context.mode=='OBJECT'
            for name,label in TONES:
                box.prop(scene,'tone_'+name,slider=True)
            box.operator('waterfront.colour',icon='LOOP_BACK')
        layout.label(text='Motion',icon='ARMATURE_DATA')
        row=layout.row(align=True)
        for name,(first,last) in json.loads(scene['ranges']).items():
            if name=='Street idle':
                layout.label(text='Game motion',icon='ACTION')
                row=layout.row(align=True)
            row.operator('waterfront.take',text=name.removeprefix('Street '),depress=scene.frame_preview_start==first).name=name
        row=layout.row(align=True)
        row.operator('screen.animation_play',text='',icon='PAUSE' if context.screen.is_animation_playing else 'PLAY')
        row.prop(scene,'frame_current',text='Frame')
        layout.separator()
        layout.label(text='Face',icon='SHAPEKEY_DATA')
        keys=bpy.data.objects['Waterfront'].data.shape_keys.key_blocks
        col=layout.column(align=True)
        for name,caption in LABELS.items():
            col.prop(keys[name],'value',text=caption,slider=True)
        layout.operator('waterfront.reset',icon='LOOP_BACK')
        layout.label(text='Save a copy for variations',icon='FILE_BLEND')


CLASSES=(WATERFRONT_OT_camera,WATERFRONT_OT_take,WATERFRONT_OT_reset,WATERFRONT_OT_light,WATERFRONT_OT_colour,WATERFRONT_PT_study)


def register():
    if 'study' not in bpy.context.scene:
        raise RuntimeError('Open a packed Waterfront study first')
    for cls in CLASSES:
        bpy.utils.register_class(cls)
    for name,label in TONES:
        setattr(bpy.types.Scene,'tone_'+name,tone_property(name,label))
    bpy.types.Scene.waterfront_overlay=FloatProperty(name='Reference',min=0.,max=1.,default=0.,
        description='Place the matching photo over this camera in the viewport',update=overlay)
    if not bpy.app.background:
        context=bpy.context
        context.preferences.view.show_splash=False
        context.preferences.use_preferences_save=False
        for area in context.screen.areas:
            if area.type=='VIEW_3D':
                space=area.spaces.active
                space.show_region_ui=True
        bpy.app.timers.register(open_study,first_interval=.75)
        scene=context.scene
        scene.cycles.preview_samples=20
        scene.cycles.use_preview_denoising=True
        prefs=context.preferences.addons['cycles'].preferences
        try:
            support=any(t[0]=='OPTIX' for t in prefs.get_device_types(context))
        except (AttributeError,TypeError):
            support=False
        if support:
            prefs.compute_device_type='OPTIX'
            prefs.refresh_devices()
            if any(d.type=='OPTIX' for d in prefs.devices):
                for d in prefs.devices:
                    d.use=d.type=='OPTIX'
                scene.cycles.device='GPU'


def unregister():
    for name,_ in TONES:
        delattr(bpy.types.Scene,'tone_'+name)
    del bpy.types.Scene.waterfront_overlay
    for cls in reversed(CLASSES):
        bpy.utils.unregister_class(cls)


if __name__=='__main__':
    register()
    street_takes(bpy.context.scene,Path(bpy.data.filepath).parent/'Inputs')

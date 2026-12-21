"""Export the opened Waterfront scene from a disposable background process.

Keep the .blend as the master. FBX carries the body, skin and eyes. Export
each group of curves as a static Alembic groom in the same bind pose.
"""
import hashlib
import json
from pathlib import Path
import sys
import bpy
import numpy as np
from mathutils import Matrix


def select(objects):
    bpy.ops.object.select_all(action='DESELECT')
    for obj in objects:
        obj.hide_set(False)
        obj.select_set(True)
    bpy.context.view_layer.objects.active=objects[0]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def face_motion(head,ranges,fps):
    """Sample animated shape keys before rest-mesh subdivision drops actions."""
    keys=head.data.shape_keys
    anim=keys.animation_data
    if not anim or not anim.action:
        return {}
    motion={}
    names={k.path_from_id('value'):k.name for k in keys.key_blocks}
    for layer in anim.action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                if bag.slot_handle!=anim.action_slot_handle:
                    continue
                for curve in bag.fcurves:
                    if curve.data_path not in names:
                        continue
                    for take,(first,last) in ranges.items():
                        values=[float(curve.evaluate(f)) for f in range(first,last+2)]
                        active={j for i,v in enumerate(values) if abs(v)>.000001
                                for j in (i-1,i,i+1) if 0<=j<len(values)}
                        if active:
                            motion.setdefault(take,{})[names[curve.data_path]]=[
                                (i/fps,values[i]) for i in sorted(active|{0,len(values)-1})]
    return motion


def subdivide(obj):
    """Bake the same topology on every expression before writing FBX.

    Enabling FBX's general modifier switch drops the morphs. Evaluate each
    relative shape with the armature in rest pose and restore its deltas on
    the subdivided cage instead. Only the disposable export copy is changed.
    """
    modifiers=[m for m in obj.modifiers if m.type=='SUBSURF']
    if not modifiers:
        return
    for mod in modifiers:
        mod.render_levels=mod.levels=1
    keys=obj.data.shape_keys
    if keys:
        keys.animation_data_clear()
        for k in keys.key_blocks:
            k.value=0.
    def evaluated():
        dg=bpy.context.evaluated_depsgraph_get()
        dg.update()
        return dg,obj.evaluated_get(dg)
    dg,base=evaluated()
    data=bpy.data.meshes.new_from_object(base,preserve_all_data_layers=True,depsgraph=dg)
    coords={}
    if keys:
        for k in list(keys.key_blocks)[1:]:
            k.value=1.
            p=np.empty((len(data.vertices),3),'f')
            evaluated()[1].data.vertices.foreach_get('co',p.ravel())
            coords[k.name]=p
            k.value=0.
    for mod in modifiers:
        obj.modifiers.remove(mod)
    obj.data=data
    if coords:
        obj.shape_key_add(name='Basis',from_mix=False)
        for name,p in coords.items():
            key=obj.shape_key_add(name=name,from_mix=False)
            key.data.foreach_set('co',p.ravel())


def rescale_takes(rig):
    for bone in rig.pose.bones:
        bone.location*=100.
    anim=rig.animation_data
    if not anim or not anim.action:
        return
    for layer in anim.action.layers:
        for strip in layer.strips:
            curves=strip.channelbag(anim.action_slot)
            if not curves:
                continue
            for curve in curves.fcurves:
                if curve.data_path.endswith('.location'):
                    for key in curve.keyframe_points:
                        key.co[1]*=100.
                        key.handle_left[1]*=100.
                        key.handle_right[1]*=100.
                    curve.update()


def character_fbx(path,options):
    # Blender 5.3 emits a second, mesh-only BindPose for shape keys even
    # when a full skin bind pose already contains that mesh. Unreal reports
    # the incomplete copy as invalid. Only affect the current export call
    # in this private Blender process. No add-on or preference is modified.
    from io_scene_fbx import export_fbx_bin as writer
    original=writer.fbx_data_bindpose_element
    full=[]
    def skeletal_pose(root,obj,mesh,data,arm_obj=None,mat_world_arm=None,bones=()):
        if arm_obj is None and not bones:
            return
        full.append(len(bones))
        return original(root,obj,mesh,data,arm_obj,mat_world_arm,bones)
    try:
        writer.fbx_data_bindpose_element=skeletal_pose
        status=bpy.ops.export_scene.fbx(filepath=str(path),**options)
    finally:
        writer.fbx_data_bindpose_element=original
    if 'FINISHED' not in status or full!=[len(bpy.data.objects['Armature'].data.bones)]:
        raise RuntimeError('Expected one full skeletal bind pose, got '+str(full))


def export():
    if not bpy.app.background or not bpy.data.filepath:
        raise RuntimeError('Open the packed study in a new background Blender')
    scene=bpy.context.scene
    rig=bpy.data.objects['Motion']
    ranges=json.loads(scene['ranges'])
    channels=face_motion(bpy.data.objects['Waterfront'],ranges,scene.render.fps)
    scene.frame_set(1)
    path=Path(bpy.data.filepath)
    label=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'Unreal'
    if not label.replace('_','').isalnum():
        raise ValueError('Expected a new handoff folder label')
    folder=path.parent/label
    folder.mkdir()
    textures=folder/'Textures'
    textures.mkdir()
    images={}
    for image in bpy.data.images:
        if not image.packed_file or image.name.startswith('Study '):
            continue
        name=bpy.path.clean_name(image.name.split('.')[0]).replace(' ','_')
        dest=textures/(name+'.png')
        if dest.exists():
            raise RuntimeError('Duplicate texture '+dest.name)
        if bytes(image.packed_file.data[:4])==b'\x89PNG':
            dest.write_bytes(image.packed_file.data)
        else:
            image.file_format='PNG'
            image.save(filepath=str(dest))
        images[image.name]=dest.name
    counts={}
    # Unreal's FBX importer expects one deforming skeleton, without camera
    # helpers, extra bone tips or viewport lights. Fix rigid head parts to
    # their actual bone instead of letting FBX create accessory joints.
    rig.data.pose_position='REST'
    bpy.context.view_layer.update()
    parts=[]
    for obj in list(scene.objects):
        if obj.type!='MESH' or obj.hide_get():
            continue
        if obj.parent_type=='BONE' and obj.parent==rig:
            joint=obj.parent_bone
            world=obj.matrix_world.copy()
            obj.parent=None
            obj.parent_type='OBJECT'
            obj.data.transform(world,shape_keys=True)
            obj.matrix_world=Matrix.Identity(4)
            group=obj.vertex_groups.new(name=joint)
            group.add(list(range(len(obj.data.vertices))),1.,'REPLACE')
            mod=obj.modifiers.new('Regia skin','ARMATURE')
            mod.object=rig
        if not any(m.type=='ARMATURE' for m in obj.modifiers):
            continue
        parts.append(obj)
    for obj in sorted((o for o in scene.objects if o.type=='CURVES'),key=lambda o:o.name):
        counts[obj.name]=len(obj.data.curves)
        # Unreal 5.9 validates a full knot vector for non-linear Alembic
        # curves. Our samples already run from root to tip at short intervals.
        # Only this exchange copy uses linear interpolation.
        obj.data.set_types(type='POLY')
        select([obj])
        result=bpy.ops.wm.alembic_export(filepath=str(folder/(obj.name+'.abc')),
                selected=True,start=1,end=1,flatten=True,curves_as_mesh=False,
                as_background_job=False,export_custom_properties=True,init_scene_frame_range=False)
        if 'FINISHED' not in result:
            raise RuntimeError('Alembic export failed '+obj.name)
    select([rig,*parts])
    for obj in parts:
        subdivide(obj)
    # Bake centimetres into the data. A 100x scale on the root joint
    # looks correct in the mesh viewer but breaks retargeting and sockets.
    cm=Matrix.Scale(100.,4)
    scene.unit_settings.system='METRIC'
    scene.unit_settings.scale_length=.01
    rig.data.transform(cm)
    rescale_takes(rig)
    for obj in parts:
        obj.data.transform(cm,shape_keys=True)
    bpy.context.view_layer.update()
    source_meshes={o.name:len(o.data.vertices) for o in parts}
    # A single skinned mesh produces one FBX bind pose for every joint.
    # Preserve slots, vertex groups and keys on the named head while joining.
    select(parts)
    head=bpy.data.objects['Waterfront']
    bpy.context.view_layer.objects.active=head
    bpy.ops.object.join()
    assert len(head.data.vertices)==sum(source_meshes.values())
    select([rig,head])
    rig.name='Armature'
    args=dict(use_selection=True,object_types={'ARMATURE','MESH'},
              axis_forward='-Y',axis_up='Z',use_mesh_modifiers=False,
              mesh_smooth_type='FACE',use_triangles=True,add_leaf_bones=False,
              use_armature_deform_only=True,use_tspace=True,bake_anim=False,
              apply_unit_scale=True,apply_scale_options='FBX_SCALE_NONE',
              path_mode='STRIP',colors_type='LINEAR')
    character_fbx(folder/'Waterfront.fbx',args)
    rig.data.pose_position='POSE'
    scene.use_preview_range=False
    args.update(object_types={'ARMATURE'},bake_anim=True,bake_anim_use_all_actions=False,
                bake_anim_use_nla_strips=False,bake_anim_force_startend_keying=True,
                bake_anim_use_all_bones=True,bake_anim_simplify_factor=0.)
    select([rig])
    for take,(first,last) in ranges.items():
        scene.frame_start=first
        scene.frame_end=last+1
        scene.frame_set(first)
        result=bpy.ops.export_scene.fbx(filepath=str(folder/(take+'.fbx')),**args)
        if 'FINISHED' not in result:
            raise RuntimeError('Animation export failed '+take)
    meta=dict(source=path.name,source_sha256=digest(path),bones=len(rig.data.bones),
              ranges=ranges,fps=scene.render.fps,face_motion=channels,
              morphs=[k.name for k in list(bpy.data.objects['Waterfront'].data.shape_keys.key_blocks)[1:]],
              joints_cm={b.name:[float(b.head_local.x),-float(b.head_local.y),float(b.head_local.z)] for b in rig.data.bones},
              meshes=source_meshes,images=images,grooms=counts,
              sha256={p.relative_to(folder).as_posix():digest(p) for p in sorted(folder.rglob('*')) if p.is_file()})
    (folder/'handoff.json').write_text(json.dumps(meta,indent=2),'utf-8')
    print('Waterfront exported',len(parts),'meshes',meta['bones'],'joints',sum(counts.values()),'curves')


if __name__=='__main__':
    export()

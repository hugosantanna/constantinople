"""Blender 5.3 scene builder for portrait_study.py. Run in background mode."""
import argparse
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import character_review as review


def armature(scene, data, a):
    bones = bpy.data.armatures.new('Regia')
    rig = bpy.data.objects.new('Motion', bones)
    scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT')
    heads, parents = a['heads'], a['parents']
    # Regia rest axes are all parallel. Drawing each bone along local +Y
    # preserves the local basis even for the co-located facial joints.
    for i, name in enumerate(data['bones']):
        bone = bones.edit_bones.new(name)
        bone.head = heads[i]
        bone.tail = bone.head + Vector((0., .018, 0.))
        if parents[i] >= 0:
            bone.parent = bones.edit_bones[data['bones'][parents[i]]]
    bpy.ops.object.mode_set(mode='OBJECT')
    rig.show_in_front = True
    rig.data.display_type = 'STICK'
    duration = 0
    start = 1
    frames, times, ranges = [], [], {}
    poses = a['poses']
    for track in data['tracks']:
        count = track['count']
        length = round(scene.render.fps * track['seconds'])
        name = track['name']
        scene.timeline_markers.new(name, frame=start)
        ranges[name] = [start, start + length - 1]
        # Duplicate the first key after the final sample for loop interpolation.
        times.extend(np.linspace(start, start + length, count + 1))
        frames.extend(duration + np.arange(count + 1) % count)
        duration += count
        start += length + 1
    scene.frame_end = start - 2
    scene['ranges'] = json.dumps(ranges)
    action = bpy.data.actions.new('Regia takes')
    slot = action.slots.new('OBJECT', rig.name)
    bag = action.layers.new('Motion').strips.new(type='KEYFRAME').channelbag(slot, ensure=True)
    rig.animation_data_create()
    rig.animation_data.action = action
    rig.animation_data.action_slot = slot
    for i, name in enumerate(data['bones']):
        bone = rig.pose.bones[name]
        offset = heads[i] - (heads[parents[i]] if parents[i] >= 0 else 0.)
        local = poses[frames, i, :]
        # Stored quaternion XYZW and local translation in centimetres.
        q = local[:, [3, 0, 1, 2]]
        sign = np.sum(q[1:] * q[:-1], axis=1) < 0.
        q[1:] *= np.cumprod(np.where(sign, -1., 1.))[:, None]
        pos = local[:, 4:] * .01 - offset
        for field, values in [('rotation_quaternion', q), ('location', pos)]:
            setattr(bone, field, values[0])
            for axis, column in enumerate(values.T):
                if np.ptp(column) < 1.e-7:
                    continue
                curve = bag.fcurves.new(bone.path_from_id(field), index=axis, group_name=name)
                points = curve.keyframe_points
                points.add(len(times))
                points.foreach_set('co', np.column_stack((times, column)).astype('f').ravel())
                for point in points:
                    point.interpolation = 'LINEAR'
                curve.update()
    if 'HeldLoaf' in rig.pose.bones:
        rig.pose.bones['HeldLoaf'].scale = (.0001,) * 3
    return rig


def bind(obj, rig, a):
    modifier = obj.modifiers.new('Regia skin', 'ARMATURE')
    modifier.object = rig
    indices, weights = a['bones'], a['weights']
    groups = [obj.vertex_groups.new(name=b.name) for b in rig.data.bones]
    # Blender may traverse siblings differently from the cooked joint list.
    lookup = {g.name: g for g in groups}
    slots = [lookup[name] for name in json.loads(rig['order'])]
    rows, cols = np.nonzero(weights)
    codes = indices[rows, cols].astype('i') * 256 + weights[rows, cols]
    order = np.argsort(codes)
    for block in np.split(order, np.flatnonzero(np.diff(codes[order])) + 1):
        bone, weight = divmod(int(codes[block[0]]), 256)
        slots[bone].add(rows[block].tolist(), weight / 255., 'REPLACE')


def stage(scene, rig, eye):
    scene.world = bpy.data.worlds.new('Blue grey')
    scene.world.color = (.16, .19, .24)
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    for name, pos, watts, size, colour in [
        ('Window', (1.17, 1.43, 2.59), 127, 1.24, (1., .85, .72)),
        ('Sky', (-1.49, 1.23, 1.87), 66, 1.7, (.73, .85, 1.)),
        ('Rim', (-.86, -.98, 2.55), 147, 1.35, (.95, .93, 1.)),
    ]:
        source = bpy.data.lights.new(name, type='AREA')
        lamp = bpy.data.objects.new(name, source)
        scene.collection.objects.link(lamp)
        lamp.location = pos
        lamp.rotation_euler = (Vector((0., 0., 1.42)) - lamp.location).to_track_quat('-Z', 'Y').to_euler()
        source.energy, source.size, source.color = watts, size, colour
    for name, angle in [('Front', 0), ('Three quarter', 45), ('Profile', 90), ('Full body', 0)]:
        lens = bpy.data.cameras.new(name)
        cam = bpy.data.objects.new(name, lens)
        scene.collection.objects.link(cam)
        lens.lens, lens.clip_start = 85., .03
        if name == 'Full body':
            pivot = Vector((0., 0., eye.z * .54))
            radius = 5.25
        else:
            cam.parent = rig
            cam.parent_type = 'BONE'
            cam.parent_bone = 'head'
            pivot = eye - rig.data.bones['head'].tail_local + Vector((0., -.022, -.022))
            radius = 1.02
        theta = math.radians(angle)
        axis = Vector((-math.sin(theta), math.cos(theta), 0.))
        cam.location = pivot + axis * radius
        cam.rotation_euler = (-axis).to_track_quat('-Z', 'Y').to_euler()
    scene.camera = bpy.data.objects['Three quarter']


def start_take(scene, name):
    first, last = json.loads(scene['ranges'])[name]
    scene.use_preview_range = True
    scene.frame_preview_end = scene.frame_end
    scene.frame_preview_start, scene.frame_preview_end = first, last
    scene.frame_set(first)


def build(folder, render):
    data = json.loads((folder / 'study.json').read_text('utf-8'))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = 'Regia development'
    scene.render.fps = 60
    scene.render.resolution_percentage = 100
    scene.render.resolution_x = scene.render.resolution_y = 900
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 12
    scene.cycles.max_bounces = 3
    scene.cycles.use_denoising = True
    scene['actor'], scene['look'] = data['actor'], data['look']
    mats = {k: review.material(bpy, k, rec, review.DISTRICT / 'Art' / 'Textures')
            for k, rec in data['recipes'].items()}
    obj = review.figure(bpy, folder, data, mats)
    with np.load(folder / (obj.name + '.npz')) as a:
        rig = armature(scene, data, a)
        rig['order'] = json.dumps(data['bones'])
        bind(obj, rig, a)
        eye = Vector(np.mean(a['heads'][[data['bones'].index('globe_' + s) for s in 'lr']], axis=0))
        obj.shape_key_add(name='Basis')
        xyz = a['xyz']
        for (label, value), delta in zip(data['controls'].items(), a['targets']):
            key = obj.shape_key_add(name=label, from_mix=False)
            key.slider_min, key.slider_max = -1., 1.
            key.data.foreach_set('co', (xyz + delta).ravel())
            key.value = value
    if data['look'] == 'fine':
        original = review.figure(bpy, folder, dict(data, name='Original'), mats)
        with np.load(folder / 'Original.npz') as a:
            bind(original, rig, a)
        original.hide_viewport = original.hide_render = True
    stage(scene, rig, eye)
    start_take(scene, 'Idle')
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    for area in bpy.context.screen.areas:
        if area.type == 'VIEW_3D':
            space = area.spaces.active
            space.overlay.show_overlays = False
            space.region_3d.view_perspective = 'CAMERA'
            space.region_3d.view_camera_zoom = 10.
            space.shading.type = 'MATERIAL'
            space.shading.use_scene_lights = True
            space.shading.use_scene_world = True
            space.show_region_ui = True
        elif area.type == 'PROPERTIES':
            area.spaces.active.context = 'DATA'
    bpy.ops.file.pack_all()
    target = folder / (obj.name + '.blend')
    if target.exists():
        raise FileExistsError('Use a new label to protect your edits')
    bpy.ops.wm.save_as_mainfile(filepath=str(target), compress=True)
    if render:
        for name in ['Front', 'Three quarter', 'Profile', 'Full body']:
            scene.camera = bpy.data.objects[name]
            scene.render.filepath = str(folder / (name + '.png'))
            bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    if not bpy.app.background:
        raise RuntimeError('Build a new scene in a background Blender process')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('label')
    parser.add_argument('--render', action='store_true')
    opt = parser.parse_args(sys.argv[sys.argv.index('--') + 1:])
    if not opt.label.replace('_', '').isalnum():
        parser.error('Use a study label')
    build(review.DISTRICT / 'Checks' / 'Portraits' / opt.label, opt.render)

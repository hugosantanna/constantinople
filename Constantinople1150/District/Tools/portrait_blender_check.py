"""Exercise the loaded Blender study with portrait_panel.py registered."""
import json
from pathlib import Path
import sys

import bpy
import numpy as np


def press(command):
    assert bpy.ops.regia.study(command=command) == {'FINISHED'}, command


def check():
    scene = bpy.context.scene
    folder = Path(bpy.data.filepath).parent
    data = json.loads((folder / 'study.json').read_text('utf-8'))
    obj, rig = bpy.data.objects[data['actor']], bpy.data.objects['Motion']
    assert all(image.packed_file for image in bpy.data.images if image.source == 'FILE')
    assert len(rig.data.bones) == len(data['bones'])
    assert obj.modifiers['Regia skin'].object == rig
    assert len(obj.data.uv_layers) == 2
    with np.load(folder / (obj.name + '.npz')) as src:
        poses, xyz = src['poses'], src['xyz']
        ids, weights = src['bones'], src['weights']
        assert len(obj.data.vertices) == len(xyz)
        for i in range(0, len(xyz), 73):
            expected = {data['bones'][k]: v / 255. for k, v in zip(ids[i], weights[i]) if v}
            groups = {obj.vertex_groups[g.group].name: g.weight for g in obj.data.vertices[i].groups}
            assert groups.keys() == expected.keys()
            assert all(abs(groups[k] - v) < 1.e-6 for k, v in expected.items())
    offset = 0
    for track in data['tracks']:
        press(track['name'])
        first, last = json.loads(scene['ranges'])[track['name']]
        assert scene.frame_current == first and scene.frame_preview_end == last
        press('next')
        assert scene.frame_current == first + 1
        press('previous')
        assert scene.frame_current == first
        for i in (0, track['count'] // 2, track['count'] - 1):
            time = first + (last + 1 - first) * i / track['count']
            scene.frame_set(int(time), subframe=time % 1.)
            for name in ('head', 'hand_r', 'foot_l', 'lid_r', 'globe_l'):
                bone = rig.pose.bones[name]
                sample = poses[offset + i, data['bones'].index(name)]
                local = bone.parent.matrix.inverted() @ bone.matrix
                assert np.allclose(local.translation, sample[4:] * .01, atol=1.e-5), (track, name)
                assert abs(np.dot(local.to_quaternion(), sample[[3, 0, 1, 2]])) > .99999
        offset += track['count']
    press('Idle')
    for name in ('Full body', 'Three quarter', 'Profile', 'Front'):
        press(name)
        assert scene.camera.name == name
    keys = list(obj.data.shape_keys.key_blocks)[1:]
    assert [k.name for k in keys] == list(data['controls'])
    for i, key in enumerate(keys):
        key.value = .32 if i % 2 == 0 else -.19
    press('save')
    saved = max(folder.glob('Face-*.json'), key=lambda f: f.stat().st_mtime_ns)
    preset = json.loads(saved.read_text('utf-8'))
    assert preset['actor'] == obj.name and preset['look'] == scene['look']
    assert all(abs(preset['controls'][key.name] - key.value) < 1.e-6 for key in keys)
    press('reset')
    assert all(key.value == 0. for key in keys)
    if scene['look'] == 'fine':
        press('compare')
        assert obj.hide_viewport and obj.hide_render and not bpy.data.objects['Original'].hide_render
        if '--originals' in sys.argv:
            for name in ('Front', 'Three quarter', 'Profile'):
                press(name)
                scene.render.filepath = str(folder / ('Original ' + name + '.png'))
                bpy.ops.render.render(write_still=True)
        press('compare')
        assert not obj.hide_render and bpy.data.objects['Original'].hide_viewport
    print('PASS', obj.name, 'weights, poses, views, controls and preset', saved.name)


if __name__ == '__main__' and bpy.app.background:
    check()

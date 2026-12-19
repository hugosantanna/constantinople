"""Import a dressed kit in a fresh background Blender and test the moving meshes.

Run with Blender --background --factory-startup --disable-autoexec
--python-exit-code 1 --python check_blender.py -- PATH_TO_KIT [ANOTHER_KIT].
No .blend file is opened or written. No add-on installation is needed.
"""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

import bpy
import numpy as np


def expect(ok, why):
    if not ok:
        raise ValueError(why)


def measure(obj, graph):
    """Return glTF bounding box and centroid of the evaluated Blender mesh."""
    posed = obj.evaluated_get(graph)
    points = np.empty(len(posed.data.vertices)*3,dtype='f')
    posed.data.vertices.foreach_get('co',points)
    transform = np.asarray(posed.matrix_world)
    v = points.reshape(-1,3) @ transform[:3,:3].T + transform[:3,3]
    v = v[:,[0,2,1]]*[1.,1.,-1.]
    return np.stack([v.min(0),v.max(0),v.mean(0)])


def test(folder,key,entry,reference):
    file = folder/(key+'.glb')
    expect(sha256(file.read_bytes()).hexdigest()==entry['sha256'],'Unexpected GLB hash')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = 100
    scene.render.fps_base = 1.
    status = bpy.ops.import_scene.gltf(filepath=str(file),merge_vertices=False,disable_bone_shape=True)
    expect(status=={'FINISHED'},'Failed to import '+key)
    rigs = [o for o in scene.objects if o.type=='ARMATURE']
    expect(len(rigs)==1,'Expected exactly one armature')
    rig = rigs[0]
    meshes = {o.name:o for o in scene.objects if o.type=='MESH'}
    for name,obj in meshes.items():
        bindings = [m.object for m in obj.modifiers if m.type=='ARMATURE']
        expect(bindings==[rig] and len(obj.vertex_groups)>0,'Unbound '+name)
    motion = rig.animation_data
    tracks = motion.nla_tracks
    action = reference['clip']
    expect(set(entry['clips'])<=set(tracks.keys()),'Missing animation tracks')
    target = tracks[action].strips[0]
    motion.action = target.action
    motion.action_slot = target.action_slot
    # Clips omit static joints. Reset any local transform keyed only by idle.
    for bone in rig.pose.bones:
        bone.matrix_basis.identity()
    graph = bpy.context.evaluated_depsgraph_get()
    initial,movement,error = {},{},{}
    for pose in reference['poses']:
        frame = pose['seconds']*scene.render.fps
        scene.frame_set(int(frame),subframe=frame-int(frame))
        graph.update()
        expect(set(pose['meshes'])==set(meshes),'Unexpected mesh names '+str(sorted(meshes)))
        for name,wanted in pose['meshes'].items():
            actual = measure(meshes[name],graph)
            deviation = float(np.max(np.abs(actual-wanted)))
            expect(deviation<.0015,f"{name} at {frame} differs by {1000*deviation:.2f} mm")
            error[name] = max(error.get(name,0.),deviation)
            delta = float(np.max(np.abs(actual-initial.setdefault(name,actual))))
            movement[name] = max(movement.get(name,0.),delta)
    fixed = [name for name,distance in movement.items() if distance<.003]
    expect(not fixed,'No motion on '+str(fixed))
    print(f'OK  {folder.name}/{key}  1 rig, {len(tracks)} tracks, {len(meshes)} moving meshes, '
          f'maximum deviation {max(error.values())*1000:.4f} mm',flush=True)


def main():
    if not bpy.app.background or bpy.data.filepath:
        raise RuntimeError('Run in a fresh background Blender without an open file')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('kits',type=Path,nargs='+')
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    for folder in args.kits:
        manifest = json.loads((folder/'manifest.json').read_text('utf8'))
        for key in ('player','player_view'):
            test(folder.resolve(),key,manifest['assets'][key],manifest['kit']['motion'][key])


if __name__=='__main__':
    main()

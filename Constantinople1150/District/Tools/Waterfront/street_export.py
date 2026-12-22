"""Export the four fitted preview loops without replacing the source or character FBX."""
import json
from pathlib import Path
import sys

import bpy
from mathutils import Matrix

sys.path.insert(0,str(Path(__file__).resolve().parent))
from handoff import digest, rescale_takes, select
from panel import street_takes


def export(folder):
    if not bpy.app.background or not bpy.data.filepath:
        raise RuntimeError('Open the approved scene in a fresh background Blender')
    path=Path(bpy.data.filepath)
    inputs=path.parent/'Inputs'
    approved=digest(path)
    scene=bpy.context.scene
    if 'Street run' in json.loads(scene['ranges']):
        raise ValueError('Use the original packed scene before in-memory review edits')
    street_takes(scene,inputs)
    takes={'StreetIdle':'Street idle','StreetWalk':'Street walk','StreetJog':'Jog','StreetRun':'Street run'}
    ranges=json.loads(scene['ranges'])
    if any(label not in ranges for label in takes.values()):
        raise ValueError('Generate Inputs/street.npz first')
    rig=bpy.data.objects['Motion']
    if len(rig.data.bones)!=65 or scene.render.fps_base!=1.:
        raise ValueError('Expected the 65-joint Waterfront body and a whole frame rate')
    folder.mkdir()
    scene.use_preview_range=False
    scene.frame_set(1)
    scene.unit_settings.system='METRIC'
    scene.unit_settings.scale_length=.01
    rig.data.transform(Matrix.Scale(100.,4))
    rescale_takes(rig)
    rig.data.pose_position='POSE'
    rig.name='Armature'
    select([rig])
    bpy.context.view_layer.update()
    report=dict(source_sha256=approved,street=digest(inputs/'street.npz'),fps=scene.render.fps,
                bones=len(rig.data.bones),ranges={},sha256={})
    for name,label in takes.items():
        first,last=ranges[label]
        scene.frame_end=last+1
        scene.frame_start=first
        scene.frame_set(first)
        starts={b.name:b.matrix.copy() for b in rig.pose.bones}
        scene.frame_set(last+1)
        for bone in rig.pose.bones:
            begin=starts[bone.name]
            if (bone.matrix.translation-begin.translation).length>.002 or abs(
                    begin.to_quaternion().dot(bone.matrix.to_quaternion()))<.99999:
                raise ValueError(f'Open loop in {name}, {bone.name}')
        scene.frame_set(first)
        target=folder/(name+'.fbx')
        result=bpy.ops.export_scene.fbx(filepath=str(target),use_selection=True,object_types={'ARMATURE'},
            axis_forward='-Y',axis_up='Z',use_mesh_modifiers=False,add_leaf_bones=False,
            use_armature_deform_only=True,apply_unit_scale=True,apply_scale_options='FBX_SCALE_NONE',
            path_mode='STRIP',bake_anim=True,bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,
            bake_anim_force_startend_keying=True,bake_anim_use_all_bones=True,bake_anim_simplify_factor=0.)
        if 'FINISHED' not in result:
            raise RuntimeError('Animation export failed '+name)
        report['ranges'][name]=[first,last]
        report['sha256'][target.name]=digest(target)
    (folder/'motion.json').write_text(json.dumps(report,indent=2),'utf8')
    print('PASS four closed game loops',report['fps'],'fps',report['ranges'])


if __name__=='__main__':
    label=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'Street'
    if not label.replace('_','').isalnum():
        raise ValueError('Choose a fresh study subfolder')
    export(Path(bpy.data.filepath).parent/label)

"""Reopen a saved study in a fresh background Blender, then run these checks."""
import json
from pathlib import Path
import sys
import bpy
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import panel


def point(obj,frame,index):
    scene=bpy.context.scene
    scene.frame_set(frame)
    dg=bpy.context.evaluated_depsgraph_get()
    ev=obj.evaluated_get(dg)
    if obj.type=='CURVES':
        v=ev.data.attributes['position'].data[index].vector
    else:
        v=ev.data.vertices[index].co
    world=ev.matrix_world@v
    arm=bpy.data.objects['Motion'].evaluated_get(dg)
    return (arm.matrix_world@arm.pose.bones['head'].matrix).inverted()@world


def verify():
    scene=bpy.context.scene
    folder=Path(bpy.data.filepath).parent
    assert bpy.app.background and scene['study']
    head=bpy.data.objects['Waterfront']
    assert all(abs(head.data.shape_keys.key_blocks[name].value)<.0001 for name in panel.LABELS), 'Non-neutral face on open'
    rig=bpy.data.objects['Motion']
    assert len(rig.data.bones)==65
    assert len(head.data.polygons)>4350 and all(len(p.vertices)==4 for p in head.data.polygons)
    photos=[]
    packed=[]
    for im in bpy.data.images:
        if im.source=='VIEWER' or im.type in {'RENDER_RESULT','COMPOSITING'}:
            continue
        assert im.packed_file and im.packed_file.size>0,im.name
        packed.append(im.name)
        if im.name.startswith('Study '):
            photos.append(im.name)
    body='Hose' in bpy.data.objects
    assert len(photos)==5+(len(panel.BODY) if body else 0)
    assert all(bpy.data.images[name+'.png'].size[0]>=4096 for name in ['Face','Roughness','Height'])
    panel.register()
    matched=[name for name,_ in panel.MATCHED]
    cameras=matched+[name for name in panel.EXTRA if body or name in bpy.data.objects]
    for cam in cameras:
        assert bpy.ops.waterfront.camera(name=cam)=={'FINISHED'}
        assert scene.camera.name==cam
        if cam in matched or (cam in panel.BODY and body):
            scene.waterfront_overlay=.48
            assert scene.camera.data.show_background_images
            slot=scene.camera.data.background_images[0]
            key='Body '+panel.BODY[cam] if cam in panel.BODY else cam
            assert slot.image.name=='Study '+key and abs(slot.alpha-.48)<.0001
            scene.waterfront_overlay=0.
            assert not scene.camera.data.show_background_images
        assert rig.data.pose_position==('REST' if cam in panel.REST else 'POSE')
    if body:
        for name,_ in panel.TONES:
            attr=bpy.data.objects[name].data.color_attributes['Tint']
            colours=np.empty((len(attr.data),4),'f')
            changed=np.empty_like(colours)
            attr.data.foreach_get('color',colours.ravel())
            setattr(scene,'tone_'+name,.8)
            attr.data.foreach_get('color',changed.ravel())
            np.testing.assert_allclose(colours[:,:3]*.8,changed[:,:3],atol=1e-6)
            assert bpy.ops.waterfront.colour()=={'FINISHED'}
            attr.data.foreach_get('color',changed.ravel())
            np.testing.assert_allclose(colours,changed,atol=1e-6)
    for name,pair in json.loads(scene['ranges']).items():
        assert bpy.ops.waterfront.take(name=name)=={'FINISHED'}
        assert rig.data.pose_position=='POSE'
        assert (scene.frame_preview_start,scene.frame_preview_end)==tuple(pair)
    assert bpy.ops.waterfront.light(name='Evening')=={'FINISHED'}
    assert bpy.data.objects['Bounce'].data.energy>60.
    bpy.ops.waterfront.light(name='Window')
    keys=head.data.shape_keys.key_blocks
    for name in panel.LABELS:
        assert name in keys and len(keys[name].data)==len(head.data.vertices)
        basis=np.empty((len(head.data.vertices),3),'f')
        out=np.empty_like(basis)
        keys['Basis'].data.foreach_get('co',basis.ravel())
        keys[name].data.foreach_get('co',out.ravel())
        assert np.isfinite(out).all() and np.abs(out-basis).max()>.0005,name
        keys[name].value=.2
    bpy.ops.waterfront.reset()
    assert all(abs(keys[k].value)<.0001 for k in panel.LABELS)
    scene.use_preview_range=False
    grooms={o.name:len(o.data.curves) for o in scene.objects if o.type=='CURVES'}
    assert len(grooms)>=6 and sum(grooms.values())>70000
    drift=0.
    for name in grooms:
        hair=bpy.data.objects[name]
        assert hair.parent==rig and hair.parent_bone=='head'
        origin=point(hair,1,2)
        for frame in (127,416,427,439,472):
            drift=max(drift,(point(hair,frame,2)-origin).length*1000.)
    assert drift<.05,drift
    lashes=bpy.data.objects['Lashes']
    lid=(63+75)*8
    open_pos=point(lashes,95,lid)
    half_pos=point(lashes,153,lid)
    closed_pos=point(lashes,156,lid)
    assert all(abs(keys[k].value-1.)<.001 for k in ['Blink_L','Blink_R'])
    shifts=[(p-open_pos).length*1000. for p in (half_pos,closed_pos)]
    assert 1.<shifts[0]<shifts[1] and shifts[1]>4.,shifts
    assert (point(lashes,166,lid)-open_pos).length<.00005
    bpy.ops.waterfront.take(name='Portrait')
    panel.unregister()
    report=dict(scene=scene.name,blender=bpy.app.version_string,packed=packed,reference_images=len(photos),
                cameras=cameras,bones=len(rig.data.bones),grooms=grooms,
                blink_travel_mm=shifts,head_drift_mm=drift,face_controls=list(panel.LABELS),
                motion=json.loads(scene['ranges']),cage_quads=len(head.data.polygons))
    (folder/'check.json').write_text(json.dumps(report,indent=2),'utf8')
    print('STUDY PASS',len(packed),'images',sum(grooms.values()),'curves',shifts,'mm blink',drift,'mm head drift')


if __name__=='__main__':
    verify()

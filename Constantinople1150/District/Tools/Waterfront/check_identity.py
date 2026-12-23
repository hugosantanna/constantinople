"""Verify a body revision against its approved, neutral Waterfront portrait."""
from hashlib import sha256
from pathlib import Path
import json
import sys
import bpy
import numpy as np


def array(data,field,columns=3,dtype='f'):
    result=np.empty((len(data),columns),dtype=dtype)
    data.foreach_get(field,result.ravel())
    return result


def fingerprint(values):
    return sha256(values).hexdigest()


def portrait():
    objects=bpy.context.scene.objects
    head=objects['Waterfront'].data
    bones=objects['Motion'].data.bones
    eyes=np.array([bones['globe_'+s].head_local for s in 'lr'])
    vertices=array(head.vertices,'co')
    # An approved cage may change only at the back and sides of the neck.
    # In this rig the beard ends 64 mm behind the eye plane and the scalp
    # ends 84 mm below the eyes. Use the original eye midpoint, in metres.
    _,y,z=(vertices-eyes.mean(axis=0)).T
    fixed=(y>=-.066)|(z>=-.086)
    parts={'Eye centres':fingerprint(eyes),'Head loops':fingerprint(array(head.loops,'vertex_index',1,'i')),
           'UVs':fingerprint(array(head.uv_layers.active.data,'uv',2))}
    for key in head.shape_keys.key_blocks:
        parts['Shape '+key.name]=fingerprint(array(key.data,'co')[fixed])
    for k in ('Globe','Cornea','Iris','Canthus','Lash roots','Tear line'):
        for side in ('.L','.R'):
            obj=objects[k+side]
            parts[obj.name]=fingerprint(array(obj.data.vertices,'co'))
            parts[obj.name+' transform']=fingerprint(np.ascontiguousarray(obj.matrix_basis))
    for name in ('Face.png','Height.png','Roughness.png','Chestnut iris','Sclera and limbus'):
        parts[name]=fingerprint(bpy.data.images[name].packed_file.data)
    count=0
    for obj in objects:
        if obj.type=='CURVES':
            hair=obj.data
            count+=len(hair.curves)
            parts[obj.name+' positions']=fingerprint(array(hair.attributes['position'].data,'vector'))
            parts[obj.name+' radii']=fingerprint(array(hair.attributes['radius'].data,'value',1))
            parts[obj.name+' offsets']=fingerprint(array(hair.curve_offset_data,'value',1,'i'))
    if not count or not fixed.any():
        raise ValueError('Missing groom or facial cage')
    return vertices,fixed,parts,count


def compare(approved):
    if not bpy.app.background or not bpy.data.filepath or bpy.data.is_dirty:
        raise ValueError('Run on a freshly opened packed scene in background Blender')
    output=Path(bpy.data.filepath)
    if output.samefile(approved):
        raise ValueError('Use a separate approved scene')
    current,mask,test,curves=portrait()
    bpy.ops.wm.open_mainfile(filepath=str(approved),load_ui=False,use_scripts=False)
    base,fixed,reference,total=portrait()
    if not np.array_equal(fixed,mask) or not np.array_equal(base[fixed],current[fixed]):
        raise ValueError('A vertex outside the collar region moved')
    failed=[k for k in test.keys()|reference.keys() if test.get(k)!=reference.get(k)]
    if failed or total!=curves:
        raise ValueError('Changed portrait data: '+', '.join(sorted(failed)))
    checked=int(fixed.sum())
    changed=int((base!=current).any(axis=1).sum())
    report=dict(approved=fingerprint(approved.read_bytes()),source=fingerprint(output.read_bytes()),
                fixed=checked,collar_changes=changed,curves=curves,parts=test)
    output.with_name('identity.json').write_text(json.dumps(report,indent=2),'utf8')
    print('PASS',checked,'protected vertices,',curves,'curves,',len(test),'matching channels,',
          changed,'collar vertices moved')


if __name__=='__main__':
    compare(Path(sys.argv[sys.argv.index('--')+1]).resolve(strict=True))

"""Open the actual saved master in background Blender and validate links,
metres, instance identity, camera positions, projection and vertex layout.
Usage: Blender -b --factory-startup --disable-autoexec --threads 2
       --python-exit-code 2 -P Tools/check_master.py -- WellCourt LoomCourt
"""
import bpy,json,sys,hashlib,math,re
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
def signature(file):
    h=hashlib.sha256()
    with file.open('rb') as f:
        while part:=f.read(2**20):h.update(part)
    return h.hexdigest()
def check(master):
    assert re.fullmatch(r'[A-Za-z0-9_-]+',master)
    file=root/'Art'/'Masters'/(master+'.blend')
    meta=json.loads(file.with_suffix('.json').read_text('utf8'))
    assert signature(file)==meta['master_sha256'],('Changed after export',master)
    bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False,use_scripts=False)
    scene=bpy.context.scene
    assert scene['source_sha256']==meta['source']
    assert scene.unit_settings.system=='METRIC' and scene.unit_settings.scale_length==1.
    assert scene.camera and scene.camera.type=='CAMERA'
    assert len(bpy.data.meshes)==meta['meshes']
    assert sorted(o['placement'] for o in scene.objects if o.type=='MESH')==meta['placements']
    assert all(len(m.uv_layers)==2 and m.uv_layers[0].name=='Surface' and m.uv_layers[1].name=='Metres'
        and 'Tint' in m.color_attributes and len(m.materials)>0 and m.has_custom_normals for m in bpy.data.meshes)
    images=0
    for item in bpy.data.images:
        if item.source!='FILE':continue
        path=Path(bpy.path.abspath(item.filepath)).resolve()
        assert item.filepath.startswith('//') and path.is_file() and path.is_relative_to((root/'Art').resolve()),str(path)
        images+=1
    assert images>0
    assert sorted(meta['cameras'])==sorted(c.name for c in bpy.data.cameras)
    routes={}
    for cam in [o for o in scene.objects if o.type=='CAMERA']:
        group=cam['UE_source_route']
        if group not in routes:
            routes[group]=json.loads((root/'Saved'/'DistrictReview'/(group+'.json')).read_text('utf8'))['stops']
        _,x,y,z,tilt,pan,_,_,_,*fov=next(v for v in routes[group] if v[0]==cam['UE_stop'])
        assert (Vector((x,-y,z+1.699))-cam.location).length<.00005,cam.name
        a,b=map(math.radians,(tilt,pan))
        ray=Vector((math.cos(a)*math.cos(b),-math.cos(a)*math.sin(b),math.sin(a)))
        assert (cam.rotation_euler.to_quaternion()@Vector((0,0,-1))-ray).length<.00001,cam.name
        assert abs(math.degrees(cam.data.angle)-(fov or [82.])[0])<.001,cam.name
    print('VALID',master,meta['meshes'],'meshes',meta['objects'],'placements',images,'files',len(meta['cameras']),'camera matches',flush=True)
for key in sys.argv[sys.argv.index('--')+1:]:check(key)

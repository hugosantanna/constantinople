"""Open the interchange files in empty Blender scenes and verify their contents."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import sys

import bpy
import numpy as np


def check_glb(path,folder):
    with path.open('rb') as stream:
        magic,version,size,n,tag=struct.unpack('<4sIII4s',stream.read(20))
        assert magic==b'glTF' and tag==b'JSON' and version==2 and size==path.stat().st_size
        doc=json.loads(stream.read(n))
        assert stream.read(8)[4:]==b'BIN\0'
        start=stream.tell()
        assert len(doc['materials'])==len(doc['meshes'])==len(doc['nodes'])==1
        mat=doc['materials'][0]
        assert not mat.get('doubleSided',False)
        attrs=doc['meshes'][0]['primitives'][0]['attributes']
        assert {'POSITION','TANGENT','NORMAL','TEXCOORD_0'} <= attrs.keys()
        pbr=mat['pbrMetallicRoughness']
        for channel,key in [(mat['normalTexture'],'NormalGL'),(mat['occlusionTexture'],'ORM'),
                            (pbr['baseColorTexture'],'BaseColor'),(pbr['metallicRoughnessTexture'],'ORM')]:
            img=doc['images'][doc['textures'][channel['index']]['source']]
            view=doc['bufferViews'][img['bufferView']]
            stream.seek(start+view.get('byteOffset',0))
            assert stream.read(view['byteLength'])==(folder/'Textures'/('T_Rosette_'+key+'.png')).read_bytes()


def check_mesh(path,record):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if path.suffix=='.glb':
        check_glb(path,path.parent)
        bpy.ops.import_scene.gltf(filepath=str(path),import_pack_images=False)
    else:
        data=path.read_bytes()
        assert hashlib.sha256(data).hexdigest()==record['sha256']
        assert b'Textures/T_Rosette_NormalDX.png' in data
        assert all(str(p).encode() not in data for p in (path.parent,path.parent.parent))
        bpy.ops.wm.fbx_import(filepath=str(path),use_anim=False)
    objects=list(bpy.context.scene.objects)
    assert len(objects)==1 and objects[0].type=='MESH',path
    obj=objects[0]
    mesh=obj.data
    assert len(mesh.materials)==1 and len(mesh.uv_layers)==1
    assert len(mesh.polygons)==record['triangles']
    assert all(len(p.vertices)==3 and p.area>1.e-12 for p in mesh.polygons)
    assert obj.matrix_world.translation.length<1.e-6
    pts=np.array([obj.matrix_world@v.co for v in mesh.vertices])*100.
    bounds=np.stack([pts.min(0),pts.max(0)])
    assert np.allclose(bounds,record['bounds_cm'],atol=.002),(path,bounds)
    assert np.allclose(pts[pts[:,2].argmax()],(0,0,105.2),atol=.002)
    uv=np.array([l.uv for l in mesh.uv_layers.active.data])
    assert np.isfinite(uv).all() and uv.min()>0. and uv.max()<1.
    normals=np.array([n.vector for n in mesh.corner_normals])
    assert np.allclose(np.linalg.norm(normals,axis=1),1.,atol=.0001)
    print('PASS',path.name,len(mesh.polygons),'triangles, one material, local pivot, UV and tip',flush=True)


if __name__=='__main__':
    if not bpy.app.background:
        raise RuntimeError('Run in a separate background Blender session')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    folder=args.folder.resolve()
    data=json.loads((folder/'Rosette.json').read_text('utf-8'))
    for variant in data['variants'].values():
        for i,record in enumerate(variant['lods']):
            path=folder/record['file']
            check_mesh(path,record)
            if not i: check_mesh(path.with_suffix('.glb'),record)

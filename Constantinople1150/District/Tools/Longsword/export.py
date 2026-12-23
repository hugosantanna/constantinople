"""Export the editable Blender scenes as single, triangulated Unreal meshes."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

import bmesh
import bpy
from mathutils import Matrix
from mathutils.bvhtree import BVHTree


def inspect(mesh):
    bm=bmesh.new()
    bm.from_mesh(mesh)
    try:
        assert all(e.is_manifold and e.is_contiguous for e in bm.edges), mesh.name
        assert bm.calc_volume(signed=True)>0., mesh.name
        assert min(f.calc_area() for f in bm.faces)>1.e-12, mesh.name
        bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY')
        bm.faces.ensure_lookup_table()
        bm.faces.index_update()
        tree=BVHTree.FromBMesh(bm,epsilon=0.)
        intersections=[(a,b) for a,b in tree.overlap(tree) if a<b and
                       set(bm.faces[a].verts).isdisjoint(bm.faces[b].verts)]
        assert not intersections,(mesh.name,'self-intersection',intersections[:4])
        bm.to_mesh(mesh)
    finally:
        bm.free()
    mesh.update()


def assemble(scene,level,name):
    """Duplicate and join in memory. Keep editable parts and their normals intact."""
    bpy.context.window.scene=scene
    bpy.ops.object.select_all(action='DESELECT')
    collection=list(scene.collection.children)[level]
    objects=[o for o in collection.objects if 'rosette_part' in o]
    assert len(objects)==4
    for source in objects:
        assert source.matrix_world==Matrix.Identity(4) and not source.modifiers,source.name
        mesh=source.data.copy()
        inspect(mesh)
        copy=bpy.data.objects.new('Export',mesh)
        scene.collection.objects.link(copy)
        copy.select_set(True)
        bpy.context.view_layer.objects.active=copy
    bpy.ops.object.join()
    obj=bpy.context.active_object
    obj.name=obj.data.name=name
    mesh=obj.data
    assert all(len(p.vertices)==3 for p in mesh.polygons)
    assert len(mesh.materials)==1 and mesh.materials[0].name=='M_Rosette'
    assert len(mesh.uv_layers)==1 and mesh.uv_layers.active.name=='Atlas'
    assert all(0.<x<1. for c in mesh.uv_layers.active.data for x in c.uv)
    mesh.calc_tangents()
    assert all(loop.tangent.length>.99 and abs(loop.normal.dot(loop.tangent))<.005
               for loop in mesh.loops), name
    return obj


def portable_fbx(path):
    """Blender keeps absolute media and authoring paths even for STRIP.

    Re-encode only our own output with Blender's FBX reader and writer so
    the source name and both texture references are portable. The original
    arrays, connection graph and FBX version are preserved.
    """
    from io_scene_fbx import parse_fbx, encode_bin
    fields = dict(B='bool', C='char', Z='int8', Y='int16', I='int32', L='int64',
                  F='float32', D='float64', R='bytes', S='string', i='int32_array',
                  l='int64_array', f='float32_array', d='float64_array',
                  b='bool_array', c='byte_array')
    def clean(element):
        dst = encode_bin.FBXElem(element.id)
        for kind, val in zip(element.props_type, element.props):
            if kind==ord('S'):
                if val.lower().endswith(b'.blend'):
                    val = b'Rosette.blend'
                elif val.lower().endswith(b'.png'):
                    filename = val.replace(b'\\',b'/').split(b'/')[-1]
                    val = b'Textures/'+filename.replace(b'NormalGL',b'NormalDX')
            getattr(dst,'add_'+fields[chr(kind)])(val)
        dst.elems.extend(clean(c) for c in element.elems)
        return dst
    source,version=parse_fbx.parse(str(path))
    encode_bin.write(str(path),clean(source),version)


def write_fbx(obj,path):
    assert bpy.context.selected_objects==[obj]
    status=bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,object_types={'MESH'},
        global_scale=1.,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',
        axis_forward='-Y',axis_up='Z',use_space_transform=True,bake_space_transform=False,
        use_mesh_modifiers=False,use_triangles=True,mesh_smooth_type='FACE',use_tspace=True,
        use_custom_props=False,bake_anim=False,path_mode='STRIP',embed_textures=False)
    assert status=={'FINISHED'} and path.is_file(),path
    portable_fbx(path)


def write_glb(obj,path,webp=False):
    assert bpy.context.selected_objects==[obj]
    options={'export_image_format':'WEBP','export_image_quality':87} if webp else {}
    result=bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',
        use_selection=True,export_animations=False,export_skins=False,export_morph=False,
        export_cameras=False,export_lights=False,export_texcoords=True,
        export_normals=True,export_tangents=True,export_materials='EXPORT',export_yup=True,**options)
    assert result=={'FINISHED'} and path.is_file(),path


def main(out, skip_glb, probe, viewer=False):
    out.mkdir(exist_ok=True,parents=True)
    info={'units':'centimetres','material':'M_Rosette','variants':{}}
    scene_names=['Regia','Reference']
    textures=out/'Textures'
    textures.mkdir(exist_ok=True)
    images=[im for im in bpy.data.images if im.source=='FILE']
    assert len(images)==3
    for image in images:
        assert image.packed_file and tuple(image.size)==(4096,4096)
        assert image.filepath.startswith('//') and all(p.filepath.startswith('//') for p in image.packed_files)
        dst=textures/image.name
        data=image.packed_file.data
        if dst.exists() and dst.read_bytes()!=data:
            raise FileExistsError('Different texture already exists at '+str(dst))
        if not dst.exists(): dst.write_bytes(data)
    for variant in scene_names:
        scene=bpy.data.scenes[variant]
        assert scene.unit_settings.scale_length==1. and scene['rosette_variant']==variant
        sockets={k:[round(x*100,5) for x in v] for k,v in json.loads(scene['attachment_points_m']).items()}
        for k,cm in sockets.items():
            guide=scene.objects[k+'  |  '+variant]
            assert all(abs(100*v-s)<1.e-4 for v,s in zip(guide.location,cm)), k
        record={'sockets':sockets,'lods':[]}
        info['variants'][variant]=record
        for lod in range(3):
            name='SM_Rosette_'+variant+('_LOD'+str(lod) if lod else '')
            obj=assemble(scene,lod,name)
            vertex=[v.co for v in obj.data.vertices]
            bounds=[[round(100*fn(v[i] for v in vertex),5) for i in range(3)] for fn in (min,max)]
            assert abs(bounds[1][2]-105.2)<.0001
            assert abs(bounds[1][1]-13.765)<.001
            assert abs(bounds[0][2]-(-38.05 if variant=='Regia' else -21.8))<.001
            dst=out/(name+'.fbx')
            write_fbx(obj,dst)
            if not skip_glb and not lod: write_glb(obj,out/(name+'.glb'))
            if viewer and not lod and variant=='Reference':
                # Only the orbit viewer uses a WebP copy of the shared atlas.
                orbit=out.parent/'Orbit'
                orbit.mkdir(exist_ok=True)
                write_glb(obj,orbit/'Light.glb',webp=True)
            data={'file':dst.name,'sha256':hashlib.sha256(dst.read_bytes()).hexdigest(),
                  'triangles':len(obj.data.polygons),'vertices':len(vertex),'bounds_cm':bounds}
            print('PASS',name,data['triangles'],'triangles, bounds cm',bounds,flush=True)
            record['lods'].append(data)
            bpy.data.objects.remove(obj,do_unlink=True)
    if probe:
        # Asymmetric centimetre marker for the test importer only, kept out of every asset.
        bpy.ops.mesh.primitive_cube_add(size=1.,location=(0.,0.,0.))
        obj=bpy.context.object
        obj.name='AxisCheck'
        for v in obj.data.vertices:
            v.co.x=v.co.x*.02+.1
            v.co.y=v.co.y*.04+.2
            v.co.z=v.co.z*.06+.3
        write_fbx(obj,out.parent/'AxisCheck.fbx')
    (out/'Rosette.json').write_text(json.dumps(info,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    if not bpy.app.background or not bpy.data.filepath:
        raise RuntimeError('Open the packed master in a background Blender process')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    parser.add_argument('--skip-glb',action='store_true')
    parser.add_argument('--probe',action='store_true')
    parser.add_argument('--viewer',action='store_true')
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    if args.skip_glb and args.viewer:
        parser.error('--viewer requires the GLB files')
    main(args.output.resolve(),args.skip_glb,args.probe,args.viewer)

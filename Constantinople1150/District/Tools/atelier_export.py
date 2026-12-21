"""Read a Blender master through the CLI, leaving it unchanged.

blender --background --factory-startup --disable-autoexec MASTER.blend \
  --threads 2 --python-exit-code 1 --python atelier_export.py -- OUTPUT.npz

All distances remain in right-handed Blender metres. The level builder owns
the one reflection into city coordinates. Exclude studio props.
Use --collection NAME repeatedly to restrict evaluation to named trees.
"""
from argparse import ArgumentParser
from pathlib import Path
import hashlib
import json
import sys
import numpy as np


def values(block, key, width, dtype='f'):
    out=np.empty(len(block)*width,dtype=dtype)
    if out.size:
        block.foreach_get(key,out)
    return out.reshape(-1,width) if width>1 else out


def evaluate(obj, graph, materials):
    """Keep split corner attributes. Correct mirrors before combining parts."""
    ev=obj.evaluated_get(graph)
    mesh=ev.to_mesh(preserve_all_data_layers=True,depsgraph=graph)
    try:
        if not mesh or not mesh.polygons:
            return None
        mesh.calc_loop_triangles()
        mx=np.asarray(ev.matrix_world,dtype='d')
        tr=mx[:3,:3]
        det=np.linalg.det(tr)
        if abs(det)<1.e-13:
            raise ValueError('collapsed transform '+obj.name)
        p=values(mesh.vertices,'co',3)@tr.T+mx[:3,3]
        i=values(mesh.loops,'vertex_index',1,'i')
        f=values(mesh.loop_triangles,'loops',3,'i')
        if det<0.:
            f=f[:,::-1]
        n=values(mesh.corner_normals,'vector',3)@np.linalg.inv(tr)
        n/=np.maximum(1.e-15,np.linalg.norm(n,axis=1,keepdims=True))
        pts=p[i]
        a,b,c=pts[f[:,0]],pts[f[:,1]],pts[f[:,2]]
        geometric=np.cross(b-a,c-a)
        area=np.linalg.norm(geometric,axis=1)
        keep=(area>1.e-11)&np.all(np.isfinite(geometric),axis=1)
        if not keep.any():
            return None
        if not keep.all():
            f=f[keep]
        face=values(mesh.loop_triangles,'polygon_index',1,'i')[keep]
        slots=values(mesh.polygons,'material_index',1,'i')[face]
        keys=np.empty(len(f),dtype='<i4')
        for idx in np.unique(slots):
            mat=ev.material_slots[idx].material if idx<len(ev.material_slots) else None
            name=mat.name if mat else '(unassigned)'
            if name not in materials:
                color=list(mat.diffuse_color) if mat else [.40,.40,.40,1.]
                materials[name]=dict(key=len(materials),rgba=color,
                                     metal=float(mat.metallic) if mat else 0.,
                                     rough=float(mat.roughness) if mat else .8)
            keys[slots==idx]=materials[name]['key']
        uv=mesh.uv_layers.active
        uv0=values(uv.data,'uv',2) if uv else np.zeros((len(i),2),'f')
        rgb=mesh.color_attributes.active_color
        color=np.ones((len(i),4),'f')
        if rgb is not None and rgb.domain in ('POINT','CORNER'):
            color=values(rgb.data,'color',4)
            if rgb.domain=='POINT':
                color=color[i]
        if not all(np.isfinite(v).all() for v in (pts,n,uv0,color)):
            raise ValueError('non-finite corner on '+obj.name)
        # Area and orientation inspection survive the indexed export.
        agree=(geometric[keep]*n[f].mean(axis=1)).sum(axis=1)
        valid=np.unique(f)
        remap=np.full(len(i),-1,dtype='<i4')
        remap[valid]=np.arange(len(valid))
        desc=dict(name=obj.name,collections=sorted(c.name for c in obj.users_collection),
                  pivot=mx[:3,3].tolist(),uv=uv.name if uv else '',
                  attribute=rgb.name if rgb else '',proxy=obj.name.startswith('UCX_'),
                  hidden=bool(obj.hide_render),mirrored=bool(det<0.),omitted=int((~keep).sum()),
                  inverted=int(np.sum(agree < -.05*area[keep])),
                  area=round(float(.5*area[keep].sum()),7))
        return (desc,pts[valid].astype('<f4'),np.rint(n[valid]*32767).astype('<i2'),
                uv0[valid].astype('<f4'),np.rint(np.clip(color[valid],0.,1.)*65535).astype('<u2'),
                remap[f],keys)
    finally:
        if mesh is not None:
            ev.to_mesh_clear()


def main():
    import bpy
    ap=ArgumentParser()
    ap.add_argument('output',type=Path)
    ap.add_argument('--collection',action='append',default=[])
    ap.add_argument('--exclude',action='append',default=[])
    ap.add_argument('--inspect',type=Path)
    args=ap.parse_args(sys.argv[sys.argv.index('--')+1:])
    if args.output.suffix.lower()!='.npz':
        ap.error('expected .npz output')
    scene=bpy.context.scene
    if abs(scene.unit_settings.scale_length-1.)>1.e-6:
        raise ValueError('expected 1 scene unit per metre')
    master=Path(bpy.data.filepath)
    if not master.is_file():
        raise ValueError('load a saved master first')
    collections={c.name:c for c in bpy.data.collections}
    wanted=set(scene.objects) if not args.collection else {
        o for key in args.collection for o in collections[key].all_objects}
    for name in args.exclude:
        wanted.difference_update(collections[name].all_objects)
    # Collision, alternate coats and hardware often live on hidden layers.
    # Changes are in the CLI's temporary scene only. Never save over the master.
    def enable(layer):
        if layer!=bpy.context.view_layer.layer_collection:
            layer.exclude=False
            layer.hide_viewport=False
            layer.collection.hide_viewport=False
        for child in layer.children:
            enable(child)
    enable(bpy.context.view_layer.layer_collection)
    for obj in wanted:
        obj.hide_viewport=False
        if obj.name in bpy.context.view_layer.objects:
            obj.hide_set(False)
    bpy.context.view_layer.update()
    graph=bpy.context.evaluated_depsgraph_get()
    materials={}
    parts=[]
    pivots={}
    ignore=[]
    arrays={k:[] for k in ('p','n','uv','rgba','f','mat')}
    v0=f0=0
    for obj in sorted(wanted,key=lambda o:o.name):
        if obj.type=='EMPTY':
            pivots[obj.name]=dict(at=list(obj.matrix_world.translation),
                                  collections=sorted(c.name for c in obj.users_collection))
            if obj.instance_type=='COLLECTION':
                raise ValueError('realise collection instance '+obj.name)
            continue
        if obj.type not in ('MESH','CURVE','SURFACE','FONT'):
            continue
        chunk=evaluate(obj,graph,materials)
        if chunk is None:
            ignore.append(obj.name)
            continue
        info,p,n,uv,rgba,f,mat=chunk
        info.update(v0=v0,nv=len(p),f0=f0,nf=len(f))
        parts.append(info)
        for name,value in zip(arrays,(p,n,uv,rgba,f+v0,mat)):
            arrays[name].append(value)
        v0+=len(p)
        f0+=len(f)
    if not parts:
        raise ValueError('no geometry')
    meta=dict(schema=1,metres=1,master=master.name,masterSha256=hashlib.sha256(master.read_bytes()).hexdigest(),
              materials=materials,parts=parts,pivots=pivots,ignored=ignore)
    export={key:np.concatenate(group) for key,group in arrays.items()}
    export['meta']=np.frombuffer(json.dumps(meta,ensure_ascii=False,separators=(',',':')).encode('utf8'),'u1')
    args.output.parent.mkdir(parents=True,exist_ok=True)
    tmp=args.output.with_suffix('.tmp')
    with tmp.open('wb') as f:
        np.savez_compressed(f,**export)
    tmp.replace(args.output)
    if args.inspect:
        args.inspect.write_text(json.dumps(meta,indent=1),encoding='utf8')
    print('ATELIER',master.name,len(parts),'parts,',len(materials),'surfaces,',
          v0,'corners,',f0,'triangles,',sum(p['inverted'] for p in parts),'normal disagreements,',
          sum(p['omitted'] for p in parts),'discarded degenerates')


if __name__=='__main__':
    main()

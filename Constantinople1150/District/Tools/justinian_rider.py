"""Fit Claude's version C (coin helmet) to the existing First Hill monument.

Coordinates in the source are unscaled workshop metres. +X is east, +Y is
the rider's right. The raw export has already converted the Blender axes.
See Docs/JustinianRider.md for provenance, evidence and re-export checks.
"""
from pathlib import Path

import numpy as np

import stonework as sw
from campaign_mesh import load
from mesh_record import matches_piece


STUDY = 'ImperialBronze'
CAST = 'FH_Justinian'
FINISH = 'FH_JustinianBronze'
SOURCE = sw.SHARED/'Augustaion'/'JustinianRider.npz'
# The plain 21 December export is C. The similarly named _helmet_raw is B.
EXPORT_HASH = '38dba3df8782baf70d5a2a2cdb1475a0c2d83b71a4ae4f1b47cc2d96ffde34a8'
# Same slab centre offset, top plane, yaw and scale as forum.justinian.
SOCKET = (-56.786,104.72,36.345)
YAW, SCALE = -33.5, 2.37
# Per-channel linear range of this bronze. Texture-free vertex albedo preserves
# the worn gilding. Alpha is the artist's continuous patina weight.
RANGE = (.765,.523,.192)
VERTICES, TRIANGLES = 185823,366271


def prepare(archive, output):
    """One-time conversion from the approved export. The normal bake skips it."""
    archive,output=Path(archive),Path(output)
    if sw.digest(archive.read_bytes())!=EXPORT_HASH:
        raise ValueError('Use the 21 December coin helmet export, version C (JustinianRider_raw.npz)')
    with np.load(archive,allow_pickle=False) as source:
        v,f,n=source['v'],source['f'],source['n']
        albedo=source['rgba_linear']/np.array((*RANGE,1.))
        assert albedo.min()>=0. and albedo.max()<=1.
        assert v.shape==n.shape==(VERTICES,3) and f.shape==(TRIANGLES,3)
        assert albedo.shape==(VERTICES,4) and np.isfinite(v).all()
        assert np.allclose(np.linalg.norm(n,axis=1),1.,atol=.00001)
        assert f.min()==0 and f.max()==VERTICES-1
        weights=np.rint(albedo*255.).astype('u1')
        assert np.allclose(weights/255.,albedo,atol=.5/255.)
        # Keep every XYZ and triangle index. Normal quantisation changes
        # the direction by less than 0.002 degrees. Delta-code the indices.
        normals=np.rint(n.astype('d')*32767.).astype('<i2')
        indices=np.diff(f.reshape(-1),prepend=np.int32(0)).astype('<i4')
        with output.open('xb') as out:
            np.savez_compressed(out,v=v,deltas=indices,n=normals,rgba=weights)


def column(path,record):
    """Remove the original cast, including the old flush hoof undersides."""
    attrs={k:v for k,v in record.items() if k!='hash'}
    assert matches_piece(STUDY,attrs,path.read_bytes(),record['hash'])
    assert not record['collision'] and not record['proxy']
    vertices,faces=load(path)
    slots=record['materials']
    marble=slots.index('Proconnesian')
    bronze=slots.index('UmberBronze')
    highest=vertices['pos'][faces[:,:3],2].max(1)
    lowest=vertices['pos'][faces[:,:3],2].min(1)
    flush=(highest<SOCKET[2]+.00001)&(lowest>SOCKET[2]-.00001)
    # 42 horizontal bronze hoof triangles share the slab height. Only the
    # two marble triangles at that height belong to the original pedestal.
    assert np.sum(flush&(faces[:,3]==bronze))==42
    assert np.sum(flush&(faces[:,3]==marble))==2
    keep=(highest<SOCKET[2]-.00001)|((faces[:,3]==marble)&(highest<=SOCKET[2]+.00001))
    assert keep.sum()==31260 and lowest[~keep].min()>=SOCKET[2]-.00001
    ids,indices=np.unique(faces[keep,:3],return_inverse=True)
    keys,materials=np.unique(faces[keep,3],return_inverse=True)
    assert len(ids)==64744 and not np.intersect1d(ids,faces[~keep,:3]).size
    f=np.column_stack((indices.reshape(-1,3),materials.ravel())).astype('<i4')
    return vertices[ids],[slots[i] for i in keys],f


def cast():
    with SOURCE.open('rb') as src:
        if src.read(4)!=b'PK\x03\x04':
            raise ValueError('Expected the full JustinianRider.npz archive. Check Git LFS content.')
    with np.load(SOURCE,allow_pickle=False) as data:
        v,f=data['v'],data['deltas'].cumsum(dtype='<i4').reshape(-1,3)
        n=data['n'].astype('d')/32767.
        colour=data['rgba']
    assert v.shape==n.shape==(VERTICES,3) and colour.shape==(VERTICES,4)
    assert f.shape==(TRIANGLES,3) and f.min()==0 and f.max()==VERTICES-1
    c,s=sw.angled(YAW)
    rotation=np.array([[c,s,0.],[-s,c,0.],[0.,0.,1.]])
    pos=(v@rotation)*SCALE+SOCKET
    normals=(n@rotation)/np.linalg.norm(n,axis=1,keepdims=True)
    # The colour and patina live on the sculpture itself. A single continuous
    # oblique chart gives the static mesh importer a tangent on the saddle,
    # upright spear-free figure and nearly horizontal plinth contacts alike.
    uv=v.astype('d')@np.array([[1.,.128],[.319,-.477],[.151,-1.]])*SCALE
    return pos,normals,uv,f,colour


def build(world,source):
    """Replace the one host in place before civic_relief attaches its garlands."""
    actor,=[row for row in world['actors'] if row[0]==STUDY]
    assert actor[1:8]==[0.,0.,0.,0.,1.,1.,1.]
    assert CAST not in world['meshes'] and FINISH not in world['materials']
    original=world['meshes'][STUDY]
    vertices,slots,faces=column(source/(STUDY+'.regia'),original)
    model=sw.Piece(CAST,cast=original['cast'],nanite=original['nanite'],df=original['df'])
    for key in slots:
        model.slot(key)
    model.batches.append((vertices,faces))
    model.vertices=len(vertices)
    positions,normals,uv,ids,rgba=cast()
    sw.finish(FINISH,RANGE,rough=.34,metal=1.,castPatina=True)
    world['materials'][FINISH]=sw.surfaces[FINISH]
    model.raw(FINISH,positions,normals,uv,ids,colors=rgba)
    model.save(auto=False)
    placed=sw.mesh_records[CAST]
    world['meshes'][CAST]=placed
    del world['meshes'][STUDY]
    actor[0]=CAST
    return dict(variant='coin_helmet',socket=SOCKET,scale=SCALE,yaw=YAW,
                column=len(faces),sculpture=placed['triangles']-len(faces))


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=prepare.__doc__)
    parser.add_argument('archive',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    prepare(args.archive,args.output)

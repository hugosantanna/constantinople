"""Transfer the two royal horses into the existing resident animation library."""
from collections import defaultdict
import json
import struct
import numpy as np

import ensemble
import stonework as sw
from atelier_mesh import Master, fix_corners
from mason import Frame
from shore_pack import append
from stable_motion import NAMES, FLIP, anchors, skin, animated_tracks
from stable_sites import PALACE

GAME=sw.SHARED/'Stables'/'Horses'/'Horse-Game.npz'
# Drawing coordinates (metres), then degrees away from facing the front rail.
STALLS={'Bay':(1.92,2.97,.005,-4.5),'Grey':(8.84,3.34,.005,13.5)}
# Shared texture detail preserves the different Blender pigments. The range
# rescales dark vertex colours into eight bits before resident mesh import.
FABRIC={
    'Coat':((.82,.82,.82),.86,0.),
    'Hoof':((.21,.16,.10),.59,0.),
    'Eye_Wet':((.12,.056,.025),.16,0.),
    'Hair':((.98,.98,.83),.94,0.),
    'Halter_Gilt':((.68,.38,.12),.39,.76),
    'Halter_Leather':((.11,.067,.04),.60,0.),
    'Halter_Linen':((.56,.40,.23),.80,0.),
    'Lash':((.24,.22,.21),.72,0.)
}


def material(key,coat):
    span,rough,metal=FABRIC[key]
    field={}
    label='FH_Courser'+key
    tint=np.array(span)
    if key in ('Coat','Hair'):
        if key=='Hair' and coat=='Bay':
            span=(.15,.10,.08)
            tint=np.array(span)
            label+='Dark'
        tint=tint*np.array((1.69,1.74,1.81))
        field=dict(colorMap='SkinHide_C',normalMap='Tresses_N',armMap='Tresses_M')
    sw.finish(label,tint,rough,metal,person=True,both=key in ('Hair','Lash'),**field)
    return label,span


def sections(master,coat,origin,bind):
    # The coat is in metres facing +Y. Reflect X to keep it facing the rail
    # when the stable's depth axis is reflected. Frame indices are reversed
    # here because ensemble.packed supplies the final clockwise winding.
    prefix=coat+'_'
    work=defaultdict(list)
    for rec in master.parts:
        if coat not in rec['collections']:
            continue
        part=rec['name']
        assert part.startswith(prefix) and part not in master.used
        master.used.add(part)
        rows=np.arange(rec['f0'],rec['f0']+rec['nf'])
        surfaces=master.mat[rows]
        for index in np.unique(surfaces):
            slot=master.materials[index]
            assert slot.startswith('M_'+prefix)
            key=slot[2+len(prefix):]
            ids,f=np.unique(master.f[rows[surfaces==index]],return_inverse=True)
            p=(master.p[ids]-origin)*FLIP
            normal=master.n[ids]*FLIP
            x,y,z=p.T
            # Sweep the fine fibres down the neck. On the sides of the
            # barrel they follow its length. Repair end-on triangles locally.
            if key=='Coat':
                u=z+.16*x+.31*np.maximum(y-.44,0.)
                v=y-.24*x
            else:
                u=x+.75*y
                v=-z+.19*y
            uv=np.stack((u,v),axis=1)/np.float32(.394 if key=='Coat' else .263)
            p,n,t,c,f,stats=fix_corners(p,normal,uv,master.rgba[ids],f.reshape(-1,3),
                                        False,min_area=1.e-9)
            assert stats['tiny']<len(f)*.012+2
            w=skin(part[len(prefix):],p,bind)
            work[key].append((p,w,t,f[:,::-1],c,n))
    assert work.keys()==FABRIC.keys()
    for key,blocks in work.items():
        label,span=material(key,coat)
        offset=0
        for p,_,_,f,_,_ in blocks:
            f+=offset
            offset+=len(p)
        p,w,t,f,c,n=(np.concatenate(group) for group in zip(*blocks))
        c[:,:3]/=span
        colour=np.rint(c.clip(0.,1.)*255.).astype('u1')
        yield label,p,w,t,f,colour,n


def reduced_corners(v,f):
    """Restore valid split normals on collapsed strands and narrow buckles.

    Preserve handedness and skin at new corners, including painted hair.
    Two sides of a ribbon can have the same position and opposite normals.
    Nearest-point transfer alone picks the wrong side on those edges.
    """
    rows=f[:,:3]
    data=v['corner']
    a,b,c=data['pos'][rows].transpose(1,0,2)
    cross=np.cross(c-a,b-a)
    normal=cross/np.linalg.norm(cross,axis=1,keepdims=True)
    mean=data['normal'][rows].mean(axis=1)
    bad=(normal*mean).sum(axis=1)<.015
    if bad.any():
        extra=v[rows[bad]].copy()
        extra['corner']['normal']=normal[bad,None,:]
        rows[bad]=np.arange(len(v),len(v)+extra.size).reshape(-1,3)
        v=np.concatenate((v,extra.ravel()))
    return v,f


def library(folder,*,name,compose):
    if folder.resolve()==(sw.ART/'Scene').resolve():
        raise ValueError('The palace stalls belong to First Hill')
    master,coat=compose()
    origin,bind=anchors(master.meta['pivots'],coat)
    src=list(sections(master,coat,origin,bind))
    raw=bytearray(struct.pack('<4i',115071,len(bind),len(src),4))
    for i,(joint,p) in enumerate(zip(NAMES,bind)):
        raw+=struct.pack('<32si3f',joint.encode('ascii'),0 if i else -1,*(p*100.))
    counts=[]
    for level in range(4):
        slots,v,f=ensemble.packed(src,level)
        if level:
            v,f=reduced_corners(v,f)
        # Coincident corners may differ in pigment, skin or split normal.
        # Only combine them when the complete resident vertex matches.
        used,rev=np.unique(f[:,:3],return_inverse=True)
        v=v[used]
        _,take,remap=np.unique(v.view('V'+str(v.itemsize)),return_index=True,return_inverse=True)
        f[:,:3]=remap.ravel()[rev.reshape(-1,3)]
        v=v[take]
        counts.append([len(v),len(f)])
        raw+=struct.pack('<2i',*counts[-1])+v.tobytes()+f.tobytes()
    sw.writebytes(folder/(name+'.person'),raw)
    code=sw.digest(bytes(raw)+json.dumps(slots).encode())
    rec=dict(key=name,hash=code,materials=slots,lods=counts,bones=len(bind))
    return rec,animated_tracks(bind,coat)


def install(world):
    master=Master(GAME)
    result={}
    for coat,(x,y,z,turn) in STALLS.items():
        name='FH_Stall'+coat
        record=append(world,name,lambda:(master,coat),writer=library)
        # Visibility follows the skeletal model. A separate fixed shape
        # keeps the player out of the chest, even while the head is turning.
        actor=sw.Piece(name+'Body','Proxy')
        shape=Frame(actor)
        shape.box('Collision',0.,-.012,0.,.574,1.53,1.43,.084)
        shape.box('Collision',0.,.877,.91,.35,.498,.81,.08)
        actor.save(auto=False)
        sw.place(actor.name,PALACE.at(x,y,z),PALACE.yaw+turn,style='Stall'+coat)
        result[coat]=record
    assert len(master.used)==len(master.parts)
    return result

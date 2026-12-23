"""Transfer the reviewed Blender export into city mesh records.

The DCC uses metres and faces -Y. Reflect the complete transform once
(the game faces +Y). Do not invert its indices a second time. Surface names
and placement stay with the district, not with the modeller's file.
"""
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
import hashlib
import json
import numpy as np
import stonework as sw


@dataclass(frozen=True)
class Finish:
    name: str
    repeat: tuple = (1., 1.)
    transverse: bool = False
    # Linear vertex colours by default. Small ranges preserve dark detail.
    span: tuple = (1., 1., 1.)


def rotation(yaw):
    c,s=sw.rot(1.,0.,yaw)
    return np.array(((c,s,0.),(-s,c,0.),(0.,0.,1.)),dtype='f')


def planar(p,normal):
    main=np.argmax(abs(normal),axis=1)
    u=np.where((main==0)[:,None],p[:,:,1],p[:,:,0])
    v=np.where((main==2)[:,None],p[:,:,1],-p[:,:,2])
    return np.stack((u,v),axis=-1)


def fix_corners(p,n,uv,rgba,f,proxy,*,min_area=1.e-8):
    """Only split corners on a folded sliver or collapsed texture chart.

    A tangential normal across the wrong side of a bevel can create a dark
    wedge. Preserve surface winding and all good split normals. The area
    threshold defaults to the Regia writer's static mesh limit in metres.
    The resident codec accepts smaller triangles at the ends of lashes.
    """
    xyz=p[f]
    cross=np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0])
    area=np.linalg.norm(cross,axis=1)
    keep=area>min_area
    skipped=int(len(f)-np.count_nonzero(keep))
    f=f[keep]
    # Indices already run clockwise in the reflected frame.
    face=-cross[keep]/area[keep,None]
    bad=(np.einsum('ij,ij->i',face,n[f].mean(axis=1))<.015)
    bad|=(np.einsum('ij,ij->i',n,n)[f]<.5).any(axis=1)
    if proxy:
        chart=np.zeros(len(f),dtype=bool)
    else:
        du,dv=np.moveaxis(np.diff(uv[f],axis=1),1,0)
        chart=np.abs(du[:,0]*dv[:,1]-du[:,1]*dv[:,0])<1.e-12
    split=bad|chart
    if split.any():
        child=f[split].ravel()
        sn=n[child].reshape((-1,3,3))
        sn[bad[split]]=face[bad,None,:]
        su=uv[child].reshape((-1,3,2))
        su[chart[split]]=planar(p[f[chart]],face[chart])
        f[split]=np.arange(len(p),len(p)+len(child)).reshape((-1,3))
        p=np.vstack((p,p[child]))
        n=np.vstack((n,sn.reshape((-1,3))))
        uv=np.vstack((uv,su.reshape((-1,2))))
        rgba=np.vstack((rgba,rgba[child]))
    return p,n,uv,rgba,f,dict(folded=int(bad.sum()),projected=int(chart.sum()),tiny=skipped)


class Master:
    def __init__(self,file,*,verify=True):
        self.file=Path(file)
        with np.load(self.file,allow_pickle=False) as src:
            self.meta=json.loads(src['meta'].tobytes())
            if (self.meta['schema'],self.meta['metres'])!=(1,1):
                raise ValueError('Unsupported source scale or format')
            if verify:
                master=self.file.with_name(self.meta['master'])
                if hashlib.sha256(master.read_bytes()).hexdigest()!=self.meta['masterSha256']:
                    raise ValueError('Stale export from '+master.name)
            self.p=src['p']
            self.n=src['n'].astype('f')/32767.
            self.uv=src['uv']
            self.rgba=src['rgba'].astype('f')/65535.
            self.f=src['f']
            self.mat=src['mat']
        self.parts=self.meta['parts']
        self.materials={v['key']:k for k,v in self.meta['materials'].items()}
        self.used=set()
        self.reports={}
        if any(len(a)!=len(self.p) or not np.isfinite(a).all()
               for a in (self.p,self.n,self.uv,self.rgba)):
            raise ValueError('Invalid vertex arrays')
        if len(self.mat)!=len(self.f) or self.f.min()<0 or self.f.max()>=len(self.p):
            raise ValueError('Invalid triangle arrays')
        v=f=0
        for rec in self.parts:
            if (rec['v0'],rec['f0'])!=(v,f):
                raise ValueError('Inconsistent part offsets')
            a=self.f[f:f+rec['nf']]
            if a.min()<v or a.max()>=v+rec['nv']:
                raise ValueError('Cross-object indices')
            v+=rec['nv']
            f+=rec['nf']
        if (v,f)!=(len(self.p),len(self.f)):
            raise ValueError('Incomplete model')

    def add(self,piece,pick,finishes,*,origin=(0.,0.,0.),yaw=0.,offset=(0.,0.,0.)):
        """Assemble once per runtime draw group. Pivots are in Blender metres.

        origin is subtracted before reflection. yaw and offset are in the
        reflected frame. A separate actor transform can be used for doors.
        """
        proxy=piece.mode in ('Proxy','Invisible')
        groups=defaultdict(list)
        for rec in filter(pick,self.parts):
            name=rec['name']
            if rec['proxy']!=proxy or name in self.used:
                raise ValueError('Misclassified or repeated part '+name)
            self.used.add(name)
            rows=np.arange(rec['f0'],rec['f0']+rec['nf'])
            if proxy:
                groups[Finish('Collision')].append(rows)
            else:
                ids=self.mat[rows]
                for mi in np.unique(ids):
                    surface=finishes[self.materials[mi]]
                    groups[surface].append(rows[ids==mi])
        if not groups:
            raise ValueError('Empty selection '+piece.name)
        report=dict(folded=0,projected=0,tiny=0)
        transform=rotation(yaw)
        transform[1]*=-1.
        for finish,sets in groups.items():
            rows=np.concatenate(sets)
            used,f=np.unique(self.f[rows],return_inverse=True)
            p=(self.p[used]-np.asarray(origin,dtype='f'))@transform+np.asarray(offset,dtype='f')
            n=self.n[used]@transform
            uv=self.uv[used]*np.array([1.,-1.],dtype='f')
            rgba=self.rgba[used]
            p,n,uv,rgba,f,counts=fix_corners(p,n,uv,rgba,f.reshape((-1,3)),proxy)
            for key,value in counts.items():
                report[key]+=value
            tex=uv[:,::-1] if finish.transverse else uv
            tex=tex/np.asarray(finish.repeat,dtype='f')
            rgba[:,:3]/=np.asarray(finish.span,dtype='f')
            color=np.rint(np.clip(rgba,0.,1.)*255.).astype('u1')
            piece.raw(finish.name,p,n,tex,f,colors=color,detail=uv,clockwise=True)
        self.reports[piece.name]=report

    def complete(self):
        missing={r['name'] for r in self.parts}-self.used
        if missing:
            raise ValueError('Unplaced objects '+str(sorted(missing)))
        return self.reports

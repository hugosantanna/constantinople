"""Check the Galata horse skin, LODs and saddle fit and write the Blender inputs.

Run galata_ride_check.py after staging to test the production motion solver.
"""
from pathlib import Path
import json,struct,time
import numpy as np
import ensemble
import stonework as sw
import galata_horse as gh

OUT=Path(__file__).resolve().parents[1]/'Checks/GalataMount'


def parse(data,rec):
    magic,nb,nm,nl=struct.unpack_from('<4i',data)
    assert (magic,nb,nm,nl)==(115071,49,len(rec['materials']),4)
    at=16
    names,bind=[],[]
    for j in range(nb):
        name,parent,*p=struct.unpack_from('<32si3f',data,at)
        at+=48
        assert parent==(0 if j else -1)
        names.append(name.rstrip(b'\0').decode())
        bind.append(p)
    levels=[]
    for k in range(nl):
        n,m=struct.unpack_from('<2i',data,at)
        at+=8
        v=np.frombuffer(data,ensemble.PERSON,n,at);at+=v.nbytes
        f=np.frombuffer(data,'<i4',4*m,at).reshape(-1,4);at+=f.nbytes
        assert [n,m]==rec['lods'][k]
        levels.append((v,f))
    assert at==len(data) and sw.digest(data+json.dumps(rec['materials']).encode())==rec['hash']
    return names,np.array(bind),levels


def static(names,bind,levels,rec):
    expect=['Root','PackWithers','NeckBase','Poll','EarL','EarR','LidL','LidR','TailBase','TailEnd','Saddle','PackCatch']
    expect+=[a+str(i) for a in ('LH','LF','RH','RF') for i in range(5)]+[f'Line{i:02d}' for i in range(17)]
    assert names==expect
    report=[]
    for k,(v,f) in enumerate(levels):
        c=v['corner']
        assert f[:,:3].min()==0 and f[:,:3].max()==len(v)-1
        assert np.array_equal(np.unique(f[:,3]),np.arange(len(rec['materials'])))
        assert (v['weights'].astype(int).sum(1)==255).all() and v['bones'].max()<49
        for q in ('pos','normal','uv'):
            assert np.isfinite(c[q]).all()
        lengths=np.linalg.norm(c['normal'],axis=1)
        a,b,d=c['pos'][f[:,:3]].transpose(1,0,2).astype(float)
        face=np.cross(d-a,b-a)
        turned=np.einsum('ij,ij->i',face,c['normal'][f[:,:3]].mean(1))<=0
        ruled={rec['materials'][m]:int(turned[f[:,3]==m].sum()) for m in range(len(rec['materials'])) if turned[f[:,3]==m].any()}
        primary=v['bones'][:,0]
        for j in range(32,49):
            ring=np.unique(c['pos'][primary==j],axis=0)
            if j not in (39,40,41):
                assert np.allclose(ring.mean(0)*100,bind[j],atol=.01),(k,j)
            else:
                assert len(ring)>=8
        assert not ((v['bones']==11)&(v['weights']>0)).any()
        lo,hi=c['pos'].min(0)*100,c['pos'].max(0)*100
        assert abs(lo[2])<.2,(k,lo,hi)
        tris={rec['materials'][m]:int((f[:,3]==m).sum()) for m in range(len(rec['materials']))}
        report.append(dict(vertices=len(v),triangles=len(f),bounds=[lo.round(1).tolist(),hi.round(1).tolist()],
                           normalLength=[float(lengths.min().round(3)),float(lengths.max().round(3))],
                           reversedNormals=ruled,byMaterial=tris))
    return report


def tris_of(level,rec,keys,bone=None,near=None):
    v,f=level
    pick=np.isin(f[:,3],[rec['materials'].index(k) for k in keys])
    q=v['corner']['pos'][f[pick,:3]].astype(float)*100
    if bone is not None:
        q=q[(v['bones'][f[pick,:3],0]==bone).all(1)]
    return q


def top(tri,x,y):
    """Highest intersection with a vertical line."""
    a,b,c=tri.transpose(1,0,2)
    d=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0])
    # Vertical triangles have no area in the XY projection.
    valid=abs(d)>1.e-9
    a,b,c,d=a[valid],b[valid],c[valid],d[valid]
    u=((x-a[:,0])*(c[:,1]-a[:,1])-(y-a[:,1])*(c[:,0]-a[:,0]))/d
    w=((b[:,0]-a[:,0])*(y-a[:,1])-(b[:,1]-a[:,1])*(x-a[:,0]))/d
    ok=(u>=0)&(w>=0)&(u+w<=1)
    return (a[:,2]+u*(b[:,2]-a[:,2])+w*(c[:,2]-a[:,2]))[ok].max()


def fit(levels,rec):
    level=levels[0]
    tack=tris_of(level,rec,[gh.TACK],10)
    seat=top(tack,.013,-6.007)
    assert abs(seat-157)<.4,seat
    brass=tris_of(level,rec,[gh.BRASS],10).reshape(-1,3)
    tread=brass[(abs(brass[:,2]-86.64)<.05)&(abs(brass[:,1]-12)<2)]
    assert len(tread)
    # Coat vertices that emerge beyond a cloth or girth, by radial test.
    coat=tris_of(level,rec,[gh.NAMES['Coat']]).reshape(-1,3)
    animal=gh.model()
    s=animal.barrel
    q=coat[(coat[:,1]>-34)&(coat[:,1]<24)&(coat[:,2]>104)]
    t=np.arctan2(q[:,0],q[:,2]-115)
    r=np.hypot(q[:,0],q[:,2]-115)
    gap=np.linalg.norm(s.at(q[:,1],t,2.22)-[0,0,115]-np.column_stack((0*r,q[:,1],0*r)),axis=1)-r
    g=coat[(abs(coat[:,1]-8)<3)&(coat[:,2]>80)]
    tg=np.arctan2(g[:,0],g[:,2]-115)
    girth=np.linalg.norm((s.at(g[:,1],tg,1.8)-np.column_stack((0*tg,g[:,1],0*tg+115))),axis=1)-np.hypot(g[:,0],g[:,2]-115)
    # Rider envelope at the leg.
    tackall=np.concatenate([tris_of(level,rec,[m]).reshape(-1,3) for m in (gh.WOOL,gh.TACK,gh.BRASS)])
    env={}
    for z in range(90,160,6):
        row=tackall[(abs(tackall[:,2]-z)<3)&(tackall[:,1]>-12)&(tackall[:,1]<28)&(tackall[:,0]>0)]
        env[z]=round(float(row[:,0].max()),1) if len(row) else None
    return dict(seatTop=round(float(seat),2),ironTread=round(float(np.median(tread[:,2])),2),
                clothGapMinCm=round(float(gap.min()),2),girthGapMinCm=round(float(girth.min()),2),outerXByHeight=env)


if __name__=='__main__':
    OUT.mkdir(parents=True,exist_ok=True)
    t=time.time()
    rec,track=gh.library(OUT)
    print('export',round(time.time()-t,1),'s')
    (OUT/'track.bin').write_bytes(track)
    data=(OUT/(gh.KEY+'.person')).read_bytes()
    names,bind,levels=parse(data,rec)
    report=dict(record=rec,lods=static(names,bind,levels,rec),fit=fit(levels,rec),
                materials={k:sw.surfaces[k] for k in rec['materials']},
                bind=dict(zip(names,bind.round(3).tolist())))
    need={v[k]+'.png' for v in report['materials'].values() for k in ('colorMap','normalMap','armMap') if k in v}
    print('maps',{n:bool(list(sw.TEXTURES.rglob(n[:-4]+'.*'))) for n in need})
    (OUT/'report.json').write_text(json.dumps(report,indent=1))
    print(json.dumps({k:report[k] for k in ('lods','fit')},indent=1))

"""Optional re-extraction of 2D measurements from a baked city. No authoring app.
All plan ordinates in church metres. Elevation h above the existing water, always.
"""
import argparse, json, hashlib, sys, csv
from pathlib import Path
import numpy as np
from math import atan2, hypot, degrees, cos, sin, radians

BASE=Path(__file__).resolve().parent
SRC=BASE/'measurements'
SITE=BASE.parents[1]/'Site'
WATER=-34.2
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def emit(path,data):
    path.write_text(json.dumps(data,ensure_ascii=False,indent=1,allow_nan=False)+'\n',encoding='utf8')
def read(path):return json.loads(path.read_text(encoding='utf-8-sig'))
def table(path,fields,data):
    with path.open('w',encoding='utf8',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(fields.split())
        w.writerows(data)
def rot(x,y,a):
    c,s=cos(radians(a)),sin(radians(a))
    return x*c-y*s,x*s+y*c
def fmt(a):return np.round(np.asarray(a,float),5).tolist()
def limits(a):return fmt([a.min(axis=0),a.max(axis=0)])
def profile(u,h,n):
    """An orthographic measurement. Upper vertex envelope in bins.
    Missing samples are interpolated linearly, including the straight capitals.
    """
    m,M=u.min(),u.max()
    ix=np.rint((u-m)*n/(M-m)).astype(int)
    z=np.full(n+1,-1e3)
    np.maximum.at(z,ix,h)
    pos=np.where(z>-1000)[0]
    return fmt(np.c_[np.linspace(m,M,n+1),np.interp(np.arange(n+1),pos,z[pos])])
def extract(work):
    SRC.mkdir(exist_ok=True)
    scene=work/'District/Art/Scene'
    game=work/'District/Tools'
    sys.path.insert(0,str(game))
    import district_land as terrain
    import landmark_sites as sites
    j=read(scene/'world.json')
    bound=read(SITE/'Hero.json')
    hero=bound['eye'][:2]+[bound['eye'][2]-WATER]
    ref=read(SITE/'Across.json')
    assert sha(scene/'world.json')==ref['world_sha'] and abs(bound['sea']-WATER)<1e-5
    keep=['GreatDome','DomeTransitions','LightWall','Axial0','Axial180','CrownWN','CrownEN','CrownWS','CrownES','CrownHall0','CrownHall180',
          'Tower_WN','Tower_WS','Tower_EN','Tower_ES','ImperialBronze','Sanctuary','WestWindow','UpperWesternWindows','Kentenarion']
    keep += ['Landmark_'+n for n in ['Eirene','Apostles','Pantokrator','Goths','Constantine','Valens','Taurus','Carceres','Spina','Marcian','Arcadius','Sergios','Hippodrome']]
    checks={str(k.relative_to(work)).replace('\\','/'):sha(k)for k in [scene/'world.json',work/'City/Build/relief.npy',work/'City/Build/horizon.npy',
           *[game/(q+'.py')for q in ['district_land','landmark_sites','landmark_churches','landmark_civic','galata_ground','panorama']]]}
    arch={}; mats=[];profiles={}; radial=[]
    for name in keep:
        path=scene/(name+'.regia')
        checks[str(path.relative_to(work)).replace('\\','/')]=sha(path)
        b=path.read_bytes()
        tag,nv,nf,nm=map(int,np.frombuffer(b,'<i4',4))
        assert tag==115023 and nf==j['meshes'][name]['triangles']
        v=np.frombuffer(b,'<f4',11*nv,16).reshape(-1,11)[:,:3].astype(float)
        f=np.frombuffer(b,'<i4',4*nf,16+44*nv).reshape(-1,4)
        instances=[a for a in j['actors']if a[0]==name]
        for k,(_,x,y,z,ang,sx,sy,sz,*_) in enumerate(instances):
            key=name+('.'+str(k+1) if len(instances)>1 else '')
            xp,yp=rot(v[:,0]*sx,v[:,1]*sy,ang)
            a=np.c_[xp+x,yp+y,v[:,2]*sz+z-WATER]
            arch[key]={'xyz_minmax':limits(a),'pivot_xy_yaw':[x,y,ang]}
            for slot,mat in enumerate(j['meshes'][name]['materials']):
                pts=a[f[f[:,3]==slot,:3].ravel()]
                if not len(pts):continue
                lo,hi=limits(pts)
                mats.append([key,mat,*lo,*hi])
                if key=='GreatDome' and mat in ['Lead','VaultLead','Bronze','Gilt']:
                    h=pts[:,2];r=np.hypot(*pts[:,:2].T)
                    for hi in np.unique(np.round(h,3)):
                        sel=np.abs(h-hi)<.00055
                        radial.append((mat,hi,round(float(r[sel].max()),5)))
            if name not in ['Landmark_Hippodrome','Landmark_Carceres','Landmark_Spina','Landmark_Marcian','Landmark_Arcadius','Landmark_Sergios']:
                profiles[key]={}
                for label,angle in [('north',90),('west',0),('pier',40.657)]:
                    u=-a[:,0]*sin(radians(angle))+a[:,1]*cos(radians(angle))
                    profiles[key][label]=profile(u,a[:,2],260 if name=='GreatDome' else 132)
    emit(SRC/'Parts.json',arch)
    emit(SRC/'Elevations.json',profiles)
    table(SRC/'Fabric.csv','piece material xmin ymin hmin xmax ymax hmax',mats)
    table(SRC/'Lead.csv','finish h max_radius',radial)
    # The actual height routine includes the buried slope under the central street block.
    # Limit contour measurements to the south bank and the three approach points.
    xs=np.arange(-4918.,641.,8.);ys=np.arange(-1984.,1585.,8.)
    X,Y=np.meshgrid(xs,ys)
    zz=terrain.ground_z(X,Y)-WATER
    np.savez_compressed(SRC/'Contours.npz',x=xs,y=ys,h=np.round(zz,3).astype('f4'))
    # Check correspondence to actual terrain vertices, skipping the street substrate.
    errors={}
    for name in ['Peninsula','Sykai','Slopes']:
        path=scene/(name+'.regia')
        checks[str(path.relative_to(work)).replace('\\','/')]=sha(path)
        b=path.read_bytes()
        tag,nv,nf,nm=map(int,np.frombuffer(b,'<i4',4))
        v=np.frombuffer(b,'<f4',11*nv,16).reshape(-1,11)[:,:3].astype(float)
        X,Y,Z=v.T
        mask=(X>=xs[0]) & (X<=500) & (Y>=ys[0]) & (Y<=1200) & (terrain.street_base(X,Y)>1)
        idx=np.flatnonzero(mask)[::61]
        D=np.abs(terrain.ground_z(X[idx],Y[idx])-Z[idx])
        errors[name]={'sample_n':int(len(idx)),'max_m':round(float(D.max()),6),'q99_m':round(float(np.quantile(D,.99)),6)}
    areas={}
    for rec in sites.reservations():
        if rec['id'] in ('prosphorion','neorion','eirene','goths','apostles','pantokrator','constantine','theodosius-column','valens','blachernae'):
            areas[rec['id']]={'centre':fmt(rec['centre']),'boundary':fmt(rec['polygon']),'place_grade':rec['grade']}
    bridge=[fmt(sites.local(*q))for q in sites.geography().water_bridge]
    actors={key:[t[1:8]for t in j['actors']if t[0]==key]for key in ['Kentenarion','Kastellion','KastellionHead','Lateen']}
    emit(SRC/'Controls.json',{'hero':hero,'water':WATER,'reservations':areas,'valens_plan':bridge,'context_only':actors,
                              'ground_sample_check':errors,'sha256':checks})
    print('Checked source against game terrain vertices',errors)
if __name__=='__main__':
    ap=argparse.ArgumentParser(description='Extract flat survey tables from the project.')
    ap.add_argument('work',type=Path,help='Path to prepared Constantinople1150 folder')
    extract(ap.parse_args().work)

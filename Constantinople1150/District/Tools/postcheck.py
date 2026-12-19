"""Section the placed shafts against one another and the rest of the art.
Usage: python Tools/postcheck.py [report.json] [--strict]
Run after a bake. Dimensions in metres. Reports potential junctions including
engaged columns, tied partitions and fittings for review, not just defects.
"""
from stonework import *
import itertools
KEYS=('Aisle_Column_','Naos_Column_','OldArcade','Lodge','StoaSupport',
      'CivicPale','CivicGreen','CourtLight','CourtVeins','MarkerRose','MarkerWhite',
      'HallIvory','HallVeined','CourtIvory','CourtVeined',
      'ExchangePale','ExchangeVeins','ExedraRed','GalleryPlain','GalleryMint',
      'GalleryAisle','AisleThessaly','AisleIvory','AisleJasper','SquarePost','VestibuleGreen',
      'UpperRose','MarbleOfSenate','RevettedPost','AmboRose','PulpitStem',
      'YardPost','YardSalvage','YardBrick','YardDrum','CuriaOrder')

def matrix(row):
    _,x,y,z,yaw,sx,sy,sz,*_=row
    a=radians(yaw)
    return np.array([[sx*cos(a),sx*sin(a),0],[-sy*sin(a),sy*cos(a),0],[0,0,sz]]),np.array([x,y,z])
def read(key):
    with (DATA/(key+'.regia')).open('rb') as f:
        magic,nv,nf,nm=struct.unpack('<4i',f.read(16))
        assert magic==115023
        v=np.fromfile(f,VERTEX,nv)['pos'].copy()
        ids=np.fromfile(f,'<i4',4*nf).reshape(-1,4)
    return v,ids
def section(t,z):
    a=t[:,:3,:]
    b=a[:,[1,2,0],:]
    i,j=np.where((a[:,:,2]>z)!=(b[:,:,2]>z))
    v=a[i,j]
    d=b[i,j]-v
    return (v[:,:2]+d[:,:2]*((z-v[:,2])/d[:,2])[:,None]).reshape(-1,2,2),i[::2]
def footprint(xy,r,yaw):
    a=radians(yaw)
    return np.array([np.asarray(xy)+[cos(a)*x-sin(a)*y,sin(a)*x+cos(a)*y] for x,y in [(-r,-r),(r,-r),(r,r),(-r,r)]])
def overlap(A,B):
    result=500.
    for ob in (A,B):
        for edge in (ob[1]-ob[0],ob[2]-ob[1]):
            n=edge/np.linalg.norm(edge)
            U=A@n;V=B@n
            result=min(result,U.max()-V.min(),V.max()-U.min())
    return float(result)
def assembly(a,m):
    shafts=[]
    for row in a:
        k=row[0]
        if not k.startswith(KEYS):continue
        mm=m[k];M,T=matrix(row)
        lo,hi=np.array(mm['bbox'])
        z0,z1=(lo@M+T)[2],(hi@M+T)[2]
        if z1-z0<1.:continue
        v,f=read(k)
        v=v@M+T
        tri=v[f[:,:3]]
        bands=z0+(z1-z0)*np.array([.244,.493,.683])
        mid=section(tri,bands[1])[0].reshape(-1,2)
        xy=(mid.max(axis=0)+mid.min(axis=0))*.5
        a0=radians(row[4])
        basis=np.array([[cos(a0),-sin(a0)],[sin(a0),cos(a0)]])
        widths=[]
        for z in bands:
            points=section(tri,z)[0].reshape(-1,2)
            widths.append(float(np.abs((points-xy)@basis).max()))
        foot=v[v[:,2]<z0+min(.36,(z1-z0)*.11),:2]
        rr=np.abs((foot-xy)@basis).max()
        shafts.append(dict(key=k,x=round(float(xy[0]),3),y=round(float(xy[1]),3),base=round(z0,3),
                     top=round(z1,3),r=round(max(widths),4),sill=round(rr,4),yaw=row[4],
                     bands=bands.tolist(),widths=widths))
    return shafts

def nearby(items):
    pairs=[]
    for l,r in itertools.combinations(items,2):
        if min(l['top'],r['top'])<max(l['base'],r['base'])+.36:continue
        p,q=[(s['x'],s['y']) for s in (l,r)]
        d=dist(p,q)
        if d>1.42*(l['sill']+r['sill']):continue
        foot=overlap(footprint(p,l['sill'],l['yaw']),footprint(q,r['sill'],r['yaw']))
        clash=l['r']+r['r']-d
        if foot<.006 and clash<.006:continue
        pairs.append(dict(left=[l['key'],*p],right=[r['key'],*q],centre=round(d,4),
                          shaft=round(clash,4),base=round(foot,4)))
    return pairs

def obstacles(items,world):
    xy=np.array([(s['x'],s['y']) for s in items])
    radii=np.array([s['r'] for s in items])
    levels=np.array([s['bands'] for s in items])
    report=[]
    for row in world['actors']:
        key=row[0];meta=world['meshes'][key]
        if key.startswith(KEYS) or meta['proxy']:continue
        M,T=matrix(row)
        lo,hi=np.array(meta['bbox'])
        middle=(lo+hi)*.5@M+T
        ext=(hi-lo)*.5@np.abs(M)
        if ext[2]<.019:continue
        close=(np.abs(xy-middle[:2])<ext[:2]+radii[:,None]).all(1)
        ids=np.where(close & (levels[:,0]<middle[2]+ext[2]) & (levels[:,2]>middle[2]-ext[2]))[0]
        if not len(ids):continue
        v,f=read(key)
        tri=(v@M+T)[f[:,:3]]
        low=tri.min(1);high=tri.max(1)
        for ix in ids:
            s=items[ix]
            o=xy[ix];rad=radii[ix]
            select=np.where(((low[:,:2]-o<rad)&(high[:,:2]-o>-rad)).all(1))[0]
            if not len(select):continue
            found=[]
            for z,R in zip(s['bands'],s['widths']):
                local=select[(low[select,2]<=z)&(high[select,2]>z)]
                if not len(local):continue
                seg,i=section(tri[local],z)
                a=seg[:,0]-o;b=seg[:,1]-seg[:,0]
                t=np.clip(-(a*b).sum(1)/np.maximum(1e-16,(b*b).sum(1)),0,1)
                distances=np.linalg.norm(a+t[:,None]*b,axis=1)
                n=distances.argmin()
                if R-distances[n]>.006:
                    found.append([round(z,3),round(R-distances[n],4),meta['materials'][f[local[i[n]],3]]])
            if found:report.append(dict(shaft=[s['key'],s['x'],s['y']],other=key,penetrations=found))
    return report

def main():
    w=json.loads((DATA/'world.json').read_text('utf-8'))
    shafts=assembly(w['actors'],w['meshes'])
    doubles=nearby(shafts)
    print(len(shafts),'shafts and',len(doubles),'close pairs',flush=True)
    for pair in doubles[:15]:print(pair)
    walls=obstacles(shafts,w)
    print(len(walls),'contacts with surrounding art',flush=True)
    target=next((Path(it) for it in sys.argv[1:] if not it.startswith('-')),OUT/'PostCheck.json')
    emit(target,dict(count=len(shafts),pairs=doubles,contacts=walls,inventory=shafts))
    if '--strict' in sys.argv and doubles:raise SystemExit('Review shared posts')
if __name__=='__main__':main()

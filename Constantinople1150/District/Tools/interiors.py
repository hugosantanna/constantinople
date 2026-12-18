"""Look for foreign building parts inside inhabited spaces.
Coordinates in local metres. Report artificial excess at openings
separately. Mesh can run through a room with every vertex outside it,
so test the box of each transformed triangle before doing a solid clip.
"""
from sight import *
from street import streetFrame,market_blocks
from domestic import home_frame
from fireside import ORIGIN
from functools import lru_cache
import re
@lru_cache(maxsize=40)
def positions(key):
    v,f=read_mesh(key)
    return v['pos'].copy(),f
def matrix(yaw,s=1.,v=1.,h=1.):
    c=cos(radians(yaw));t=sin(radians(yaw))
    return np.array([[s*c,s*t,0.],[-v*t,v*c,0.],[0.,0.,h]],'f')
def tests():
    yield 'Well',home_frame(),(-3.155,-6.481,.125),(3.155,-.453,6.472)
    yield 'Weaver',streetFrame(None).sub(*ORIGIN),(-8.344,-5.907,.071),(8.42,-.449,5.898)
    for x,y,yaw,w,d,i,kind in market_blocks():
        yield kind+str(i),streetFrame(None).sub(x,y,0.,yaw),(-w*.5+.42,-d+.522,.107),(w*.5-.42,-.517,3.34)
def boxes():
    fmt=json.loads((DATA/'world.json').read_text('utf8'))
    for i,(key,x,y,z,a,s,v,h,*_) in enumerate(fmt['actors']):
        meta=fmt['meshes'][key]
        if meta['proxy']:continue
        if not key.startswith(('Domus_','Byways','GardenHouse','SouthLane','NorthLane','House_','StreetEnd','Backs','Regia','Crafts','Slopes','SouthPerimeter','NorthPerimeter','WestSlope','EastSlope','Forum','CourtWall','DomWall','Eaves','CoverTile','TailBeam','VineSprig','Cluster','BaseGround')):continue
        yield key,i,np.array([x,y,z]),matrix(a,s,v,h),np.array(meta['bbox']),meta['materials']
def clip(v,j,s,a):
    out=[]
    for p,q in zip(v,v[1:]+v[:1]):
        inside=(p[j]-a)*s>0
        if inside:out.append(p)
        if ((q[j]-a)*s>0)!=inside:out.append(p+(q-p)*((a-p[j])/(q[j]-p[j])))
    return out
def verify():
    source=list(boxes())
    hits=[]
    for room,frame,lower,upper in tests():
        r=matrix(-frame.a);o=np.array([frame.x,frame.y,frame.z])
        low=np.array(lower);hi=np.array(upper)
        for name,i,at,m,(x,y),mats in source:
            if room=='Well' and name.startswith('GardenHouse'):continue
            if room=='Weaver' and name=='NorthLane':continue
            own=re.search(r'([0-9]+)$',room)
            if name.startswith('House_') and own and int(own.group(1))==int(name.split('_')[1]):continue
            t=(at-o)@r;a=m@r
            centre=(x+y)*.5@a+t
            ext=(y-x)*.5@np.abs(a)
            if (centre+ext<low).any() or (centre-ext>hi).any():continue
            pos,faces=positions(name)
            u=pos@a+t
            coords=u[faces[:,:3]]
            indices=np.where(((coords.max(1)>low)&(coords.min(1)<hi)).all(1))[0]
            clipped=[];parts=set()
            for idx in indices:
                poly=list(coords[idx])
                for j in range(3):
                    poly=clip(poly,j,1,low[j]);poly=clip(poly,j,-1,hi[j])
                if len(poly)<3:continue
                parts.add(mats[faces[idx,3]])
                clipped.extend(poly)
            if clipped:
                pts=np.array(clipped)
                print(room,'intrusion',name,'placement',i,'from',pts.min(0).round(3),'to',pts.max(0).round(3),','.join(sorted(parts)))
                hits.append((room,name,i))
    print('Inspected',len(list(tests())),'rooms,',len(source),'potential structural neighbours,',len(hits),'intersections')
    return hits
if __name__=='__main__':raise SystemExit(int(bool(verify())))

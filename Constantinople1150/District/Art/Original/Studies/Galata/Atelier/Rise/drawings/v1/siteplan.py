"""Registration and measured two-dimensional sightline studies for the selected ride."""
from pathlib import Path
import csv,json,hashlib,math,sys
from math import sin,cos,radians,degrees,tan,hypot,atan2
import numpy as np
from shapely.geometry import Polygon,Point,LineString
from scipy.spatial import cKDTree
from scipy.interpolate import RegularGridInterpolator
from collections import Counter
OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2]
S=OUT.parents[1]/'Site'
P=ROOT/'Prospect'
D=P/'drawings/v1'
Z=D/'schedules'
V2=P/'drawings/v2'
F=1440/(2*tan(radians(36)))
SEA=-34.2
PITCH=-4.
SKY=288+F*tan(radians(PITCH))
FRAMES=[180,185,192,193,346,386,389,602]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def data(p):
    with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def write(name,q):(OUT/name).write_text(json.dumps(q,ensure_ascii=False,allow_nan=False,indent=1)+'\n',encoding='utf8')
def table(name,rows):
    with (OUT/name).open('w',encoding='utf8',newline='')as f:
        d=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
        d.writeheader();d.writerows(rows)
def norm(v):return np.linalg.norm(v,axis=-1)
def vec(th):return np.array([cos(radians(th)),sin(radians(th))])
def fmt(a,d=5):return np.round(np.asarray(a,float),d).tolist()
def xy(q):return np.array([float(q['x']),float(q['y'])])
def turn(a):return np.array([-a[1],a[0]])
C=data(S/'RiderSight.csv')
EYE=np.array([[float(q[k])for k in ('x','y','h')]for q in C])
YAW=np.array([float(q['yaw'])for q in C])
TRACK=LineString(EYE[:,:2])
def route(s):return np.array([np.interp(s,np.arange(len(C)),col)for col in EYE.T])
def layout(s,t=0):
    th=np.interp(s,np.arange(len(C)),YAW)
    return route(s)[:2]+vec(th+90)*t
class Eye:
    def __init__(self,n,pitch=PITCH):
        self.n=n;self.o=EYE[n];self.yaw=YAW[n];self.w=vec(self.yaw)
        self.r=turn(self.w);self.c=cos(radians(pitch));self.s=sin(radians(pitch));self.p=pitch
    def xy(self,points,h):
        q=np.array(points)-self.o[:2]
        a=q@self.w;b=q@self.r;z=np.asarray(h)-self.o[2]
        t=a*self.c+z*self.s
        t=np.where(abs(t)<.00001,.00001,t)
        return np.stack((720+F*b/t,288-F*(z*self.c-a*self.s)/t),axis=-1)
    def draw(self,points,h):
        x,y=points
        a=(x-self.o[0])*self.w[0]+(y-self.o[1])*self.w[1]
        b=(x-self.o[0])*self.r[0]+(y-self.o[1])*self.r[1]
        z=h-self.o[2];t=a*self.c+z*self.s
        return (720+F*b/t,288-F*(z*self.c-a*self.s)/t)
    def point(self,r):return self.draw(r[:2],r[2])
    def reach(self,p):return (np.asarray(p)-self.o[:2])@self.w
    def strip(self,xx,yy):
        # Rotate the original unpitched witness onto the same horizontal field.
        t=F*self.c+(288-yy)*self.s
        return (720+F*(xx-720)/t,288-F*((288-yy)*self.c-F*self.s)/t)
def markers():
    marks={q['code']:[float(q[t])for t in ('crest_x','crest_y','h_top')]for q in data(Z/'Markers.csv')}
    lamps=data(Z/'Lamps.csv')
    for z in lamps:marks[z['id']]=[*xy(z),float(z['h'])]
    barrier=read(P/'Site/Barrier.json')
    marks['K']=barrier['Far'][:2]+[17.15]
    k=next(r for r in barrier['Actors']if r['model']=='Kastellion')
    marks['Fort']=[*k['pose'][:2],k['z_max']-SEA]
    return marks
M=markers()
def register():
    rows=[]
    for n in FRAMES:
        original=read(S/f'Route{n}.json')
        e=Eye(n);base=Eye(n,0)
        assert norm(e.o-(np.array(original['eye'])+[0,0,-SEA]))<.000012 and abs(original['yaw']-e.yaw)<.00002
        assert original['hfov']==72 and abs(F-original['focal'])<.0001
        for item,p in M.items():
            if e.reach(p[:2])<1:continue
            x,y=e.point(p);lx,ly=base.point(p)
            assert norm(np.array(e.strip(lx,ly))-[x,y])<.000001
            if not -50<x<1490:continue
            rows.append(dict(s=n,mark=item,x=round(p[0],5),y=round(p[1],5),H=round(p[2],5),
                    distance=round(norm(e.o[:2]-p[:2]),3),level_px=round(lx,3),level_py=round(ly,3),
                    art_px=round(x,3),art_py=round(y,3),left_percent=round(x*100/1440,3)))
    table('Registration.csv',rows)
def canopydata():
    # Height above ground at the stem. Local station offset points to the right.
    return [('O1',181.0,-5.9,.27,2.80,5.05,9.35),
            ('O2',199.0,-4.85,.31,3.72,4.65,9.40),
            ('O3',211.0,-6.95,.21,2.65,4.30,7.83)]
def materials():
    # S-ranges, inner and outer offsets, max relief and taper length.
    return [
     ['shade',174,235,-2.20,-13.10,.36,4.0,'leaf litter and grass on left, three stems separate'],
     ['light',176,229,2.25,11.42,.32,3.0,'thyme and sparse fine seed heads'],
     ['crossing',337,364,-2.28,-8.45,.29,3.0,'faint grass and fallen leaves'],
     ['brow',377,411,-2.24,-9.15,.34,3.0,'short grass and limestone chips'],
     ['outer',379,416,2.38,7.62,.29,2.5,'sun bleached verge only']]
def measure(work):
    # Read the game scalar surface and current actor bounds without authoring objects.
    sys.path.insert(0,str(work/'District/Tools'))
    import district_land as land
    import galata_site as bank
    def altitude(q):return np.asarray(land.ground_z(*np.asarray(q).T))-SEA
    road=np.array([[float(a[k])for k in ('station_m','bank_u_m','bank_v_m','elevation_above_game_sea_m')]for a in data(ROOT/'Site/RidgeRoad.csv')])
    old=np.array([bank.bank(*[np.interp(s,road[:,0],z)for z in road.T[1:]])for s in range(700)])+[0,0,-SEA+2.3]
    delta=norm(old-EYE)
    assert max(delta)<.001
    raw=work/'District/Art/Scene/world.json'
    h=sha(raw);assert h==read(S/'Route192.json')['world_sha']
    game=read(raw)
    keep=[]
    for i,a in enumerate(game['actors']):
        k,x,y,z,w,sx,sy,sz=a[:8]
        if not k.startswith(('DistantTree','SykaiBush','Prospect','Lateen')):continue
        d=norm(EYE[:,:2]-[x,y]);q=int(np.argmin(d))
        if d[q]>360 and not k.startswith('Lateen'):continue
        b,c=game['meshes'][k]['bbox']
        keep.append(dict(index=i,name=k,x=x,y=y,H0=round(z+b[2]*sz-SEA,4),H1=round(z+c[2]*sz-SEA,4),
                     yaw=w,width=round((c[0]-b[0])*sx,4),depth=round((c[1]-b[1])*sy,4),
                     near_s=q,offset=round(float(([x,y]-EYE[q,:2])@vec(YAW[q]+90)),2)))
    table('Existing.csv',keep)
    trees=[]
    for id,s,t,r,l,b,h1 in canopydata():
        p=layout(s,t)
        floor=float(altitude([p])[0])
        # Overall oval crown radius left/right. First branch on the road side.
        nearest=min((norm(p-xy(a)),a['index'])for a in keep if a['name'].startswith('DistantTree'))
        u,v=(p-bank.FORT[:2])@np.stack([vec(bank.BANK),vec(bank.BANK+90)]).T
        trees.append(dict(id=id,s=s,right=t,x=round(p[0],5),y=round(p[1],5),u=round(u,5),v=round(v,5),
           ground_H=round(floor,5),trunk_radius=r,crown_radius=l,low_agl=b,top_agl=h1,
           clear_to_4m_lane=round(TRACK.distance(Point(p))-2-r,4),nearest_old_index=nearest[1],nearest_stem=round(nearest[0],3)))
    write('Oaks.json',trees)
    plots=[]
    for name,a,b,i,o,hi,taper,finish in materials():
        loop=np.array([layout(s,v)for delta,v in [(1,i),(-1,o)]for s in (range(a,b+1)if delta>0 else range(b,a-1,-1))])
        region=Polygon(loop)
        assert region.is_valid and region.distance(TRACK)>2.1
        plots.append(dict(id=name,start_m=a,end_m=b,inner=i,outer=o,top_limit_agl=hi,taper_m=taper,
                     area_m2=round(region.area,2),edge_clear_m=round(region.distance(TRACK)-2,4),
                     finish=finish,boundary_XYH=fmt(np.c_[loop,altitude(loop)],4)))
    write('Verge.json',plots)
    lines=[]
    for s in [174,180,181,185,192,193,199,211,217,337,346,353,377,385,386,389,397,602]:
        offsets=np.unique(np.r_[np.arange(-11,11.1,.25),[a[2] for a in canopydata()]])
        points=np.array([layout(s,t)for t in offsets]);h=altitude(points)
        for t,p,z in zip(offsets,points,h):
            lines.append(dict(s=s,right_m=t,x=round(p[0],5),y=round(p[1],5),H=round(z,5),axis_H=round(EYE[s,2]-2.3,5),saddle_H=EYE[s,2]))
    table('Cuts.csv',lines)
    # Sample angular terrain strips at 2.5 m depth increments. Only screen measurements are retained.
    apparent={}
    for n in FRAMES:
        e=Eye(n);x=np.arange(0,1441,4)
        t=np.unique(np.r_[np.arange(3,64,.5),np.arange(64,750,2),np.arange(750,2250,5)])
        d=e.w+((x-720)/F)[:,None]*e.r
        pos=e.o[:2]+d[:,None,:]*t[None,:,None]
        h=altitude(pos.reshape(-1,2)).reshape(len(x),-1)
        a=e.xy(pos,h)
        lines=[]
        for j,q in enumerate(h):
            wet=np.flatnonzero(q<-.05)
            if len(wet)==0:continue
            near=wet[0];dry=np.flatnonzero((q>0)&(np.arange(len(q))>near))
            bank0=dry[0] if len(dry) else len(q)-1
            ridge=a[j,:near,1]
            bottom=min(ridge)if len(ridge)else 1000.
            xi,yi=a[j,bank0];yi=min(yi,SKY+140)
            near_hi=t[int(np.argmin(ridge))]if len(ridge)else 999
            lines.append([xi,yi,bottom,near_hi,t[near],t[bank0]])
        apparent[n]=fmt(lines,3)
    write('Banks.json',apparent)
    write('Sources.json',dict(world=hsh if (hsh:=sha(raw))else'',road_match_m=round(float(max(delta)),8),eyes=len(C),
                  game_reference=sorted({s['name']for s in keep if s['name'].startswith('Lateen')})))
    print(len(keep),trees)
if __name__=='__main__':
    register();measure(Path(sys.argv[1]))

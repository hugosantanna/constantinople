"""Measured drawing underlay. Read-only inputs. Never load the staging mesh."""
from pathlib import Path
import sys,csv,json,hashlib,math
import numpy as np
from math import sin,cos,radians,degrees,tan,atan2,hypot
from scipy.interpolate import RegularGridInterpolator
from scipy.spatial import cKDTree
from shapely.geometry import LineString,Point,Polygon,box
from shapely.ops import unary_union
from collections import Counter
HERE=Path(__file__).resolve().parent
V=HERE.parent/'v1'
sys.path.insert(0,str(V))
from siteplan import ROOT,S,P,Z,D,SEA,EYE,C,TRACK,YAW,M,vec,turn,fmt,sha,layout,route,xy,read,data,norm
HB=ROOT/'Harbour/Review/drawings/v2'
FARM=ROOT/'FigGrove/drawings/v2'
TS=S/'SlopeTrace01'
ORIGIN=np.array(M['Fort'][:2])
BASIS=np.stack([vec(-71.5),vec(18.5)])
def world(uv):return np.asarray(uv)@BASIS+ORIGIN
def bank(x):return (np.asarray(x)-ORIGIN)@BASIS.T
def harbour(xy):return np.array([-72,-42])+np.asarray(xy)@np.stack([vec(28),vec(118)])
def farm(xy):return np.array([201,-688.5])+np.asarray(xy)*[1,-1]
def save(name,q):(HERE/name).write_text(json.dumps(q,ensure_ascii=False,indent=1,allow_nan=False)+'\n',encoding='utf8')
def table(name,rows):
    with (HERE/name).open('w',encoding='utf8',newline='')as f:
        d=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
        d.writeheader();d.writerows(rows)
def rect(c,w,b,t):
    return np.asarray(c)+np.array([[-w,-b],[w,-b],[w,b],[-w,b]])*.5@np.stack([vec(t),vec(t+90)])
class Lens:
    def __init__(self,n,close=False):
        self.n=n;self.o=EYE[n]
        self.width,self.height,self.yaw,self.p,self.hfov=(2560,1092,48.5,-1.3,37.) if close else (1440,810,YAW[n],-4,72)
        self.f=self.width*.5/tan(radians(self.hfov/2))
        self.w=vec(self.yaw);self.r=turn(self.w)
        self.s=sin(radians(self.p));self.c=cos(radians(self.p))
        self.horizon=self.height*.5+self.f*self.s/self.c
        self.name='Tight' if close else 'Road'+str(n)
    def reach(self,pos):return (np.array(pos)-self.o[:2])@self.w
    def draw(self,pos,h):
        q=np.asarray(pos)-self.o[:2]
        v=q@self.w;b=q@self.r;u=np.asarray(h)-self.o[2]
        d=v*self.c+u*self.s
        return np.stack((self.width*.5+self.f*b/d,self.height*.5-self.f*(u*self.c-v*self.s)/d),axis=-1)
    def point(self,p):return self.draw(p[:2],p[2])
    def ray(self,x):
        return self.w+np.expand_dims((np.asarray(x)-self.width*.5)/self.f,axis=-1)*self.r
    def project(self,z):return self.draw(z[...,0:2],z[...,2])
T=Lens(389,True);views=[T,Lens(192),Lens(386),Lens(389)]
CT=read(FARM/'Dimensions.json');bf=read(HB/'BankFootprints.json')
bar=read(P/'Site/Barrier.json')
preserve=unary_union([Polygon(world(a['outside']),[world(b)for b in a['holes']])for a in read(HB/'WorkLimits.json')['mask']])
verges=unary_union([Polygon(np.asarray(a['boundary_XYH'])[:,:2])for a in read(V/'Verge.json')])
pack=LineString(world([[float(a['bank_u_m']),float(a['bank_v_m'])]for a in data(HB/'PackLane.csv')]))
def original():
    homes=[]
    for q in data(HB/'Buildings.csv'):
        k=q['id'];v=world(bf['main_roofs'][k])[:-1];c=world([float(q['centre_bank_u']),float(q['centre_bank_v'])])
        assert norm(c-v.mean(axis=0))<.00002
        assert norm(c-world(harbour([float(q['centre_x']),float(q['centre_y'])])))<.00002
        homes.append(dict(id=k,origin='Quay',name=q['use'],x=c[0],y=c[1],yaw=float(q['bank_cw'])-71.5,roof=fmt(v),H0=float(q['ffl']),He=float(q['ffl'])+float(q['eaves']),H1=float(q['ridge_z'])))
    for k in ['C1','C2','C3','villa','byre']:
        if k[0]=='C':
            q=CT['features'][k];v=world(farm(q['roof_polygon_XY']))[:4]
            angle=-71.5-float(q['yaw_deg']);height=q['ridge_endpoints_XYZ'][0][-1];floor=q['base_Z'];eave=q['drip_Z']
        else:
            q=CT[k]['hip'if k=='villa'else'roof'];v=world(farm(np.asarray(box(*q['drip_xyxy']).exterior.coords)[:4]))
            angle=-71.5;height=7.86 if k=='villa'else 4.31;floor=.26 if k=='villa'else 0;eave=6.26 if k=='villa'else 3.26
        c=v.mean(axis=0);homes.append(dict(id=k,origin='Spring',name=k,x=c[0],y=c[1],yaw=angle,roof=fmt(v),H0=floor+57.47,He=eave+57.47,H1=height+57.47))
    for q in data(V/'Existing.csv'):
        if not q['name'].startswith('Prospect'):continue
        c=xy(q);t=float(q['yaw']);h=float(q['H1']);lo=float(q['H0'])
        v=rect(c,float(q['width']),float(q['depth']),t)
        homes.append(dict(id=q['index'],origin='Existing',name=q['name'],x=c[0],y=c[1],yaw=t,roof=fmt(v),H0=lo,He=h-(h-lo)*.22,H1=h))
    return homes
homes=original()
trees=[a for a in data(V/'Existing.csv')if a['name'].startswith(('SykaiBush','DistantTree'))]
def measure(base):
    sys.path.insert(0,str(base/'District/Tools'))
    import district_land as land
    assert sha(base/'District/Art/Scene/world.json')==read(V/'Sources.json')['world']
    x=np.arange(-1580,-955.8,.50);y=np.arange(-1556,-1039.8,.50)
    z=np.vstack([land.ground_z(*[v.ravel()for v in np.meshgrid(x,steps)]).reshape(-1,len(x))-SEA for steps in np.array_split(y,16)])
    np.savez_compressed(HERE/'Grade.npz',X=x,Y=y,H=np.round(z,4).astype('f4'))
def gradefile():
    q=np.load(HERE/'Grade.npz');return RegularGridInterpolator((q['X'],q['Y']),q['H'].T,bounds_error=False,fill_value=np.nan)
if __name__=='__main__' and len(sys.argv)>1:measure(Path(sys.argv[1]))
if (HERE/'Grade.npz').exists():
    heights=gradefile()
    def H(p):
        q=heights(p);return q.item() if q.size==1 else q
def register():
    stats=[];marks=[];baseline=[]
    for e in views:
        lines=data(TS/(e.name+'.csv'))
        v=np.array([[float(g[k])for k in ('x','y','H','px','py')]for g in lines if g['x'] and g['H']])
        p=e.draw(v[:,:2],v[:,2])
        r=p-v[:,3:]-.5;dz=H(v[:,:2])-v[:,2]
        stats.append(dict(eye=e.name,points=len(p),px_error_max=round(float(norm(r).max()),4),delta_px_median=fmt(np.median(r,axis=0)),grade_minus_mesh_percentiles=fmt(np.nanpercentile(dz,[0,5,50,95,100]))))
        for k,p in list(M.items())+[('chain0',bar['Start'][:2]+[.6]),('chain1',bar['Far'][:2]+[.6])]:
            if e.reach(p[:2])<=1:continue
            X,Y=e.point(p)
            if -200<X<e.width+200:marks.append(dict(view=e.name,key=k,px=round(X,2),py=round(Y,2),range_m=round(norm(p[:2]-e.o[:2]),3)))
        for a in homes:
            c=xy(a);z=e.reach(c);w=np.array(a['roof']);p=e.draw(w,a['H1'])
            lo,hi=p[:,0].min(),p[:,0].max();top=min(p[:,1]);bot=e.draw(w,a['H0'])[:,1].max()
            if z<=0:status='behind'
            elif min(e.reach(w))<=1:status='camera plane'
            elif hi<0 or lo>e.width:status='outside width'
            elif bot<0 or top>e.height:status='outside height'
            else:
                rays=(np.array([c,*w])-e.o[:2]);d=norm(rays);along=np.linspace(.003,.975,241)
                pxy=e.o[:2]+rays[:,None,:]*along[None,:,None]
                gap=e.o[2]+(a['H1']-e.o[2])*along-H(pxy)
                status='within field'if np.nanmax(np.nanmin(gap,axis=1))>.03 else 'terrain screens'
            baseline.append(dict(view=e.name,id=a['id'],source=a['origin'],model=a['name'],x=round(c[0],4),y=round(c[1],4),H1=round(a['H1'],3),px0=round(lo,2),px1=round(hi,2),top=round(top,2),base=round(bot,2),status=status))
    save('Registration.json',stats);table('Landmarks.csv',marks);table('Baseline.csv',baseline)
    save('Context.json',homes)
    print(stats);print(Counter((b['view'],b['source'])for b in baseline if b['status']=='within field'))
if __name__=='__main__':register()

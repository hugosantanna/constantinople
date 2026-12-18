"""Shared modelling vocabulary. World space Y up, X east and Z south. Geometry
coordinates are (east, height, south). Rotations given clockwise on the map.
Mesh prototypes are built once then instanced by placement, scale and tint.
"""
from geography import *
from collections import defaultdict,Counter
from random import Random
import mapbox_earcut as earcut
from relief import load
from functools import lru_cache
from math import sqrt
terrain=load()
def ground(x,z):return terrain.y(x,z)
fabric=json.loads((BUILD/'fabric.json').read_text(encoding='utf8'))
rng=Random(92635)
rand,choose,span=rng.random,rng.choice,rng.uniform
def clamp(a,lo=0.,hi=1.):return min(hi,max(lo,a))
# Materials use a grayscale physical surface texture multiplied by this albedo.
# Slots in the atlas are shared between shapes, with non-metallic roughness defaults.
SURFACES=['lime','clay','ashlar','brick','band','lead','pave','oak','glass','bronze','gilt','cloth','leaf',
          'porphyry','verde','marble','slab','shingle','earth','reed','pool','slate','rubble','ochre']
IVORY=0xeadabd
CHALK=0xdac7a6
WARM=0xcfa67e
WALL=0xcbb392
SUNBAKED=0xb6674a
ROOF=0xac5638
RUST=0x8c4430
LEAD=0x859096
LEAD_DARK=0x565e68
SHADE=0x42382e
GLASS=0x344047
METAL=0x594c36
GOLD=0xedbc63
CEDAR=0x7b4c32
BRONZE=0x566256
PAIR=0x945644
STONE=0xddd1b9
BONE=0xe7d3a9
MOSS=0x647143
sizes={}
def tint(c,k):
    return sum(int(clamp(((c>>i)&255)*k,0,255))<<i for i in [16,8,0])
def blend(c,d,f):
    return sum(int(((c>>i)&255)*(1-f)+((d>>i)&255)*f)<<i for i in [16,8,0])
# Prototype geometry stores flat or area-weighted vertex normals. All faces
# are wound outward. Unit meshes are centred horizontally and sit at y = 0.
class Prototype:
    def __init__(self,name):
        self.name=name;self.pos=[];self.nor=[];self.indices=[]
    def face(self,*p,normal=None):
        k=len(self.pos)
        if normal is None:
            a,b,c=p[:3];u,v,w=[b[i]-a[i] for i in range(3)];x,y,z=[c[i]-a[i] for i in range(3)]
            nx,ny,nz=v*z-w*y,w*x-u*z,u*y-v*x
            length=hypot(nx,ny,nz)
            if length<1e-10:return
            normal=[nx/length,ny/length,nz/length]
        self.pos.extend(p)
        if isinstance(normal[0],(tuple,list,np.ndarray)):
            self.nor.extend(normal)
        else:self.nor.extend([normal]*len(p))
        self.indices.extend([(k,k+i,k+i+1) for i in range(1,len(p)-1)])
    def finish(self):
        mesh=[np.round(np.asarray(self.pos),6).ravel().tolist(),
                               np.round(np.asarray(self.nor),5).ravel().tolist(),np.asarray(self.indices).ravel().tolist()]
        # Explicit and implicit defaults have different memoization keys.
        if self.name in prototypes and prototypes[self.name]!=mesh:
            raise ValueError('Conflicting mesh definitions for '+self.name)
        prototypes[self.name]=mesh
        return self.name
prototypes={}
def extrusion(name,outline,axis='z',length=1):
    """Outline in xy plane, extrude along z. Alternatively xz along y."""
    q=shp.geometry.polygon.orient(Polygon(outline),sign=1)
    if not q.is_valid:raise ValueError(name+' '+shp.is_valid_reason(q))
    P=np.asarray(q.exterior.coords[:-1],float)
    tri=earcut.triangulate_float64(P,np.array([len(P)],dtype=np.uint32)).reshape(-1,3)
    m=Prototype(name)
    def pt(i,d):
        u,v=P[i]
        if axis=='z':return (u,v,(d-.5)*length)
        return (u,d*length,-v)
    for i,j,k in tri:
        m.face(pt(i,1),pt(j,1),pt(k,1))
        m.face(pt(k,0),pt(j,0),pt(i,0))
    for i in range(len(P)):
        j=(i+1)%len(P)
        m.face(pt(i,0),pt(j,0),pt(j,1),pt(i,1))
    return m.finish()
BOX=extrusion('box',[(-.5,0),(.5,0),(.5,1),(-.5,1)])
SLOPE=extrusion('slope',[(-.5,0),(.5,0),(.5,.12),(-.5,1)])
TRI=extrusion('tri',[(-.5,0),(.5,0),(0,1)])
@lru_cache(None)
def hip(end=.30):
    name='hip'+str(end)
    m=Prototype(name)
    a=(-.5,0,-.5);b=(.5,0,-.5);c=(.5,0,.5);d=(-.5,0,.5)
    e=(-end,1,0);f=(end,1,0)
    m.face(a,b,c,d)
    m.face(a,e,f,b);m.face(c,f,e,d)
    m.face(d,e,a);m.face(b,f,c)
    return m.finish()
@lru_cache(None)
def turn(n=16,top=1.,rounding=False):
    m=Prototype(f'turn{n}_{top}_{int(rounding)}')
    for j in range(n):
        a=2*pi*j/n;b=2*pi*(j+1)/n
        A=(.5*cos(a),0,.5*sin(a));B=(.5*cos(b),0,.5*sin(b))
        C=(top*A[0],1,top*A[2]);D=(top*B[0],1,top*B[2])
        m.face((0,0,0),A,B)
        if top>.001:m.face((0,1,0),D,C)
        if top==0:m.face(A,C,B)
        elif rounding:
            u=.5*(1-top);d=hypot(1,u)
            na=(cos(a)/d,u/d,sin(a)/d);nb=(cos(b)/d,u/d,sin(b)/d)
            m.face(A,C,D,B,normal=[na,na,nb,nb])
        else:m.face(A,C,D,B)
    return m.finish()
def cyl(n=16):return turn(n,1.,True)
@lru_cache(None)
def dome(n=24,steps=8,portion=360,flat=False):
    """Revolved cap, optionally a half pointed along local +X; height is unit."""
    m=Prototype(f'dome{n}_{steps}_{portion}_{int(flat)}')
    def pt(a,b):return (.5*cos(a)*cos(b),sin(b),.5*sin(a)*cos(b))
    def nm(a,b):
        r=cos(b);s=.5*sin(b);d=hypot(r,s)
        return (r*cos(a)/d,s/d,r*sin(a)/d)
    for i in range(n):
        a=radians(portion)*(i/n-.5);b=radians(portion)*((i+1)/n-.5)
        m.face((0,0,0),pt(a,0),pt(b,0))
        for j in range(steps):
            u=pi*.5*j/steps;v=pi*.5*(j+1)/steps
            pairs=[(a,u),(a,v),(b,v),(b,u)]
            if j==steps-1:pairs.pop(2)
            m.face(*[pt(*p) for p in pairs],normal=None if flat else [nm(*p) for p in pairs])
    if portion==180:
        for j in range(steps):
            v=pi*.5*j/steps;w=pi*.5*(j+1)/steps
            for s in [-1,1]:
                a=pt(pi*.5*s,v);b=pt(pi*.5*s,w)
                if s>0:m.face((0,0,0),a,b)
                else:m.face((0,0,0),b,a)
    return m.finish()
@lru_cache(None)
def frame(ratio=.1,n=10):
    a=[(cos(i*pi/n)*.5,sin(i*pi/n)) for i in range(n+1)]
    return extrusion('archring'+str(ratio)+'_'+str(n),a+[(x*(1-ratio),y*(1-ratio)) for x,y in reversed(a)])
@lru_cache(None)
def spandrel(n=12):
    a=[(cos(i*pi/n)*.5,sin(i*pi/n)*.91) for i in range(n+1)]
    return extrusion('archcut'+str(n),[(-.5,1),(.5,1)]+a)
@lru_cache(None)
def fan(n=12):
    return extrusion('fan'+str(n),[(cos(i*pi/n)*.5,sin(i*pi/n)) for i in range(n+1)])
@lru_cache(None)
def arch(fill=.36,n=10):
    a=[(cos(i*pi/n)*.5,1-fill+sin(i*pi/n)*fill) for i in range(n+1)]
    return extrusion('opening'+str(fill)+'_'+str(n),[(-.5,0),(.5,0)]+a)
@lru_cache(None)
def archbay(thickness=.18,spring=.52,n=10):
    a=[(cos(i*pi/n)*(.5-thickness),spring+sin(i*pi/n)*(.90-spring)) for i in range(n+1)]
    return extrusion('arcade'+str(thickness)+'_'+str(spring)+'_'+str(n),
            [(-.5,0),(-.5,1),(.5,1),(.5,0),(.5-thickness,0)]+a+[(-.5+thickness,0)])
@lru_cache(None)
def tapered(s):
    return extrusion('batter'+str(s),[(-.5,0),(.5,0),(.5*s,1),(-.5*s,1)])
@lru_cache(None)
def taper4(r=.1):
    m=Prototype('shaft'+str(r))
    for j in range(4):
        a=[(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]
        x,z=a[j];u,v=a[(j+1)%4]
        m.face((x,0,z),(x*r,1,z*r),(u*r,1,v*r),(u,0,v))
        m.face((0,0,0),(x,0,z),(u,0,v));m.face((0,1,0),(u*r,1,v*r),(x*r,1,z*r))
    return m.finish()
@lru_cache(None)
def tilt(drop):
    # Rectangular coping or beam rising from left to right by drop.
    return extrusion('tilt'+str(drop),[(-.5,0),(.5,drop),(.5,1+drop),(-.5,1)])
@lru_cache(None)
def blob(kind=0):
    r=Random(23+kind)
    m=Prototype('blob'+str(kind))
    n=7 if kind else 6
    rings=[(0,.18),(.25,.48),(.58,.5),(.85,.31),(1,.09)] if kind else [(0,.32),(.16,.5),(.58,.37),(.85,.19),(1,.04)]
    g=[]
    for j,(y,radius) in enumerate(rings):
        q=[]
        for i in range(n):
            a=(i+.14*j)*2*pi/n
            d=radius*r.uniform(.76,1.16)
            q.append((cos(a)*d,y+r.uniform(-.07,.07),sin(a)*d))
        g.append(q)
    for i in range(n):
        k=(i+1)%n
        for j in range(len(g)-1):m.face(g[j][i],g[j+1][i],g[j+1][k],g[j][k])
        m.face((0,0,0),g[0][i],g[0][k]);m.face((0,1,0),g[-1][k],g[-1][i])
    return m.finish()
# Every placement retains both its high-level family and a visibility range.
# Range 0 = skyline, 1 = 1 km, 2 = 310 m, 3 = nearby, 4 = foreground.
records=defaultdict(list)
family='settlement'
def group(name):
    global family
    family=name
def write(shape,surface,x,y,z,w,h,d,a,color,lod):
    if min(w,h,d)<=0:raise ValueError((shape,surface,x,y,z,w,h,d))
    records[(family,shape,lod)].append([round(x,3),round(y,3),round(z,3),
        round(w,3),round(h,3),round(d,3),round(a%360,2),color,SURFACES.index(surface)])
class Local:
    """Local +x aligns with plan direction. Local +z points right on the plan."""
    __slots__=('x','y','z','a','c','s','k')
    def __init__(self,x=0,y=0,z=0,a=0,k=1):
        self.x=x;self.y=y;self.z=z;self.a=a;self.k=k
        self.c=cos(radians(a))*k;self.s=sin(radians(a))*k
    def world(self,u,v):return self.x+u*self.c-v*self.s,self.z+u*self.s+v*self.c
    def h(self,u=0,v=0):return (ground(*self.world(u,v))-self.y)/self.k
    def sub(self,x,y,z,a=0,k=1):
        p,q=self.world(x,z);return Local(p,self.y+y*self.k,q,self.a+a,self.k*k)
    def put(self,shape,x,y,z,w,h,d,c=IVORY,surface='lime',a=0,lod=0):
        u,v=self.world(x,z)
        write(shape,surface,u,self.y+y*self.k,v,w*self.k,h*self.k,d*self.k,self.a+a,c,lod)
    def box(self,*args,**kwargs):self.put(BOX,*args,**kwargs)
    def drum(self,x,y,z,w,h,color=CHALK,surf='brick',n=16,lod=0,depth=None,a=0):
        self.put(cyl(n),x,y,z,w,h,depth or w,color,surf,a,lod)
    def houseRoof(self,x,y,z,w,h,d,c=ROOF,a=0,lod=0,surf='clay',style=.25):
        self.put(hip(style),x,y,z,w,h,d,c,surf,a,lod)
    def deck(self,x,y,z,w,d,c=CHALK,surf='pave',depth=4,lod=0):
        self.box(x,y-depth,z,w,depth,d,c,surf,lod=lod)
    def row(self,p,q,y,w,h,c=IVORY,surf='ashlar',lod=0):
        l=math.dist(p,q)
        if l<.003:return
        self.box((p[0]+q[0])/2,y,(p[1]+q[1])/2,l,h,w,c,surf,bearing(p,q),lod)
    def beam(self,p,q,w,c=IVORY,surf='oak',lod=1):
        x,y,z=p;u,v,t=q
        dist=hypot(x-u,z-t)
        if dist<.002:self.box(x,min(y,v),z,w,abs(v-y),w,c,surf,lod=lod)
        else:self.put(tilt(round((v-y)/w,1)),(x+u)/2,y-w*.5,(z+t)/2,dist,w,w,c,surf,bearing((x,z),(u,t)),lod)
def bearing(p,q):return math.degrees(atan2(q[1]-p[1],q[0]-p[0]))
def walkline(points,step=6):
    for a,b in zip(points,points[1:]):
        l=math.dist(a,b);n=max(1,math.ceil(l/step))
        for i in range(n):yield (a[0]+(b[0]-a[0])*(i+.5)/n,a[1]+(b[1]-a[1])*(i+.5)/n,bearing(a,b),l/n)
def base(x,z,a=0,k=1):return Local(x,ground(x,z),z,a,k)
def tree(p,x,z,r=2,k=1,y=None,level=0,detail=True):
    if y is None:y=p.h(x,z)
    col=choose((0x676c34,0x606933,0x445d31,0x697641,0x7c753b,0x59602d,0x42582c,0x77803c))
    amp=span(.87,1.18)
    if k==0:
        col=choose((0x273e2c,0x213d2f,0x33492c,0x354535))
        h=r*8.1*amp
        p.put(blob(0),x,y+.15,z,r*1.82,h,r*1.82,col,'leaf',span(0,180),level)
    else:
        h=(2.3 if k==1 else 1.8)*r*amp
        p.put(blob(1+k%3),x,y+r*.55,z,r*2.1,h*.86,r*1.94,col,'leaf',span(0,180),level)
        if detail:
            p.drum(x,y-.24,z,r*.18,h*.9,0x634832,'oak',6,2)
            for j in range(3):
                d=j*2.094
                p.put(blob(2),x+cos(d)*r*.62,y+r*span(.65,1.04),z+sin(d)*r*.61,r*1.22,h*.64,r*1.32,tint(col,span(.87,1.18)),'leaf',j*78,2)
def export():
    result={'surfaces':SURFACES,'shapes':prototypes,'draws':[[f,shape,lod,instances] for (f,shape,lod),instances in records.items()]}
    (BUILD/'objects.json').write_text(json.dumps(result,separators=(',',':')),encoding='utf8')
    stats=Counter()
    bylevel=Counter()
    for (fam,shape,lod),values in records.items():
        tris=len(prototypes[shape][2])//3*len(values)
        stats[fam]+=tris;bylevel[lod]+=tris
    print(len(prototypes),'shapes',len(records),'groups',sum(map(len,records.values())),'placements',sum(stats.values()),'raw triangles')
    report={'byName':stats,'byDistance':bylevel,'instances':sum(map(len,records.values())),'triangles':sum(stats.values())}
    (QA/'geometry.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    print(stats,bylevel)

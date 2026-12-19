"""Geometry in metres, X along Hagia Sophia towards the apse, Y south aisle,
Z up. Azimuth of X is 123.5° from north. Pivot at dome axis on the marble floor.
Primitives declare outward-facing normals, source winding is mathematical CCW.
The binary output flips winding for Unreal, uses metres and keeps per-corner UVs.
"""
from pathlib import Path
from collections import defaultdict,Counter
from math import *
import numpy as np
import json,struct,hashlib,re,sys,os,random
ROOT=Path(__file__).resolve().parent.parent
ART=ROOT/'Art'
DATA=ART/'Scene'
TEXTURES=ART/'Textures'
SHARED=ART/'Shared'
OUT=ROOT/'Checks'
TESTS=ROOT/'Saved'/'DistrictReview'
for p in (DATA,TEXTURES,OUT,TESTS):p.mkdir(exist_ok=True,parents=True)
sys.path.insert(0,str(ROOT.parent/'City'/'Build'/'lib'))
import mapbox_earcut as earcut
def digest(data):return hashlib.sha256(data).hexdigest()
def writebytes(path,data):
    if path.exists() and path.stat().st_size==len(data) and digest(path.read_bytes())==digest(data):return
    tmp=path.with_suffix(path.suffix+'.part')
    tmp.write_bytes(data)
    tmp.replace(path)
def emit(path,data):writebytes(path,json.dumps(data,ensure_ascii=False,indent=1).encode('utf8'))
def srgb(v):
    v=np.array(v)/255.
    return np.where(v>.04045,((v+.055)/1.055)**2.4,v/12.92)
def linear(hexcode):
    return tuple(srgb([(hexcode>>16)&255,(hexcode>>8)&255,hexcode&255]))
def matfactors(s):
    if s in surfaces:return surfaces[s].get('metres',[1,1])
    return [1.,1.]
def tone(rgb):
    return tuple(round(float(np.clip(k*255,0,255))) for k in rgb)
def normalized(v):
    v=np.array(v,dtype='f')
    return v/max(1e-8,sqrt(v.dot(v)))
def rot(x,y,a):
    a=radians(a)
    return (x*cos(a)-y*sin(a),x*sin(a)+y*cos(a))
def seedfor(name):return int.from_bytes(hashlib.blake2b(name.encode('utf8'),digest_size=4).digest(),'little')
def local(east,south):return rot(east,south,-33.5)
def angled(a):return (cos(radians(a)),sin(radians(a)))
def flatproject(v,n):
    # Vertical courses on walls, plan view on floors.
    i=np.argmax(np.abs(n))
    if i==2:return v[:,[0,1]]
    if i==1:return v[:,[0,2]]*[1.,-1.]
    return v[:,[1,2]]*[1.,-1.]
surfaces={}
def finish(name,color=0xffffff,rough=.68,metal=0.,repeat=(1.,1.),**kw):
    rec=dict(color=[round(float(c),5) for c in (linear(color) if isinstance(color,int) else color[:3])],rough=rough,metal=metal,metres=repeat,**kw)
    surfaces[name]=rec
    return name
finish('Collision',0xcc1010)
lights=[]
def lamp(p,kind='Oil',lumens=100,radius=563,temp=2400):
    lights.append([*p,kind,lumens,radius,temp])
chunks=[]
mesh_records={}
def matches_piece(name,info,payload,signature):
    # The pier's water contacts are a separate, non-mesh table. A skiff's
    # collision cloud has its own second digest in ships.py. Validate both
    # conventions so these assets can safely be used for staged bakes.
    def stamp(row):
        return digest(json.dumps(row,sort_keys=True).encode()+payload)
    if stamp(info)==signature:
        return True
    if name=='TimberPier' and 'wetSupports' in info:
        return stamp({k:v for k,v in info.items() if k!='wetSupports'})==signature
    if name in ('LittleCoaster','MarketSkiff0','MarketSkiff1','MarketSkiff2') and len(info.get('convex',()))==1:
        original=stamp({k:v for k,v in info.items() if k!='convex'})
        return digest((original+json.dumps(info['convex'][0],separators=(',',':'))).encode())==signature
    return False


def place(name,xyz=(0.,0.,0.),yaw=0,scale=(1.,1.,1.),limit=0,static=True,style=''):
    if isinstance(scale,(float,int)):scale=(scale,)*3
    chunks.append([name,*[round(float(t),5) for t in (*xyz,yaw,*scale,limit)],static,style])
def inspection(name,points):emit(TESTS/(name+'.json'),dict(stops=points))
def stop(name,x,y,z=0,pitch=4,yaw=0,wait=1.1,warp=True,night=False):
    return [name,x,y,z,pitch,yaw,wait,warp,night]
def publish(start,aim=(0,0),sun=(-33,-80),extra=None):
    files={q for mesh in mesh_records.values() for q in mesh['materials']}
    if extra:
        for rec in extra.get('people',[]):files.update(rec['materials'])
    if files-set(surfaces):raise ValueError('unregistered '+str(files-set(surfaces)))
    transparent=[(name,m) for name,r in mesh_records.items() if r['nanite']
                 for m in r['materials'] if surfaces[m].get('opacity',1.)<1.]
    if transparent:raise ValueError('Separate translucent surfaces from Nanite '+str(transparent))
    missing={w[0] for w in chunks}-set(mesh_records)
    if missing:raise ValueError('missing meshes '+str(missing))
    table=dict(start=start,aim=aim,sun=sun,materials={q:surfaces[q] for q in sorted(files)},meshes=mesh_records,actors=chunks,lights=lights)
    if extra:table.update(extra)
    emit(DATA/'world.json',table)
    totals=Counter()
    for row in chunks:totals[row[0]]+=mesh_records[row[0]]['triangles']
    report={'objects':len(chunks),'unique':len(mesh_records),'materials':len(files),'lights':len(lights),
        'placed triangles':sum(totals.values()),'unique triangles':sum(q['triangles'] for q in mesh_records.values()),
        'contributions':totals.most_common()}
    print({k:v for k,v in report.items() if k!='contributions'})
    emit(OUT/'Census.json',report)
    return table
VERTEX=np.dtype([('pos','<3f'),('normal','<3f'),('uv','<2f'),('detail','<2f'),('rgba','4u1')])
assert VERTEX.itemsize==44
class Piece:
    """A reusable architecture mesh. Collision meshes can be independent from art."""
    def __init__(self,name,mode='Art',cast=True,df=True,nanite=True):
        if name in mesh_records:raise ValueError('duplicate model '+name)
        assert mode in ('Art','Solid','Proxy','Invisible')
        self.name=name;self.mode=mode;self.cast=cast;self.df=df;self.nanite=nanite
        self.batches=[];self.surfaces={};self.vertices=0
        self.rng=random.Random(seedfor(name));self.cutoff=0
        self.reset()
    def reset(self):
        self.P=[];self.N=[];self.T=[];self.D=[];self.C=[];self.I=[]
    def slot(self,mat):
        if mat not in self.surfaces:self.surfaces[mat]=len(self.surfaces)
        return self.surfaces[mat]
    def raw(self,mat,position,normal,uv,triangles,colors=None,detail=None,clockwise=False):
        """Fast bulk path for imported or parametric meshes."""
        n=len(position)
        verts=np.empty(n,dtype=VERTEX)
        verts['pos']=position;verts['normal']=normal;verts['uv']=uv
        verts['detail']=detail if detail is not None else uv
        verts['rgba']=colors if colors is not None else 255
        faces=np.empty((len(triangles),4),dtype='<i4')
        faces[:,:3]=np.asarray(triangles)[:,::1 if clockwise else -1]+self.vertices
        faces[:,3]=self.slot(mat)
        self.batches.append((verts,faces))
        self.vertices+=n
    def face(self,mat,pts,uv=None,n=None,color=(255,255,255,255),detail=None,rev=False):
        if len(pts)<3:return
        if n is None:
            a,b,c=pts[:3]
            x=b[0]-a[0];y=b[1]-a[1];z=b[2]-a[2]
            u=c[0]-a[0];v=c[1]-a[1];w=c[2]-a[2]
            h,j,k=y*w-z*v,z*u-x*w,x*v-y*u
            r=sqrt(h*h+j*j+k*k)
            if r<1e-10:return
            n=(h/r,j/r,k/r)
        row=isinstance(n[0],(list,tuple,np.ndarray))
        if detail is None:
            a=n[0] if row else n
            if abs(a[2])>=max(abs(a[1]),abs(a[0])):detail=[(x,y) for x,y,z in pts]
            elif abs(a[1])>=abs(a[0]):detail=[(x,-z) for x,y,z in pts]
            else:detail=[(y,-z) for x,y,z in pts]
        if uv is None:
            u,v=matfactors(mat)
            uv=[(x/u,y/v) for x,y in detail]
        N=len(pts);p=len(self.P)
        self.P.extend(pts);self.T.extend(uv);self.D.extend(detail)
        self.N.extend(n if row else [n]*N)
        self.C.extend(color if isinstance(color[0],(list,tuple,np.ndarray)) else [color]*N)
        f=self.slot(mat)
        for i in range(1,N-1):
            self.I.append((p,p+i,p+i+1,f) if rev else (p,p+i+1,p+i,f))
    def flush(self):
        if not self.P:return
        verts=np.empty(len(self.P),dtype=VERTEX)
        verts['pos']=self.P;verts['normal']=self.N;verts['uv']=self.T;verts['detail']=self.D;verts['rgba']=self.C
        faces=np.array(self.I,dtype='<i4')
        faces[:,:3]+=self.vertices
        self.vertices+=len(verts)
        self.batches.append((verts,faces))
        self.reset()
    def save(self,auto=True,at=(0.,0.,0.),yaw=0.,limit=0):
        self.flush()
        if not self.batches:raise ValueError('empty piece '+self.name)
        V=np.concatenate([v for v,f in self.batches])
        F=np.concatenate([f for v,f in self.batches])
        self.batches.clear()
        if not np.isfinite(V['pos']).all() or not np.isfinite(V['normal']).all() or not np.isfinite(V['uv']).all():raise ValueError('nonfinite '+self.name)
        if F[:,:3].min()<0 or F[:,:3].max()>=len(V):raise ValueError('invalid indices')
        # Remove degenerate triangles without relying on the engine reducer.
        a,b,c=V['pos'][F[:,0]],V['pos'][F[:,1]],V['pos'][F[:,2]]
        area=np.cross(b-a,c-a)
        ok=np.einsum('ij,ij->i',area,area)>1e-16
        F=F[ok]
        # Lumen excludes tiny or intentionally open geometry where requested.
        proxy=self.mode in ('Proxy','Invisible')
        meta=dict(materials=list(self.surfaces),nanite=bool(self.nanite and not proxy and len(F)>=64),collision=self.mode in ('Solid','Proxy','Invisible'),
            proxy=proxy,cast=bool(self.cast and not proxy),df=bool(self.df and not proxy),triangles=len(F),bbox=[np.round(V['pos'].min(0),4).tolist(),np.round(V['pos'].max(0),4).tolist()])
        payload=struct.pack('<4i',115023,len(V),len(F),len(self.surfaces))+V.tobytes()+F.tobytes()
        meta['hash']=digest(json.dumps(meta,sort_keys=True).encode()+payload)
        mesh_records[self.name]=meta
        writebytes(DATA/(self.name+'.regia'),payload)
        if auto:place(self.name,at,yaw,limit=limit)
        return self.name

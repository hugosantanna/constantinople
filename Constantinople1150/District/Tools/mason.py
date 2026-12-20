"""Construction kit for the walk. All dimensions in metres, Z is vertical.
The front of a shop or loggia faces local +Y. Rotation is clockwise in plan.
"""
from stonework import *
from functools import lru_cache
from itertools import product
import math
WHITE=(255,255,255,255)
def shade(v=1.,warm=0.,alpha=1.):
    if isinstance(v,(list,tuple,np.ndarray)):return v if len(v)==4 else (*v,255)
    channel=lambda x:max(0,min(255,int(x*255.+.5)))
    return channel(v+warm*.45),channel(v),channel(v-warm),channel(alpha)
def dim(c,v=.9):
    return tuple(max(0,min(255,round(i*v))) for i in c[:3])+(c[3],)
def mix(a,b,t):return a+(b-a)*t
def blend(a,b,t):return tuple(x+(y-x)*t for x,y in zip(a,b))
def unit(v):
    l=hypot(*v)
    return tuple(k/l for k in v) if l>1e-8 else (0.,0.,1.)
def cross(a,b):
    x,y,z=a;u,v,w=b
    return (y*w-z*v,z*u-x*w,x*v-y*u)
def dot(a,b):return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
def minus(a,b):return tuple(x-y for x,y in zip(a,b))
def plus(a,b):return tuple(x+y for x,y in zip(a,b))
def times(v,t):return tuple(x*t for x in v)
def circle(x,y,r,a,z):return (x+r*cos(a),y+r*sin(a),z)
def signedsweep(section):
    return sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(section,section[1:]+section[:1]))*.5
@lru_cache(None)
def triangulate(section):
    pts=np.asarray(section,dtype='f8')
    return earcut.triangulate_float64(pts,np.array([len(pts)],'u4')).reshape(-1,3).tolist()
@lru_cache(None)
def bevel_indices():
    # A tuple (corner, axis) describes a vertex on a chamfered cube. Three
    # such vertices surround each original uncut corner.
    faces=[]
    for i in range(3):
        j=(i+1)%3;k=(i+2)%3
        for s in (-1,1):
            face=[]
            for first,second in [(-1,-1),(1,-1),(1,1),(-1,1)]:
                c=[0,0,0];c[i]=s;c[j]=first;c[k]=second*s
                face.append((tuple(c),i))
            faces.append((face,0,i))
        for a,b in product((-1,1),repeat=2):
            face=[]
            for t,axis in [(-1,j),(1,j),(1,k),(-1,k)]:
                c=[0,0,0];c[i]=t;c[j]=a;c[k]=b
                face.append((tuple(c),axis))
            faces.append((face[::-1] if a*b>0 else face,1,j))
    for corner in product((-1,1),repeat=3):
        faces.append(([(corner,i) for i in ((0,1,2) if corner[0]*corner[1]*corner[2]>0 else (0,2,1))],2,0))
    return faces
class Frame:
    __slots__=('mesh','x','y','z','a','c','s','k')
    def __init__(self,mesh,x=0.,y=0.,z=0.,a=0.,k=1.):
        self.mesh=mesh;self.x=x;self.y=y;self.z=z;self.a=a;self.k=k
        self.c=cos(radians(a))*k;self.s=sin(radians(a))*k
    def pt(self,x,y,z):return (self.x+x*self.c-y*self.s,self.y+x*self.s+y*self.c,self.z+z*self.k)
    def dir(self,x,y,z):return ((x*self.c-y*self.s)/self.k,(x*self.s+y*self.c)/self.k,z)
    def sub(self,x=0.,y=0.,z=0.,a=0.,k=1.,mesh=None):return Frame(mesh or self.mesh,*self.pt(x,y,z),self.a+a,self.k*k)
    @property
    def rng(self):return self.mesh.rng
    def face(self,m,pts,c=WHITE,uv=None,normal=None,detail=None):
        ns=normal
        if normal is not None:
            if isinstance(normal[0],(tuple,list,np.ndarray)):ns=[self.dir(*v) for v in normal]
            else:ns=self.dir(*normal)
        colors=c if isinstance(c,(list,tuple,np.ndarray)) and isinstance(c[0],(tuple,list,np.ndarray)) else shade(c)
        self.mesh.face(m,[self.pt(*v) for v in pts],uv,ns,colors,detail)
    def instance(self,key,x=0,y=0,z=0,a=0,k=1.,limit=0.,static=True,style=''):
        if isinstance(k,(int,float)):k=(k,)*3
        place(key,self.pt(x,y,z),self.a+a,tuple(self.k*d for d in k),limit,static,style)
    def box(self,m,x,y,z,w,d,h,b=0.,c=WHITE,chip=0.,grain=0,offset=None,omit=()):
        """A dressed block. Vertical origin at the bottom. b is the bevel width.
        Texture grain 1 follows X, 2 follows Y, 3 follows Z. Omit face ids 0..5.
        """
        if min(w,h,d)<.00001:raise ValueError((self.mesh.name,m,x,y,z,w,d,h))
        c=shade(c);w*=.5;d*=.5;h*=.5;z+=h
        b=min(b,w*.78,d*.78,h*.78)
        half=(w,d,h)
        centre=(x,y,z)
        seeds={}
        if b>0 and chip>0:
            for s in product((-1,1),repeat=3):seeds[s]=min(self.rng.uniform(1.-chip*.47,1.+chip),min(half)*.86/b)
        points={}
        u,v=matfactors(m)
        if offset is True:offset=(self.rng.random(),self.rng.random())
        ofx,ofy=offset or (0.,0.)
        # Turn a selected panel through 90 degree steps. The two halves
        # of explicitly paired bookmatched panels keep their authored UVs.
        rotate=0
        if offset and not grain and m in ('Proconnesian','Pavonazzetto','Giallo','Verde','Porphyry','Black','RedMarble','Cipollino','Alabaster'):
            rotate=int(47.*ofx+17.*ofy)%4
        simple=not grain and not offset
        if b<=0:
            pts=[self.pt(x+u,y+v,z+s) for u,v,s in ((-w,-d,-h),(w,-d,-h),(w,d,-h),(-w,d,-h),(-w,-d,h),(w,-d,h),(w,d,h),(-w,d,h))]
            indices=((0,4,7,3),(1,2,6,5),(0,1,5,4),(3,7,6,2),(0,3,2,1),(4,5,6,7))
            for j,ids in enumerate(indices):
                if j in omit:continue
                ps=[pts[i] for i in ids]
                if simple:self.mesh.face(m,ps,color=c)
                else:
                    uv=[]
                    for i in ids:
                        a,l,t=pts[i]
                        ux=((a-self.x)*self.c+(l-self.y)*self.s)/self.k
                        uy=(-(a-self.x)*self.s+(l-self.y)*self.c)/self.k
                        axis=j//2
                        s1,s2=((uy,-t),(ux,-t),(ux,uy))[axis]
                        if grain==1 and axis!=0:s1,s2=(t if axis==1 else uy),ux
                        if grain==2 and axis!=1:s1,s2=(t if axis==0 else ux),uy
                        if rotate:s1,s2=((s1,s2),(-s2,s1),(-s1,-s2),(s2,-s1))[rotate]
                        uv.append((s1/u+ofx,s2/v+ofy))
                    self.mesh.face(m,ps,uv=uv,color=c)
            return
        for i,(face,edge,axis) in enumerate(bevel_indices()):
            if not edge and i in omit:continue
            ps=[];uv=[]
            for key in face:
                part=points.get(key)
                if part is None:
                    corner,side=key
                    q=b*seeds.get(corner,1.)
                    point=tuple(centre[j]+corner[j]*(half[j]-(q if side!=j else 0.)) for j in range(3))
                    part=(point,self.pt(*point));points[key]=part
                ps.append(part[1])
                if not simple:
                    ux,uy,t=part[0]
                    s1,s2=((uy,-t),(ux,-t),(ux,uy))[axis]
                    if grain==1 and axis!=0:s1,s2=(t if axis==1 else uy),ux
                    if grain==2 and axis!=1:s1,s2=(t if axis==0 else ux),uy
                    if rotate:s1,s2=((s1,s2),(-s2,s1),(-s1,-s2),(s2,-s1))[rotate]
                    uv.append((s1*self.k/u+ofx,s2*self.k/v+ofy))
            self.mesh.face(m,ps,uv=None if simple else uv,color=c if not edge else dim(c,1.035 if edge==1 else .96))
    def slab(self,m,x,y,z,w,d,h=.17,b=0.,**kw):self.box(m,x,y,z-h,w,d,h,b,**kw)
    def beam(self,m,a,b,w,d=None,c=WHITE,square=True,n=8,uvseed=0.,end=None):
        """Oriented timber or rounded dowel, grain aligned to the long axis."""
        vec=minus(b,a);length=hypot(*vec)
        if length<1e-5:return
        axis=unit(vec);ref=(0.,0.,1.) if abs(axis[2])<.98 else (1.,0.,0.)
        side=unit(cross(axis,ref));up=cross(axis,side)
        if d is None:d=w
        c=shade(c);u,v=matfactors(m)
        if square:profile=[(-1,-1),(1,-1),(1,1),(-1,1)]
        else:profile=[(cos(t*tau/n),sin(t*tau/n)) for t in range(n)]
        def point(q,r,f=1.):
            return tuple(q[i]+side[i]*w*.5*f*r[0]+up[i]*d*.5*f*r[1] for i in range(3))
        left=[point(a,r) for r in profile];right=[point(b,r,end or 1.) for r in profile]
        self.face(m,left[::-1],c);self.face(m,right,c)
        s=0.
        for j in range(len(profile)):
            k=(j+1)%len(profile)
            l=dist(left[j],left[k])
            uv=[(uvseed+s/u,0.),(uvseed+(s+l)/u,0.),(uvseed+(s+l)/u,length/v),(uvseed+s/u,length/v)]
            normal=None
            if not square:
                a1=unit(minus(left[j],a));a2=unit(minus(left[k],a))
                normal=[a1,a2,a2,a1]
            self.face(m,[left[j],left[k],right[k],right[j]],c,uv,normal);s+=l
    def rod(self,m,a,b,r,c=WHITE,n=8,end=None):self.beam(m,a,b,2*r,c=c,square=False,n=n,end=end)
    def lathe(self,m,x,y,z,profile,n=20,c=WHITE,caps=True,smooth=True,a=0.,span=360.,phase=0.,warp=0.):
        """Rotational profile as (z, radius), positive sweep. Open-top vessels
        may continue down the inner surface after crossing the rim.
        """
        angle=radians(a);dx=radians(span)/n
        u,v=matfactors(m)
        r=max(b for t,b in profile)
        rings=[];directions=[];c=shade(c)
        for j in range(n+1):
            t=angle+dx*j;ct,st=cos(t),sin(t)
            deformed=1.+warp*(.52*sin(4*t+.34)+.27*sin(7*t+1.2)+.6*sin(2*t))
            rings.append([(x+radius*deformed*ct,y+radius*deformed*st,z+h) for h,radius in profile])
            directions.append((ct,st))
        h=0
        for k,((z0,r0),(z1,r1)) in enumerate(zip(profile,profile[1:])):
            slope=unit((z1-z0,r0-r1))
            length=hypot(z1-z0,r1-r0)
            if length<1e-6 or max(r0,r1)<.0001:continue
            for j in range(n):
                l=r*dx*j;du=r*dx
                pts=[rings[j][k],rings[j+1][k],rings[j+1][k+1],rings[j][k+1]]
                normal=None
                uv=[(phase+l/u,-h/v),(phase+(l+du)/u,-h/v),(phase+(l+du)/u,-(h+length)/v),(phase+l/u,-(h+length)/v)]
                if smooth:
                    normal=[(directions[i][0]*slope[0],directions[i][1]*slope[0],slope[1]) for i in (j,j+1,j+1,j)]
                if r0<.00001 or r1<.00001:
                    drop=0 if r0<.00001 else 3
                    pts.pop(drop);uv.pop(drop)
                    if normal:normal.pop(drop)
                self.face(m,pts,c,uv,normal)
            h+=length
        if caps:
            for j,k in ((0,-1),(-1,1)):
                if profile[j][1]<1e-6:continue
                centre=(x,y,z+profile[j][0])
                for i in range(n):
                    self.face(m,[centre,rings[i][j],rings[i+1][j]] if k==1 else [centre,rings[i+1][j],rings[i][j]],c)
    def drum(self,m,x,y,z,r,h,n=18,c=WHITE,top=None,b=0.,smooth=True,a=0.):
        t=top if top is not None else r
        section=[(0,r),(h,t)] if not b else [(0,r-b),(b,r),(h-b,t),(h,t-b)]
        self.lathe(m,x,y,z,section,n,c,smooth=smooth,a=a)
    def round(self,m,x,y,z,r,height=None,n=14,c=WHITE):
        height=height if height is not None else 2*r
        steps=max(4,n//2)
        self.lathe(m,x,y,z,[(height*(.5-.5*cos(i*pi/steps)),r*sin(i*pi/steps)) for i in range(steps+1)],n,c,False)
    def ring(self,m,x,y,z,r,t,n=20,sides=7,c=WHITE,a=0.,span=360.):
        self.lathe(m,x,y,z,[(t*sin(tau*i/sides),r+t*cos(tau*i/sides)) for i in range(sides+1)],n,c,False,a=a,span=span)
    def profile(self,m,section,y,d,c=WHITE,ends=True):
        """Extrude an outline in the local XZ plane along local Y."""
        loop=list(section)
        if signedsweep(loop)<0:loop.reverse()
        front=[(u,y+d*.5,v) for u,v in loop];back=[(u,y-d*.5,v) for u,v in loop]
        if ends:
            for t in triangulate(tuple(tuple(p) for p in loop)):
                self.face(m,[back[i] for i in t],c)
                self.face(m,[front[i] for i in t[::-1]],c)
        for i in range(len(loop)):
            j=(i+1)%len(loop)
            self.face(m,[back[i],front[i],front[j],back[j]],c)
    def arch(self,m,x,y,z,r,d,thick,c=WHITE,n=20,start=0,span=180,rise=None,*,cut=None):
        rise=r if rise is None else rise
        p=[radians(start+span*i/n) for i in range(n+1)]
        outline=[(x+r*cos(a),z+rise*sin(a)) for a in p]+[(x+(r+thick)*cos(a),z+(rise+thick)*sin(a)) for a in p[::-1]]
        if cut is not None:
            outline=cut(outline)
            if not outline:return
        self.profile(m,outline,y,d,c)
    def spandrel(self,m,x,y,z,r,d,top,n=24,c=WHITE,rise=None):
        rise=r if rise is None else rise
        assert top>z+rise
        self.profile(m,[(x+r*cos(i*pi/n),z+rise*sin(i*pi/n)) for i in range(n+1)]+[(x-r,top),(x+r,top)],y,d,c)
    def voussoirs(self,m,x,y,z,r,d,t,n=19,accent=None,every=4,c=.93,rise=None,gap=.01,*,cut=None):
        for i in range(n):
            piece=(accent if accent and (i-n//2)%every==0 else m)
            thick=t*(1.14 if i==n//2 else 1.)
            # Draw both variations even when a shared stone replaces this one.
            self.arch(piece,x,y,z,r,d+self.rng.uniform(-.01,.01),thick,c*self.rng.uniform(.79,1.08),
                      3,i*180/n+gap*90/(pi*r),180/n-gap*180/(pi*r),rise,cut=cut)
    def floorpoly(self,m,outline,z,depth=.2,c=WHITE):
        outline=list(outline)
        if signedsweep(outline)<0:outline.reverse()
        top=[(x,y,z) for x,y in outline];low=[(x,y,z-depth) for x,y in outline]
        for tri in triangulate(tuple(tuple(a) for a in outline)):
            self.face(m,[top[i] for i in tri],c)
            self.face(m,[low[i] for i in tri[::-1]],c)
        for i in range(len(top)):self.face(m,[low[i-1],low[i],top[i],top[i-1]],c)
if __name__=='__main__':
    # Verify outer normals for every facet of a bevelled and square block.
    for b in [0,.05]:
        geom=Piece('test')
        f=Frame(geom);f.box('test',0,0,-.5,1,1,1,b)
        for p,n in zip(geom.P,geom.N):
            assert dot(p,n)>.44,(p,n)
    print('block orientation passed')

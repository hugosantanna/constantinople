"""Light mesh kit: face lists with per-corner sRGB tints, and the colour register."""
from common import *
from atlas import uv, CELL
import random
from mathutils import Vector
PAL={r['name']:r['sRGB'] for r in rows('Palette')}
# Derived tints that the approved palette does not name.
PAL.update(Brick='#a8593f',Dark='#33281f',Bronze='#8f6b3e',Gilt='#d8a645',Porphyry='#74504c',Marble='#c9bfad',Earth='#a89a76',Cypress='#46583d',Sail='#c4b08c')
P={k:np.array([int(c[i:i+2],16)/255 for i in (1,3,5)]) for k,c in PAL.items()}
def tint(c): return P[c] if isinstance(c,str) else np.asarray(c,float)
def mix(a,b,t): return tint(a)*(1-t)+tint(b)*t
rng=random.Random(1150)
def jit(c,a=.05): return np.clip(tint(c)*(1+rng.uniform(-a,a)),0,1)
SURF,LEAD=0,1
def area(p): return sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(p,p[1:]+p[:1]))/2
def ccw(p):
    p=[tuple(map(float,q[:2])) for q in p]; return p if area(p)>0 else p[::-1]
def rect(x0,x1,y0,y1,F=None):
    q=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]; return [F(*p) for p in q] if F else q
def frameat(o,deg_game=0):
    """Local +x along a game yaw, local +y to its left in Blender (the Horn side when yaw is 0)."""
    a=math.radians(-deg_game); c,s=math.cos(a),math.sin(a); return lambda x,y:(o[0]+c*x-s*y,o[1]+s*x+c*y)
class Mesh:
    def __init__(s): s.v=[];s.f=[];s.c=[];s.m=[];s.id=[];s.sm=[];s.u=[];s.i=0
    def face(s,pts,col,mat=SURF,smooth=False,cell='white',at=None):
        k=len(s.v); s.v+=[tuple(map(float,p)) for p in pts]; s.f.append(tuple(range(k,k+len(pts))))
        col=tint(col); s.c.append([tuple(q) for q in col] if col.ndim==2 else [tuple(col)]*len(pts))
        s.u.append([uv(cell,*q) for q in at] if at else [uv('white',.5,.5)]*len(pts)); s.m.append(mat); s.id.append(s.i); s.sm.append(smooth)
    def prism(s,poly,z0,z1,col,top=None,mat=SURF,topmat=None,cap=True):
        poly=ccw(poly); n=len(poly)
        for a,b in zip(poly,poly[1:]+poly[:1]): s.face([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],col,mat)
        if cap: s.face([(*p,z1) for p in poly],col if top is None else top,mat if topmat is None else topmat)
    def frustum(s,lo,hi,z0,z1,col,mat=SURF,cap=True):
        lo,hi=ccw(lo),ccw(hi)
        for i in range(len(lo)): j=(i+1)%len(lo); s.face([(*lo[i],z0),(*lo[j],z0),(*hi[j],z1),(*hi[i],z1)],col,mat)
        if cap: s.face([(*p,z1) for p in hi],col,mat)
    def ring(s,F,cx,cy,prof,n,col,mat=SURF,a0=0,a1=360,smooth=False,cols=None):
        """Lathe about local (cx,cy). prof climbs as (radius,height). F must keep right-handed axes."""
        A=[math.radians(a0+(a1-a0)*i/n) for i in range(n+1)]
        for k,((r0,h0),(r1,h1)) in enumerate(zip(prof,prof[1:])):
            q=cols[k] if cols else (col,mat); p=lambda r,t,h:(*F(cx+r*math.cos(t),cy+r*math.sin(t)),h)
            for a,b in zip(A,A[1:]):
                s.face([p(r0,a,h0)]+([p(r0,b,h0)] if r0>1e-6 else [])+[p(r1,b,h1)]+([p(r1,a,h1)] if r1>1e-6 else []),q[0],q[1],smooth)
    def spar(s,p,q,r0,r1,c,n=4):
        p,q=Vector(p),Vector(q); ax=(q-p).normalized(); a=ax.cross(Vector((0,0,1)) if abs(ax.z)<.9 else Vector((1,0,0))).normalized(); b=ax.cross(a)
        R=lambda o,r,j:o+(a*math.cos(2*math.pi*j/n)+b*math.sin(2*math.pi*j/n))*r
        for j in range(n): s.face([R(p,r0,j),R(p,r0,j+1),R(q,r1,j+1),R(q,r1,j)],c)
    def cull(s,margin=.03):
        """Drop faces turned away from every one of the 18 approach eyes, with a small margin."""
        E=np.array(list(EYES.values())); keep=[]
        for i,f in enumerate(s.f):
            p=np.array([s.v[k] for k in f]); n=sum(np.cross(p[k]-p[0],p[k+1]-p[0]) for k in range(1,len(p)-1)); n=n/(np.linalg.norm(n) or 1); d=E-p.mean(0)
            if ((d@n)/np.linalg.norm(d,axis=1)).max()>-margin: keep.append(i)
        for k in ('f','c','m','id','sm','u'): setattr(s,k,[getattr(s,k)[i] for i in keep])
        return s
    def clad(s,cell,z0,z1,least=20,span=None,first=0):
        """Give larger upright faces a masonry cell, u along the face and v by true height."""
        dark=tuple(tint('Dark'))
        for i in range(first,len(s.f)):
            p=np.array([s.v[k] for k in s.f[i]]); n=sum(np.cross(p[k]-p[0],p[k+1]-p[0]) for k in range(1,len(p)-1)); a=np.linalg.norm(n)
            if a/2<least or abs(n[2])>.3*a or s.m[i]!=SURF or s.c[i][0]==dark: continue
            t=np.array([-n[1],n[0]])/np.hypot(n[0],n[1]); q=p[:,:2]@t; q-=q.min(); w=max(q.max(),span or 0); s.u[i]=[uv(cell,a/w,(z-z0)/(z1-z0)) for a,z in zip(q,p[:,2])]
    def tris(s): return sum(len(f)-2 for f in s.f)
def windows(M,F,x0,x1,y,z0,z1,n,side=1,c='Dark',fill=.5):
    for j in range(n):
        m=x0+(x1-x0)*(j+.5)/n; w=(x1-x0)/n*fill/2; q=[(m+w,z0),(m-w,z0),(m-w,z1),(m+w,z1)]; M.face([(*F(a,y),z) for a,z in (q if side>0 else q[::-1])],c)
def drumlights(M,F,x,y,r,z0,z1,n,half,keep=lambda a:True,a0=0,span=2*math.pi):
    for k in range(n):
        a=a0+span*(k+.5)/n
        if not keep(a): continue
        R=r*math.cos(span/2/n)+.12; p=[(*F(x+R*math.cos(a)-s*half*math.sin(a),y+R*math.sin(a)+s*half*math.cos(a)),) for s in (-1,1)]; M.face([(*p[0],z0),(*p[1],z0),(*p[1],z1),(*p[0],z1)],'Dark')
HORN=lambda a:math.sin(a)>-.4 or math.cos(a)<-.4      # headings that can face an approach eye
def dome(M,F,x,y,r,z0,zd,z1,n,c):
    """Brick drum z0 to zd, windows towards the Horn, low lead cap to z1."""
    h=z1-zd; M.ring(F,x,y,[(r,z0),(r,zd)],n,c); M.ring(F,x,y,[(r*1.06,zd-.02),(r*.92,zd+h*.42),(r*.6,zd+h*.80),(0,z1)],n,'Lead',LEAD,smooth=True); d=zd-z0
    drumlights(M,F,x,y,r,z0+d*.3,z0+d*.84,n,r*.42*math.pi/n,HORN)
def cross(M,F,x,y,z0,z1,arm,t):
    M.prism(rect(x-t,x+t,y-t,y+t,F),z0,z1,'Gilt'); z=z1-(z1-z0)*.30; q=ccw(rect(x-t*.8,x+t*.8,y-arm,y+arm,F)); M.prism(q,z-t,z+t,'Gilt'); M.face([(*p,z-t) for p in q[::-1]],'Gilt')
def vault(M,F,s0,s1,mid,r,z0,z1,n,c,mat,axis='x',endc='Brick'):
    """Closed-ended barrel running s0..s1 along local x or y, centred at mid on the other axis."""
    p=[(r*math.cos(math.pi*j/n),z0+(z1-z0)*math.sin(math.pi*j/n)) for j in range(n+1)]
    G=(lambda s,o,z:(*F(s,mid+o),z)) if axis=='x' else (lambda s,o,z:(*F(mid-o,s),z))
    for (a,za),(b,zb) in zip(p,p[1:]): M.face([G(s0,b,zb),G(s0,a,za),G(s1,a,za),G(s1,b,zb)],c,mat,True)
    M.face([G(s1,a,z) for a,z in p],endc); M.face([G(s0,a,z) for a,z in p[::-1]],endc)

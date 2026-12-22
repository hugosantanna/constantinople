"""Building kit: walls with true reveals, individual roof tiles, timber, leaves and trims."""
import math,numpy as np
from kit import *

X,Y,ZZ=A(1,0,0),A(0,1,0),A(0,0,1)
def wob(x,y,z):return .5+.25*np.sin(1.7*x+2.1*y+.6*z)+.15*np.sin(3.9*x-2.7*y+2.3*z+1)+.10*np.sin(7.1*x+6.3*y-5.2*z)
def wear(P,ffl,tone,salt=0,top=None):
    P=np.asarray(P,float);w=wob(P[:,0],P[:,1],P[:,2]);h=P[:,2]-ffl
    k=.90+.10*w-.26*np.exp(-np.maximum(h,0)/.38)*(.55+.45*w)
    if top is not None:k-=.13*np.exp(-np.maximum(top-P[:,2],0)/.4)*(w>.45)
    c=k[:,None]*np.asarray(tone);c[:,2]*=1-.10*np.exp(-np.maximum(h,0)/.5);return c
def wall(m,p0,u,nout,L,z0,z1,th,ops,mo,mi,ffl,tone,topf=None,inner=True,itone=(.93,.9,.85)):
    """ops: (a,b,sill,head,radius) in wall coordinates. Heights absolute."""
    p0=A(*p0,0) if len(p0)==2 else A(*p0);pos=lambda q,z,d:p0+q*u-d*nout+A(0,0,z)
    def ladder(v,step):
        v=sorted(set(np.round(v,5)));o=[]
        for a,b in zip(v,v[1:]):
            if b-a<1e-4:continue
            k=max(1,int(math.ceil((b-a)/step)));o+=list(np.linspace(a,b,k+1)[:-1])
        return o+[v[-1]]
    us=[0,L]+[x for o in ops for x in(o[0],o[1])];zs=[z0,z1]+[x for o in ops for x in(o[2],o[3],o[3]+o[4])]
    if topf:us.append(L/2)
    us=ladder(us,.6);zs=ladder([z for z in zs if z0<=z<=z1+1e-6],.55);cells=[]
    for a,b in zip(us,us[1:]):
        for c,d in zip(zs,zs[1:]):
            q,z=(a+b)/2,(c+d)/2
            if any(o[0]<q<o[1] and o[2]<z<o[3]+o[4] for o in ops):continue
            cells.append((a,b,c,d,c,d))
        if topf and max(topf(a),topf(b))>z1+.01:cells.append((a,b,z1,topf(b),z1,topf(a)))
    top=max(z1,topf(L/2) if topf else 0)
    for dep,mat,sg in((0,mo,1),(th,mi,-1))if inner else((0,mo,1),):
        V=np.array([[pos(a,c1,dep),pos(b,c,dep),pos(b,d,dep),pos(a,d1,dep)]for a,b,c,d,c1,d1 in cells]).reshape(-1,3)
        F=np.arange(len(V)).reshape(-1,4);n=np.cross(V[1]-V[0],V[2]-V[0])
        t=wear(V,ffl,tone,top=top) if sg>0 else np.ones((len(V),3))*np.array(itone)*(.86+.14*np.clip((V[:,2:]-ffl)/1.2,0,1))
        uv=None
        m.add(V,F,mat,tint=t,flip=np.dot(n,nout)*sg<0,off=False)
    if not topf:m.quad([pos(0,z1,0),pos(L,z1,0),pos(L,z1,th),pos(0,z1,th)],mi,ZZ)
    for a,b,s,h,r in ops:
        rm='LimeSound';rt=(.90,.87,.80);sp=h
        m.quad([pos(a,s,0),pos(a,s,th),pos(a,h,th),pos(a,h,0)],rm,u,tint=rt);m.quad([pos(b,s,0),pos(b,s,th),pos(b,h,th),pos(b,h,0)],rm,-u,tint=rt)
        if s>ffl-.01:m.quad([pos(a,s,0),pos(b,s,0),pos(b,s,th),pos(a,s,th)],'Limestone',ZZ,tint=.8)
        if r==0:m.quad([pos(a,h,0),pos(b,h,0),pos(b,h,th),pos(a,h,th)],'TimberAged',-ZZ,tint=.7)
        else:
            c=(a+b)/2;g=np.linspace(math.pi,0,14);A0=[(c+r*math.cos(t),h+r*math.sin(t))for t in g]
            for (a0,b0),(a1,b1) in zip(A0,A0[1:]):
                for dep,mat,sg in((0,mo,1),(th,mi,-1)):
                    q=np.array([pos(a0,b0,dep),pos(a1,b1,dep),pos(a1,h+r,dep),pos(a0,h+r,dep)]);
                    m.quad(q,mat,nout*sg,tint=wear(q,ffl,tone) if sg>0 else .8,off=False)
                am=(a0+a1)/2-c;m.quad([pos(a0,b0,0),pos(a1,b1,0),pos(a1,b1,th),pos(a0,b0,th)],'Brick',-(am*u+A(0,0,(b0+b1)/2-h)),tint=.85)
# ---------------------------------------------------------------- roofs
CLAYS=np.array([[1,.93,.88],[.92,.80,.70],[1,.88,.74],[.82,.70,.62],[1,1,.98],[.97,.92,.82],[.74,.64,.58]])
class Plane:
    def __init__(s,O,a,r,L,R,e,p,hl=False,hr=False):s.O=A(*O);s.a=a;s.r=r;s.L=L;s.R=R;s.e=e;s.p=p;s.hl=hl;s.hr=hr;s.k=math.hypot(1,p)
    def vmax(s,a):
        v=np.full(np.shape(a),float(s.R))
        if s.hl:v=np.minimum(v,a)
        if s.hr:v=np.minimum(v,s.L-np.asarray(a))
        return np.maximum(v,0)
    def pos(s,a,v,h):
        a,v,h=np.broadcast_arrays(np.asarray(a,float),v,h)
        P=np.zeros(a.shape+(3,));P[...,:2]=s.O[:2]+a[...,None]*s.a[:2]+(v-h*s.p/s.k)[...,None]*s.r[:2];P[...,2]=s.e+v*s.p-.10+h/s.k;return P
def shingles(m,pl,rng,w=.235,ex=.335,tl=.42):
    k=pl.k;nc=max(2,round(pl.L/w));w=pl.L/nc;nr=int(math.ceil(pl.R*k/ex))
    c,r=[q.ravel() for q in np.meshgrid(np.arange(nc),np.arange(nr))]
    for cover in(0,1):
        ac=(c+(.5 if cover else 0.))*w;keep=pl.vmax(ac)-(r*ex/k)>.03
        if not cover:ac=ac+0.;
        ac=ac[keep];rr=r[keep];M=len(ac);j=rng.uniform(-1,1,(M,4));tone=CLAYS[rng.integers(0,len(CLAYS),M)]*rng.uniform(.80,1.0,(M,1))
        dirt=rng.random(M)<.09;tone[dirt]*=[.72,.74,.68]
        lo=np.maximum(rr*ex-.05+j[:,0]*.010,-.02);lo[rr==0]=-.03+j[rr==0,0]*.008;hi=rr*ex+tl-.05
        if cover:g=np.linspace(math.pi,0,6);off=np.cos(g);hh=np.sin(g)*.86;r0,r1,h0,h1=.082,.066,.030,.006
        else:off=np.array([-1,-.42,.42,1]);hh=np.array([.46,.04,.04,.46]);r0,r1,h0,h1=.098,.098,.004,-.010
        q=len(off);aa0=ac[:,None]+off*r0+j[:,1:2]*.004;aa1=ac[:,None]+off*r1+j[:,2:3]*.004
        v0=np.minimum(lo[:,None]/k,pl.vmax(aa0));v1=np.minimum(hi[:,None]/k,pl.vmax(aa1));aa0=np.clip(aa0,0,pl.L);aa1=np.clip(aa1,0,pl.L)
        P0=pl.pos(aa0,v0,h0+hh*r0);P1=pl.pos(aa1,v1,h1+hh*r1);base=np.zeros(q) if cover else hh*r0-.014
        PF=pl.pos(aa0,v0,h0+base-(.004 if cover else 0))
        i=np.arange(M)[:,None]*(2*q);s0=np.arange(q-1)[None]
        V=np.stack([P0,P1],1).reshape(-1,3);F=np.stack([i+s0,i+s0+1,i+s0+1+q,i+s0+q],2).reshape(-1,4)
        ok=np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,3]]-V[F[:,0]]),axis=1)+np.linalg.norm(np.cross(V[F[:,2]]-V[F[:,1]],V[F[:,3]]-V[F[:,2]]),axis=1)>1e-5
        t=np.repeat(tone,2*q,0)*np.tile(np.r_[np.full(q,.93),np.ones(q)],M)[:,None];m.add(V,F[ok],'Clay',tint=t,smooth=True)
        V=np.stack([P0,PF],1).reshape(-1,3);F=np.stack([i+s0,i+s0+q,i+s0+q+1,i+s0+1],2).reshape(-1,4)
        ok=np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1)+np.linalg.norm(np.cross(V[F[:,3]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1)>1e-5;m.add(V,F[ok],'Clay',tint=np.repeat(tone*.62,2*q,0))
def barrels(m,a,b,rng,r=.112,ex=.36,seg=7):
    a=A(*a);b=A(*b);d=b-a;L=np.linalg.norm(d);d/=L;n=max(1,round(L/ex));ex=L/n;s=np.cross(d,ZZ);s/=np.linalg.norm(s);up=np.cross(s,d);g=np.linspace(0,math.pi,seg)
    for i in range(n):
        t=CLAYS[rng.integers(0,len(CLAYS))]*rng.uniform(.82,1);V=[]
        for q,rad,h in((i*ex-.03,r,.012),((i+1)*ex+.03,r*.88,-.006)):
            c=a+d*q;V+=[c+s*math.cos(z)*rad+up*(math.sin(z)*rad*.9+h) for z in g]
        k=np.arange(seg-1);m.add(V,np.stack([k,k+seg,k+seg+1,k+1],1),'Clay',tint=t,smooth=True,flip=np.dot(np.cross(V[seg]-V[0],V[1]-V[0]),s)<0)
        m.add(V[:seg],np.arange(seg),'Clay',tint=t*.6,flip=True)
def planes(x0,n0,x1,n1,e,p,form):
    W,D=x1-x0,n1-n0
    if form=='hip':
        R=D/2;return[Plane((x0,n0,0),X,Y,W,R,e,p,1,1),Plane((x1,n1,0),-X,-Y,W,R,e,p,1,1),Plane((x0,n1,0),-Y,X,D,R,e,p,1,1),Plane((x1,n0,0),Y,-X,D,R,e,p,1,1)]
    if form=='gable':return[Plane((x0,n0,0),X,Y,W,D/2,e,p),Plane((x1,n1,0),-X,-Y,W,D/2,e,p)]
    return[Plane((x0,n1,0),-Y,X,D,W/2,e,p),Plane((x1,n0,0),Y,-X,D,W/2,e,p)]
def deck(mt,mw,pl,ov,full,rng,tails=True):
    a=[0,pl.L]+([pl.R]if pl.hl else [])+([pl.L-pl.R]if pl.hr else []);top=sorted({round(q,5) for q in a})
    ring=[(0,0),(pl.L,0)]+[(q,float(pl.vmax(q)))for q in top[::-1] if not(q in(0,round(pl.L,5)) and pl.vmax(q)==0)]
    P=lambda h:[pl.pos(q,v,h)for q,v in ring]
    mt.quad(P(-.004),'Clay',ZZ,tint=(.55,.45,.40));mw.quad(P(-.058),'TimberAged',-ZZ,tint=(.72,.70,.68))
    mw.beam(pl.pos(0,.012,-.030),pl.pos(pl.L,.012,-.030),.028,.085,tint=.75)
    if tails:
        n=max(1,int((pl.L-.5)/.6));
        for i in range(n+1):
            q=.25+(pl.L-.5)*i/n;v=float(pl.vmax(q)) if full else min(float(pl.vmax(q)),ov+.42)
            if v>.2:mw.beam(pl.pos(q,.03,-.118),pl.pos(q,v,-.118),.10,.12,tint=rng.uniform(.68,.98))
def roof(mt,mw,b,rng,full=False):
    t=b['overhang'];x0,x1,n0,n1=b['x0']-t,b['x1']+t,b['n0']-t,b['n1']+t;e=b['ffl']+b['eaves'];rz=b['ridge_z'];PL=planes(x0,n0,x1,n1,e,b['pitch'],b['form'])
    for pl in PL:deck(mt,mw,pl,t,full,rng);shingles(mt,pl,rng)
    zc=rz-.112*.9-.014;xc,nc=(x0+x1)/2,(n0+n1)/2
    if b['form']=='hip':
        h=(n1-n0)/2;l,r=(x0+h,nc),(x1-h,nc)
        for cx,cn,q in((x0,n0,l),(x0,n1,l),(x1,n0,r),(x1,n1,r)):barrels(mt,(cx,cn,e-.055),(*q,rz-.10),rng,.10)
        barrels(mt,(*l,zc),(*r,zc),rng)
    elif b['form']=='gable':barrels(mt,(x0,nc,zc),(x1,nc,zc),rng)
    else:barrels(mt,(xc,n0,zc),(xc,n1,zc),rng)
    if b['form']!='hip':
        for pl in PL:
            for q in(.02,pl.L-.02):mw.beam(pl.pos(q,0,-.075),pl.pos(q,pl.R,-.075),.05,.17,tint=.78)
def leanto(mt,mw,x0,n0,x1,n1,hi,lo,side,rng):
    """side: direction toward which the roof falls."""
    W,D=x1-x0,n1-n0
    if side=='front':pl=Plane((x0,n0,0),X,Y,W,D,lo,(hi-lo)/D)
    else:pl=Plane((x0,n1,0),-Y,X,D,W,lo,(hi-lo)/W)
    deck(mt,mw,pl,.2,True,rng);shingles(mt,pl,rng)
    for q in(.02,pl.L-.02):mw.beam(pl.pos(q,0,-.07),pl.pos(q,pl.R,-.07),.045,.13,tint=.75)
    return pl
# ---------------------------------------------------------------- frames, trims
def post(m,x,n,z0,z1,w=.16,stone=.0,tint=.9,round_=False):
    if stone:m.box((x-w*.88,n-w*.88,z0-.12),(x+w*.88,n+w*.88,z0+stone),'Limestone',tint=.86,bev=.018)
    if round_:m.tube([(x,n,z0+stone),(x+.012,n,z0+(z1-z0)*.5),(x,n,z1)],[w/2,w*.48,w*.45],'TimberAged',9,tint)
    else:m.box((x-w/2,n-w/2,z0+stone),(x+w/2,n+w/2,z1),'TimberAged',tint=tint,bev=.012)
def trims(mb,ops,pf,u,nout,ffl,kit):
    """Lintels, sills, bars and frames around one wall's openings. pf(q,z,d) maps wall coordinates."""
    r=mb.r
    for o,(a,b,s,h,rad) in ops:
        w=b-a;kind=o['kind']
        if rad:
            c=(a+b)/2
            for k in range(13):
                g0,g1=math.pi*k/13+.012,math.pi*(k+1)/13-.012;V=[]
                for d in(-.022,.10):V+=[pf(c+math.cos(g)*q,h+math.sin(g)*q,d)for g,q in((g0,rad),(g1,rad),(g1,rad+.16),(g0,rad+.16))]
                F=[(0,1,2,3),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)];n=np.cross(V[1]-V[0],V[2]-V[0])
                mb.add(V,F,'Clay',tint=CLAYS[k%3]*r.uniform(.78,1),flip=np.dot(n,nout)<0)
            mb.beam(pf(c,s,.10),pf(c,h+rad-.02,.10),.045,.045);mb.beam(pf(a,s+.7*(h-s),.10),pf(b,s+.7*(h-s),.10),.035,.035,tint=.95)
            for q in(a+.02,b-.02):mb.beam(pf(q,s,.10),pf(q,h,.10),.05,.05)
        else:
            lh=.24 if 'bay' in kind else .16
            mb.box(*lohi(pf(a-.15,h,-.018),pf(b+.15,h+lh,.13)),'TimberAged',tint=.85,bev=.01)
        if s>ffl+.01:mb.box(*lohi(pf(a-.14,s-.11,-.065),pf(b+.14,s,.12)),'Limestone',tint=.9,bev=.012)
        if kind in('shutter','barred vent','slat vent','stair light'):
            for q in(a+.025,b-.025):mb.beam(pf(q,s,.12),pf(q,h,.12),.05,.07,tint=.8,up=nout)
            for i in range(1,5):mb.beam(pf(a+w*i/5,s,.12),pf(a+w*i/5,h,.12),.028,.028,tint=.75,up=nout)
            if 'vent' not in kind:mb.beam(pf(a,s+.6*(h-s),.12),pf(b,s+.6*(h-s),.12),.035,.03,tint=.95)
        if kind=='door' or kind=='side entry':
            for q,g in((a-.05,1),(b+.05,-1)):mb.box(*lohi(pf(q-.05,s,-.012),pf(q+.05,h,.10)),'TimberAged',tint=.8)
        if 'bay' in kind:
            for q,g in((a-.075,1),(b+.075,-1)):
                mb.box(*lohi(pf(q-.075,s,-.03),pf(q+.075,h,.12)),'TimberAged',tint=.84,bev=.01)
def patch(mb,pf,q,z,w,h,mat,tint,rng,proj=.007):
    """Hand-floated repair, slightly proud of the older finish."""
    a=np.linspace(0,2*np.pi,15)[:-1];R=rng.uniform(.82,1.08,14);k=1/np.maximum(np.abs(np.cos(a))**3+np.abs(np.sin(a))**3,1e-6)**(1/3);o=[(q+w/2*c*r*g,z+h/2*s*r*g)for c,s,r,g in zip(np.cos(a),np.sin(a),R,k)]
    I=[pf(q+(x-q)*.95,z+(y-z)*.95,-proj)for x,y in o];O=[pf(x,y,.001)for x,y in o];n=pf(0,0,-1)-pf(0,0,0);fl=np.dot(np.cross(I[5]-I[0],I[10]-I[0]),n)<0;i=np.arange(14);j=(i+1)%14
    mb.add(I,i,mat,tint=tint,flip=fl);mb.add(I+O,np.stack([i+14,j+14,j,i],1),mat,tint=np.asarray(tint)*.72,flip=fl)
def lohi(a,b):return np.minimum(a,b),np.maximum(a,b)
def band(mb,L,z,ops,pf,nout,mat='Brick',h=.067,proj=.012,tint=.92,skip=0.):
    cuts=[(a-.2-rad*.4,b+.2+rad*.4)for o,(a,b,s,hd,rad) in ops if s-.14<z+h and z<hd+rad+(.18 if rad else .25 if 'bay' in o['kind'] else .17)]
    q=0;ed=sorted(cuts);seg=[]
    for a,b in ed+[(L,L)]:
        if a>q+.05:seg.append((q,min(a,L)))
        q=max(q,b)
    for a,b in seg:
        k=max(1,int((b-a)/1.2))
        for i in range(k):
            if mb.r.random()<skip:continue
            p,qv=a+(b-a)*i/k,a+(b-a)*(i+1)/k;lo,hi=lohi(pf(p,z,-proj),pf(qv,z+h,.02));mb.box(lo,hi,mat,tint=np.array([1,.96,.93])*tint*mb.r.uniform(.86,1.0))
def quoins(mb,b,z0,z1,skip,rng):
    for sx,xx in((1,b['x0']),(-1,b['x1'])):
        for sn,nn in((1,b['n0']),(-1,b['n1'])):
            z=z0;k=int(rng.integers(0,2))
            while z<z1-.15:
                h=rng.uniform(.23,.33);h=min(h,z1-z);k+=1
                if rng.random()>=skip:
                    lx,ln=(.52,.27)if k%2 else(.28,.50);lx*=rng.uniform(.85,1.1);ln*=rng.uniform(.85,1.1);g=rng.uniform(.008,.018)
                    mb.box(*lohi(A(xx-sx*g,nn-sn*g,z+.006),A(xx+sx*lx,nn+sn*ln,z+h-.006)),'Limestone',tint=A(1,.96,.88)*rng.uniform(.78,1),bev=.014)
                z+=h
def leaf_mesh(w,h,planks,th=.036,iron=True,r=None):
    m=MB('leaf%.3f%.3f'%(w,h));e=w/planks
    for i in range(planks):m.box((i*e+.003,-th/2,.006*(i%2)),(i*e+e-.003,th/2,h-.005*((i+1)%2)),'TimberAged',tint=A(1,.98,.95)*m.r.uniform(.72,1.),bev=.004)
    for q in(.17,.80):
        m.box((.02,th/2,h*q-.045),(w-.02,th/2+.022,h*q+.045),'TimberAged',tint=.8)
        if iron:m.box((-.01,-th/2-.007,h*q-.024),(w*.82,-th/2+.001,h*q+.024),'Iron')
    if iron:
        for q in(.17,.80):
            for i in range(planks):m.box((i*e+e/2-.011,-th/2-.014,h*q-.011),(i*e+e/2+.011,-th/2-.005,h*q+.011),'Iron',tint=.8)
        m.tube([(w-.09,-th/2-.01+-.03*math.sin(t),h*.5+.05*math.cos(t))for t in np.linspace(0,math.pi,7)],.007,'Iron',5)
    return m
def truss(m,a,b,z,e,p,rise,king=True,tie=(.24,.30),half=None,tint=.88,braces=0):
    """Tie, king post, principals between two bearing points. a,b are xy pairs."""
    a=A(*a,z);b=A(*b,z);c=(a+b)/2;d=(b-a)/np.linalg.norm(b-a)
    m.beam(a+A(0,0,-tie[1]/2),b+A(0,0,-tie[1]/2),tie[0],tie[1],tint=tint,bev=.012);pk=c+A(0,0,rise)
    if king:m.beam(c,pk,.16,.16,tint=tint)
    for q in(a,b):m.beam(q+A(0,0,.02),pk+A(0,0,-.05),.14,.16,tint=tint)

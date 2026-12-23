"""Quay, terraces, market stair, lanes, landing and slip."""
import math,numpy as np
from kit import *
from arch import *
import setout as st
def bed(m,poly,zf,mat,dz=-.022,step=.8,tint=.7):
    xs=[p[0]for p in poly];ns=[p[1]for p in poly]
    if len(poly)>4:m.poly([(x,n,float(zf(x,n))+dz)for x,n in poly],mat,tint=tint,up=True);return
    a,b,c,d=min(xs),max(xs),min(ns),max(ns);I=max(2,int((b-a)/step)+2);J=max(2,int((d-c)/step)+2)
    X_,N_=np.meshgrid(np.linspace(a,b,I),np.linspace(c,d,J),indexing='ij')
    m.grid(np.stack([X_,N_,zf(X_,N_)+dz],2),mat,tint=tint,up=True,smooth=False)
def skirt(m,poly,zf,depth=1.,closed=True,mat='Rubble',lip=.03):
    P=list(poly);s=area(P)>0
    for i in range(0 if closed else 1,len(P)):
        a,b=A(*P[i-1]),A(*P[i]);L=np.linalg.norm(b-a)
        if L<.05:continue
        k=max(1,int(L/.7));q=np.array([a+(b-a)*t for t in np.linspace(0,1,k+1)]);z=np.asarray(zf(q[:,0],q[:,1]))-lip
        g=np.stack([np.c_[q,z-depth],np.c_[q,z-depth*.5],np.c_[q,z]]);t=np.repeat([[.62]*3,[.78]*3,[.92]*3],k+1,0)
        m.grid(g,mat,tint=t,smooth=False,flip=s)
def slab(m,q,zf,rng,mat='Limestone',tone=1.,bev=.013,lift=0.,rel=.008):
    if len(q)<3 or area(q)<.012:return
    q=np.array(q);k=len(q);c=q.mean(0);d=np.linalg.norm(q-c,axis=1)[:,None]
    ins=c+(q-c)*np.clip(1-bev*1.35/np.maximum(d,.03),.4,1);jit=-rng.uniform(.0,rel)+lift
    tl=rng.uniform(-.0035,.0035,2);z=lambda p,h:np.asarray(zf(p[:,0],p[:,1]))+h+np.clip((p-c)@tl,-.004,.004)
    V=np.r_[np.c_[ins,z(ins,jit)],np.c_[q,z(q,jit-.010)],np.c_[q,z(q,jit-.045)]];i=np.arange(k);j=(i+1)%k
    hue=np.array([[1,.97,.92],[.93,.88,.80],[1,.92,.79],[.86,.84,.80],[.97,.90,.80]])[rng.integers(0,5)]*rng.uniform(.66,1.0)*tone
    st_=m.r.bit_generator.state;m.add(V[:k],i,mat,tint=hue)
    m.r.bit_generator.state=st_;m.add(V,np.stack([i+k,j+k,j,i],1),mat,tint=hue*.86)
    m.r.bit_generator.state=st_;m.add(V,np.stack([i+2*k,j+2*k,j+k,i+k],1),mat,tint=hue*.5)
def pave(m,poly,zf,tag,along='x',row=(.42,.68),run=(.55,1.15),gap=.013,tone=1.,mat='Limestone',tonef=None,ang=0.,skip=None):
    ca,sa=math.cos(ang),math.sin(ang);P=[(p if along=='x' else(p[1],p[0]))for p in((x*ca+n*sa,-x*sa+n*ca)for x,n in poly)]
    r=seed('pave',tag)
    if area(P)<0:P=P[::-1]
    a,b=min(p[0]for p in P),max(p[0]for p in P);v,ve=min(p[1]for p in P),max(p[1]for p in P)
    while v<ve-.02:
        h=r.uniform(*row);h=ve-v if ve-v-h<row[0]*.55 else h;u=a-r.uniform(0,run[1]*.6)
        while u<b:
            w=r.uniform(*run)*(.8 if h<.5 else 1);j=r.uniform(-.011,.011,8)
            W=[(u+gap/2+j[0],v+gap/2+j[1]),(u+w-gap/2+j[2],v+gap/2+j[3]),(u+w-gap/2+j[4],v+h-gap/2+j[5]),(u+gap/2+j[6],v+h-gap/2+j[7])]
            q=clip(P,W);u+=w
            if along!='x':q=[(p[1],p[0])for p in q][::-1]
            if ang:q=[(p[0]*ca-p[1]*sa,p[0]*sa+p[1]*ca)for p in q]
            if len(q)>2 and not(skip and r.random()<skip(*np.mean(q,0))):slab(m,q,zf,r,mat,tone*(tonef(*np.mean(q,0)) if tonef else 1))
        v+=h
def kerb(m,line,zf,tag,w=.26,up=.05,down=.45,side=1,run=(.6,1.15),mat='Limestone',batter=0.):
    """Blocks laid to one side of a line. side=+1 is left of travel."""
    P=np.array(line,float);r=seed('kerb',tag)
    for a,b in zip(P,P[1:]):
        L=np.linalg.norm(b-a);d=(b-a)/L;o=side*A(-d[1],d[0]);q=0
        while q<L-.01:
            e=r.uniform(*run);e=L-q if L-q-e<run[0]*.5 else e;c=[a+d*(q+.006),a+d*(q+e-.006)];q+=e
            t=np.array([1,.96,.89])*r.uniform(.74,1);j=r.uniform(-.012,.006)
            z=[float(zf(*p))for p in(c[0],c[1],c[1],c[0])]
            def ring(i0,i1,h,ex=0):
                R_=[c[0]+d*ex+o*i0,c[1]-d*ex+o*i0,c[1]-d*ex+o*i1,c[0]+d*ex+o*i1];return[(p[0],p[1],z[i]+h)for i,p in enumerate(R_)]
            V=ring(-batter,w+batter,-down)+ring(0,w,up+j-.018)+ring(.016,w-.016,up+j,.016)
            F=[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,9,8),(5,6,10,9),(6,7,11,10),(7,4,8,11),(8,9,10,11)]
            m.add(V,F,mat,tint=t,flip=side<0)
def ribbon(m,P,w,mat,prof=((-.5,-.03),(-.32,-.004),(-.18,-.020),(0,0),(.18,-.020),(.32,-.004),(.5,-.03)),tint=.95,rough=.012,tag='r'):
    P=np.array(P,float);t=np.gradient(P[:,:2],axis=0);t/=np.linalg.norm(t,axis=1)[:,None];nn=np.stack([-t[:,1],t[:,0]],1)
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[:,:2],axis=0),axis=1))];r=seed('rib',tag);g=[];uv=[];tt=[]
    for q,h in prof:
        e=r.uniform(-rough,rough*.3,len(P));g.append(np.c_[P[:,:2]+nn*q*w,P[:,2]+h+e]);uv.append(np.c_[L/MATS[mat],np.full(len(P),q*w/MATS[mat])])
        tt.append(np.outer(r.uniform(.88,1,len(P)),[1,.97,.93])*tint*(1 if abs(q)<.4 else .9))
    m.grid(np.array(g),mat,uv=np.array(uv),tint=np.array(tt),up=True);return nn
def offline(P,d):
    """Mitred offset to the right of travel."""
    P=np.array(P,float);t=np.diff(P,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];n=np.stack([t[:,1],-t[:,0]],1);o=[P[0]+n[0]*d]
    for i in range(1,len(P)-1):b=n[i-1]+n[i];b/=np.linalg.norm(b);o.append(P[i]+b*d/np.dot(b,n[i]))
    return np.array(o+[P[-1]+n[-1]*d])
SEAWALL=[(-76.8,13.5)]+st.FRONT+[(-18,7.4)]
def sea_tint(z,n,x=0.):
    k=1-.55*max([math.exp(-((x-d)/.32)**2)for d in(-70.9,-66.,-56.6,-43.1,-30.)])*(z<1.0)-.22*(math.sin(x*4.1)*math.sin(x*1.7+1)>.45)*(z<1.35)
    return _st(z,n)*k
def _st(z,n):
    if z<.16:return A(.36,.43,.27)
    if z<.45:return A(.46,.50,.34)*n+A(.66,.64,.50)*(1-n)
    if z<.95:return A(.84,.82,.70)*n+A(1,.985,.95)*(1-n)
    return A(.94,.88,.79)*(.86+.14*n)
def quaywall(m,tag='quay'):
    r=seed(tag);H=1.84-.22;z=-.81;L0=offline(SEAWALL,0)
    back0,back1=offline(SEAWALL,.20),offline(SEAWALL,-.035)
    for i in range(len(SEAWALL)-1):m.quad([(*back0[i],-.95),(*back0[i+1],-.95),(*back1[i+1],H),(*back1[i],H)],'Rubble',(*(back0[i]-L0[i]),0),tint=.45)
    of=lambda z:.24*(H-z)/(H+.81)
    while z<H-.02:
        h=r.uniform(.33,.45);h=H-z if H-z-h<.24 else h
        p0,p1=offline(SEAWALL,of(z)),offline(SEAWALL,of(z+h));q0,q1=offline(SEAWALL,of(z)-.32),offline(SEAWALL,of(z+h)-.32)
        for i in range(len(SEAWALL)-1):
            L=np.linalg.norm(p0[i+1]-p0[i]);u=0;Lp=lambda Q,t,zz:A(*(Q[i]+(Q[i+1]-Q[i])*t),zz)
            while u<L-.01:
                w=r.uniform(.52,1.25);w=L-u if L-u-w<.4 else w;g=.007;a,b=(u+g)/L,(u+w-g)/L;u+=w;pr=r.uniform(-.012,.022)
                nn=Lp(p0,.5,0)-Lp(q0,.5,0);nn/=np.linalg.norm(nn);e=.020/L
                O=[Lp(p0,a,z+g),Lp(p0,b,z+g),Lp(p1,b,z+h-g),Lp(p1,a,z+h-g)]
                I=[Lp(p0,a+e,z+g+.02),Lp(p0,b-e,z+g+.02),Lp(p1,b-e,z+h-g-.02),Lp(p1,a+e,z+h-g-.02)]
                V=[x+nn*pr for x in O]+[x+nn*(pr+.018)for x in I]+[Lp(q0,a,z+g),Lp(q0,b,z+g),Lp(q1,b,z+h-g),Lp(q1,a,z+h-g)]
                tone=r.uniform(.80,1);nz=r.random();t=np.array([sea_tint(v[2],nz,v[0])*tone for v in V])
                m.add(V,[(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(8,9,1,0),(9,10,2,1),(10,11,3,2),(11,8,0,3)],'Limestone',tint=t)
        z+=h
    o,ii=offline(SEAWALL,.05),offline(SEAWALL,-.62)
    for i in range(len(SEAWALL)-1):
        L=np.linalg.norm(o[i+1]-o[i]);u=0
        while u<L-.01:
            w=r.uniform(.75,1.4);w=L-u if L-u-w<.5 else w;a,b=(u+.007)/L,(u+w-.007)/L;u+=w;P=lambda Q,t:Q[i]+(Q[i+1]-Q[i])*t
            q=np.array([P(o,a),P(o,b),P(ii,b),P(ii,a)]);c=q.mean(0);ins=c+(q-c)*(1-.026/np.linalg.norm(q-c,axis=1)[:,None]);j=-r.uniform(0,.008);wn=-r.uniform(0,.010)
            V=[(*x,1.84+j+(wn if k<2 else 0))for k,x in enumerate(ins)]+[(*x,1.84+j-.022)for x in q]+[(*x,1.62)for x in q];t=np.array([1,.96,.89])*r.uniform(.78,1)
            m.add(V,[(0,1,2,3),(4,5,1,0),(5,6,2,1),(6,7,3,2),(7,4,0,3),(8,9,5,4),(9,10,6,5),(10,11,7,6),(11,8,4,7)],'Limestone',tint=t)
def flights(m):
    r=seed('flights')
    for f in st.S['market_stair']:
        for i in range(6):
            n=-f['first_y']+.38*i;z=f['lower']+.14*i;x=-64.
            m.quad([(-63.99,n+.02,z+.124),(-59.01,n+.02,z+.124),(-59.01,n+.41,z+.124),(-63.99,n+.41,z+.124)],'Earth',A(0,0,1),tint=.5)
            while x<-59.001:
                w=r.uniform(.68,1.3);w=-59-x if -59-x-w<.45 else w;t=np.array([1,.965,.90])*r.uniform(.80,1);b=.013
                worn=lambda q:-.006*math.exp(-((q+61.5)/1.3)**2)
                ring=[[(q,n,z-.10),(q,n,z+.14-b),(q,n+b,z+.14+worn(q)),(q,n+.40,z+.14),(q,n+.42,z+.13),(q,n+.42,z-.10)]for q in np.linspace(x+.004,x+w-.004,4)]
                m.grid(ring,'Limestone',tint=np.tile(np.outer([.55,.80,1.,.96,.6,.5],t),(4,1)),smooth=False)
                m.add(ring[0],np.arange(6),'Limestone',tint=t*.6,flip=True);m.add(ring[-1],np.arange(6),'Limestone',tint=t*.6);x+=w
def cheeks(m,ch):
    """Eight sections, lengths from Cheeks.csv. Gutter against the treads, kerb outside it, 0.30 m in all."""
    zf=lambda x,n:st.stairz(n);zz=lambda v:float(st.stairz(v))
    for row,a,b in st.CHEEKS:
        s,x=(-1,-64)if row=='W'else(1,-59);line=sorted({a,b,*[v+10*i for i in range(4)for v in(18.8,20.7)if a<v+10*i<b]})
        kerb(m,[(x+s*.11,q)for q in line],zf,f'cheek{a}{row}',.19,.10,.40,-s)
        for p,q in zip(line,line[1:]):
            L=np.linspace(p,q,max(1,int((q-p)/.6))+1)
            ch.grid([[(min(x,x+s*.11),v,zz(v)-.065)for v in L],[(max(x,x+s*.11),v,zz(v)-.065)for v in L]],'Limestone',tint=(.55,.55,.48),up=True,smooth=False)
def jetty(d,p):
    r=seed('jetty');Z=lambda v:1.84-.10*np.clip(v-4,0,5.2);n=36;pitch=(15.2-4.0)/n
    for q in range(n):
        y=4+pitch*q+.006;e=4+pitch*(q+1)-.006;j=r.uniform(-.018,.018,2);t=np.array([1,.97,.93])*r.uniform(.68,1)
        z0,z1=float(Z(y)),float(Z(e));sk=r.uniform(-.004,.001);x0,x1=-63.1+j[0]*.5+.009,-59.9+j[1]*.5-.009;b=.008
        V=[(x0,-y,z0+sk),(x1,-y,z0+sk),(x1,-e,z1+sk),(x0,-e,z1+sk)];T_=[(x0+b,-y-b,z0+sk),(x1-b,-y-b,z0+sk),(x1-b,-e+b,z1+sk),(x0+b,-e+b,z1+sk)]
        P=T_+[(a,v,z-.012)for a,v,z in V]+[(a,v,z-.075)for a,v,z in V];G=[(3,2,1,0)]+[(a,(a+1)%4,(a+1)%4+4,a+4)for a in range(4)]+[(a+4,(a+1)%4+4,(a+1)%4+8,a+8)for a in range(4)]+[(8,9,10,11)]
        d.add(P,G,'TimberAged',uv=np.array([[[P[v][0]/1.2+y*3.1,(P[v][1]+P[v][2])/1.2]for v in f]for f in G]),tint=t)
        for x in(-62.88,-61.5,-60.12):zc=float(Z(y+.146))+sk;d.box((x-.012,-y-.16,zc-.002),(x+.012,-y-.136,zc+.004),'Iron')
    for x in(-62.88,-61.92,-61.08,-60.12):
        for a,b in((3.85,9.2),(9.2,15.12)):p.beam((x,-a,float(Z(a))-.195),(x,-b,float(Z(b))-.195),.18,.24,tint=.72)
    for i,(x,yy) in enumerate(st.S['landing']['posts']):
        g=float(st.ground(x,-yy));top=float(Z(yy))+.42+(i*37%5)*.02;zs=[g-1.2,-.1,.25,.8,top];o=.17
        p.tube([(x+.01*math.sin(i+k),-yy,z)for k,z in enumerate(zs)],.13,'TimberAged',12,tint=np.array([[.30,.34,.26],[.30,.34,.26],[.44,.46,.36],[.92,.89,.84],[.85,.8,.74]]))
        if i%2==0:p.beam((-63.12,-yy+o,float(Z(yy))-.44),(-59.88,-yy+o,float(Z(yy))-.44),.14,.22,tint=.68)
    for a,b in((6.65,9.2),(12.15,15.)):
        for x in(-62.88,-60.12):p.beam((x,-a,float(Z(a))-.52),(x,-b,-.15),.10,.12,tint=.55)
    for i in range(8):p.beam((-61.95,-15.27,-.55+.30*i),(-61.35,-15.27,-.55+.30*i),.05,.07,tint=.45 if i<3 else .8)
    for x in(-62.,-61.3):p.beam((x,-15.25,-.8),(x,-15.25,1.30),.09,.07,tint=.7)
def slipway(m,w):
    zf=st.SLIPZ;bed(m,st.SLIP,zf,'Earth',-.10,1.2,.6)
    tf=lambda x,n:.45 if st.SLIPZ(x,n)<.12 else .62 if st.SLIPZ(x,n)<.5 else .92
    pave(m,st.SLIP,lambda x,n:zf(x,n)-.035,'slip','x',(.38,.62),(.42,.9),.03,tonef=tf)
    for x in(-81.8,-79.6):
        k=[11.55]+list(np.linspace(9.6,-7.7,6))
        for a,b in zip(k,k[1:]):w.beam((x,a-.01,float(zf(0,a))+.045),(x,b+.01,float(zf(0,b))+.045),.22,.14,tint=.62 if b<4 else .88,bev=.012)
    for i in range(13):
        n=11-1.5*i;w.beam((-82.4,n,float(zf(0,n))-.05),(-79.,n,float(zf(0,n))-.05),.20,.14,tint=.5 if n<3 else .75)
    r=seed('slipsill')
    for a in np.linspace(-83.28,-78.12,6)[:-1]:m.box((a+.004,11.50,1.30),(a+1.028,11.74,1.846),'Limestone',tint=r.uniform(.72,.95),bev=.012)
    for x,s in((-83.3,1),(-78.1,-1)):kerb(m,[(x,-7.8),(x,9.78)],zf,f'slipk{s}',.28,.10,.8,s)

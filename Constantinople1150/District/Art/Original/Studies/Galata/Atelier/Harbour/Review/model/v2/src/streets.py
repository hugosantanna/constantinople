"""Ground of issue 2. Every paved outline comes from SurfaceLoops.json and every level from the grade functions in setout.py.
The ground never travels with a house. Between the paving and the approved limit of disturbance the soil is graded back to the existing surface."""
Q0=st.flat(1.84);ZONES=[]           # name, outline, level. Read later by dressing and backdrop
BREAK_X=(-49.,-47.6,-43.6,-42.2)
def loops(k):return [(p,st.HF[k])for p in st.LOOP[k]]
def cells(poly,step,xs=(),ns=()):
    """Cut any outline into small convex windows so graded levels stay true inside the outline."""
    x=[p[0]for p in poly];n=[p[1]for p in poly]
    def cuts(a,b,ex):
        c=sorted({a,b,*[q for q in ex if a+1e-4<q<b-1e-4]});o=[]
        for u,v in zip(c,c[1:]):o+=list(np.linspace(u,v,max(1,math.ceil((v-u)/step))+1)[:-1])
        return o+[b]
    X=cuts(min(x),max(x),xs);N=cuts(min(n),max(n),ns)
    for a,b in zip(X,X[1:]):
        for c,d in zip(N,N[1:]):
            q=clip(poly,rect(a,c,b,d))
            if len(q)>2:
                o=[q[0]]
                for p in q[1:]:
                    if math.hypot(p[0]-o[-1][0],p[1]-o[-1][1])>1e-4:o.append(p)
                if len(o)>2 and math.hypot(o[0][0]-o[-1][0],o[0][1]-o[-1][1])<1e-4:o.pop()
                if len(o)>2 and area(o)>1e-4:yield o
def tris(q):
    for t in tessellate_polygon([[Vector((x,n,0))for x,n in q]]):
        v=[q[i]for i in t]
        if area(v)<0:v=v[::-1]
        if area(v)>2e-5:yield v
def convex(q):
    k=len(q);return all((q[(i+1)%k][0]-q[i][0])*(q[(i+2)%k][1]-q[(i+1)%k][1])-(q[(i+1)%k][1]-q[i][1])*(q[(i+2)%k][0]-q[(i+1)%k][0])>-1e-6 for i in range(k))
def bedding(m,poly,zf,mat,dz=-.024,step=.8,tint=.7,ns=()):
    for q in cells(poly,step,BREAK_X,ns):
        for v in([q]if convex(q)and len(q)<5 else tris(q)):m.add([(x,n,float(zf(x,n))+dz)for x,n in v],tuple(range(len(v))),mat,tint=tint,up=True,off=False)
def solid(owner,poly,zf,step=3.,ns=(),th=.4):
    for q in cells(poly,step,BREAK_X,ns):
        for v in([q]if convex(q)else tris(q)):prism(owner,v,zf,th)
def walk_(k,m,owner,rows=(.40,.66),run=(.5,1.05),along='x',ang=0.,tone=.95,step=.8,cs=3.,ns=(),depth=1.3,skip=None,paveit=True):
    for i,(p,zf)in enumerate(loops(k)):
        bedding(m,p,zf,'Earth',step=step,ns=ns)
        if paveit:gr.pave(m,p,zf,f'{k}{i}',along,rows,run,tone=tone,ang=ang,skip=skip)
        gr.skirt(m,p,zf,depth);solid(owner,p,zf,cs,ns);ZONES.append((k if i==0 else f'{k}{i}',p,zf))
# ---------------------------------------------------------------- quay
gq=MB('quayp');QP=st.QUAY;at=lambda x,n:min(range(len(QP)),key=lambda i:math.hypot(QP[i][0]-x,QP[i][1]-n));i=at(-18,7.4);j=at(-76.8,13.5)
seq=[QP[(i+k)%len(QP)]for k in range((j-i)%len(QP))]
inner=[tuple(p)for p in gr.offline(gr.SEAWALL,-.62)[:-1]]+[tuple(gr.offline(gr.SEAWALL,-.62)[-1])]+seq[1:]
TR=[[(-61.5,-4),(-61.5,8),(-61.5,17)],[(-61.5,3),(-55.6,10),(-55.7,16)],[(-45.6,16),(-46,10.5),(-55,8.5),(-61.5,9)],[(-77.5,10.7),(-73.,9),(-66,12.5),(-61.5,14)],[(-55,8.5),(-40,3),(-28,3.8),(-18,5.7)]]
def traffic(x,n):
    d=9.
    for l in TR:
        for a,b in zip(l,l[1:]):a,b=A(*a),A(*b);t=np.clip(((x-a[0])*(b-a)[0]+(n-a[1])*(b-a)[1])/((b-a)@(b-a)),0,1);q=a+(b-a)*t;d=min(d,math.hypot(x-q[0],n-q[1]))
    w=float(wob(np.array([x*.6]),np.array([n*.6]),np.array([0.]))[0]);return 1-.26*math.exp(-(d/(1.0+.5*w))**2)-.10*w-.10*math.exp(-max(0,n+2.6)/1.6)
QZ=st.HF['Q'];bedding(gq,QP,QZ,'Earth',step=1.5);gr.pave(gq,inner,QZ,'quay','x',(.34,.60),(.42,1.02),.017,tonef=traffic)
ZONES.append(('Q',QP,QZ));solid('HB_Ground_QuayPaving',QP,QZ,14.,(4.,16.,17.),.5);land_side=[q for q in seq if q[0]>-43.65][:4]
gr.skirt(gq,seq[:4],QZ,1.,False);p,zf=loops('D0')[0];bedding(gq,p,zf,'Limestone',-.012,2,.85);ZONES.append(('D0',p,zf));solid('HB_Ground_QuayPaving',p,zf,9.,(),.5);put(gq,'HB_Ground_QuayPaving',CG)
sw=MB('sw');gr.quaywall(sw)
for x,n in((-70.9,-1.955),(-66.0,-3.137),(-56.6,-3.566),(-43.1,-4.9),(-30.,-2.9)):
    sw.box((x-.22,n-.22,.86),(x+.22,n+.1,1.24),'Limestone',tint=.72,bev=.02);sw.box((x-.12,n-.226,.94),(x+.12,n-.10,1.14),'Earth',tint=.06);sw.box((x-.13,n-.42,.86),(x+.13,n-.15,.92),'Limestone',tint=(.5,.55,.45),bev=.015)
put(sw,'HB_Ground_SeaWall',CG)
so,sm,si=gr.offline(gr.SEAWALL,.22),gr.offline(gr.SEAWALL,.0),gr.offline(gr.SEAWALL,-.4)
for i in range(len(so)-1):ucx('HB_Ground_SeaWall',[(*so[i],-.95),(*so[i+1],-.95),(*si[i+1],-.95),(*si[i],-.95),(*sm[i],1.8),(*sm[i+1],1.8),(*si[i+1],1.8),(*si[i],1.8)])
# ---------------------------------------------------------------- market stair, landings and the eight drain sections
ms=MB('stair');ch=MB('stairch');gr.flights(ms);gr.cheeks(ms,ch)
for i,p in enumerate(st.LAND):
    z=1.84+.84*i;q=rect(p[0][0],p[0][1]+(.42 if i else 0),p[2][0],p[2][1])
    gr.bed(ms,q,st.flat(z),'Earth');gr.pave(ms,q,st.flat(z),'land%d'%i,'x',(.45,.72),(.6,1.2));ZONES.append((f'Landing{i}',p,st.flat(z)));prism('HB_Ground_MarketStair',p,st.flat(z),.4);gr.skirt(ms,q,st.flat(z),.6)
for i,f in enumerate(st.S['market_stair']):
    ZONES.append((f'Flight{i+1}',st.R(-64,-f['first_y'],-59,-f['top_y']),lambda x,n:st.stairz(n)+0*np.asarray(x,float)))
    for k in range(6):n=-f['first_y']+.38*k;ucx('HB_Ground_MarketStair',((-64,n,f['lower']-.2),(-59,n+(.38 if k<5 else .42),f['lower']+.14*(k+1))))
put(ms,'HB_Ground_MarketStair',CG);put(ch,'HB_Ground_StairDrains',CG)
# ---------------------------------------------------------------- yards, drain lane, paths
JN=[float(v)for v in st._w[:,1]]
ap=MB('aprons');walk_('B1 apron',ap,'HB_Ground_Aprons',(.35,.6),(.4,.85),tone=.93);put(ap,'HB_Ground_Aprons',CG)
ys=MB('yards');rough=lambda s,k:(lambda x,n:s*float(np.clip(wob(np.array([x*.9]),np.array([n*.9]),np.array([k*3.]))[0]*2.4-1.,0,1)))
for i,(k,b,tn,sk)in enumerate((('W2 yard','W2',.95,.35),('W3 yard','W3',.95,.35),('W4 yard','W4',.97,.30),('W back',None,.90,.55),('M2 yard','M2',.95,.30),('M3 yard','M3',.95,.35),('M4 yard','M4',.97,.30),('M back',None,.90,.55),('B2 yard','B2',.90,.50),('B3 yard','B3',.92,.45),('Silk','S1',1.,.12),('T1 yard','T1',.84,.50),('Hitch strip',None,.88,.40))):
    walk_(k,ys,'HB_Ground_Yards',ang=math.radians(st.RZ[b]*.8)if b else 0.,tone=tn,skip=rough(sk,i),cs=.8 if k in('M2 yard','M3 yard','M4 yard','M back')and 0 else 3.,ns=())
put(ys,'HB_Ground_Yards',CG)
ai=MB('aisle');walk_('D',ai,'HB_Ground_WestAisle',(.36,.6),(.4,.85),'n',tone=.93,cs=20.,ns=JN,skip=rough(.3,40))
gr.kerb(ai,[(-76.88,16.4),(-76.78,24.8),(-76.78,27.0)],st.HF['D'],'aik',.18,.12,1.,-1);put(ai,'HB_Ground_WestAisle',CG)
# ---------------------------------------------------------------- pack lane: set stone inside the quarter, compacted earth above it
def near(P,kd):
    def f(x,n):
        x,n=np.broadcast_arrays(np.asarray(x,float),np.asarray(n,float));o=np.zeros(x.shape)
        for i in np.ndindex(x.shape):
            g=kd.find_n((float(x[i]),float(n[i]),0),2);a,b=P[g[0][1]],P[g[-1][1]];d=b[:2]-a[:2];t=np.clip(np.dot(A(x[i],n[i])-a[:2],d)/max(d@d,1e-9),0,1);o[i]=a[2]+(b[2]-a[2])*t
        return o
    return f
def lined(P):
    K=kdtree.KDTree(len(P));[K.insert((*p[:2],0),i)for i,p in enumerate(P)];K.balance();return near(P,K)
pk=MB('pack');lz=lambda x,n:st.lanez(n)+0*np.asarray(x,float);LR=st.R(-47.6,5.7,-43.6,60);bedding(pk,LR,lz,'Earth',ns=(16,17,18));gr.pave(pk,LR,lz,'lane','x',(.34,.56),(.40,.82),tone=.92);gr.skirt(pk,LR,lz,1.);ZONES.append(('PackLane',LR,lz))
for a,b in((17.1,24.7),(27.3,28.8),(33.2,34.7),(37.3,44.7),(47.3,54.7),(57.3,60)):gr.kerb(pk,[(-47.6,a),(-47.6,b)],lz,f'lkw{a}',.22,.05,.5,1)
for a,b in((16,44.7),(47.3,60)):gr.kerb(pk,[(-43.6,a),(-43.6,b)],lz,f'lke{a}',.22,.05,.5,-1)
B_OLD=[A(*[float(v)for v in st.unbank(*w)])for w in((-128,-149),(-4,-77))];LU=st.LANE[st.LANE[:,1]>=59.6];LU=np.r_[LU[:-1:2],LU[-1:]];nn=gr.ribbon(pk,LU,4.,'Earth',tag='lane');r=seed('edge')
for s in(1,-1):
    i=0
    while i<len(LU)-2:
        i=min(i+int(r.integers(1,4)),len(LU)-1);p=LU[i];
        if abs(np.cross(B_OLD[1]-B_OLD[0],p[:2]-B_OLD[0]))/np.linalg.norm(B_OLD[1]-B_OLD[0])<3.2:continue
        o=p[:2]+nn[i]*s*(2.32+r.uniform(0,.14));w=r.uniform(.11,.22)
        pk.lathe([(w*1.05,-.22),(w,.02),(w*.7,w*.45),(0,w*.52)],'Limestone',7,tint=r.uniform(.6,.95),M=T(o[0],o[1],p[2]-.04,r.random()*6)@Matrix.Diagonal((1.3,.85,1,1)))
UL,UR=st.strip(LU,4.);lu=lined(LU);ZONES.append(('LaneUpper',[tuple(p)for p in UL]+[tuple(p)for p in UR[::-1]],lu))
for a in range(0,len(LU)-1,6):b=min(a+6,len(LU)-1);prism('HB_Ground_PackLane',[tuple(UL[a]),tuple(UL[b]),tuple(UR[b]),tuple(UR[a])],lu,.4)
kn=[5.7,14,16,17,18,20,24,28,32,36,40,44,48,52,56,60]
for a,b in zip(kn,kn[1:]):prism('HB_Ground_PackLane',rect(-47.6,a,-43.6,b),lz,.4)
put(pk,'HB_Ground_PackLane',CG)
fp=MB('paths');bedding(fp,st.LOOP['Hide path'][0],st.HF['Hide path'],'Earth',-.004,.4,.95);gr.skirt(fp,st.LOOP['Hide path'][0],st.HF['Hide path'],.8);solid('HB_Ground_Footpaths',st.LOOP['Hide path'][0],st.HF['Hide path'],1.6);ZONES.append(('Hide path',st.LOOP['Hide path'][0],st.HF['Hide path']))
for k,P,w in(('A-link',st.TRAIL[st.TRAIL[:,1]>57.35],3.),('F-link',st.SPUR,2.5)):
    Q=P.copy();f=lined(Q);gr.ribbon(fp,Q,w,'Earth',tag=k,prof=((-.5,-.02),(-.2,-.004),(.1,0),(.5,-.02)));a,b=st.strip(Q,w);pl=[tuple(p)for p in a]+[tuple(p)for p in b[::-1]];gr.skirt(fp,pl,f,.6);ZONES.append((k,pl,f))
    for i in range(0,len(Q)-1,4):j=min(i+4,len(Q)-1);prism('HB_Ground_Footpaths',[tuple(a[i]),tuple(a[j]),tuple(b[j]),tuple(b[i])],f)
put(fp,'HB_Ground_Footpaths',CG)
fs=MB('fs')
for k in('B1 floor','S2 floor'):
    p,zf=loops(k)[0];ZONES.append((k,p,zf));gr.skirt(fs,p,zf,1.6)          # floors themselves belong to the two open frames
put(fs,'HB_Ground_ShedFootings',CG)
# ---------------------------------------------------------------- slip and berth, unchanged from issue 1
sl=MB('slip');sr=MB('sliprail');gr.slipway(sl,sr);put(sl,'HB_Berth_SlipStone',CL);put(sr,'HB_Berth_SlipTimber',CL);prism('HB_Berth_SlipStone',st.SLIP,st.SLIPZ);ZONES.append(('Slip',st.SLIP,lambda x,n:st.SLIPZ(x,n)-.1))
jd=MB('jd');jp=MB('jp');gr.jetty(jd,jp);put(jd,'HB_Berth_Deck',CL);put(jp,'HB_Berth_Piles',CL)
ucx('HB_Berth_Deck',[(-63.1,-9.2,1.02),(-59.9,-9.2,1.02),(-59.9,-4,1.54),(-63.1,-4,1.54),(-63.1,-9.2,1.32),(-59.9,-9.2,1.32),(-59.9,-4,1.84),(-63.1,-4,1.84)]);ucx('HB_Berth_Deck',((-63.1,-15.2,1.02),(-59.9,-9.2,1.32)))
for x,y in st.S['landing']['posts']:ucx('HB_Berth_Piles',((x-.13,-y-.13,-2.5),(x+.13,-y+.13,1.7)))
# ---------------------------------------------------------------- soil between the paving and the limit of disturbance
def smp(poly,step=.25):
    o=[]
    for a,b in zip(poly,poly[1:]+poly[:1]):
        a,b=A(*a),A(*b);k=max(1,int(np.linalg.norm(b-a)/step));o+=[a+(b-a)*t/k for t in range(k)]
    return np.array(o)
def tree(P):
    K=kdtree.KDTree(len(P));[K.insert((p[0],p[1],0),i)for i,p in enumerate(P)];K.balance();return K
SZ=[]
for k,p,f in ZONES:
    q=smp(list(p));SZ+=[(x,n,float(z))for(x,n),z in zip(q,np.broadcast_to(np.asarray(f(q[:,0],q[:,1]),float),len(q)))]
SZ=np.array(SZ);KZ=tree(SZ);KM=tree(np.concatenate([smp([tuple(p)for p in q],.2)for _,q in st.LIM]))
def inlim(x,n):
    m=np.zeros(np.shape(x),bool)
    for out,q in st.LIM:
        if out:m|=inside(q,x,n)
    for out,q in st.LIM:
        if not out:m&=~inside(q,x,n)
    return m
def zone_at(x,n):
    for k,p,f in ZONES:
        if inside(p,x,n):return k,float(f(x,n))
    return None
def soil(x,n,H=None,lim=None):
    """Finished soil at one point outside the paving. Existing level beyond the limit."""
    H=float(st.ground(x,n))if H is None else H
    if not(inlim(np.array([x]),np.array([n]))[0]if lim is None else lim):return H
    g=KZ.find_n((x,n,0),14);d0=g[0][2];w=np.array([1/(q[2]+.02)**3 for q in g]);z=float(w@SZ[[q[1]for q in g],2]/w.sum())-.05;dm=KM.find((x,n,0))[2]
    if H<.35 and z>H:return H
    t=d0/(d0+dm+1e-6);t=t*t*(3-2*t);return z+(H-z)*t
# low returns: every outer paving edge gets edging stones, a stone return where the bank stands above it, a raised edge over a drop
rt=MB('returns');RET=[];EDGE=[];r=seed('returns');WP=list(st.WALL.values());DR=[rect(-64.3 if q=='W'else-59,a,-64 if q=='W'else-58.7,b)for q,a,b in st.CHEEKS] # houses and drain sections
def edging(k,f,u,v,d,o):
    """One length of edge. Splits itself where a neighbour begins, so corners close up to the next surface."""
    c=(u+v)/2;l=np.linalg.norm(v-u);taken=lambda hs:any(zone_at(*q)or any(inside(w,*q)for w in WP+DR)for g in(u+d*min(.04,l/5),c,v-d*min(.04,l/5))for h in hs for q in(g+o*h,))
    wide=not taken((.02,.10,.26,.42))
    if not wide and l>.24:edging(k,f,u,c,d,o);edging(k,f,c,v,d,o);return
    if not wide:
        if not taken((.01,.05,.11)):gr.kerb(rt,[tuple(u),tuple(v)],f,f'slim{c[0]:.2f}{c[1]:.2f}',.12,-.004,.45,-1,(.2,.7))
        elif not taken((.01,.05)):gr.kerb(rt,[tuple(u),tuple(v)],f,f'slip{c[0]:.2f}{c[1]:.2f}',.055,-.008,.45,-1,(.2,.7))
        return
    z=float(f(*c));e=max(float(st.ground(*(q+o*.45)))for q in(u,c,v))-z;EDGE.append((c+o*.2,o));tag=f'{k}{c[0]:.2f}{c[1]:.2f}'
    if e>.24:
        top=min(1.0,math.ceil((e+.05)/.07)*.07);h=-.12;j=0
        while h<top-.02:t=min(top,h+r.uniform(.24,.32));t=top if top-t<.12 else t;gr.kerb(rt,[tuple(u),tuple(v)],f,f'ret{tag}{j}',.40,t,-h,-1,(.42,.8));h=t-.012;j+=1
        RET.append((k,'cut',round(float(c[0]),2),round(float(c[1]),2),round(e,2),(tuple(u),tuple(v),.40,top)));hull_proxy('HB_Ground_Returns',[(*q,float(f(*g))+h)for g in(u,v)for q in(g,g+o*.40)for h in(-.3,top)])
    elif e<-.42:
        gr.kerb(rt,[tuple(u),tuple(v)],f,f'cop{tag}',.32,.20,.02,-1,(.6,1.1));h=-.02;j=0 # coping over coursed rubble
        while h>e-.5:t=r.uniform(.24,.34);gr.kerb(rt,[tuple(u),tuple(v)],f,f'low{tag}{j}',.28,h-.004,-h+t,-1,(.35,.75),'Limestone');h-=t;j+=1
        RET.append((k,'drop',round(float(c[0]),2),round(float(c[1]),2),round(e,2),(tuple(u),tuple(v),.30,.20)));hull_proxy('HB_Ground_Returns',[(*q,float(f(*g))+h)for g in(u,v)for q in(g,g+o*.30)for h in(-.9,.20)])
    else:gr.kerb(rt,[tuple(u),tuple(v)],f,f'edge{tag}',r.uniform(.14,.23),r.choice([-.004,.004,.012]),.35,-1,(.3,.7))
for k,p,f in ZONES:
    if k not in st.LOOP or k in('Q','A-link','F-link','D0','B1 apron','Hide path','B1 floor','Berth','Hitch strip'):continue
    for a,b in zip(p,p[1:]+p[:1]):
        a,b=A(*a),A(*b);L=np.linalg.norm(b-a);d=(b-a)/L;o=A(d[1],-d[0]);m=max(1,round(L/.8))
        for i in range(m):edging(k,f,a+d*L*i/m,a+d*L*(i+1)/m,d,o)
put(rt,'HB_Ground_Returns',CG)
KL=tree([((q[0][0]+(q[1][0]-q[0][0])*t),(q[0][1]+(q[1][1]-q[0][1])*t))for*_a,q in RET if _a[1]=='drop'for t in(0,.25,.5,.75,1)])
KR=tree([((q[0][0]+(q[1][0]-q[0][0])*t),(q[0][1]+(q[1][1]-q[0][1])*t))for*_,q in RET for t in(0,.25,.5,.75,1)])if RET else None
print('ground',round(time.time()-t0,1),'returns',len(RET),collections.Counter((q[0],q[1])for q in RET))

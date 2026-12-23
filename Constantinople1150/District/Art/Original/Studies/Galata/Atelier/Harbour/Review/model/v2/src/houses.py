"""All fourteen scheduled buildings. Executed inside build.py so helpers and collections are shared."""
SHELL={'M2','M4','W3','W4','B3','S1'}
STYLE={ # lower finish, upper finish, lower tone, upper tone, quoin dropout
'M1':('LimeWorn','LimeSound',(1,.84,.68),(1,.90,.72),.05),'M2':('Rubble','LimeWorn',(.98,.93,.86),(1,.82,.70),.3),
'M3':('LimeWorn','LimeWorn',(.97,.95,.92),(1,1,1),.35),'M4':('LimeWorn','LimeSound',(1,.95,.86),(1,.955,.84),.2),
'W1':('Rubble','Rubble',(.93,.91,.86),(1,1,1),.1),'W2':('LimeSound','LimeSound',(.98,.88,.72),(1,1,1),.4),
'W3':('Rubble','LimeSound',(1,.96,.88),(.97,.95,.92),.15),'W4':('LimeSound','LimeSound',(.98,.94,.88),(1,.985,.95),.6),
'B2':('Rubble','Rubble',(.95,.93,.90),(1,1,1),.1),'B3':('Rubble','LimeWorn',(.93,.90,.85),(.96,.92,.86),.25),
'S1':('LimeWorn','LimeSound',(1,.98,.94),(1,.985,.945),.3),'T1':('Rubble','Rubble',(1,.94,.85),(1,1,1),.5)}
def openset(b,face,lower):
    W=b['width']if face in('+Y','-Y')else b['depth'];r=[]
    for o in st.OPEN:
        if o['kit']!=b['kit'] or o['face']!=face or (o['sill']<(b['storey'] or 99))!=lower:continue
        if b['id']in('M2','W3') and face=='+Y' and not lower:continue
        c=W/2+(o['offset'] if face in('+Y','-Y')else -o['offset'])
        r.append((o,(c-o['clear_width']/2,c+o['clear_width']/2,b['ffl']+o['sill'],b['ffl']+o['head_or_spring'],o['arch_radius'])))
    return r
def faces(b):
    W,D=b['width'],b['depth']
    return{'+Y':(A(b['x0'],b['n0'],0),X,-Y,W),'-Y':(A(b['x0'],b['n1'],0),X,Y,W),'+X':(A(b['x1'],b['n0'],0),Y,X,D),'-X':(A(b['x0'],b['n0'],0),Y,-X,D)}
def wallboxes(owner,p0,u,nout,L,z0,z1,th,ops,an):
    pos=lambda q,z,d:p0+q*u-d*nout+A(0,0,z);q=0
    for a,b,s,h,r in sorted(ops):
        if a>q+.01:ucx(owner,(pos(q,z0,0),pos(a,z1,th)),an)
        if s>z0+.02:ucx(owner,(pos(a,z0,0),pos(b,s,th)),an)
        ucx(owner,(pos(a,h+r,0),pos(b,z1,th)),an);q=b
    ucx(owner,(pos(q,z0,0),pos(L,z1,th)),an)
def leaves(b,face,ops,pf,u,nout,th,rng,an):
    bid=b['id'];n=0;fc={'+Y':'Front','-Y':'Rear','+X':'East','-X':'West'}[face]
    for o,(a,c,s,h,r) in ops:
        kind=o['kind'];w=c-a;n+=1
        if kind=='shutter':
            low=bool(b['storey'] and o['sill']<b['storey']);mode='fold' if low else str(rng.choice(['open','ajar','shut'],p=[.62,.22,.16]))
            for side,q,d0 in(('L',a,u),('R',c,-u)):
                g={'fold':174,'open':float(rng.uniform(88,122)),'ajar':float(rng.uniform(18,48)),'shut':1.5}[mode]
                leaf(bid,f'Shutter_{fc}{"" if low else "Up"}_{n:02d}{side}',pf(q,s+.012,-.045),d0,nout,w/2-.006,h-s-.024,g,3,.032,175 if low else 125,an)
        elif kind=='door':
            right=bid=='M1';g=84 if bid not in SHELL else 0;q,d0=(c,-u)if right else(a,u)
            leaf(bid,f'Door_{fc}',pf(q,s+.012,th-.03),d0,-nout,w-.014,h-s-.024,g,5,.05,90,an)
        elif kind=='side entry':
            for side,q,d0 in(('L',a,u),('R',c,-u)):leaf(bid,f'SideDoor_{fc}_{side}',pf(q,s+.012,th-.03),d0,-nout,w/2-.007,h-s-.024,86,3,.045,90,an)
def bldg(b):
    bid=b['id'];rng=seed('bld',bid);an=(b['cx'],b['cn'],b['ffl']);z=b['ffl'];c=BC[bid];K=b['kit'];t=b['overhang'];E_=z+b['eaves'];top=E_+t*b['pitch']-.17
    e=bpy.data.objects.new(f'HB_{bid}_Anchor',None);e.empty_display_size=1;e.location=an;c.objects.link(e);e['use']=b['use'];land(e);e['ffl_abs']=z;e['ridge_abs']=b['ridge_z']
    mw,mt,mr,mf,mx=(MB(bid+q)for q in('w','t','r','f','x'))
    if K in 'HRW':
        lo,up,tl,tu,sk=STYLE[bid];S=b['storey'];oriel=bid in st.EX and 'oriel'in st.EX[bid]['use']
        for f,(p0,u,nout,L) in faces(b).items():
            gab=(b['form']=='gable'and f in('+X','-X'))or(b['form']=='long gable'and f in('+Y','-Y'))
            tf=(lambda q,L=L:top+min(q,L-q)*b['pitch'])if gab else None
            pf=lambda q,zz,d,p0=p0,u=u,nout=nout:p0+q*u-d*nout+A(0,0,zz)
            ol=openset(b,f,True);z1=z+S if S else top;own=f'HB_{bid}_Walls'
            wall(mw,p0,u,nout,L,z-FD(b),z1,.45,[o[1]for o in ol],lo,'LimeSound',z,tl,None if S else tf)
            trims(mt,ol,pf,u,nout,z,K);leaves(b,f,ol,pf,u,nout,.45,rng,an);wallboxes(own,p0,u,nout,L,z-FD(b),z1,.45,[o[1]for o in ol],an);allo=list(ol)
            if S:
                ou=openset(b,f,False);oo=[o[1]for o in ou]
                if oriel and f=='+Y':x=st.EX[bid];oo=[(x['x0']-b['x0']+.35,x['x1']-b['x0']-.35,z+3.0,z+5.15,0)]
                wall(mw,p0,u,nout,L,z+S,top,.28,oo,up,'LimeSound',z,tu,tf);trims(mt,ou,pf,u,nout,z,K)
                leaves(b,f,ou,pf,u,nout,.28,rng,an);wallboxes(own,p0,u,nout,L,z+S,top,.28,oo,an);allo+=ou
            for h in[.34,2.82,2.97]+([3.55,5.85]if b['eaves']>5.9 else[3.21]):
                if h+.07<top-z and not(oriel and f=='+Y' and h>2.6):band(mt,L,z+h,allo,pf,nout,skip=.0 if bid in('M1','S1')else .16)
            if S and not(oriel and f=='+Y'):band(mt,L,z+S,allo,pf,nout,'TimberAged',.117,.02,.82)
            if gab:
                h=top+L/2*b['pitch']-.62;q=L/2
                for j in range(3):mt.box(*lohi(pf(q-.19+.14*j,h-.15,-.004),pf(q-.19+.14*j+.09,h+.12,.03)),'TimberAged',tint=.32)
                mt.box(*lohi(pf(q-.28,h-.21,-.03),pf(q+.31,h-.15,.05)),'Limestone')
        repairs(b,mt,rng)
        quoins(mt,b,z+.02,(z+S if S else top)-.02,sk,rng)
        if S:quoins(mt,b,z+S+.16,top-.2,min(.95,sk+.45),rng)
        roof(mr,mf,b,rng,full=bid not in SHELL);ground_floor(b,mx,rng)
        if S:upper_floor(b,mf,mx,an)
        if bid in st.EX:extra(b,mw,mt,mr,mf,mx,an,rng)
        if not S:
            if b['form']=='gable':
                for q in np.linspace(b['x0']+b['width']/3,b['x1']-b['width']/3,2):truss(mf,(q,b['n0']+.25),(q,b['n1']-.25),top,0,0,(b['depth']/2-.1)*b['pitch']-.05)
            else:
                for q in np.linspace(b['n0']+1.3,b['n1']-1.3,2):mf.beam((b['x0']+.2,q,top-.12),(b['x1']-.2,q,top-.12),.2,.24,tint=.85)
        if bid=='M1':
            for q in(b['x0']-t+b['depth']/2+t+.03,b['x1']+t-b['depth']/2-t-.03):truss(mf,(q,b['n0']+.15),(q,b['n1']-.15),top,0,0,(b['depth']/2-.1)*b['pitch']-.05)
    else:frame(b,mw,mt,mr,mf,mx,rng,an)
    if bid in('M1','W1'):front_covers(b,mt,mr,mf,mx,an,rng)
    hx=[(b['x0']-t,b['n0']-t),(b['x1']+t,b['n0']-t),(b['x1']+t,b['n1']+t),(b['x0']-t,b['n1']+t)];rz=b['ridge_z']-.02
    if b['form']=='hip':h=b['depth']/2+t;r0,r1=(b['x0']-t+h,b['cn'],rz),(b['x1']+t-h,b['cn'],rz);tp=[r0,r1,r1,r0]
    elif b['form']=='gable':tp=[(q[0],b['cn'],rz)for q in hx]
    else:tp=[(b['cx'],q[1],rz)for q in hx]
    hull_proxy(f'HB_{bid}_RoofTiles',[(*q,E_-.05)for q in hx]+tp,an)
    for m,n in((mw,'Walls'),(mt,'Trim'),(mr,'RoofTiles'),(mf,'Timber'),(mx,'Fittings')):
        o=put(m,f'HB_{bid}_{n}',c,an)
        if o:o['building']=bid;o['section']=n;o.parent=e;o.matrix_basis=Matrix()
def repairs(b,mt,rng):
    """Local patches keep each front distinct. The cooper has boards and lime smears, the factor has rose and ochre renders."""
    bid=b['id'];z=b['ffl'];S=b['storey']
    for f,(p0,u,nout,L) in faces(b).items():
        pf=lambda q,zz,d,p0=p0,u=u,nout=nout:p0+q*u-d*nout+A(0,0,zz);al=[o[1]for o in openset(b,f,True)+(openset(b,f,False) if S else [])]
        n={'M1':5,'W1':6}.get(bid,3);k=0;used=[]
        for _ in range(60):
            if k>=n:break
            w,h=rng.uniform(.45,1.25),rng.uniform(.35,.85);q=rng.uniform(.75+w/2,max(.8+w/2,L-.75-w/2));up=S and rng.random()<.5
            c=z+(rng.uniform(4.05,5.35) if up else rng.uniform(.75,2.35))
            if bid in st.EX and f in('+Y','-X') or q+w/2>L-.6 or any(a-.35<q+w/2 and q-w/2<e+.35 and s-.3<c+h/2 and c-h/2<t+r+.35 for a,e,s,t,r in al):continue
            if any(abs(q-a)<(w+e)/2+.12 and abs(c-s)<(h+t)/2+.12 for a,e,s,t in used):continue
            used.append((q,w,c,h));k+=1
            if bid=='W1' and k%3==0:
                for i in range(3):mt.box(*lohi(pf(q-w/2+rng.uniform(-.05,.05),c-h/2+i*h/3+.006,-.026),pf(q+w/2+rng.uniform(-.05,.05),c-h/2+(i+1)*h/3-.006,.004)),'TimberAged',tint=rng.uniform(.65,1),bev=.005)
            else:
                pal={'M1':[(.96,.62,.48),(1,.80,.52),(1,.93,.80)],'W1':[(.90,.88,.82),(.72,.69,.63),(1,.97,.90)]}.get(bid,[(1,.95,.86),(.90,.82,.70),(.95,.76,.62)]);patch(mt,pf,q,c,w,h,'LimeSound' if rng.random()<.75 else 'LimeWorn',np.array(pal[int(rng.integers(0,3))])*rng.uniform(.88,1),rng)
        if bid=='W1' and f=='+Y':
            for q in(.62,2.42):mt.box(*lohi(pf(q-.02,z+.02,-.034),pf(q+.16,z+1.05,.004)),'TimberAged',tint=.7,bev=.006)
def ground_floor(b,mx,rng):
    x0,x1,n0,n1,z=b['x0'],b['x1'],b['n0'],b['n1'],b['ffl'];fz=st.flat(z);sh=b['id'] in SHELL
    gr.bed(mx,rect(x0-(.015 if b['id']=='M1'else -.02),n0-.015,x1-.02,n1-.02),fz,'Earth',-.002 if sh else -.024,1.5,.62);ucx(f'HB_{b["id"]}_Walls',((x0,n0,z-.35),(x1,n1,z)),(b['cx'],b['cn'],z))
    if not sh:gr.pave(mx,rect(x0+.45,n0+.45,x1-.45,n1-.45),fz,'in'+b['id'],'x',(.45,.8),(.5,1.1),tone=.86)
    for o,(a,c,s,h,r) in openset(b,'+Y',True):
        if s<z+.01:gr.pave(mx,rect(x0+a,n0,x0+c,n0+.45),fz,'th'+b['id']+o['kind'],'x',(.44,.45),(.7,1.2),tone=.93)
    for o,(a,c,s,h,r) in openset(b,'-X',True):
        if s<z+.01:gr.pave(mx,rect(x0,n0+a,x0+.45,n0+c),fz,'ths'+b['id'],'x',(.5,.6),(.44,.45),tone=.93)
def upper_floor(b,mf,mx,an):
    z=b['ffl']+b['storey'];x0,x1,n0,n1=b['x0']+.28,b['x1']-.28,b['n0']+.28,b['n1']-.28;own=f'HB_{b["id"]}_Timber';r=seed('uf',b['id'])
    if b['id']!='M1':mf.box((x0,n0,z-.26),(x1,n1,z),'TimberAged',tint=.6);ucx(own,((x0,n0,z-.26),(x1,n1,z)),an);return
    H=st.BAS['building_stairs']['H'];v=H['void'];vx0,vx1=b['cx']+v[0],b['cx']+v[2];vn1,vn0=b['cn']-v[1],b['cn']-v[3]
    for a,c,d,e in((x0,n0,x1,vn0),(x0,vn0,vx0,n1),(vx1,vn0,x1,n1),(vx0,vn1,vx1,n1)):
        ucx(own,((a,c,z-.26),(d,e,z)),an);q=a
        while q<d-.01:
            w=min(r.uniform(.17,.25),d-q);w=d-q if d-q-w<.08 else w;mf.box((q+.002,c,z-.04),(q+w-.002,e,z),'TimberAged',tint=r.uniform(.76,1));q+=w
    n=int((x1-x0)/.45)+1
    for i in range(n+1):
        q=x0+.06+(x1-x0-.12)*i/n;e=vn0-.06 if vx0-.05<q<vx1+.05 else n1+.12;mf.beam((q,n0-.12,z-.15),(q,e,z-.15),.12,.22,tint=.82)
    for a,c in(((vx0-.06,vn0-.06),(vx1+.06,vn0-.06)),((vx0-.06,vn0-.06),(vx0-.06,n1)),((vx1+.06,vn0-.06),(vx1+.06,n1))):mf.beam((*a,z-.15),(*c,z-.15),.12,.22,tint=.78)
    sx=b['cx']+H['startX'];nc=b['cn']-H['axisY'];w=H['width']/2
    for i in range(18):
        q=sx-H['going']*i;zz=b['ffl']+H['rise']*(i+1);e=q-H['going']-.02 if i<17 else vx0-.02;mf.box((e,nc-w,zz-.045),(q+.015,nc+w,zz),'TimberAged',tint=r.uniform(.8,1),bev=.006)
        if i<17:ucx(own,((e,nc-w,zz-.18),(q,nc+w,zz)),an)
    for s in(-1,1):mf.beam((sx+.05,nc+s*(w-.03),b['ffl']+.04),(sx-17*H['going'],nc+s*(w-.03),b['ffl']+3.3-.16),.055,.26,tint=.8)
    for a,c,k in(((vx0,vn0-.08),(vx1+.05,vn0-.08),6),((vx1+.05,vn0-.08),(vx1+.05,vn1),2)):
        a,c=A(*a),A(*c)
        for i in range(k+1):p=a+(c-a)*i/k;mf.beam((*p,z),(*p,z+.98),.06,.06,tint=.9)
        for h in(.5,.97):mf.beam((*a,z+h),(*c,z+h),.055,.07,tint=.95)
        ucx(own,((min(a[0],c[0])-.04,min(a[1],c[1])-.04,z),(max(a[0],c[0])+.04,max(a[1],c[1])+.04,z+1)),an)
def extra(b,mw,mt,mr,mf,mx,an,rng):
    x=st.EX[b['id']];z=b['ffl'];hi,lo=z+x['high'],z+x['low'];own=f'HB_{b["id"]}_Timber'
    if 'oriel' in x['use']:
        wood=b['id']=='M2';mat='TimberAged' if wood else 'LimeSound';tn=(.92,.86,.78)if wood else(1,.93,.82);th=x['wall'];W=x['x1']-x['x0'];D=x['n1']-x['n0'];pf=lambda q,zz,d:A(x['x0']+q,x['n0']+d,zz);ops=[]
        for o in st.OPEN:
            if o['kit']=='R'and o['face']=='+Y'and o['sill']>3:q=b['cx']+o['offset']-x['x0'];ops.append((o,(q-.5,q+.5,z+o['sill'],z+o['head_or_spring'],0)))
        wall(mw,A(x['x0'],x['n0'],0),X,-Y,W,z+2.94,lo-.135,th,[o[1]for o in ops],mat,'LimeSound',z-3,tn);trims(mt,ops,pf,X,-Y,z,'R');leaves(b,'+Y',ops,pf,X,-Y,th,rng,an)
        for q,no in((x['x0'],-X),(x['x1'],X)):
            wall(mw,A(q,x['n0'],0),Y,no,D,z+2.94,lo-.135,th,[],mat,'LimeSound',z-3,tn,None);mw.quad([(q,x['n0'],lo-.135),(q,x['n1'],lo-.135),(q,x['n1'],hi-.15)],mat,no,tint=np.array(tn)*.95)
        k=int(math.ceil((W-.16)/.45))
        for i in range(k+1):q=x['x0']+.08+(W-.16)*i/k;mf.beam((q,x['n0']-.03,z+2.84),(q,x['n1']+2.6,z+2.84),.16,.24,tint=rng.uniform(.75,.95),bev=.01)
        mf.box((x['x0'],x['n0'],z+2.955),(x['x1'],x['n1']+.3,z+3.0),'TimberAged',tint=.7)
        if wood:
            for q in np.arange(.0,W+.01,W/6):mt.box(*lohi(pf(max(0,q-.05),z+2.98,-.028),pf(min(W,q+.05),lo-.14,.02)),'TimberAged',tint=.72)
        else:
            for h in(2.985,3.72,5.32):mt.box(*lohi(pf(0,z+h,-.02),pf(W,z+h+.09,.02)),'TimberAged',tint=.8)
        leanto(mr,mf,x['x0'],x['n0'],x['x1'],x['n1'],hi,lo,'front',rng);ucx(own,((x['x0'],x['n0'],z+2.72),(x['x1'],x['n1'],lo)),an)
    else:
        side='front' if x['sloping_axis']=='+Y' else 'left';leanto(mr,mf,x['x0'],x['n0'],x['x1'],x['n1'],hi,lo,side,rng);P=st.EXPOSTS[b['id']];zz=lo-.31
        for q in P:post(mf,*q,z,zz,.16,.10);ucx(own,((q[0]-.1,q[1]-.1,z),(q[0]+.1,q[1]+.1,zz)),an)
        a,c=P;d=A(*c)-A(*a);L=np.linalg.norm(d);d/=L;mf.beam((*(A(*a)-d*.16),zz+.045),(*(A(*c)+d*.16),zz+.045),.14,.13,tint=.85)
        for q,s in((A(*a),1),(A(*c),-1)):mf.beam((*q,zz-.42),(*(q+d*s*.42),zz),.08,.08,tint=.85)
def front_covers(b,mt,mr,mf,mx,an,rng):
    cn=st.BAS['canopy'];q=cn['porch']if b['id']=='M1'else cn['cooper'];E=q['edge'];x0,x1=min(p[0]for p in E),max(p[0]for p in E);n0,n1=-max(p[1]for p in E),-min(p[1]for p in E);own=f'HB_{b["id"]}_Timber';z=b['ffl']
    leanto(mr,mf,x0,n0,x1,n1,q['back_z'],q['front_z'],'front',rng);P=[(x,-y)for x,y in q['posts']];zt=q['front_z']-.32
    for p in P:post(mf,*p,z,zt,.16,.12,tint=.92);ucx(own,((p[0]-.1,p[1]-.1,z),(p[0]+.1,p[1]+.1,zt)),an)
    mf.beam((P[0][0]-.16,P[0][1],zt+.05),(P[-1][0]+.16,P[0][1],zt+.05),.15,.14,tint=.85,bev=.01)
    for i,p in enumerate(P):
        for s in(1,-1):
            if x0<p[0]+.43*s<x1:mf.beam((p[0],p[1],zt-.50),(p[0]+.47*s,p[1],zt+.0),.10,.10,tint=.85,up=(0,1,0))
        mf.beam((p[0],p[1],zt+.05),(p[0],n1+.05,zt+.10+(q['back_z']-q['front_z'])*.8),.11,.13,tint=.8)
    mf.box((x0,n1-.10,q['back_z']-.33),(x1,n1+.02,q['back_z']-.21),'TimberAged',tint=.8)
    if b['id']!='M1':return
    # Linen shade: only upward flutter, so the scheduled minimum remains the low point.
    E=cn['edge'];x0,x1=min(p[0]for p in E),max(p[0]for p in E);n0,n1=-max(p[1]for p in E),-min(p[1]for p in E);I,J=41,27;P=[];tt=[]
    for j in range(J):
        v=j/(J-1);row=[]
        for i in range(I):
            u=i/(I-1);z_=cn['high_z']+(cn['low_z']-cn['high_z'])*v-cn['sag']*4*u*(1-u)*v**1.2-.10*math.sin(pi*v)*math.sin(pi*u)*(1-.35*v)+.014*(1+math.sin(u*31+v*4))*v*(1-abs(2*u-1)**4)+.010*(1+math.sin(v*17+u*5))*math.sin(pi*v)
            nn=n1+(n0-n1)*v+.05*math.sin(pi*u)*v;row.append((x0+(x1-x0)*u,nn,z_))
            pt=(.42<u<.58 and .30<v<.62)or(.72<u<.84 and .66<v<.86)or(.08<u<.2 and .15<v<.4);c=np.array([.86,.50,.135])*(.86 if int(u*8)%2 else 1.)*(.90+.10*math.sin(u*31+v*4))*(.80+.20*wob(np.array([u*7]),np.array([v*6]),np.array([0.]))[0])*(1-.22*max(0,v-.8)/.2);tt.append(c*np.array([1.02,1.22,2.1]) if pt else c)
        P.append(row)
    cl=MB('shade');cl.grid(P,'Weave',tint=np.clip(tt,0,1),up=True);ln=P[-1]
    cl.tube([(x,n,z-.004)for x,n,z in ln],.013,'Rope',5,.9)
    for i in(0,I-1):cl.tube([(P[j][i][0],P[j][i][1],P[j][i][2]-.003)for j in range(J)],.012,'Rope',5,.9)
    for i in range(0,I,5):x,n,z_=P[0][i];cl.tube([(x,n-.02,z_),(x,n+.02,z_+.03)],.012,'Rope',5)
    for px,py in cn['posts']:
        post(mf,px,-py,z,cn['low_z']+.10,.14,.10,round_=True);s=1 if px<-55 else -1
        for k in range(4):cl.tube([(px+.080*math.cos(t),-py+.080*math.sin(t),cn['low_z']-.14+.026*k+.02*t/6.28)for t in np.linspace(0,2*pi,13)],.012,'Rope',5,.9,False)
        cl.tube([(px,-py,cn['low_z']-.03),(px-s*.20,-py-.20,cn['low_z']-.002)],.012,'Rope',5);cl.tube([(px,-py,cn['low_z']+.06),(px,n1,cn['high_z']+.03)],.012,'Rope',5)
        ucx(own,((px-.08,-py-.08,z),(px+.08,-py+.08,cn['low_z'])),an)
    mt.box((x0+.05,n1-.09,cn['high_z']-.05),(x1-.05,n1+.02,cn['high_z']+.07),'TimberAged',tint=.8);o=put(cl,'HB_M1_LinenShade',BC['M1'],an);o['building']='M1';o['section']='Cloth'
def frame(b,mw,mt,mr,mf,mx,rng,an):
    bid=b['id'];z=b['ffl'];P=[(x,-y)for x,y in st.BAS['frame_post_centres'][bid]];x0,x1,n0,n1=b['x0'],b['x1'],b['n0'],b['n1'];own=f'HB_{bid}_Timber'
    wt=z+b['eaves']+b['overhang']*b['pitch']-.30;roof(mr,mf,b,rng,True);N_=sorted({p[1]for p in P});Xl,Xr=min(p[0]for p in P),max(p[0]for p in P)
    for p in P:
        post(mf,*p,z,wt-.28,.24,.0,tint=rng.uniform(.82,.98));mx.box((p[0]-.21,p[1]-.21,z-.10),(p[0]+.21,p[1]+.21,z+.20),'Limestone',bev=.025,tint=rng.uniform(.8,1));ucx(own,((p[0]-.21,p[1]-.21,z-.3),(p[0]+.21,p[1]+.21,wt)),an)
        s=1 if p[0]<b['cx']else -1;mf.beam((p[0],p[1],wt-1.03),(p[0]+s*1.02,p[1],wt-.17),.16,.16,tint=.85,up=(0,1,0),bev=.01)
        for g in(1,-1):
            if N_[0]-.01<=p[1]+g*.8<=N_[-1]+.01:mf.beam((p[0],p[1],wt-.98),(p[0],p[1]+g*.82,wt-.16),.13,.14,tint=.85,up=(1,0,0))
    for x in(Xl,Xr):mf.beam((x,n0-.1,wt-.14),(x,n1+.1,wt-.14),.24,.28,tint=.85,bev=.012)
    rise=(b['width']/2-.12)*b['pitch']-.04
    for n in N_:truss(mf,(x0,n),(x1,n),wt,0,0,rise)
    mf.beam((b['cx'],n0-.2,wt+rise-.12),(b['cx'],n1+.2,wt+rise-.12),.14,.18,tint=.8)
    for s in(-1,1):mf.beam((b['cx']+s*b['width']/4,n0-.2,wt+rise/2+.02),(b['cx']+s*b['width']/4,n1+.2,wt+rise/2+.02),.12,.14,tint=.8)
    q=x0+.02 # rear board screen
    while q<x1-.05:
        w=min(rng.uniform(.17,.31),x1-q);hq=wt+min(q-x0+w/2,x1-q-w/2)*b['pitch'];mw.box((q+.005,n1-.16,z+.03),(q+w-.005,n1-.125,hq),'TimberAged',tint=rng.uniform(.66,.98));q+=w
    for h in(.55,2.1):mw.beam((x0,n1-.195,z+h),(x1,n1-.195,z+h),.07,.12,tint=.8)
    ucx(f'HB_{bid}_Walls',((x0,n1-.17,z),(x1,n1-.05,wt)),an);ucx(f'HB_{bid}_Walls',((x0,n0,z-.35),(x1,n1,z)),an);q=x0+.2
    while q<x1-.2: # high gable boards above the open front
        hq=wt+min(q-x0+.13,x1-q-.13)*b['pitch']-.0
        if hq>wt+.08:mw.box((q,n0-.19,wt+.02),(q+.25,n0-.16,hq),'TimberAged',tint=rng.uniform(.6,.95))
        q+=.26
    if bid=='B1':gr.bed(mx,rect(x0,n0,x1,n1),st.flat(z),'Earth',0,1.,.88)
    else:gr.bed(mx,rect(x0,n0,x1,n1),st.flat(z),'Earth',-.024,1.,.7);gr.pave(mx,rect(x0,n0,x1,n1),st.flat(z),'s2f','n',(.45,.75),(.5,1.),tone=.92)
for b in st.B.values():FRAME=b['id'];bldg(b)
FRAME=None
print('buildings',round(time.time()-t0,1))

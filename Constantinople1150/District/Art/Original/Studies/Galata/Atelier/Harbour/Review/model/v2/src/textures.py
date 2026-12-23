"""Deterministic, tileable texture maps drawn from numeric noise. NumPy + zlib only. OpenGL normals."""
import numpy as np, zlib, struct, os
def png(path,a):
    a=np.clip(np.round(a),0,255).astype(np.uint8)
    if a.ndim==2:a=a[:,:,None]
    h,w,c=a.shape
    raw=np.zeros((h,1+w*c),np.uint8);raw[:,1:]=a.reshape(h,-1)
    raw[1:,1:]=a[1:].reshape(h-1,-1)-a[:-1].reshape(h-1,-1);raw[1:,0]=2
    ch=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
    open(path,'wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w,h,8,{1:0,3:2}[c],0,0,0))+ch(b'IDAT',zlib.compress(raw.tobytes(),7))+ch(b'IEND',b''))
def fbm(n,seed,beta=1.6,lo=1,hi=None,sx=1,sy=1):
    r=np.random.default_rng(seed);f=np.fft.rfft2(r.standard_normal((n,n)))
    ky=np.fft.fftfreq(n)[:,None]*n*sy;kx=np.fft.rfftfreq(n)[None]*n*sx
    k=np.hypot(kx,ky);k[0,0]=1
    g=k**-beta*(k>=lo)
    if hi:g=g*np.exp(-(k/hi)**2)
    g[0,0]=0;a=np.fft.irfft2(f*g,s=(n,n));return a/a.std()
def ss(a,b,x):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def cells(n,gx,gy,seed,jit=.33,p=4,warp=.0,brick=True):
    """Periodic Voronoi. Returns edge gap in cell units, stone id, distance to site."""
    r=np.random.default_rng(seed);J=r.uniform(-jit,jit,(gy,gx,2))
    y,x=np.mgrid[0:n,0:n].astype(np.float32)/n
    if warp:x=x+warp*fbm(n,seed+5,2.2,2,40)/gx;y=y+warp*fbm(n,seed+6,2.2,2,40)/gy
    X=x*gx;Y=y*gy;iy=np.floor(Y).astype(int)
    F1=np.full((n,n),9.,np.float32);F2=F1.copy();I=np.zeros((n,n),int)
    for dy in(-1,0,1):
        ry=iy+dy;off=(ry%2)*.5 if brick else 0*ry
        ix=np.floor(X-off).astype(int)
        for dx in(-1,0,1):
            cx=ix+dx;a=cx%gx;b=ry%gy
            d=(np.abs(X-off-cx-.5-J[b,a,0])**p+np.abs(Y-ry-.5-J[b,a,1]*.7)**p)**(1/p)
            m=d<F1;F2=np.where(m,F1,np.minimum(F2,d));I=np.where(m,b*gx+a,I);F1=np.where(m,d,F1)
    return F2-F1,I,F1
def mix(a,b,t):return a+(b-a)*t[...,None]
def C(*c):return np.array(c,float)
def save(out,name,alb,h,rough,strength,size_m):
    n=len(h);px=size_m/n
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))/(2*px)*strength;dy=(np.roll(h,-1,0)-np.roll(h,1,0))/(2*px)*strength
    N=np.stack([-dx,dy,np.ones_like(h)],2);N/=np.linalg.norm(N,axis=2,keepdims=True)
    png(os.path.join(out,f'T_{name}_BC.png'),alb);png(os.path.join(out,f'T_{name}_N.png'),(N*.5+.5)*255);png(os.path.join(out,f'T_{name}_R.png'),np.clip(rough,0.02,1)*255)
    lin=(np.clip(alb,0,255)/255);lin=np.where(lin<.04045,lin/12.92,((lin+.055)/1.055)**2.4)
    return [round(float(v),4) for v in lin.mean((0,1))]+[round(float(rough.mean()),3)]
def rubble_maps(n,seed,gx=12,gy=21):
    g,i,_=cells(n,gx,gy,seed,.30,5,.10);r=np.random.default_rng(seed+1);k=gx*gy
    dome=ss(.03,.30,g);grain=fbm(n,seed+2,1.1,6);big=fbm(n,seed+3,1.8,2,60)
    pal=np.array([[214,188,145],[202,176,138],[222,203,168],[188,163,128],[208,180,132],[196,180,156],[206,172,134]]);base=pal[r.integers(0,len(pal),k)]*r.uniform(.86,1.08,(k,1))
    alb=base[i]*(1+.055*grain+.04*big)[...,None]
    mortar=C(219,205,176)*(1+.045*fbm(n,seed+4,1,20))[...,None]
    m=ss(.035,.10,g);alb=mix(mortar*.88,alb,m)
    alb*=(.80+.20*ss(.0,.14,np.abs(g-.05)))[...,None]
    h=.016*dome*r.uniform(.6,1.15,k)[i]+.0016*grain+.0022*big*m
    return alb,h,.86+.03*grain
def make(out):
    os.makedirs(out,exist_ok=True);S={}
    def put(name,alb,h,ro,size,st=1.):S[name]=dict(size=size,mean=save(out,name,alb,h,ro,st,size))
    n=2048
    ra,rh,rr=rubble_maps(n,11);put('Rubble',ra,rh,rr,4.2)
    # Lime over the same bonded rubble. The loss patches carry through to the relief.
    fine=fbm(n,31,1.2,8);wide=fbm(n,32,2.0,1,24);strk=fbm(n,33,1.35,3,None,1,7);pat=fbm(n,34,1.7,3,120);edge=fbm(n,35,1.2,14,200)
    for nm,th,s in(('LimeSound',-1.42,0),('LimeWorn',-.66,700)):
        q=np.roll(pat,s,1)+.16*edge
        m=ss(th,th+.10,q);thin=ss(th+.05,th+.75,q)
        pl=C(239,226,196)*(1+.022*fine+.03*wide+.026*strk)[...,None]
        pl=mix(pl,C(226,184,148),.30*ss(.7,1.9,np.roll(wide,500,0)));pl=mix(pl,C(196,178,146),.38*(1-thin))
        cr=np.abs(np.roll(edge,300,0)+.6*np.roll(pat,900,0));pl*=(1-.13*(1-ss(0,.035,cr)))[...,None]
        a=mix(ra*.97,pl,m);a*=(1-.27*np.exp(-((q-th)/.05)**2))[...,None]
        put(nm,a,rh*(1-m)*1.+m*(.021+.0016*fine+.002*wide),.88-.03*m+.015*fine,4.2)
    n=1024
    # Limestone face for real blocks, pavers and treads.
    f=fbm(n,41,1.05,5);w=fbm(n,42,1.9,1,20);v=fbm(n,43,1.3,8,260);pit=ss(1.55,2.4,v)
    a=C(226,202,162)*(1+.04*f+.05*w)[...,None];a=mix(a,C(190,172,142),.55*ss(.6,2.,fbm(n,44,1.7,2,50)));a*=(1-.34*pit)[...,None]
    put('Limestone',a,.0010*f+.0012*w-.0042*pit,.80+.03*f-.05*ss(0,2,w),1.4)
    # Clay: tiles, brick wedges, jars.
    f=fbm(n,51,1.0,6);w=fbm(n,52,1.8,1,24);sp=ss(1.7,2.5,fbm(n,53,1.0,30))
    for nm,c0 in(('Clay',C(188,128,96)),('ClayPale',C(216,188,150))):
        a=c0*(1+.05*f+.075*w)[...,None];a=mix(a,C(226,198,160),.40*ss(.6,2.1,fbm(n,54,1.6,3)));a=mix(a,C(112,88,70),.55*sp)
        put(nm,a,.0009*f+.0010*w-.0012*sp,.82+.03*f,1.)
    # Brick course: each 1 m repeat has 3 brick lengths x 13 courses.
    y,x=np.mgrid[0:n,0:n]/n;row=np.floor(y*13).astype(int);X=(x*3+.5*(row%2));col=np.floor(X).astype(int)%3
    gx=np.minimum(X%1,1-X%1)/3+.0015*fbm(n,61,1.2,6);gy=np.minimum((y*13)%1,1-(y*13)%1)/13+.0015*fbm(n,62,1.2,6)
    m=ss(.003,.0085,np.minimum(gx,gy));r=np.random.default_rng(63).uniform(.78,1.08,(13,3))[row,col]
    a=mix(C(222,208,180),(C(196,98,66)*(r*(1+.06*f))[...,None]),m);put('Brick',a,.007*m+.0007*f,.86+.02*f,1.)
    # Timber grain runs along U.
    lo=fbm(n,71,1.5,2,None,9,1);hi=fbm(n,72,1.0,12,None,14,1);ring=np.sin(2*np.pi*(y*9+.22*fbm(n,73,2.2,1,12,3,1)))
    crack=ss(1.7,2.3,fbm(n,74,1.15,8,None,16,1))
    for nm,c1,c2 in(('TimberAged',C(146,117,88),C(94,73,55)),('TimberFresh',C(214,172,116),C(170,124,78))):
        t=np.clip(.45+.17*ring+.16*lo+.09*hi,0,1);a=mix(c1,c2,t);a*=(1-.45*crack)[...,None]*(1+.03*hi)[...,None]
        put(nm,a,-.0011*t-.0032*crack+.0004*hi,.80+.05*t,1.2)
    # Packed earth with set pebbles.
    n=1024;f=fbm(n,81,1.2,4);w=fbm(n,82,1.9,1,14);g,i,_=cells(n,34,34,83,.42,2.2,.1,False);r=np.random.default_rng(84)
    on=r.random(34*34)<.36;s=r.uniform(.12,.42,34*34);m=ss(0,.09,g-s[i])*on[i]
    a=C(188,158,116)*(1+.045*f+.05*w)[...,None];pc=np.array([[204,190,164],[166,148,122],[194,170,134]])[r.integers(0,3,34*34)];a=mix(a,pc[i]*(1+.03*f)[...,None],m*.85)
    put('Earth',a,.0022*f+.004*w+.007*m,.93-.05*m,2.4)
    # Turf for the joining ground.
    f=fbm(n,101,.8,16);w=fbm(n,102,1.7,1,30);a=mix(C(126,130,74)*(1+.09*f)[...,None],C(158,150,94),.45*ss(-.4,2.2,fbm(n,103,1.1,3)));put('Turf',a,.007*f,.96+0*f,3.)
    # Woven fabrics: plain white warp and weft, tint supplied by the corner colour.
    tx=np.sin(2*np.pi*x*140);ty=np.sin(2*np.pi*y*140);wv=np.where((np.floor(x*140)+np.floor(y*140))%2>0,np.abs(tx),np.abs(ty));sl=fbm(n,111,1.2,3,None,1,12)+fbm(n,112,1.2,3,None,12,1)
    a=C(238,234,224)*(.90+.09*wv+.022*sl)[...,None];put('Weave',a,.0004*wv+.0002*sl,.86+0*wv,.5)
    # Rope lay and basketry.
    st=((x*8+y*8)%1);d=np.sin(np.pi*st);a=C(196,164,112)*(.62+.38*d+.03*fbm(n,121,1,8))[...,None];put('Rope',a,.005*d,.93+0*d,.4)
    u=x*16;vv=y*22;o=(np.floor(u)%2);strand=np.abs(np.sin(np.pi*(vv+.5*o)));bow=np.abs(np.sin(np.pi*u));d=strand*(.45+.55*bow);idr=np.random.default_rng(131).uniform(.8,1.1,(23,16))[np.floor(vv+.5*o).astype(int),np.floor(u).astype(int)]
    a=C(200,160,104)*((.42+.58*d)*idr)[...,None];put('Wicker',a,.005*d,.85+0*d,.6)
    f=fbm(n,141,1.2,5);a=C(82,74,68)*(1+.10*f)[...,None];a=mix(a,C(134,82,54),.6*ss(.4,1.8,fbm(n,142,1.4,3)));put('Iron',a,.0012*f,.66+.08*f,.6)
    f=fbm(n,151,1.6,2);a=C(196,160,120)*(1+.07*f)[...,None];a=mix(a,C(148,108,78),.5*ss(.4,1.8,fbm(n,152,1.9,2)));put('Hide',a,.002*f,.78+.03*f,1.2)
    a=C(116,142,62)*(1+.13*fbm(n,161,1.4,4))[...,None];put('Leaf',a,.001*fbm(n,162,1.2,6),.62+0*f,.4)
    return S

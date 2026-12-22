"""Deterministic tileable textures for Spring Lane. Run: blender -b --python Source/textures.py
Writes Textures/T_<Name>_{BC,N,R}.png. BC is sRGB, N is OpenGL (+Y) tangent normal, R is linear roughness."""
import os, zlib, struct, sys
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(os.path.dirname(HERE),'Textures')

def png(path,a):
    a=np.ascontiguousarray(a)
    if a.ndim==2: a=a[...,None]
    h,w,c=a.shape; raw=np.zeros((h,1+w*c),np.uint8); raw[:,1:]=a.reshape(h,-1)
    # Sub filter keeps files compact
    b=a.reshape(h,-1).astype(np.int16); f=b.copy(); f[:,c:]-=b[:,:-c]; raw[:,0]=1; raw[:,1:]=(f&255).astype(np.uint8)
    ch=lambda t,d: struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
    ct={1:0,3:2,4:6}[c]
    with open(path,'wb') as fh:
        fh.write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w,h,8,ct,0,0,0))+ch(b'IDAT',zlib.compress(raw.tobytes(),6))+ch(b'IEND',b''))

def noise(n,beta,seed,lo=1,hi=None,stretch=(1,1)):
    """Periodic filtered noise, unit variance. stretch<1 elongates features along that axis (u,v)."""
    r=np.random.default_rng(seed); f=np.fft.rfft2(r.standard_normal((n,n)).astype(np.float32))
    ky=np.fft.fftfreq(n)[:,None]*n/stretch[1]; kx=np.fft.rfftfreq(n)[None]*n/stretch[0]
    k=np.sqrt(kx*kx+ky*ky); k[0,0]=1; g=k**(-beta/2.); g[k<lo]=0
    if hi: g*=np.exp(-(k/hi)**2)
    g[0,0]=0; x=np.fft.irfft2(f*g,s=(n,n)); return (x/x.std()).astype(np.float32)
def ss(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def mix(a,b,t): return a+(b-a)*t[...,None]
def C(*c): return np.array(c,np.float32)
def normal(h,metres,wrap=True):
    n=h.shape[0]; px=metres/n
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))/(2*px); dy=(np.roll(h,-1,0)-np.roll(h,1,0))/(2*px)
    v=np.stack([-dx,dy,np.ones_like(h)],-1); v/=np.linalg.norm(v,axis=-1,keepdims=True)
    return v
def u8(x): return np.clip(x*255+.5,0,255).astype(np.uint8)
def save(name,bc,h=None,rough=None,metres=1.):
    png(f'{OUT}/T_{name}_BC.png',u8(bc))
    if h is not None: png(f'{OUT}/T_{name}_N.png',u8(normal(h,metres)*.5+.5))
    if rough is not None: png(f'{OUT}/T_{name}_R.png',u8(rough))
    print('texture',name,bc.shape[0],flush=True)

def limestone(n=1024):
    a=noise(n,2.2,1); b=noise(n,1.2,2,6); c=noise(n,.6,3,60); pits=ss(1.7,2.5,noise(n,1.,4,40,220))
    bc=mix(np.ones((n,n,3),np.float32)*C(.80,.735,.60),C(.69,.60,.455),ss(-.6,1.7,a)); bc=mix(bc,C(.85,.80,.69),ss(.3,1.8,b)*.6)
    lich=ss(1.3,2.0,noise(n,1.9,5,3)); bc=mix(bc,C(.60,.58,.48),lich*.55); bc*=(1+.035*c-.28*pits)[...,None]
    h=.0016*b+.0005*c+.0012*a-.004*pits; save('Limestone',bc,h,np.clip(.84+.03*c-.05*lich,0,1),1.5)
def lime(n=1024):
    a=noise(n,2.4,11); b=noise(n,1.6,12,5); c=noise(n,.7,13,50)
    bc=mix(np.ones((n,n,3),np.float32)*C(.895,.825,.665),C(.80,.69,.49),ss(.2,1.9,a)*.75); bc=mix(bc,C(.93,.89,.78),ss(.4,1.6,b)*.55)
    cr=np.abs(noise(n,2.3,14,3)); crack=(1-ss(.0,.022,cr))*ss(.2,1.2,noise(n,2.4,15)); bc*=(1+.02*c-.26*crack)[...,None]
    h=.0022*a+.0010*b+.00035*c-.0018*crack; save('Limewash',bc,h,np.clip(.88+.03*c,0,1),2.)
def clay(n=1024):
    a=noise(n,2.,21); b=noise(n,1.,22,8); c=noise(n,.5,23,70); l=ss(1.25,1.9,noise(n,1.8,24,5))
    bc=mix(np.ones((n,n,3),np.float32)*C(.775,.475,.335),C(.635,.36,.255),ss(-.4,1.8,a)); bc=mix(bc,C(.86,.64,.48),ss(.6,2.,b)*.55); bc=mix(bc,C(.55,.50,.36),l*.6)
    bc*=(1+.04*c)[...,None]; save('Clay',bc,.0007*b+.0003*c+.0006*l,np.clip(.82+.04*c+.06*l,0,1),1.)
def timber(n=1024):
    w=noise(n,2.4,31,1,None,(.25,1)); v=(np.arange(n)/n)[:,None]
    rings=np.sin(2*np.pi*(v*9+.55*w)); g=noise(n,1.0,32,6,None,(.045,1)); g=np.clip(g,-3,3); f=noise(n,.6,33,40,None,(.03,1))
    chk=ss(1.9,2.7,noise(n,1.2,34,8,None,(.03,1)))
    bc=mix(np.ones((n,n,3),np.float32)*C(.53,.405,.285),C(.36,.255,.17),ss(-.7,1.,rings*.6+g*.4)); bc=mix(bc,C(.63,.535,.42),ss(.3,2.1,noise(n,1.6,35,2,None,(.2,1)))*.6)
    bc*=(1+.06*f-.55*chk)[...,None]; save('Timber',bc,.0009*g+.0004*rings+.0004*f-.003*chk,np.clip(.76+.04*f+.1*chk,0,1),1.)
def planebark(n=1024):
    a=noise(n,3.3,41,2,40); b=noise(n,3.2,42,3,40); c=noise(n,.8,43,40); j=.10*noise(n,1.8,44,12,90)
    bc=np.ones((n,n,3),np.float32)*C(.615,.545,.41); s1=ss(.15,.22,a+j); s2=ss(.75,.82,b+j); s3=ss(.95,1.02,-a+j)
    bc=mix(bc,C(.535,.465,.345),s1); bc=mix(bc,C(.76,.70,.555),s2); bc=mix(bc,C(.55,.525,.375),s3*.8)
    fis=ss(1.3,2.2,noise(n,1.5,45,5,None,(1,.3))); bc*=(1+.05*c-.35*fis)[...,None]
    save('PlaneBark',bc,.006*s1-.004*s2+.003*s3+.0006*c-.006*fis,np.clip(.82+.04*c,0,1),1.6)
def roughbark(n=1024):
    a=np.abs(noise(n,1.9,51,4,None,(1,.22))); c=noise(n,.8,52,40); m=ss(.7,1.7,noise(n,2.2,53,2)); fis=1-ss(0,.45,a)
    bc=mix(np.ones((n,n,3),np.float32)*C(.50,.44,.355),C(.27,.215,.16),fis); bc=mix(bc,C(.43,.44,.25),m*.5); bc*=(1+.07*c)[...,None]
    save('GreyBark',bc,-.007*fis+.0007*c,np.clip(.88+.04*c,0,1),1.)
def earth_arrays(n):
    a=noise(n,2.2,61); b=noise(n,1.3,62,8); c=noise(n,.5,63,60); peb=ss(1.75,2.05,noise(n,.8,64,30,110)); st=ss(2.1,2.6,noise(n,.8,65,12,None,(.12,1)))
    bc=mix(np.ones((n,n,3),np.float32)*C(.70,.575,.405),C(.565,.44,.295),ss(-.5,1.7,a)); bc=mix(bc,C(.77,.67,.51),ss(.4,1.9,b)*.5); bc=mix(bc,C(.74,.70,.61),peb*.8); bc=mix(bc,C(.79,.68,.43),st*.5)
    bc*=(1+.05*c)[...,None]; return bc,.004*a+.0018*b+.0006*c+.005*peb
def earth(n=1024):
    bc,h=earth_arrays(n); save('Earth',bc,h,np.full((n,n),.93),2.)
def turf_arrays(n):
    a=noise(n,2.,71); b=noise(n,.7,72,30,None,(1,.3)); b2=noise(n,.7,73,30,None,(.3,1)); d=ss(.5,1.8,noise(n,1.8,74,3))
    bc=mix(np.ones((n,n,3),np.float32)*C(.40,.405,.235),C(.535,.50,.30),ss(-.6,1.6,a)); bc=mix(bc,C(.64,.55,.345),d*.65); bc*=(1+.12*np.maximum(b,b2))[...,None]
    return bc,.003*np.maximum(b,b2)+.004*a
def turf(n=1024):
    bc,h=turf_arrays(n); save('Turf',bc,h,np.full((n,n),.95),2.)
def straw(n=1024):
    r=np.random.default_rng(80); h=np.zeros((n,n),np.float32); t=np.zeros((n,n),np.float32)
    for i in range(5200):
        x0,y0=r.random(2)*n; an=r.random()*np.pi; L=r.uniform(90,230); w=r.uniform(2.2,4.2); k=np.arange(int(L)); z=i/5200+.1*r.random(); tone=r.random()
        bend=r.normal(0,.0009)
        for o in np.arange(-w,w+.5,.7):
            px=(x0+np.cos(an+bend*k)*k-np.sin(an)*o).astype(int)%n; py=(y0+np.sin(an+bend*k)*k+np.cos(an)*o).astype(int)%n
            h[py,px]=z+.12*(1-(o/w)**2); t[py,px]=tone*.75+.25*(1-(o/w)**2)
    bc=mix(np.ones((n,n,3),np.float32)*C(.60,.46,.25),C(.90,.78,.50),t); bc*=(.72+.32*ss(.35,1.05,h)+.03*noise(n,2.,90))[...,None]; h=h*1.6
    save('Straw',bc,.0035*h,np.full((n,n),.85),1.)
def cloth(n=512):
    x=np.arange(n)/n*2*np.pi*64; w=np.sin(x)[None]*np.cos(x)[:,None]; a=noise(n,2.,91); s=noise(n,.6,92,20,None,(.05,1))
    bc=np.ones((n,n,3),np.float32)*C(.86,.82,.74); bc*=(1+.05*w+.05*a+.03*s)[...,None]; save('Cloth',bc,.0002*w+.00015*s,np.full((n,n),.92),.5)
def iron(n=512):
    a=noise(n,1.8,95); c=noise(n,.8,96,20); r=ss(.4,1.6,a); bc=mix(np.ones((n,n,3),np.float32)*C(.235,.225,.215),C(.40,.25,.16),r*.7); bc*=(1+.08*c)[...,None]
    save('Iron',bc,.0004*a+.0003*c,np.clip(.55+.25*r+.04*c,0,1),.5)
def leaves(n=1024):
    """2x2 atlas, neutral green multiplied by vertex tint. LL palmate, LR pinnate, UL blade, UR petal."""
    m=n//2; y,x=np.mgrid[0:m,0:m]/m; y=1-y; out=np.zeros((n,n,3),np.float32); H=np.zeros((n,n),np.float32); g=noise(m,1.6,97,3); f=noise(m,.6,98,40)
    base=np.ones((m,m,3),np.float32)*C(.70,.74,.50); base*=(1+.07*g+.035*f)[...,None]
    def seg(p,q,w):
        p=np.array(p);d=np.array(q)-p;t=np.clip(((x-p[0])*d[0]+(y-p[1])*d[1])/(d@d),0,1); return 1-ss(w*.35,w,np.hypot(x-p[0]-t*d[0],y-p[1]-t*d[1])*(1+t))
    V=np.zeros((m,m)); ends=[(.5,.98),(.08,.68),(.92,.68),(.12,.2),(.88,.2)]
    for e in ends:
        V=np.maximum(V,seg((.5,.12),e,.018))
        for t in (.35,.5,.65,.8):
            p=np.array((.5,.12))+t*(np.array(e)-(.5,.12)); d=np.array(e)-(.5,.12); d=d/np.linalg.norm(d)
            for s in (-1,1):
                q=p+(1-t*.6)*.2*np.array((d[0]*.6-s*d[1]*.8,d[1]*.6+s*d[0]*.8)); V=np.maximum(V,.6*seg(p,q,.009))
    P=seg((.5,0),(.5,1),.02)
    for i in range(9):
        t=.08+i*.1
        for s in (-1,1): P=np.maximum(P,.7*seg((.5,t),(.5+s*.46,t+.18),.011))
    B=.5+.5*np.sin(x*2*np.pi*14); B=B*.35; petal=np.ones((m,m,3),np.float32)*C(.93,.92,.90)*(1-.12*np.abs(x-.5)[...,None])
    for (r,c_,v,b) in ((m,0,V,base),(m,m,P,base),(0,0,B,base),(0,m,B*.3,petal)):
        out[r:r+m,c_:c_+m]=mix(b,np.minimum(b*1.35,1) if v is not B else b*1.15,v*.75); H[r:r+m,c_:c_+m]=-.0008*v
    save('Leaves',out,H,np.full((n,n),.62),.4)
def flagstone(n=1024):
    a=noise(n,2.1,101); b=noise(n,1.2,102,6); c=noise(n,.5,103,60)
    bc=mix(np.ones((n,n,3),np.float32)*C(.70,.65,.54),C(.57,.515,.41),ss(-.5,1.7,a)); bc=mix(bc,C(.77,.735,.645),ss(.4,1.8,b)*.5); bc*=(1+.035*c)[...,None]
    save('Flagstone',bc,.0014*b+.0003*c+.0015*a,np.clip(.72+.08*a*.5+.03*c,0,1),1.5)
def run():
    os.makedirs(OUT,exist_ok=True)
    for f in (limestone,lime,clay,timber,planebark,roughbark,earth,turf,straw,cloth,iron,leaves,flagstone): f()
if __name__=='__main__': run()

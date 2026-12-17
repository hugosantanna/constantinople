"""Annular shallow-water ripple solver. Metres, seconds, X east and Y south."""
import numpy as np,cv2
from pathlib import Path
from scipy.ndimage import gaussian_filter
from PIL import Image
src=Path(__file__).resolve().parent
rng=np.random.default_rng(419)
N=512;L=8.4;dx=L/N;dt=1/144;c=1.39;lam=(dt*c/dx)**2
assert lam<.5
Y,X=np.mgrid[:N,:N].astype('f')
r=np.hypot(X-255.5,Y-255.5)*dx
wet=(r>.53)&(r<4.13)
mask=wet.astype('f')
kernel=np.array([[0,1,0],[1,0,1],[0,1,0]],'f')
count=cv2.filter2D(mask,-1,kernel)
h=np.zeros_like(r);v=h.copy()
def lap(h):
    return (cv2.filter2D(h,-1,kernel)-count*h)*mask
taps=[]
for j in range(12):
    a=np.deg2rad(33.5-30*j)
    taps.append((255.5+2.868*np.cos(a)/dx,255.5+2.868*np.sin(a)/dx))
# Compact centre depression, surrounding rebound. A no-flux rim and pedestal reflect the wakes.
forcing=[]
for n in range(576):
    packets=[]
    for j,(x,y) in enumerate(taps):
        q=2*np.pi*n/576
        packets.append((x+1.72*np.cos(15*q+j*2.7)+.75*np.sin(33*q+j),y+2.1*np.sin(18*q+3.8*j),-.007*(.93+.39*np.sin(20*q+j*3.1)+rng.uniform(-.42,.42)),3.55))
        if rng.random()<.55:
            a=rng.random()*6.283;r0=rng.uniform(4,29)
            packets.append((x+np.cos(a)*r0,y+np.sin(a)*r0,-rng.uniform(.001,.008),rng.uniform(1.05,2.35)))
    forcing.append(packets)
patch=np.arange(-13,14,dtype='f')
px,py=patch[None,:],patch[:,None]
# Cache impulse kernels. Each packet is applied once per cycle so the last sample can wrap to the first.
def impulse(params):
    x,y,p,s=params
    i,j=round(x),round(y)
    d=((px+i-x)**2+(py+j-y)**2)/s**2
    return j,i,((1-d*.5)*np.exp(-.5*d)*p).astype('f')
with_cache=[[impulse(p) for p in step] for step in forcing]
for cycle in range(3):
    out=[]
    for n,packets in enumerate(with_cache):
        v+=lam*lap(h)+.012*lap(v)
        v*=.994
        for y,x,a in packets:v[y-13:y+14,x-13:x+14]+=a
        h+=v
        if n%9==0:out.append(h.copy())
    print('Cycle',cycle,'Std, max, wrap',h.std(),abs(h).max(),np.std(out[0]-out[-1]),flush=True)
m=np.stack(out)
m-=np.mean(m,axis=0,keepdims=True)*.67
m*=.0044/m.std()
m=.043*np.tanh(m/.043)
print('Slope',np.std(np.diff(m,axis=2))/dx, 'Range',m.min(),m.max(),flush=True)
np.save(src/'Waves.npy',m.astype('f'))
# Forward map sunlight from the air/water interface onto the stone bed via Snell's law.
atlas=np.empty((8*N,8*N,4),np.uint8)
for j,a in enumerate(m):
    sy,sx=np.gradient(a,dx)
    sx,sy=[cv2.GaussianBlur(g,(5,5),.74) for g in (sx,sy)]
    c0=np.zeros_like(a)
    for fx,fy in [(.48,-.1),(.51,-.07),(.49,-.08)]:
        inv=1/np.sqrt(1+sx*sx+sy*sy)
        iz=-(1-fx*fx-fy*fy)**.5
        ct=(fx*sx+fy*sy-iz)*inv
        k=(ct/1.333-np.sqrt(1-(1-ct*ct)/(1.333**2)))*inv
        depth=(.252+a)/np.maximum(.26,-iz/1.333-k)
        xx=X+(fx/1.333-k*sx)*depth/dx
        yy=Y+(fy/1.333-k*sy)*depth/dx
        ix=np.floor(xx).astype('i');iy=np.floor(yy).astype('i')
        dx1=xx-ix;dy1=yy-iy
        for i,w in [(0,1-dx1),(1,dx1)]:
            for b,z in [(0,1-dy1),(1,dy1)]:
                ids=((iy+b)*N+ix+i).clip(0,N*N-1)
                c0+=np.bincount(ids.ravel(),(w*z).ravel(),minlength=N*N).reshape(N,N)/3
    light=cv2.GaussianBlur(c0,(5,5),.7)
    block=np.stack([.5-sx*.74,.5-sy*.74,.5+a/.09,light*.284],axis=-1)
    l,t=(j%8)*N,(j//8)*N
    atlas[t:t+N,l:l+N]=(np.clip(block,0,1)*255+.5).astype('uint8')
Image.fromarray(atlas).save(src/'BasinWaves.tga')


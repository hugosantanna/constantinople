"""Generate seamless PBR maps, plus adapted CC0 Poly Haven materials."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates, gaussian_filter
R=Path(__file__).resolve().parents[1]
out=R/'Textures'
src=R.parent/'valqueire/native/Arcozelo/SourceAssets/Textures'
rng=np.random.default_rng(562)
n=1024
y,x=np.indices((n,n),dtype=np.float32)/n
def noise(f,g=None):
    g=g or f
    return map_coordinates(rng.standard_normal((g,f)).astype('f'),[y*g,x*f],order=3,mode='grid-wrap')
def fb(f,k=6):
    return sum(noise(f*2**i)*.58**i for i in range(k))
fine=noise(n)
def save(name,a):
    Image.fromarray(np.uint8(np.clip(a,0,255))).save(out/(name+'.png'),compress_level=3)
def pbr(name,c,h,r,strength=1):
    u,v=[(np.roll(h,1,i)-np.roll(h,-1,i))*strength for i in (1,0)]
    normal=np.stack([u,-v,np.ones_like(h)],axis=-1)
    save(name+'_n',127.5+127.5*normal/np.linalg.norm(normal,axis=2)[...,None])
    save(name+'_c',c)
    save(name+'_r',r+0*x)
def rgb(a):return a[...,None]
def mix(a,b,t):return (1-rgb(t))*a+rgb(t)*b
# Brecciated stone and pale, gently folded veins
for name,col,vein,amount in [('Marmara',[222,216,203],[92,103,114],.51),('Thessaly',[31,66,58],[185,198,164],.82),('Porphyry',[100,32,43],[228,193,160],.36),('Onyx',[193,121,64],[251,222,151],.84)]:
    v=fb(3)
    w=fb(10)
    d=fb(6)
    if name=='Marmara':
        v=np.sin(6.283*(x*2+y*4)+v*.77+d*.27)
    shape=np.exp(-abs(v)*16)*.75+np.exp(-abs(v)*3)*.21+np.exp(-abs(d)*34)*.36
    if name=='Porphyry':shape=np.maximum(noise(310)-1.05,0)*1.4+np.maximum(fine-1.3,0)
    if name=='Thessaly':shape+=np.clip(w*.11,0,.26)
    c=mix(col,vein,shape*amount)+rgb(5*v+4*w+fine*2+1.7*d)
    pbr(name,c,noise(46)*.05+fine*.009+shape*.027,67+6*w+10*shape)
# Narrow Byzantine bricks, broad lime beds
def grid(nx,ny,stagger,grout):
    a=y*ny; b=x*nx+np.floor(a)*stagger
    t=rng.standard_normal((ny,nx))[a.astype(int),b.astype(int)%nx]
    edge=np.minimum(np.minimum(a%1,1-a%1),np.minimum(b%1,1-b%1)*ny/nx)
    return np.clip((edge-grout)*15+.5,0,1),t
m,t=grid(10,36,.5,.129)
v=fb(8)
pbr('Plinthos',mix([189,165,134],[170,83,51],m)+rgb(6*v+fine*6+t*m*12),gaussian_filter(m,1)*.36+.029*fine+v*.035,184+fine*7)
m,t=grid(64,64,0,.043)
pbr('Tessera',mix([98,54,27],[225,159,52],m)+rgb(t*16+v*4+fine*3),m*.2+t*.084+noise(132)*.032,77+22*t)
m,t=grid(6,4,.5,.012)
pbr('Lead',mix([72,76,76],[99,111,121],m)+rgb(4*t+5*v+2*fine),m*.33+fb(5)*.17+fine*.012,145+v*9)
m,t=grid(5,5,0,.009)
pbr('Paving',mix([106,97,85],[197,178,151],m)+rgb(v*5+fine*5+t*8),m*.45+fine*.025+v*.03,154+v*8)
pbr('Meadow',mix([65,75,40],[132,137,77],.5+.21*v)+rgb(fine*15+noise(180)*12),fine*.12,231)
for name,key in [('Lime','painted_plaster_wall'),('Bark','bark_brown_02'),('Tile','roof_09')]:
    for tag,mode in zip(['diff','nor_dx','rough'],'cnr'):
        im=Image.open(next(src.glob(key+'_'+tag+'_2k.*'))).convert('RGB' if mode!='r' else 'L').resize((n,n),Image.Resampling.LANCZOS)
        a=np.array(im)
        if mode=='n':a[:,:,1]=255-a[:,:,1]
        if mode=='c':
            print(name,a.mean((0,1)))
            if name=='Lime':a=([223,196,159]+rgb((a.mean(2)-a.mean())*.67+v*3.3+fine*1.4))
        save(name+'_'+mode,a)

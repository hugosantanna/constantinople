"""Bake seamless material tiles shared by Cycles and the Unreal resident.

The garment plates inform the sizes and finishes. Fibre and grain are
procedural to avoid projecting light, creases or perspective into albedo.
Coordinates here and in the sewing patterns are in metres.
"""
from hashlib import sha256
import json
from pathlib import Path

import cv2
import numpy as np
from scipy.spatial import cKDTree


N=2048
MATERIALS={'Homespun':'ResidentWool','Brocade':'ResidentLinen','Linen':'ResidentLinen',
           'Cobbler':'ResidentHide','Hose':'ResidentHose'}
METRES={'ResidentWool':.427,'ResidentHose':.236,'ResidentLinen':.224,'ResidentHide':.20}


def noise(rng,count):
    # Explicit cubic support on both sides of a periodic unit square.
    g=rng.standard_normal((count,count),dtype='f')
    p=2*(N//count)
    return cv2.resize(np.pad(g,2,mode='wrap'),(N+2*p,)*2,interpolation=cv2.INTER_CUBIC)[p:-p,p:-p]


def strands(rng,count,metres,short,long):
    # Faint, curved slubs in the nap, including strands over the UV cut.
    n=N
    uv=rng.uniform(0.,n,(count,1,2))
    direction=rng.uniform(0.,np.pi*2,(count,1,1))
    angle=direction+rng.uniform(-.42,.42,(count,1,1))*np.linspace(-1,1,5)[None,:,None]
    step=rng.uniform(short,long,(count,1,1))*n/metres/5.
    points=uv+np.cumsum(step*np.concatenate((np.cos(angle),np.sin(angle)),axis=2),axis=1)
    img=np.zeros((n,n),np.uint8)
    for dx in [0,n,-n]:
        for dy in [0,n,-n]:
            p=points+[dx,dy]
            hit=np.all((p.min(1)<n+2)&(p.max(1)>-2),axis=1)
            if hit.any():
                cv2.polylines(img,list(np.rint(16*p[hit]).astype('i')),False,235,1,cv2.LINE_AA,4)
    return img.astype('f')/255.


def cloth(key,rng):
    # Even yarn counts let the over-under rhythm close across the tile.
    m=METRES[key]
    yarns={'ResidentWool':194,'ResidentHose':132,'ResidentLinen':196}[key]
    k=np.arange(N,dtype='f')*yarns/N
    def yarn(axis):
        s=axis+.18*noise(rng,32)+.112*noise(rng,128)
        ix=np.floor(s)
        phase=np.pi*s
        profile=np.sqrt(np.maximum(0.,1.-(2.*(s-ix)-1.)**2))
        return np.sin(phase),profile,(1.-2.*(ix%2.)),ix.astype('i')%yarns
    sx,x,ax,ix=yarn(k)
    sy,y,ay,iy=yarn(k[:,None])
    warp=rng.standard_normal(yarns,dtype='f')[ix]*.58+noise(rng,128)*.64
    weft=rng.standard_normal(yarns,dtype='f')[iy]*.58+noise(rng,128)*.64
    zw=.5*x*(1.+.133*warp)+.34*sy*ax
    zf=.5*y*(1.+.133*weft)-.34*sx*ay
    h=np.maximum(zw,zf)
    slub=np.where(zw>zf,warp,weft)
    broad=.6*noise(rng,16)+.4*noise(rng,64)
    fleck=noise(rng,512)
    if key=='ResidentWool':
        fib=strands(rng,61700,m,.0014,.0066)
        H=.00046*h+.000066*fib+.000027*fleck
        base=[.635,.56,.543]
        exposure=.742*(h-h.mean())+.079*slub+.116*broad+.078*fleck
        fuzz=.46*fib*np.clip(.51+.52*noise(rng,128),0.,1.)
        ao=.80+.24*h
        rough=.899-.048*h+.037*fib+.022*broad
    elif key=='ResidentHose':
        fib=strands(rng,74000,m,.0011,.0047)
        H=.00013*h+.000081*fib+.000042*fleck
        base=[.558,.523,.505]
        exposure=.27*(h-h.mean())+.047*slub+.096*broad+.046*fleck
        fuzz=.43*fib*np.clip(.45+.44*noise(rng,64),0.,1.)
        ao=.86+.14*h
        rough=.933-.029*h+.03*fib
    else:
        fib=strands(rng,26500,m,.0007,.0038)
        H=.000203*h+.000047*fib+.000018*fleck
        base=[.76,.714,.681]
        exposure=.64*(h-h.mean())+.046*slub+.054*broad+.038*fleck
        fuzz=.31*fib
        ao=.79+.25*h
        rough=.877-.048*h+.031*fib
    c=np.exp(exposure)[:,:,None]*np.array(base,'f')
    c+=(1.-c)*fuzz[:,:,None]*np.array([.82,.74,.64],'f')
    # Blue stores a sparse tow fraction. It is independent of equipment
    # dye so broken fibres stay lighter than the wool beneath them.
    tow=fuzz**1.27*(.325 if key=='ResidentWool' else .176)
    return c,H,ao,rough,tow


def hide(key,rng):
    m=METRES[key]
    # A soft depression where two irregularly spaced pebbles meet.
    tree=cKDTree(rng.random((round((m/.00107)**2),2)),boxsize=1.)
    rows=np.arange(N)/N
    grain=np.empty((N,N),'f')
    for j in range(0,N,96):
        u,v=np.meshgrid(rows,rows[j:j+96])
        d=tree.query(np.stack((u,v),axis=2),k=2,workers=2)[0]
        grain[j:j+96]=1.-np.exp(-((d[:,:,1]-d[:,:,0])*m/.000235)**2)
    scratch=strands(rng,980,m,.0025,.0086)
    broad=.6*noise(rng,8)+.4*noise(rng,16)+.27*noise(rng,32)
    wear=1./(1.+np.exp(-2.2*(1.7*broad+.47*noise(rng,128)-.81)))
    H=.000063*grain+.000051*noise(rng,64)-.000036*scratch+.000012*noise(rng,512)
    base=np.array([.368,.334,.315],'f')*np.exp(.103*broad)[:,:,None]
    tint=.60*wear*(.46+.54*grain)+.26*scratch*wear
    c=base+(np.array([.78,.80,.80],'f')-base)*tint[:,:,None]
    c*=(.86+.14*grain)[:,:,None]
    ao=.89+.11*grain
    rough=np.clip(.505+.17*wear-.069*grain+.047*noise(rng,64)+.081*scratch,.35,.79)
    return c,H,ao,rough,np.zeros_like(ao)


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def tile(key,rng,folder):
    c,H,ao,rough,tow=(hide if key=='ResidentHide' else cloth)(key,rng)
    # Tangent normal, DirectX green. Blender flips G at sampling time.
    def slope(axis):
        return (np.roll(H,1,axis)-np.roll(H,-1,axis))*(.5*N/METRES[key])
    normal=np.dstack((slope(1),slope(0),np.ones_like(H)))
    normal/=np.linalg.norm(normal,axis=2,keepdims=True)
    linear=np.clip(c,0.,1.)
    srgb=np.where(linear<.0031308,12.92*linear,1.055*linear**(1./2.4)-.055)
    values={'C':srgb,'M':np.dstack((ao,rough,tow)),'N':.5+.5*normal}
    record=dict(rgb=linear.mean((0,1)).tolist(),metres=METRES[key],
                tilt=float(np.degrees(np.arccos(normal[:,:,2])).mean()),maps={})
    for channel,t in values.items():
        if not np.isfinite(t).all():
            raise ValueError(f'Invalid texel in {key}_{channel}')
        name=f'{key}_{channel}.png'
        out=folder/name
        ratios=[]
        for a in (0,1):
            d=np.abs(t-np.roll(t,1,axis=a))
            ratios.append(float(d.take(0,axis=a).mean()/max(d.mean(),1.e-8)))
        if max(ratios)>1.85:
            raise ValueError(f'Tile seam in {name} {ratios}')
        data=np.rint(255.*np.clip(t[:,:,::-1],0.,1.)).astype('uint8')
        if not cv2.imwrite(str(out),data):
            raise OSError(out)
        record['maps'][name]=dict(sha256=digest(out),edge=ratios)
    print(key,'linear colour',np.round(record['rgb'],3),'normal tilt',round(record['tilt'],1),flush=True)
    return record


def bake(work):
    path=work/'fabric-bake.json'
    folder=work/'Textures'
    folder.mkdir(exist_ok=True)
    source=digest(Path(__file__))
    if path.exists():
        old=json.loads(path.read_text('utf8'))
        if (old.get('source')==source and set(old['tiles'])==set(METRES)
                and all((folder/p).is_file() and digest(folder/p)==rec['sha256']
                        for tile in old['tiles'].values() for p,rec in tile['maps'].items())):
            return old
    report=dict(source=source,resolution=N,tiles={})
    for j,key in enumerate(METRES):
        report['tiles'][key]=tile(key,np.random.default_rng(5170+j),folder)
    path.write_text(json.dumps(report,indent=2),'utf8')
    return report


def materials(keys,defaults):
    result={}
    for name in keys:
        if name in MATERIALS:
            key=MATERIALS[name]
            result[name]=dict(color=[1.,1.,1.],rough=1.,metal=0.,both=True,person=True,
                              colorMap=key+'_C',normalMap=key+'_N',armMap=key+'_M')
        else:
            result[name]=defaults[name]
    return result


if __name__=='__main__':
    from form import STUDY
    bake(STUDY)

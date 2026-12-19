"""Continuous UVs for hand-laid hemp on the landing and the ships.

One turn of the laid rope spans several diameters. Counter-twist, short
fibres, colour and the separation of the strands are in tangent space.
No separate geometry for the fibres and no caps inside curved lines.
"""

from math import cos, sin, tau, dist
import numpy as np
from mason import minus, unit, cross, plus
from finishes import maps, TEXTURES, writeimage, noise

HEMP='Hawser01'


def hemp():
    n=1024
    maps(HEMP,1.,repeat=(.187,.436))
    paths=[TEXTURES/(HEMP+'_'+k+'.png') for k in 'CNM']
    if all(p.exists() for p in paths):return
    rng=np.random.default_rng(115675)
    v,u=np.mgrid[:n,:n].astype('f')/n
    coarse=.61*noise(n,8,rng)+.21*noise(n,32,rng)
    fibre=.63*noise(n,128,rng)+.24*noise(n,512,rng)
    speck=rng.standard_normal((n,n),dtype='f')
    # Three rounded strands, with a narrow valley between each pair.
    angle=tau*(3.*(u-v)+.012*coarse+.006*fibre)
    seam=(.5-.5*np.cos(angle))**4
    yarn=tau*(29.*u-57.*v+.17*np.sin(angle))+.23*coarse+.097*fibre
    tow=.65*np.sin(yarn)+.23*np.cos(2.*yarn)+.12*np.cos(5.*yarn)
    flecks=np.sin(3.*yarn+tau*(14.*u+21.*v)+coarse)
    colour=(1.+.055*coarse+.092*fibre+.043*speck+.089*tow
            +.051*flecks-.254*seam+.109*np.cos(angle))
    rgb=np.array([168.,134.,94.],'f')*colour[:,:,None]
    rough=.796+.071*seam+.051*tow+.05*speck
    height=2.57*np.cos(angle)-2.23*seam+.135*tow+.041*flecks+.047*fibre+.019*speck
    dx=(np.roll(height,1,1)-np.roll(height,-1,1))*2.875
    dy=(np.roll(height,1,0)-np.roll(height,-1,0))*1.265
    xyz=np.dstack([dx,dy,np.ones_like(dx)])
    normal=127.5+127.5*xyz/np.linalg.norm(xyz,axis=2,keepdims=True)
    packed=255.*np.dstack([1.-.29*seam,rough,np.zeros_like(u)])
    for path,img in zip(paths,(rgb,normal,packed)):
        writeimage(path,np.clip(img+.5,0.,255.).astype('u1'))


def cable(f,points,r,tone=.733,sides=8):
    """Sweep a tube with a transported frame. V follows arc length."""
    prev=None
    across=None
    length=0.
    for i,centre in enumerate(points):
        axis=unit(minus(points[min(i+1,len(points)-1)],points[max(0,i-1)]))
        if across is None:
            across=(0.,0.,1.) if abs(axis[2])<.98 else (1.,0.,0.)
        above=unit(cross(axis,across))
        across=cross(above,axis)
        ring=[]
        normals=[]
        for j in range(sides):
            a=tau*j/sides
            d=tuple(cos(a)*x+sin(a)*y for x,y in zip(across,above))
            normals.append(d)
            ring.append(plus(centre,tuple(k*r for k in d)))
        if prev is not None:
            v0=length/(r*14.4)
            length+=dist(centre,points[i-1])
            v1=length/(r*14.4)
            for j in range(sides):
                k=(j+1)%sides
                u0=j/sides
                u1=(j+1)/sides
                f.face(HEMP,[prev[j],prev[k],ring[k],ring[j]],tone,
                    [(u0,v0),(u1,v0),(u1,v1),(u0,v1)],
                    [prior[j],prior[k],normals[k],normals[j]])
        else:f.face(HEMP,ring[::-1],tone*.71)
        prev,prior=ring,normals
    f.face(HEMP,prev,tone*.761)

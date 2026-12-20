"""Original field and verge floors. Work in metric widths and mm of relief."""
import numpy as np
import cv2
from court_paving import mix,noise,ramp,relief


def scatter(rng,n,metres,count,scale):
    """Lay tiny shards which wrap across all four borders of the repeat."""
    pad=int(n*.06)+2
    z=np.zeros((n+2*pad,n+2*pad),'f')
    for u,v,ang,s,b,k in rng.random((count,6),dtype='f'):
        a=(.65+1.3*s)*scale*n/metres
        t=ang*6.283185
        x,y=np.cos(t)*a,np.sin(t)*a
        r=.2+.49*b
        poly=np.asarray([[x,y],[.4*x-y*r,.4*y+x*r],[-x,-y],
                         [-.44*x+y*r,-.44*y-x*r]])
        p=np.rint(poly+[u*n+pad,v*n+pad]).astype('i')
        cv2.fillConvexPoly(z,p,float(.36+k*.64))
    z[pad:2*pad]=np.maximum(z[pad:2*pad],z[n+pad:])
    z[n:n+pad]=np.maximum(z[n:n+pad],z[:pad])
    z[:,pad:2*pad]=np.maximum(z[:,pad:2*pad],z[:,n+pad:])
    z[:,n:n+pad]=np.maximum(z[:,n:n+pad],z[:,:pad])
    return z[pad:-pad,pad:-pad].copy()


def make(key,n):
    field=key=='Orchard'
    metres=4.127 if field else 2.83
    rng=np.random.default_rng(1150702+int(field))
    f=lambda k:noise(n,k,rng)
    bed=f(4)
    dirt=f(14)
    loam=f(46)
    moss=f(84)
    granules=f(n//6)
    grains=rng.standard_normal((n,n),dtype='f')
    vegetation=ramp((.49 if field else -.16)+bed*.41+dirt*.53+
                    loam*.42+moss*.34+granules*.21+grains*.23)
    leaves=scatter(rng,n,metres,17560 if field else 3370,.028)
    pebbles=scatter(rng,n,metres,1640 if field else 2700,.018)
    lime=ramp((granules+.5*grains-1.2)*1.3)
    earth=np.array([124.,106.,85.] if field else [111.,98.,81.],'f')
    grass=np.array([96.,110.,60.] if field else [85.,94.,58.],'f')
    rgb=mix(earth,grass,vegetation)
    rgb+=(9.*bed+6.*dirt+7.*loam+8.*moss+6.*granules+8.*grains+
          14.*lime)[...,None]
    rgb=mix(rgb,np.array([173.,156.,120.],'f')+(13.*grains+19*granules+13.*loam)[...,None],
            pebbles*(1.-.73*vegetation))
    rgb=mix(rgb,np.array([133.,137.,69.],'f')+(
        16.*grains+18.*moss+27.*loam+8.*bed)[...,None],leaves*(.28+.56*vegetation))
    mm=(1.96*bed+1.38*dirt+1.18*loam+.8*moss+.66*granules+.21*grains+
        .88*lime+4.35*pebbles+1.87*leaves+2.59*vegetation)
    ao=219+8.*moss+12.*grains+13.*granules+14.*pebbles+8.*leaves
    rough=195+10.*granules+22.*vegetation-29.*pebbles+13.*dirt
    return relief(rgb,mm,n,metres,ao,rough)

"""Leon's dented eating bowl and the loose change he saves.

Build the shell in millimetres, +Z up, then let the regular character packer
convert to metres and +Y up. No photograph is projected onto the metal.
"""
from __future__ import annotations

from functools import lru_cache
from io import BytesIO
from math import tau

import cv2
import numpy as np
from PIL import Image

from gltf import jpeg
from kit import stonework
from objects import add_coin, die, fibres, relief, rotate
from props import Stock


FLOOR = .00105
FLAT = 2.04  # impact on the right-front portion of the rim
# Radius and height around a section of the metal. Start in the middle
# of the underside, then roll over a folded lip and back down to the floor.
PROFILE = [
    (0,0),(16,0),(29,0),(39,0),(44,.12),(48,.49),(52,1.04),(57,2.34),
    (62,4.2),(67,6.64),(72,9.90),(77,14.16),(81,18.22),(85,23.25),
    (89,29.38),(92,35.12),(95,41.72),(97,47.62),(99,54.14),
    (100.6,60.77),(102,67.56),(103.1,74.73),(103.7,80.55),(104.1,83.16),
    (104.6,84.62),(105.9,85.68),(108.14,86.27),(110.48,87.11),
    (111.51,87.76),(111.78,88.51),(111.37,89.43),(110.62,90.01),
    (109.4,90.31),(108.82,90.23),(107.02,89.54),(104.2,88.16),
    (103.29,87.37),(102.89,86.24),(102.79,83.11),(102.53,80.48),
    (101.97,74.78),(100.83,67.75),(99.43,60.97),(97.88,54.43),
    (95.91,47.98),(93.9,42.14),(90.95,35.61),(87.99,29.97),
    (84.04,23.92),(80.11,18.97),(76.19,14.98),(71.28,10.8),
    (66.39,7.58),(61.54,5.21),(56.64,3.37),(51.78,2.08),(47.9,1.54),
    (43.96,1.17),(39,1.05),(29,1.05),(16,1.05),(0,1.05)]
# x, forward distance, die angle, radius factor, upper face and wear.
LOOSE = [(-18,-11,47,1.,1,.27),(-1,-15,131,.977,-1,.68),
         (16,-6,-64,1.008,-1,.1),(4,15,144,1.,1,.62),
         (-14,10,82,1.05,-1,.78),(25,10,-93,.963,1,.48),
         (-6,-3,13,.996,1,.17)]


@lru_cache(None)
def metal():
    """Broader hammer facets, short scrapes, tarnish and polished troughs."""
    n = 512
    rng = np.random.default_rng(1150339)
    y,x = np.mgrid[-1.:1.:n*1j,-1.:1.:n*1j]
    distance = np.hypot(x,y)
    clouds = .53*fibres(rng,n,8)+.32*fibres(rng,n,21)
    scuff = .44*fibres(rng,n,47)+.19*fibres(rng,n,99)
    grit = fibres(rng,n,n)
    knocks = np.zeros_like(grit)
    cuts = np.zeros_like(grit)
    for _ in range(847):
        p = tuple(int(k) for k in rng.integers(n,size=2))
        radius = tuple(int(k) for k in rng.integers(5,14,size=2))
        cv2.ellipse(knocks,p,radius,rng.uniform(0,180),0,360,rng.uniform(.22,1.),-1)
    knocks = cv2.GaussianBlur(knocks,(0,0),3.4)
    for _ in range(610):
        a = rng.integers(n,size=2)
        b = a+np.rint(rng.normal(0.,9.,2)).astype(int)
        cv2.line(cuts,tuple(a),tuple(b),rng.uniform(.27,1.),1)
    cuts = cv2.GaussianBlur(cuts,(0,0),.43)
    # Two faint turns under the lip and a scoured circle at the floor.
    scored = np.zeros_like(distance)
    radius = distance+.00083*np.sin(x*25.+y*41.)
    for r in (.23,.849,.881):
        scored += np.exp(-((radius-r)/.0041)**2)
    stain = np.clip(.21+.16*clouds-.09*scuff+.048*grit,0.,1.)
    rubbed = np.clip(1.-distance*1.38+.35*clouds+.49*scuff+.76*cuts,0.,1.)
    tint = (.92+.12*rubbed+.033*grit+.052*scuff-.15*scored-.049*knocks)
    rgb = tint[...,None]*[163.,144.,131.]
    rgb += stain[...,None]*[-58.,-37.,-24.]
    rgb += cuts[...,None]*[27.,21.,16.]
    height = -.93*knocks+.065*scuff+.021*grit-.107*cuts-.154*scored
    rough = np.clip(.57-.15*rubbed+.12*stain+.046*scuff,.24,.8)
    metalness = np.clip(.78-.24*stain+.034*scuff,.29,1.)
    arm = np.stack((1.-.17*scored,rough,metalness),axis=2)
    return {'Planished_C':jpeg(rgb),'Planished_N':relief(height,1.12),
            'Planished_ARM':jpeg(arm*255)}


def shell(item):
    """Distort both walls together so the flattened edge retains thickness."""
    a = np.linspace(0.,tau,144,endpoint=False)
    nicks = (FLAT-.164,FLAT+.383,4.746)
    a = np.sort(np.concatenate([a]+[u+np.arange(-5,6)*.006 for u in nicks]))[None,:]
    r,z = np.array(PROFILE,dtype='f8').T[:,:,None]
    side = np.clip((r-40.)/35.,0.,1.)
    rim = np.clip((z-58.)/28.,0.,1.)**2
    def patch(azimuth,h,span,depth):
        tangent = np.sin(.5*(a-azimuth))*204.
        return np.exp(-((tangent/span)**2+((z-h)/depth)**2))
    # Each old ding has a narrow shoulder on the concave side.
    dents = np.zeros((len(r),a.size))
    for az,h,span,depth,sink in (
            (.6,52,18,13,3.3),(1.28,28,17,11,5.4),(1.08,35,9,6,1.6),
            (2.42,48,13,19,4.1),(2.98,12,18,9,2.6),(3.75,71,15,17,4.5),
            (4.65,52,23,17,3.4),(5.07,58,13,12,1.7),(5.77,22,12,10,3.3)):
        dents += sink*(1.27*patch(az,h,span,depth)-.27*patch(az,h,span*1.52,depth*1.52))
    rough = .62*np.sin(4.*a+.031*z)+.41*np.cos(7.*a-.016*z)+.11*np.sin(22.*a+.3*z)
    radius = r+side*(rough-dents)
    x,y = radius*np.cos(a),radius*np.sin(a)
    plane = 109.*np.cos(a-FLAT)-96.6
    shift = .5*(plane+np.hypot(plane,.95))*rim
    x -= shift*np.cos(FLAT)
    y -= shift*np.sin(FLAT)
    ripple = .72*np.sin(3.*a+.1)+.29*np.cos(7.*a-.2)+.17*np.cos(23.*a)
    nick = sum(patch(u,90.3,.91,3.1)*d for u,d in zip(nicks,(1.94,2.48,1.56)))
    height = z+rim*ripple-.28*shift-nick
    shape = np.stack((x,y,height),axis=-1)*.001
    # A radial chart lets the spoon scratches cross the centre. Split the
    # two surfaces at the rim where their texture coordinates run back.
    travel = np.r_[0.,np.cumsum(np.hypot(np.diff(r[:,0]),np.diff(z[:,0])))]
    join = int(z.argmax())
    rho = np.where(np.arange(len(z))<=join,travel/travel[join],
                   (travel[-1]-travel)/(travel[-1]-travel[join]))[:,None]
    uv = np.stack((.5+.486*rho*np.cos(a),.5-.486*rho*np.sin(a)),axis=2)
    shade = .91+.047*rough*side-.037*dents+.043*rim
    shade += .23*np.clip((z-86.)/4.,0.,1.)+.16*np.clip(nick,0.,1.)
    shade[:join] *= (.69+.31*np.clip(z[:join]/42.,0.,1.))
    shade[join:] *= (.69+.31*np.clip(z[join:]/85.,0.,1.))
    colour = np.minimum(1.,shade)[...,None]*np.ones(3)
    for cut in (slice(None,join+1),slice(join,None)):
        chart = uv[cut]
        item.sheet('Planished',shape[cut],'stock',colour[cut],
                   uv=np.concatenate((chart,chart[:,:1]),axis=1))
    return round(float(shape[:,:,2].max()),6)


@lru_cache(None)
def currency():
    """Pack both original coin dies together to keep one draw per loose coin."""
    def atlas(which):
        return np.concatenate([np.asarray(Image.open(BytesIO(die(side)[which])))
                               for side in (1,-1)],axis=1).copy()
    diffuse,normal = atlas(0),atlas(1)
    diffuse[:36,:36] = [161,104,56]
    normal[:36,:36] = [128,128,255]
    return {'Loose_C':jpeg(diffuse),'Loose_N':jpeg(normal,94)}


def change(model):
    model.resource.update(currency())
    stonework.finish('Loose',0xffffff,.485,.59,colorMap='Loose_C',normalMap='Loose_N')
    pattern = Stock('loose')
    add_coin(pattern,model,miniature=True)
    for i,(mat,p,w,uv,f,c,n) in enumerate(pattern.buffers):
        uv = uv.copy()
        if mat=='CopperEdge':
            uv[:] = [.014,.026]
            c = np.ones_like(c)
        else:
            uv[:,0] = .5*uv[:,0]+(.5 if mat=='CoinReverse' else 0.)
        pattern.buffers[i] = 'Loose',p,w,uv,f,c,n
    ((mat,v,_,uv,faces,c,n),) = pattern.data()
    group = model.node('loose_coins')
    coins = []
    highest = FLOOR
    for i,(x,y,spin,size,side,wear) in enumerate(LOOSE,1):
        name = f'bowl_coin_{i:02}'
        rotation = rotate('z',spin) @ rotate('x',0. if side>0 else 180.)
        p = v @ rotation.T
        p[:,:2] *= size
        p[:,2] *= 1.-.22*wear
        tint = np.broadcast_to(1.-wear*np.array([.31,.19,.062]),p.shape)
        base = highest if i==len(LOOSE) else FLOOR
        height = float(base-p[:,2].min())
        highest = max(highest,height+float(p[:,2].max()))
        at = [x*.001,height,y*.001]
        model.primitive(name,mat,p,None,uv,faces,tint,n@rotation.T,
                        instances=[dict(name=name,parent=group,translation=at)])
        coins.append(dict(node=name,face='obverse' if side>0 else 'reverse'))
    return coins


def make(model):
    model.resource.update(metal())
    stonework.finish('Planished',0xffffff,1.,1.,colorMap='Planished_C',
                     normalMap='Planished_N',armMap='Planished_ARM')
    item = Stock('coin_bowl')
    highest = shell(item)
    meta = dict(kind='evidence',origin='base',unit='metre',displayNormal='+Y',
                forward='+Z',up='+Y',inspect=dict(size=.248,pitch=41,yaw=-14),
                coins=change(model),contents='loose_coins',rim=highest)
    return item,meta

"""Trampled bedding for the stable floor, with loose stalks over earth."""
import sys
import cv2
import numpy as np
from house_craft import finish
import stonework as sw

STRAW = 'FH_StallStraw'


def make(key,n):
    assert key==STRAW
    rng=np.random.default_rng(sw.seedfor('Mangana / stable sweepings'))
    y,x=np.mgrid[:n,:n].astype('f')/n
    def noise(k):
        grid=rng.standard_normal((k,k),dtype='f')
        return cv2.remap(grid,x*k,y*k,cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
    dirt=noise(6)
    chip=noise(237)
    grit=noise(476)
    density=np.clip(.68+.179*noise(5)+.121*noise(17),0.,1.)
    stems=np.zeros((n,n,2),'f')
    for i in range(n*14):
        a,b=rng.integers(n,size=2)
        if density[b,a]<rng.random():continue
        length=rng.uniform(.012,.164)*n
        t=rng.random()*np.pi
        c,d=np.cos(t)*length,np.sin(t)*length
        bend=rng.uniform(-.085,.085)
        # Repeat the very same stem across tile edges, including corners.
        path=np.rint([(a,b),(a+.56*c+d*bend,b+.56*d-c*bend),(a+c,b+d)]).astype('i')
        ink=(float(rng.uniform(.45,1.04)),float(rng.uniform(.0008,.0027)))
        width=int(rng.integers(1,4))
        for ax in ((0,n) if path[:,0].min()<3 else (0,-n) if path[:,0].max()>n-4 else (0,)):
            for ay in ((0,n) if path[:,1].min()<3 else (0,-n) if path[:,1].max()>n-4 else (0,)):
                cv2.polylines(stems,[path+(np.array([ax,ay],'i'))],False,ink,width)
    strokes,h=stems.transpose(2,0,1)
    cover=np.minimum(1.,3.*strokes)
    colour=np.array([92.,65.,45.])+(11*dirt+9*chip+7*grit)[:,:,None]
    sheaf=np.array([194.,151.,84.])*strokes[:,:,None]+(5*grit+8*chip)[:,:,None]
    colour+=(sheaf-colour)*cover[:,:,None]
    height=.005*noise(9)+.0007*chip+.00021*grit+.006*density+h
    return finish(colour,height,.82-.08*cover+.043*grit,21.*(1.-cover),(2.32,2.32))


def register(world):
    from district_surfaces import material
    material(sys.modules[__name__],STRAW,STRAW,1024)
    world['materials'][STRAW]=sw.surfaces[STRAW]

"""Eroded banks visible beyond the two outer jetties, outside the walk."""
from math import pi,cos,sin
import numpy as np
import cv2
from shore_plan import shore,SEA,GATE,YAW
from stonework import mesh_records,chunks,surfaces,Piece,TEXTURES
from finishes import writeimage,finish
from mason import Frame

WASH='OuterWash01'


def tide_edge():
    # Sample the triangulated relief, including the cut around the wharf.
    # The high and low ends of the natural bank are derived again whenever
    # the land changes. This is a design coastline, not survey bathymetry.
    from sight import Probe
    probe=Probe(True,manifest=dict(meshes=mesh_records,actors=[p for p in chunks if p[0]=='Slopes']))
    v,u=np.mgrid[-8.:96.01:.5,-192.:192.01:.5]
    x,y=shore(u,v)
    z=64.-probe.cast(np.dstack([x,y,np.full_like(x,64.+SEA)]),[0.,0.,-1.])[0]
    z=np.clip(z,-6.,27.)
    last=np.max(np.where(z>=0.,v,-9.),axis=0)
    def edge(along):return float(np.interp(along,u[0],last))
    def at(along,away):
        col=(along+192.)*2.
        row=(away+8.)*2.
        i=int(col)
        j=int(row)
        if i<0 or i+1>=z.shape[1] or j<0 or j+1>=z.shape[0]:return -6.
        a=col-i;b=row-j
        return float((1.-b)*((1.-a)*z[j,i]+a*z[j,i+1])+b*((1.-a)*z[j+1,i]+a*z[j+1,i+1]))
    return edge,at,z


def sedges():
    finish('Rush',0x737135,.94,both=True)
    finish('StrawTips',0xb19a61,.883,both=True)
    finish('GreenRush',0x525c2a,.876,both=True)
    for i in range(4):
        f=Frame(Piece('ReedTuft'+str(i),cast=False,df=False))
        rng=f.rng
        for j in range(78):
            a=j*2.399
            c,s=cos(a),sin(a)
            radius=.437*rng.random()**.86
            x,y=radius*c,radius*s
            h=rng.uniform(.23,.784)*(1.-.66*radius)
            spread=rng.uniform(.096,.51)
            width=rng.uniform(.006,.022)
            def pt(t,side):
                travel=spread*t**1.58
                w=side*width*(1.-t**1.47)
                return x+c*travel-s*w+.082*t*t,y+s*travel+c*w,h*(t-.37*t**4)-.069
            m=rng.choice(('GreenRush','GreenRush','Rush','StrawTips'))
            for k in range(3):
                t=k/3.;u=(k+1)/3.
                f.face(m,[pt(t,-1),pt(t,1),pt(u,1),pt(u,-1)],.587+.32*t)
        f.mesh.save(False)


def naturalise(stone,rocks):
    edge,at,relief=tide_edge()
    p=Frame(None,*GATE,SEA,YAW)
    rng=np.random.default_rng(115096)
    for s,n in [(-1,186.),(1,162.)]:
        for k in range(49):
            x=s*rng.uniform(48.1,n)
            y=edge(x)+rng.uniform(-7.,1.55)
            if y<4.:continue
            scale=rng.uniform(.29,1.34)
            for j in range(8):
                a=k*2.397+j*.681
                u=x+rng.normal()*.987+cos(a)*3.4
                v=y+sin(a)*1.978
                z=at(u,v)
                if z<-.92 or z>2.84:continue
                w=scale*rng.uniform(.23,1.741)
                h=w*rng.uniform(.379,.846)
                if z+.73*h<-.12:continue
                stone(u,v,z-h*.106,w,w*rng.uniform(.611,1.34),h,j)
            # Higher on the bank, clumps of straw and fresh shoots share
            # pockets between exposed stone. Avoid a uniform green border.
            for j in range(11):
                u=x+rng.normal()*1.962
                v=y-rng.uniform(3.,11.)
                z=at(u,v)
                if not .847<z<4.22:continue
                p.instance('ReedTuft'+str(j%4),u,v,z+.018,float(rng.uniform(-180.,180.)),
                           float(rng.uniform(.618,2.079)),limit=128.)
            if k%4==0:
                u=x+rng.uniform(-1.1,1.1)
                v=edge(u)-rng.uniform(14.,20.)
                z=at(u,v)
                if 2.381<z<4.37 and v>6.:
                    p.instance('DistantTree'+str(2+k%3),u,v,z-.24,float(rng.uniform(-179.,179.)),
                               float(rng.uniform(.481,.911)),limit=297.)
    # Secondary mask for the longer reach. Preserve the original finer
    # contact field between the vessels and timbers.
    h,w=1024,4096
    ratio=w/384.
    mask=cv2.resize(np.where(relief[16:]>=0.,0,255).astype('u1'),(w,h),interpolation=cv2.INTER_NEAREST)
    for u,v,r in rocks:
        if abs(u)>36.:
            cv2.circle(mask,(round(w*.5+u*ratio),round(v*ratio)),round(r*ratio),0,-1)
    d=cv2.distanceTransform(mask,cv2.DIST_L2,5)/ratio
    x=np.abs(np.arange(w,dtype='f')/ratio-192.)
    y=np.arange(h,dtype='f')[:,None]/ratio
    gain=np.clip((x-35.)*.077,0.,1.)*np.clip((192.-x)*.119,0.,1.)
    gain=gain[None,:]*np.clip(np.minimum(y,96.-y)*.21,0.,1.)
    packed=np.stack([np.clip(1.-d/2.26,0.,1.),np.exp(-d*.213),np.exp(-d*.106)],axis=2)
    writeimage(TEXTURES/(WASH+'.png'),np.clip(gain[:,:,None]*packed*255.,0.,255.).astype('u1'))
    surfaces['Marmara']['marine']['outer']=WASH

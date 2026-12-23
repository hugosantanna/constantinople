"""Quiet horses in the two railed stalls. All distances in metres.

The bind markers come from the modelling file. Every joint is a child of
the fixed origin in the resident codec, so a poll rotation also carries
the eyes, ears and bridle through the upstream neck motion. The shoes
stay on the bedding. The animation never drives the riding donkey.
"""
import struct

import numpy as np
from scipy.spatial.transform import Rotation

NAMES=('Root','RibL','RibR','Crest','Poll','LeftEar','RightEar','Chin','Dock','Brush')
PARTS=('neck_base','poll','ear_root_L','ear_root_R','jaw_hinge','tail_dock','tail_mid')
FLIP=np.array([-1.,1.,1.],dtype='f')


def anchors(pivots,coat):
    origin=np.array(pivots[coat+'_Root']['at'])
    joints=np.array([pivots[coat+'_Pivot_'+k]['at'] for k in PARTS])
    bind=np.vstack((np.zeros((3,3)),(joints-origin)*FLIP))
    bind[1:3]=[[.16,-.043,1.126],[-.16,-.043,1.126]]
    assert len(bind)==len(NAMES) and bind[4,2]>1.72
    return origin.astype('f'),bind


def rise(x,a,b):
    u=np.clip((x-a)/(b-a),0.,1.)
    return u*u*(3.-2.*u)


def skin(part,p,bind):
    """Per-corner weights, including soft joins to rigid fittings."""
    w=np.zeros((len(p),len(NAMES)),dtype='f')
    x,y,z=p.T
    if part=='Tail':
        w[:,9]=rise(-z,-1.18,-.57)
        w[:,8]=1.-w[:,9]
    elif part.startswith('Ear_'):
        w[:,5 if part.endswith('_L') else 6]=rise(z-bind[4,2],-.017,.046)
        w[:,4]=1.-w.sum(axis=1)
    elif part in ('Body','Mane','Fetlock_Hair'):
        neck=rise((y-.56)*.76+(z-1.3)*.65,-.086,.20)
        head=rise(y+.29*(z-1.56),.913,1.092)
        neck=np.maximum(neck,head)
        w[:,3]=neck-head
        w[:,7]=head*rise(y,1.12,1.315)*rise(-z,-bind[4,2]+.31,-bind[4,2]+.48)
        w[:,4]=head-w[:,7]
        expansion=(1.-neck)*rise(z,.72,1.07)*(1.-rise(z,1.19,1.5))*(
            1.-rise(abs(y+.04),.215,.58))
        w[:,1]=expansion*rise(x,-.10,.10)
        w[:,2]=expansion-w[:,1]
        w[:,0]=1.-neck-expansion
    else:
        # Leather, brass, stitching, lashes, eyes and forelock move as one.
        w[:,4]=1.
    assert np.min(w)>-1.e-6 and np.allclose(w.sum(axis=1),1.)
    return np.maximum(0.,w)


def movement(bind,coat):
    """Return one loop without duplicating the seam key. Quaternions XYZW."""
    bay=coat=='Bay'
    duration=29. if bay else 37.
    steps=int(duration*24)
    time=np.arange(steps)/steps
    t=time*(2.*np.pi)
    phase=0. if bay else 1.427
    def pulse(centre,half):
        d=abs((time-centre+.5)%1.-.5)*duration
        return np.where(d<half,.5+.5*np.cos(np.pi*np.minimum(1.,d/half)),0.)
    def rot(x,y,z):
        angles=np.stack(np.broadcast_arrays(x,y,z,time)[:3],axis=1)
        return Rotation.from_euler('xyz',angles,degrees=True)

    out=np.zeros((steps,len(bind),7),dtype='<f4')
    out[:,:,3]=1.
    out[:,:,4:]=bind*100.
    breath=np.sin((6 if bay else 7)*t+phase+.19*np.sin(2*t))
    for j,direction in ((1,1),(2,-1)):
        out[:,j,4]+=.52*direction*breath
        out[:,j,6]+=.24*breath

    # These are component-space rotations. The resident importer stores
    # absolute reference positions of the ten bones in centimetres.
    anim={0:Rotation.identity(steps)}
    def joint(j,parent,q):
        anim[j]=anim[parent]*q
        out[:,j,:4]=anim[j].as_quat()
        out[:,j,4:]=out[:,parent,4:]+anim[parent].apply((bind[j]-bind[parent])*100.)

    listen=pulse(.37 if bay else .62,2.67)
    nod=pulse(.741 if bay else .134,1.49)
    side=1. if bay else -1.
    joint(3,0,rot(.37*breath-3.9*nod+.86*listen,
                  .46*np.sin(3*t+phase),1.9*np.sin(2*t+phase)+7.6*side*listen))
    joint(4,3,rot(.71*np.sin(3*t+phase)-2.98*nod,
                  side*1.87*listen+.48*np.sin(5*t),-3.41*side*listen+.68*np.cos(3*t)))
    flick=pulse(.085,.29)+pulse(.423,.56)+pulse(.887,.43)
    back=pulse(.13,.68)+pulse(.644,.37)
    joint(5,4,rot(1.6*np.sin(7*t+phase)+27*flick,12*flick-3.8*listen,19*flick))
    joint(6,4,rot(1.9*np.cos(4*t+phase)+21*back,-14.6*back+6*listen,-18*back))
    chew=pulse(.253,2.08)*(.52+.48*np.sin((29 if bay else 34)*t))
    joint(7,4,rot(-1.53*chew,0.,0.))

    switch=pulse(.17 if bay else .49,1.21)+.76*pulse(.836,.84)
    def sweep(lag):
        return (np.sin((18 if bay else 21)*t+phase-lag)*switch)
    joint(8,0,rot(-7.6*switch,1.87*np.sin(3*t+phase)+14.*sweep(0.),0.))
    joint(9,8,rot(-3.2*switch,1.41*np.sin(3*t+phase-.53)+16.5*sweep(.83),0.))
    assert np.allclose(np.linalg.norm(out[:,:,:4],axis=2),1.,atol=.000001)
    return duration,out


def animated_tracks(bind,coat):
    duration,keys=movement(bind,coat)
    rest=np.zeros((len(bind),7),dtype='<f4')
    rest[:,3]=1.
    rest[:,4:]=bind*100.
    still=struct.pack('<if',2,1.)+2*rest.tobytes()
    return struct.pack('<ifif',len(bind),100.,len(keys),duration)+keys.tobytes()+2*still

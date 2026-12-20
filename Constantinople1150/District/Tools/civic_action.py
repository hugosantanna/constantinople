"""Original gesture, voice and watch details for the public square."""
import struct
from math import sin, cos, tau

import numpy as np
import civic_dress
import ensemble
from bakers import extra, tool, track
from masons_work import _shaft
from motion import angle, motion
from tailor import ease

GUARDS = ('PalaceGuard','GardenGuard','WatchCaptain')
SPEAKERS = ('DebateElder','DebateTutor')


def speaker(o):
    # A scalar speech envelope drives the lower lip and the beard. In bind
    # space the jaw follows the head. Upper whiskers stay on the top lip.
    extra(o,['AgoraJaw'])
    h=o.rig
    head=h.b['head']
    h.P[-1]=head
    h.H[-1]=h.H[head]
    centre=np.mean(o.a.eye,axis=0)
    seam=np.mean(o.a.V[[474,523],2])
    for k in ('visible','beard'):
        for i in o.pieces.get(k,()):
            _,v,w,*_=o.buffers[i]
            x,y,z=((v-centre)/o.k).T
            low=(seam-v[:,2])/o.k
            mask=(ease((low+.0013)/.007)*ease((y+.041)/.055)*
                  ease((.056-abs(x))/.026)*ease((z+.234)/.05))
            part=w[:,head]*mask
            w[:,-1]=part
            w[:,head]-=part
    assert max(w[:,-1].max() for _,v,w,*_ in o.buffers)>.9


def spear(f):
    # Ferrule, ash stave, grip and a folded iron leaf. The ferrule rests
    # on the paving at attention. All geometry follows a single tool joint.
    f.drum('Cedar',0,0,.006,.018,2.135,n=12,c=.679)
    f.drum('Iron',0,0,0.,.024,.161,n=12,b=.003,c=.72)
    f.drum('Iron',0,0,2.011,.024,.124,n=12,b=.002,c=.722)
    for z in (.156,1.994,2.102):
        f.drum('CopperThin',0,0,z,.024,.016,n=12,b=.002,c=.77)
    for i in range(13):
        f.drum('LeatherUmber',0,0,1.063+.017*i,.020,.016,n=10,b=.001,c=.571)
    for sign in (-1.,1.):
        a=(sign*.049,0.,2.174)
        tip=(0.,0.,2.431)
        foot=(0.,0.,2.114)
        for side in (-1.,1.):
            rib=(0.,side*.014,2.191)
            pts=[foot,a,rib]
            front=[rib,a,tip]
            if sign*side>0:
                pts.reverse()
                front.reverse()
            f.face('Iron',pts,.68)
            f.face('Iron',front,.854)


def watch(o,t,clip):
    u=t*tau
    p=motion(o.rig,t,clip,o.name)
    p.grips={};p.targets={};p.errors=[]
    walking=clip=='Walk'
    c=cos(u)
    p0=np.array([-.354+.014*sin(u),.188,.006])
    if walking:
        p0+=[.021*sin(u),.068*c,.109+.022*cos(u*2)]
    rot=angle((-7. if walking else -1.2)+1.19*c,'X')@angle(-1.4+.84*sin(u),'Y')
    p.bone('WatchSpear',rot,p0,True)
    axis=rot[:,2]
    _shaft(p,'_r',-1,p0+(1.16*o.k+.023*c)*axis,axis,.019)
    return p.solve()


def worker(name):
    o=civic_dress.dress(name)
    o.rig.street_person=name
    if name in SPEAKERS:
        speaker(o)
    if name in GUARDS:
        extra(o,['WatchSpear'])
        tool(o,'WatchSpear',spear)
        idle=track(name,118,6.384,lambda t:watch(o,t,'Idle'))
        walk=track(name+' rounds',36,1.15,lambda t:watch(o,t,'Walk'))
        clips=idle+idle+walk
    else:
        clips=ensemble.clips(o)
    return o,struct.pack('<if',len(o.rig.H),100.*o.rig.stride)+clips

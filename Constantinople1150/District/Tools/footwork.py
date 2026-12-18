"""Floor-space choreography, in metres, with explicit heel placements.

The translation is stored on an unweighted StationRoot track and read by the
crowd controller. Feet and held objects stay relative to the moving actor.
"""
from motion import *
from functools import lru_cache
import numpy as np

def ease_range(t,a,b):
    return ease((t-a)/(b-a))
def basis_xy(yaw):
    r=radians(yaw)
    return np.array([[cos(r),-sin(r)],[sin(r),cos(r)]])
def local_to_room(root,xyz):
    return angle(root[2])@np.asarray(xyz)+[root[0],root[1],0.]
def room_to_local(root,xyz):
    return angle(-root[2])@(np.asarray(xyz)-[root[0],root[1],0.])
def turn_in_place(A,B):
    return (B-A+180.)%360.-180.

class Footwork:
    """Each tuple is (time in seconds, left/right, body x,y,yaw, stance, stagger).
    The shoe centre is offset from the supplied mark in its own frame. Two
    matching marks finish in a supported pose. Walk backwards to reverse a trip.
    """
    def __init__(self,k,start,marks):
        self.start=np.array(start[:3],dtype='f8')
        self.k=k
        left,right=self.shoe(1,*start),self.shoe(-1,*start)
        self.marks=[]
        for t0,t1,g,*target in marks:
            source=left if g>0 else right
            dest=self.shoe(g,*target)
            other=right if g>0 else left
            self.marks.append((t0,t1,g,source,dest,other))
            if g>0:left=dest
            else:right=dest
        self.first=marks[0][0];self.final=marks[-1][1]
        # Cubic translation keeps the centre moving smoothly over the
        # planted leg through heel strike. End with both feet at rest.
        from scipy.interpolate import CubicSpline
        times=[self.first];points=[self.start]
        for a,b,g,src,dst,stay in self.marks:
            if a!=times[-1]:
                assert a>times[-1]
                times.append(a)
                points.append(points[-1])
            yaw=.5*(dst[2]+stay[2])
            x,y=.5*(dst[:2]+stay[:2])-basis_xy(yaw)@np.array([0.,.008])
            times.append(b)
            points.append([x,y,yaw])
        self.curve=CubicSpline(times,points,bc_type='clamped')
    def shoe(self,g,x,y,yaw,stance=.119,stagger=.0):
        foot=basis_xy(yaw)@np.array([self.k*stance*g,stagger*g+.008])
        return np.array([x+foot[0],y+foot[1],yaw])
    def sample(self,t):
        for t0,t1,g,a,b,stay in self.marks:
            if t<t1:break
        q=sat((t-t0)/(t1-t0))
        u=ease_range(q,.085,.935)
        wave=sin(pi*sat((q-.048)/.91))**2
        advance=b-a
        foot=a+advance*u
        # Stand on the bearing leg during a passing step. Each heel comes
        # down where it will stay until the next toe-off.
        heel=sin(pi*q)*(-11.5*cos(pi*q)) if 0.<q<1. else 0.
        h=wave*.054+sin(radians(abs(heel)))*(.139 if heel<0 else .063)*self.k
        x,y,yaw=self.curve(max(self.first,min(self.final,t)))
        swing=np.linalg.norm(advance[:2])
        step=sat(swing/.42+abs(advance[2])/100.)
        transfer=-g*wave*step
        return ((x,y,yaw),[(foot,h,heel),(stay,0.,0.)][::g],step*wave,transfer)
    def apply(self,p,t):
        root,feet,high,sway=self.sample(t)
        p.floor=root
        p.bob=.019*high
        p.sway=sway
        xyz=room_to_local(self.start,[*root[:2],0.])
        p.bone('StationRoot',angle(root[2]-self.start[2]),xyz)
        p.plants=[]
        for k,(s,g) in enumerate(LR):
            foot,h,heel=feet[k]
            local=room_to_local(root,[*foot[:2],p.rig.a.joint('foot'+s)[2]+.012*self.k+h])
            p.plants.append((local,heel,foot[2]-root[2]-8.75*g))
        return root

def plant(p):
    p.legs([f[0] for f in p.plants],8.75,[f[1] for f in p.plants])
    for i,(s,g) in enumerate(LR):
        target,heel,turn=p.plants[i]
        p.bone('foot'+s,angle(turn)@angle(heel,'X'),world=True)
        p.bone('ball'+s,angle(-min(0.,heel)*.8,'X'))

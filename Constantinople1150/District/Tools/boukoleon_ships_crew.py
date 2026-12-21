"""The packet's two sweeps, held by seated oarsmen in hull coordinates.

Each animation owns the actual oar and both hand grips. Its rotation centre
is the thole on the gunwale. The idle cycle rows, and the second cycle
holds the blade feathered clear when the boat loses way. No deck route.
"""
from math import cos, sin, tau
import struct

import numpy as np

from bakers import axis, extra, reach, tool, track
from motion import angle, ease, LR, Pose
from shore_fishing_crew import library
from squarefolk import fit_bench, hip_offset, leg_targets
from wardrobe import Person

CREW = {
    'FH_OarLarboard': Person('FH_OarLarboard', 29, 1.754, 4, 0x557971, .446,
        0x493322, 0x634239, trim=0xc8b287, boot=.164, hat=0xe1c899, linen=True,
        rolled=True, beard=.28, muscle=.45, mass=.09),
    'FH_OarStarboard': Person('FH_OarStarboard', 43, 1.721, 1, 0x8b483a, .461,
        0x493324, 0x493124, trim=0xc29153, boot=.178, rolled=True,
        beard=.73, muscle=.39, mass=.14, cut='receding'),
    'FH_OarPortBow': Person('FH_OarPortBow', 38, 1.766, 3, 0x6e5547, .47,
        0x382619, 0x51432b, trim=0xc8ae7d, boot=.159, rolled=True, beard=.81,
        muscle=.31, mass=.182, cut='receding'),
    'FH_OarStarBow': Person('FH_OarStarBow', 23, 1.715, 5, 0x455f79, .451,
        0x422e1e, 0x584432, trim=0xd8be82, boot=.182, rolled=True, hat=0xad7953,
        linen=True, beard=.13, muscle=.48, mass=.16)
}
# The bow points along the hull's +X. The men face its stern. Their
# anatomical left (+X in the figure) then points along hull +Y.
BANK = .39
OVERHANG = .738
SETBACK = .343
THOLE = .646
SHAFT = 2.51
GRIP = .0162
DECK = .226
STATIONS = (-.734, .734)


def sweep(f, side):
    def pin(x):
        return (side*x,0.,0.)
    f.rod('Cedar',pin(-.933),pin(-.547),GRIP,n=11,c=.84)
    f.rod('Cedar',pin(-.548),pin(-.478),GRIP,n=11,c=.84,end=.032/GRIP)
    f.rod('Cedar',pin(-.48),pin(1.98),.032,n=11,c=.73,end=1.24)
    f.beam('Cedar',pin(1.89),pin(SHAFT),.038,.152,c=.9,end=1.13)
    for x in (-.445, -.412, 1.79, 1.826):
        f.rod('OakRed',pin(x),pin(x+.024),.041,n=11,c=.83)
    f.rod('Rope',pin(-.075),pin(.075),.043,n=16,c=.85)
    f.rod('Cedar',pin(-.953),pin(-.928),.026,n=11,c=.78)


def thole(side):
    return np.array([OVERHANG*side, SETBACK, THOLE])


def grasp(p,s,g,grip,palm):
    # The narrow oar handle lies between the thumb pad and the hooked
    # fingertips. Set the cradle from the actor's actual metacarpal span.
    a=p.rig.a
    middle=a.joint('middle_01'+s)-a.joint('hand'+s)
    across=g*(a.joint('pinky_01'+s)-a.joint('index_01'+s))
    base=axis(middle,np.cross(across,middle))
    cradle=np.array([0.,.693,-.449])*np.linalg.norm(middle)
    heel=grip+palm@(np.array([0.,.063,-.019])*p.rig.k-cradle)
    reach(p,s,g,heel,palm[:,1],palm[:,2],elbow=.13,lower=.24)
    for digit,angles in (('index',(29,54,39)),('middle',(37,56,39)),
                         ('pinky',(19,45,28)),('ring',(32,50,37)),('thumb',(21,25,27))):
        for j,flex in enumerate(angles):
            bend=angle(-flex,'X')
            if digit=='thumb':
                bend=bend@angle(-.56*g*flex,'Y')
            p.bone(digit+'_0'+str(j+1)+s,base@bend@base.T)


def stroke(o,side,t,rest=False):
    p=Pose(o.rig)
    p.targets={}
    p.errors=[]
    a=t*tau
    if rest:
        sweep_angle=1.5*sin(a)
        dip=10.+.85*cos(a)
        twist=73.
        lean=4.1+1.72*sin(a)
    else:
        # The blade drops at the catch. Begin the return after it
        # leaves the water, keeping the flat side nearly horizontal.
        drive=ease((sin(a)+.18)/.56)
        sweep_angle=-19.6*cos(a)
        dip=13.7+13.2*drive
        twist=68.*(1.-drive)
        lean=4.1+23.*cos(a)
    p.bone('pelvis',delta=hip_offset(o))
    for i,scale in enumerate((.372,.336,.292)):
        p.bone('spine_0'+str(i+1),angle(side*2.9*scale*sin(a))@angle(-lean*scale,'X'))
    blink=ease((t-.374)/.024)*(1.-ease((t-.4)/.064))
    p.look(side*(6.4+3.6*sin(a)),lean*.82-6.,side*1.94*cos(a),2.7*sin(2.*a),blink)
    p.legs(leg_targets(o,2),9.,[0.,0.])
    yaw=angle(side*sweep_angle)
    rot=yaw@angle(side*dip,'Y')
    p.bone('Oar',rot@angle(side*twist,'X'),thole(side),True)
    for s,g in LR:
        p.bone('clavicle'+s,angle(g*(3.7+.19*lean)))
        grip=thole(side)+rot@np.array([-.728*side+.111*g,0.,0.])
        grasp(p,s,g,grip,rot@angle(-10.+side*twist*.14,'X'))
    return p.solve()


def rower(name):
    side=-1 if name in ('FH_OarLarboard','FH_OarPortBow') else 1
    o=fit_bench(CREW[name](),2)
    extra(o,['Oar'])
    tool(o,'Oar',lambda f:sweep(f,side))
    o.rig.offsets[-1]=-o.rig.H[0]
    drive=track(name,64,2.2,lambda t:stroke(o,side,t))
    lie=track(name+' rest',22,5.7,lambda t:stroke(o,side,t,True))
    return o,struct.pack('<if',len(o.rig.H),100.*o.rig.stride)+drive+lie+lie


def rowers(folder):
    return library(folder,tuple(CREW),make=rower,group='BoukoleonCrew',
                   sources=('boukoleon_ships_crew.py','squarefolk.py'))

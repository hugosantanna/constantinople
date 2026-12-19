"""Hand the evidence from the gallery to a listener at street level.

The upper hand guides a line, the free hand brakes it. A lengthening pendulum
gives the tablet inertia. The game need only draw the line between the two
named sockets. All offsets and lengths are measured in metres.
"""
from math import cos, sin, tau

import numpy as np

import forearm
from kit import LR, Pose, angle, atelier, ease, motion, unit
from performance import beat, expression, socket, torso
from presentation import finger, reach

SECONDS = 4.8
HOLD = 4.25
RATE = 40
END_HEIGHT = -2.05
# Offset from hinge to the midpoint of its upper lanyard in District axes.
KNOT = np.array([0.,.013,.117])
PALM = np.array([.042,.109,.03])


def guide(rig):
    hand,_,rest = socket(rig,'_r')
    neutral = rest @ angle(18.,'X')
    return hand,neutral @ PALM*rig.k,np.eye(3)


def samples(k):
    """Damped small-angle motion about a moving support with paying-out cord."""
    dt = 1./RATE
    times = np.arange(round(SECONDS*RATE)+1)*dt
    out = ease((times-.22)/(HOLD-.43))
    bend = ease(times/1.09)
    # The hands slide or catch alternately. Payout never rewinds.
    cycle = 5.*tau*(times-.22)/3.82
    active = ease((times-.17)/.59)*(1.-ease((times-3.66)/.53))
    hand = np.column_stack([-.117+.009*np.cos(times*2.3)+.003*active*np.sin(cycle),
                            .537+.021*bend+.004*active*np.cos(cycle),
                            (1.438-.049*bend-.023*active*np.sin(cycle))*k])
    start = .119
    stop = hand[round(HOLD*RATE),2]-END_HEIGHT-KNOT[2]
    length = start+(stop-start)*out-.009*(active**2)*np.sin(cycle)
    length = np.maximum.accumulate(np.minimum(stop,length))
    acceleration = np.gradient(np.gradient(hand[:,:2],dt,axis=0),dt,axis=0)
    rate = np.gradient(length,dt)
    slope,velocity = np.array([.027,.048]),np.zeros(2)
    for i,t in enumerate(times):
        if i:
            # d/dt (L² θ') = −L (g θ + a). Viscous drag damps a short
            # oscillation. Four substeps keep the shortest length stable.
            for _ in range(4):
                push = (9.81*slope+acceleration[i]+2.*rate[i]*velocity)/length[i]
                velocity -= (push+.55*velocity)*dt*.25
                slope += velocity*dt*.25
        down = unit(np.r_[slope,-1.])
        bearing = 4.9*cos(3.72*t)*np.exp(-.31*t)+1.84*sin(2.46*t)
        orientation = motion.vector_rotation(np.array([0.,0.,1.]),-down) @ angle(bearing)
        origin = hand[i]+length[i]*down-orientation@KNOT
        yield t,hand[i],down,origin,orientation,cycle[i],active[i]


def feed(p,s,g,point,axis,slip,swivel=6.):
    """The line goes between thumb and first fingertip. The wrist stays neutral."""
    palm = np.array([-g,-.11,-.08])
    extension = np.array([-.69*g if g>0 else .41,.88,-.11*g])
    frame,hand = reach(p,s,g,point,palm,extension,PALM,swivel=-g*swivel)
    # Finger positions are relative to the line at index height. The longer
    # fingers curl behind it and brake the descent against the thumb.
    inward = -g*frame[:,0]
    forward = frame[:,1]
    for j,digit in enumerate(('index','middle','ring','pinky')):
        along = [.0,.018,.035,.051][j]*p.rig.k
        gap = .0016+.004*slip+.0011*j
        pad = point+axis*along+forward*gap-inward*(.0008+.00041*j)
        finger(p,s,hand,digit,pad,forward+.21*inward,51.)
    thumb = point-forward*(.004+.003*slip)+inward*.0003
    finger(p,s,hand,'thumb',thumb,.63*inward-axis,33.)


def pose(o,sample):
    seconds,guide,down,at,axes,cycle,active = sample
    p = Pose(o.rig)
    phase = seconds/SECONDS
    lean = ease(seconds/1.09)
    breath = sin(phase*tau-.67)
    draw = active*sin(cycle)
    yaw = 7.7+1.24*breath+1.95*draw
    bow = 11.9+3.42*lean+.61*draw
    shift = [.003-.014*lean,-.013+.009*lean,-.026-.005*breath]
    gaze = [3.1+.92*breath+1.64*draw,-14.6-18.9*ease(seconds/2.72)-2.18*draw]
    torso(p,yaw,bow,1.62+.91*draw,shift,gaze,width=.1,fore=-.035)
    node = p.rig.b['carry']
    p.J[node],p.R[node],p.hold[node] = at,axes,True
    for s,g in LR:
        p.bone('clavicle'+s,angle(g*(10.6+.89*draw)) @ angle(-g*(6.2+1.1*draw),'Y'))
        if g<0:
            feed(p,s,g,guide,down,.24*active*(.5+.5*cos(cycle)))
        else:
            change = ease((seconds-.36)/.58)
            brake = .135+.057*change+.057*draw
            grip = guide+brake*down
            grip[0] += (.224-.224*change) + .029*active*(.5+.5*cos(cycle))**2
            feed(p,s,g,grip,down,1.-change+.69*active*(.5+.5*cos(cycle)))
    expression(p,o.name,phase,'lower_tablet')
    for s,g in LR:
        p.bone('globe'+s,angle(.98*g+.43*draw) @ angle(-6.13-2.45*lean,'X'))
    return atelier.garment(p,phase,idle=True).solve()


def animate(o,model):
    frames = []
    for sample in samples(o.k):
        p = forearm.fit(o.drape.fit(pose(o,sample)))
        if p.shortfall>.0001:
            raise ValueError(f'Gallery descent exceeds arm reach by {p.shortfall*1000:.1f} mm')
        frames.append(p.local())
    line = dict(start='rope',end='cord',radius=.002)
    model.animation('lower_tablet',SECONDS,frames,loop=False,hold=HOLD,socket='item',
                    props=['tablet'],line=line)

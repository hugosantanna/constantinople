"""Zoe hauls the weaver's folded letter from the street to the gallery.

Work in the gallery actor's local District frame. The guide drawn by the
host follows the higher hand as a single animated socket. Eight strokes
alternate sides. In each stroke the weighted length below the active hand
stays constant while the free hand passes outside the line to take over.
"""
from __future__ import annotations

from math import cos, exp, pi, sin, tau

import numpy as np
from scipy.interpolate import CubicHermiteSpline
from scipy.spatial.transform import Rotation

import charge
import descent
import forearm
from gltf import xyz
from kit import LR, Pose, angle, atelier, ease, motion, unit
import packet
from performance import beat, descendants, expression, torso
import post


SECONDS = 5.45
RATE = 40
RECEIVE = 1.
TOP = 4.35
RELEASE = 4.65
RADIUS = .00135
# Walk 1.102302 m out from Zoe and .134315 m to her right. The difference
# between the measured paving and the gallery is -0.482 - 2.819 metres.
SOURCE = np.array([-.134315,1.102302,-3.301])
START = SOURCE + post.SWAP @ post.PASS
KNOT = packet.knot()[[0,2,1]]
BEGIN = START+KNOT
UP = np.array([0.,0.,1.])
PULL = np.array([1.125,1.575,1.96,2.328,2.703,3.079,3.481,3.857,TOP])
# Total upward travel, then velocity at each change of hands. Do not let
# downward acceleration exceed gravity or the cord would slacken.
TRAVEL = np.array([0.,.382,.806,1.192,1.617,2.003,2.429,2.815,3.231])
SPEED = np.array([0.,.82,.73,.79,.68,.78,.89,.84,0.])
HEIGHT = CubicHermiteSpline(PULL,BEGIN[2]+TRAVEL,SPEED)
LOW = np.array([1.058,1.093,1.054,1.088,1.059,1.092,1.062,1.101])


def advance(a,b,t):
    return ease((t-a)/(b-a))


def mix(a,b,t):
    return a+(b-a)*t


def arc(a,b,f):
    """Shortest geodesic between arrays of orientation frames."""
    turn = Rotation.from_matrix(a.swapaxes(-1,-2)@b).as_rotvec()
    return a@Rotation.from_rotvec(turn*f).as_matrix()


def support(t):
    """Small horizontal shifts as successive hands take the strain."""
    run = advance(PULL[0],1.73,t)*(1.-advance(3.73,TOP,t))
    phase = tau*(t-PULL[0])/.777
    return BEGIN[:2]+run*np.array([.0081*sin(phase-.4),.0039*cos(phase*2.)])


def trajectory():
    """Integrate a light hanging load, shortening the line with each pull.

    The vertical coordinate follows the active finger. The tension per unit
    mass is g + y'', so its horizontal component restores the note toward
    the line below the guide. The knot is off centre. Gravity turns the
    letter over the first part of its flight with a little overshoot.
    """
    h = 1./(RATE*4)
    xy = BEGIN[:2].copy()
    velocity = np.zeros(2)
    for j in range(round(TOP*RATE)+1):
        t = j/RATE
        for sub in range(4):
            moment = t-(3-sub)*h
            if moment<=PULL[0]:
                continue
            tension = 9.81+HEIGHT(moment,2)
            if tension<0.:
                raise ValueError('The packet falls faster than gravity')
            force = (support(moment)-xy)*tension/(1.348-HEIGHT(moment))
            velocity += h*(force-1.2*velocity)
            xy += h*velocity
        z = HEIGHT(max(t,PULL[0]))
        knot = np.r_[xy,z]
        axis = unit(np.r_[support(t)-xy,1.348-z])
        elapsed = max(0.,t-PULL[0])
        turn = 1.-exp(-6.9*elapsed)*(cos(9.1*elapsed)+6.9/9.1*sin(9.1*elapsed))
        yaw = 7.2*sin(elapsed*6.5)*sin(pi*elapsed/(TOP-PULL[0]))
        hang = motion.vector_rotation(unit(KNOT),axis)
        twist = Rotation.from_rotvec(axis*np.deg2rad(yaw)).as_matrix()
        axes = twist@arc(np.eye(3),hang,turn)
        yield t,knot,axis,axes


def stroke(t,knot,axis):
    """Target the rising grip and the arc of the hand passing outside it."""
    i = max(0,np.searchsorted(PULL,t,side='right')-1)
    i = min(len(LOW)-1,i)
    side = 1 if i%2==0 else -1
    u = np.clip((t-PULL[i])/(PULL[i+1]-PULL[i]),0.,1.)
    z = LOW[i]+(knot[2]-BEGIN[2])-TRAVEL[i]
    begin = LOW[i-1]+TRAVEL[i]-TRAVEL[i-1] if i else 1.401
    end = LOW[i+1] if i+1<len(LOW) else 1.251
    # Rounded change of direction as the palm opens, circles out around
    # the other hand and then closes on the next part of the line.
    free = mix(begin,end,ease(u))+(PULL[i+1]-PULL[i])*u*(1.-u)*(
        SPEED[i]*(1.-u)-SPEED[i+1]*u)
    let_go = advance(.047,.419,u)
    out = beat(u,.048,.301,.708,.983)
    shift = .112*beat(u,.117,.453,.559,.944)
    if i==len(LOW)-1:
        shift,out = .135*advance(.132,.478,u),advance(.019,.26,u)
    def point(height):
        return knot+axis*((height-knot[2])/axis[2])
    a,b = point(z),point(free)
    b[0] -= side*shift
    b[1] -= .283*shift
    top = point(z+(free-z)*(1.-let_go))
    if t<PULL[0]:
        ready = advance(.19,1.054,t)
        a += (1.-ready)*np.array([.191,-.045,.139])
        b[2] += .005*sin(t*tau/1.125)
        top = b.copy()
    else:
        ready = 1.
    return top,{side:(a,1.-ready),-side:(b,out)}


def samples():
    for t,knot,axis,axes in trajectory():
        top,targets = stroke(t,knot,axis)
        at = knot-axes@KNOT
        yield t,top,targets,at,axes,axis
    for j in range(round(TOP*RATE)+1,round(SECONDS*RATE)+1):
        t = j/RATE
        slide = advance(TOP,4.605,t)
        down = mix(top,knot+.149*axis,slide)
        yield t,down,{-1:(down,advance(4.622,4.744,t)),1:targets[1]},at,axes,axis


def settle(o,t):
    p = Pose(o.rig)
    part = t/SECONDS
    final = advance(RELEASE,SECONDS,t)
    breath = sin(t*2.1)
    draw = beat(t,1.,1.39,4.18,4.42)*sin(tau*(t-PULL[0])/.777)
    yaw = 7.78+1.02*breath+1.76*draw
    bow = 15.84+.71*draw-.8*advance(4.09,4.59,t)
    shift = np.array([-.011+.006*draw,.006,-.031-.004*breath])
    glance = [4.71+1.23*draw,-34.72-1.71*draw+16.4*advance(3.82,4.51,t)]
    torso(p,mix(yaw,3.3,final),mix(bow,13.12,final),mix(1.69-.58*draw,1.26,final),
          mix(shift,np.array([.011,.013,-.025]),final),
          mix(np.asarray(glance),np.array([0.,-17.55]),final))
    charge.support(o,p,[.051,-.051,0.,0.,0.,0.],[.112,-.112])
    expression(p,o.name,part,'lift_letter')
    for s,g in LR:
        sweep = mix(10.6+g*draw,6.,final)
        rise = mix(6.2,1.91,final)
        p.bone('clavicle'+s,angle(g*sweep)@angle(-g*rise,'Y'))
        eye = (-16.2+4.36*advance(3.72,4.56,t))*(1.-final)
        p.bone('globe'+s,angle(1.21*g+.53*draw)@angle(eye,'X'))
    return p


def take(p,s,g,t,at,axes,point,axis,slip):
    """Slide clear of the moving line before closing on a folded edge."""
    left = g>0
    change = advance(4.024,4.279,t) if left else advance(4.659,5.047,t)
    if change<1.:
        # Swing the lower elbow just wide of the rail without displacing
        # the incoming thumb from the line at the start of a stroke.
        swivel = 6.+12.*(1.-advance(1.077,1.216,point[2])) if left else 6.
        descent.feed(p,s,g,point,-axis,slip,swivel)
        if change<=0.:
            return
    joints = descendants(p.rig,'upperarm'+s)
    old = p.R[joints].copy()
    loose = 1.-advance(4.421,4.594,t) if left else 1.-advance(5.092,5.28,t)
    away = 1.-advance(4.225,4.482,t) if left else 1.-advance(4.849,5.159,t)
    target = at+away*np.array([.092*g,-.018,.036])
    if not left:
        # The second hand approaches from above once the first has
        # turned the note upright. Avoid copying the hanging 60° roll.
        axes = arc(np.eye(3),axes,1.-away)
    post.clasp(p,s,g,target,axes,loose,-7.4*g)
    if change<1.:
        orientations = arc(old,p.R[joints],change)
        for j,r in zip(joints,orientations):
            p.bone(p.rig.names[j],r,world=True)


def pose(o,sample,reading):
    t,guide,targets,at,axes,axis = sample
    p = settle(o,t)
    j = p.rig.b['carry']
    turn = advance(RELEASE,5.111,t)
    draw = advance(RELEASE,SECONDS,t)
    at = mix(at,reading.J[j],draw)
    at[2] += .043*sin(pi*draw)
    axes = arc(axes,reading.R[j],turn)
    p.J[j],p.R[j],p.hold[j] = at,axes,True
    for s,g in LR:
        point,slip = targets[g]
        take(p,s,g,t,at,axes,point,axis,slip)
    return atelier.garment(p,t/SECONDS,idle=True).solve()


def animate(o,model):
    reading = post.show(o,0.)
    frames,anchors = [],[]
    for sample in samples():
        p = forearm.fit(o.drape.fit(pose(o,sample,reading)))
        if p.shortfall>1.e-6:
            raise ValueError(f'Gallery pull exceeds reach by {1000*p.shortfall:.1f} mm at {sample[0]:.3f}')
        frames.append(p.local())
        wrist = o.rig.b['hand_r']
        guide = sample[1]
        local = p.R[wrist].T@(guide-p.J[wrist])
        rest = descent.guide(o.rig)[1]
        anchors.append(xyz(mix(local,rest,advance(RELEASE,4.888,sample[0]))))
    line = dict(start='rope',end='cord',radius=RADIUS)
    model.animation('lift_letter',SECONDS,frames,loop=False,receive=RECEIVE,top=TOP,
                    release=RELEASE,hold=SECONDS,props=['letter'],socket='item',line=line,
                    source=post.mark(SOURCE,post.SWAP),transfer=post.mark(START,np.eye(3)),
                    pulls=PULL[:-1].tolist())
    # The tablet always uses the right hand. Animate its existing guide
    # only on this take, passing the end from palm to palm with no rig change.
    clip = model.doc['animations'][-1]
    node = next(i for i,n in enumerate(model.doc['nodes']) if n['name']=='rope')
    index = len(clip['samplers'])
    clip['samplers'].append(dict(input=clip['samplers'][0]['input'],
                                 output=model.accessor(anchors),interpolation='LINEAR'))
    clip['channels'].append(dict(sampler=index,target=dict(node=node,path='translation')))

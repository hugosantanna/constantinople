"""Original hand and shoulder animation for a private letter.

District coordinates during the solve are X left, Y forward and Z up. In
glTF the packet's seal side faces local +Z. Give it to the traveller with the
stitching towards them and to each reader with the stitching towards us.
"""
from __future__ import annotations

from math import cos, pi, sin, tau

import numpy as np
from scipy.interpolate import CubicHermiteSpline
from scipy.spatial.transform import Rotation

import charge
import forearm
from gltf import orientation, xyz
from kit import LR, Pose, angle, atelier, ease, unit
from performance import beat, expression, socket, torso
from presentation import curl, finger, reach


READERS = ('irene','zoe','stranger')
PLAYER = ('check_letter','pass_letter','drop_decoy')
# Duration, number of equal time intervals, presentation or release marker.
CLIPS = {'show_letter':(2.4,72,1.4),'check_letter':(2.,60,1.),
         'pass_letter':(1.88,94,1.),'drop_decoy':(1.08,54,.42)}
GRIP = [.049,.109,.046]
SWAP = angle(180.)
SPACING = 1.10
PASS = np.array([0.,SPACING/2.,1.223])


def pincers(g):
    """A thumb and index at the edge with room for the other three digits."""
    target = np.array([g*.042,0.,-.007])
    normal = np.array([-g,0.,0.])
    along = unit(np.array([-g*.53,.88,.093]))
    return target,normal,along


def slot(rig):
    """Rigidly attach the note to the right hand without changing the skin."""
    bone,_,rest = socket(rig,'_r')
    point,normal,along = pincers(-1.)
    outward = unit(normal-along*np.dot(normal,along))
    frame = np.column_stack((outward,along,np.cross(outward,along)))
    hand = frame @ (rest @ angle(18.,'X')).T
    wrist = point-frame @ np.array(GRIP)*rig.k
    return bone,-hand.T@wrist,hand.T@SWAP


def marker(p):
    bone,offset,basis = slot(p.rig)
    r = p.R[p.rig.b[bone]]
    return p.pos(bone)+r@offset,r@basis


def clasp(p,s,g,at,axes,loose,swivel,decoy=False,admit=0.):
    point,palm,along = pincers(g)
    target = at+axes@point
    frame,hand = reach(p,s,g,target,axes@palm,axes@along,GRIP,swivel)
    # The backs of the two folds are at different depths. Compensate
    # for the thicker offcut and for which face each reader pinches.
    reading = 'carry' in p.rig.b
    index = .00162 if reading else .00365 if decoy else .00279
    thumb = .00721 if reading else .00635 if decoy else .00573
    finger(p,s,hand,'index',target+axes@[g*.002,index+.021*loose+.016*admit,.002+.013*loose],
           axes@[g*.51,1.,.042],43.-18.*loose)
    finger(p,s,hand,'thumb',target+axes@[g*.001,-thumb-.016*loose,.001+.009*loose],
           axes@[-g*.43,-.32,.87],32.-6.*loose)
    for digit,start,bend,end,spread in (
            ('middle',22.,71.,142.,-.13),('ring',34.,91.,155.,.015),
            ('pinky',46.,114.,166.,.07)):
        curl(p,s,g,hand,frame,digit,[start-.55*start*loose,bend*(1.-.49*loose),
                                     end*(1.-.59*loose)],spread)


def spare(p,at,axes,away,open_hand):
    """Make room for the receiving hand. A separate arc avoids the other wrist."""
    target = np.array([.108,.321,.986])*p.rig.k
    start = (1.-away)*at+away*target
    start[0] += .056*sin(away*pi)
    goal = angle(-52.,'X')@angle(-27.)
    arc = Rotation.from_matrix(axes.T@goal).as_rotvec()
    turn = axes@Rotation.from_rotvec(arc*away).as_matrix()
    clasp(p,'_l',1,start,turn,open_hand,-7.4+13.3*away)


def show(o,t):
    p = Pose(o.rig)
    k = o.k
    u = tau*t
    above = o.name=='zoe'
    wary = o.name=='stranger'
    leave = ease((t-.125)/.246)
    lift = beat(t,.24,.537,.704,.987)
    glance = beat(t,.106,.359,.412,.627)
    shift = [.011+.009*sin(u),.013-.006*leave,-.023-.002*cos(u)]
    turn = 3.3-3.1*lift+.9*sin(u)+(5.3+13.3*leave-10.2*lift if wary else 0.)
    lean = 5.62+3.8*(1.-leave)+1.23*glance+3.7*above
    gaze = [1.26*sin(u)-2.13*glance+7.23*wary,-2.2-21.2*glance-1.45*cos(u)-13.9*above]
    torso(p,turn,lean,1.26+.72*glance,shift,gaze)
    charge.support(o,p,[.051,-.051,0.,0.,0.,0.],[.112,-.112])
    at = np.array([.006*sin(u+.2)-(.099-.084*lift)*wary,
                   .386+.052*lift,(1.128+.21*lift+.004*cos(u))*k])
    if above:
        at += [-.014,-.012,.089-.059*lift]
        leave = 1.
    at = leave*at+(1.-leave)*PASS
    yaw = 1.44*sin(u-.3)+wary*(18.8-10.4*lift)
    pitch = 4.-4.33*lift-13.1*above
    roll = 2.78*cos(u-.31)
    axes = angle(yaw*leave)@angle(pitch*leave,'X')@angle(roll*leave,'Y')
    node = o.rig.b['carry']
    p.J[node],p.R[node],p.hold[node] = at,axes,True
    for s,g in LR:
        p.bone('clavicle'+s,angle(g*(6.+3.13*lift))@angle(-g*(1.91+2.8*lift),'Y'))
    # Keep a small gap between the pads as the incoming edge slides
    # onto the thumb. The gallery reader already holds the packet.
    admit = 0. if above else 1.-ease(t*CLIPS['show_letter'][0]/.20)
    clasp(p,'_r',-1,at,axes,0.,7.4,admit=admit)
    away = 0. if above else 1.-ease((t-.183)/.173)
    spare(p,at,axes,away,0. if above else 1.-ease((t-.288)/.103))
    expression(p,o.name,t,'show_letter')
    for s,g in LR:
        p.bone('globe'+s,angle(1.21*g+2.3*g*glance)@angle(-13.7*glance,'X'))
    return atelier.garment(p,t,idle=True).solve()


# Time, X, depth, height, then the velocities of the packet centre. These
# are metres and seconds. The host takes over at the fifth knot.
CAST = np.array([
    [0.,-.106,.318,1.139,0.,0.,0.],
    [.119,-.176,.312,1.088,-.77,-.26,-.81],
    [.257,-.242,.246,.997,0.,0.,0.],
    [.334,-.212,.316,1.029,.72,2.06,.84],
    [.42,-.135,.567,1.162,.54,3.73,1.79],
    [.486,-.11,.675,1.265,0.,0.,.62],
    [.61,-.145,.625,1.244,-.46,-.87,-.67],
    [.86,-.198,.356,1.067,.14,-.62,-.46],
    [1.08,-.173,.314,1.045,0.,0.,0.]])
FLICK = CubicHermiteSpline(CAST[:,0],CAST[:,1:4],CAST[:,4:7])


def traveller(o,name,t):
    p = Pose(o.rig)
    k = o.k
    u = tau*t
    seconds = t*CLIPS[name][0]
    passing = name=='pass_letter'
    decoy = name=='drop_decoy'
    reading = name=='check_letter'
    lift = beat(t,.016,.414,.672,.982)
    glance = beat(t,.071,.281,.647,.936) if reading else 1.-ease(t/.295)
    high = beat(seconds,.009,.268,.291,.576) if decoy else 0.
    release = beat(seconds,.28,.461,.592,.944) if decoy else 0.
    push = beat(seconds,.186,.927,1.1,1.81) if passing else release
    turn = -3.12+1.63*sin(u)-8.43*high+13.8*push
    lean = 3.62+2.38*lift+3.19*push+1.86*glance
    shift = [-.012+.009*sin(u)+.019*push,.002+.032*push,-.024-.003*cos(u)-.025*high]
    gaze = [2.38+2.21*sin(u)+1.6*glance,-1.27-23.1*glance-1.7*sin(2.*u)]
    torso(p,turn,lean,1.43-.56*push,shift,gaze)
    charge.support(o,p,[.067,-.067,0.,0.,0.,-7.3*release],[.119,-.119])
    for s,g in LR:
        p.bone('clavicle'+s,angle(g*(6.+2.9*lift+3.1*push))@angle(-g*(1.36+2.8*lift),'Y'))
    at = np.array([-.049+.054*lift+.013*sin(u-.6),.36+.066*lift,
                   (1.085+.237*lift+.005*cos(u))*k])
    yaw,pitch,roll = -3.7+5.8*sin(u-.41),-22.6+10.*lift,2.3+3.86*cos(u+.53)
    away,open_hand,loose = 0.,0.,0.
    if passing:
        at = (1.-push)*at+push*PASS
        yaw,pitch,roll = (v*(1.-push) for v in (yaw,pitch,roll))
        away = ease((seconds-.181)/.362)
        open_hand = ease((seconds-.062)/.224)
        loose = ease((seconds-1.01)/.128)
        pull = ease((seconds-1.046)/.322)
        at[0] -= .103*pull
        yaw += 21.*pull
        pitch -= 23.5*pull
    if decoy:
        at = FLICK(seconds)*[k,k,k]
        yaw,pitch,roll = 16.11+12.1*high,-31.5-24.1*high-12.2*release,5.3-18.6*release
        away,open_hand = 1.,.63
        loose = ease((seconds-.408)/.067)
    axes = angle(yaw)@angle(pitch,'X')@angle(roll,'Y')
    clasp(p,'_r',-1,at,axes,loose,7.4+7.*high,decoy)
    spare(p,at,axes if not decoy else angle(1.6*sin(u)),away,open_hand)
    expression(p,o.name,t,name)
    for s,g in LR:
        p.bone('globe'+s,angle(1.13*g+2.3*g*glance)@angle(-14.11*glance,'X'))
    return atelier.garment(p,t,idle=True).solve()


def mount(p,name,t,k):
    """One rigid motion for both shoulders. Keep the reading space central."""
    middle = .5*(p.pos('upperarm_r')+p.pos('upperarm_l'))
    pitch = 23.4
    x,y,z = 0.,-.042,-.112
    if name=='check_letter':
        close = beat(t,.143,.447,.688,.884)
        y -= .084*close
        z += .014*close
    if name=='pass_letter':
        pitch = 25.1
    if name=='drop_decoy':
        pitch = 21.2
        y,z = .044,-.095
    return middle,angle(pitch,'X'),k*np.array([x,y,z])


def mark(at,axes):
    return dict(position=xyz(at).round(7).tolist(),rotation=orientation(axes).round(7).tolist())


def clips(o,model,hands):
    player = o.name=='player'
    if not player and o.name not in READERS:
        return
    for name in PLAYER if player else ('show_letter',):
        duration,steps,cue = CLIPS[name]
        frames,views = [],[]
        decoy = name=='drop_decoy'
        options = dict(loop=False,props=['decoy' if decoy else 'letter'],socket='item')
        for i in range(steps+1):
            phase = i/steps
            pose = traveller(o,name,phase) if player else show(o,phase)
            p = forearm.fit(o.drape.fit(pose))
            if p.shortfall>1.e-6:
                raise ValueError(f'{o.name} {name} exceeds reach by {1000*p.shortfall:.1f} mm at {i}')
            frames.append(p.local())
            if player:
                views.append(hands.sample(name,phase,p,frames[-1]))
            if player and i==round(cue/duration*steps):
                at,axes = marker(p)
                if decoy:
                    velocity = xyz(FLICK(cue,1))*o.k
                    pivot,turn,offset = mount(p,name,phase,o.k)
                    options.update(release=cue,launch=dict(**mark(at,axes),
                                   velocity=velocity.round(7).tolist()),
                                   viewLaunch=mark(offset+turn@(at-pivot),turn@axes))
                elif name=='pass_letter':
                    options.update(contact=cue,transfer=mark(at,axes),spacing=SPACING)
        if not decoy:
            options['hold'] = cue
        if name=='show_letter' and o.name!='zoe':
            options.update(receive=.20,spacing=SPACING)
        model.animation(name,duration,frames,**options)
        if player:
            hands.model.animation(name,duration,views,**options)

"""Author a two-hand performance against a rigid, full-size prop.

A common control drives the held article. Arm reach and finger bends are
solved in its moving frame. All work is done at build time in District
coordinates, where the audience is in +Y and the ground normal is +Z.
"""
from __future__ import annotations

from math import cos, radians, sin, tau

import numpy as np

from drape import reserve
import forearm
from kit import LR, Pose, angle, atelier, motion, unit
from performance import arm, beat, expression, socket, torso

REPERTOIRE = {
    'anna': ('show_loaf','show_tape'),
    'irene': ('show_tape','show_tablet','show_board'),
    'leon': ('show_tape',),
    'zoe': ('show_tablet','show_board'),
    'stranger': ('show_tape',),
}
PROPS = {
    'show_loaf': ['loaf'],
    'show_tape': ['selvedge_a','selvedge_b','selvedge'],
    'show_tablet': ['tablet'],
    'show_board': ['board'],
}
SECONDS = {'show_loaf':2.4,'show_tape':2.2,'show_tablet':2.6,'show_board':2.8}


def equip(o, slots):
    """Give the object its own animation channel and an identity socket."""
    from weigh import TAKES
    if o.name not in REPERTOIRE and o.name not in TAKES:
        return
    rest = o.k*np.array([[0.,.328,1.117]])
    reserve(o,['carry'],rest,'spine_03')
    slots['item'] = ('carry',np.zeros(3),np.eye(3))
    if o.name == 'zoe':
        from descent import guide
        slots['rope'] = guide(o.rig)


def reach(p,s,g,target,normal,along,offset,swivel=0.):
    """Place a point in the hand on a prop without stretching either arm.

    Hand coordinates measure depth into the palm, distance up the middle
    finger and displacement toward the thumb on a standard-height actor.
    """
    _,anchor,rest = socket(p.rig,s)
    lengthwise = unit(along)
    outward = -g*unit(normal-lengthwise*np.dot(normal,lengthwise))
    frame = np.column_stack((outward,lengthwise,np.cross(outward,lengthwise)))
    hand = frame @ (rest @ angle(18.,'X')).T
    wrist = target-frame @ (np.array(offset)*[-g,1.,1.])*p.rig.k
    arm(p,s,g,wrist+hand@anchor,hand@rest,close=0.,swivel=swivel)
    return frame,hand


def finger(p,s,hand,digit,target,pole,flex=40.):
    """Match a fingertip by closing three links over a moving contact point.

    The second joint's target follows the selected flex of the last joint.
    Keep the end of the last bone on a reachable sphere at full extension.
    """
    human = p.rig.a
    keys = [f'{digit}_0{j}{s}' for j in (1,2,3)]
    segments = [human.joint(key,True)-human.joint(key) for key in keys]
    a,b,c = np.linalg.norm(segments,axis=1)
    start = p.pos(keys[0])
    reach = np.linalg.norm(target-start)
    if reach > a+b+c-.0001:
        target = start+unit(target-start)*(a+b+c-.0001)
    span = np.sqrt(b*b+c*c+2*b*c*cos(radians(flex)))
    span = np.clip(span,reach-a+.0001,min(b+c,reach+a-.0001))
    first = motion.twobone(start,target,pole,a,span)
    second = motion.twobone(first,target,pole,b,c)
    for key,source,direction in zip(keys,segments,(first-start,second-first,target-second)):
        p.bone(key,hand @ motion.vector_rotation(source,hand.T@direction),world=True)


def curl(p,s,g,hand,frame,digit,angles,spread=0.):
    for i,degrees in enumerate(angles,1):
        key = f'{digit}_0{i}{s}'
        source = p.rig.a.joint(key,True)-p.rig.a.joint(key)
        theta = radians(degrees)
        vector = frame @ [-g*sin(theta),cos(theta),spread]
        p.bone(key,hand @ motion.vector_rotation(source,hand.T@vector),world=True)


def pinch(p,s,g,at,axes,lift,tablet=False):
    """Catch a selvedge at its torn edge or clasp the outer rail of a leaf."""
    k = p.rig.k
    width = .109 if tablet else .098
    depth = .013 if tablet else .0
    local = np.array([g*width,depth,-.032 if tablet else .0])
    point = at+axes@local
    palm = axes@[-g,0.,0.]
    extension = axes@[-g*.37,.945,-.16+.31*lift]
    frame,hand = reach(p,s,g,point,palm,extension,[.049,.109,.046],swivel=-g*8.)
    front = (.015 if g<0 else .008) if tablet else .00225-.008*(k-.95)
    rear = .0125 if tablet else .0032+.00094*g
    # Index in front, thumb behind. The left rail carries a stylus.
    finger(p,s,hand,'index',point+axes@[.002*g,front,.001],
           axes@[.54*g,1.,.034],44.)
    finger(p,s,hand,'thumb',point+axes@[0.,-rear,.0],
           axes@[-.48*g,-.31,.87],31.)
    if tablet:
        for digit,x,y,z in (('middle',.092,.016,-.054),('ring',.098,.017,-.075),('pinky',.108,.011,-.094)):
            finger(p,s,hand,digit,at+axes@[x*g,y,z],axes@[.26*g,1.,-.08],48.)
    else:
        curl(p,s,g,hand,frame,'middle',[28.,84.,137.],-.12)
        curl(p,s,g,hand,frame,'ring',[36.,103.,156.],.027)
        curl(p,s,g,hand,frame,'pinky',[43.,120.,167.],.08)


def support(p,s,g,at,axes,board=False):
    """Balance the tray or a round loaf on the fingers and steady the rim."""
    surface = axes@angle(-90.,'X') if board else axes
    target = at+surface@[g*(.285 if board else .107),-.004,-.030 if board else .003]
    palm = surface@[-(.02 if board else .23)*g,0.,1.]
    extension = surface@[-.27*g,.94,.035 if board else .026]
    depth = .0235 if board else .024
    frame,hand = reach(p,s,g,target,palm,extension,[depth,.105,.023],swivel=g*9.)
    for digit,board_start,loaf_start,spread in (('index',2.,4.,.09),('middle',5.3,6.,0.),
                                               ('ring',7.1,10.,-.079),('pinky',8.4,15.,-.17)):
        start = board_start if board else loaf_start
        curl(p,s,g,hand,frame,digit,[start,start+4.,start+10.],spread)
    edge = [.311*g,-.058,.028] if board else [.147*g,-.04,.051]
    finger(p,s,hand,'thumb',at+surface@edge,surface@[g,-.08,.26],33.)


def anchor(name,t,k,lift,side):
    """A slow turn toward the listener, followed by a moment of stillness."""
    duration = SECONDS[name]
    sway = .006*sin(tau*t)+.002*sin(3.82*duration*t)
    high = .005*cos(tau*t+.69)
    yaw = side*(5.7-5.1*lift)+sway*220.
    roll = side*1.86+1.17*sin(tau*t)
    if name=='show_board':
        # Leave enough room for the full back edge, including short actors.
        depth,height,pitch = .452+.049*lift,1.132+.103*lift,86.-4.*lift
        yaw,roll = yaw*.32,roll*.19
    elif name=='show_loaf':
        depth,height,pitch = .363+.122*lift,1.052+.134*lift,-3.-8.*lift
    elif name=='show_tablet':
        depth,height,pitch = .334+.117*lift,1.139+.178*lift,9.+4.*lift
    else:
        depth,height,pitch = .349+.12*lift,1.105+.193*lift,16.-8.*lift
    centre = np.array([side*.012+sway,depth,k*(height+high)])
    return centre, angle(yaw)@angle(roll,'Y')@angle(pitch,'X')


def pose(o,name,t):
    """Start and end already holding the object. Keep its real dimensions."""
    k = o.k
    p = Pose(o.rig)
    side = -1. if o.name=='anna' else 1.
    u = tau*t
    lift = beat(t,.025,.438,.622,.987)
    glance = 1.-beat(t,.19,.459,.756,.971)
    turn = side*(5.15-5.5*lift+1.06*sin(u))
    lean = 3.1+3.84*lift+.46*sin(u)+1.74*(o.name=='irene')
    shift = [side*(.018-.011*lift), .002+.011*lift, -.022-.004*cos(u)]
    gaze = [side*(2.8-3.22*lift),-.49-23.*glance-1.47*sin(2*u)]
    if o.name == 'zoe':
        lean += 5.26-.92*lift
        shift[1] -= .016
        gaze[1] -= 12.7-3.15*glance
    if o.name == 'stranger':
        turn += 22.1-14.5*lift
        gaze[0] += 26.7-22.7*lift
        gaze[1] -= 4.2
    torso(p,turn,lean,side*(1.7-1.22*lift),shift,gaze)
    at,axes = anchor(name,t,k,lift,side)
    if o.name == 'zoe':
        # Clear the actual gallery handrail with the back edge of the tray.
        at[2] += .056-.018*lift
        if name == 'show_tablet':
            axes = axes @ angle(-14.,'X')
            at[2] -= .06*lift
            at[0] -= .038*lift
    if o.name == 'stranger':
        at[0] -= .113-.088*lift
        axes = angle(23.-11.*lift) @ axes
    node = p.rig.b['carry']
    p.J[node],p.R[node],p.hold[node] = at,axes,True
    for s,g in LR:
        p.bone('clavicle'+s,angle(g*(5.6+3.9*lift)) @ angle(-g*(1.4+3.04*lift),'Y'))
        if name in ('show_loaf','show_board'):
            support(p,s,g,at,axes,name=='show_board')
        else:
            pinch(p,s,g,at,axes,lift,name=='show_tablet')
    expression(p,o.name,t,name)
    for s,g in LR:
        p.bone('globe'+s,angle(1.25*g-3.2*g*glance)@angle(-7.3*glance,'X'))
    return atelier.garment(p,t,idle=True).solve()


def clips(o,model):
    for name in REPERTOIRE.get(o.name,()):
        duration = SECONDS[name]
        steps = round(duration*30)
        frames = []
        error = 0.
        for i in range(steps+1):
            p = pose(o,name,i/steps)
            frames.append(forearm.fit(o.drape.fit(p)).local())
            error = max(error,p.shortfall)
        if error>1.e-6:
            raise ValueError(f'{o.name} {name} exceeds arm reach by {error*1000:.1f} mm')
        model.animation(name,duration,frames,loop=False,hold=duration*.5,socket='item',props=PROPS[name])
    if o.name == 'zoe':
        from descent import animate
        animate(o,model)
    from weigh import clips as weigh
    weigh(o,model)

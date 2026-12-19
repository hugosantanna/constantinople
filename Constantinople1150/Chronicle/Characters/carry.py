"""Right-hand basket transport, counter pickup and gallery handoff.

Lengths are metres. In these patterns X points to the traveller's left,
Y forward and Z up. A carry grip uses the same 32 mm diameter as the staff.
The runtime lets the basket swing about that axis under gravity.
"""
from __future__ import annotations

from math import cos, sin, tau

import numpy as np
from scipy.interpolate import PchipInterpolator

from kit import Pose, angle, atelier, ease, visitor
import forearm
import performance as motion


CLIPS = {'carry': motion.Clip(4.84,120,True),
         'carry_walk': motion.COMMON['walk'],
         'carry_run': motion.COMMON['run'],
         'carry_pick': motion.Clip(2.04,102,False,.80),
         'carry_pass': motion.Clip(2.24,112,False,1.32)}
# Grip centre, bearing, pitch, roll, elbow swivel, collar sweep and rise,
# chest yaw, lean, lateral incline, pelvis displacement, gaze and closure.
CARRY = (-.425,.121,.851, 1.,-1.,40.,-34., -1.,-3., -3.,2.4,1.4, .014,.005,-.022,-2.,1.)
EMPTY = (-.298,.087,.829, 2.,-5.,23.,-4., -3.,-1., -4.,1.8,.5, .013,.005,-.021,-4.,.25)
COUNTER = (-.310,.550,1.057, 24.,0.,15.,63., -11.,4., -8.,9.,-2., .007,.021,-.035,-24.,1.)
OFFER = (-.275,.600,1.274, 32.,8.,42.,66., -13.,14., 6.,6.,-3., .004,.013,-.027,-2.,1.)
PICK = [
    (0.,*EMPTY),
    (.15,-.318,.119,.857, 6.,-3.,24.,3., -5.,0., -5.,3.7,-.1, .01,.007,-.023,-16.,.20),
    (.36,-.351,.312,1.024, 14.,1.,23.,36., -9.,3., -7.,7.1,-1.3, .006,.018,-.029,-26.,.15),
    (.56,-.331,.496,1.143, 22.,3.,21.,61., -11.,6., -8.,8.2,-2., .005,.021,-.032,-26.,.08),
    (.72,-.310,.550,1.067, 24.,0.,15.,63., -11.,4., -8.,9.,-2., .007,.021,-.035,-24.,.36),
    (.80,*COUNTER),(.94,*COUNTER),
    (1.12,-.341,.494,1.164, 21.,3.,24.,63., -12.,8., -6.,7.,-1.7, .006,.014,-.028,-21.,1.),
    (1.35,-.425,.241,1.133, 11.,1.,26.,41., -8.,4., -4.,4.,-.5, .01,.008,-.021,-17.,1.),
    (1.53,-.450,.100,1.068, 4.,-2.,43.,10., -6.,0., -3.,2.,1., .014,.005,-.019,-13.,1.),
    (1.83,-.432,.089,.875, 1.,-2.,41.,-24., -3.,-3., -3.,2.,1.6, .016,.005,-.023,-6.,1.),
    (2.04,*CARRY),
]
PASS = [
    (0.,*CARRY),
    (.18,-.436,.103,.883, 2.,-2.,41.,-22., -3.,-2., -5.,3.,2., .018,.004,-.029,-10.,1.),
    (.42,-.446,.149,1.06, 9.,1.,42.,12., -9.,2., -7.,4.,1., .009,.006,-.019,-13.,1.),
    (.68,-.419,.384,1.186, 19.,5.,29.,59., -13.,11., -3.,5.,-2., .001,.013,-.021,-8.,1.),
    (.94,*OFFER),(1.32,*OFFER),
    (1.44,-.275,.600,1.290, 32.,8.,42.,66., -13.,14., 6.,6.,-3., .004,.013,-.027,-1.,.22),
    (1.60,-.291,.507,1.307, 28.,8.,37.,66., -13.,13., 5.,4.3,-2., .01,.014,-.023,-5.,.05),
    (1.84,-.374,.258,1.131, 18.,4.,30.,41., -10.,8., -1.,2.7,-.2, .011,.008,-.019,-6.,.16),
    (2.08,-.334,.089,.867, 4.,-3.,25.,4., -5.,1., -5.,2.2,.4, .014,.005,-.02,-4.,.22),
    (2.24,*EMPTY),
]
PATH = {k:PchipInterpolator(a[:,0],a[:,1:],axis=0) for k,a in
        (('carry_pick',np.array(PICK)),('carry_pass',np.array(PASS)))}


def reach(p,point,hand):
    """Keep the fixed counter height when a revised body has a shorter reach."""
    a = p.rig.a
    shoulder = p.pos('upperarm_r')
    _,offset,rest = motion.socket(p.rig,'_r')
    target = point-hand @ rest.T @ offset
    length = sum(np.linalg.norm(a.joint(name)-a.joint('lowerarm_r'))
                 for name in ('hand_r','upperarm_r'))-.006
    delta = target-shoulder
    maximum = np.sqrt(max(length*length-delta[2]**2,.001))
    distance = np.linalg.norm(delta[:2])
    if distance>maximum:
        point[:2] += delta[:2]*(maximum/distance-1.)
    return point


def pose(o,key,t):
    """Anchor the feet before solving the right shoulder against the load."""
    cue = CLIPS[key]
    u = tau*t
    walking = key.endswith(('walk','run'))
    if key in PATH:
        fields = PATH[key](t*cue.duration)
    else:
        fields = np.array(CARRY)
        fields += sin(u)*np.array([-.003,.004,.003,.31,.31,.72,1.6,.37,.41,
                                  1.12,.7,.54,.006,.001,.001,-1.33,0.])
    x,y,z,bearing,pitch,roll,swivel,sweep,rise,yaw,lean,tilt,dx,dy,dz,look,grip = fields
    scale = o.a.height/1.71-1.
    counter = motion.beat(t,.08,.28,.56,.72) if key=='carry_pick' else 0.
    giving = motion.beat(t,.15,.39,.68,.86) if key=='carry_pass' else 0.
    lean += counter*scale*14.-giving*scale*19.
    if walking:
        run = key.endswith('run')
        p = motion.locomotion(o,'run' if run else 'walk',t)
        # A bent elbow limits the travelling arc. A short lag keeps its
        # reversals out of step with the free arm and the moving shoulder.
        swing = cos(u-.36)
        bounce = cos(2.*u-(1.20 if run else .38))
        x = -.425+.005*sin(u-.21)
        y = .136+(.074 if run else .061)*swing
        z = .862-(.031 if run else .019)*bounce
        bearing = 1.+2.4*swing
        pitch = -1.+2.1*sin(u)
        roll = 38.+4.2*sin(u-.27)+2.3*swing
        swivel = -30.+4.1*swing
        sweep = -1.8-4.2*swing
        rise = -1.3-1.6*bounce+1.1*sin(u-.32)
    else:
        p = Pose(o.rig)
        motion.torso(p,yaw,lean,tilt,[dx,dy,dz],(.7*yaw,look))
        p.arm('_l',1,-8.+1.1*sin(u)-.35*lean,24.+.69*lean,16.5,6.,roll=4.,curl=24.,wrist=-3.)
        motion.expression(p,o.name,t,key)
    p.bone('clavicle_r',angle(sweep)@angle(rise,'Y'))
    p.bone('upperarm_r')
    hand = angle(-bearing)@angle(pitch-90.,'X')@angle(roll)
    x *= 1.+.51*max(0.,scale)*(1.-counter)
    y *= 1.+scale*(.7+giving*.36)*(1.-counter)
    # Keep the foot over the counter until its forward edge clears the table.
    # A short arm has to draw the basket closer before lowering it.
    clearance = motion.beat(t,.08,.28,.64,.765) if key=='carry_pick' and scale<0. else counter
    z *= 1.+scale*(.88-giving*.53)*(1.-clearance)
    target = reach(p,np.array([x,y,z]),hand)
    motion.arm(p,'_r',-1,target,hand,close=grip,swivel=swivel)
    if not walking:
        atelier.garment(p,t,idle=True)
    return motion.shoulder_motion(p.solve(),'ready')


def mount(p,k):
    """A rigid camera mount preserves every wrist, finger and shaft angle."""
    shoulder = p.pos('upperarm_r')
    held,basis = motion.held(p)
    d = (held-shoulder)/k
    lifted = ease((d[1]-.09)/.40)
    arc = np.clip((d[1]-.085)/.117,-1.,1.)
    target = (angle(-66.+4.*lifted+2.9*arc) @ angle(-92.+7.*lifted+1.6*arc,'X')
              @ angle(113.-5.*lifted+3.*arc))
    turn = target @ basis.T
    anchor = np.array([-.331+.064*lifted, .557+.047*lifted, -.184+.067*lifted])
    anchor += .28*(held/k-[-.425,.121,.851]-lifted*np.array([.124,.435,.291]))
    offset = (anchor-turn@d)*k
    return turn,offset


def clips(o,spec,model,hands):
    if o.name!='player':
        return
    for key,cue in CLIPS.items():
        world,view = [],[]
        seconds = cue.duration
        options = dict(loop=cue.loop,grip='basket',socket='grip_r')
        if key.endswith(('walk','run')):
            run = key.endswith('run')
            length = (visitor.RUN if run else visitor.WALK)*o.k
            seconds = round(seconds/spec['gait'],6)
            options.update(stride=round(length,6),speed=round(length/seconds,6),
                           support=.317 if run else .58)
        if cue.contact:
            options['contact'] = cue.contact
        if key=='carry_pass':
            options['hold'] = 1.12
        for i in range(cue.steps+1):
            t = i/cue.steps
            p = forearm.fit(o.drape.fit(pose(o,key,t)))
            if getattr(p,'shortfall',0.)>.00001:
                raise ValueError(f'{key} frame {i} exceeds reach by {1000*p.shortfall:.2f} mm')
            if cue.contact and i==round(cue.contact/seconds*cue.steps):
                anchor,basis = motion.held(p)
                options['basket'] = dict(point=anchor[[0,2,1]].round(6).tolist(),
                                          axis=basis[[0,2,1],2].round(6).tolist(),
                                          takes=key=='carry_pick')
            world.append(p.local())
            view.append(hands.sample(key,t,p,world[-1]))
        if cue.loop and not np.allclose(world[0],world[-1],atol=.0001):
            raise ValueError('Unclosed basket loop '+key)
        model.animation(key,seconds,world,**options)
        hands.model.animation(key,seconds,view,**options)

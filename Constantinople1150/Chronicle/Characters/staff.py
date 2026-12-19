"""Two hands on one full-size walking staff.

Each take animates one rigid shaft. The leading right hand moves the point
while the trailing left hand turns the butt. The gap stays in metres, even
when a taller actor uses the same take. All poses are root-free.
"""
from __future__ import annotations

from math import cos, sin, tau

import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation

import forearm
from kit import Pose, angle, atelier, ease, visitor
import performance as motion

SEPARATION = .255
PREFIX = 'staff_'

# Seconds, right grip XYZ, bearing, pitch, R roll and elbow swivel, L roll
# and elbow swivel, torso turn and lean, pelvic shift XYZ, all in District
# coordinates. Clamp the staff's butt outside the torso before extending.
READY = (-.078,.512,1.287, -45.,50., -78.,6., -3.,-29., 4.,5., 0.,.018,-.061)
GUARD = (-.160,.581,1.301, -67.,41., -92.,4., -36.,-31., -6.,9., 0.,.016,-.097)
RETURN = (-.048,.655,1.16, 4.,36., -34.,42., 40.,-34., -14.,9., .013,.037,-.072)
PATHS = {
    'attack': [
        (0.,*READY),
        (.15, -.197,.392,1.329, -79.,45., -108.,2., -40.,-30., 16.,2., -.051,-.026,-.068),
        (.227, -.194,.548,1.209, -44.,31., -71.,23., 4.,-45., 0.,6., -.023,.007,-.061),
        (.276, -.158,.691,1.168, -13.,26., -39.,41., 30.,-43., -15.,8., -.014,.027,-.063),
        (.32, -.116,.698,1.119, 8.,9., -19.,57., 46.,-36., -21.,9., -.007,.033,-.071),
        (.42, .024,.665,.978, 28.,-3., -4.,83., 51.,-28., -29.,16., .021,.071,-.105),
        (.571,*RETURN),
        (.72,*READY),
    ],
    'heavy': [
        (0.,*READY),
        (.139, -.192,.391,1.285, -63.,56., -91.,8., -19.,-26., 14.,4., -.038,-.023,-.107),
        (.311, -.165,.309,1.531, -47.,89., -65.,4., -1.,-21., 21.,-4., -.068,-.054,-.103),
        (.442, -.113,.338,1.634, -41.,103., -63.,7., 4.,-25., 18.,-1., -.052,-.037,-.079),
        (.525, .02,.60,1.458, -23.,60., -70.,34., 15.,-36., -7.,9., -.010,.04,-.074),
        (.60, .126,.645,1.101, -11.,7., -39.,48., 21.,-52., -21.,9., -.007,.033,-.071),
        (.739, .211,.658,.875, -11.,-2., -46.,36., 32.,-58., -33.,24., .033,.095,-.153),
        (.836, .187,.650,.908, -14.,1., -53.,34., 29.,-55., -31.,21., .024,.088,-.143),
        (.949, .117,.669,1.108, -17.,28., -61.,28., 21.,-44., -23.,14., .018,.055,-.104),
        (1.053, .025,.561,1.234, -28.,48., -74.,21., 9.,-33., -12.,10., .011,.024,-.078),
        (1.23,*READY),
    ],
    'dodge': [
        (0.,*READY),
        (.137, -.175,.433,1.138, -53.,45., -87.,9., -18.,-31., 8.,17., -.086,-.051,-.184),
        (.245, -.231,.417,1.061, -60.,48., -91.,11., -20.,-29., 11.,25., -.106,-.098,-.221),
        (.385, -.16,.457,1.181, -53.,44., -85.,8., -12.,-31., -3.,16., -.056,-.051,-.122),
        (.54,*READY),
    ],
    'hit': [
        (0.,*READY),
        (.062, -.154,.365,1.284, -59.,45., -88.,6., -17.,-31., 13.,-7., -.048,-.061,-.081),
        (.127, -.185,.378,1.211, -58.,39., -91.,10., -14.,-35., 14.,-5., -.061,-.069,-.097),
        (.27,*READY),
    ],
    'yield': [
        (0.,*READY),
        (.22, -.131,.457,1.159, -58.,39., -91.,10., -14.,-35., -6.,9., -.015,-.025,-.075),
        (.45, -.182,.469,1.125, -59.,32., -90.,15., -7.,-35., -2.,12., .014,.010,-.097),
    ],
}
CURVES = {key:PchipInterpolator(a[:,0],a[:,1:],axis=0)
          for key,values in PATHS.items() for a in (np.asarray(values),)}


def crossfade(a, b, t):
    """Let the hands open after release, keeping rotations parent-relative."""
    if t<=0.:
        return a
    if t>=1.:
        return b
    left,right = a.local(),b.local()
    q,r = left[:,:4],right[:,:4]
    r = np.where(np.sum(q*r,axis=1,keepdims=True)<0.,-r,r)
    rot = Rotation.from_quat((1.-t)*q+t*r).as_matrix()
    offsets = .01*((1.-t)*left[:,4:]+t*right[:,4:])
    p = Pose(a.rig)
    p.J[0],p.R[0] = offsets[0],rot[0]
    for j in range(1,len(offsets)):
        parent = p.rig.P[j]
        p.J[j] = p.J[parent]+p.R[parent]@offsets[j]
        p.R[j] = p.R[parent]@rot[j]
    p.hold[:] = True
    return p


def pose(o, name, t, spec):
    """Solve both arms after placing the feet, chest and shoulder blades."""
    cue = motion.DUEL[name]
    release = name=='yield' and t*cue.duration>cue.contact
    phase = cue.contact/cue.duration if release else t
    u = tau*phase
    walking = name.startswith('armed_')
    if name in CURVES:
        path = CURVES[name](phase*cue.duration)
    else:
        rest = np.array(GUARD if name=='guard' else READY)
        path = rest+sin(u)*np.array([.006,.008,.009,1.3,1.5,1.,1.1,1.,.8,1.1,1.2,.004,.002,.005])
    x,y,z,bearing,pitch,roll_r,swivel_r,roll_l,swivel_l,yaw,lean,dx,dy,dz = path
    if name=='attack':
        # Pass the butt outside the padded travelling kit before extending.
        # Turn back onto the original line by the end of the follow-through.
        seconds = phase*cue.duration
        sweep = motion.beat(seconds,.203,.274,.287,.361)
        x -= .021*sweep
        y += .003*motion.beat(seconds,.198,.264,.552,.602)
        bearing += 2.2*sweep
    if walking:
        p = motion.locomotion(o,name,phase)
    else:
        p = Pose(o.rig)
        duck = motion.beat(phase,.018,.27,.58,.967) if name=='dodge' else 0.
        hurt = motion.beat(phase,.012,.262,.44,.872) if name=='hit' else 0.
        lift = motion.beat(phase,.047,.219,.343,.573) if name in ('attack','heavy') else 0.
        motion.torso(p,yaw,lean,-7.*duck+3.*hurt,[dx,dy,dz],(2.*hurt,-3.-4.*lift+5.*hurt),.165,.159)
        motion.expression(p,o.name,phase,name)
    for s,g in (('_r',-1.),('_l',1.)):
        p.bone('clavicle'+s,angle(g*7.)@angle(-g*5.,'Y'))
        p.bone('upperarm'+s)
    if walking:
        middle = (p.pos('upperarm_l')+p.pos('upperarm_r'))*.5
        gain = 1. if name=='armed_run' else .56
        swing = gain*sin(u)
        bounce = gain*cos(2*u-.21)
        anchor = middle+o.k*np.array([-.074+.028*swing,.453+.012*bounce,-.071-.021*bounce])
        bearing += 7.1*swing
        pitch += 6.2*bounce
    else:
        anchor = np.array([x,y,z])*o.k
    shaft = angle(-bearing)@angle(pitch-90.,'X')
    motion.arm(p,'_r',-1,anchor,shaft@angle(roll_r),swivel=swivel_r)
    motion.arm(p,'_l',1,anchor-SEPARATION*shaft[:,2],shaft@angle(roll_l),swivel=swivel_l)
    if not walking:
        atelier.garment(p,phase,idle=True)
    p.solve()
    if release:
        mix = ease((t*cue.duration-cue.contact)/.276)
        return crossfade(p,motion.pose(o,name,t,spec),mix)
    return p


def clips(o,spec,model,hands=None):
    if o.name not in motion.FIGHTERS:
        return
    for name,cue in motion.DUEL.items():
        key = PREFIX+name
        frames,view = [],[]
        duration = cue.duration
        options = dict(loop=cue.loop,grip='staff',spacing=SEPARATION)
        if cue.contact is not None:
            options['contact'] = cue.contact
        if name.startswith('armed_'):
            stride = (visitor.RUN if name.endswith('run') else visitor.WALK)*o.k
            duration = round(duration/spec['gait'],6)
            options.update(stride=round(stride,6),speed=round(stride/duration,6),
                           support=.317 if name.endswith('run') else .58)
        # Fast swings need extra samples. Otherwise the independently
        # interpolated elbows move the second palm several mm off the wood.
        steps = cue.steps*(2 if name in ('attack','heavy') else 1)
        for i in range(steps+1):
            t = i/steps
            p = forearm.fit(o.drape.fit(pose(o,name,t,spec)))
            if getattr(p,'shortfall',0.)>1.e-6:
                raise ValueError(f'{o.name} {key} frame {i} exceeds reach by {1000*p.shortfall:.2f} mm')
            frames.append(p.local())
            if hands:
                view.append(hands.sample(key,t,p,frames[-1]))
        if cue.loop and not np.allclose(frames[0],frames[-1],atol=.0001):
            raise ValueError(f'Unclosed loop {o.name}/{key}')
        model.animation(key,duration,frames,**options)
        if hands:
            hands.model.animation(key,duration,view,**options)

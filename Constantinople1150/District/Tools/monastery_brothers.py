"""Four original, unnamed members of the Mangana community (interpretive).

Preserve one independent First Hill cast. Workers at fixed stations face
their tools. The two carriers keep their loads when changing pace.
"""
from math import tau, cos, sin
import struct

import numpy as np

from bakers import extra, reach, settle, tool, track
from monastery_rooms import COOK, MORTAR, READER, TABLE
from monastery_site import BEARING, point
from motion import LR, Pose, angle, ease, motion
from wardrobe import Person
import stonework as sw

CLOAKS = {
    'FH_BookBrother': Person('FH_BookBrother', 34, 1.744, 2, 0x4b443c, .129,
                             0x342317, 0x493d28, trim=0x766450, cloak=0x39312e,
                             beard=.776, boot=.176),
    'FH_Cellarer': Person('FH_Cellarer', 49, 1.705, 4, 0x574736, .151,
                          0x554234, 0x6a5038, trim=0x74604b, mass=.174,
                          beard=.972, cut='receding', boot=.16),
    'FH_TrapezaReader': Person('FH_TrapezaReader', 62, 1.689, 0, 0x443d35, .114,
                               0x857b6e, 0x57543f, trim=0x69563e, cloak=0x332d29,
                               beard=1.068, cut='receding', mass=.071, boot=.153),
    'FH_KitchenBrother': Person('FH_KitchenBrother', 41, 1.751, 2, 0x72614c, .186,
                              0x432b1b, 0x483625, trim=0x99866a, mass=.236,
                              rolled=True, beard=.78, muscle=.304, boot=.178)
}
MODELS = tuple(CLOAKS)
BOOK, SERVER, VOICE, COOKING = MODELS
# Keep the turn off the stop beside the writing chair. The cypress walk
# and the closed south wing use independent routes.
BOOKS = ((-33.378,-20.962,.019,7.9),(-33.404,-18.325,0.,.0),
         (-33.492,-15.462,0.,.41),(-33.754,-10.383,0.,.0),
         (-33.967,-7.648,0.,.0),(-36.698,-4.464,0.,6.4))
SERVE = ((-6.556,-.742,.019,9.317),(-6.498,1.287,.019,0.),
         (-5.793,1.928,.019,0.),(-3.568,1.956,.019,0.),
         (-1.627,2.134,.019,3.9),(2.076,2.146,.019,0.),(5.433,2.06,.019,7.611))
V = np.array


def path(model):
    if model==BOOK:
        return BOOKS
    if model==SERVER:
        return tuple((*TABLE.pt(*p[:3]),p[3]) for p in SERVE)
    return (TABLE.pt(*(READER if model==VOICE else COOK)),)


def add(street):
    # Register after the existing quayside designs. The import remaps all
    # temporary IDs together, ahead of the contiguous household models.
    from shore_fishing_crew import MODELS as QUAY
    first=len(street.world['people'])+len(QUAY)
    rows=[]
    for j,name in enumerate(MODELS):
        assert name not in street.models
        street.models[name]=first+j
        route=[(*point(*p[:3]),*p[3:]) for p in path(name)]
        facing={VOICE: BEARING+TABLE.a, COOKING: BEARING+TABLE.a-90}.get(name)
        task=('books','bread','reading','grinding')[j]
        street.add('Mangana',task,name,route+route[-2:0:-1],facing,sun=True,clearance=.293 if facing is not None else .328)
        raw=street.visits.visits[-1]
        # Keep the two pairs of hands at the work surfaces. Stature is
        # already baked into each rig and does not need a crowd scale.
        struct.pack_into('<ff',raw,20,(.887,.944,1.,1.)[j],(.232,.603,.069,.313)[j])
        struct.pack_into('<ff',raw,32,1.,(.359,2.911,.0,.0)[j])
        rows.append(dict(task=task,model=name,start=route[0][:3]))
    return dict(work=rows)


def book(p):
    # A travel binding with wooden boards, two brass clasps and a tooled
    # leather spine. The bit of ribbon protrudes from the foot of the book.
    for z in (-.04,.031):
        p.box('LeatherUmber',0.,0.,z,.282,.314,.011,.004,.844)
    for j in range(5):
        p.box('Uncut',.001*(j%2),0.,-.029+.012*j,.265,.298,.012,.001,.814+.034*(j%3))
    p.box('LeatherUmber',-.132,0.,-.041,.023,.315,.082,.008,.869)
    for s in (-1,1):
        p.box('Bronze',.126,s*.084,-.037,.031,.019,.083,.003,.826)
        for y in (-.121,.121):
            p.drum('Bronze',s*.104,y,.041,.009,.005,n=9,b=.001)
        p.box('RedCord',s*.103,0.,.042,.003,.267,.002)
        p.box('RedCord',0.,s*.132,.042,.211,.003,.002)
    p.box('Bronze',.0,.0,.041,.012,.173,.005,.001,.804)
    p.box('Bronze',.0,.019,.044,.102,.013,.004,.001,.812)
    p.box('RedCord',.036,-.163,.002,.016,.067,.004)


def tray(p):
    p.box('Cedar',0.,0.,-.023,.542,.327,.039,.009,.839,grain=1)
    for s in (-1,1):
        p.box('Cedar',0.,s*.146,.015,.54,.019,.047,.004,.918,grain=1)
        p.box('Cedar',s*.257,0.,.014,.024,.28,.048,.005,.821,grain=2)
        a=p.sub(.127*s,0.,.017,s*21)
        a.lathe('Ware_Bread',0.,0.,0.,[(0.,.074),(.021,.113),(.063,.116),
                (.082,.092),(.094,.061),(.099,.0)],18,c=.878 if s==1 else .971,warp=.035)
        for w in (-.031,.031):
            a.rod('Grain',(-.051,w,.091),(.061,w,.091),.006,n=6,c=.743)


def pestle(p):
    p.lathe('Cedar',0.,0.,0.,[(0.,.013),(.019,.028),(.044,.032),(.076,.021),
            (.097,.016),(.245,.019),(.28,.026),(.304,.022),(.316,.007)],15,c=.95)
    p.ring('Bronze',0.,0.,.091,.017,.003,n=14,sides=4)


def carry(o,t,walk):
    p=motion(o.rig,t,'Walk' if walk else 'Idle',o.name)
    p.errors=[]
    p.targets={}
    a=tau*t
    pages=o.name==BOOK
    hold=ease((t-.23)/.19)*(1.-ease((t-.64)/.23))
    height=(1.156 if pages else 1.171)*o.k
    b=V([.014*sin(a),.378 if pages else .384,height])
    if walk:
        b+=V([.016*sin(a+.061),.01*cos(2*a),-.008-.02*cos(2*a-.536)])
    else:
        b+=V([-.021*hold,.011*sin(a),.046*hold+.009*cos(a)])
    rot=angle(3.*sin(a))@angle(2.*cos(a),'Y')@angle(9. if pages else 0.,'X')
    p.bone('Volume' if pages else 'ServiceBoard',rot,b,True)
    for s,g in LR:
        grip=b+rot@V([g*(.1345 if pages else .262),-.033 if pages else -.058,-.0747 if pages else -.055])
        reach(p,s,g,grip,rot@V([-.83*g,.48,.032]),rot@V([.141*g,-.167,-1.]),
              4.,elbow=-.053,thumb=27.,lower=.224)
    return p.solve()


def read(o,t):
    p=Pose(o.rig)
    a=tau*t
    glance=ease((t-.386)/.16)*(1.-ease((t-.666)/.184))
    settle(p,t,7.9-5.7*glance,[.006*cos(a),.004,-.019],
           twist=2.*sin(a),gaze=(7.1*cos(a),-31.+27.*glance),stance=.108)
    reach(p,'_l',1,V([.337,.429,1.1005]),[-.335,.919,-.139],[.15,.084,1.],
          21.,thumb=19.,lower=.32)
    lift=V([-.295+.061*glance,.348-.017*glance,1.157+.156*glance+.027*sin(2*a)])
    reach(p,'_r',-1,lift,[.62,.68,.17+.37*glance],[-.941,.25,.149],
          25.,thumb=16.,lower=.397)
    return p.solve()


def grind(o,t):
    p=Pose(o.rig)
    a=tau*t
    tap=(.5-.5*cos(6*a))
    turn=2.*a+.11*sin(a)
    settle(p,t,16.4+2.37*tap,[.016*cos(turn),.066,-.036-.009*tap],
           twist=1.2+3.2*sin(turn),gaze=(3.7*cos(turn),-41.+4.*sin(a)),stance=.123)
    # The bottom describes a small circle inside the hollow of the stone.
    tip=V([.039*cos(turn),COOK[1]-MORTAR[1]+.037*sin(turn),.928+.042*(1.-tap)])
    tilt=angle(-12.+5.*cos(turn),'Y')@angle(7.-6.*sin(turn),'X')
    p.bone('Pestle',tilt,tip,True)
    reach(p,'_r',-1,tip+tilt@V([-.028,.0272,.1937]),
          tilt@V([.6568,.6346,.285]),tilt@V([-.4794,.8178,-.4806]),
          70.,thumb=39.,elbow=.036,lower=.044)
    reach(p,'_l',1,V([.1988,.5264,1.103]),[-.54,.771,-.247],[.34,.367,.925],
          25.,thumb=19.,elbow=.058,lower=.287)
    return p.solve()


def worker(name):
    o=CLOAKS[name]()
    joint={BOOK:('Volume',book), SERVER:('ServiceBoard',tray), COOKING:('Pestle',pestle)}
    if name in joint:
        key,draw=joint[name]
        extra(o,[key])
        tool(o,key,draw)
        o.rig.offsets[-1]=-o.rig.H[0]
    seconds={BOOK:6.224,SERVER:5.049,VOICE:7.728,COOKING:4.118}[name]
    moving=name in (BOOK,SERVER)
    def pose(t):
        if moving:return carry(o,t,False)
        return (read if name==VOICE else grind)(o,t)
    idle=track(name,round(seconds*28),seconds,pose)
    quiet=track(name+' rest',4,seconds,pose)
    walk=track(name+' walk',48,1.21,lambda t:carry(o,t,True)) if moving else quiet
    return o,struct.pack('<if',len(o.rig.H),100.*o.rig.stride)+idle+quiet+walk


def library(folder):
    from shore_fishing_crew import library as fit
    for k in ('Cedar','LeatherUmber','RedCord','Bronze','Uncut','Grain','Ware_Bread'):
        sw.surfaces['Held'+k]=dict(sw.surfaces[k],person=True)
    return fit(folder,MODELS,make=worker,group='AbbeyCrew',
               sources=('monastery_brothers.py','monastery_rooms.py'))

"""A jointed beam press. Local +Y points away from the entrance arcade.

The fulcrum pin stays in the fixed posts. The fork embraces the screw,
while the moving follower compresses by the shorter arm of the lever.
"""
from math import cos,sin,tau

from monastery_craft import solid, tube, hoop, TIMBER, STONE
from monastery_site import frame, at, point
from monastery_vine import MUST, SKIN

Y=1.62
AXLE=(3.35,Y,2.472)
JACK=(-3.68,Y,0.)
FOLLOWER=(.69,Y,1.552)
OUTLET=(.69,-.436,.764)
JUG=(.69,-.436,.184)
LIFT=3.25
PITCH=.119


def motion(p,key,origin):
    g=frame('Vintage'+key,nanite=False,df=False)
    at(p,g.mesh.name,*origin,static=False,style='Vintage'+key)
    return g


def screw(p,q):
    x,y,_=JACK
    g=motion(p,'Screw',JACK)
    solid(p,q,'Blocks',x,y,-.05,1.22,1.31,.51,.024)
    p.drum('Iron',x,y,.447,.32,.102,24)
    p.ring('Bronze',x,y,.543,.285,.028,28)
    g.drum('Cedar',0,0,.501,.137,3.302,32,b=.014)
    helix=[(.147*cos(a),.147*sin(a),1.524+PITCH*a/tau) for a in
           (j*tau/24 for j in range(443))]
    tube(g,TIMBER,helix,.028,8,.903,guide=(0.,0.,1.))
    for z in (.592,.843,1.049,1.389,3.74):
        g.drum('Iron',0,0,z,.161,.076,24,b=.008)
        for k in range(6):
            h=g.sub(a=k*60)
            h.round('Bronze',.163,0.,z+.026,.014,n=7)
    g.drum(TIMBER,0.,0.,1.12,.215,.253,12,c=.94,b=.019)
    g.rod('Wood',(-1.201,0.,1.24),(1.201,0.,1.24),.061,n=16,c=.81)
    for s in (-1.,1.):
        g.rod('Iron',(.828*s,0.,1.24),(.869*s,0.,1.24),.066,n=12)
        g.round(TIMBER,s*1.191,0.,1.169,.074,n=14)
        for i in range(14):
            g.rod('Rope',((.884+i*.019)*s,0.,1.24),((.9+i*.019)*s,0.,1.24),.064,n=12,c=.89)
    g.mesh.save(False)
    # The handle is guarded by a separate low octagonal base. The two
    # native moving colliders follow the grips rather than blocking the aisle.
    q.drum('Collision',x,y,.419,.206,3.405,12)


def beam(p,q):
    x,y,z=AXLE
    for s in (-1,1):
        y0=y+s*.507
        solid(p,q,TIMBER,x,y0,-.011,.427,.379,3.474,.035,c=.87,grain=3)
        p.slab('Blocks',x,y0,.258,.639,.593,.304,.017)
        for h in (.33,2.145,2.684,3.207):
            p.box('Iron',x,y0,h,.438,.397,.113,.009,c=.77)
        hoop(p,'Bronze',x,y0+s*.207,z,.151,.029)
        p.rod('Iron',(x,y0+s*.185,z),(x,y0+s*.311,z),.121,n=12)
        p.round('Bronze',x,y0+s*.321,z-.053,.054,n=8)
        for i in range(3):
            p.box('Iron',x+s*.221,y0,.665+i*.33,.022,.142,.188,.006)
    solid(p,q,TIMBER,x,y,3.429,.503,1.647,.231,.023,c=.78,grain=2)
    p.rod('Iron',(x,y-.822,z),(x,y+.822,z),.099,n=18)
    g=motion(p,'Beam',AXLE)
    end=JACK[0]-x
    # Split only around the spindle, leaving a full timber under the pivot.
    g.box(TIMBER,-2.68,0.,-.251,6.32,.588,.502,.028,c=.875,grain=1)
    for s in (-1,1):
        g.box(TIMBER,end+.291,s*.278,-.227,2.36,.171,.454,.019,c=.82,grain=1)
        g.box('Iron',end+.291,s*.369,-.118,2.02,.025,.247,.005,c=.76)
        for i in range(8):
            g.round('Bronze',end-.58+.239*i,s*.384,-.023,.024,n=8,c=.72)
    g.box('Wood',end-.633,0.,-.249,.35,.753,.498,.02,c=.79,grain=1)
    for t in (-5.59,-4.78,-3.39,-1.94,-.64,.342):
        g.box('Iron',t,0,-.269,.111,.617,.538,.012,c=.84)
        for s in (-1,1):
            g.round('Bronze',t,.313*s,-.029,.029,n=9)
    # Square bronze screw nut slides with the left end.
    g.lathe('Bronze',end,0,0,[(-.176,.267),(.261,.267),(.274,.291),(.406,.287),(.432,.185),
                               (-.181,.185),(-.176,.267)],8,c=.78,caps=False,phase=.3927)
    g.mesh.save(False)
    q.box('Collision',-.28,y,2.246,7.91,.63,.456)


def basket(p,q):
    x,y,_=FOLLOWER
    # Grooved collection bed. Leave the channel open under the basket.
    solid(p,q,'TideRubble',x,y,-.14,2.003,2.112,.743,.037,c=.87)
    solid(p,q,STONE,x,y,.588,2.111,2.22,.182,.016,c=.832)
    for s in (-1,1):
        p.box(STONE,x+s*.989,y,.744,.125,2.21,.163,.013)
        p.box(STONE,x+s*.514,y-1.051,.747,.818,.118,.166,.012)
    p.box(STONE,x,y+1.045,.747,1.909,.126,.16,.015)
    p.drum('Cedar',x,y,.77,.81,.082,36,c=.686)
    q.drum('Collision',x,y,.768,.79,.658,16)
    for i in range(32):
        g=p.sub(x,y,0.,11.25*i)
        g.box(TIMBER,0,.723,.825,.131,.075,.567,.008,c=g.rng.uniform(.64,.934),grain=3)
    for idx,z in enumerate((.892,1.12,1.312)):
        p.lathe('Iron',x,y,z,[(-.03,.743),(-.03,.779),(.03,.779),(.03,.743)],40,.772,caps=False)
        for i in range(16):
            g=p.sub(x,y,z,22.5*i)
            g.round('Bronze',0,.781,-.014,.014,n=7)
    f=motion(p,'Platen',FOLLOWER)
    f.drum(TIMBER,0,0.,-.06,.686,.113,n=32,c=.79,b=.01)
    f.drum('Iron',0,0,.042,.467,.082,24,c=.73,b=.012)
    f.drum('Cedar',0,0,.103,.312,.587,12,b=.022)
    for z in (.13,.49):
        f.drum('Iron',0,0,z,.324,.073,n=16)
    # The dark fruit layer descends inside the slatted basket.
    f.drum(MUST,0,0,-.426,.69,.393,n=36)
    for i in range(107):
        a=i*2.39996
        f.round(SKIN,.668*cos(a),.668*sin(a),f.rng.uniform(-.215,-.095),
                f.rng.uniform(.015,.025),n=6,c=f.rng.uniform(.73,1.))
    f.mesh.save(False)


def runnel(p,q):
    x,y,z=OUTLET
    for s in (-1,1):
        p.beam('Cedar',(x+s*.091,y,z+.024),(x+s*.091,.68,.823),.046,.105,c=.808)
        p.beam('Wood',(x+s*.071,.411,.452),(x+s*.071,-.176,.672),.057,.082,c=.76)
    p.beam('Cedar',(x,y,z-.039),(x,.68,.76),.227,.055,c=.764)
    p.beam(MUST,(x,y,z-.008),(x,.68,.781),.125,.011,c=.862)
    # Falling ribbon and the changing liquid level are separately animated.
    flow=motion(p,'Flow',OUTLET)
    tube(flow,MUST,[(.005*sin(j*1.18),-.014*sin(j*.22),-.585*j/14)for j in range(15)],
         [.022+.004*cos(i*1.38) for i in range(15)],9)
    flow.mesh.save(False)
    g=motion(p,'Bowl',JUG)
    g.drum(MUST,0,0,-.049,.254,.061,32)
    g.ring(MUST,0.,0.,.011,.077,.006,n=26)
    g.mesh.save(False)
    p.lathe('Earthenware',x,y,.008,[(0.,.186),(.073,.195),(.105,.296),(.452,.322),
                (.497,.347),(.525,.335),(.527,.273),(.171,.261),(.086,.137)],32)
    for h,r in ((.117,.298),(.41,.324),(.492,.35)):
        p.ring('Amphora',x,y,h,r,.014,32)
    for s in (-1,1):
        hoop(p,'Earthenware',x+s*.336,y,.36,.086,.026,n=22)
    q.drum('Collision',x,y,0.,.368,.536,16)
    q.box('Collision',x,.08,.682,.25,1.102,.177)


def build(p,q):
    screw(p,q)
    beam(p,q)
    basket(p,q)
    runnel(p,q)
    return dict(screw=point(*p.pt(*JACK)),pivot=point(*p.pt(*AXLE)),
                bed=point(*p.pt(*FOLLOWER)),lift=LIFT,thread=PITCH)

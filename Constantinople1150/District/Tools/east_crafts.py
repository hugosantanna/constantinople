"""The back tables of the palace neighbourhood, visible from the street.

Only East Gardens calls this hook. Measurements refer to the actual timber
bench, wall and tie. These occupations and individual fittings are inferred.
The domestic mesh owns lighting, the supported top and its collision.
"""
from math import sin, cos, pi

from monastery_front_work import vessel, bowl, lamp

# From the back wall the table spans .418 to 1.186. The clear width is
# 2.76 m. The wall tie runs from .294 to .430 m with its top at 2.759 m.
TOP=.774
CENTRE=.802


def rail(q,z,x,w):
    """A pegged shelf framed into the plaster with two short braces."""
    f=q.sub(x,.455,z)
    f.slab('Cedar',0.,0.,0.,w,.366,.049,.005,c=.74,grain=1)
    for side in (-1,1):
        a=side*(w*.5-.103)
        f.box('WardEastTimber',a,-.147,-.34,.054,.09,.308,c=.66,grain=3)
        f.beam('WardEastTimber',(a,-.162,-.292),(a,.115,-.065),.052,.053,c=.673)
        f.rod('Iron',(a,-.119,-.199),(a,-.084,-.199),.014,c=.74,n=6)
    return f


def hammer(f):
    """Hand hammer and an upright iron edge set into end grain."""
    f.drum('Bark',.0,0.,0.,.211,.205,11,c=.59,top=.203)
    f.drum('Cedar',.0,0.,.204,.192,.012,11,c=.765)
    f.box('Iron',0.,0.,.206,.141,.039,.073,.005,c=.72)
    f.rod('Cedar',(-.127,.13,.236),(.202,-.071,.236),.023,.78,7)
    f.beam('Iron',(.089,-.119,.249),(.194,.054,.249),.061,.064,.67)


def tesserae(q):
    """Sorted stone strips under the maker's unfinished vine band."""
    t=q.sub(y=CENTRE,z=TOP)
    colors=('Verde','CreamSlip','Porphyry','Giallo','RedMarble','BlueGrey')
    hammer(t.sub(.584,.011,a=-19.))
    # Thin lengths stacked in a low rack, three with a snapped top.
    r=t.sub(-.786,-.024)
    r.slab('Cedar',0,0,.058,.953,.519,.058,.007,c=.757,grain=1)
    for side in (-1,1):
        r.box('Cedar',side*.447,0,.047,.055,.472,.361,.005,c=.673,grain=3)
    for i,mat in enumerate(colors):
        x=.132*(i-2.5)
        h=(.366,.552,.444,.593,.312,.453)[i]
        r.profile(mat,[(x-.059,.055),(x+.059,.055),(x+.059,h),
                       (x-.042,h-.073*(i%2)),(x-.059,h-.11)],-.081,.139,.849)
    r.box('WardEastTimber',0.,.118,.154,.946,.052,.094,.006,c=.676,grain=1)
    for i,mat in enumerate(colors[:3]):
        t.slab(mat,1.073,.016,.053*(i+1),.313-.039*i,.478,.053,.004,c=.775)
    # A few chips on both sides of a shallow sorting rim.
    t.box('Cedar',.024,.018,.0,.539,.583,.027,.004,.703)
    for y in (-.256,.255):
        t.box('Cedar',.024,y+.018,.024,.549,.039,.061,.003,.69)
    for i in range(42):
        x=.025+(i%7-3)*.066
        y=.029+(i//7-2.5)*.071
        t.sub(x,y,.026,a=5*sin(i)).box(colors[(i//2+i//7)%6],0.,0.,0.,
            .052,.058,.046+.011*cos(i*1.8),c=.813+.106*cos(i*3.1))


def dye(q):
    """Pigment dishes and a bank of tone samples behind the balance."""
    t=q.sub(y=CENTRE,z=TOP)
    hues=('Reddle','Ochre','GreenSmalt','BlueSmalt','Char','HoneyLime')
    # The scales descend at x=-.33 and hang in front of these narrow boards.
    for n,mat in enumerate(hues):
        x=.314*(n-2.5)
        z=2.282-.152*(n%3)
        q.rod('Iron',(x,.373,2.628),(x,.502,2.628),.013,c=.624,n=6)
        for s in (-1,1):
            q.rod('Rope',(x,.482,2.626),(x+s*.106,.473,z),.006,n=5)
        q.box('Cedar',x,.441,z-.626,.268,.056,.649,.006,.675,grain=3)
        for i,tint in enumerate((.586,.779,.96)):
            q.box(mat,x,.47,z-.214-.185*i,.213,.008,.153,c=tint)
    for n,mat in enumerate(hues):
        g=t.sub(-1.137+.446*n,.106 if n%2 else -.006,a=17*n)
        bowl(g.sub(k=1.244),'CreamSlip')
        g.drum(mat,0.,0.,.107,.125,.026,11,c=.839,top=.076)
        g.drum(mat,-.017,.011,.132,.079,.023,8,c=.894,top=.034)
    t.lathe('MarbleCut',1.138,-.212,0.,[(0.,.071),(.042,.085),(.158,.126),
            (.192,.121),(.192,.094),(.074,.049)],n=13,c=.815)
    t.rod('Verde',(1.13,-.213,.112),(1.254,-.164,.357),.031,c=.81,n=9)
    for i in range(4):
        t.drum('UmberBronze',-1.151+.135*i,.263,0.,.059-.007*i,.113-.014*i,
               n=8,c=.799,top=.044-.005*i)



def dish(q,r,clay,slip,paint,petals):
    """Wheel-thrown dish on edge with a scalloped ring brushed into the slip."""
    def at(angle,f,h):
        return (r*sin(angle)*f,r*h,r*cos(angle)*f)
    n=petals*4
    for j in range(n):
        a=2*pi*j/n
        b=a+2*pi/n
        face=q.face
        face(clay,[(0,-.101*r,0),at(b,.889,-.094),at(a,.889,-.094)],.74)
        face(slip,[(0,.034*r,0),at(a,.609,.034),at(b,.609,.034)],.924)
        slope=[(.609,.034),(.669,.059),(.876,.163),(.958,.211),(1.,.187),(.889,-.094)]
        for (u,h),(v,k),m in zip(slope,slope[1:],(paint,slip,paint,slip,clay)):
            face(m,[at(a,u,h),at(a,v,k),at(b,v,k),at(b,u,h)],.864)
        da=.46*pi/petals
        if j%4==1:
            face(paint,[at(a,.137,.048),at(a-da,.282,.048),
                        at(a,.532,.048),at(a+da,.282,.048)],.763)
        if j%4==3:
            face(paint,[at(a,.436,.05),at(a-da*.561,.517,.05),at(a+da*.561,.517,.05)],.848)
    q.rod(paint,(0,.027*r,0),(0,.05*r,0),.093*r,c=.92,n=11)


def slip(q):
    """Painted ceramics, blanks and a pot of fine reeds."""
    t=q.sub(y=CENTRE,z=TOP)
    shelf=rail(q,1.682,0.,2.487)
    for i in range(5):
        x=.485*(i-2)
        r=(.159,.249,.209,.227,.175)[i]
        f=shelf.sub(x,0.,r,a=6*sin(3*i))
        dish(f,r,'Ware_Clay','CreamSlip' if i!=2 else 'HoneyLime',
             ('Olive','Reddle','Char','Olive','Reddle')[i],(6,9,6,8,7)[i])
        shelf.box('Cedar',x,-.075,.0,.049,.059,r*1.458,c=.614,grain=3)
        for side in (-1,1):
            shelf.box('Cedar',x+side*r*.52,.063,0.,.032,.048,.056,.004,.741)
    for i in range(2):
        f=t.sub(-.913+.53*i,-.052)
        for j in range(3+i):
            f.lathe('Ware_Clay',0.,0.,.063*j,[(0.,.123),(.089,.231),(.106,.226),
                    (.096,.201),(.036,.099)],n=14,c=.741+.043*j)
    t.drum('Cedar',.305,.006,0.,.269,.05,n=15,c=.643)
    t.drum('Cedar',.305,.006,.042,.084,.112,n=12,c=.766)
    t.drum('WardEastTimber',.305,.006,.149,.239,.039,n=16,c=.858)
    bowl(t.sub(.305,.006,.188,k=1.543))
    for i,mat in enumerate(('Reddle','Olive')):
        f=t.sub(.877+.253*i,.143)
        bowl(f.sub(k=.863))
        f.drum(mat,0.,0.,.064,.073,.011,11,c=.84)
    t.lathe('Glaze',1.,-.166,0.,[(0.,.069),(.213,.091),(.228,.092),(.226,.076),(.063,.044)],n=13)
    for i in range(5):
        u=(i-2)*.069
        tip=(1.+u,-.179+.056*cos(9*i),.334+.089*sin(8*i+.35)**2)
        t.rod('Cedar',(1.+u*.13,-.165,.129),tip,.009,.765,6)
        t.rod('Bark',tip,(tip[0]+u*.08,tip[1],tip[2]+.066),.014,c=.82,n=6,end=.33)


def lamps(q):
    """Brass lamp racks, a small oil measure and lamps waiting for wicks."""
    t=q.sub(y=CENTRE,z=TOP)
    for i,x in enumerate((-.954,-.434,.074,.512,1.002)):
        y=2.374-.342*(i%2)
        q.box('WardEastTimber',x,.299,y-.413,.132,.136,3.047-y,.007,c=.629,grain=3)
        lamp(q.sub(x,.354,y,k=.931+.084*(i%3)))
    for i in range(7):
        f=t.sub(-1.178+.289*i,.048+.122*sin(i*1.77),a=i*41.)
        f.lathe('UmberBronze' if i%3 else 'Ware_Clay',0.,0.,0.,[(0,.059),
                (.038,.101),(.079,.094),(.088,.051),(.086,.043),(.021,.024)],n=11,c=.864)
        f.rod('Bronze',(0.,.056,.049),(0.,.133,.084),.031,c=.726,n=7)
        if i<4:f.rod('Flax',(0.,.13,.097),(0.,.153,.136),.008,n=5)
    f=t.sub(1.019,-.021,a=23.)
    vessel(f.sub(k=1.353),'HoneyDip',2)
    f.ring('Bronze',0.,0.,.134,.157,.009,n=14,sides=5,c=.852)


def oil(q):
    """Stoppered jars of several sizes with twisted cord and sealing wax."""
    t=q.sub(y=CENTRE,z=TOP)
    upper=rail(q,1.807,0.,2.478)
    for i,k in enumerate((.67,.49,.76,.58,.54)):
        vessel(upper.sub(.415*(i-2),0.,a=22*i-31.,k=k),'HoneyDip' if i%2 else 'Ware_Clay',2)
    for i,h in enumerate((.538,.642,.764,.597,.681)):
        g=t.sub((i-2)*.524,.045*cos(4.*i),a=13.7*sin(6.7*i),k=h/.69)
        g.lathe('Ware_Clay' if i%3 else 'HoneyDip',0.,0.,0.,[(0.,.102),(.033,.122),(.291,.19),
                (.434,.206),(.481,.178),(.542,.086),(.652,.066),(.661,.082),(.69,.081)],
                n=16,c=.78+.069*(i%3))
        g.drum('Cedar',0.,0.,.68,.049,.057,9,c=.613,top=.067)
        for s in (-1,1):
            g.rod('Ware_Clay',(s*.072,0,.614),(s*.155,0,.596),.022,n=6)
            g.rod('Ware_Clay',(s*.155,0,.596),(s*.173,0,.46),.023,n=6)
        for z in (.663,.679,.695):
            g.ring('Rope',0.,0.,z,.083,.009,14,5,c=.869)
        g.rod('Rope',(0.,.078,.667),(.024,.154,.492),.006,n=6)
        g.round('Reddle',.024,.177,.448,.034,n=7,c=.77)


BENCH={'tesserae':tesserae,'pigment':dye,'slip painting':slip,'lamp filling':lamps,'oil jars':oil}


def dress(q,lot):
    """Only the main bench and wall change. Protect the aisle and working feet."""
    if lot.service in BENCH:
        BENCH[lot.service](q.sub(y=-lot.depth))
    elif lot.work in ('wool','wind','linen'):
        from east_loom_work import dress as textiles
        return textiles(q,lot)
    else:
        from east_garden_work import dress as produce
        if not produce(q,lot):
            raise ValueError('No East workbench for '+lot.service)

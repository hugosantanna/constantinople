"""The common table, reading stand, hand basin and a working kitchen.

Conjectural food service for St George in First Hill. These are furnishing
assets. They do not issue items or modify the bakery's stock.
"""
from math import cos, sin

from monastery_craft import TIMBER, BRICK, STONE, WALL, tube, solid
from monastery_front_work import bench, bowl, vessel, herb, hanging, loop
from monastery_site import at, pair, frame, finish, lamp
from monastery_rooms import LECTERN, MORTAR, READER, TABLE, site
from monastery_site import point

WOOD = 'Cedar'
TOP = .795
TABLE_X = 2.125
TABLE_LENGTH = 8.56


def settings():
    for k in range(3):
        g = frame('Setting'+str(k), df=False)
        bowl(g, ('CreamSlip','Earthenware','Ware_ClayPale')[k])
        g.ring('HoneyDip',0.,0.,.094,.126,.004,19,5,.762)
        if k==1:
            g.drum('Lentil',0.,0.,.063,.087,.018,n=22,top=.1)
            for i in range(21):
                d=.021+.066*((i*11)%21)/21
                g.round(('Grain','Olive','HoneyDip')[i%3],d*sin(i*2.4),d*cos(i*2.4),
                        .078,.011,.009,n=7,c=.82)
        # The lip turns back into the cup. The bowl of the spoon is hollow.
        a=g.sub(.284,-.019,0.,-14.)
        a.lathe('Blackware' if k==2 else 'CreamSlip',0.,0.,0.,
                [(0.,.038),(.014,.041),(.019,.034),(.099,.055),(.106,.054),
                 (.106,.048),(.021,.028),(.019,0.)],16)
        a.ring('Ware_Clay',0.,0.,.08,.051,.004,17,5)
        loop(a,'Earthenware',(.055,0.,.066),.022,.031,.006)
        f=g.sub(.176,-.038,0.,(7.,-4.,11.)[k])
        f.lathe('Pine',0.,0.,0.,[(0.,.013),(.011,.029),(.022,.035),
                                  (.024,.031),(.015,.026),(.005,.0)],13,c=.76)
        f.rod('Pine',(0.,.03,.02),(0.,.191,.007),.009,.78,7,end=.791)
        f.mesh.save(False)


def common_table(p, r, q):
    x=TABLE_X
    # Warm stone slabs on broad dressed piers. Fine sockets and dowels at
    # the joints, two lengths of bench on each side and an end seat.
    for dx in (-3.86,-2.139,0.,2.139,3.86):
        f=p.sub(x+dx)
        f.box('TideLimestone',0.,0.,0.,.389,.981,.098,.018,c=.839)
        f.box(WALL,0.,0.,.093,.27,.911,TOP-.243,.013,.962)
        f.slab('TideLimestone',0.,0.,TOP-.105,.441,1.072,.081,.011)
    for i in range(4):
        g=p.sub(x+(i-1.5)*TABLE_LENGTH/4)
        g.slab(STONE,0.,0.,TOP,TABLE_LENGTH/4-.004,1.264,.117,.012,c=.89+.024*(i%2))
        for s in (-1,1):
            g.box('TideLimestone',0.,s*.608,TOP-.106,TABLE_LENGTH/4-.007,.058,.042,.009)
    q.box('Collision',x,0.,0.,TABLE_LENGTH,1.264,TOP)
    for s in (-1,1):
        for dx in (-2.184,2.184):
            bench(p,r,q,x+dx,4.103,.445,.378,1.034*s)
        for i in range(9):
            pos=x+(i-4)*.927+.023*sin(i+s)
            at(r,'FH_GeorgeSetting'+str((i*5+s)%3),pos,(.365+.039*sin(i*s))*s,
               TOP+.001,(0 if s>0 else 180)+5*cos(i+2*s),limit=37.)
    for i in range(9):
        g = r.sub(x+(i-4)*.934,0.,TOP)
        if i%3==1:
            vessel(g.sub(a=13*i,k=.959),'Ware_Clay',2)
        elif i%3==0:
            g.drum('Pine',0.,0.,.0,.179,.024,26,c=.84,b=.006)
            at(g,'RoundLoaf',z=.023,yaw=33.*i,scale=.948,limit=39.)
        else:
            bowl(g,'Blackware')
            for j in range(15):
                rho=.021+.064*(j%4)/3
                g.round('Olive',rho*cos(j*2.4),rho*sin(j*2.4),.058+.009*(j%3),
                        .017,.03,n=7,c=.617 if j%3 else .94)


def lectern(p,r,q):
    # The reader stands between two windows. Leave the service aisle beyond
    # the dais open to the table and kitchen.
    a,b,d = (k.sub(*LECTERN,0.,90.) for k in (p,r,q))
    a.slab('TideLimestone',0.,0.,.085,.771,.603,.088,.018)
    a.lathe(TIMBER,0.,0.,.078,[(0.,.195),(.062,.198),(.116,.125),(.151,.156),(.183,.11),
                         (.774,.101),(.824,.152),(.867,.143),(.874,.187),(.919,.182)],16)
    a.box(WOOD,0.,0.,.972,.888,.49,.073,.009,.889,grain=1)
    at(b,'Manuscript',.0,-.002,1.046,0.,1.137,limit=46.)
    d.box('Collision',0.,0.,0.,.771,.603,.085)
    d.drum('Collision',0.,0.,.085,.195,.157,n=16)
    d.drum('Collision',0.,0.,.234,.11,.609,n=16)
    d.drum('Collision',0.,0.,.84,.185,.139,n=16)
    d.box('Collision',0.,0.,.969,.888,.49,.079)
    d.box('Collision',0.,0.,1.042,.568,.411,.227)
    # Plain arms in the plaster behind the reader.
    f=p.sub(-4.037,-.348,0.,-90)
    f.box(TIMBER,0.,.057,1.886,.127,.11,1.751,.014,.816,grain=3)
    f.box(TIMBER,0.,.079,3.011,1.014,.118,.135,.012,.815,grain=1)
    for h in (2.043,3.079,3.537):
        f.round('Bronze',0.,.138,h,.039,n=9)
    f.box(BRICK,0.,.081,1.753,1.417,.19,.084,.012)
    for s in (-1,1):
        at(f,'LampDish',.504*s,.116,1.838,scale=.717,limit=44.)
    lamp(f,0.,.384,2.344,'Oil',152,328,2290)


def wash(p,r,q):
    # Hands are washed before sitting at table. A small towel hangs over a
    # real rail beside the basin. The water carrier can refill from outside.
    a,b,d=(g.sub(8.674,-2.401) for g in (p,r,q))
    a.lathe('TideLimestone',0.,0.,0.,[(0.,.391),(.131,.384),(.149,.278),(.56,.224),
                (.581,.293),(.632,.276),(.649,.333),(.743,.341)],18)
    a.lathe(STONE,0.,0.,.672,[(0.,.248),(.099,.446),(.18,.51),(.202,.49),
                (.206,.43),(.183,.428),(.082,.291),(.06,.011)],26)
    a.drum('GroveLinenLight',0.,0.,.79,.332,.007,n=28,c=(76,102,105))
    d.drum('Collision',0.,0.,0.,.485,.86,n=14)
    vessel(b.sub(-.741,-.298,0.,0.,1.586),'Earthenware',2)
    d.drum('Collision',-.741,-.298,0.,.197,.556,n=11)
    b.rod(TIMBER,(.534,-.36,1.352),(.534,.374,1.352),.024,n=9)
    for y in (-.357,.367):
        b.rod('Bronze',(.531,y,1.351),(.753,y,1.351),.024,n=8)
    hanging(b.sub(.482,.0,1.383,90.),.485,.739,'MilkCloth','FG_Serge',.79,pattern='linen')


def hearth(p,r,q):
    # Use a hearth aligned across the short wall. A masonry hood narrows
    # to the chimney and follows it through the near hip of the tiled roof.
    g,b,t=(a.sub(-9.363,-.386,0.,-90.) for a in (p,r,q))
    solid(g,t,'TideRubble',0.,.689,0.,2.48,1.461,.494,.02,.744)
    solid(g,t,BRICK,0.,.691,.486,2.513,1.494,.113,.009,.741)
    for s in (-1,1):
        solid(g,t,WALL,1.085*s,.51,.591,.321,1.16,1.502,.017,.718)
        g.box('TideOldBrick',.922*s,.503,.611,.017,1.012,1.29,.004,.286)
    g.box('TideOldBrick',0.,.104,.577,1.906,.209,1.483,c=.383)
    g.box(STONE,0.,.578,1.877,2.612,1.342,.182,.017,.684)
    # Solid extrados, so a camera near the chimney cannot see a hole.
    def rim(w,a,c,h):
        return [(-w,a,h),(w,a,h),(w,c,h),(-w,c,h)]
    base=rim(1.246,.038,1.183,2.049)
    top=rim(.394,.382,1.123,3.438)
    for i in range(4):
        g.face(BRICK,[base[i-1],base[i],top[i],top[i-1]],.753)
    solid(g,t,BRICK,0.,.738,3.427,.79,.776,3.769,.012,.839)
    g.box(STONE,0.,.738,7.157,.956,.968,.129,.014,.911)
    g.box('Char',0.,.738,7.274,.718,.701,.021)
    for i in (-1,1):
        for j in (-1,1):
            g.box(BRICK,.302*i,.738+.31*j,7.281,.132,.141,.258,.01,.841)
    g.box('TideLimestone',0.,.738,7.53,1.058,1.019,.161,.016)
    t.box('Collision',0.,.659,.571,2.403,1.172,2.865)
    t.box('Collision',0.,.738,7.176,1.058,1.019,.515)
    b.drum('Coal',.039,.716,.594,.473,.032,n=18,c=.43)
    for i in range(6):
        y=.447+i*.102
        b.rod('Char',(-.396,y,.65),(.413,y+.041*sin(i),.66),.048,n=7,c=.627)
    for i in range(69):
        f=.443*(i%12)/12.
        x,y=f*sin(i*2.4),.693+f*.71*cos(i*2.4)
        b.round(('CharcoalRed','HotCinder','BrandAsh','Coal','Char')[i%5],x,y,
                .667,.023+.009*cos(i*7),.041+.027*sin(i),n=6,c=.783)
    for j in range(4):
        x=-.216+.146*j
        b.rod('Char',(x,.454,.73),(x+.067,.914,.741),.043,n=9)
        for i in range(5):
            b.rod('BrandAsh',(x+.021+i*.009,.503+i*.077,.774),
                  (x+.026+i*.009,.557+i*.077,.773),.008,n=5)
    at(g,'IronCauldron',0.,.711,.846,7.,1.0,limit=58.)
    g.rod('Iron',(-.95,.711,1.73),(.95,.711,1.73),.027,n=9)
    tube(g,'Iron',[(.0,.736,1.7),(.0,.74,1.741),(.0,.728,1.758),
                   (.0,.701,1.761),(.0,.686,1.747),(.0,.68,1.552),
                   (.0,.691,1.53),(.0,.715,1.526),(.0,.733,1.541),
                   (.0,.74,1.58)],.008,7,guide=(1.,0.,0.))
    at(g,'Ware_RoastingPan',.672,.783,.601,69.,.855,limit=38.)
    lamp(g,0.,1.057,.849,'Oil',77,276,1940)


def pantry(p,r,q):
    # Shelved pots, cloth-wrapped food and seasoning. The clear surface
    # beside the chopping board is the cook's work station.
    a,b,t=(v.sub(-4.391,-1.048,0.,90.) for v in (p,r,q))
    for x in (-1.583,0.,1.583):
        a.box(TIMBER,x,.329,.0,.136,.576,2.409,.012,.791,grain=3)
    for h in (.14,.941,1.584,2.194):
        a.slab(WOOD,0.,.314,h,3.274,.613,.074,.008,c=.799,grain=1)
    t.box('Collision',0.,.309,0.,3.267,.607,2.408)
    for j,x in enumerate((-1.215,-.739,-.313,.316,.766,1.21)):
        at(b,'Ware_Sack' if j%2 else 'Ware_Amphora_Tall',x,.31,.14,6*j,.866,limit=39.)
        vessel(b.sub(x,.286,.941,j*91,.81+.217*(j%3)),'Ware_ClayPale' if j%2 else 'Earthenware',2)
        for n in range(1+(j*5)%3):
            bowl(b.sub(x,.303,1.584+n*.066,0.,1.047),'CreamSlip' if j%2 else 'Blackware')
    for x in (-1.117,.772):
        at(b,'ReedBasket',x,.291,2.201,18.,.89,limit=41.)
    at(b,'Ware_CookingPot',-.328,.296,2.196,45.,1.38,limit=41.)
    f,g,t=(v.sub(-6.668,-2.599) for v in (p,r,q))
    bench(f,g,t,0.,2.796,.855,.829,0.,trestle=True)
    mortar=r.sub(*MORTAR,.856)
    mortar.lathe('TideLimestone',0.,0.,0.,[(0.,.112),(.017,.137),(.031,.127),
                  (.056,.114),(.128,.166),(.159,.183),(.17,.17),(.162,.146),
                  (.115,.125),(.063,.082),(.059,.0)],27)
    mortar.drum('Olive',0.,0.,.064,.087,.012,n=18)
    for i in range(15):
        mortar.round('GreenRush',.071*sin(i*2.4),.071*cos(i*2.4),.072,.012,.018,n=6)
    for s in (-1,1):
        mortar.box(STONE,.168*s,.0,.111,.077,.067,.055,.009)
    g.box('Pine',.147,.062,.857,.847,.495,.049,.019,.789,grain=1)
    for j in range(5):
        at(g,'Herb'+str(j%2),.032+.091*sin(j),.076+.06*cos(j*2.139),
           .914+j*.008,j*74,.699,limit=31.)
    g.box('IronTools',.46,.106,.909,.056,.259,.008,.003,.819)
    g.rod(WOOD,(.476,.224,.922),(.471,.377,.921),.018,n=9)
    at(g,'ReedGrain',1.004,.002,.86,16.,.931,limit=40.)
    at(g,'Ware_Bucket',-.677,-.076,.002,15.,1.119,limit=35.)
    at(g,'Ware_CookingPot',.262,.013,.002,77.,1.274,limit=37.)
    g.rod(TIMBER,(-1.251,-.132,2.218),(1.226,-.132,2.218),.035,n=9)
    for x in (-1.208,1.193):
        g.rod('Iron',(x,-.132,2.215),(x,-.611,2.32),.024,n=7)
    for j in range(8):
        x=(j-3.5)*.287
        h=2.071+.073*sin(2.1*j)
        g.rod('Rope',(x,-.133,2.221),(x,-.134,h-.052),.006,n=5)
        herb(g.sub(x,-.132,h,47*j),True)
    # Split wood within reach of the fire but well clear of the door.
    f=p.sub(-8.984,2.059)
    q.box('Collision',-8.984,2.059,.0,.677,1.681,.786)
    for s in (-1,1):
        f.box(TIMBER,0.,.799*s,0.,.619,.099,.964,.011,.828,grain=3)
    for j in range(5):
        for i in range(8-(j%2)):
            y=.184*(i-3.5+.5*(j%2))
            h=.089+.151*j
            x=.314+.045*sin(7*j+3*i)
            f.rod('Bark',(-.339,y,h),(x,y,h),.091,n=8,c=.729)
            f.rod('Pine',(x-.001,y,h),(x+.005,y,h),.076,n=8,c=.827)
    at(p,'Ware_Broom',-9.261,1.038,.001,27.,1.,limit=34.)


def build():
    settings()
    a,b=pair('Tables')
    trim=frame('Service',df=False)
    p,r,q=(v.sub(z=.019) for v in site(TABLE,a,trim,b))
    common_table(p,r,q)
    lectern(p,r,q)
    wash(p,r,q)
    hearth(p,r,q)
    pantry(p,r,q)
    finish(a,b)
    finish(trim,limit=47.)
    return dict(seats=18,reader=point(*TABLE.pt(*READER)))

"""The upper bake court. Twin masonry ovens, baking tools and a shaded counter."""
from math import cos,sin

import stonework as sw
from mason import Frame
from palace_mason import pair, lantern
from east_kitchens_levels import HIGH
from east_kitchens_craft import arcade, backed, cap, shell, table, tiles

SMOKE='FH_KitchenWoodsmoke'


def cookpot(t,used=False):
    """Rounded red body, thickened rim, shoulder grooves and two ceramic straps.

    The formal comparison is a Byzantine type from Corinth. See EastKitchens.
    """
    clay='Earthenware'
    t.lathe(clay,0.,0.,0.,[(0.,.056),(.014,.083),(.058,.128),(.099,.141),
            (.146,.138),(.187,.119),(.206,.095),(.213,.086),(.22,.099),(.234,.097),
            (.237,.079),(.218,.073),(.188,.104),(.133,.125),(.069,.115),
            (.021,.066)],19,c=.767 if used else .996,warp=.016)
    for z,r in ((.159,.133),(.164,.131),(.169,.128)):
        t.ring(clay,.0,.0,z,r,.0023,n=18,c=.533)
    for sign in (-1,1):
        s=t.sub(a=90.*(1-sign))
        pts=[(.113,.0,.18),(.145,.0,.214),(.177,.0,.21),(.194,.0,.176),
             (.183,.0,.14),(.134,.0,.117)]
        for a,b in zip(pts,pts[1:]):
            s.beam(clay,a,b,.034,.017,c=.873)
    if used:
        t.lathe(clay,.0,.0,.0,[(.006,.078),(.057,.131),(.091,.143)],17,c=.316)
        t.drum('HoneyDip',.0,.0,.168,.118,.012,n=16,c=.38)
        t.rod('Cedar',(.0,.0,.131),(-.069,.112,.387),.012,n=7,c=.689)


def potboard(t,b):
    """A dry ledge by the kitchen wall for five pots and a pan."""
    for s in (-1,1):
        t.box('Cedar',s*1.796,.0,-.018,.117,.571,1.029,.011,c=.824,grain=3)
        t.beam('Wood',(s*1.807,.0,.511),(s*1.119,.0,.957),.079,.103)
    t.slab('WardEastTimber',.0,.0,1.016,4.011,.713,.079,.009,c=.873,grain=1)
    b.box('Collision',.0,.0,.0,4.007,.712,1.026)
    for j in range(5):
        cookpot(t.sub(-1.633+j*.535,-.089+.131*(j%2),1.013,27.*j,.991+.096*(j%3)))
    t.instance('Ware_RoastingPan',1.279,-.072,1.018,19.,1.142,limit=31.)


def fire(p,bread):
    """Fire lives at the side of the hearth when the rounds are in."""
    for j in range(8):
        x=(j-3.5)*.196 if not bread else .467+.055*j
        a=p.sub(x,-.713+.12*sin(j),.04,12.+32.*j)
        a.rod('Bark',(-.256,0.,.039),(.262,0.,.037),.064,c=.427,n=8)
        a.rod('CharcoalRed',(-.267,0.,.041),(-.249,0.,.041),.048,n=8,c=.829)
    if bread:
        for i in range(3):
            p.instance('BreadBatch'+str(i),-.729+i*.352,-.321-.107*(i%2),.009,27.*i,.961,limit=37.)
    for i in range(23):
        x=p.rng.uniform(-.776,.819) if not bread else p.rng.uniform(.397,.798)
        y=p.rng.uniform(-.912,-.581)
        t=p.sub(x,y,.091,p.rng.uniform(0.,359.))
        h=p.rng.uniform(.16,.491)*(.729 if bread else 1.)
        for j in (0,84):
            t.sub(a=j).face('Tongue',[(-.072,0.,-.036),(.056,0.,-.028),(.059,0.,h*.46),
                           (.037,0.,h),(-.019,0.,h*.662),(-.071,0.,h*.259)],
                           [(91,17,1,0),(109,22,4,0),(242,62,8,72),
                            (36,6,1,242),(141,44,5,148),(193,54,4,61)])
    sw.lamp(p.pt(.391 if bread else -.15,-.163,.239),'Oil',244 if bread else 372,428,1840)


def oven(p,q,bread=False):
    # Y=0 is the mouth. Leave a dry arch for wood under the fireback.
    p.box('PalatineBond',0.,-1.396,-.048,4.193,.798,2.431,.026,c=.727)
    q.box('Collision',0.,-.712,-.032,4.32,2.146,2.947)
    for side in (-1,1):
        p.box('Rubble',side*1.467,-.134,-.034,1.275,.798,.936,.019,c=.811)
        p.box('OldBrick',side*1.607,-.526,.801,1.041,1.109,1.062,.012,c=.807)
    p.box('HearthDark',0.,-.371,.011,1.84,.061,.751,.009,c=.26)
    for j in range(4):
        for i in range(8-j):
            x=.173*(i-(7-j)*.5)
            y=.123+p.rng.random()*.119
            p.rod('Bark',(x,y-.462,.086+.143*j),(x,y,.086+.143*j),.081,n=7,c=.752)
            p.rod('Cedar',(x,y-.004,.086+.143*j),(x,y+.012,.086+.143*j),.068,n=7,c=.674)
    p.slab('HearthFlag',0.,-.48,.811,4.431,2.021,.174,.027,c=.698,chip=.73)
    p.slab('HearthDark',0.,-.691,.822,2.191,1.297,.036,.012,c=.548)
    p.spandrel('OldBrick',0.,-.526,1.693,1.081,1.094,2.717,n=24,rise=.701)
    p.arch('HearthDark',0.,-.056,1.696,1.072,.531,.357,c=.673,n=26,rise=.681)
    p.voussoirs('PaleBrick',0.,.157,1.697,1.084,.248,.329,21,'PalatineBlock',5,c=.728,rise=.683)
    p.arch('PalatineBond',0.,.149,1.697,1.433,.182,.117,c=.791,n=21,rise=1.035)
    for side in (-1,1):
        for i in range(4):
            p.box('PaleBrick' if i%2 else 'PalatineBlock',side*1.252,.164,.813+i*.221,
                  .361,.241,.217,.009,c=.744)
        p.box('PalatineBond',side*1.81,-.139,1.742,.639,.536,1.072,.023,c=.729)
    p.box('HearthDark',0.,-1.267,1.732,4.132,.849,1.069,.019,c=.611)
    p.slab('PalatineBlock',0.,-.842,2.942,4.487,2.331,.158,.029,c=.676,chip=.923)
    p.slab('PaleBrick',0.,-.841,3.052,4.247,2.173,.121,.012,c=.799)
    # Frustum collecting smoke to a single rectangular shaft.
    low=[(-2.,-1.782,3.),(2.,-1.782,3.),(2.,.136,3.),(-2.,.136,3.)]
    high=[(-.794,-1.398,4.481),(.794,-1.398,4.481),(.794,-.256,4.481),(-.794,-.256,4.481)]
    for i in range(4):
        p.face('OldBrick',[low[i-1],low[i],high[i],high[i-1]],.748)
    q.box('Collision',0.,-.862,2.919,2.913,1.854,1.277)
    t,b=p.sub(y=-.826),q.sub(y=-.826)
    height=9.906 if bread else 10.732
    t.box('PalatineBond',0.,0.,4.419,1.599,1.157,height-4.419,.018,c=.801)
    b.box('Collision',0.,0.,4.131,1.61,1.167,height-3.474)
    for z in (4.482,6.796,height-.419):
        t.box('PalatineBlock',0.,0.,z,1.754,1.292,.154,.014,c=.781)
    t.slab('HearthDark',0.,0.,height+.065,1.877,1.373,.181,.017,c=.548)
    for s in (-1,1):
        for e in (-1,1):
            t.box('PaleBrick',s*.739,e*.496,height,.216,.196,.525,.013,c=.748)
    t.slab('OldBrick',0.,0.,height+.578,1.948,1.492,.132,.018,c=.713)
    for s in (-1,1):
        for j in range(11):
            x=(j-5)*.175
            t.rod('RoofClay',(x,0.,height+.821),(x,s*.839,height+.593),.088,n=7,c=.823)
    t.rod('RoseTiles',(-1.059,0.,height+.827),(1.059,0.,height+.827),.119,n=9,c=.736)
    t.instance('FH_KitchenDraught',.844,.076,height+.208,
               6. if bread else 354.,.777 if bread else 1.,limit=121.)
    fire(p.sub(y=.338,z=.824),bread)
    if not bread:
        for x,a,k in ((-.673,27.,1.122),(-.123,-21.,1.29),(.558,43.,1.007)):
            cookpot(p.sub(x,.214,.812,a,k),True)


def draught(world):
    """Wind-bent translucent ribbons with separate thin strands at the edges."""
    sw.finish(SMOKE,(.451,.441,.423),.991,thin=True,opacity=.056,both=True,wind=True)
    world['materials'][SMOKE]=sw.surfaces[SMOKE]
    p=Frame(sw.Piece('FH_KitchenDraught',cast=False,df=False,nanite=False))
    for i in range(11):
        phase=i*2.4
        h=p.rng.uniform(2.81,5.846)
        prev=None
        for j in range(22):
            t=j/21.
            width=(.119+.318*t)*(.619+.318*cos(t*9.+phase))*(1.-t**2)
            along=.488*cos(phase)+.119*cos(phase+4.1*t)
            rx=.143+.361*t+along*t
            x=.129+.683*t+1.649*t*t+.176*sin(t*6.427)+rx*cos(phase)*t
            y=.113*sin(phase)+.32*sin(4.*t)*t+rx*sin(phase)*t
            z=.241*t+h*t**1.357
            dx,dy=width*cos(phase+4.7*t),width*sin(phase+4.7*t)
            pts=((x-dx,y-dy,z),(x+dx,y+dy,z))
            value=round(126.+75.*t)
            c=(value,value,value,round(251*t))
            if prev:
                p.face(SMOKE,[prev[0],prev[1],*pts[::-1]],[last,last,c,c])
            prev,last=pts,c
    p.mesh.save(False)


def bakehouse(world):
    draught(world)
    with pair('KitchenBakehouse') as (p,q):
        f,b=p.sub(38.,258.07,HIGH),q.sub(38.,258.07,HIGH)
        shell(f,b,27.88,13.664,5.274,'HearthChalk',3,0)
        arcade(f.sub(y=6.832),b.sub(y=6.832),27.88,5,5.241,2.781,1.453,
               'PalatineBond','PaleBrick',True)
        cap(f,b,27.88,13.664,5.274,'BurntTiles',.336)
        tiles(f,27.48,13.415)
        for side in (-1,1):
            loc=(side*5.684,-4.306)
            oven(f.sub(*loc),b.sub(*loc),side==1)
            backed(f,b,side*10.917,-6.083,4.297)
            table(f,b,side*5.631,2.719,0.,'bread' if side==1 else 'herbs',4.213)
            table(f,b,side*11.212,5.327,0.,'weigh' if side==1 else 'bread',3.628)
            lantern(f,side*5.58,.266,5.259,1.519,1.137,'Hood',247)
            lantern(f,side*10.528,5.238,5.257,1.419,.933,'Flask',171)
            # Peel handles lean against the oven jambs, blades on the floor.
            for j in (0,1):
                t=f.sub(side*(7.167+.426*j),-3.372,.007,side*(j*13.+3.))
                t.profile('Cedar',[(-.153,0.),(.153,0.),(.186,.264),
                         (.12,.452),(.0,.538),(-.163,.428),(-.186,.229)],0.,.055)
                t.rod('Wood',(0.,0.,.322),(0.,-.811,2.483),.037,n=8,c=.791)
            b.box('Collision',side*7.372,-3.712,.0,.811,.818,2.496)
        backed(f,b,0.,-6.084,5.129,'jars')
        potboard(f.sub(-13.084,.071,.009,-90.),b.sub(-13.084,.071,.009,-90.))
        potboard(f.sub(13.084,.071,.009,90.),b.sub(13.084,.071,.009,90.))
        lantern(f,0.,6.756,4.149,.417,.782,'Flask',191)
        # The open centre bay frames the register of the work above.
        for s in (-1,1):
            f.box('Giallo',s*2.764,7.201,2.036,.293,.073,.34,.021,c=.719)
            f.rod('Bronze',(s*2.764,7.14,2.19),(s*2.764,7.667,2.19),.035,n=7)
            f.ring('Bronze',s*2.764,7.601,2.151,.066,.012,n=11)

"""The market end of the Regia. Connected lanes on each side of the shops,
a widening procession route, porticoes and two workshops off the street.
"""
from lanes import *
from marble import point_pair
from fixtures import standard
from street import deck
def wagon(key='Handcart'):
    # A two-wheeled cart with tapering, nailed rails and octagonal iron tires.
    # Handles extend along +X and the load centre sits over the axle.
    p=Frame(Piece(key,df=False))
    for s in [-1,1]:
        p.beam('Cedar',(-1.148,s*.431,.576),(2.597,s*.378,.845),.106,.131,c=.796)
        p.rod('Wood',(2.584,s*.378,.847),(2.936,s*.378,.874),.039,c=.755,n=10,end=1.11)
        p.box('Bedrock',2.119,s*.397,.021,.147,.143,.77,.013,c=.755)
        p.box('Iron',2.119,s*.397, .109,.156,.148,.037,.004,c=.617)
    p.rod('Char',(0,-1.184,.572),(0,1.184,.572),.088,n=11,c=.747)
    p.box('Wood',0,0,.591,.152,1.593,.122,.009,c=.682,grain=2)
    for j in range(11):
        x=(j-5)*.199
        p.box('Pine',x,0,.708,.192,1.298,.083,.009,c=p.rng.uniform(.643,.929),grain=2,offset=True)
    for s in [-1,1]:
        for x in [-1.011,.003,1.011]:
            p.beam('Wood',(x,.623*s,.679),(x,.767*s,1.487),.08,.079,c=.73)
            for j in range(3):p.box('Iron',x,(.679+.041*j)*s,.834+j*.228,.072,.044,.067,.005,c=.771)
        for k in range(3):
            p.box('Panel',0,(.616+.041*k)*s,.809+k*.218,2.162,.053,.187,.007,c=.756,grain=1,offset=True)
            for x in [-1.068,1.068]:
                p.box('Cedar',x,0,.814+k*.218,.059,1.328+k*.084,.166,.006,c=.812,grain=2)
        # Wheel in the longitudinal XZ plane. Short lengths leave joints at
        # each felloe. Iron hoop and hubs retain the outlines in bright sun.
        wheel=p.sub(0,s*.966,.575)
        for j in range(14):
            a=2*pi*j/14
            axis=(cos(a),0,sin(a))
            wheel.beam('Pine',times(axis,.079),times(axis,.514),.043,.054,c=.763)
            wheel.arch('Cedar',0,0,0,.489,.133,.079,.843,4,j*360/14+.084,360/14-.169)
        wheel.arch('Iron',0,0,0,.564,.143,.018,n=56,span=360.)
        wheel.rod('Wood',(0,-.163,0),(0,.163,0),.127,n=16,c=.853)
        for k in [-1,1]:wheel.rod('Iron',(0,k*.096,0),(0,k*.129,0),.147,n=16,c=.837)
        wheel.rod('Bronze',(0,s*.129,0),(0,s*.204,0),.056,n=12,c=.839)
    p.mesh.save(False)
def park(p,q,x,y,z=.001,yaw=0.,size=1.,cargo='pottery'):
    a=p.sub(x,y,z,yaw,size)
    b=q.sub(x,y,z,yaw,size)
    a.instance('Handcart',limit=89.)
    b.box('Collision',0,0,.337,2.224,1.624,1.231)
    b.box('Collision',0,0,-.036,.974,2.134,1.228)
    b.box('Collision',1.869,0,.028,1.994,.831,.878)
    if cargo=='pottery':
        for j in range(3):
            xx=(j-1)*.64
            a.instance('Storage',xx,-.222,.797,13+j*51,.84,limit=81.)
            a.instance('Hydria',xx,.314,.789,-42+j*61,1.281,limit=68.)
    elif cargo=='crates':
        for j in [-1,0,1]:
            for i in [-1,1]:
                a.instance('PlankBox',j*.654,.277*i,.791,0.,.903,limit=81.)
            if j!=1:a.instance('OpenCrate',j*.654,-.143,1.238,5.,.96,limit=64.)
    elif cargo=='grain':
        for j in range(6):
            a.instance('ReedGrain',(j//2-1)*.613,(j%2-.5)*.577,.797,j*11,1.043,limit=51.)
    for k in [-.599,.602]:
        a.rod('Rope',(k,-.77,1.168),(k,.768,1.621),.012,n=7)
def stall(p,q,x,y,yaw=0.,i=0,kind='grocer',awning=True):
    a=p.sub(x,y,0,yaw);b=q.sub(x,y,0,yaw)
    w=3.61
    main=CLOTHS[(2*i+2)%len(CLOTHS)]
    stripe=CLOTHS[i%2]
    if awning:
        for s in [-1,1]:
            for d in [-1,1]:
                h=2.601-.324*d
                a.box('Cedar',s*1.779,d*1.072,.0,.092,.098,h,.007,c=.726,grain=3)
                a.instance('ReedBasket',s*1.579,d*.893,-.021,65.,.71,limit=41)
                b.box('Collision',s*1.772,d*1.072,-.12,.121,.124,h+.133)
                for j in range(4):a.ring('Rope',s*1.779,d*1.072,h-.277+.017*j,.071,.009,7,5)
            a.beam('Wood',(s*1.78,-1.302,2.852),(s*1.78,1.314,2.192),.089,.092,c=.739)
        a.rod('Wood',(-1.916,-1.126,2.833),(1.918,-1.126,2.833),.051,n=8,c=.829)
        a.rod('Wood',(-1.916,1.086,2.292),(1.918,1.086,2.292),.051,n=8,c=.829)
        # Slender poles, tied around the existing cloth's raised end.
        spans=11
        def pt(k,j):
            u=k/spans;v=j/12.
            return ((u-.5)*3.955,-1.254+v*2.473,2.967-.651*v-.163*sin(v*pi)-.113*sin(u*pi)+.024*cos(40*u+.87*v))
        for k in range(spans):
            m=main if (k+i)%4!=0 else stripe
            for j in range(12):
                corners=[(k,j),(k+1,j),(k+1,j+1),(k,j+1)]
                a.face(m,[pt(*t) for t in corners],.952,uv=[(l*.721,t*.436) for l,t in corners])
            v=pt(k,12);u=pt(k+1,12)
            for j in range(6):
                def flap(f):return plus(blend(v,u,f),(0.,.013*cos(f*pi+5*k),-.133-.058*sin(pi*f)))
                a.face(m,[blend(v,u,j/6),blend(v,u,(j+1)/6),flap((j+1)/6),flap(j/6)],.869)
    if kind in ['grocer','druggist','tavern','potter','dyer','silversmith','cloth']:
        counter(a,-.496,.511,kind)
    elif kind=='landing':
        a.instance('OilTable',-.496,.511,0,limit=64.)
        a.instance('Catch',-.762,.511,.889,-2.,1.06,limit=38.)
        a.instance('ReedBasket',.077,.511,.874,3.,.964,limit=46.)
    elif kind=='fish':
        a.instance('OilTable',-.496,.511,0,limit=64.)
        a.instance('Tub',-.593,.521,.873,11,.724,limit=49.)
        a.instance('ReedGrapes',-.043,.511,.873,-33,.85,limit=45.)
    b.box('Collision',-.498,.517,-.047,1.837,.671,1.053)
    a.instance('PlankBox',.966,.556,.0,6.,.943,limit=68.)
    a.instance('ReedFruit' if i%2==0 else 'ReedGreen',.996,.512,.463,21,1.211,limit=54.)
    b.box('Collision',.966,.541,-.034,.753,.578,.791)
    if kind=='landing':
        a.instance('Tub',.866,-.651,.001,14.,.937,limit=46.)
        b.drum('Collision',.866,-.651,-.091,.268,.467,n=9)
    elif i%3==1:
        a.instance('Cooperage',-.382,-.737,0,64.,1.1,limit=63.)
        b.drum('Collision',-.382,-.737,-.054,.337,1.019,n=11)
    else:
        for j in range(3):a.instance(['ReedGrapes','ReedGreen','ReedGrain'][j],-1.24+j*.571,-.844,.0,j*47,.966,limit=53.)
        b.box('Collision',-.676,-.842,-.109,1.756,.612,.477)
def field_parapet(p,q,x,y,w,h=1.71,yaw=0.,screen='Planks'):
    a=p.sub(x,y,0,yaw);b=q.sub(x,y,0,yaw)
    n=max(3,round(w/.162))
    for s in [-1,1]:
        a.box('Wood',0,-.054,h*.51+s*h*.299,w+.127,.099,.134,.008,c=.743,grain=1)
    if screen=='Planks':
        for j in range(n):
            a.box('Panel',((j+.5)/n-.5)*w,.038,-.053,w/n-.009,.073,h+p.rng.uniform(-.154,.137),.008,c=p.rng.uniform(.638,.842),grain=3,chip=.837,offset=True)
    else:
        # A close-set wattle hurdle, with real alternating weft.
        n=max(3,round(w/.245))
        for j in range(n+1):
            a.rod('Char',(w*(j/n-.5),0,-.041),(w*(j/n-.5),0,h+.037),.023,n=7)
        for j in range(round(h/.063)):
            z=(j+.35)*.063
            for k in range(n):
                s=(-1)**(k+j)
                a.rod('Basket',(w*(k/n-.5),s*.032,z),(w*((k+1)/n-.5),-s*.032,z+.011),.034,n=5,c=p.rng.uniform(.561,.866))
    for s in [-1,1]:
        a.box('Char',s*w*.491,-.052,-.291,.14,.143,h+.439,.014,c=.722,grain=3)
        a.beam('Cedar',(s*w*.488,-.057,.327),(s*w*.281,-.048,h-.311),.103,.093,c=.793)
    b.box('Collision',0,0,-.083,w+.073,.177,h+.179)
def end_market():
    p,q=yardframe('StreetEnd')
    # Continuation behind the cross-lane and round the two shop ends.
    paving(p,q,-120.75,0,50.034,20.561,'Setts',-.043,.684)
    deck(p,-141.886,-96.014)
    q.slab('Collision',-118.896,0,-.025,45.968,10.684,.351)
    for s in (-1,1):
        q.slab('Collision',-118.816,s*7.514,.002,46.273,4.413,.341)
        paving(p,q,-96.858,s*17.927,20.243,18.018,'Shady',-.045,.654)
        carriage(p,-92.624,s*15.071,10.741,3.154,'Steps',90,-.016)
        from roadworks import crossing
        crossing(p,q,s)
    from roadworks import paving_works,road_rise,west_inspections
    paving_works(p,q)
    road_rise(p)
    west_inspections()
    paired(p,q)

def merchants():
    from roadworks import trestles
    p,q=yardframe('MerchantStands')
    trestles(p,q)
    # Stone portals carry the far ends of the colonnades. Physical house
    # ends keep the player's sightline on the door fronts.
    for i in [-1,1]:
        rot=0 if i<0 else 180
        if i<0:house(p,2,-16.692,9.524*i,.011,rot,11.2,8.212,light=True,party=(i,))
        paving(p,q,-14.412,16.456*i,9.97,14.823,'Setts',-.052,.79)
        paving(p,q,-9.864,3.124*i,5.439,13.981,'Setts',-.041,.786)
    paired(p,q)
def variations():
    # Chips and scraps at the outside of the principal walk. Tease out
    # variation on the clean long stretches between the shop counters.
    p,q=yardframe('Byways')
    rng=p.rng
    for sign in [-1,1]:
        for j in range(13):
            x=rng.uniform(-98.,-13.)
            y=sign*rng.uniform(5.019,5.303)
            for k in range(2):
                u=x+rng.uniform(-.36,.38);v=y+rng.uniform(-.076,.076)
                herbs(p,rng,u,v,-.069,rng.choice(['Herb','Sorrel','Sorrel']),rng.uniform(.516,1.22))
        for j in range(122):
            x=rng.uniform(-91.29,-16.822);y=sign*rng.uniform(18.713,24.178)
            if -57.921<x<-52.287:continue
            for k in range(6):
                stone=rng.uniform(.014,.047)
                p.round(rng.choice(['Dust','Tiles','Bedrock','Blocks']),x+rng.uniform(-.252,.291),y+rng.uniform(-.191,.162),-.043,stone,stone*.992,n=5,c=rng.uniform(.487,.819))
        # House-yard corners. Natural boundaries close narrow slots behind
        # the housing rows, preserving the long way across both alleys.
        if sign<0:
            support_wall(p,q,-18.29,sign*33.75,18.338,90.,3.362,'Rubble',doors=(1,3))
            # Leave room for the inhabited weaver's house and its loom.
            for left,right in ((-100.23,-62.391),(-44.299,-17.032)):
                support_wall(p,q,(left+right)*.5,-48.134,right-left,0.,3.152,'OldBrick',roots=False)
        else:
            # The lane now reaches the second rank of open houses. Keep
            # its enclosure clear of the rooms, including the old stairwell.
            left,right=-100.23,-15.31
            support_wall(p,q,-15.43,35.05,21.112,90.,3.362,'Rubble',roots=False)
            support_wall(p,q,(left+right)*.5,45.52,right-left,180.,3.152,'OldBrick',roots=False)
        a=p.sub(0,0,0,0 if sign==-1 else 180)
        for x in ([-90.48,-77.16,-68.52,-60.72,-45.31,-37.27,-24.93] if sign<0 else [21.77,32.78,42.38,64.67,73.33,78.81,86.32]):
            for k in range(11):
                herbs(a,rng,x+rng.uniform(-.512,.337),-24.493+rng.uniform(.031,.299),-.047,rng.choice(['Herb','Nettle','Sorrel']),rng.uniform(.73,1.753))
    paired(p,q)
def market_routes():
    inspection('Beyond',[
        view('Street',-45.83,1.081,-.02,4,-4,3.817),
        view('Court',-54.892,-8.376,-.01,7,-86,1.583),
        view('End',-30.717,-21.72,-.026,3,180,1.623),
        view('Crates',-21.571,-.49,-.032,4,-32,1.613),
        view('Fruit',-28.771,1.255,-.026,-6,49,1.511),
        view('Shop',-52.71,1.511,-.026,13,27,1.731),
        view('Cart',-67.901,-.816,-.021,-8,38,1.366),
        view('Aisle',-72.141,-7.936,.012,6,0,1.922),
        view('West',-81.512,1.564,-.02,6,183,1.523),
        view('Turn',-92.196,-6.861,-.022,11,143,1.532),
        view('WestEnd',-105.993,.033,-.01,7,171,1.657),
        view('Evening',-103.714,1.063,-.028,7,-3,3.479,True,True)])
    inspection('Exchange',[
        view('Lower',-55.711,21.169,-.009,2,-178,2.417),
        view('ToWest',-79.841,21.012,-.013,5,183,1.142,False),
        view('_End',-92.388,21.383,-.061,7,-115,.111,False),
        view('Square',-92.633,10.933,-.041,6,-51,1.212,False),
        view('Stalls',-92.638,.12,-.022,4,173,1.224,False),
        view('Wagon',-105.549,.085,-.02,4,-156,1.323,False),
        view('_Back',-92.561,.111,-.022,0,1,.133,False),
        view('North',-92.551,-11.847,-.049,7,-94,1.347,False),
        view('Houses',-92.622,-21.272,-.021,3,-4,1.32,False),
        view('Return',-54.771,-21.261,-.022,11,-89,1.305,False),
        view('Below',-54.658,-8.761,-.021,4,86,1.283,False),
        view('Home',-54.64,.13,-.023,3,0,1.271,False)])
def west_market():
    wagon();end_market();merchants();variations();market_routes()

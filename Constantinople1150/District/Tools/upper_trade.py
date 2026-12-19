"""Street trade, a wine shop, and lodging on the road above the sea.
The functions are in local shop frames. +Y looks into the road. All fixed
fittings share coordinates with the shop inventory and the hearing tests.
"""
from courts import *
from house import canopy,door,shutter_unit,shelf
from courtyard import DATUM,bench
from headland_plan import LEVEL

TAVERN=(87.68,-140.,LEVEL,90.)
INN=(45.62,-182.61,LEVEL,-90.)
TABLES=[(-4.776,-2.256),(4.782,-2.491),(-4.57,-6.714)]
# The upper rooms of the wine shop are private. A second storey is
# accessible across the street at the lodging, via a real flight of steps.


def mat(p,x,y,z,w,d,number):
    f=p.sub(x,y,z)
    f.face('Flatweave'+str(number),[(-w*.5,-d*.5,0),(w*.5,-d*.5,0),
           (w*.5,d*.5,0),(-w*.5,d*.5,0)],.814,uv=[(0,0),(1,0),(1,1),(0,1)])
    for side in (-1,1):
        for j in range(round(w/.052)):
            u=(j+.5)/round(w/.052)*w-w*.5
            f.rod('Flax',(u,side*d*.5,.001),(u+.007,side*(d*.5+f.rng.uniform(.04,.072)),.001),.004,n=4,c=.735)


def post(p,q,x,y,z,h,size=.18):
    p.box('Bedrock',x,y,z-.076,size+.21,size+.21,.198,.022,c=.751,chip=1.267)
    p.box('Cedar',x,y,z+.093,size,size,h-.07,.009,c=.743,grain=3,offset=True)
    p.box('Wood',x,y,z+h-.237,size+.095,size+.075,.111,.013,c=.791,grain=3)
    p.box('Cedar',x,y,z+h-.137,size+.274,size+.118,.151,.013,c=.771,grain=1)
    for u in (.211,h-.324):
        p.box('Iron',x,y,z+u,size+.021,size+.022,.043,.005,c=.68)
    q.box('Collision',x,y,z-.107,size+.087,size+.087,h+.121)


def rail(p,q,x,y,z,w):
    for dz in (.183,1.006):
        p.box('Wood',x,y,z+dz,w,.107,.113,.011,c=.712,grain=1)
    n=max(2,round(w/.19))
    for i in range(n):
        u=x+w*((i+.5)/n-.5)
        p.box('Cedar',u,y,z+.219,.061,.068,.817,.006,grain=3,c=.752,offset=True)
        if i%2:
            p.box('Wood',u,y,z+.728,.093,.093,.139,.016,grain=3,c=.773)
    q.box('Collision',x,y,z-.049,w,.138,1.187)


def arch_bays(p,q,count,span,r,spring,height,depth,wall,stone):
    """Covered loggia. Full arched collision above open bays."""
    for i in range(count):
        x=(i-(count-1)*.5)*span
        p.spandrel(wall,x,0,spring,r,depth,height,26,c=.836)
        q.spandrel('Collision',x,0,spring,r,depth,height,12)
        for sign in (-1,1):
            f=p.sub(x,sign*depth*.5,0,90*(1-sign))
            f.arch('Mortar',0,.02,spring,r,.077,.365,.865,26)
            f.voussoirs('RedBrick',0,.078,spring,r-.011,.157,.297,25,stone,6,c=.838,gap=.012)
            f.arch(stone,0,.053,spring,r+.303,.118,.059,.881,32)
    w=span-2*r
    for i in range(count+1):
        x=(i-count*.5)*span
        p.box(wall,x,0,-.133,w,depth,height+.133,.012,c=.807)
        q.box('Collision',x,0,-.194,w+.024,depth+.033,height+.194)
        for z,h,extra,material in [(-.027,.246,.227,'Blocks'),(.211,.176,.148,stone),
                                 (spring-.271,.127,.074,stone),(spring-.161,.168,.19,'Cream')]:
            p.box(material,x,0,z,w+extra,depth+extra,h,.019,c=.845,chip=1.248,offset=True)
        for sign in (-1,1):
            for j in range(4):
                p.box('OldBrick',x,sign*depth*.5,.432+.051*j,w,.044,.042,.006,c=.718,offset=True)


def cellar(p,q):
    # Trestles and a slatted serving counter. The jug and measures can be
    # picked up. The large storage jars stay fixed against the rear wall.
    for x in (1.24,3.25,5.26,6.55):
        post(p,q,x,-6.571,DATUM,.934,.111)
    for j in range(36):
        p.box('Cedar' if j%4 else 'Wood',.91+.166*j,-6.227,DATUM,.161,.062,.882,
              .007,c=p.rng.uniform(.653,.843),grain=3,chip=.707,offset=True)
    for z in (.132,.872):
        p.box('Wood',3.82,-6.17,z,6.037,.093,.078,.006,c=.732,grain=1)
    for j in (-1,1):
        p.slab('FloorBoard',3.82,-6.572+j*.209,1.058,6.142,.411,.095,.013,c=.776,chip=.913,grain=1)
    q.box('Collision',3.82,-6.557,.012,6.087,.852,1.046)
    for j in range(3):
        x=4.198+1.512*j
        shelf(p,x,-9.874,DATUM,1.41,2.416,'tavern',4)
        q.box('Collision',x,-9.871,-.036,1.42,.443,2.56)
    for j in range(10):
        x=-7.553+j*1.051
        key=['Storage','Cooperage','Hydria','Storage'][j%4]
        s=p.rng.uniform(1.087,1.262)
        p.instance(key,x,-9.498,DATUM,22+73*j,s,limit=63)
        q.drum('Collision',x,-9.498,-.041,.38 if j%4 else .466,1.122,n=10)
    for s in (-1,1):
        f=p.sub(s*8.169,-5.241,DATUM,90*s)
        shelf(f,0,0,0,2.813,1.883,'tavern',3)
        q.box('Collision',s*8.169,-5.241,0,.47,2.984,1.963)
    for i,(x,y) in enumerate(TABLES):
        top=bench(p,q,x,y,2.638,.976,.764,'Pine')
        for j in (-1,1):
            bench(p,q,x,y+j*.956,2.211,.411,.441,'Cedar')
        if i!=2:top.instance('ReedGrapes',-.946,-.093,.001,52*i,.836,limit=32)
        else:top.instance('SpindleLamp',-.971,0,0,15,.763,limit=32)
    mat(p,-.247,-3.421,DATUM+.007,3.561,3.639,3)


def tavern():
    p,q=point_pair('UpperWineShop',*TAVERN)
    w,d,h=17.271,10.686,4.733
    paving(p,q,0,-d*.5,w,d+.871,'HearthFlag',DATUM,.887)
    arch_bays(p,q,3,4.80,1.973,2.147,h,.738,'OldBrick','Limestone')
    for s in (-1,1):
        u=s*7.9
        p.box('Battered',u,0,-.344,1.51,.747,h+.347,.018,c=.756)
        q.box('Collision',u,0,-.344,1.51,.756,h+.351)
        p.box('OldBrick',s*8.462,-5.21,-.34,.498,d,h+.383,.012,c=.783)
        q.box('Collision',s*8.462,-5.21,-.34,.512,d,h+.383)
        f=p.sub(s*8.192,-5.221,0,90*s)
        for v in (-2.91,0,2.91):
            shutter_unit(f,v,0,2.326,1.263,.74,0)
        for dz,m in ((.37,'RedLime'),(1.176,'Cream'),(1.299,'RedLime'),(3.668,'OldBrick')):
            f.box(m,0,0,dz,9.875,.117,.109,.009,c=.787)
    p.box('HoneyLime',0,-10.426,-.34,w,.498,h+.383,.018,c=.817)
    q.box('Collision',0,-10.426,-.34,w,.521,h+.383)
    for j in range(8):
        y=-.483-j*1.349
        p.box('Wood',0,y,h-.28,w+.398,.215,.261,.019,c=.664,grain=1,offset=True)
        for s in (-1,1):
            p.beam('Cedar',(s*7.158,y,h-.217),(s*8.234,y,h-1.119),.15,.163,c=.751)
    p.box('Panel',0,-d*.5,h-.084,w+.023,d+.75,.193,.017,c=.622,grain=2)
    q.box('Collision',0,-d*.5,h-.263,w,d+.747,3.758)
    # Two-tone timber upper storey, with overhanging windows and laundry.
    p.box('RedLime',0,-4.99,h,w+.135,11.254,3.226,.014,c=.849)
    for z,m,size in [(h-.064,'Wood',.205),(h+.784,'Cedar',.121),(h+2.475,'Wood',.152),(h+3.054,'Wood',.183)]:
        p.box(m,0,-4.99,z,w+.388,11.433,size,.011,c=.781,grain=1)
    for j in range(7):
        x=(j-3)*2.391
        shutter_unit(p,x,.658,h+.921,1.497,.917,j%3)
        if j%3==0:canopy(p,x,.704,h+2.583,2.11,1.479,'Mulberry','Flax',.451)
    for j in range(8):
        x=(j-3.5)*2.391
        p.box('Cedar',x,.655,h+.045,.159,.147,3.136,.009,c=.791,grain=3)
        p.beam('Cedar',(x,.177,h-.942),(x,.823,h-.041),.164,.183,c=.743)
    hipped_roof(p.sub(0,-4.99),w+.19,11.442,h+3.194,.612,.355,.437,'Tiles',1)
    cellar(p,q)
    for offset in (-4.778,0.,4.778):
        lamp(p.pt(offset,-3.177,2.671),'HouseSky',164,477,4890)
    # A board on iron rings, with a relief jug in place of modern lettering.
    f=p.sub(2.391,.381,0)
    f.beam('Cedar',(0,-.096,3.777),(0,1.738,3.777),.129,.129,c=.737)
    f.beam('Wood',(0,-.043,3.028),(0,.819,3.723),.093,.093,c=.782)
    f.box('Wood',0,1.072,2.535,.09,1.144,.934,.034,c=.851,chip=1.21)
    for side in (-1,1):
        f.rod('Iron',(0,1.072+.383*side,3.381),(0,1.072+.383*side,3.839),.018,n=8)
        a=f.sub(-.052*side,1.072,2.611,90*side)
        a.box('RedLime',0,0,0,.987,.018,.768,.008,c=.867)
        a.drum('Ochre',0,0,.095,.078,.069,n=11,top=.127)
        a.lathe('Cream',0,0,0,[(.14,.104),(.256,.188),(.389,.193),(.51,.076),(.611,.07),(.632,.103)],14,c=.827)
        for k in range(8):
            def loc(j):return .137+.108*sin(j*pi/8),.023,.438-.105*cos(j*pi/8)
            a.rod('Cream',loc(k),loc(k+1),.021,n=7)
    canopy(p,-4.791,.424,3.621,4.203,2.737,'Mulberry','Flax',.83)
    for x,y in [(-4.8,-2.314),(0,-1.),(4.8,-2.314),(-4.8,-6.743),(3.82,-6.614)]:
        hang(p,x,y,h-.182,2.582,'Lamp_SilverDish',1.51,1.093)
        lamp(p.pt(x,y,2.616),'Vesper',98,537,2190)
    paired(p,q)


def goods(book):
    from wares import Shop
    shop=Shop(book,'WineShop',TAVERN[:3],TAVERN[3])
    for i,(x,y) in enumerate(TABLES):
        for j,(name,dx,dy) in enumerate([('BreadLoaf',.551,.027),('Cup',.012,-.26),
                                        ('Cup',-.427,.206),('Jug',-.351,-.17),('Bowl',.951,-.067)]):
            shop.add('table%d_%d'%(i,j),name,x+dx,y+dy,DATUM+.764,37*i+j*56)
    for j,name in enumerate(('Jug','Cup','Bowl','Cup','Jug','Weight_Bronze','Balance','Cup','OilLamp')):
        shop.add('counter%d'%j,name,1.23+j*.647,-6.557+.088*(-1)**j,1.058,j*27.)


PITCH=6.87
RISE=3.24
FACADE=-7.841


def lodging_bay(p,q,index,storey):
    from house import hardware,wood_window
    x=(index-1.5)*PITCH
    z=storey*RISE
    a,b=inset(p,q,x,FACADE,z)
    opened=index in ((1,2) if not storey else (0,2))
    wall='HoneyLime' if storey else 'PaleBrick'
    # Keep a deep return under the gallery. A dark panel is used only
    # at a closed leaf. The visitor can walk through every open frame.
    gap=1.54
    for s in (-1,1):
        v=s*(PITCH+gap)*.25
        w=(PITCH-gap)*.5
        a.box(wall,v,0,0,w,.374,RISE,.013,c=.848)
        b.box('Collision',v,0,0,w,.386,RISE)
        a.box('OldBrick',v,.171,.131,w,.189,.333,.017,c=.756,chip=.904)
        a.box('Bedrock',v,.191,.452,w,.193,.114,.011,c=.787,chip=.726)
        wood_window(a,v,.202,1.231,1.035,1.214,index,opens=index%2)
        for y in (-.244,.252):
            a.box('Cedar',s*.783,y,.011,.127,.167,2.273,.009,c=.721,grain=3,offset=True)
        a.box('Wood',s*.79,0,.034,.097,.498,2.311,.007,c=.796,grain=3)
    a.box(wall,0,0,2.33,gap,.375,RISE-2.33,.018,c=.845)
    b.box('Collision',0,0,2.33,gap,.387,RISE-2.33)
    a.box('Wood',0,0,2.213,gap+.537,.589,.229,.018,c=.731,grain=1,chip=.819)
    a.slab('Bedrock',0,0,DATUM+.013,1.615,.829,.173,.021,c=.804,chip=1.162)
    if not opened:
        hardware(a,0,.199,DATUM,1.511,2.167,'OldDoor')
        a.instance('RingPull',.517,.255,1.132,limit=46)
        b.box('Collision',0,0,0,1.571,.414,2.38)
        return
    # Leaf folds flat against the inside instead of intruding into the
    # gallery or the swept space around the entrance.
    leaf=a.sub(-.721,-.222,.128,-92)
    hardware(leaf,.694,0,0,1.399,2.064,'OldDoor')
    leaf.instance('RingPull',1.207,.054,1.053,limit=36)
    b.box('Collision',-.747,-.907,.03,.111,1.449,2.193)
    a.box('Lime',0,-5.749,DATUM,PITCH,.089,3.13,c=.734)
    for dx in (-1,1):
        u=dx*2.387
        if dx<0 or storey:
            a.instance('PlankBed',u,-4.2,DATUM,180,1.,71.)
            b.box('Collision',u,-4.2,0.,1.237,2.112,.912)
        else:
            a.instance('CypressCoffer',1.953,-5.17,DATUM,0.,1.,49.)
            a.instance('ReedBasket',1.494,-5.141,.778,36.,.851,23.)
            b.box('Collision',1.953,-5.17,0.,1.661,.779,.789)
        a.box('Wood',dx*3.284,-2.966,.619,.113,5.342,.143,.009,c=.727,grain=2)
    a.instance('ReadingTable',.015,-5.116,DATUM,0.,1.,45.)
    b.box('Collision',.015,-5.116,0.,1.165,.723,.949)
    a.instance('SpindleLamp',-.27,-5.123,.944,11.,.835,limit=32)
    a.instance('Bowl',.343,-5.084,.944,11.,.78,limit=32)
    for u in (-2.53,.0,2.53):
        a.box('Wood',u,-2.942,RISE-.241,.137,5.869,.153,.007,c=.726,grain=2)
    mat(a,.464,-2.956,DATUM+.009,2.014,2.155,(index+storey*2)%5)
    hang(a,0,-2.675,2.981,2.303,'Lamp_SilverDish',1.121,.727)
    lamp(a.pt(.17,-4.566,1.341),'Vesper',71,409,2050)


def gallery_stairs(p,q):
    # Local +X ascends towards the north. Eighteen sawn oak treads, two
    # stringers and a level return, with the proxy ramp below the nosings.
    run=5.76
    first=4.955
    at=-3.027
    a,b=inset(p,q,first,at)
    w=1.903
    for j in range(18):
        u=(j+.5)*run/18.
        z=RISE*(j+1)/18.+DATUM
        a.slab('Cedar',u-.027,0,z,run/18.+.041,w,.091,.011,c=.731+.014*(j%6),grain=2,chip=.6,offset=True)
        a.box('Panel',u-.168,0,z-.211,.054,w,.151,.008,c=.665,grain=2)
        for s in (-1,1):
            a.drum('Iron',u,s*.783,z-.002,.016,.006,n=7)
    b.profile('Collision',[(-.13,-.176),(run+.123,-.176),(run+.123,RISE+DATUM),
              (run-.158,RISE+DATUM),(-.121,.112)],0.,w-.049)
    for s in (-1,1):
        y=s*(w*.5-.053)
        a.profile('OldDoor',[(0.,-.023),(run,-.023),(run,RISE),(0.,.041)],y,.136,.697)
        b.profile('Collision',[(-.017,-.11),(run+.043,-.11),(run+.043,RISE+1.133),(-.017,1.17)],y,.157)
        for offset,diameter in ((.177,.139),(1.103,.106)):
            a.beam('Wood',(-.113,y,offset),(run+.056,y,RISE+offset+.083),diameter,diameter,c=.769)
        for k in range(10):
            u=k*run/9.;z=k*RISE/9.
            a.box('Cedar',u,y,z+.074,.103,.101,1.089,.007,c=.774,grain=3)
            if not k%3:a.round('Wood',u,y,z+1.19,.103,.14,n=10,c=.807)
    # Keep a continuous return at the top and block only the unguarded drop.
    x=(first+run+13.746)*.5
    w=13.746-first-run
    p.slab('FloorBoard',x,-3.55,RISE+DATUM,w,3.102,.173,.012,c=.843,grain=1)
    q.slab('Collision',x,-3.55,RISE+DATUM,w+.032,3.143,.201)
    rail(p,q,x,-2.037,RISE+DATUM,w)
    a,b=inset(p,q,first+run,-4.531,0,90)
    rail(a,b,0,0,RISE+DATUM,1.18)
    for u in (first+run+.085,13.519):
        post(p,q,u,-2.019,0.,RISE,.211)
    p.box('Wood',x,-2.034,RISE-.247,w,.167,.189,.013,c=.771,grain=1)


def inn():
    from headland import lantern
    p,q=point_pair('UpperLodging',*INN)
    w=PITCH*4
    paving(p,q,0,-6.962,w+.976,14.277,'Shady',-.019,.825)
    # Gate and the court walls. Carts enter from the narrow street.
    plain_opening(p,q,0,0,r=1.728,height=2.632,tall=5.041,depth=1.067,
                  body='Battered',accent='Limestone',finish='Cream')
    for s in (-1,1):
        support_wall(p,q,s*8.695,0,11.84,0,3.019,'OldBrick',roots=False)
        support_wall(p,q,s*14.287,-7.158,14.341,s*90,3.295,'Battered',roots=False)
        p.box('OldBrick',s*14.258,-9.264,2.721,.536,9.279,3.893,.019,c=.798)
        q.box('Collision',s*14.258,-9.264,2.718,.543,9.282,3.906)
        lantern(p,s*5.156,.301,-.173,0.)
        for k in range(3):
            u=s*(4.917+k*3.768)
            f=p.sub(u,.294,.93)
            f.arch('Cream',0,0,.68,.641,.176,.128,c=.797,n=18)
            f.voussoirs('RedBrick',0,.047,.68,.643,.168,.093,15,'Blocks',4)
            f.box('Limestone',0,.071,-.146,1.619,.354,.176,.019,c=.821,chip=.84)
            for k1 in (-1,1):f.box('PaleBrick',.694*k1,.049,0.,.174,.132,.717,.01,c=.853)
    p.box('OldBrick',0,-13.837,-.513,w+.719,.441,7.017,.021,c=.797)
    q.box('Collision',0,-13.837,-.517,w+.719,.448,7.023)
    paving(p,q,0,-10.371,w+.432,6.592,'Flags',DATUM-.004,.778)
    p.slab('FloorBoard',0,-9.387,RISE+DATUM,w+.551,8.793,.173,.013,c=.808,grain=1)
    q.slab('Collision',0,-9.387,RISE+DATUM,w+.553,8.796,.194)
    for j in range(5):
        x=(j-2)*PITCH
        p.box('HoneyLime' if j%2 else 'OldBrick',x,-10.734,.025,.246,5.893,6.496,.012,c=.747)
        q.box('Collision',x,-10.734,-.03,.268,5.924,6.61)
    for i in range(4):
        for k in (0,1):lodging_bay(p,q,i,k)
    # The upper timber passage reaches the rooms on the west side.
    for i in range(9):
        x=(i-4)*PITCH*.5
        post(p,q,x,-5.131,.0,RISE-.076,.193)
        post(p,q,x,-5.131,RISE+DATUM,3.213,.164)
        for k in (0,1):
            z=RISE*(k+1)
            p.box('Wood',x,-6.372,z-.218,.178,3.331,.191,.014,c=.758,grain=2)
            for s in (-1,1):
                if i+s<0 or i+s>8:continue
                p.beam('Cedar',(x,-5.131,z-.811),(x+.783*s,-5.131,z-.173),.116,.126,c=.762)
        if i<7:rail(p,q,x+PITCH*.25,-5.131,RISE+DATUM,PITCH*.5)
        if i%2:
            hang(p,x,-6.011,RISE-.083,2.427,'Lamp_SilverDish',1.09,.749)
            lamp(p.pt(x,-6.031,2.282),'Vesper',65,471,2120)
    p.box('Wood',0,-5.131,RISE-.164,w+.59,.268,.184,.016,c=.715,grain=1)
    p.box('Wood',0,-5.131,2*RISE-.093,w+.63,.253,.19,.013,c=.791,grain=1)
    hipped_roof(p.sub(0,-9.423),w+.648,9.344,2*RISE+.131,.53,.346,.427,'TileShade',1)
    q.box('Collision',0,-9.436,2*RISE-.058,w+.722,9.679,.264)
    gallery_stairs(p,q)
    # A sheltered unloading bay opposite the guest stair.
    f,g=inset(p,q,-9.088,-.283,0,180)
    canopy_roof(f,8.873,3.52,2.701,.562,'Tiles')
    for u in (-4.082,0,4.082):
        post(f,g,u,3.281,.007,2.589)
        f.beam('Wood',(u,.059,3.022),(u,3.514,2.566),.117,.134,c=.758)
    for i,(x,y,key) in enumerate([(-3.17,.958,'PlankBox'),(-2.243,1.066,'OpenCrate'),
                                  (1.769,2.076,'Cooperage'),(2.672,1.437,'Storage'),(3.527,1.1,'ReedGrain')]):
        f.instance(key,x,y,-.009,i*17,1.11,limit=52)
        g.box('Collision',x,y,-.066,.716,.668,.539 if i<2 else .855)
    bench(f,g,-.336,.699,2.26,.741,.704)
    f.instance('ReedFruit',-.831,.703,.776,32,.956,limit=38)
    paired(p,q)

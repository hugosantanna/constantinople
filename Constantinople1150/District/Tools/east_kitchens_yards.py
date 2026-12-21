"""East arcade, fruit walk and working service courts."""
from math import pi, sin

from east_garden_plants import _plant, _tree, herb_beds
from east_kitchens_craft import arcade, backed, bench, both, cap, cask, shell, table, vinegar
from east_kitchens_levels import GALLERY, HIGH, LOW, WINE
from first_hill_garden import overgrown, pot, vine
from palace_mason import lantern, pair


def fruit(p,q,x,y,k,alt=0):
    """Small fruit tree in a watered masonry tub."""
    # Stay within the planter even on the narrow portico. The tree and
    # visible watering hollow replace the usual scatter of nine shrubs.
    r=.938*k
    p.drum('PalatineBlock',x,y,-.017,r,.361,n=14,b=.017,c=.761)
    p.drum('OldBrick',x,y,.117,r+.009,.079,n=14,c=.761)
    p.drum('ClayLoam',x,y,.341,r-.091,.03,n=16,c=.546)
    p.ring('Limestone',x,y,.357,r-.077,.094,22,6,c=.864)
    p.drum('ClayLoam',x,y,.363,r*.641,.014,n=14,c=.283)
    q.drum('Collision',x,y,-.041,r+.016,.461,n=12)
    f=p.sub(x,y,.357,73.*alt+39.,k)
    _plant(f,'FruitTree'+str(alt),_tree,119.,bool(alt))
    q.drum('Collision',x,y,.288,.164*k,1.779*k,n=9)


def awning(p,q,w,d,h,n=5,dye='WardEastCloth'):
    """Timber frame carrying a striped, sagging cloth canopy.
    Local +Y is the low side. Local Y=0 is the back rail.
    """
    for s in (-1,1):
        for y,z in ((0.,h+.797),(d,h)):
            u=s*(w*.5-.036)
            both(p,q,'Cedar',u,y,-.017,.137,.153,z+.122,.818)
            p.drum('Bronze',u,y,z-.111,.117,.143,n=8)
            p.beam('WardEastTimber',(u,y,z-.732),(u-.649*s,y,z-.029),.083,.097)
        p.beam('Cedar',(s*w*.5,0.,h+.791),(s*w*.5,d,h),.094,.119)
    for y,z in ((0.,h+.792),(d,h)):
        p.box('Wood',0.,y,z-.076,w+.198,.134,.129,.01,c=.711,grain=1)
    def pt(x,t):
        return (x,t*d,h+.072+.797*(1.-t)-.227*sin(t*pi)
                -.082*sin(pi*(x/w+.5))+.026*sin(17.*x+t)*sin(t*pi))
    for i in range(n*3):
        x0=w*(i/(n*3)-.5)
        x1=x0+w/(n*3)
        mat=dye if (i//3)%2==0 else 'MilkCloth'
        tint={'OiledCloth':(194,86,57),'WardEastCloth':(74,132,126),
              'WardFirsthillCloth':(142,68,69)}.get(mat,(224,211,179))
        for j in range(8):
            a,b=j/8.,(j+1)/8.
            v=[pt(x0,a),pt(x1,a),pt(x1,b),pt(x0,b)]
            p.face(mat,v,tint)
            p.face(mat,[(x,y,z-.014) for x,y,z in v[::-1]],tuple(round(.84*v) for v in tint))
        edge=[]
        for x in (x0,x1):
            xx,y,z=pt(x,1.)
            edge.append((xx,y+.089,z-.206-.067*sin(x*9.78)))
        p.face(mat,[pt(x1,1.),pt(x0,1.),*edge],tint)
        p.rod('Rope',edge[0],edge[1],.012,n=5,c=.713)


def gallery(p,q):
    """A tall open passage below the vineyard walk. Y points out to the lane."""
    pt=(94.403,283.771,GALLERY,-90.)
    t,b=p.sub(*pt),q.sub(*pt)
    h=7.338
    arcade(t,b,38.51,7,h-.013,4.107,2.346,both_faces=True)
    for i in range(-3,4):
        u=i*38.51/7
        # The flared ends carry cross timbers below the stone terrace deck.
        t.box('Cedar',u,-2.963,h-.374,.244,6.107,.369,.015,c=.711,grain=2)
        for y in (-5.674,-.419):
            t.box('PalatineBlock',u,y,h-.763,.504,.824,.413,.026,c=.786)
        if i%2==0:
            lantern(t,u,-2.681,h-.362,2.745,1.162,'Flask',181)
            for j in (-1,0,1):
                cask(t,b,u+1.092*j,-5.113,.946+.138*(j==1),i==0 and j<0)
        elif i==-1:
            table(t,b,u,-5.038,.0,'weigh')
        else:
            backed(t,b,u,-5.363,3.631,'jars' if i>0 else 'flour')
    for u in (-18.97,-10.282,.37,10.271,18.911):
        t.box('OldBrick',u,-5.681,.0,.564,.536,h-.024,.022,c=.747)
        b.box('Collision',u,-5.67,.0,.551,.492,h)
    for i in (-2,0,3):
        u=(i-.259)*5.5
        overgrown(t,u,.457,9.046,0.,.952+.096*(i==3),(i+3)%3)
    for i in (-2,0,2):
        u=5.395*i
        s,r=t.sub(u,9.795,.0,180.),b.sub(u,9.795,.0,180.)
        if not i:
            awning(s,r,7.308,1.831,2.941,7)
            table(s,r,0.,1.019,.0,'wine')
            cask(s,r,-2.805,1.139,.853)
            s.instance('Ware_Amphora_Tall',2.684,1.281,.0,57.,1.386,limit=46.)
        else:
            fruit(s,r,.0,.261,.811,int(i>0))
            bench(s,r,3.193,.018,0.)
    # Face the stairwell with brick bands and shallow supports.
    for y,a in ((256.442,0.),(263.956,180.)):
        f=p.sub(90.759,y,GALLERY,a)
        for z in (3.907,6.948,7.632):
            f.box('PaleBrick',0.,.024,z,7.821,.116,.244,.011,c=.771)
        for s in (-1,1):
            f.box('PalatineBlock',s*3.611,.043,3.361,.392,.182,4.443,.021,c=.86)


def produce(p,q):
    """Shaded fruit and greens tables above the cool lane."""
    at=(80.381,284.669,HIGH,90.)
    t,b=p.sub(*at),q.sub(*at)
    shell(t,b,22.276,8.481,4.134,'WardEastPlaster',2,5)
    cap(t,b,22.276,8.481,4.134,'MarlPans',.293)
    for u in (-10.997,-5.567,.0,5.567,10.997):
        both(t,b,'Cedar',u,4.212,.0,.248,.242,3.992)
        t.box('PalatineBlock',u,4.212,.0,.474,.412,.331,.016,c=.693)
        for s in (-1,1):
            if abs(u+s)>11.:continue
            t.beam('Cedar',(u,4.212,2.805),(u+s*1.071,4.212,4.047),.14,.152)
    for side in (-1,1):
        table(t,b,side*7.988,3.383,0.,'herbs' if side>0 else 'weigh',4.137)
        backed(t,b,side*7.946,-3.541,4.836,'jars' if side>0 else 'flour')
        # Fruit baskets under a lattice, with hanging bundles of herbs.
        v=2.978*side
        table(t,b,v,-2.321,0.,'wine' if side>0 else 'supper',4.449)
        lantern(t,side*4.773,.089,4.107,.614,.852,'Hood',145)
        for j in range(3):
            t.instance(('ReedFruit','ReedGrapes','ReedGreen')[j],v+(j-1)*1.015,3.601,
                       .007,71.*j,1.419,limit=38.)
        vine(t,side*11.157,4.586,.0,0.,1.143)
        awning(t.sub(side*8.263,4.49),b.sub(side*8.263,4.49),5.296,2.693,2.863,7,
               'OiledCloth' if side==1 else 'WardEastCloth')
    for j,y in enumerate((268.245,276.538,283.514,290.32,299.812)):
        fruit(t,b,y-284.669,-9.979,.92+.167*(j%2),j%2)
    for y in (272.266,279.827,294.717):
        bench(t,b,y-284.669,-10.097,.0)
    for j,y in enumerate((254.748,254.71)):
        fruit(t,b,y-284.669,-1.215-8.225*j,.718,j%2)


def above():
    with pair('KitchenArcade') as (p,q):
        gallery(p,q)
    with pair('KitchenGreengrocer') as (p,q):
        produce(p,q)
        herb_beds(p.sub(49.6,291.2,HIGH,180.,.956))
        a,b=p.sub(z=HIGH),q.sub(z=HIGH)
        for i,(x,y,k) in enumerate(((20.246,264.439,.85),(20.4,252.113,1.11),
                                    (56.79,253.604,1.099),(58.391,265.254,.862),
                                    (58.44,284.032,.914),(70.926,297.441,.85))):
            fruit(a,b,x,y,k,i%2)
        for x in (24.044,51.956):
            vine(a,x,265.305,.012,0.,1.294)
        for j,x in enumerate((24.991,29.25,34.944,41.077,46.788,50.789)):
            pot(a,x,265.579,.0,('rose','iris','herbs')[j%3],j*88.,1.119)
        pot(a,25.886,265.423,.0,'herbs',137.,.731)
        for j,y in enumerate((247.232,249.879)):
            awning(a.sub(63.654+j*4.718,y),b.sub(63.654+j*4.718,y),4.265,2.743,
                   2.707,5,'OiledCloth' if j else 'WardEastCloth')
        table(a,b,63.633,248.657,0.,'weigh')
        table(a,b,68.314,251.408,0.,'supper')
        for x in (21.252,54.927):
            bench(a,b,x,260.22,90.)


def handcart(p,q,x,y,a,k=1.19):
    at=(x,y,.011,a,k)
    p.instance('Ware_HandCart',*at,limit=61.)
    b=q.sub(*at)
    b.box('Collision',-.042,.0,.0,1.242,.982,.824)
    b.box('Collision',1.027,.0,.314,1.086,.679,.182)


def trough(p,q):
    """Raised treading floor, a channel and lower receiving vat."""
    both(p,q,'Rubble',.0,.0,-.022,4.526,3.057,.581,.819)
    p.slab('PalatineVein',.0,.0,.611,4.623,3.168,.144,.016,c=.813)
    for s in (-1,1):
        both(p,q,'PalatineBlock',s*2.18,.0,.581,.199,3.087,.383)
        both(p,q,'PalatineBlock',s*1.128,1.427,.581,1.906,.209,.383)
        both(p,q,'Cedar',s*1.794,-1.677,-.033,.231,.211,2.527,.801)
        p.beam('Cedar',(s*1.794,-1.679,1.731),(s*1.146,-1.676,2.413),.105,.139)
    both(p,q,'PalatineBlock',.0,-1.418,.581,4.257,.216,.383)
    p.box('Cedar',.0,-1.683,2.335,4.488,.211,.171,.014,c=.827,grain=1)
    for x in (-1.342,.0,1.342):
        p.rod('Rope',(x,-1.688,2.427),(x,-1.179,1.584),.026,n=8)
        p.rod('Rope',(x,-1.179,1.584),(x,-1.015,1.539),.03,n=8)
        p.rod('Rope',(x,-1.015,1.539),(x,-.516,2.44),.026,n=8)
        p.rod('Cedar',(x,-1.717,2.41),(x,-.463,2.41),.069,n=8)
    for j in range(4):
        p.instance('ReedGrapes',-1.648+.713*(j//2),-.976+.795*(j%2),
                   .605,59.*j,1.151,limit=39.)
    # A little must remains on the floor and drains through the centre
    # channel. Broken edges leave patches of clean stone between skins.
    rim=((-.103,1.287),(-.278,1.036),(-.496,.974),(-.449,.745),(-.568,.481),
         (-.253,.367),(-.176,.148),(-.282,.09),(-.231,-.104),(.068,-.08),
         (.262,-.111),(.461,-.353),(.754,-.269),(.862,-.046),(1.173,.097),
         (1.551,.104),(1.432,.341),(1.639,.637),(1.36,.838),(1.129,.747),
         (.818,1.034),(.531,.952),(.392,1.111),(.189,1.158),(.107,1.287))
    for j,v in enumerate(rim):
        p.face('GeorgeWine',[(.559,.453,.616),(*rim[j-1],.616),(*v,.616)],.664)
    for j in range(14):
        a=p.sub(1.741+.139*sin(j*2.387),.058+.119*sin(j*3.737),.607,69.*j)
        a.round('GeorgeWine',.0,.0,.0,.027,.049,7,.63+.024*(j%6))
    p.rod('Stem',(1.724,.091,.621),(1.837,.179,.633),.009,n=6)
    p.beam('Limestone',(0.,1.177,.555),(.0,2.097,.516),.313,.107,c=.739)
    p.beam('GeorgeWine',(.0,1.212,.611),(.0,2.069,.573),.087,.009,c=.719)
    p.rod('GeorgeWine',(.0,2.071,.573),(.0,2.171,.432),.021,n=7,c=.637)
    for s in (-1,1):
        p.beam('Limestone',(s*.121,1.176,.623),(s*.121,2.106,.585),.077,.134,c=.744)
    p.lathe('Limestone',0.,2.261,-.015,[(0.,.478),(.051,.631),(.521,.734),
            (.552,.719),(.557,.609),(.119,.507)],21,c=.798)
    q.drum('Collision',0.,2.261,-.012,.728,.565,12)
    p.drum('GeorgeWine',0.,2.261,.421,.584,.017,n=19,c=.623)
    # Basket carriers climb either side of the runnel. The dry central
    # gap remains open for the receiving vessel and its spout.
    for s in (-1,1):
        u=s*1.638
        for j in range(5):
            p.slab('PalatineBlock',u,1.739+.329*j,.963-.193*j,1.052,.328,.204,.011,
                   c=.736+.038*j)
            if j<4:
                p.box('Rubble',u,1.739+.329*j,-.027,1.026,.322,.811-.193*j)
        q.sub(u,3.193,.0,-90.).profile('Collision',[(.0,-.035),(1.621,-.035),
                                                     (1.621,.965),(.0,.092)],.0,1.039)


def winehouse(p,q):
    """Low western annex. The north-facing bays look towards the staff stair."""
    at=(32.472,347.921,WINE,180.)
    t,b=p.sub(*at),q.sub(*at)
    shell(t,b,26.592,10.768,4.436,'HearthChalk',2,4)
    arcade(t.sub(y=5.384),b.sub(y=5.384),26.592,5,4.411,2.531,1.163,
           'PalatineBond','ArchBrick',True)
    cap(t,b,26.592,10.768,4.436,'RosePans',.302)
    trough(t.sub(-5.19,-1.629),b.sub(-5.19,-1.629))
    table(t,b,5.333,3.676,.0,'wine',4.123)
    table(t,b,10.707,3.882,.0,'weigh',3.726)
    backed(t,b,6.143,-4.584,6.7,'jars')
    for j in range(3):
        for i in range(4):
            cask(t,b,-11.973+1.215*j,-3.924+1.267*i,1.058+.134*(j==2),i==3 and j==1)
    for u in (-9.117,-1.723,7.977):
        lantern(t,u,1.614,4.402,1.17,.933,'Hood',171)
    for j in range(5):
        v=t.sub(10.526+(j%2)*.774,-4.264+j*.812,.0,j*61.)
        vinegar(v,1.17)
        b.drum('Collision',10.526+(j%2)*.774,-4.264+j*.812,.0,.378,1.164,9)
    for i,x in enumerate((-13.328,-7.892,2.673,13.307)):
        vine(t,x,5.849,.0,0.,1.128+.082*(i%2))
    for x in (-7.832,9.21):
        overgrown(t,x,5.773,4.369,.0,.647,2 if x>0. else 0)
    for j,(x,y) in enumerate(((11.471,13.696),(1.328,13.412),(-13.781,16.373),
                             (-16.912,-.141),(13.448,9.071))):
        fruit(t,b,x,y,.917+.133*(j%2),j%2)
    handcart(t,b,-8.441,8.596,154.)
    for j in range(3):
        cask(t,b,-9.694+1.132*j,10.451,.92)
    # A low freestanding shade on the walk leading to the press.
    s,r=t.sub(-15.113,11.219,0.,-90.),b.sub(-15.113,11.219,0.,-90.)
    awning(s,r,5.314,2.997,2.695,7,'WardFirsthillCloth')
    table(s,r,.0,1.483,.0,'wine')
    for j in (0,1):
        pot(t,3.797-j*.562,6.144,.0,('iris','rose')[j],-41.+38.*j,.871)


def store(p,q):
    """Cask store shaded by the terrace, well below the street."""
    at=(83.462,330.493,-8.113,-90.)
    t,b=p.sub(*at),q.sub(*at)
    shell(t,b,15.527,7.722,3.911,'PalatineBond',2)
    cap(t,b,15.527,7.722,3.911,'WeatheredPans',.269)
    for x in (-7.784,-2.588,2.588,7.784):
        both(t,b,'Cedar',x,3.891,.0,.246,.218,3.841)
        for s in (-1,1):
            if abs(x+s)>8.:continue
            t.beam('WardEastTimber',(x,3.891,2.534),(x+.931*s,3.891,3.782),.168,.192)
    for sign in (-1,1):
        u=sign*5.084
        backed(t,b,u,-3.143,4.093,'jars' if sign==1 else 'flour')
        for i in range(2):
            for j in range(3):
                cask(t,b,u+(j-1)*1.121,-1.537+i*1.123,1.081+.1*(j==2),i==1 and j==2)
        lantern(t,u,2.319,3.872,.614,.77,'Flask',188)
    table(t,b,.0,-2.737,.0,'weigh')
    cask(t,b,6.648,2.912)
    cask(t,b,5.611,2.575,.868)
    handcart(t,b,-4.586,6.443,34.)
    overgrown(t,-9.346,6.873,5.043,90.,.692,1)
    vine(t,-7.774,4.248,.0,.0,1.038,'ivy')
    for j in range(4):
        t.instance('Ware_Box_Wooden',3.114+(j//2)*.963,6.371+(j%2)*.769,
                   -.005,5.*j,1.389,limit=41.)
    b.box('Collision',3.582,6.741,.0,1.914,1.571,.477)
    fruit(t,b,-7.091,10.693,.751,1)
    pot(t,7.674,4.471,.0,'herbs',19.,1.42)


def stairs(p,q):
    """Flank the landings with water, shade and wall planting."""
    t,b=p.sub(z=LOW),q.sub(z=LOW)
    for i,y in enumerate((326.061,335.69,347.8)):
        overgrown(t,53.386,y,4.462,-90.,.847+.077*(i%2),i)
    for x in (58.136,71.775):
        # Sculpted pier, shallow trough and a single open lion-free spout.
        a,r=t.sub(x,303.621),b.sub(x,303.621)
        both(a,r,'PalatineBlock',.0,.0,-.037,2.643,.334,4.389,.743)
        a.box('PalatineVein',.0,.074,3.731,2.992,.531,.232,.026,c=.793)
        a.drum('PalatineBlock',.0,.799,.002,1.029,.627,n=14,c=.828)
        a.ring('Limestone',.0,.799,.671,.946,.113,23,8,c=.853)
        a.drum('Water',.0,.799,.615,.88,.049,n=22,c=.656)
        r.drum('Collision',.0,.799,.0,1.067,.739,n=12)
        a.rod('Bronze',(.0,.116,1.511),(.0,.693,1.511),.079,n=9)
        a.rod('Water',(.0,.671,1.511),(.0,.671,.621),.019,n=6)
        a.ring('Bronze',.0,.661,1.482,.067,.016,11)
        for s in (-1,1):
            pot(a,1.681*s,.751,.0,'iris',-38.*s,.918)
    overgrown(t,78.042,303.611,5.389,.0,.846,1)
    overgrown(t,84.363,303.611,5.389,.0,.982,0)
    at=(54.634,337.085,.0,-90.)
    a,r=t.sub(*at),b.sub(*at)
    awning(a,r,8.644,3.321,2.966,9,'WardEastCloth')
    for s in (-1,1):
        table(a,r,s*2.091,2.557,.0,'bread' if s<0 else 'weigh')
        pot(a,s*4.189,3.783,.0,'herbs',73.,1.293)
    for i,(x,y) in enumerate(((56.822,325.619),(56.951,348.223),(73.734,327.816),
                              (73.275,337.492),(74.112,350.108),(81.162,307.866),
                              (101.946,350.441))):
        fruit(t,b,x,y,1.026+.169*(i%2),i%2)
    for y in (331.907,341.964):
        bench(t,b,73.511,y,90.)
        pot(t,74.016,y+1.783,.0,'rose',84.,.969)
    handcart(t,b,73.633,308.34,127.)
    at=(87.321,353.878,.0,180.)
    a,r=t.sub(*at),b.sub(*at)
    awning(a,r,9.227,3.861,2.838,11,'OiledCloth')
    table(a,r,1.092,3.014,.0,'weigh')
    for x,y in ((-3.719,1.06),(-2.576,1.003),(-3.419,2.478)):
        cask(a,r,x,y,.946)
    handcart(t,b,95.038,350.763,21.)


def shade(p,q):
    """A last row of trees and a small open fruit yard by the pantry stair."""
    t,b=p.sub(z=HIGH),q.sub(z=HIGH)
    for i,(x,y) in enumerate(((21.246,305.231),(21.252,313.469),(21.717,321.133),
                               (33.797,319.671),(43.692,307.819),(50.527,309.614))):
        fruit(t,b,x,y,1.068+.088*(i%2),i%2)
    at=(35.172,309.247,.0,90.)
    a,r=t.sub(*at),b.sub(*at)
    awning(a,r,7.2,3.264,3.087,9,'WardEastCloth')
    table(a,r,-1.361,2.369,.0,'wine')
    cask(a,r,1.388,.995,.983)
    cask(a,r,2.498,1.573,1.061,True)
    bench(t,b,46.819,306.532,.0)
    handcart(t,b,21.634,308.931,13.)
    handcart(t,b,31.779,268.161,22.)
    for j,(x,y) in enumerate(((24.244,278.854),(49.257,280.812),(58.244,299.826),
                               (71.938,266.967),(58.816,270.088))):
        fruit(t,b,x,y,.735+.17*(j%2),j%2)
    # An inset paving band draws the eye towards the south steps.
    for s in (-1,1):
        for j in range(25):
            t.slab('PalatineBlock',65.+s*3.289,265.064+j*1.528,.006,.379,1.509,.063,.005,
                   c=p.rng.uniform(.672,.852),offset=True)
        for j in range(30):
            t.slab('PalatineBlock',17.225+j*1.491,274.9+s*3.329,.006,1.472,.374,.063,.005,
                   c=p.rng.uniform(.672,.852),offset=True)


def below():
    with pair('KitchenPress') as (p,q):
        winehouse(p,q)
    with pair('KitchenStore') as (p,q):
        store(p,q)
    with pair('KitchenCrossing') as (p,q):
        stairs(p,q)
        shade(p,q)
        street(p)


def paving(a,length,width=6.17):
    """Offset limestone courses with patched stones and chipped edges."""
    rows=6
    d=width/rows
    for j in range(rows):
        y=(j+.5-rows*.5)*d
        x=.0
        end=length
        while x<end-.01:
            u=a.rng.uniform(1.178,1.991)
            if j%2 and x==.0:u*=.593
            if end-x<u+.541:u=end-x
            m='PalatineBlock' if a.rng.random()<.081 else 'RegiaPatch'
            tint=a.rng.uniform(.632,.79)
            if j in (1,4):tint*=.908
            z=a.rng.uniform(.007,.012)
            a.slab(m,x+u*.5,y,z,u-.015,d-.014,.039,.006,c=tint,chip=.91,offset=True)
            x+=u


def street(p):
    # Stay under the nosing of the first step at each change of grade.
    for x,y,z,yaw,length in ((16.121,274.9,HIGH,0.,45.663),
                              (65.,264.332,HIGH,90.,39.186),
                              (65.,313.461,LOW,90.,41.958),
                              (53.587,317.,LOW,.0,8.214),
                              (68.183,317.,LOW,.0,10.226)):
        paving(p.sub(x,y,z,yaw),length)

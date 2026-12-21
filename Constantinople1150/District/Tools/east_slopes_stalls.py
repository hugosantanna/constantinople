"""The court above the honey road and its separate wax-receiving house.

The Book of the Eparch, IX.6 and XI.1–3, informed a distinction between
the honey stall and the taper workshop. The building plan is interpretive.
"""
from math import cos, pi, sin, tau

from east_magnaura_craft import bench, cistern, grille, portal, roof, window
from east_magnaura_work import coffer, writing
from east_slopes_craft import bouquet, canvas, counter, frame, loft, trough, vessel
from east_slopes_roads import MARKET
from palace_mason import pair, lantern


def garland(t,x,y,z,r,pick=0):
    f=t.sub(x,y,z)
    for i in range(12):
        a,b=i*tau/12,(i+1)*tau/12
        u,v=r*cos(a),r*sin(a)
        f.rod('VineGreen',(u,0,v),(r*cos(b),0,r*sin(b)),.046,n=7)
        f.instance('Bloom'+str((i+pick)%3),u,.018,v-.08,i*78.,
                   k=.865+.124*(i%4),limit=29.)
        if i%3:
            f.rod('EarthGreen',(u,.057,v),(u*1.22,.082,v*1.19),.039,n=6,end=.006)
    f.rod('RedCord',(0,0,r),(0,0,r+.146),.014,n=6)


def scales(t):
    # Balance beam, two small pans, four weights and an offset pivot.
    t.slab('PalaceOak',0,0,.091,.732,.382,.081,.018,grain=1)
    t.lathe('Bronze',0,0,.079,[(0,.103),(.131,.05),(.766,.026),(.825,.048)],9)
    t.rod('DullGold',(-.451,0,.836),(.451,0,.856),.022,n=8)
    for s in (-1,1):
        f=t.sub(.411*s,0,.34+.009*s)
        f.lathe('Bronze',0.,0.,0.,[(0.,.094),(.039,.138),(.06,.162)],12)
        for i in range(3):
            f.rod('Flax',(.159*cos(tau*i/3),.159*sin(tau*i/3),.06),
                  (0,0,.506),.007,n=5)
        for i in range(2):
            f.drum('Bronze',-.122*s,.277-.199*i,-.34-.009*s,.059-i*.013,.079-i*.021,8)


def wax_store(p,q):
    """A fixed shop behind a public door. Stock is received through the side."""
    t,b=p.sub(258.616,298.53),q.sub(258.616,298.53)
    h=4.152
    for i in (-1,0,1):
        f,c=t.sub(i*4.659),b.sub(i*4.659)
        if i:
            window(f,c,4.659,h,1.032,1.554,2.06,.468,'HoneyLime')
            for s in (-1,1):
                f.box('Shutter',1.448*s,.266,1.042,.623,.124,1.526,.012,c=.826)
            f.box('Cedar',i*2.124,.192,-.036,.224,.282,h+.036,.016,grain=3)
            f.box('PalatineBlock',0,.206,.019,4.618,.346,.523,.014,c=.899,offset=True)
        else:
            portal(f,c,4.659,h,2.742,2.437,.519,'HoneyLime',.854,True)
    for i in (-1,1):
        wall=t.sub(i*6.757,-5.25,0.,90.*i)
        solid=b.sub(i*6.757,-5.25,0.,90.*i)
        if i>0:
            portal(wall,solid,10.5,h,2.571,2.559,.449,'PalatineBond',.716)
        else:
            window(wall,solid,10.5,h,1.416,1.449,2.387,.431)
    t.box('PalatineBond',0,-10.27,-.041,13.878,.483,h+.064,offset=True)
    b.box('Collision',0,-10.27,-.021,13.881,.469,h+.043)
    for x in (-6.091,0.,6.091):
        t.box('Cedar',x,-5.201,h-.288,.185,10.478,.285,.012,grain=2)
        for s in (-1,1):
            if not x and s>0:
                continue  # The middle tie bears directly on the arch crown.
            t.beam('Wood',(x,-5.23+s*5.054,h-1.46),
                   (x,-5.23+s*3.844,h-.236),.127,.161)
    loft(t,b,13.998,10.505,h,'EarthGreen')
    roof(t,b,0,-5.217,14.033,10.53,h+2.79,'WeatheredTiles',.412,.376)
    t.box('PalatineBond',-4.93,-7.116,h+2.772,.84,.921,2.814,.021,c=.763,offset=True)
    t.slab('PalatineBlock',-4.93,-7.116,h+5.676,.983,1.021,.223,.026)
    # A wax roundel with slender taper silhouettes. No heraldic emblems.
    f=t.sub(-1.887,.821,2.66)
    f.rod('Iron',(0,-.636,.817),(0,.234,.817),.034,n=7)
    f.rod('DullIron',(0,.056,.826),(0,.056,.582),.018,n=6)
    f.rod('PalaceOak',(0,-.043,.244),(0,.125,.244),.362,n=12)
    for i in range(3):
        f.box('WaxIvory',(i-1)*.112,.143,.052,.062,.045,.309-.059*abs(i-1))
        f.round('Giallo',(i-1)*.112,.151,.413-.063*abs(i-1),.036,.076,n=7)
    # Cold stock trays and a parchment tally. No cooking fire at the stall.
    slab=counter(t,b,-3.646,-8.613,4.668,h=.95)
    for i in range(5):
        for j in range(1+i%3):
            x=-1.795+i*.863
            z=.143*j
            slab.drum('Beeswax',x,0,z,.338,.141,14,c=.811+i*.038)
            slab.drum('HoneyLime',x,0,z+.139,.284,.009,14,c=.683)
            slab.box('RedCord',x,0,z+.147,.057,.562,.007,c=.749)
    counter(t,b,4.622,-2.084,2.932,0.,'Indigo')
    writing(t,4.187,-2.089,.946)
    coffer(t,b,5.348,-8.966)
    # A stand and rows of suspended pairs of tapers in the workshop.
    for x in (-5.579,-1.916):
        t.box('Cedar',x,-6.658,.008,.137,.174,2.549,.012,grain=3)
        t.box('Wood',x,-6.658,.01,.339,.794,.17)
        b.box('Collision',x,-6.658,.008,.226,.409,2.553)
    t.box('PalaceOak',-3.756,-6.655,2.476,3.983,.184,.151,.013,grain=1)
    for j in range(15):
        x=-5.34+j*.225
        h0=t.rng.uniform(.656,.997)
        for s in (-1,1):
            t.rod('Flax',(x,-6.655,2.558),(x+.043*s,-6.539,2.141),.013,n=5)
            t.drum('WaxIvory',x+.043*s,-6.539,2.162-h0,.036,h0,n=8,top=.025)
    b.box('Collision',-3.731,-6.638,.117,3.836,.399,2.468)
    # An unlit dipping vessel with a lipped mouth beside the racks.
    t.drum('PalatineBlock',-4.887,-3.742,-.034,.743,.576,12)
    t.lathe('Bronze',-4.887,-3.742,.521,[(0.,.481),(.485,.56),(.611,.501),(.666,.561)],16)
    t.ring('Bronze',-4.887,-3.742,1.171,.532,.046,n=18)
    t.drum('Beeswax',-4.887,-3.742,1.107,.526,.035,22)
    b.drum('Collision',-4.887,-3.742,.005,.739,1.226,n=10)
    bench(t,b,-4.416,-1.137,w=2.956)
    for x in (-2.272,2.762):
        lantern(t,x,-4.894,3.973,.85,.89,'Hood',151,601)
    for x,y in ((261.461,289.531),(270.746,298.351),(253.286,299.527)):
        p.instance('OpenCrate',x,y,.006,y,limit=43.)
    frame(p,q,271.17,292.48,4.163,8.821,3.335)
    for i in range(5):
        p.instance('Ware_Sack',271.061+.76*(i%2),289.976+.943*i,.003,72.*i,k=1.416,limit=31.)
    q.box('Collision',271.505,291.731,.002,1.536,4.786,.941)
    coffer(p,q,271.16,295.49)


def canopies(p,q):
    """Two vendors under a single timber frame. The centre aisle stays open."""
    t,b=p.sub(258.23,309.585),q.sub(258.23,309.585)
    w,d,h=11.743,7.893,3.335
    for x in (-5.752,0,5.752):
        for s in (-1,1):
            y=s*3.811
            t.box('PalatineBlock',x,y,-.009,.342,.344,.377,.018,c=.814)
            t.drum('Cedar',x,y,.294,.088,h-.17,9,c=.787)
            t.beam('Wood',(x,y,2.467),(x,y-s*.978,3.198),.077,.099)
            t.drum('Rope',x,y,2.826,.106,.122,10)
            b.box('Collision',x,y,0.,.254,.263,h)
        t.rod('Cedar',(x,-4.,h-.036),(x,4.,h-.036),.097,n=9)
        t.rod('Wood',(x,0,h-.194),(x,0,h+.684),.083,n=8)
    canvas(t,w,d,h,'MilkCloth','WardEastCloth')
    b.box('Collision',0,0,3.213,w,d,.842)
    for x in (-2.728,2.731):
        lantern(t,x,0,h+.644,1.317,.828,'Flask',105,469)
    # In the flower booth the leaf stems sit inside the necks of the jars.
    f=counter(t,b,-2.885,2.864,4.394,0.,'DyerRed')
    for j in range(6):
        x=(j-2.5)*.683
        vessel(f,x,.063*(-1)**j,'HoneyDip' if j%2 else 'Pottery',.178,.341,False)
        bouquet(f,x,.064*(-1)**j,.196,j,k=1.+.143*(j%3))
    t.rod('Cedar',(-5.764,3.811,2.991),(0.,3.811,2.991),.033,n=6)
    for i in range(4):
        r=.303+.094*(i%2)
        garland(t,-5.098+1.456*i,3.812,2.849-r,r,i)
    # Honey and imported jars have their own weighing table.
    g=counter(t,b,2.846,2.864,4.399,0.,'Indigo')
    for j in range(7):
        x=-1.893+(.489*j if j<4 else 2.918+.445*(j-4))
        vessel(g,x,(-1)**j*.133,('Pottery','HoneyLime','HoneyDip')[j%3],
               .184,.328+.119*(j%3),j%3!=0)
    scales(g.sub(.363,.004))
    for i in range(5):
        x=-4.964+2.32*i
        t.instance(('OpenCrate','ReedBasket','HerbPot1')[i%3],x,-2.86,.003,i*43.,k=1.216,limit=37.)
        t.instance('HerbPot'+str(i%3),x+.887,-2.761,.003,i*38.,limit=44.)
    b.box('Collision',0,-2.833,.001,11.098,.829,.462)
    for x in (-3.058,2.774):
        bench(t,b,x,-1.492,0.,3.137)


def courtyard(p,q):
    wax_store(p,q)
    canopies(p,q)
    # Two courses of small dark paving stones line the worn load-bearing path.
    for y in (315.493,318.506):
        for i in range(14):
            p.slab('Verde',251.532+1.689*i,y,.009,1.669,.113,.044,c=.802)
    for i,(x,y) in enumerate(((252.13,311.491),(264.368,311.375),
                              (267.665,322.227),(260.38,332.71))):
        p.instance('FH_Garden_rose' if i%2 else 'FH_Garden_iris',x,y,.003,i*78.,k=1.169,limit=39.)
    for x in (254.29,272.19):
        y=304.082 if x<270. else 307.79
        trough(p,q,x,y,3.775,1.359,'olive' if x<270. else 'tall',scale=.783)
    # The upper sun court is shared with walkers and day sellers.
    cistern(p,q,263.541,325.206,1.715)
    trough(p,q,259.34,327.189,3.661,3.91,'olive',scale=1.671)
    trough(p,q,252.64,324.317,2.416,4.929,'fig',scale=.978)
    bench(p,q,263.655,328.447,w=3.719)
    bench(p,q,259.266,323.82,w=2.984)
    p.instance('Hydria',264.671,323.552,.003,28.,k=1.271,limit=40.)
    frame(p,q,270.222,326.875,5.891,10.744,3.807,'MarlTiles',False)
    for y in (324.721,329.762):
        bench(p,q,271.963,y,90.,3.46)
    for i in range(4):
        p.instance('HerbPot'+str(i%3),272.266,311.896+i*.942,.007,81.*i,limit=43.)
    trough(p,q,272.284,317.062,2.274,2.884,'lean',scale=.762)


def build():
    with pair('SlopeMarket',MARKET) as (p,q):
        courtyard(p,q)

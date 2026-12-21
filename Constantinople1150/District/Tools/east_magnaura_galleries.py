"""Eastern galleries and a repair yard. The damaged bay is an invented episode.

A complete circulation spine stays intact through the scaffold and reaches
both adjacent districts. Splinters and paving chips have no walking proxy.
"""
from math import cos, pi, sin

from east_magnaura_craft import (
    arcade, bench, border, cistern, crossing, deck, dress, garden, inlay, lantern,
    portal, ribbon, roof, roundel, support, window,
)
from east_magnaura_work import OFFICE, LOWER, coffer, office, table
from palace_mason import pair, foliage

GALLERY=-12.94
YARD=-10.23
SOUTH=(170.,349.,-13.60)
EAST=(236.,317.,-18.30)


def roads(p,q):
    """Heights are fixed at common landing faces, never at the facing kerbs."""
    deck(p,q,165.,210.,284.5,334.,GALLERY,'RegiaPaving')
    crossing(p,q,(181.,275.8,OFFICE),(181.,284.5,GALLERY),6.61,16,True)
    deck(p,q,125.,158.25,282.53,334.,YARD,'PaleFlags')
    crossing(p,q,(106.,317.,-9.74),(125.,317.,YARD),6.589,mat='Setts')
    crossing(p,q,(158.25,317.,YARD),(165.,317.,GALLERY),6.717,16,True)
    crossing(p,q,(210.,317.,GALLERY),(216.,317.,LOWER),6.8,16,True)
    deck(p,q,216.,222.,313.6,320.4,LOWER,'PalatineVein')
    deck(p,q,217.7,225.,307.,313.6,LOWER,'Setts')
    crossing(p,q,(222.,317.,LOWER),(229.4,317.,EAST[2]),6.8,16,True)
    deck(p,q,229.4,EAST[0],313.6,320.4,EAST[2],'PalatineVein')
    for y in (313.813,320.185):
        border(p,q,(229.541,y),(235.816,y),EAST[2])
    border(p,q,(216.198,320.161),(221.843,320.161),LOWER)
    border(p,q,(217.929,307.12),(217.929,313.264),LOWER)
    border(p,q,(224.79,307.102),(224.79,313.384),LOWER)
    crossing(p,q,(170.,334.,GALLERY),(170.,337.68,SOUTH[2]),6.833,4,True)
    deck(p,q,166.5835,173.4165,337.68,SOUTH[1],SOUTH[2],'PalatineVein')
    for x in (166.814,173.186):
        border(p,q,(x,337.815),(x,348.817),SOUTH[2])
    for x in (165.213,209.78):
        border(p,q,(x,284.769),(x,313.25),GALLERY)
        border(p,q,(x,320.807),(x,333.752),GALLERY)
    for x in (125.232,158.039):
        border(p,q,(x,282.762),(x,313.296),YARD)
        border(p,q,(x,320.733),(x,333.782),YARD)
    for y in (282.763,333.783):
        border(p,q,(125.257,y),(157.97,y),YARD)
    for a,b in ((165.258,177.286),(184.764,209.776)):
        border(p,q,(a,284.758),(b,284.758),GALLERY)
    border(p,q,(173.779,333.777),(209.726,333.777),GALLERY)
    # A paired bronze sill laps each join by 42 mm. The support is exactly
    # level across both edges, including an isolated ray on the seam.
    for (x,y,z),angle in ((SOUTH,0.),(EAST,-90.)):
        a,b=p.sub(x,y,z,angle),q.sub(x,y,z,angle)
        a.slab('Bronze',0,-.061,.011,5.81,.206,.047,.004,c=.718)
        a.slab('Giallo',0,-.058,.014,5.74,.039,.024)
        b.slab('Collision',0,-.061,0,5.821,.206,.165)
    for x in (166.916,173.084):
        t=p.sub(x,342.908,SOUTH[2])
        t.box('PalatineBlock',0,0,0,.672,.672,2.554,.026)
        t.box('PalatineVein',0,0,2.374,.852,.852,.381,.028)
        q.box('Collision',x,342.908,SOUTH[2],.706,.706,2.749)
        t.beam('Cedar',(-.49,0,2.643),(.49,0,2.643),.101,.11)
        lantern(t,.296 if x<170. else -.296,0,2.62,.288,.831,'Hood',122)


def cracked_arch(t,a,b,span):
    """Two stable haunches, with a ragged break above the former springing."""
    c,w=(a+b)*.5,(b-a)*.5
    for i in range(18):
        if span[0]<=i<span[1]:continue
        d=t.rng.uniform(-.021,.019)
        t.arch('PalatineBlock' if i%4 else 'ArchBrick',c,0,3.387,w,.673+d,
               .267+d,.776,n=4,start=10*i+.13,span=9.784,rise=1.441)
        t.arch('PalatineBond',c,0,3.361,w+.249,.477,.36+d,.758,
               n=3,start=10*i,span=10.023,rise=1.679)
        if i in (span[0]-1,span[1]):
            ang=pi*(i+.5)/18
            x,z=c+(w+.436)*cos(ang),3.373+1.794*sin(ang)
            t.box('Rubble',x,.081,z-.016,.399,.477,.194,.026,chip=.91)


def truss(t,b):
    # Timber centring in the north bay, supported on its own trestles.
    for sign in (-1,1):
        for side in (-1,1):
            x,y=sign*2.304,side*.477
            t.box('Cedar',x,y,.016,.175,.166,3.935,.018,grain=3,c=.746)
            t.box('PalatineBlock',x,y,0,.522,.412,.251,.027)
            t.beam('Wood',(x,y,2.619),(sign*1.458,y,3.495),.133,.152)
            t.box('Rope',x,y,3.209,.227,.214,.099)
        b.box('Collision',sign*2.304,0,.016,.394,1.102,3.687)
        t.box('Wood',0,sign*.447,3.296,5.49,.149,.189,grain=1)
        for i in range(10):
            a,c=pi*i/10,pi*(i+1)/10
            t.beam('Cedar',(2.617*cos(a),sign*.421,3.47+1.202*sin(a)),
                   (2.617*cos(c),sign*.421,3.47+1.202*sin(c)),.138,.131,c=.708)
            if i in (2,4,6,8):
                t.beam('Wood',(0,sign*.431,3.36),(2.625*cos(a),sign*.431,3.478+1.201*sin(a)),
                       .136,.102)
    for i in range(6):
        t.box('Cedar',0,-.696+.288*i,2.934,5.425,.271,.106,.006,grain=1,c=t.rng.uniform(.62,.81))
    b.box('Collision',0,0,2.912,5.411,1.689,1.626)
    for s in (-1,1):
        t.beam('Cedar',(1.29+s*.241,-2.971,.028),(1.29+s*.241,-.923,3.244),.087,.098,c=.742)
    for j in range(11):
        t.rod('Wood',(1.,-2.793+.166*j,.29+.259*j),(1.57,-2.793+.166*j,.29+.259*j),.036)
    b.box('Collision',1.29,-1.944,.016,.598,2.142,3.114)


def bones(p,q):
    for sign in (-1,1):
        side=317+3.65*sign
        f,b=p.sub(0,side),q.sub(0,side)
        for axes in ([166.8,172.5,178.2,183.9],[195.3,201.,206.7]):
            arcade(f,b,axes,3.38,.39,.623,1.451,.688,'Cipollino',True)
        if sign==-1:
            support(f,b,189.6,0,3.409,.391,'Verde')
            truss(f.sub(186.75,0),b.sub(186.75,0))
            cracked_arch(f,183.9,189.6,(8,14))
            cracked_arch(f,189.6,195.3,(4,13))
        else:
            f.box('PalatineVein',189.6,0,-.041,1.207,1.212,.336,.022,c=.747)
            f.lathe('Verde',189.6,0,.294,[(0,.533),(.121,.587),(.227,.446),
                                        (1.213,.363),(1.251,.31)],13,warp=.103)
            b.drum('Collision',189.6,0,.01,.589,1.568,12)
            cracked_arch(f,183.9,189.6,(0,14))
            cracked_arch(f,189.6,195.3,(4,18))
            # Fallen drum and fragments lie entirely beside the walking bay.
            f.rod('Cipollino',(189.806,1.338,.397),(193.212,1.118,.338),.419,n=15,end=.343)
            b.box('Collision',191.532,1.238,0,3.988,.887,.812)
            for i in range(21):
                x=f.rng.uniform(185.386,194.208)
                y=f.rng.uniform(.713,2.176)
                t=f.sub(x,y,0,f.rng.uniform(0,360))
                t.box('Rubble',0,0,-.048,f.rng.uniform(.159,.474),f.rng.uniform(.124,.276),
                      f.rng.uniform(.091,.254),.025,c=f.rng.uniform(.55,.92),chip=.894)
            foliage(f,186.725,1.241,.016,11,.858,1.121)
            foliage(f,193.118,1.937,.016,9,.873,.817)
    for x,w,tile in ((175.35,17.74,'BurntTiles'),(201.,12.,'RoseTiles')):
        roof(p,q,x,317.,w,7.892,5.514,tile,.376,.453)
        for side in (-1,1):
            y=317.+side*3.65
            ribbon(p,x-w*.5,x+w*.5,y+side*.329,5.004,.366,side=side)
            p.box('Cedar',x,y,5.347,w+.319,.936,.204,.009)
        for j in range(round(w/1.487)):
            u=x-w*.459+j*1.475
            p.box('PalaceOak',u,317.,5.053,.164,7.141,.467,.012,grain=2)
        for u in (x-w*.253,x+w*.253):
            lantern(p,u,317.,5.352,1.644,1.04,'Hood',158,733)
    for y in (315.12,318.88):
        p.slab('Verde',187.5,y,.012,44.896,.288,.059)
        p.slab('Giallo',187.5,y+.183,.014,44.897,.066,.057)
    for j,x in enumerate((169.675,175.355,181.052,186.75,192.45,198.15,203.85)):
        inlay(p,x,317.,1.133 if j%2 else 1.526,n=8,field='Porphyry' if j<4 else 'Verde')
    for x in (172.72,176.681,197.116,203.18):
        bench(p,q,x,311.866,w=2.68)


def workshop(p,q):
    for y in (297.069,303.367):
        for x in (189.339,196.616,203.893):
            t,b=p.sub(x,y),q.sub(x,y)
            if y<300. or x>200.:
                support(t,b,0,0,3.337,.266,'PalatineBlock')
                t.box('Wood',0,0,3.16,.588,.491,.208)
        p.box('Cedar',196.625,y,3.273,15.412,.219,.226,grain=1)
    roof(p,q,196.63,300.23,15.387,6.808,3.474,'RussetTiles',.353,.468)
    # The south beam takes its missing two supports on an oak transfer frame.
    for x in (189.339,196.616):
        p.box('Cedar',x,303.366,.073,.256,.246,3.252,.021,grain=3)
        p.box('PalatineBlock',x,303.366,-.032,.58,.546,.354,.026)
        q.box('Collision',x,303.366,.003,.52,.522,3.224)
        for s in (-1,1):
            p.beam('Wood',(x,303.366,2.225),(x+s*1.271,303.366,3.281),.169,.136)
    table(p,q,194.035,300.91,0,'wax')
    coffer(p,q,201.2,298.62,10)
    p.instance('OpenCrate',196.61,299.37,0.,38,k=1.212,limit=42)
    for x,y in ((191.541,298.621),(201.764,301.111),(204.121,307.498)):
        f=p.sub(x,y,0,-7)
        for i in range(3):
            for j in range(3-i):
                f.box('PalatineBlock',(i*.5+j-1)*.76,0,.229*i,.731,1.125,.224,.029,
                      c=f.rng.uniform(.74,.927),chip=.914,offset=True)
        q.box('Collision',x,y,0,2.252,1.18,.679)
    lantern(p,196.657,300.11,3.385,.479,.791,'Flask',196)


def garden_court(p,q):
    # The neglected strip stops at the occupied mason's lodge.
    for x,y,k in ((170.883,289.53,4),(173.569,306.043,8),(207.31,300.672,6),
                  (189.184,289.149,12),(202.182,289.119,3),(199.41,328.646,2)):
        garden(p,q,x,y,1.716,'GroveCypressFork' if k%2==0 else 'Fig',
               scale=.757,num=k)
    cistern(p,q,175.683,298.257,1.921)
    cistern(p,q,181.273,328.194,1.339)
    for x,y in ((169.628,298.698),(175.621,293.484),(175.618,302.573),(194.624,328.748)):
        bench(p,q,x,y,90 if x<170 else 0,w=3.423)
    inlay(p,181.,292.62,1.43,field='Verde')
    for y in (287.572,306.64):
        p.slab('PalatineBlock',187.563,y,.004,42.994,.196,.079)
    t=p.sub(207.383,328.248,0,90.)
    b=q.sub(207.383,328.248,0,90.)
    portal(t,b,7.832,4.987,2.844,2.848,.658,'PalatineBond',1.216)
    # A filled gate with new masonry faces the disused end of the colonnade.
    t.box('PalatineBlock',0,-.066,0,2.843,.428,3.991,c=.724,offset=True)
    b.box('Collision',0,0,0,2.84,.46,4.)
    t.box('PalatineVein',0,0,4.836,8.256,.957,.286,.031,c=.753)
    for side in (-1,1):
        t.box('PalatineBond',side*3.694,-.81,-.081,.563,2.361,5.009,c=.841)
        b.box('Collision',side*3.694,-.81,-.063,.563,2.361,5.013)
    dress(t,0,.219,.053,2.631,2.817,7,.628,.036,'repair',.931)
    foliage(t,1.49,.828,0,13,.913,.419)


def supply(p,q):
    # Surviving stores are in use. Casks, shaded loading bench and drying racks
    # turn the Halls' western back lane into a short playable loop.
    for i,x in enumerate((131.973,142.638,153.133)):
        office(p,q,x,293.56,0.,0.,9.224,9.37,21+i)
    for x in (130.228,153.491):
        garden(p,q,x,301.018,1.636,'Fig',scale=.884,num=int(x))
    cistern(p,q,142.74,302.252,1.303)
    for x in (134.73,149.217):
        bench(p,q,x,309.233,w=3.064)
    # Orient the shed along the south edge, doors facing the central spine.
    t,b=p.sub(0,324.614),q.sub(0,324.614)
    arcade(t,b,[128.845+i*4.422 for i in range(7)],2.896,.236,.426,.923,.57,'PalatineBlock')
    t.box('PalatineBond',142.103,6.186,-.081,27.532,.538,4.594,c=.814)
    b.box('Collision',142.103,6.186,-.114,27.534,.538,4.623)
    roof(t,b,142.103,3.174,27.411,6.923,4.385,'RoseTiles',.34,.518)
    for x in (130.31,141.494,152.28):
        lantern(t,x,3.298,4.239,.849,1.047,'Flask',167)
        coffer(t,b,x,5.227,180)
        t.instance('OpenCrate',x+1.487,5.27,.005,11.,k=1.031,limit=38)
    for j in range(5):
        u=137.188+j*.457
        t.rod('Cedar',(u,.993,.155),(u+.025,5.871,.161),.147,n=9)
    b.box('Collision',138.102,3.447,0,2.175,4.893,.294)
    t.box('Wood',138.048,2.032,.27,2.339,.116,.137,c=.709)
    t.box('Wood',138.048,4.733,.27,2.339,.116,.137,c=.716)


def build():
    with pair('EastGalleryWays') as (p,q):
        roads(p,q)
    with pair('EastGallery',GALLERY) as (p,q):
        bones(p,q)
        garden_court(p,q)
        workshop(p,q)
    with pair('EastSupply',YARD) as (p,q):
        supply(p,q)

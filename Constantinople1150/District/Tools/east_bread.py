"""Bread for the palace lodgings. Fictional use of the existing service lane.

The road to the gallery stays open between the flour cart and this counter.
Follow the basket through the centre-right arch. Its next stop sits opposite
the steps to the common table. These are separate from the family bakery.
"""
from east_kitchens_levels import HIGH

WARD='Bread lane'


def ear(p):
    # Small relief on the hanging board. One stalk and paired pointed grains.
    p.rod('DullGold',(0.,-.008,.029),(0.,-.008,.438),.011,n=6)
    for s in (-1.,1.):
        for i in range(5):
            z=.153+i*.057
            x=(.093-.008*i)*s
            p.profile('Giallo',[(.008*s,z),(.68*x,z+.023),
                      (x,z+.088),(.29*x,z+.057)],-.01,.019,c=.98)
        p.profile('DullGold',[(0.,.059),(.105*s,.147),(.135*s,.263),
                  (.082*s,.182)],-.011,.022)
    p.profile('Giallo',[(0.,.404),(.028,.457),(0.,.538),(-.028,.457)],-.011,.018)


def mark(p):
    # A suspended wheat ear seen from either approach. Y points west.
    t=p.sub(46.644,280.76,2.217,90.)
    t.profile('Cedar',[(-.34,.059),(-.274,-.014),(.284,-.014),(.34,.059),
                        (.34,.568),(-.34,.568)],0.,.068,c=.78)
    for s in (-1,1):
        u=t.sub(0.,-.034*s,.0,0. if s==1 else 180.)
        u.box('WardEastTimber',0.,-.004,.011,.546,.016,.533,.007,c=.491)
        for side in (-1,1):
            u.box('DullGold',side*.277,-.016,.006,.014,.014,.546,c=.81)
            for z in (.047,.518):
                u.rod('Bronze',(side*.237,-.009,z),(side*.237,-.031,z),.015,n=8)
        ear(u.sub(y=-.015))
        y=280.76+s*.219
        tip=2.836+.797*(y-279.37)/3.96
        p.rod('Rope',(46.644,y,2.762),(46.644,y,tip+.042),.016,n=7)
        p.drum('Bronze',46.644,y,tip-.087,.031,.064,n=9)


def close_counter(p):
    """Draw linen around the table with the same hoist used by the quay.

    Two moving meshes. The four cloth faces share one corner frame so the
    bottom spar stays level as the shutters come down, even on reversal.
    """
    import stonework as sw
    from mason import Frame
    top=2.391
    half,depth=2.222,.654
    p=p.sub(43.6,281.43,top)
    cloth=Frame(sw.Piece('FH_PalaceRationBlind',nanite=False,df=False))
    bar=Frame(sw.Piece('FH_PalaceRationRail',nanite=False,df=False))
    # Webbing and oak tie the narrow ends to the awning's pitched beams.
    for s in (-1,1):
        for k in (-1,1):
            x=s*half
            y=k*depth
            bx=.14+s*2.939
            bz=2.836+.797*(281.43+y-279.37)/3.96-top
            p.rod('Rope',(x,y,.031),(bx,y,bz-.019),.017,n=6)
            p.rod('Rope',(x-.082*s,y,.031),(bx,y+.061,bz-.003),.011,n=6)
            p.box('Bronze',x,y,-.015,.145,.143,.096,.009,c=.72)
            bar.box('Bronze',x,y,-.094,.103,.103,.101,.009,c=.71)
    for angle,side,span,panels in ((0,depth,half,11),(180,depth,half,11),
                                   (90,half,depth,3),(270,half,depth,3)):
        a=p.sub(a=angle)
        u=cloth.sub(a=angle)
        v=bar.sub(a=angle)
        a.rod('Cedar',(-span,-side,.032),(span,-side,.032),.043,n=9)
        v.box('WardEastTimber',0.,-side,-.088,span*2,.074,.092,.008,c=.813,grain=1)
        for x in (-span*.73,0.,span*.73):
            v.box('Bronze',x,-side,-.09,.05,.083,.096,.004,c=.737)
        # Folded panels with a woven border and a lighter selvedge. Each
        # panel has a reverse so it can also be seen from the upper gallery.
        n=panels*4
        for j in range(n):
            x0,x1=(span*(2.*k/n-1.) for k in (j,j+1))
            y0,y1=(-side+(0.,-.024,-.009,.012)[k%4] for k in (j,j+1))
            color='MilkCloth' if (j//4)%2 else 'WardEastCloth'
            for low,high,mat in ((-1.53,-1.439,color),(-1.439,-1.411,'ReefBand'),
                                 (-1.411,-.146,color),(-.146,-.118,'ReefBand'),(-.118,0.,color)):
                vertices=[(x0,y0,low),(x1,y1,low),(x1,y1,high),(x0,y0,high)]
                u.face(mat,vertices,(201,193,174))
                u.face(mat,[(x,y+.005,z) for x,y,z in vertices[::-1]],(158,150,133))
    for mesh,tag in ((cloth,'QuayBlind'),(bar,'QuayBar')):
        p.instance(mesh.mesh.save(False),limit=75.,static=False,style=tag)


def ration(p,q):
    # Two shaded sides. Keep the people on the far side visible over the scale.
    from bakehouse import cloth_edge
    from east_kitchens_yards import awning
    from east_kitchens_craft import trestle
    from palace_mason import lantern
    roof=(43.74,283.33,0.,180.)
    awning(p.sub(*roof),q.sub(*roof),5.88,3.96,2.836,9,'WardEastCloth')
    mark(p)
    t=trestle(p,q,43.60,281.43,180.,4.26)
    cloth_edge(t,-.856,.546,.012,1.763,.937,.611)
    t.instance('Ware_Balance',.744,.076,.006,-9.,1.71,limit=48.)
    for i in range(4):
        t.instance('Ware_Weight_Bronze',.516+.111*i,.352,.007,37.*i,1.15+.31*i,limit=37.)
    t.instance('ReedGrain',1.606,.032,.007,61.,1.17,limit=44.)
    for i in range(8):
        x=(i%4)*.373-1.426
        y=(i//4)*.398-.142
        t.instance('BreadBatch'+str((i+i//4)%4),x,y,.017,i*71.,1.041,limit=48.)
    # Two lower rails hold the spare wooden peels under the counter.
    for y in (-.236,.016,.268):
        u=t.sub(.0,y,-.57)
        u.slab('Cedar',-1.327,0.,.0,.535,.219,.056,.009,c=.823)
        u.rod('Wood',(-1.156,0.,-.031),(1.833,0.,-.031),.023,n=8)
    for x in (-1.438,1.41):
        t.box('Cedar',x,0.,-.692,.107,.833,.092,.008,c=.631,grain=2)
    for y in (-.387,.387):
        t.box('Wood',0.,y,-.792,3.81,.091,.106,.007,c=.706,grain=1)
    for x in (41.287,46.189):
        p.drum('PalatineBlock',x,282.631,.0,.323,.096,12,b=.017,c=.77)
        p.instance('FlourStore'+str(int(x)%4),x,282.631,.096,x*11.,.939,limit=37.)
        q.drum('Collision',x,282.631,-.01,.307,.917,n=10)
    lantern(p,45.657,283.33,3.528,.559,.797,'Hood',102,435)
    close_counter(p)


def fuel(p,q):
    # Half-used supply of split billets beside the cart, open at the oven end.
    t=p.sub(27.216,267.065)
    for x in (-1.446,0.,1.446):
        t.box('Wood',x,0.,.0,.159,1.02,.153,.011,c=.674,grain=2)
        if x:
            for y in (-.434,.434):
                t.box('WardEastTimber',x,y,.116,.107,.093,1.194,.009,c=.67,grain=3)
    for y in (-.289,0.,.289):
        t.box('Cedar',0.,y,.148,3.174,.274,.074,.005,c=.712,grain=1)
    for j,n in enumerate((15,14,13,8,5)):
        for i in range(n):
            x=(i-7+j*.51)*.178
            z=.306+.153*j
            r=t.rng.uniform(.089,.094)
            y=t.rng.uniform(-.101,.074)
            t.rod('Wood',(x,-.383+y,z),(x,.391+y,z),r,n=7,c=t.rng.uniform(.435,.772))
            t.rod('Cedar',(x,.382+y,z),(x,.395+y,z),r*.877,n=7,c=t.rng.uniform(.695,.955))
    q.box('Collision',27.216,267.065,-.008,3.12,1.007,1.294)


def build(world):
    import stonework as sw
    from palace_mason import pair
    start=len(sw.chunks)
    with pair('PalaceRations',HIGH) as (p,q):
        ration(p,q)
        fuel(p,q)
    return dict(placements=len(sw.chunks)-start,ward=WARD)


def programme(post,go):
    # No one waits on a public walk. Baskets cross other deliveries nearly
    # at right angles, where both sides have space to pass.
    def errand(task,model,*points,clearance=.298):
        go(WARD,task,model,[(x,y,HIGH) for x,y in points],clearance=clearance)
    errand('bring wrapped rations from the bakehouse','FH_StoreCarrier',
           (42.76,262.41),(43.364,265.207),(43.28,271.91),(42.093,279.818),clearance=.55)
    errand('take wine to the stair','FH_WineCarrier',
           (40.477,281.56),(38.591,282.17),(35.85,282.24),(33.923,282.186))
    errand('fetch water from the cart','WaterCarrier',
           (32.512,266.901),(32.634,264.522),(32.317,262.182))
    post(WARD,'divide bread by the stair','Seller',43.586,282.69,HIGH,-88.,talk=True)
    post(WARD,'weigh a portion for the table','Widow',44.612,280.037,HIGH,116.,talk=True)
    post(WARD,'inspect the fuel stack','Latomos',27.991,268.29,HIGH,-103.)
    post(WARD,'save a place at supper','Traveller',30.386,278.843,HIGH,3.,talk=True)
    post(WARD,'ask after the evening loaf','CourtyardGuest',31.739,278.878,HIGH,181.,talk=True)

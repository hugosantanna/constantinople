"""Two gardens with different scales. The upper orchard receives a rill
and the lower banks carry herbs, cypress and the way to the gate.
"""
from math import cos,sin,tau

from monastery_site import UPPER, pair, at, frame, finish, lamp, point
from monastery_craft import BRICK, STONE, WALL, TIMBER, solid, tube, star

GARDEN_WALK=((-44.4,0.,0.),(-50.,0.,UPPER),(-54.,0.,UPPER),(-55.5,-3.,UPPER),
             (-55.5,-11.,UPPER),(-55.5,-16.15,UPPER),(-60.3,-15.1,UPPER),
             (-64.,-15.09,UPPER),(-80.6,-15.1,UPPER),(-82.1,-10.95,UPPER),
             (-82.1,-1.,UPPER),(-82.1,11.99,UPPER),(-75.,12.56,UPPER),
             (-75.,14.,UPPER),(-75.,19.6,0.))
PILGRIM=((-20.,-5.37,0.,3.),(-28.16,-5.37,0.,1.4),(-31.88,-5.21,0.,4.),
         (-37.45,-5.36,0.,0.),(-41.43,-2.71,0.,0.),(-41.67,.0,0.,2.))
PARK=((-82.08,-9.73,UPPER,4.7),(-82.08,-1.12,UPPER,0.),
      (-78.,.24,UPPER,0.),(-61.15,.24,UPPER,4.3))


def plants():
    # A small range of cut-flower shapes. Instance clumps in the planted beds.
    # The palace also uses these flowers before the abbey is populated.
    import stonework as sw
    for kind in range(3):
        if 'FH_GeorgeFlower'+str(kind) in sw.mesh_records:
            continue
        g=frame('Flower'+str(kind),df=False,nanite=False)
        r=g.rng
        for j in range(11):
            x,y=r.uniform(-.37,.37),r.uniform(-.357,.357)
            h=r.uniform(.184,.423)
            f=g.sub(x,y,0,r.uniform(0.,360.))
            b=(.063,-.052,h*.53)
            c=(.112,.017,h)
            f.rod('Stem',(0.,0.,0.),b,.006,n=5,c=.85)
            f.rod('Stem',b,c,.004,n=5,c=.81)
            for s in (-1.,1.):
                f.face('VineGreen',[(0.,0.,.0),(.113,.019*s,.077),(.133,s*.182,h*.67),(.04,s*.074,.112)],.87)
                f.face('VineGreen',[b,(.016,.072*s,h*.663),(-.07,.087*s,h*.826),(.024,.033*s,h*.72)],.78)
            f.round('Gilt',.112,.017,h-.008,.014,n=6,c=.926)
            for i in range(5+kind):
                d=f.sub(*c,360.*i/(5+kind))
                m=('GroveLinenLight','RedLime','AshWash')[kind]
                d.face(m,[(0.,0.,0.),(.023,-.014,.0),(.041,-.011,.017),(.041,.009,.02),(.021,.014,.0)],.95)
                d.face(m,[(0.,0.,0.),(.021,.014,.0),(.041,.009,.02),(.041,-.011,.017),(.023,-.014,.0)],.8)
        g.mesh.save(False)


def tree(p,q,x,y,kind,size=1.,yaw=0.):
    if kind in ('Fig','Pillar'):
        for suffix in ('Bark','Leaves'):
            at(p,kind+suffix,x,y,0.,yaw,size)
        r=.198 if kind=='Fig' else .274
    else:
        at(p,kind,x,y,.0,yaw,size)
        r=.28 if kind.startswith('GroveCypress') else .212
    q.drum('Collision',x,y,-.08,r*size,2.44*size,n=9)


def bed(p,q,x,y,w,d,scale=1.,bank=False):
    r=p.rng
    f=p.sub(x,y)
    b=q.sub(x,y)
    f.slab('GroveWoodland' if bank else 'SykaiMeadow',0.,0.,.054,w,d,.108,.023,c=.775)
    for s in (-1.,1.):
        for rot,width,off in ((0.,w,d),(90.,d-.17,w)):
            side=f.sub(a=rot)
            side.box(BRICK,0.,s*(off*.5-.053),-.06,width,.122,.184,.013,c=.732)
            for j in range(round(width/1.01)):
                n=round(width/1.01)
                side.slab('TideLimestone',(j+.5)*width/n-width*.5,s*(off*.5-.044),
                          .135,width/n-.014,.156,.039,.005,c=r.uniform(.65,.83))
    b.slab('Collision',0.,0.,.077,w,d,.158)
    for i in range(int(w*d*.603)):
        xx,yy=r.uniform(.446-w/2,w/2-.446),r.uniform(.436-d/2,d/2-.436)
        a=r.random()*360.
        k=scale*r.uniform(.744,1.283)
        key=r.choice(('GroveGrass','GroveFern','Fern2','GroveGrass','Sorrel1'))
        at(f,key,xx,yy,.049,a,k,limit=55.)
        if not i%3:
            at(f,'FH_GeorgeFlower'+str(r.randint(0,2)),xx+.14,yy+.07,.067,-a,.88*k,limit=45.)


def basin(a,b,x,y,w,d):
    # Long reflecting basin at knee height, with overflow into the side rills.
    g=a.sub(x,y)
    q=b.sub(x,y)
    solid(g,q,'TideRubble',0.,0.,-.125,w,d,.316,.036,c=.848)
    g.slab('GroveRainPool',0.,0.,.33,w-.326,d-.326,.148,c=.941)
    for s in (-1,1):
        for length,span,angle in ((w,d,0.),(d-.372,w,90.)):
            p=g.sub(a=angle)
            v=q.sub(a=angle)
            solid(p,v,WALL,0.,s*(span*.5-.093),.116,length,.211,.338,.021)
            for j in range(max(1,round(length/1.453))):
                n=max(1,round(length/1.453))
                p.slab(STONE,(j+.5)*length/n-length*.5,s*(span*.5-.088),.489,
                       length/n-.01,.331,.092,.013,c=.84)
    for k in (-1.,0.,1.):
        f=g.sub(k*w*.317,0.)
        f.lathe(STONE,0,0,.237,[(0.,.244),(.236,.19),(.325,.272),(.385,.261),
                                (.427,.12),(.756,.089),(.78,.128)],24)
        f.ring('Bronze',0,0,.592,.274,.014,n=27)
        for angle in (0.,120.,240.):
            jet=f.sub(a=angle+k*27.)
            tube(jet,'Water',[(.018+.529*u,0.,1.021+.43*u-1.136*u*u)
                              for u in (i/13 for i in range(14))],.015,6)
            for r in (.086,.162,.244):
                jet.ring('Water',.547,0.,.333,r,.005,n=23,sides=5)
        q.drum('Collision',k*w*.317,0.,.171,.218,.842,12)


def bench(p,q,x,y,yaw):
    a=p.sub(x,y,0.,yaw)
    b=q.sub(x,y,0.,yaw)
    for s in (-1,1):
        a.box('TideLimestone',.911*s,0.,-.081,.217,.531,.53,.021,c=.893)
        a.slab(STONE,.911*s,0.,.418,.344,.554,.102,.024)
    solid(a,b,STONE,0.,0.,.411,2.678,.628,.129,.022)
    b.box('Collision',0.,0.,0.,2.478,.568,.446)


def upper(a,b):
    p,q=a.sub(z=UPPER),b.sub(z=UPPER)
    basin(p,q,-69.,-10.93,18.37,3.12)
    for x in (-74.93,-65.3):
        for y in (-19.147,-5.157):
            bed(p,q,x,y,7.75,5.25,1.1)
            for j in (-1.,1.):
                tree(p,q,x+1.97*j,y,'Fig',p.rng.uniform(1.016,1.29),p.rng.uniform(-180.,180.))
    for x in (-86.1,-52.65):
        bed(p,q,x,-11.98,3.579,17.8,.987,True)
        for i,m in enumerate(('Pillar','DistantTree2','Pillar','DistantTree3')):
            tree(p,q,x,-19.19+i*4.581,m,1.029,72.*i)
    bed(p,q,-85.76,5.269,4.051,10.3,1.086)
    for y,k in ((2.,'Fig'),(5.89,'Pillar'),(8.22,'DistantTree2')):
        tree(p,q,-85.55,y,k,1.19,185.)
    bed(p,q,-69.08,3.805,18.26,3.28,1.12)
    for x in (-76.,-66.29,-62.78):
        tree(p,q,x,3.658,'Fig',1.01,-87.)
    for x in (-58.,-79.87):
        for y in (-19.33,-5.112):
            bench(p,q,x,y,90. if x> -66. else -90.)
    for i in range(7):
        p.slab('FG_Sectile',-71.67+1.988*i,-14.14,.012,1.114,1.114,.075,c=.854)
    for x,y in ((-81.,-21.),(-54.,-16.49),(-83.58,9.2),(-58.88,6.72)):
        for i in range(2):
            at(p,'HerbPot'+str(i),x+.491*i,y,.003,170*i,.91,limit=50.)
    # Conduit on the lower face of the garden retaining wall.
    for y in (-7.57,7.57):
        g=a.sub(-49.45,y,0.,-90.)
        v=b.sub(-49.45,y,0.,-90.)
        solid(g,v,'TideLimestone',0.,.337,-.01,3.49,.796,.391,.033)
        for s in (-1,1):
            g.box(STONE,1.691*s,.346,.293,.126,.842,.338,.017)
            g.box(STONE,0.,.357+.329*s,.292,3.425,.162,.34,.017)
        g.slab('Water',0.,.33,.554,3.269,.547,.186)
        g.box('TideLimestone',0.,-.139,.234,.791,.46,1.422,.034)
        star(g,0,.096,1.371,.209,'Bronze',9)
        g.rod('Bronze',(0,.052,1.084),(0,.336,1.084),.051,n=10)
        tube(g,'Water',[(0.,.338+.053*t,1.084-.562*t*t) for t in
                        (j/12 for j in range(13))],.012,6)


def lower(p,q):
    for x,y,w,d in ((-41.86,35.,3.08,18.41),(-22.42,34.5,4.045,22.303),(-24.,51.6,8.195,6.343),
                    (-83.,34.38,8.9,25.64),(-80.,51.53,14.3,6.32),
                    (-11.25,-21.88,13.,3.9),(15.,18.91,9.3,4.1),(7.,-21.74,16.9,3.7)):
        bed(p,q,x,y,w,d,.935,True)
    for j,(x,y,kind) in enumerate((
            (-37.75,51.3,'Pillar'),(-30.,51.3,'Pillar'),(-37.75,39.,'Pillar'),
            (-30.,39.,'Pillar'),(-37.75,26.82,'Pillar'),(-30.,26.82,'Pillar'),
            (18.3,18.85,'Pillar'),(-12.91,-22.,'DistantTree3'),(-7.47,-21.71,'Fig'),
            (12.86,18.83,'Fig'),(-24.86,52.,'GroveCypressHigh'),
            (-21.6,33.245,'GroveCypressLean'),(-21.9,43.,'GroveCypressHigh'),
            (-85.,31.,'DistantTree3'),(-82.,24.,'Fig'),(-81.67,32.1,'Fig'),
            (-84.87,42.32,'GroveCypressLean'),(-82.21,40.,'Fig'),(-81.12,51.4,'Fig'),
            (-75.1,51.,'Fig'),(-85.,50.1,'DistantTree2'),(2.31,-22.,'Pillar'),(11.,-22.,'Fig'))):
        if j<6:
            p.lathe('TideRubble',x,y,-.048,[(0,.698),(.23,.673),(.239,.731),(.302,.728),(.316,.627)],18)
            p.drum('ClayLoam',x,y,.24,.622,.062,n=17)
            q.drum('Collision',x,y,0.,.712,.309,n=16)
        tree(p,q,x,y,kind,p.rng.uniform(.972,1.21),p.rng.random()*360)
    for y in (26.82,39.,51.3):
        for x in (-37.75,-30.):
            at(p,'LampDish',x,y+.499,.304,0.,.916,limit=41.)
            lamp(p,x,y+.499,.626,'Oil',89,479,2377)
    for x,y,angle in ((-70.06,35.01,-90.),(-70.06,40.44,-90.),(-13.25,-19.15,180.),
                      (-27.64,30.36,90.),(-27.64,44.49,90.)):
        bench(p,q,x,y,angle)


def build(street):
    plants()
    p,q=pair('Orchard')
    upper(p,q)
    lower(p,q)
    finish(p,q)
    for model,path in (('Pilgrim',PILGRIM),('Gardener',PARK)):
        route=[(*point(x,y,z),t) for x,y,z,t in path]
        street.add('Mangana','court',model,route+route[-2:0:-1],sun=True,clearance=.35)
    return dict(pool=point(-69.,-10.93,UPPER),westStair=point(-50.,0.,UPPER))

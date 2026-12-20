"""Keep the actual harbour grade. Add doorsteps and a second route to the rear."""
from math import ceil, sin, cos
from grove import tree, herbs, pots
from neighbours import clothesline
from monastery_craft import solid, floor, stairs
from monastery_front_work import WOOD, hanging, vessel, cask, bench
from shore_fishing_gear import basket
from quay_trades import oil_dish
from quay_houses import balcony, LEVEL
from quay_plan import HIGH, LOW, STAIR, COURT, MARKET, HALL, REAR, YARD_END

STAIR_LIP=4.971
COURT_RISE=4.53
TOP_RUN=6.18


def frames(p,q,b,road,z=0.):
    return [road.frame(0.,0.,z,mesh=f.mesh) for f in (p,q,b)]


def patch(p,b,r,s,a,c,v,w,material='Flags'):
    """Fill a shoulder in the plane of the existing road. +v points out."""
    strip=[(a,s*v),(c,s*v),(c,s*w),(a,s*w)]
    if s<0:strip.reverse()
    for f,m,h in ((p,material,-.002),(b,'Collision',0.)):
        f.face(m,[(x,y,r.top(x,y)+h) for x,y in strip],.797)
    p.profile('Rubble',[(a,r.top(a,s*w)-3.13),(c,r.top(c,s*w)-3.13),
              (c,r.top(c,s*w)-.008),(a,r.top(a,s*w)-.008)],s*w,.086,.76)


def edge(p,q,b,r,s,a,c,v,h=.97):
    n=max(1,ceil((c-a)/1.76))
    for j in range(n):
        l=a+(c-a)*j/n
        u=a+(c-a)*(j+1)/n
        z0,z1=r.top(l,s*v),r.top(u,s*v)
        wall=[(l,z0-2.45),(u,z1-2.45),(u,z1+h),(l,z0+h)]
        p.profile('Rubble',wall,s*v,.322,.861)
        b.profile('Collision',wall,s*v,.323)
        p.beam('Blocks',(l+.006,s*v,z0+h),(u-.006,s*v,z1+h),.427,.131,.836)
        if j in (0,n-1) and c-a>2.:
            q.box('Blocks',l,s*v,z0-.133,.376,.411,h+.244,.018,c=.744)
            q.slab('Limestone',l,s*v,z0+h+.218,.47,.481,.115,.013,c=.89)


def ends(r,s,width):
    a=s*width*r.s/r.c
    c=r.length+a
    return a,c


def shoulders(p,q,b,r):
    # Stop exactly at the lip of each walk-in room so the pavement cannot
    # emerge through a level floor across the uphill corner of a house.
    p,q,b=frames(p,q,b,r)
    width={HIGH:4.97,LOW:4.55}[r]
    for s in (-1.,1.):
        a,c=ends(r,s,width)
        first=r.project(r.x,r.y+s*5.)
        last=(r.length+r.s*s*5.,r.c*s*5.)
        strip=[first,last,(c,s*width),(a,s*width)]
        if s<0:strip.reverse()
        for f,m,h in ((p,'Blocks',-.002),(b,'Collision',0.)):
            f.face(m,[(u,v,r.top(u,v)+h) for u,v in strip],.831)
        p.profile('Rubble',[(a,r.top(a,s*width)-3.42),(c,r.top(c,s*width)-3.42),
                  (c,r.top(c,s*width)-.014),(a,r.top(a,s*width)-.014)],s*width,.043,.762)
        spans={
            (HIGH,-1):((a,4.25),(34.97,c)),
            (HIGH,1):((a,-.307),(30.47,c)),
            (LOW,-1):((a,9.43),(27.96,c)),
            (LOW,1):((a,-1.71),(25.31,c)),
        }
        for lo,hi in spans[r,s]:
            edge(p,q,b,r,s,lo,hi,width,.848 if hi-lo>1.6 else 1.34)
    if r is HIGH:
        # Leave a low foreground and open sky in the direction of the dome.
        patch(p,b,r,1,19.22,30.56,4.97,9.413,'WardManganaPaving')
        edge(p,q,b,r,1,19.15,22.856,9.33,.867)
        edge(p,q,b,r,1,26.38,30.57,9.33,.867)
        for a in (19.29,30.51):
            w0,w1=4.924,9.414
            z0,z1=r.top(a,w0),r.top(a,w1)
            for f,m in ((p,'Rubble'),(b,'Collision')):
                f.sub(x=a,a=90.).profile(m,[(w0,z0-2.181),(w1,z1-2.181),
                    (w1,z1+.902),(w0,z0+.902)],0.,.24,.789)
            p.beam('Blocks',(a,w0,z0+.902),(a,w1,z1+.902),.33,.118,.902)
        water(p,q,b)
    elif r is LOW:
        # A hoist at the landing, with rope passing over the rail.
        x,y=6.67,-4.271
        z=r.top(x,y)
        solid(p,b,'Cedar',x,y,z-.043,.246,.246,3.956,.017,.714,grain=3)
        p.beam(WOOD,(x,y+.61,z+3.579),(x,y-2.417,z+3.914),.213,.184,.73)
        p.beam(WOOD,(x,y+.3,z+3.57),(x,y,z+2.967),.147,.147,.69)
        p.beam(WOOD,(x,y-.06,z+2.428),(x,y-1.571,z+3.692),.142,.176,.813)
        q.rod('Wood',(x-.107,y-2.175,z+3.813),(x+.098,y-2.175,z+3.813),.175,.812,18)
        for k in (-1.,1.):
            q.rod('Rope',(x,y-2.175+k*.138,z+3.831),(x,y-2.175+k*.138,z+1.142),.019,.92,7)
        q.rod('Rope',(x,y-2.151,z+1.14),(x,y-.12,z+1.111),.021,.92,7)
        for j in range(5):
            q.ring('Rope',x,y,z+1.057+j*.037,.19,.018,16,6,.94)
        basket(q.sub(x,y-2.172,z+.759,k=1.33),'wine')


def water(p,q,b):
    """Stone trough and water jar on an open verge."""
    x,y=21.04,7.916
    z=HIGH.top(x,y)+.19
    f=p.sub(x,y,z)
    r=q.sub(x,y,z)
    g=b.sub(x,y,z)
    f.box('Blocks',0.,0.,-.817,2.44,.923,1.049,.027,.831)
    f.box('Battered',0.,0.,.222,2.18,.75,.147,.037,.688)
    for sign in (-1,1):
        f.box('Limestone',0.,.423*sign,.138,2.44,.167,.351,.028,.861)
        f.box('Limestone',sign*1.151,0.,.138,.136,.746,.353,.022,.827)
    f.slab('Water',0.,0.,.383,2.182,.681,.041)
    g.box('Collision',0.,0.,-.627,2.44,1.019,1.11)
    f.box('Rubble',-.586,.612,-.529,.743,.419,2.181,.016,c=.744)
    f.slab('Blocks',-.586,.612,1.79,.902,.578,.152,.021,c=.861)
    f.rod('Bronze',(-.586,.45,1.18),(-.586,.04,1.18),.043,n=12)
    f.rod('Bronze',(-.586,.05,1.18),(-.586,.05,1.077),.041,n=12)
    g.box('Collision',-.586,.612,-.312,.743,.418,2.106)
    # Supply the trough through its bronze spout. Match the jet to the
    # house-front sound and keep the little rings inside the stone basin.
    r.rod('Water',(-.586,.05,1.082),(-.586,.05,.381),.018,n=7)
    for j,rad in enumerate((.047,.112,.191,.264)):
        r.ring('Water',-.586,.05,.384,rad,.005-.0005*j,21,5)
    vessel(r.sub(.515,-.419,.489,k=1.27),handles=2)
    for j,y0 in enumerate((5.882,6.678,8.84)):
        pots(q,19.29,y0,HIGH.top(19.29,y0)+.961,0,'Herb' if j==0 else 'Bloom',.673+.05*j,j+12)
    # A small bed below the view corridor, not a tree in front of the dome.
    x,y=29.574,7.91
    z=HIGH.top(x,y)
    solid(p,b,'Rubble',x,y,z-.647,1.311,2.037,1.016,.023,.76)
    p.slab('Rubble',x,y,z+.401,1.19,1.915,.129,c=.793)
    tree(p,'Fig',x,y,z+.363,-40.,.697,b)
    for j in range(8):
        herbs(q,q.rng,x+.433*sin(9*j),y-.847+j*.219,z+.363,'Bloom',.92)

def gallery(p,q,b):
    # A loft against the back wall of the yard. Stairs climb along the wall
    # to leave a clear path between the arch and the lower stair.
    x1,x2=10.68,17.384
    y=-YARD_END+.174
    level=2.754
    solid(p,b,'Rubble',18.383,y,-.451,15.46,.325,5.28,.016,.721)
    p.box('PaleBrick',18.383,y,4.714,15.502,.418,.282,.012,c=.831)
    def at(f):return f.sub(.5*(x1+x2),y+.174,level)
    balcony(at(p),at(q),at(b),x2-x1+.19,3,gallery=True,landing=True)
    x=x2+TOP_RUN
    z=y+.993
    stairs(p.sub(x,z,0.,90.),b.sub(x,z,0.,90.),1.644,level,TOP_RUN,18,'Blocks')
    # Overlap the stair and gallery colliders across the top nosing.
    b.slab('Collision',x2,z,level,.084,1.604,.122)
    for s in (-1.,1.):
        v=z+.744*s
        for j in range(7):
            t=j/6.
            p.box(WOOD,x-TOP_RUN*t,v,t*level+.01,.111,.132,1.046,.011,c=.779,grain=3)
            q.slab('Cedar',x-TOP_RUN*t,v,t*level+1.106,.141,.154,.078,.016,c=.781)
        for dz in (.508,1.063):
            p.beam('Cedar',(x,v,dz),(x2,v,dz+level),.104,.096,.861)
        b.profile('Collision',[(x2,level-.04),(x,-.04),(x,1.101),(x2,level+1.101)],v,.106)
    for x in (11.,13.678,16.852):
        solid(p,b,'Cedar',x,-15.47,-.033,.167,.205,5.196,.009,.727,grain=3)
        p.box('Blocks',x,-15.47,.011,.295,.338,.237,.019,c=.825)
        for s in (-1.,1.):
            p.beam(WOOD,(x,-15.47,2.04),(x+s*.444,-15.47,2.485),.115,.153,.804)
    for j,x in enumerate((11.861,13.226,15.127,16.265)):
        hanging(q.sub(x,-15.193,level+.994),.864,.931+.163*j,
                ('Ivy','Indigo','Flax','Mulberry')[j],'Saffron',j*.637)
    # One-sided tiled roof, supported by the wall and three upright posts.
    from monastery_fronts import slope
    slope(p,q,b,'UmberPans',[(17.632,-14.861,5.114),(10.469,-14.861,5.114),
              (10.469,-17.417,5.781),(17.632,-17.417,5.781)])
    p.box(WOOD,14.055,-15.467,4.989,7.092,.211,.216,.011,.738,grain=1)
    p.box(WOOD,14.055,-17.024,4.946,7.017,.228,.693,.017,.666,grain=1)
    bench(p,q,b,14.025,3.94,.813,.818,-16.411,trestle=True)
    from quay_trades import bolt,BOLTS
    for j in range(6):bolt(q.sub(12.501+.602*j,-16.417,.818),BOLTS[j],.521)
    oil_dish(q.sub(13.678,-15.573,2.205,180.))


def courtyard(p,q,b):
    p,q,b=frames(p,q,b,HIGH,COURT)
    # Two entrances. The undercroft of the street house rises gently
    # towards the court. The second, downhill gap needs a stone stair.
    z=HIGH.top(STAIR,-STAIR_LIP)+.093-COURT
    x=STAIR
    y=-STAIR_LIP
    floor(p,b,'Blocks',x,y-.227,z,2.966,.485,2.157,.834)
    step=y-.469
    stairs(p.sub(x,step,z,180.),b.sub(x,step,z,180.),2.929,-z,COURT_RISE,12,'Flags')
    end=step-COURT_RISE
    floor(p,b,'Flags',x,(-REAR+end)*.5,0.,2.956,REAR+end+.02,3.51,.741)
    for s in (-1.,1.):
        px=x+1.383*s
        p.beam(WOOD,(px,step,z+.919),(px,end,.904),.108,.089,.796)
        for i in range(5):
            p.box(WOOD,px,step-COURT_RISE*i/4,z-z*i/4,.081,.117,.951,.009,c=.75,grain=3)
        wall=b.sub(px,step,0.,-90.)
        wall.profile('Collision',[(0,z-.03),(COURT_RISE,-.03),
                     (COURT_RISE,.94),(0.,z+.939)],0.,.115)
    # Course the paving between the entrances and the loggia. A hairline
    # drain down the middle breaks up the light. Use a single floor collider.
    x0,x1=10.55,26.131
    y0,y1=-YARD_END,-REAR
    floor(p,b,'Rubble',(x0+x1)*.5,(y0+y1)*.5,-.035,x1-x0,y1-y0,4.157,.816)
    b.slab('Collision',(x0+x1)*.5,(y0+y1)*.5,0.,x1-x0,y1-y0,.117)
    for i in range(12):
        y=y0+(y1-y0)*(i+.5)/12.
        width=(x1-x0)/11.
        for j in range(-1,11):
            x=x0+(j+(i%2)*.5)*width
            lo=max(x0,x)
            hi=min(x1,x+width)
            if hi-lo<.02:continue
            m='Flags' if i not in (4,10) else 'WardManganaPaving'
            p.slab(m,(lo+hi)*.5,y,-.001,hi-lo-.009,(y1-y0)/12.-.008,.067,.006,
                   c=.686+.213*p.rng.random(),offset=True)
    for x in (x0+.093,x1-.082):
        solid(p,b,'Rubble',x,(y0+y1)*.5,-3.38,.219,y1-y0,4.922,.013,.834)
        p.slab('Blocks',x,(y0+y1)*.5,1.596,.354,y1-y0,.136,.018,c=.907)
    # The dyers have their own run of vats. The hoist, bundles and drying
    # rails use the same cloth colours as the rolls back out on the street.
    p.instance('FH_Baths',16.911,-11.693,0.,180.,1.,98.)
    b.box('Collision',16.911,-11.693,-.003,3.55,1.016,.973)
    bench(p.sub(0,-11.37),q.sub(0,-11.37),b.sub(0,-11.37),20.20,2.26,.872,.733,0.)
    from monastery_front_work import bowl
    for j in range(5):
        g=q.sub(19.39+.394*j,-11.361+.109*sin(j*11.7),.872,73*j,k=.829+.149*sin(j*3.79))
        if j in (0,3):
            bowl(g)
        else:
            vessel(g,handles=j%2+1)
    basket(q.sub(14.22,-11.739,k=1.4),None)
    b.drum('Collision',14.22,-11.739,-.011,.307,.369,10)
    cask(p,q,b,11.376,-13.785,.97,True)
    cask(p,q,b,11.376,-14.606,.92,False)
    for i in range(2):
        for j in range(2):
            x=11.307+10.638*j
            y=-12.47-2.288*i
            solid(p,b,'Cedar',x,y,-.032,.142,.143,4.771,.016,.793,grain=3)
            for z in (3.154,4.381):
                q.drum('Rope',x,y,z,.126,.093,10,.733)
        clothesline(q,(11.307,y,4.449),(21.945,y,4.472),q.rng,6-i)
    gallery(p,q,b)


def side_courts(p,q,b):
    # One level off the water trough, reached by the gap in its wall.
    r,s,t=frames(p,q,b,HIGH,HALL)
    floor(r,t,'Flags',12.128,12.732,0.,3.104,3.296,4.472,.759)
    floor(r,t,'Flags',18.416,12.016,0.,9.472,4.734,4.472,.759)
    floor(r,t,'Flags',24.651,15.102,0.,2.998,4.305,4.472,.759)
    floor(r,t,'Flags',22.893,15.81,0.,.526,2.859,4.472,.759)
    x=24.653
    rise=HALL-HIGH.top(x,9.413)-.082
    stairs(r.sub(x,9.409,-rise),t.sub(x,9.409,-rise),2.984,rise,3.54,14,'Blocks')
    # The climbing strip replaces the part of the shelf it passes through.
    solid(r,t,'Rubble',21.145,9.657,-3.,4.061,.27,4.037,.011,.76)
    r.slab('Blocks',21.145,9.657,1.135,4.061,.361,.131,.012,c=.948)
    for x0,y,length in ((10.71,12.744,3.34),(26.013,13.431,7.739)):
        solid(r,t,'Rubble',x0,y,-3.84,.236,length,4.94,.011,.815)
        r.slab('Blocks',x0,y,1.132,.334,length,.129,.014,c=.941)
    solid(r,t,'Rubble',24.346,17.158,-3.71,3.522,.224,4.779,.013,.856)
    for x0 in (23.254,26.022):
        r.beam(WOOD,(x0,9.49,.984-rise),(x0,12.949,.935),.123,.079,.803)
    cask(r,s,t,25.231,16.323,.93,True)
    clothesline(s,(11.743,14.42,5.01),(22.514,14.31,4.92),s.rng,8)
    # A second yard serves the waterfront stores. The last stretch to
    # the wall remains part of the original gate, with no new plots.
    r,s,t=frames(p,q,b,LOW,MARKET)
    floor(r,t,'WardManganaPaving',10.089,13.204,0.,22.448,6.036,4.738,.796)
    for x0 in (-1.066,21.238):
        solid(r,t,'Rubble',x0,13.211,-3.79,.281,6.177,4.923,.013,.746)
        r.slab('Blocks',x0,13.211,1.207,.377,6.211,.139,.016,c=.859)
    x=11.345
    z=LOW.top(x,4.55)-MARKET+.103
    floor(r,t,'Flags',x,4.884,z,3.186,.711,3.191,.831)
    stairs(r.sub(x,5.235,z),t.sub(x,5.235,z),3.164,-z,7*.382,7,'Flags')
    floor(r,t,'Flags',x,9.071,0.,3.171,2.359,3.621,.821)
    for i in range(3):
        for j in range(2):
            from shorework import bale
            bale(r,t,1.104+1.116*i,11.138+.728*j,0.,j*3+i)
        cask(r,s,t,18.561+i*.804,11.262,1.-.061*i,i==2)
    for i in range(2):
        solid(r,t,'Cedar',5.303+10.747*i,11.076,-.133,.153,.161,4.411,.008,.813,grain=3)
    clothesline(s,(5.303,11.076,4.109),(16.05,11.076,4.109),s.rng,8)
    for x0 in (5.303,16.05):
        oil_dish(s.sub(x0,11.156,2.744))


def planted_verges(p,q,b):
    """A few fruit trees on the original slopes beyond the last returns."""
    from district_land import ground_z
    for r,u,v,kind,size,yaw in (
            (LOW,27.94,8.39,'Orchard',.866,-31.),
            (LOW,26.193,11.636,'Shade',.742,36.),
            (HIGH,37.971,17.992,'Orchard',1.071,12.),
            (HIGH,30.777,14.413,'Fig',.788,-88.)):
        x,y,_=r.pt(u,v)
        z=float(ground_z(x,y))
        tree(p,kind,x,y,z-.027,yaw,size,b)
        for i in range(11):
            dx,dy=cos(i*2.36),sin(i*2.36)
            radius=q.rng.uniform(.327,1.353)
            tx,ty=x+radius*dx,y+radius*dy
            herbs(q,q.rng,tx,ty,float(ground_z(tx,ty))-.014,
                  ('Sorrel','Bloom','Nettle','Herb')[i%4],q.rng.uniform(.78,1.228))


def overhangs(p,q,b):
    planted_verges(p,q,b)
    # Heights are over the existing pavement, not the centre of the block.
    # Keep space for the mounted head and for the shoulder camera.
    for r,x1,x2 in ((HIGH,5.89,8.31),(HIGH,17.681,12.636),(LOW,24.664,18.656)):
        f,g,h=frames(p,q,b,r)
        aa=(x1,-4.5,r.top(x1,-4.5)+5.497)
        bb=(x2,4.69,r.top(x2,4.69)+5.343)
        for x,y,z in (aa,bb):
            g.box(WOOD,x,y,z-.094,.141,1.351,.198,.009,c=.711,grain=2)
        clothesline(g,aa,bb,g.rng,6)

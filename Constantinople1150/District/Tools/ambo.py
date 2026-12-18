"""The ambo and raised walk. An interpretation of the account in Paul the
Silentiary. Dimensions, stone cuts and placement are working hypotheses.
Plates, two opposing stairs and curved side enclosures are modular.
"""
from bema import *
from arcades import column
MID=8.97
BASE=.164
DECK=2.936
RADIUS=2.218
EDGE=2.012
RUN=4.741
N=16
MOUTH=MID+EDGE+RUN
OUTSIDE=2.998
INNER=1.732

def stair_side():
    # A low stone guard, sloping with the stair. Straight courses carry the
    # cuff of worked ivory beside the hand. The nose is capped with gilt.
    p=Frame(Piece('AmboSlopingWall'))
    du=RUN;dv=DECK
    for m,w,z,h in [('Pavonazzetto',.231,-.331,1.311),('Black',.257,-.191,.094),
                       ('Giallo',.269,-.113,.046),('Chalk',.249,.011,.094),
                       ('Verde',.244,.172,.523),('Black',.257,.17,.016),
                       ('Black',.256,.683,.033),('Giallo',.261,.721,.051),
                       ('Uncut',.299,.806,.087),('Planished',.282,.882,.063),
                       ('CarvedGold',.317,.927,.033),('Chalk',.327,.971,.061)]:
        p.profile(m,[(0,z),(du,z+dv),(du,z+dv+h),(0,z+h)],0.,w,.927)
    for j in range(6):
        x=du/6*(j+.5);z=.424+x*dv/du
        a=p.sub(x,0,z)
        for k in (-1,1):
            u=a.sub(y=k*.124,a=180 if k==-1 else 0.)
            for s in (-1,1):
                y=.006
                u.beam('Uncut',(-.366,y,-.198*k),(.0,y,s*.234),.024,.013)
                u.beam('Uncut',(.0,y,s*.234),(.366,y,.198*k),.024,.013)
                for l in [-1,1]:
                    x0=.304*l
                    u.rod('CarvedGold',(x0,-.007,x0*.61*k+.123*s),(x0,.018,x0*.61*k+.123*s),.044,n=11)
    p.box('Pavonazzetto',0,0,-.174,.34,.341,1.239,.037,chip=.411)
    p.box('Planished',0,0,.862,.39,.39,.137,.013)
    p.box('CarvedGold',0,0,.812,.363,.363,.041,.006)
    p.box('Chalk',0,0,1.011,.441,.441,.074,.011,c=.912)
    p.drum('Planished',0,0,1.078,.124,.134,n=23,top=.074)
    p.round('CarvedGold',0,0,1.147,.117,n=20)
    p.mesh.save(False)
def flights(p,q):
    stair_side()
    step=RUN/N
    riser=DECK/N
    for a in (0.,180.):
        f=p.sub(a=a).sub(-RUN-EDGE)
        g=q.sub(a=a).sub(-RUN-EDGE)
        f.slab('Proconnesian',RUN*.5-.163,0,0,RUN+.551,2.504,.271,.023,c=.923,chip=.971)
        g.slab('Collision',RUN*.5-.159,0,.0,RUN+.551,2.469,.325)
        f.slab('Verde',-.314,0,.005,.244,2.376,.073,.008)
        f.slab('CarvedGold',-.337,0,.008,.051,2.376,.065,.004)
        # Flight on a slab with a shallow circular soffit at its upper end.
        f.profile('Chalk',[(.058,-.013),(RUN,-.013),(RUN,DECK-.187),(.217,.026)],0,1.912)
        g.profile('Collision',[(-.087,-.143),(RUN+.015,-.143),(RUN+.015,DECK),(RUN-.148,DECK),(-.087,.037)],0,1.995)
        for i in range(N):
            x=(i+.5)*step;z=(i+1)*riser
            f.slab('Pavonazzetto',x,0,z-.046,step+.011,2.133,riser+.168,.009,c=f.rng.uniform(.777,.917),offset=True)
            f.slab('Proconnesian',x-.013,0,z,step+.044,2.103,.083,.011,c=f.rng.uniform(.811,.958),offset=True,chip=.789)
            f.box('Giallo',x-.173,0,z-.044,.014,2.077,.016,.003)
            for side in (-1,1):
                f.slab('Uncut',x,side*.841,z+.002,step-.019,.099,.032,.003,c=.883)
        for s in (-1,1):
            y=1.037*s
            a1=f.sub(y=y);b1=g.sub(y=y)
            a1.instance('AmboSlopingWall',limit=98.)
            # Cover the lower slab sides with graduated rose-veined slabs.
            for j in range(8):
                l=j*RUN/8-.002;r=(j+1)*RUN/8-.005
                a1.profile('RedMarble' if j==0 else 'Pavonazzetto',
                        [(l,-.036),(r,-.036),(r,.058+r*DECK/RUN),(l,.058+l*DECK/RUN)],0,.232,c=.829+.066*(j%2))
            for j in range(6):
                x=RUN/6*(j+.5)
                for t in (-1,1):
                    a1.instance('RoundelChased',x,.131*t,.419+x*DECK/RUN,0. if t==1 else 180.,.481,limit=48.)
            b1.profile('Collision',[(-.104,-.175),(RUN+.073,-.175),(RUN+.073,DECK+1.01),(-.104,1.022)],0,.293)
            for m,h,z,w in [('Verde',.102,.0,.289),('Black',.024,.096,.283),('Giallo',.031,.117,.297)]:
                a1.box(m,(RUN+.144)*.5,0,z,RUN-.14,w,h,.006)

def collar():
    p=Frame(Piece('AmboSlab'))
    # Stepped lip and an inward dished soffit. There is room for singing
    # under the small dome, at the same height as the surrounding plinth.
    p.lathe('Chalk',0,0,DECK,[(0,0.),(0,2.196),(-.031,2.217),(-.354,2.174),
        (-.373,1.904),(-.427,1.869),(-.371,1.644),(-.33,1.571),(-.275,1.397),
        (-.207,1.063),(-.15,.685),(-.126,.31),(-.121,0.)][::-1],n=78,caps=False)
    for z,r,t,m in [(-.001,2.196,.021,'CarvedGold'),(-.079,2.224,.019,'Niello'),(-.316,2.20,.024,'CarvedGold'),
                      (-.369,2.178,.019,'Niello'),(-.381,1.618,.045,'Giallo'),(-.189,.994,.041,'GoldVault')]:
        p.ring(m,0,0,DECK+z,r,t,68,7)
    p.lathe('Planished',0,0,DECK,[(-.316,2.212),(-.061,2.229)],80,caps=False)
    p.drum('RedMarble',0,0,DECK-.155,.834,.052,53)
    p.drum('GoldVault',0,0,DECK-.158,.751,.043,48)
    p.drum('BlueSmalt',0,0,DECK-.164,.682,.051,45)
    for i in range(4):
        a=p.sub(a=i*90)
        a.floorpoly('GoldVault',[(-.071,.0),(.071,.0),(.113,.547),(-.113,.547)],DECK-.16,.013)
    # Circular carpet of inlaid marble on the upper platform.
    for i,(m,r) in enumerate([('Verde',1.814),('Black',1.782),('Giallo',1.749),('Black',1.72),
                     ('Pavonazzetto',1.476),('Proconnesian',1.22),('Verde',.986),('Giallo',.958),('RedMarble',.919)]):
        p.drum(m,0,0,DECK-.046,r,.048+i*.0022,68,c=.879,top=r-.002)
    for i in range(42):
        a=p.sub(a=i*360/42)
        a.floorpoly('Porphyry' if i%2 else 'Chalk',[(-.103,1.583),(0,1.693),(.103,1.583),(0,1.497)],DECK+.023,.047,.889)
    for j in range(24):
        a=p.sub(a=15*j)
        a.drum('Giallo',0,1.345,DECK-.013,.111,.037,17,b=.004)
        a.drum('Porphyry' if j%2 else 'Verde',0,1.345,DECK,.09,.028,17,b=.006)
    p.mesh.save(False)


def belt(f,q,r,a,span,z,h,w,material,solid=True,c=.951):
    # Overlapping ends disappear in the supporting posts. Sweep top, outer
    # elevation, underside and inner curve about one centre.
    n=max(4,round(span*r*.36))
    r0=r-w*.5;r1=r+w*.5
    f.lathe(material,0,0,z,[(0,r0),(0,r1),(h,r1),(h,r0),(0,r0)],n,c=c,caps=False,a=a,span=span)
    if solid:
        q.lathe('Collision',0,0,z,[(0,r0),(0,r1),(h,r1),(h,r0),(0,r0)],max(4,round(span*r*.12)),caps=False,a=a,span=span)
def small_order(p,q):
    collar()
    p.instance('AmboSlab',limit=104.)
    q.drum('Collision',0,0,DECK-.354,2.212,.368,n=36)
    # Eight small columns support the reading floor. Four opposing pairs.
    column('PulpitStem',.131,DECK-.381,'Pavonazzetto','MarbleCut',True)
    for i in range(8):
        a=p.sub(a=22.5+i*45.)
        b=q.sub(a=22.5+i*45.)
        a.instance('PulpitStem',0,INNER,0,0,limit=98.)
        b.drum('Collision',0,INNER,-.031,.181,DECK-.206,10)
        a.ring('CarvedGold',0,INNER,.058,.184,.013,n=24)
        a.ring('CarvedGold',0,INNER,.267,.149,.017,n=20)
    for i in range(38):
        a=p.sub(a=360*i/38.)
        a.instance('Pomegranate',0,2.199,DECK-.194,0,.391,limit=58.)
    for s in (0,180):
        a=p.sub(a=s);b=q.sub(a=s)
        for m,start,h,w in [('Black',0,.1,.262),('Chalk',.06,.898,.208),('Planished',.18,.684,.231),
                ('Niello',.159,.027,.26),('Niello',.821,.027,.26),('CarvedGold',.146,.011,.271),('CarvedGold',.844,.019,.271),
                ('Giallo',.909,.055,.241),('Chalk',.954,.094,.317)]:
            belt(a,b,2.101,29.,122.,DECK+start,h,w,m,solid=m=='Chalk' and h>.2)
        for i in range(7):
            ar=a.sub(a=-52.+i*104/6)
            ar.instance('RoundelChased',0,2.202,DECK+.493,0,.768,limit=64.)
            ar.instance('RoundelChased',0,1.996,DECK+.493,180,.623,limit=57.)
            for j in (-1,1):
                t=ar.sub(a=7.6*j)
                t.box('CarvedGold',0,2.222,DECK+.227,.018,.019,.575,.004)
                t.box('CarvedGold',0,1.986,DECK+.242,.014,.019,.532,.003)
        for sign in (-1,1):
            f=a.sub(sign*1.866,1.056,DECK)
            f.box('Pavonazzetto',0,0,0,.401,.383,1.061,.018)
            f.box('Planished',0,0,.959,.427,.422,.043,.014)
            f.box('CarvedGold',0,0,1.01,.463,.462,.061,.014)
            b.box('Collision',sign*1.87,1.056,DECK-.028,.357,.35,1.076)
    # East-facing book stand. Set close to the curve to leave a through path.
    a=p.sub(-.21,1.507,DECK+.014,192.)
    a.lathe('CarvedGold',0,0,0,[(0,.211),(.028,.224),(.048,.193),(.092,.112),(.186,.067),
                (.522,.047),(.563,.094),(.702,.092),(.776,.047),(.907,.045),(.945,.176),(.971,.186)],22)
    a.box('Cedar',0,0,.961,.674,.511,.046,.012,grain=1)
    a.box('CarvedGold',0,0,1.004,.688,.527,.019,.006)
    a.instance('Binding0',-.07,.02,1.023,-5,1.433,limit=42.)
    q.drum('Collision',-.21,1.507,DECK-.03,.312,1.131,n=12)
def outer_order(p,q):
    # Neither flight enters the lower choir. The singer's lower opening
    # faces south-east on one side and north-west on the other.
    rad=OUTSIDE
    top=5.232
    wall=1.781
    column('AmboRose',.194,top,'Pavonazzetto','CarvedGold',True)
    p.drum('Proconnesian',0,0,-.213,rad+.479,.216,n=84,b=.009)
    q.drum('Collision',0,0,-.241,rad+.459,.241,n=44)
    p.ring('Black',0,0,-.056,rad+.465,.018,n=80)
    p.ring('Giallo',0,0,-.022,rad+.472,.011,n=80)
    for i in range(38):
        a=p.sub(a=i*360/38.)
        a.floorpoly('Verde',[(.082,rad+.17),(-.086,rad+.163),(-.02,rad+.361),(.015,rad+.378)],.007,.041,.79)
    for s in (0,180):
        a=p.sub(a=s);b=q.sub(a=s)
        for j in range(4):
            angle=29.+j*122./3.
            f=a.sub(a=angle-90)
            g=b.sub(a=angle-90)
            f.instance('AmboRose',0,rad,0,0,limit=114.)
            g.drum('Collision',0,rad,-.054,.253,top,n=11)
            for z,r,t,m in [(.102,.277,.017,'CarvedGold'),(.227,.233,.029,'Bronze'),(.348,.204,.018,'CarvedGold'),(4.628,.179,.027,'Planished')]:
                f.ring(m,0,rad,z,r,t,n=26)
            f.instance('TriCandle',0,rad,top+.469,90.,1.1,limit=95.)
            if j==0:
                # Remain open and accessible below. A few guide stones
                # taper into the raised doorway.
                for i in (-1,1):
                    h=a.sub(a=angle-90+122/6+i*13.4)
                    h.box('Uncut',0,rad,0,.191,.312,1.813,.011)
                    h.box('Planished',0,rad,1.772,.236,.398,.108,.011)
                    k=b.sub(a=angle-90+122/6+i*13.4)
                    k.box('Collision',0,rad,-.03,.221,.327,1.902)
                xc=a.sub(a=angle-90+122./6.)
                xc.slab('Verde',0,rad,.017,1.214,.414,.058,.006)
                continue
            if j==3:continue
            for m,z,h,w in [('Giallo',0,.138,.229),('Chalk',.116,wall-.167,.206),('Black',.178,.034,.221),
                         ('Black',wall-.147,.041,.221),('Giallo',wall-.111,.083,.253),('Proconnesian',wall-.03,.111,.291)]:
                belt(a,b,rad,angle,122/3.,z,h,w,m,solid=m=='Chalk')
            for i in range(2):
                g=a.sub(a=angle-90+(i+.5)*122/6.)
                for part in (0,180):
                    ff=g.sub(y=rad+(.109 if part==0 else -.109),a=part)
                    for k in (-1,1):
                        t=ff.sub(k*.267)
                        t.box('Giallo',0,-.008,.269,.047,.041,1.294,.006,c=.908)
                        for dz in (.285,1.416):
                            t.rod('CarvedGold',(0,-.018,dz),(0,.017,dz),.061,n=13)
                        for d in (-1,1):
                            ff.beam('Verde',(0,.018,.942+d*.521),(k*.241,.011,.944),.033,.029)
                    ff.instance('RoundelChased',0,.018,.937,0,.496,limit=59.)
        # Crown of branches, with an open gap over the stairs.
        for m,z,h,w in [('CarvedGold',-.026,.093,.754),('Planished',.052,.379,.591),
                           ('Niello',.087,.286,.607),('CarvedGold',.429,.052,.672)]:
            belt(a,b,rad,23.,134.,top+z,h,w,m,False)
        for i in range(9):
            f=a.sub(a=-59.6+14.9*i)
            f.instance('Pomegranate',0,rad+.251,top+.237,0,.781,limit=66.)
            f.instance('Pomegranate',0,rad-.251,top+.237,180,.78,limit=62.)
        # Transverse beam above the first steps. Silver cross at either end.
        x=2.604
        a.box('Planished',x,0,top, .546,3.246,.372,.021)
        a.box('Niello',x,0,top+.137,.592,3.228,.127,.012)
        a.box('CarvedGold',x,0,top+.337,.674,3.411,.12,.012)
        a.instance('TreeCross',x,0,top+1.292,90.,.818,limit=94.)
        for k in [-1,1]:
            a.instance('RoundelChased',x+.273,k*.775,top+.192,-90.,.474,limit=65.)
            a.instance('RoundelChased',x-.273,k*.775,top+.192,90.,.474,limit=65.)
    for s in (-1,1):
        hang(p,0,s*2.859,top,2.704,'Lamp_SilverDish',1.144,.855)
    p.instance('Fit_Lamp_GlassSingle',0,0,DECK-.154,0,.678,limit=41.)
    p.instance('Glazing_Lamp_GlassSingle',0,0,DECK-.154,0,.678,limit=31.)
    lamp(p.pt(0.,0.,2.206),'Oil',12,311,2140)


WALK_END=21.57
def solea():
    p,q=point_pair('ClericalWalk')
    w=WALK_END-MOUTH
    x=(MOUTH+WALK_END)*.5
    # The east end stops short of the screen, retaining the cross passage.
    p.slab('Proconnesian',x,0,BASE,w+.036,2.665,.21,.011,chip=.816)
    q.slab('Collision',x,0,BASE,w+.031,2.642,.369)
    for i in range(9):
        p.slab('MarbleCut' if i%2 else 'Proconnesian',MOUTH+w*(i+.5)/9,0,BASE+.013,w/9-.008,1.793,.113,.008,c=p.rng.uniform(.733,.925),offset=True)
    for a in (0,180):
        f=p.sub(x,0,BASE,a).sub(y=1.091)
        g=q.sub(x,0,BASE,a).sub(y=1.091)
        g.box('Collision',0,0,-.106,w,.327,1.138)
        for m,h,d,z in [('Giallo',.08,.336,0.),('Proconnesian',.132,.273,.079),('Chalk',.071,.308,.837),
                          ('Verde',.061,.289,.908),('Pavonazzetto',.07,.358,.959)]:
            f.box(m,0,0,z,w,d,h,.009,c=.916)
        f.slab('Giallo',0,-.26,.017,w,.144,.046,.004)
        f.slab('Black',0,-.262,.019,w,.102,.063,.008)
        for i in range(5):
            x0=(i-2)*(w-.281)/4
            if abs(x0)>=w*.5-.176 and x0*(1 if a==0 else -1)<0:continue
            f.box('Pavonazzetto',x0,0,.019,.268,.291,1.115,.016,c=.963)
            f.box('Giallo',x0,0,1.074,.314,.326,.066,.007)
            f.box('Planished',x0,0,1.131,.331,.354,.038,.009)
            f.drum('Proconnesian',x0,0,1.158,.113,.059,n=23,b=.008)
            f.round('CarvedGold',x0,0,1.196,.076,n=13)
        for i in range(4):
            x1=(i-1.5)*(w-.281)/4
            t=f.sub(x1)
            t.box('Verde',0,0,.17,1.169,.17,.712,.013,c=.931)
            for side in (0,180):
                r=t.sub(a=side).sub(y=.079)
                for m,t0,x2,z0 in [('GoldVault',.018,.437,.249),('RedMarble',.022,.411,.22),('Giallo',.023,.381,.191)]:
                    for s in [-1,1]:
                        r.beam(m,(s*x2,.008,.519),(0,.008,.519-z0),t0,.026)
                        r.beam(m,(s*x2,.008,.519),(0,.008,.519+z0),t0,.026)
                for s in (-1,1):
                    r.rod('CarvedGold',(.422*s,0,.302),(.422*s,.017,.302),.05,n=13)
                    r.rod('Uncut',(.422*s,0,.729),(.422*s,.019,.729),.051,n=12)
                r.rod('Niello',(0,.001,.518),(0,.021,.518),.134,n=18)
                r.rod('CarvedGold',(0,.017,.518),(0,.027,.518),.121,n=18)
                filigree(r.sub(y=.034,z=.518),.099,.018,'RedMarble',rim=False)
    paired(p,q)

def at_ambo():
    summit=DECK+BASE+.014
    # Centre of a 31 cm radius capsule over the sloping stair collision
    # surface. Keep the check tied to that surface in both directions.
    gradient=(DECK-.037)/(RUN-.148+.087)
    def midway(distance):
        return BASE+.037+gradient*(distance+.087)+.31*(hypot(1.,gradient)-1.)
    middle=midway(RUN*.5)
    pts=[
        ('WestEnd',-21.,0.,0,16,0),('Bell',-7.48,-.12,0,11,0),
        ('Riser',.926,0.,0,23,0),('Up',MID-EDGE-RUN*.5,0.,middle,21,0),
        ('Landing',MID-EDGE+.273,0.,summit,8,0),
        ('High',MID-.777,0.,summit,6,0),('Book',MID+.329,.487,summit,-26,115),
        ('Across',MID+.588,-.519,summit,4,-92),('LookBack',MID+.908,.088,summit,1,180),
        ('East',MID+EDGE-.32,.0,summit,-11.,0),
        ('Down',MID+EDGE+RUN*.45,.0,midway(RUN*.55),-19,0),
        ('Walk',MOUTH+.711,.0,BASE,-9.,0),
        ('Screen',WALK_END-.743,.0,BASE,15.,0),
        ('Gap',22.622,.0,0.,8,127),
        ('Green',22.33,-3.724,0.,-6,157),
        ('Sight',15.798,-4.342,0.,12,142),
        ('Courtyard',7.247,-4.061,0.,21,63),
        ('TowardsWest',.74,-3.528,0.,7,179),
        ('End',-2.724,-.339,0.,14,1)]
    inspection('Ambo',[stop(*k,1.168 if i else 1.833,i==0) for i,k in enumerate(pts)])
    # Natural approach up the east stair, including the turn from the
    # cross-walk, ending on the nave floor without a warp.
    tour=[('Passage',22.731,4.206,0,8,-83),('Entry',22.646,0.,0,6,176)]
    tour.extend([(f'Return{i}',x,y,z,-pitch,180.) for i,(_,x,y,z,pitch,yaw) in enumerate(pts[2:13][::-1])])
    tour.append(('Leaving',-4.821,.0,0.,7,172))
    inspection('EastStair',[stop(*k,1.166 if i else 1.841,i==0) for i,k in enumerate(tour)])
    poses=[
        ('Enclosure',MID-2.843,-4.973,0.,11,60),
        ('Entry',MID-1.777,-2.062,BASE,1,41),
        ('Columns',MID-.707,-.776,BASE,9,5),
        ('Soffit',MID+.165,.127,BASE,66,-73),
        ('Out',MID+.93,.938,BASE,-8,47),
        ('Plinth',MID+1.948,2.196,BASE,11,55),
        ('King',MID+3.036,5.515,0.,16,-120)]
    inspection('Lower',[stop(*k,1.187 if i else 1.716,i==0) for i,k in enumerate(poses)])
    looks=[
        ('Doorway',-32.747,.051,0,9,0,73),('Front',-2.319,.088,0,16,0,71),
        ('ThreeQuarters',-.696,6.569,0,5,-35,68),('Order',MID+1.542,6.451,0,9,-101,70),
        ('Dome',MID,.0,summit,66,173,81),('Porphyry',MID,-.79,summit,9,-90,79),
        ('Carving',MID-2.161,3.232,0.,22,-74,52),('Inlay',MID-.344,.066,summit,-57,8,72),
        ('Cross',MID+.014,.014,summit,24,4,65),('Marble',MOUTH+2.844,2.333,0,-15,-97,53),
        ('Stairs',MOUTH+1.736,3.84,0,8,-144,62),('Procession',MID+1.5,0,summit,-7,0,68),
        ('Dusk',-2.311,5.791,0,13,-26,72),('Choir',MID+.35,-.319,BASE,8,-63,73)]
    inspection('Platform',[stop(*u[:-1],1.376,True,u[0] in ('Dusk','Choir'))+[u[-1]] for u in looks])

def ambo():
    p,q=point_pair('Pulpit',MID,0.,BASE)
    flights(p,q)
    small_order(p,q)
    outer_order(p,q)
    paired(p,q)
    solea();at_ambo()
    # Validate old walks and cameras against the more developed interior
    # even when generating only the stages after the sanctuary.
    from vaulting import dome_views
    from marble import aisle_inspection
    dome_views();aisle_inspection();bema_visits()

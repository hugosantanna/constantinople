"""The seaward wings. Local +Y faces the water. Dimensions are a proposal.

The vaulted lower apertures, open west loggia and eastern window groups
give the landing three distinct silhouettes. Reuse window and column stock,
retaining a continuous collision deck between pieces.
"""
from math import cos, sin, pi

import stonework as sw
from mason import Frame
from palace_mason import floor, flight, shaft, rail, garden, lantern, frame
from palatine_dress import dress, frieze
from house import hipped_roof, drape
from marmara_site import GALLERY, TERRACE, QUAY, station
from east_westwood_crowns import crowns


def marble_grille(p,x,y,z,w,h,colour='Verde'):
    t=p.sub(x,y,z)
    t.box('Dark',0,.012,0,w,.028,h,c=.64)
    for a in (-1,1):
        t.box('PalatineVein',a*(w*.5+.094),.08,-.04,.188,.256,h+.121,.012,c=.89)
        t.box(colour,a*(w*.5+.109),.218,.088,.041,.053,h-.121,.008,c=.877)
    for zz in (-.169,h):
        t.box('Proconnesian',0,.086,zz,w+.513,.349,.185,.013,c=.87)
    for j in range(7):
        x=(j-3)*w/7.
        t.rod('DullIron',(x,.066,0),(x,.066,h),.022,n=6)
    for j in range(4):
        t.box('Bronze',0,.087,h*(j+.5)/4.,w,.03,.051,.004,c=.77)


def blind(p,style):
    """Three battered arch faces, read from the water and at eye height."""
    v=3.41 if style==1 else 3.075
    z=5.773 if style==1 else 5.427
    p.box('PalatineBond',0,.169,QUAY-.025,7.984,.338,9.286,c=.754+.061*style)
    dress(p,0,.359,QUAY,7.95,1.783,4,.94,.17,tint=.811+.073*style)
    # Make the shadow of the recess with a projecting second order.
    p.spandrel('PalatineBond',0,.473,z,v,.269,10.212,n=19)
    p.voussoirs('ArchBrick',0,.627,z,v,.181,.481,n=31,
                accent='PalatineVein',every=6,rise=v)
    p.arch('PalatineVein',0,.718,z,v+.482,.147,.093,n=35)
    p.arch('ArchBrick',0,.402,z,v,.247,.23,n=17)
    for s in (-1,1):
        x=s*(v+4.)/2.
        p.box('PalatineBond',x,.455,QUAY,3.997-v,.299,z-QUAY,c=.885)
        p.box('PalatineBlock',x,.515,QUAY,4.-v,.38,1.798,.014,c=.769,chip=.67)
        p.box('PalatineVein',x,.468,z-.206,4.21-v,.666,.206,.012,c=.874)
        p.box('PalatineBlock',x,.458,QUAY+.05,4.11-v,.69,.37,.012,c=.875)
    if style==1:
        for x in (-1.086,1.086):
            marble_grille(p,x,.349,3.93,1.19,1.78)
        p.rod('Porphyry',(0,.351,7.34),(0,.391,7.34),.618,n=33)
        p.rod('PalatineVein',(0,.386,7.34),(0,.43,7.34),.516,n=33)
        for i in range(8):
            a=(i+.5)*pi/4
            p.rod('Giallo',(cos(a)*.287,.409,7.34+sin(a)*.287),
                  (cos(a)*.287,.453,7.34+sin(a)*.287),.1,n=7)
    elif style==0:
        marble_grille(p,0,.359,4.688,1.449,1.695,'Porphyry')
        p.box('PalatineBlock',0,.37,3.91,2.494,.171,.533,.024,c=.87)
    else:
        for i in range(3):
            x=(i-1)*1.73
            marble_grille(p,x,.352,4.015,.973,1.62)
            p.arch('PalatineVein',x,.434,5.791,.542,.196,.114,n=14)
    for z,h,d,m in ((9.513,.217,.682,'PalatineVein'),(9.731,.432,.757,'PalatineBond'),
                    (10.16,.199,.735,'Verde'),(10.35,.314,.923,'PalatineVein'),
                    (10.665,.257,1.029,'PalatineVein')):
        p.box(m,0,d*.492,z,7.988,d,h,.011,c=.847,offset=True)
    frieze(p,0,.971,10.399,7.899,.214)


def trumeau(p,q,style):
    """A trio of real openings with deep marble reveals and a low parapet."""
    d=.80
    tint=.898 if style==1 else .956
    p.box('PalatineBond',0,0,0,7.998,d,.824,c=.818)
    p.box('PalatineVein',0,0,.748,8.,d+.25,.229,.016,c=tint)
    q.box('Collision',0,0,0,8.,d,.98)
    for side in (-1,1):
        x=side*3.338
        p.box('PalatineBond',x,0,.933,1.324,d,4.09,c=.839)
        q.box('Collision',x,0,.93,1.324,d,4.19)
        shaft(p,q,side*.924,0,.963,3.374,.217,'PalatineVein','Verde')
        for zz in (1.331,2.624,3.891):
            p.box('Ivory',x,0,zz,1.329,d+.062,.08,.011,c=.879)
    for x in (-1.847,0,1.847):
        p.box('PalatineVein',x,0,4.309,1.851,1.124,.214,.019,c=.872)
        p.spandrel('PalatineBond',x,0,4.534,.925,d,6.425,n=13,rise=.917)
        for s in (-1,1):
            p.voussoirs('PalatineVein',x,s*.423,4.531,.934,.159,.18,n=14,
                        accent='Giallo',rise=.92)
    for s in (-1,1):
        p.box('PalatineBond',s*3.385,0,4.52,1.224,d,1.905,c=.904)
    p.box('Cedar',0,0,6.288,8.,1.112,.252,c=.78)
    q.box('Collision',0,0,4.325,8.,d,2.209)
    frieze(p,0,.411,5.831,8.,.376,.92)
    if style:
        # Paired fabric is drawn up the side of a single opening.
        for s in (-1,1):
            p.rod('Bronze',(s*3.13,-.54,4.379),(0,-.54,4.379),.039,n=8)
            drape(p,s*2.031,-.525,4.363,1.098,2.793,'Mulberry' if style==1 else 'Flax',1)


def templates():
    for i in range(3):
        p=Frame(sw.Piece('FH_BoukoleonGranary'+str(i)))
        blind(p,i)
        p.mesh.save(False)
        key='FH_BoukoleonTrio'+str(i)
        p=Frame(sw.Piece(key))
        q=Frame(sw.Piece(key+'Body','Proxy'))
        trumeau(p,q,i)
        p.mesh.save(False)
        q.mesh.save(False)
    p=Frame(sw.Piece('FH_BoukoleonGalleryPost'))
    q=Frame(sw.Piece('FH_BoukoleonGalleryPostBody','Proxy'))
    shaft(p,q,0,0,0.,4.15,.349,'Cipollino')
    p.mesh.save(False)
    q.mesh.save(False)


def service_bay(p):
    # The service way falls on the joint of two eight-metre bays (-70, -62).
    # Keep its four-metre opening clear up to the marble gate lintel.
    x=-66.
    for s in (-1,1):
        v=x+s*5.
        p.box('PalatineBond',v,.189,QUAY-.016,6.,.402,9.432,c=.79)
        dress(p,v,.396,QUAY,5.989,1.798,4,.992,.147,tint=.845)
        for h in (3.211,6.409):
            p.box('PalatineVein',v,.426,h,6.,.268,.156,.016,c=.815)
        marble_grille(p,v+.128*s,.396,4.05,1.217,1.785)
        p.box('PalatineBlock',v+2.29*s,.478,QUAY,1.,.375,6.538,.017,c=.767)
        p.box('PalatineVein',v+2.29*s,.517,QUAY,.978,.492,.469,.011,c=.854)
    p.box('PalatineBond',x,.223,7.607,4.009,.457,3.219,c=.801)
    for j in (-1,0,1):
        p.box('PalatineBlock',x+1.289*j,.539,8.016,1.279,.227,1.28,.031,c=.89)
        p.rod('Verde' if j else 'Porphyry',(x+1.289*j,.648,8.656),
              (x+1.289*j,.718,8.656),.511,n=32)
        p.rod('PalatineVein',(x+1.289*j,.713,8.656),(x+1.289*j,.75,8.656),.427,n=32)
    frieze(p,x,.525,9.652,15.98,.436,.867)
    p.box('PalatineVein',x,.395,10.389,16.,.882,.418,.019,c=.86)


def base(p,q,side):
    # The west service passage owns its four-metre slot from foundation to gallery.
    for x1,x2 in ([(5.,130.)] if side>0 else [(-130.,-68.),(-64.,-5.)]):
        floor(p,q,x1,x2,-30.,0.,GALLERY,'PalatineVein',-5.13)
    if side<0:service_bay(p)
    for i in range(15):
        x=(14.+8*i)*side
        if x in (-70.,-62.):continue
        p.instance('FH_BoukoleonGranary'+str((i*2+side)%3),x,0,0)
    if side<0:receiver(p)
    # A single shallow proxy honours the projection of the piers below the balcony.
    for x1,x2 in ([(10.,130.)] if side>0 else [(-130.,-68.),(-64.,-10.)]):
        q.box('Collision',(x1+x2)/2,.26,QUAY-.03,x2-x1,.534,9.6)
    # Upper promenade reachable from the central stair or either flank.
    a,b=sorted((5*side,130*side))
    floor(p,q,a,b,-52.,-30.,TERRACE,'TidePaleFlags',1.)
    t=p.sub(x=side*67.5,y=-30.)
    t.box('PalatineBond',0,-.134,10.89,125.,.291,4.92,c=.821)
    for i in range(15):
        x=side*(14+8*i)
        if abs(x)==102:continue
        dress(p,x,-29.97,11.,7.99,1.321,3,1.076,.089,tint=.822)
        if i%3==2:marble_grille(p,x,-29.94,12.85,1.13,1.47)
    for i,j in ((5,99.1),(104.9,129.81)):
        rail(p,q,side*i,-30.26,side*j,-30.26,16.,.995)
    flight(p,q,102*side,-19.,11.,180.,5.8,11.,5.,30,'PalatineVein',base=10.64,rails=True)



def receiver(p):
    """Deep loading aperture just above the freight platform's rear rail."""
    t=p.sub(-58.66,0,8.20)
    t.box('PalatineBlock',0,.804,-.187,2.612,.358,1.536,.029,c=.839)
    t.box('Dark',0,.996,-.028,2.121,.077,1.273,c=.368)
    for side in (-1,1):
        t.box('PalatineVein',side*1.131,1.198,0,.188,.541,1.204,.015,c=.774)
        # Boards folded back against the arch face. The upper rail is clear.
        for j in range(5):
            t.box('TideCedar',side*(1.349+.199*j),1.038,.032,.194,.125,
                  1.152,.007,c=.634+.044*j,grain=3)
        for z in (.17,.917):
            t.box('DullIron',side*1.716,1.113,z,.938,.061,.108,.008,c=.64)
    t.slab('PalatineVein',0,1.233,0.,2.691,.821,.176,.013,c=.874)
    t.box('PalaceOak',0,1.201,1.197,2.679,.57,.181,.013,grain=1,c=.824)
    for i in range(2):
        for j in range(3):
            t.box('Cedar',-.696+i*.573,1.116,.14*j+.002,.557,.205,.13,.009,c=.573+(.032*j))
    for x in (.36,.759):
        t.lathe('Amphora',x,1.216,0.,[(0,.094),(.29,.177),(.451,.141),
                                  (.497,.077),(.586,.09),(.603,.061)],14,c=.831)


def post(p,q,x,y):
    p.instance('FH_BoukoleonGalleryPost',x,y,11.)
    q.instance('FH_BoukoleonGalleryPostBody',x,y,11.)


def arcade(p,q,x0,x1,y,cornice=True):
    n=round((x1-x0)/4.)
    w=(x1-x0)/n
    z=15.14
    for i in range(n+1):
        post(p,q,x0+i*w,y)
    for i in range(n):
        x=x0+w*(i+.5)
        p.spandrel('PalatineBond',x,y,z,w*.5,.679,17.625,n=15,rise=1.544)
        for s in (-1,1):
            p.voussoirs('PalatineVein',x,y+.37*s,z,w*.5,.183,.329,n=15,
                        accent='ArchBrick',rise=1.535)
        if not cornice:continue
        p.box('Proconnesian',x,y,11.02,w,.455,.681,c=.817)
        q.box('Collision',x,y,10.91,w,.498,1.075)
        p.box('Verde',x,y,11.68,w-.005,.616,.17,.018,c=.778)
        for s in (-1,1):
            p.box('Porphyry',x,y+s*.235,11.172,w-.922,.037,.335,.015,c=.87)
    q.box('Collision',(x0+x1)*.5,y,z,x1-x0,.696,2.479)
    p.box('Cedar',(x0+x1)*.5,y,17.6,x1-x0+.48,.873,.241,c=.78,grain=1)
    if cornice:frieze(p,(x0+x1)*.5,y+.351,17.11,x1-x0,.347)


def arcade_roof(p,q,a,b):
    x=(a+b)*.5
    width=b-a
    p.box('TideCedar',x,-5.27,17.662,width+.21,9.796,.27,c=.83)
    for j in range(round(width/2.)):
        p.box('PalaceOak',a+1+2*j,-5.18,17.321,.235,9.89,.337,.009,c=.764,grain=2)
    hipped_roof(p.sub(x,-5.215),width+.18,9.479,17.88,.467,.392,tiles='UmberTiles',
                proxy=q.sub(x,-5.215))
    for i in range(round(width/8.)):
        x=a+4.+8*i
        for yy,m in ((-2.05,'Verde'),(-8.25,'Giallo')):
            p.box(m,x,yy,10.984,7.999,.201,.024,c=.786)
        if i%3==1:
            lantern(p,x,-5.18,17.642,1.693,1.248,power=248,reach=947)


def wicket(p,q,side,x):
    """A covered belvedere. Real shutters open out onto an uncovered garden."""
    t=p.sub(x,-6.08,11.)
    b=q.sub(x,-6.08,11.)
    for s in (-1,1):
        f=t.sub(0,s*5.524,a=0 if s>0 else 180.)
        g=b.sub(0,s*5.524,a=0 if s>0 else 180.)
        for i in (-1,1):
            f.box('PalatineBond',i*4.41,0,-.053,3.18,.986,9.35,c=.832)
            g.box('Collision',i*4.41,0,-.05,3.18,.986,9.342)
            for h in (1.02,3.379,6.096):
                f.box('PalatineVein',i*4.41,0,h,3.18,1.078,.161,.011,c=.884)
            marble_grille(f,i*4.41,.50,3.967,1.39,1.478)
        f.spandrel('PalatineBond',0,0,4.279,2.82,.986,9.297,n=21,rise=2.224)
        g.spandrel('Collision',0,0,4.279,2.82,.986,9.297,n=15,rise=2.224)
        f.voussoirs('PalatineVein',0,.539,4.28,2.819,.21,.381,23,
                    accent='Giallo',every=5,rise=2.226)
        if s>0:
            rail(t,b,-3.09,5.552,3.09,5.552,0.,.856)
        for zz in (7.078,8.675):
            f.box('PalatineVein',0,.159,zz,12.3,1.218,.242,.022,c=.9)
        for k in range(6):
            f.box('Porphyry',k*1.82-4.55,.506,7.525,1.552,.115,.901,.043,c=.839)
        f.box('PalaceOak',0,.196,9.153,12.564,1.303,.25,c=.771,grain=1)
        f=t.sub(5.543*s,0.,a=-s*90.)
        g=b.sub(5.543*s,0.,a=-s*90.)
        f.spandrel('PalatineBond',0,0,4.951,4.481,.911,9.297,n=22,rise=2.947)
        g.spandrel('Collision',0,0,4.951,4.481,.911,9.297,n=12,rise=2.947)
        for i in (-1,1):
            f.box('PalatineVein',4.759*i,0,0,.581,.936,9.21,.023,c=.829)
            g.box('Collision',4.759*i,0,0,.581,.936,9.21)
    for i in range(5):
        t.box('PalaceOak',i*2.18-4.36,0,8.94,.284,11.26,.329,.022,c=.917,grain=2)
    t.box('Cedar',0,0,9.257,12.09,11.431,.217,c=.861)
    hipped_roof(t,12.25,12.13,9.33,.525,.458,tiles='RussetPans',proxy=b)
    lantern(t,0.,0.,8.936,2.13,1.51,power=343,reach=996)


def range_wall(p,q,side):
    # Three palatial outlooks and twelve arcaded bays at each end.
    # A cross aisle on the rear edge allows a walk east to west through all of them.
    for x in (16.,72.,124.):wicket(p,q,side,x*side)
    for u,v in ((22.,66.),(78.,118.)):
        a,b=sorted((side*u,side*v))
        if side<0:
            arcade(p,q,a,b,-.632)
        else:
            # Wings run 44 m and 40 m. A 4 m solid pier makes up the first.
            for i in range(5):
                x=a+4.+i*8.
                name='FH_BoukoleonTrio'+str((i+(u==22))%3)
                p.instance(name,x,-.568,11.)
                q.instance(name+'Body',x,-.568,11.)
            if v-u>40.:
                p.box('PalatineBond',b-2,-.59,10.81,4.,.841,6.938,c=.871)
                q.box('Collision',b-2,-.59,10.81,4.,.841,6.938)
                marble_grille(p,b-2,-.156,12.087,1.937,2.848)
        arcade(p,q,a,b,-9.775,False)
        arcade_roof(p,q,a,b)
    # The end return closes the full-height side of the last pavilion.
    p.box('PalatineBond',129.667*side,-5.998,10.99,.603,10.316,9.217,c=.891)
    q.box('Collision',129.667*side,-5.998,10.99,.647,10.316,9.217)
    rail(p,q,129.78*side,-11.9,129.78*side,-30.1,11.)
    rail(p,q,129.78*side,-30.16,129.78*side,-51.81,16.)
    a,b=sorted((130.*side,150.*side))
    t=p.sub(140*side,-3.375)
    g=q.sub(140*side,-3.375)
    floor(p,q,a,b,-6.75,0.,9.77,'PalatineVein',-3.1)
    t.box('PalatineBond',0,3.252,2.94,20.,.36,6.609,c=.892)
    for j in range(4):
        marble_grille(t,j*4.8-7.2,3.453,5.137,1.821,2.153)
        dress(t,j*4.998-7.496,3.455,3.289,4.99,1.144,2,.82,.109,tint=.918)
    for s in (-1,1):
        t.box('PalatineVein',0,3.142*s,9.317,20.105,.728,.351,c=.94)
        t.box('PalatineBond',0,3.112*s,9.729,20.01,.682,1.177,c=.83)
        g.box('Collision',0,3.112*s,9.729,20.01,.682,1.177)
        for j in range(5):
            x=-8.+j*4.
            t.box('PalatineVein',x,3.112*s,10.862,2.51,.691,.791,.034,c=.835)
            g.box('Collision',x,3.112*s,10.862,2.51,.691,.791)
    # Hide the retaining wall core with actual masonry at the two cut ends.
    t.box('PalatineBond',9.928*side,0,3.11,.51,6.736,7.748,c=.791)


@crowns()
def terrace(p,q,side):
    from first_hill_garden import pot, vine
    for j,x in enumerate((17.,29.,41.,53.,65.,77.,89.,114.,124.)):
        x*=side
        for y1 in (-18.2,-24.):
            garden(p,q,x,y1,1.756 if y1==-18.2 else 1.39,
                   'Fig' if (j+int(y1))%3 else 'YardSetCypress',11.,.94+.099*(j%3),2*j+side)
        if j%2:
            vine(p,x,-29.839,11.,scale=1.12)
        if j%3==0:
            pot(p,x+2.118*side,-28.94,11.,'iris',yaw=32.,scale=1.17)
    for i in range(6):
        x=side*(14.+i*14.)
        p.box('Verde',x,-14.,10.99,13.994,.223,.021,c=.892)
        p.box('Giallo',x,-14.216,10.99,13.994,.053,.022,c=.871)
    # The upper edge is a place to look back over the fleet. Keep the two
    # landward roads and the central descent free of barriers.
    for j,x in enumerate((10.,21.,39.,58.,77.,89.,114.,124.)):
        garden(p,q,x*side,-34.92,1.39,'YardSetCypress',16.,.998,j)
    for i in range(2):
        center=side*(38.+52.*i)
        for k in range(5):
            x=center+(k-2)*5.826
            if abs(x)>100:continue
            if abs(x-48.)<6:continue
            garden(p,q,x,-47.71,1.428,'Fig',16.,1.07,k)


def build():
    templates()
    for side,label in ((-1,'West'),(1,'East')):
        with station(label+'Walls') as (p,q):base(p,q,side)
        with station(label+'Windows') as (p,q):range_wall(p,q,side)
        with station(label+'Court') as (p,q):terrace(p,q,side)
    return dict(frontage=300.,gallery=GALLERY,upper=TERRACE,
                stairs=[-102.,0.,102.],service=-66.)

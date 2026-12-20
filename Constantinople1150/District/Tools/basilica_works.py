"""Original maintenance works for the First Hill cistern visit.

Only the gate facing the Milion is placed in the persistent city. Movable
leaves rotate around local +Y. Their real deck is also their collision.
"""
from itertools import pairwise
from math import cos,sin,tau,atan2,degrees,dist
import numpy as np

import stonework as sw
from mason import Frame
from basilica_site import SITE,DOOR,WATER,DECK,TOP,STAIR,WAYS,WHEELS,GAP,HEADS


def lamp(p):
    p.lathe('GroveVerdigris',0,0,0,[(0,.119),(.053,.155),(.083,.154),(.103,.093),
        (.243,.107),(.304,.162),(.338,.144),(.368,.113)],16,c=.937)
    p.drum('OilInAmber',0,0,.33,.102,.044,16)
    for j in range(5):
        f=p.sub(a=72*j)
        f.rod('Bronze',(.129,0.,.317),(.163,0.,.664),.009,n=7)
        f.rod('Bronze',(.163,0.,.664),(0,0,.763),.01,n=6)
    p.ring('Bronze',0,0,.666,.17,.018,16)
    p.lathe('Flame',0,0,.365,[(0,.02),(.06,.062),(.133,.047),(.238,.017),(.277,.0)],9,warp=.3)
    p.drum('Bronze',0,0,.744,.04,.058,8)


def archway(p):
    # A compact waterworks threshold, brick voussoirs and a wave incised
    # across the marble lintel. No church glass, crosses or gold cupola.
    p.box('TideOldBrick',0,1.348,0.,4.519,2.161,3.157,.028,c=.893)
    p.slab('GroveQuoin',0,1.193,3.308,4.692,2.601,.169,.029,c=.862)
    p.slab('RoseTiles',0,1.243,3.495,4.877,2.701,.211,.036,c=.914)
    p.box('DullIron',0,.201,0.,2.209,.142,2.786,c=.343)
    for side in (-1,1):
        f=p.sub(side*1.622)
        f.box('RedBrick',0,.527,-.17,1.252,1.01,3.293,.021,c=.887)
        f.box('TideLimestone',0,.439,0.,1.289,1.247,.412,.04,c=.84)
        f.box('GrovePaleStone',0,.218,1.862,1.139,.798,.213,.027,c=.879)
        f.box('RainCopper',0,-.139,1.386,.429,.454,.091,.014,c=.827)
        lamp(f.sub(0,-.167,1.467,k=.763))
    p.spandrel('OldBrick',0,.147,1.917,1.022,.238,3.176,rise=.83)
    p.voussoirs('TideRedBrick',0,-.018,1.899,1.032,.284,.286,
                17,'TidePaleBrick',5,.95,rise=.832)
    p.slab('TideLimestone',0,-.04,.068,2.295,1.028,.171,.023,c=.829)
    for j in range(12):
        x=(j-5.5)*.161
        p.box('FH_WaterOak',x,.088,.067,.158,.146,1.792,.009,c=p.rng.uniform(.77,.99),
              grain=3,offset=(.5,1.+.067/1.792))
    p.arch('Bronze',0,.024,1.922,1.019,.137,.044,n=18,rise=.824)
    p.box('GroveVerdigris',0,.008,1.857,2.21,.186,.143,.021,c=.904)
    for j in range(15):
        x=(j-7)*.125
        p.box('Iron',x,.021,1.917,.031,.045,.801*(1-(x/1.03)**2)**.5,.006,c=.758)
    from civic_relief import waterworks
    waterworks(p)
    # Three courses of bronze wave ornament above a pair of ring pulls.
    for j in range(3):
        for i in range(6):
            p.arch('FH_ChasedSalt',.266*(i-2.5),-.009,2.092+j*.128,.117,.087,.026,n=8,rise=.078)
    for x in (-.161,.161):
        p.rod('Bronze',(x,.069,1.186),(x,-.104,1.186),.064,c=.889,n=12)
        for j in range(12):
            def ring(t):return (x+.081*cos(t),-.105,1.109+.091*sin(t))
            p.rod('FH_ChasedFillet',ring(tau*j/12.),ring(tau*(j+1)/12.),.013,n=11)
    for z in (.298,1.505):
        p.box('FH_ChasedGunmetal',0,.009,z,1.966,.051,.137,.009,c=.743)
        for i in range(12):
            p.rod('Bronze',((i-5.5)*.161,.0,z),((i-5.5)*.161,-.033,z),.021,n=8)


def entrance():
    p=Frame(sw.Piece('FH_BasilicaDoor'),*DOOR)
    q=Frame(sw.Piece('FH_BasilicaDoorBody','Proxy'),*DOOR)
    archway(p)
    q.box('Collision',0,1.179,-.25,4.591,2.627,3.694)
    q.slab('Collision',0,-.219,.063,2.271,.721,.23)
    for x in (-1.622,1.622):sw.lamp(p.pt(x,-.409,1.842),'Vesper',195,510,2428)
    p.mesh.save()
    q.mesh.save()


def water():
    # A full rippled reflecting surface. Analytic normals retain long glints
    # even where the displacement is less than a centimetre.
    p=sw.Piece('FH_BasilicaPool',df=False,cast=False,nanite=False)
    x,y=np.meshgrid(np.linspace(-69.612,69.612,701),np.linspace(-31.21,31.21,315))
    n,m=x.shape
    z=np.zeros_like(x)
    dx=np.zeros_like(x)
    dy=np.zeros_like(x)
    for a,b,r in ((1.1,1.8,.006),(7.72,-2.45,.0021),(4.71,3.61,.0031),(-6.,9.42,.0029)):
        phi=x*a+y*b
        z+=r*np.sin(phi)
        dx+=r*np.cos(phi)*a
        dy+=r*np.cos(phi)*b
    for u,v in ((4.8,9.6),(4.8,-9.6),(-43.2,4.8),(-57.6,-24.)):
        r=np.hypot(x-u,y-v)+.001
        z+=np.sin(14*r)*.011*np.exp(-r*.75)
        q=np.cos(14*r)*.101*np.exp(-r*.75)
        dx+=q*(x-u)/r
        dy+=q*(y-v)/r
    pos=np.stack([x,y,z+WATER],-1).reshape(-1,3)
    ns=np.stack([-dx,-dy,np.ones_like(x)],-1).reshape(-1,3)
    ns/=np.linalg.norm(ns,axis=-1,keepdims=True)
    left=np.arange(m*n).reshape(n,m)[:-1,:-1].ravel()
    tris=np.vstack((np.column_stack([left,left+1,left+m]),np.column_stack([left+m,left+1,left+m+1])))
    colors=np.full((len(pos),4),255,dtype='u1')
    colors[:,:3]=[77,138,126]
    p.raw('Water',pos,ns,pos[:,:2],tris,colors)
    p.save(at=SITE.pt(0,0,0),yaw=SITE.a)


def stairs(p,b):
    (top,z),(bottom,floor)=STAIR
    q=p.sub(25.057,0.,TOP,-90.)
    archway(q)
    b.box('Collision',26.218,0.,TOP-.25,2.613,4.62,3.73)
    for f,mat in ((p,'TidePaleBrick'),(b,'Collision')):
        f.slab(mat,23.941,0.,TOP,2.299,3.41,TOP+.051)
    for i in range(24):
        u=top+(bottom-top)*(i+.5)/24.
        h=z+(floor-z)*(i+1)/24.
        p.slab('TideLimestone',u,0,h,.349,2.742,h+.012,.017,c=p.rng.uniform(.709,.92))
        b.slab('Collision',u,0,h,.351,2.742,h+.02)
        for s in (-1,1):
            p.slab('OldBrick',u,s*1.438,h+.22,.35,.306,h+.25,c=.793)
            p.slab('MarbleCut',u,s*1.438,h+.283,.35,.372,.084,.015,c=.907)
    for s in (-1,1):
        p.rod('Cedar',(top,s*1.438,z+.861),(bottom,s*1.438,floor+.861),.062,n=9)
        for j in range(7):
            u=top+(bottom-top)*j/6.
            h=z+(floor-z)*j/6.
            p.box('OldDoor',u,s*1.438,h+.057,.113,.127,.839,.009,c=.76,grain=3)
            p.drum('Bronze',u,s*1.438,h+.89,.104,.093,9,b=.012)
        a=(top+.016,s*1.44,z+.451)
        d=(bottom-.048,s*1.44,floor+.451)
        b.beam('Collision',a,d,.292,.98)
        b.box('Collision',24.,s*1.442,TOP-.38,2.47,.245,1.33)
        p.rod('Cedar',(22.8,s*1.44,z+.87),(25.,s*1.44,z+.87),.062,n=9)


def pontoon():
    # Tiling in half widths keeps every joint flush, including the T-junctions.
    # Each branch has a different grain and arrangement of coping nails.
    grids={}
    for way in WAYS:
        for (x,y),(u,v) in pairwise(way):
            a,b=round(x/1.2),round(y/1.2)
            c,d=round(u/1.2),round(v/1.2)
            along=a!=c
            for i in range(min(a,c)-int(not along),max(a,c)+int(not along)):
                for j in range(min(b,d)-int(along),max(b,d)+int(along)):
                    grids[(i,j)]=along
        for x,y in way[1:-1]:
            a,b=round(x/1.2),round(y/1.2)
            for i in (a-1,a):
                for j in (b-1,b):grids[(i,j)]=True
    # Finish on the centre line of the aisle, one bay before the spolia.
    # The earlier wide landing occluded the heads from a standing eye.
    for i in (-53,-52):
        for j in range(-19,-16):grids[(i,j)]=True
    for i in (-5,-4):
        for j in (-18,17):grids[(i,j)]=True
    # Clear the entire draw. No proxy should let the player walk on water.
    assert not any(-20<=i<-12 and -1<=j<=0 for i,j in grids)
    return grids


def jetty(p,b):
    for r in range(4):
        f=Frame(sw.Piece('FH_BasilicaOak'+str(r),df=False))
        for j in range(5):
            t=.24*(j-2)
            f.slab('FloorBoard' if j!=r else 'Cedar',t,0.,f.rng.uniform(-.005,.006),
                   .234,1.197,.119,.008,c=f.rng.uniform(.63,.898),grain=2,offset=True,chip=.92)
            for s in (-1,1):f.drum('Iron',t,s*.464,-.006,.017,.016,6,c=.738)
        for s in (-1,1):f.box('TideWood',0.,s*.461,-.285,1.202,.135,.183,.012,c=.71,grain=1)
        f.mesh.save(False)
    tiles=pontoon()
    posts=set()
    for (i,j),along in tiles.items():
        x,y=1.2*(i+.5),1.2*(j+.5)
        p.instance('FH_BasilicaOak'+str(p.rng.randrange(4)),x,y,DECK,0 if along else 90)
        b.slab('Collision',x,y,DECK,1.201,1.201,.236)
        for side,(di,dj) in enumerate(((1,0),(0,1),(-1,0),(0,-1))):
            if (i+di,j+dj) in tiles:continue
            u,v=x+di*.578,y+dj*.578
            if abs(v)<1.13 and min(abs(u-k) for k in (*GAP,14.4))<.19:continue
            f=p.sub(u,v,DECK,90.*side)
            f.box('OldDoor',0,0,-.139,.126,1.205,.239,.011,c=.669,grain=2)
            # Occasional breaks for the mooring rings. Leave the view to
            # the two heads open, with a thin brass edging at foot level.
            if (u< -61. and v< -20.3) or (abs(v)>19. and abs(u+4.8)<1.5):continue
            if (i+5*j)%9==3:
                f.ring('Bronze',-.076,0,.119,.088,.021,12,5)
                continue
            f.rod('Rope',(0,-.607,.73),(0,0,.656),.028,n=7,c=.846)
            f.rod('Rope',(0,0,.656),(0,.607,.73),.028,n=7,c=.846)
            b.sub(u,v,DECK,90.*side).box('Collision',0,0,0,.143,1.202,.789)
            for ds in (-.596,.596):
                a,c=f.pt(0,ds,0.)[:2]
                key=(round(a*6),round(c*6))
                if key in posts:continue
                posts.add(key)
                post=f.sub(y=ds)
                post.box('TideWood',0,0,-DECK,.127,.131,DECK+.821,.016,c=.75,grain=3)
                post.drum('GroveVerdigris',0,0,.781,.093,.072,8,b=.009)
    return len(tiles)


def machines(p,b):
    # One moving solid per leaf. Keep the origin on the axis of rotation.
    leaf=Frame(sw.Piece('FH_BasilicaDraw','Solid',df=False,nanite=False))
    leaf.slab('OldDoor',2.399,0.,-.021,4.801,2.36,.119,c=.71)
    for i in range(20):
        x=(i+.5)*.24
        leaf.slab('FloorBoard',x,0,0,.233,2.399,.079,.008,c=leaf.rng.uniform(.691,.874),grain=2,offset=True)
        for s in (-1,1):
            leaf.drum('Bronze',x,s*.921,-.008,.031,.018,9,c=.957)
    for s in (-1,1):
        leaf.box('TideWood',2.39,s*.997,-.295,4.78,.204,.196,.014,grain=1,c=.79)
        leaf.box('GroveVerdigris',2.398,s*1.151,-.116,4.795,.102,.197,.008,c=.969)
    leaf.rod('Bronze',(.042,-1.257,-.092),(.042,1.257,-.092),.124,n=14)
    for j in range(3):
        x=4.074+.165*j
        for s in (-1.,1.):
            leaf.beam('GroveVerdigris',(x,s*.546,.009),(x+.319,0,.009),.041,.012)
    leaf.mesh.save(False)
    disc=Frame(sw.Piece('FH_BasilicaWindlass',df=False,nanite=False))
    for r,t,m in ((.619,.069,'Cedar'),(.669,.023,'GroveVerdigris'),(.511,.024,'Bronze')):
        for j in range(32):
            def pin(u):return (r*cos(u),0.,r*sin(u))
            disc.rod(m,pin(tau*j/32),pin(tau*(j+1)/32),t,n=8)
    for i in range(8):
        x,z=cos(tau*i/8),sin(tau*i/8)
        disc.rod('Bronze',(0,0,0),(.641*x,0,.641*z),.034,n=8)
        disc.rod('DullGold',(.601*x,-.019,.601*z),(.601*x,.113,.601*z),.037,n=7)
        if not i%2:
            disc.rod('Cedar',(.55*x,0,.55*z),(.824*x,0,.824*z),.046,n=9)
            disc.round('BronzeEdge',.799*x,0,.799*z-.057,.064,.118,n=9)
    disc.rod('Bronze',(0,-.454,0),(0,.173,0),.143,n=16)
    disc.rod('GroveVerdigris',(0,.173,0),(0,.201,0),.098,n=12)
    disc.mesh.save(False)
    for i,(x,y,z) in enumerate(WHEELS):
        f=p.sub(x,y,z,i*180.)
        f.instance('FH_BasilicaWindlass',0,0,1.199,static=False,style=('BasinWheelN','BasinWheelS')[i])
        f.box('TideLimestone',0,-.409,0,1.451,.694,.316,.043,c=.753)
        f.box('TideWood',0,-.391,.227,.342,.292,1.35,.036,c=.851,grain=3)
        f.rod('Bronze',(-.62,-.402,.317),(0,-.406,1.257),.091,n=9)
        f.rod('Bronze',(.62,-.402,.317),(0,-.406,1.257),.091,n=9)
        f.rod('Rope',(0,-.412,1.197),(0,-.845,10.27),.053,n=11)
        b.sub(x,y,z,i*180.).box('Collision',0,-.208,0,1.518,.688,1.956)
        p.instance('FH_BasilicaDraw',GAP[i],0.,z,180.*(1-i),static=False,style=('BasinLeafN','BasinLeafS')[i])
        for s in (-1.,1.):
            f=p.sub(GAP[i],1.34*s,z)
            f.box('TideLimestone',0,0,-z,.581,.546,z+.746,.045,c=.749)
            f.drum('GroveVerdigris',0,0,.712,.306,.122,8,b=.017)
            lamp(f.sub(z=.821))
            sw.lamp(f.pt(0,0,1.376),'BasinLamp',428,690,2360)
            b.box('Collision',GAP[i],s*1.34,0.,.571,.594,z+1.52)


def lighting(p):
    # Pools of low, warm work light against cool high masonry. Sparse
    # non-shadowing fill is cooked only with this sublevel.
    cage=Frame(sw.Piece('FH_BasilicaLamps',df=False))
    cage.drum('OldDoor',0.,0.,-DECK,.103,DECK+1.061,10,c=.841)
    cage.drum('Bronze',0,0,1.051,.161,.091,10,b=.019)
    lamp(cage.sub(z=1.13))
    cage.mesh.save(False)
    for x,y,z in ((24.,-1.43,TOP),(14.4,1.39,DECK),(7.2,-1.11,DECK),
                (5.9,9.6,DECK),(5.9,-9.6,DECK),(-.21,-20.29,DECK),(-.21,20.28,DECK),
                (-3.51,20.21,DECK),(-3.51,-20.21,DECK),(-10.71,14.4,DECK),(-10.71,-14.4,DECK),
                (-10.71,4.8,DECK),(-10.71,-4.8,DECK),(-31.2,1.08,DECK),(-34.68,-9.6,DECK),
                (-43.2,-15.47,DECK),(-43.2,1.073,DECK),(-52.8,1.073,DECK),
                (-53.89,-7.2,DECK),(-51.71,-19.2,DECK),(-55.2,-20.28,DECK),
                (-58.46,-18.13,DECK),(-63.45,-18.11,DECK)):
        p.instance('FH_BasilicaLamps',x,y,z)
        sw.lamp(p.pt(x,y,z+1.58),'BasinLamp',657,834,2320)
    for x in range(-6,7):
        for y in (-2,-1,0,1,2):
            z=6.819+.418*cos(x+y)
            # Small variations make the far end legible in long views.
            sw.lamp(p.pt(9.6*x,12.*y,z),'BasinAir',764 if (x+2*y)%4 else 1158,1231,
                    9210 if (x+y)%3 else 3853)
    for x,y in ((4.8,9.6),(4.8,-9.6),(-43.2,4.8),(-57.6,-24.),(-2.4,16.8)):
        sw.lamp(p.pt(x+1.01,y-.56,4.82),'BasinShaft',2740,976,10400)
    for x,y,_ in HEADS:
        sw.lamp(p.pt(x+.677,y+2.04,2.041),'BasinRelief',169,441,3620)


def build_works():
    p=SITE.sub(mesh=sw.Piece('FH_BasilicaGallery',df=False))
    b=SITE.sub(mesh=sw.Piece('FH_BasilicaGalleryBody','Proxy'))
    stairs(p,b)
    tiles=jetty(p,b)
    machines(p,b)
    lighting(p)
    water()
    p.mesh.save()
    b.mesh.save()
    return dict(deckSquares=tiles,water=WATER,deck=DECK,mechanisms=4)

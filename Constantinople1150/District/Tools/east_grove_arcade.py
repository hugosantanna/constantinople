"""A partly stripped garden walk and an occupied end under a repaired roof.

All damage and repair stages are scenic decisions. The two missing bays
have only short returns on solid masonry. The floor remains continuous.
"""
from math import pi,sin
from palace_mason import lantern
from east_fabric import coping
from east_grove_site import (ARCADE, WHITE, GREEN, RED, BOND, BLOCK, VEIN,
                             FOSSIL, VINE, OAK, HIT, SIDES)

H=3.219
TOP=5.519
BAY=5.34
WALLS=(404.667,414.333)
AXIS=409.5
FIRST=-67.79


def hanging(p,x,y,z,k=1.,n=7):
    """Sparse strands of flowering ivy from a coping facing local +Y."""
    a=p.sub(x,y,z,k=k)
    r=a.rng
    for j in range(n):
        u=(j-(n-1)*.5)*.183
        length=r.uniform(.517,1.739)
        segments=max(4,round(length/.162))
        pts=[]
        for i in range(segments+1):
            s=i/segments
            pts.append((u+.134*sin(4*s+j),.068+.105*sin(s*pi*.91+j*.66),-length*s))
        for i,(l,h) in enumerate(zip(pts,pts[1:])):
            a.rod('Stem',l,h,.009,c=.773,n=4,end=.873)
            for side in SIDES:
                g=a.sub(*l,a=side*28+r.uniform(-33.,33.))
                w=.119*r.uniform(.647,1.27)
                c=(77+r.randrange(47),123+r.randrange(48),54+r.randrange(29),23)
                g.face('ManganaVine',[(0,0,0),(side*w,.03,.03),
                        (side*w*.789,.064,-w*.54),(side*w*1.384,.092,-w),
                        (side*w*.47,.023,-w*.893)],c)
            if j==1 and i in (2,3,5):a.round('Linen',u,.111,l[2]-.04,.035,.061,5,c=.821)


def post(p,q,x,y,z,angle,scale=1.,power=88):
    """A hooded, oil-lit waymark on a reused pier, below branch height."""
    a=p.sub(x,y,z,angle,scale)
    a.box(BLOCK,0,0,-.074,.559,.556,.413,.024,c=.801,chip=.913)
    a.box(VEIN,0,0,.327,.438,.443,.807,.014,c=.89)
    a.box(FOSSIL,0,0,1.097,.536,.517,.136,.018,c=.877)
    a.drum('Bronze',0,0,1.219,.081,1.774,9,top=.033)
    a.drum('Iron',0,0,1.221,.138,.176,9,top=.094)
    a.rod('Iron',(0,0,2.916),(.583,0,2.916),.029,n=7)
    a.rod('Bronze',(0,0,2.474),(.457,0,2.92),.024,n=7)
    a.round('Bronze',0,0,2.979,.061,.128,8)
    lantern(a,.492,0,2.929,.151,.821,'Hood',power,572)
    q.sub(x,y,z,angle,scale).box(HIT,0,0,-.07,.551,.564,2.824)


def trim(f,x,y,z,width,mat=VINE,side=1,height=.36):
    t=f.sub(x,y,z,90+90*side)
    w=width*.5
    k=max(1,round(width/1.44))
    t.face(mat,[(-w,0,0),(w,0,0),(w,0,height),(-w,0,height)],.892,
           [(0,1),(k,1),(k,0),(0,0)])


def leaf_cap(f,u,h,r,stone=VEIN):
    g=f.sub(u,0,h)
    g.lathe(stone,0,0,-.534,[(0,r*.92),(.106,r*1.03),
                 (.372,r*1.41),(.421,r*1.373)],12,c=.909)
    for j in range(8):
        t=g.sub(a=j*45)
        t.rod(WHITE,(0,r*.96,-.461),(0,r*1.453,-.156),.046,n=5,end=1.49)
        t.rod(BLOCK,(0,r*1.098,-.397),(.122,r*1.297,-.261),.031,n=4)
    g.box(stone,0,0,-.153,2.954*r,2.954*r,.168,.021,c=.866,chip=.923)


def column(p,q,x,y,h,broken=False,colour=GREEN):
    f=p.sub(x,y)
    f.box(VEIN,0,0,-.016,1.044,1.061,.211,.023,c=.889,chip=.936)
    f.lathe(FOSSIL,0,0,.188,[(0,.48),(.094,.471),(.155,.375),(.189,.384),
            (.262,.423),(.306,.398),(.338,.343)],16,c=.837)
    finish=h if broken else h-.502
    f.drum(colour,0,0,.507,.333,finish-.491,14,top=.289,c=.793)
    q.box(HIT,x,y,.018,1.062,1.039,.317)
    q.drum(HIT,x,y,.116,.361,h-.115,10)
    if broken:
        # Open lead socket where a capital or shaft has been taken.
        f.drum(WHITE,0,0,h-.044,.302,.103,n=11,top=.278,c=.834)
        f.box('Iron',.027,-.032,h+.056,.097,.137,.009,c=.449)
        f.box('Bronze',.023,-.026,h+.057,.019,.087,.039,.006,c=.629)
        for j in range(5):
            u=f.sub(a=j*62+9)
            u.drum(FOSSIL,.174,0,h+.058,.079,.049+.025*j,5,top=.034,c=.762)
    else:
        leaf_cap(f,0,h,.326)
        f.drum('Giallo',0,0,h-.532,.349,.057,15,c=.829)


def blockpier(p,q,x,y,high,torn=False):
    p.box(BOND,x,y,-.037,1.172,1.284,high+.022,.017,c=.848,chip=.741)
    p.box(BLOCK,x,y,.026,1.289,1.461,.619,.021,c=.849)
    p.box(WHITE,x,y,.633,1.241,1.329,.123,.012,c=.888)
    p.box(FOSSIL,x,y,H-.157,1.342,1.39,.189,.019,c=.897,chip=.878)
    q.box(HIT,x,y,-.057,1.229,1.312,high+.068)
    if torn:
        for j in range(3):
            for k in range(3-j):
                p.box('PaleBrick',x+.324*(k-1),y+.208*j,high-.051+.123*j,
                      .338,.796,.137,.014,c=p.rng.uniform(.74,.918),chip=.979)


def arch(p,q,x,y,w,stone='PaleBrick',rise=1.747):
    r=w*.5
    p.spandrel(BOND,x,y,H,r,.856,TOP,18,rise=rise,c=.843)
    p.arch(BLOCK,x,y,H,r-.061,.877,.127,c=.832,n=21,rise=rise-.061)
    p.voussoirs(stone,x,y,H,r-.036,.951,.29,17,accent=VEIN,
                every=5,c=.887,rise=rise-.039)
    p.arch(FOSSIL,x,y,H,r+.263,.913,.073,c=.853,n=21,rise=rise+.265)
    p.box(BLOCK,x,y,TOP-.144,w,.986,.204,.019,c=.852,chip=.753)
    q.spandrel(HIT,x,y,H,r-.051,.874,TOP,13,rise=rise-.053)


def missing(p,x,y,w,sign):
    """Only the springing survives here. No floating half arch."""
    for j in range(4):
        a=j*8 if sign==1 else 180-8*(j+1)
        p.arch('PaleBrick' if j!=2 else VEIN,x,y,H,w*.5-.026,.917,
               .301+p.rng.uniform(-.032,.071),c=.773,n=3,start=a,span=7.84,rise=1.718)
    for h in range(3):
        p.box(BOND,x+sign*(w*.5-.051),y,H+.272*h,.774-.137*h,.814,.301,.024,
              chip=.867,c=.719)


def shelter(p,q):
    """The first two bays retain a patched, double-pitched roof."""
    a=p.sub(FIRST+BAY,AXIS)
    b=q.sub(FIRST+BAY,AXIS)
    span=2*BAY+1.083
    d=5.38
    eave=TOP+.306
    peak=TOP+1.913
    # Tile patches end at a timber and overlap along the ridge.
    for s in SIDES:
        side=a.sub(a=90)
        profile=[(0,peak),(s*d,eave),(s*d,eave+.166),(0,peak+.132)]
        for j in range(3):
            mat=('MarlTiles','BurntTiles','WeatheredTiles')[j]
            side.profile(mat,profile,span*(j-1)/3,span/3,.855+.034*j)
        b.sub(a=90).profile(HIT,profile,0,span)
        for j in range(17):
            x=((j+.5)/17-.5)*span
            a.rod('MarlTiles',(x,0,peak+.139),(x,s*d,eave+.164),.057,
                  c=a.rng.uniform(.741,1.),n=6)
            a.beam(OAK,(x,0,peak-.079),(x,s*d,eave-.083),.125,.174,c=.766)
        a.box(OAK,0,4.827*s,TOP+.056,span,.31,.303,.022,c=.743)
        for j in range(3):
            x=BAY*(j-1)
            a.beam(OAK,(x,0,peak-.61),(x,s*3.804,TOP+.223),.172,.158,c=.821)
            a.box('Iron',x,s*4.829,TOP+.052,.094,.351,.327,c=.601)
    for j in range(3):
        a.box(OAK,(j-1)*BAY,0,TOP+.047,.266,10.166,.237,.014,c=.769)
        a.box(OAK,(j-1)*BAY,0,TOP+.251,.211,.213,1.629,c=.811)
    a.box(OAK,0,0,peak-.174,span,.261,.197,c=.89)
    a.rod('MarlTiles',(-span*.5,0,peak+.161),(span*.5,0,peak+.161),.116,n=9)
    for j in SIDES:
        lantern(a,BAY*.504*j,0,peak-.114,2.195,.983,'Hood',182,692)
    # A surviving third roof truss carries thin laths and two sections of
    # weathered reed shade. Leave the centre open to moving patches of light.
    a.box(OAK,2*BAY,0,TOP+.057,.222,10.02,.279,.021,c=.742)
    for j in (-1,0,1):
        a.box('Cedar',BAY*1.519,4.337*j,TOP+.308,BAY+1.013,.201,.195,.011,c=.738)
    for j in range(18):
        x=BAY+.13+(BAY-.22)*j/18
        length=9.402 if j<10 else 4.782-j*.047
        a.box('Cedar',x,-4.724+length*.5,TOP+.478,.127,length,.123,c=.677,grain=2)
    for j in range(2):
        x=BAY+.167+.917*j
        for k in range(13):
            y=-3.901+.522*k
            u=(x,y,TOP+.625)
            v=(x+.714,y,TOP+.625)
            a.rod('Rope',u,v,.021,n=5,c=.723)
        a.box('OiledCloth',x+.381,-.698,TOP+.588,.803,6.572,.017,c=.666)


def clampblock(p,x,y,z,w,d,h,angle=0):
    """Clamp-shaped dark lead beds cut into a reusable block."""
    a=p.sub(x,y,z,angle)
    a.box(VEIN,0,0,0,w,d,h,.027,c=a.rng.uniform(.679,.908),chip=.976,offset=True)
    for s in SIDES:
        a.box('Iron',s*(w/2-.146),0,h-.009,.253,.039,.016,c=.322)
        a.box('Iron',s*(w/2-.247),0,h-.009,.049,.107,.018,c=.318)


def salvage(t,b,x,y,z,a=0.):
    """Stone sleepers, a strapped double runner and a loose hook."""
    p=t.sub(x,y,z,a)
    q=b.sub(x,y,z,a)
    for side in SIDES:
        p.box(OAK,0,.514*side,.046,3.44,.247,.209,.043,c=.661)
        p.beam(OAK,(1.601,.514*side,.143),(1.883,.514*side,.351),.238,.187,c=.719)
        for j in range(3):
            p.box('Iron',1.278-j*1.33,.514*side,.041,.089,.268,.238,c=.679)
    for j in range(5):
        p.box('Cedar',1.206-j*.608,0,.213,.527,1.51,.111,.018,c=.711)
    clampblock(p,0,0,.318,2.571,1.066,.398)
    clampblock(p,-.446,0,.701,1.389,.913,.302,2.11)
    for x in (-.971,.093):
        for j in range(3):
            for s in SIDES:
                p.rod('Rope',(x+j*.047,s*.753,.269),(x+j*.047,s*.451,1.019),
                      .021,.646,5)
            p.rod('Rope',(x+j*.047,-.459,1.019),(x+j*.047,.459,1.019),.021,.783,5)
    p.ring('Iron',1.46,0,.339,.139,.026,14,6,c=.867)
    for i in range(4):p.ring('Rope',1.986,0,.048+.039*i,.26+.018*i,.024,14,5,c=.793)
    q.box(HIT,.133,0,.001,3.685,1.448,.932)
    q.box(HIT,1.946,0,.009,.571,.59,.211)


def rubble(p,q,x,y,w,d,seed):
    """Brick and squared stones sorted, with a few fragments at the foot."""
    a=p.sub(x,y,a=seed)
    b=q.sub(x,y,a=seed)
    for j in range(2):
        for k in range(4-j):
            u=(k-(3-j)*.5)*w/4
            a.box(BLOCK if k%2 else FOSSIL,u,.178*d,.017+j*.279,
                  w*.244,d*.528,.284,.021,c=a.rng.uniform(.691,.852),chip=.996)
    for j in range(18):
        u=a.rng.uniform(-.482,.482)*w
        v=a.rng.uniform(-.48,-.101)*d
        f=a.sub(u,v,a=a.rng.uniform(-23.,46.))
        f.drum(a.rng.choice((FOSSIL,'PaleBrick','OldBrick')),0,0,.024,
               a.rng.uniform(.117,.229),a.rng.uniform(.119,.278),6,top=.124,c=.776)
    b.box(HIT,0,.019,.016,w,d,.481)


def arcade_floor(p):
    # The line of a lifted revetment runs over the old threshold. One leg
    # preserves green circles. The other is worn down to broken spine stones.
    p.box('GroveLeafVerge',-54.213,AXIS,-.041,29.87,8.088,.057,c=.899)
    for j in range(11):
        x=FIRST+.721+j*2.573
        p.box('GroveCartGrit',x,AXIS,.008,2.573,4.120,.016,c=.91)
        for s in SIDES:
            f=p.sub(x,AXIS+2.632*s)
            f.slab(WHITE if j<7 else BLOCK,0,0,.041,2.568,1.216,.092,.011,
                   c=p.rng.uniform(.71,.88),chip=.719,offset=True)
            if j>=6 and s==1:continue
            for mat,r,z in ((GREEN,.494,.044),('Giallo',.379,.047),
                            (VEIN,.303,.051),(RED,.233,.054)):
                f.drum(mat,0,0,.014,r,z-.014,14,c=.796)
            for u in SIDES:
                f.face(GREEN,[(.774*u,-.069,.044),(.996*u,0,.044),
                        (.774*u,.089,.044),(.624*u,0,.044)][::u],.879)
    for j in range(3):
        p.box(BLOCK,FIRST+2.72+j*BAY,414.332,-.04,5.212,1.007,.077,c=.89)


def gallery(p,q):
    p=p.sub(z=ARCADE)
    q=q.sub(z=ARCADE)
    arcade_floor(p)
    for j,y in enumerate(WALLS):
        for k in range(6):
            x=FIRST+k*BAY
            if (j,k) in ((0,0),(1,0),(0,3),(1,3),(0,4),(0,5)):
                blockpier(p,q,x,y,TOP+.027 if k!=3 else TOP+.105,torn=k>=3)
            elif j==1 and k>=4:column(p,q,x,y,.712 if k==4 else 1.28,True)
            else:column(p,q,x,y,H,False,WHITE if k%2 else 'Cipollino')
        for k in range(3):
            arch(p,q,FIRST+BAY*(k+.5),y,BAY)
        if j==0:
            arch(p,q,FIRST+BAY*4.5,y,BAY,FOSSIL)
            for side in SIDES:missing(p,FIRST+BAY*3.5,y,BAY,side)
        else:missing(p,FIRST+BAY*3.5,y,BAY,-1)
        side=1 if j==0 else -1
        for k in range(3):
            x=FIRST+BAY*(k+.5)
            trim(p,x,y+.494*side,TOP-.13,BAY-.011,side=side,height=.182)
    shelter(p,q)
    # A closed service bay, its plaster torn back to the masonry.
    p.box('DaphnePlaster',-65.12,404.4,.03,4.945,.418,4.914,.019,c=.771)
    p.box(BLOCK,-65.12,404.514,.022,4.963,.726,.642,.018,c=.894)
    q.box(HIT,-65.12,404.45,.017,4.944,.698,4.991)
    coping(p,q,-65.026,405.611,.049,3.455,.679)
    lantern(p,-65.077,405.219,5.068,1.183,.814,'Hood',96,522)
    hanging(p,-43.739,405.146,5.597,1.343,12)
    hanging(p.sub(a=180),54.077,-413.823,5.539,1.212,8)
    # An intact salvage stack opposite a broken end. The centre path stays open.
    salvage(p,q,-47.631,417.366,.0,7)
    rubble(p,q,-43.303,414.376,3.531,1.584,-5.51)
    rubble(p,q,-49.211,404.637,2.281,1.74,3.17)
    for j in range(4):
        # A detached shaft, resting on two timber chocks rather than hovering.
        a=p.sub(-54.37,417.267,a=-6.743)
        if j<2:
            a.box(OAK,j*1.873-.946,0,.023,.284,1.138,.167,.021,c=.798)
            for s in SIDES:a.box(BLOCK,j*1.873-.946,.391*s,.151,.331,.267,.257,.021,c=.719)
        else:
            a.rod(WHITE,(-1.521+1.529*(j-2),0,.496),(-.021+1.529*(j-2),0,.496),
                  .312,c=.787,n=14,end=.974)
    q.sub(-54.37,417.267,a=-6.743).box(HIT,0,0,.017,3.064,.967,.778)
    post(p,q,-40.864,412.357,.005,-78.,.899)
    post(p,q,-67.113,416.491,.005,-24.,.877)

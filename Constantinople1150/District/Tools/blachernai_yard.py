"""The fictional 1150 shift at BW 01. All positions are church metres less
ORIGIN. The support levels and hand targets are also the cast contract.
"""
from math import atan2, cos, degrees, dist, hypot, pi, sin

from blachernai_wall import ORIGIN, WALK_1, base, piece, save
from hawser import cable
from mason import Frame, Piece
from stonework import place

DECK = 19.08
LOWER = 15.22
LOADING = 11.62
LEGS = (8.20, 10.66, 13.12, 15.58, 18.04, 20.50)
CREW = (
    ('Dresser', 'strike', 14.13,-1.225, DECK,-90.),
    ('BedJoint','check',  17.31,-2.47,  DECK,-90.),
    ('Windlass','lift',    9.45,-1.,    DECK, 90.),
    ('Overseer','observe',11.88, 3.67,  LOADING,-154.),
)

# A fixed yoke height lets the runtime scale both outer falls with one actor.
# These payloads use their own local pivots, like the hoist at Mangana.
AXLE, LOAD, EYE, TRAVEL = DECK+3.608, LOADING+.34, 1.681, 7.31
BAY = (ORIGIN[0]+CREW[2][2], ORIGIN[1]+3.255)
HOIST = dict(base=(*BAY, LOAD), top=(*BAY, AXLE), eye=EYE, travel=TRAVEL,
             length=AXLE-LOAD-EYE, yaw=0.,
             sling='BlachernaiSling', cable='BlachernaiCable')


def boards(f, xs, start, width, count, z, thick):
    """Stagger butt joints over the transverse timbers."""
    dy = width/count
    for i in range(count):
        a = 0
        while a < len(xs)-1:
            b = min(len(xs)-1, a+(1 if a == 0 and i%2 else 2))
            x = (xs[a]+xs[b])/2
            y = start+(i+.5)*dy
            f.box('Wood',x,y,z-thick,xs[b]-xs[a]-.007,dy-.006,thick,
                  c=f.rng.uniform(.625,.964),grain=1,offset=True)
            a = b


def bind(f, x, y, z, r):
    # Turned loops bound to a pole with a crossed tie.
    f.drum('Rope',x,y,z-.062,r+.016,.121,n=9,c=.904)
    f.rod('Rope',(x-r*.59,y+r*.966,z-.073),(x+r*.58,y+r*.966,z+.066),
          .018,n=5,c=.916)


def ladder(f, foot, target):
    x,y = foot
    x1,y1,z = target
    z0 = base(f,x,y)-.119
    span = hypot(x1-x,y1-y)
    length = dist((x,y,z0),target)
    g = f.sub(x,y,z0,degrees(atan2(y1-y,x1-x)))
    for k in (-.327,.327):
        g.rod('Wood',(0,k,0),(span*1.105,k,(z-z0)*1.105),
              .054,n=7,c=.864,end=.863)
    n = round(length/.289)
    for i in range(1,n+1):
        t = i/n
        g.rod('Cedar',(span*t,-.368,(z-z0)*t),(span*t,.368,(z-z0)*t),
              .03,n=6,c=.697)


def scaffold():
    f = piece('Decks')
    for i,x in enumerate(LEGS):
        for y in (-2.703,.04):
            bottom = base(f,x,y)
            f.box('Bedrock',x,y,bottom-.14,.425,.398,.263,.032,c=.821,chip=.42)
            hi = DECK+f.rng.uniform(.817,1.268)
            f.rod('Wood',(x,y,bottom+.061),(x,y,hi),.117,n=9,
                  c=f.rng.uniform(.452,.731),end=.773)
            for z in (LOWER, DECK):
                bind(f,x,y,z-.515,.116 if z==LOWER else .094)
                bind(f,x,y,z+.089,.097 if z==LOWER else .091)
            # Wall ties continue through the inner upright.
            if y < 0:
                for z in (LOWER,DECK):
                    f.beam('Char',(x,-3.27,z-.503),(x,-2.582,z-.503),.14,.138,c=.906)
        for z in (LOWER,DECK):
            f.beam('Wood',(x,-3.186,z-.164),(x,.333,z-.164),.191,.19,
                   c=f.rng.uniform(.527,.832))
        if i%2==0:
            f.beam('Wood',(x,-2.66,LOWER-.217),(x,.114,DECK-.417),
                   .15,.134,c=.62)
        for y in (-2.703,.04):
            if i == 0:
                continue
            a = LEGS[i-1]
            shift = y+.124+.021*(i%2)
            toe = base(f,a,shift)+.193
            for j,(low,high) in enumerate(((toe,LOWER-.266),(LOWER+.017,DECK-.286))):
                start, end = (a,x) if (i+j)%2 else (x,a)
                f.beam('Wood',(start,shift,low),(end,shift,high),.115,.149,
                       c=f.rng.uniform(.548,.753))
                if y>0 and i in (1, 5):
                    f.beam('Cedar',(end,shift-.237,low),(start,shift-.237,high),
                           .107,.117,c=.589)
            # Leave the upper working face open. Lower guard spars flank the ladder.
            if y>0 and i!=2:
                f.rod('Wood',(a,.116,LOWER+.817),(x,.116,LOWER+.817),.048,n=7,c=.69)
    for z in (LOWER,DECK):
        for y in (-2.683,.027):
            f.beam('Wood',(8.03,y,z-.348),(20.714,y,z-.348),.207,.195,c=.667)
        boards(f,(8.032,*LEGS[1:-1],20.68),-2.90,3.12,12,z,.072)
    ladder(f,(11.95,1.633),(11.95,.173,LOWER))
    ladder(f,(23.25,-1.309),(20.666,-1.309,DECK))
    save(f)


def pail(f, mortar=True):
    f.lathe('Wood',0,0,0,[(0,.139),(.269,.181),(.297,.176),(.297,.155),
            (.053,.13),(.053,.012)],n=12,c=.727,smooth=False)
    for z,r in ((.065,.151),(.236,.177)):
        f.drum('Iron',0,0,z,r+.006,.024,n=12,c=.377)
    for j in range(9):
        a,b = j*pi/9,(j+1)*pi/9
        f.rod('Rope',(.177*cos(a),0,.218+.241*sin(a)),
              (.177*cos(b),0,.218+.241*sin(b)),.012,n=5)
    if mortar:
        f.drum('Mortar',0,0,.124,.153,.138,n=11,c=.96)
        f.rod('Wood',(.074,0,.22),(.184,-.059,.468),.019,n=7,c=.671)


def coil(f, radius=.187):
    prev = None
    for i in range(65):
        r = .039+(radius-.039)*i/64.
        p = (r*cos(pi*i/8),r*sin(pi*i/8),.017)
        if prev:
            f.rod('Rope',prev,p,.015,n=5,c=.92)
        prev = p


def trestle(f, block=True):
    for x in (-.43,.43):
        f.beam('Wood',(x,-.203,.01),(x,.151,.481),.078,.082,c=.683)
        f.beam('Wood',(x,.204,.012),(x,-.152,.481),.078,.082,c=.731)
        f.beam('Cedar',(x,-.208,.458),(x,.208,.458),.1,.118,c=.673)
    f.beam('Wood',(-.564,0,.201),(.564,0,.201),.096,.082,c=.571)
    for k in (-1,1):
        f.box('Wood',0,.103*k,.509,1.196,.203,.071,.01,
              c=.76,grain=1,offset=True)
    if block:
        # Position and upper face are the animator's strike target.
        f.box('Limestone',0,0,.58,.575,.399,.22,.026,c=.96,chip=.815,offset=True)
        for j in range(7):
            x = f.rng.choice((-1,1))*f.rng.uniform(.327,.504)
            f.drum('Limestone',x,f.rng.uniform(-.183,.174),.579,
                   f.rng.uniform(.019,.048),.016,n=5,c=.879,top=.013)
        f.rod('Iron',(-.467,-.14,.596),(-.41,.172,.596),.018,n=6,c=.416,end=.6)


def brick_load(f, count, depth, rows):
    for k in range(rows):
        for i in range(count):
            for j in range(depth):
                x = (i-.5*(count-1))*.383
                y = (j-.5*(depth-1))*.287
                if k == rows-1 and i == count-1 and j == depth-1 and rows>2:
                    continue
                f.box('ArchBrick',x,y,k*.063,.376,.281,.063,
                      c=(f.rng.randint(193,251),f.rng.randint(88,126),68),offset=True)


def bedding():
    f = piece('Masons')
    trestle(f.sub(14.13,-1.725,DECK))
    pail(f.sub(15.122,-1.877,DECK,-38))
    pail(f.sub(16.39,-2.121,DECK,24),False)
    pail(f.sub(10.104,-2.169,DECK,82))
    brick_load(f.sub(19.37,-2.148,DECK,4),3,2,4)
    brick_load(f.sub(13.952,-4.59,WALK_1,11),3,2,5)
    # Fresh tegulae project from the last bed along a toothed edge.
    # Leave the walk clear between the supply stack and the new courses.
    f.box('Limestone',16.35,-3.411,WALK_1,1.016,.733,.35,.021,c=.929,chip=.51)
    f.box('Limestone',17.526,-3.406,WALK_1,1.312,.726,.35,.024,c=.968,chip=.56)
    for i in range(5):
        for j in range(2):
            x = 17.637-.383*i
            z = WALK_1+.35
            for k in range(3-i//2):
                if k == 2 and j==1 and i==1:
                    continue
                f.box('Mortar',x,-3.414+(j-.5)*.317,z,.382,.316,.038,c=.954)
                f.box('ArchBrick',x,-3.414+(j-.5)*.317,z+.038,.373,.306,.059,
                      c=(f.rng.randint(211,254),106,63),offset=True)
                z += .097
    # Taper a little fresh mortar over the next, lower course.
    f.box('Mortar',15.203,-3.39,WALK_1,1.206,.607,.056,.018,c=.864,chip=.68)
    for i in range(3):
        f.box('ArchBrick',15.557-.385*i,-3.512,WALK_1+.055,.372,.293,.063,
              .009,c=(240,119,79),chip=.57)
    # Mason's line, two pins, drooping plumb string and lead.
    for x,z in ((15.724,WALK_1+.764),(18.881,WALK_1+.909)):
        f.rod('Wood',(x,-3.081,WALK_1-.021),(x,-3.081,z),.024,n=6,c=.748)
    f.rod('Rope',(15.724,-3.081,WALK_1+.673),(18.881,-3.081,WALK_1+.673),.006,n=5)
    f.rod('Rope',(15.724,-3.081,WALK_1+.673),(15.724,-2.902,WALK_1+.151),.006,n=5)
    f.lathe('Iron',15.724,-2.902,WALK_1+.038,[(0,.008),(.083,.034),(.115,.019)],
            n=8,c=.496)
    # Lower stage, partly loaded. Keep the ladder head clear.
    brick_load(f.sub(9.361,-1.186,LOWER,-3),3,3,4)
    pail(f.sub(13.88,-.605,LOWER,27))
    coil(f.sub(14.712,-.615,LOWER))
    for j in range(4):
        f.rod('Cedar',(16.224,-1.645+.225*j,LOWER+.086),
              (20.237,-1.686+.233*j,LOWER+.086),.089,n=7,c=.662,end=.863)
    save(f)


def sheave(f, y, axis):
    """Two adjacent fall lines. Axis horizontal in X."""
    z = axis
    f.rod('Iron',(-.546,y,z),(.546,y,z),.044,n=9,c=.459)
    for x in (-.11,.11):
        f.rod('Wood',(x-.066,y,z),(x+.066,y,z),.144,n=13,c=.78)
        for sign in (-1,1):
            f.rod('Cedar',(x+sign*.047,y,z),(x+sign*.066,y,z),.174,n=13,c=.77)


def hoist():
    f = piece('Hoist').sub(CREW[2][2])
    axis = AXLE
    near, far = -.425, 3.10
    span = .463
    for x in (-span,span):
        f.beam('Wood',(x,-.117,DECK-.33),(x,-.117,axis+.309),
               .201,.216,c=.677,end=.863)
        f.beam('Wood',(x,-2.704,DECK-.193),(x,-2.704,axis+.254),
               .193,.188,c=.689)
        # A raking strut from below deck, and bracing back to the rampart.
        f.beam('Wood',(x,-.101,DECK+.225),(x,2.696,axis-.085),
               .158,.192,c=.823)
        f.beam('Wood',(x,-2.713,DECK+.138),(x,-.117,axis-.066),
               .136,.146,c=.742)
        f.beam('Cedar',(x,-3.05,axis),(x,3.442,axis),.201,.193,c=.614)
        for y in (-.117,-2.704):
            bind(f,x,y,axis+.14,.131)
        f.beam('Cedar',(x,-2.69,LOWER+.085),(x,-.03,DECK-.261),.144,.141,c=.465)
        f.beam('Wood',(x,-3.22,DECK-.171),(x,.285,DECK-.171),.236,.204,c=.543)
        f.beam('Wood',(x,-.041,LOWER-.338),(x,-.041,DECK-.19),.172,.17,c=.591)
    f.beam('Wood',(-.679,-.117,axis-.203),(.679,-.117,axis-.203),.178,.204,c=.568)
    for y in (near,far):
        sheave(f,y,axis)
    line = Frame(Piece(HOIST['cable'],nanite=False,df=False))
    for x in (-.11,.11):
        # Hand targets of the animated puller are .42 forward, +/-.11 across.
        path = [(2.3*x,near-.056,DECK+.021),(x,near-.155,DECK+.017)]
        for side,y,steps in ((-1,near,range(7,-1,-1)),(1,far,range(8))):
            path.extend((x,y+side*.155*sin(i*pi/14),axis+.155*cos(i*pi/14)) for i in steps)
        cable(f,path,.016,.798,9)
        cable(line,[(x,0,0),(x,0,-1)],.016,.798,9)
        coil(f.sub(x*3.42,near-.056,DECK,180 if x>0 else 0),.13)
    # Rope-slung cradle seen from the loading stage. Each lashing runs
    # continuously from the yoke down beneath a transverse bearer.
    cradle = Frame(Piece(HOIST['sling'],nanite=False,df=False))
    cradle.beam('Wood',(-.325,0,EYE),(.325,0,EYE),.097,.117,c=.718)
    for x in (-.249,.249):
        cradle.beam('Wood',(x,-.494,.048),(x,.494,.048),.109,.096,c=.784)
        for side in (-1,1):
            cradle.rod('Rope',(x,0,1.692),(x,side*.45,.0),.022,n=6,c=.793)
        cradle.rod('Rope',(x,-.451,0),(x,.451,0),.023,n=6,c=.783)
    for i in range(4):
        cradle.box('Wood',0,(i-1.5)*.205,.096,.932,.201,.079,
                   c=.712+.053*i,offset=True,grain=1)
    brick_load(cradle.sub(0,0,.175),2,2,3)
    for side in (-1,1):
        cradle.beam('Cedar',(-.426,side*.347,.224),(.426,side*.347,.224),.078,.101,c=.726)
    save(f)
    place(cradle.mesh.save(False),HOIST['base'],static=False,style=HOIST['sling'])
    place(line.mesh.save(False),HOIST['top'],scale=(1.,1.,HOIST['length']),
          static=False,style=HOIST['cable'])


def landing():
    f = piece('Loading')
    spans = (7.937,9.416,10.872,12.291,13.746)
    for x in spans:
        for y in (2.047,3.832,5.82):
            z = base(f,x,y)
            f.box('Bedrock',x,y,z-.26,.412,.438,LOADING-z+.063,.038,c=.831,chip=.412)
        f.beam('Wood',(x,1.818,LOADING-.132),(x,6.07,LOADING-.132),.171,.148,c=.613)
    boards(f,(7.83,*spans[1:-1],13.859),1.763,4.38,17,LOADING,.064)
    for i in range(2):
        y = 6.315+.347*i
        z = LOADING-.165*(i+1)
        f.box('Limestone',11.73,y,z-.664,2.153,.349,.664,.024,c=.823,offset=True)
    brick_load(f.sub(12.937,2.524,LOADING,7),3,3,6)
    brick_load(f.sub(12.83,3.677,LOADING,1),2,3,3)
    pail(f.sub(13.10,4.346,LOADING,-14))
    coil(f.sub(10.634,2.541,LOADING),.211)
    # A second pallet prepared for the next lift.
    pallet = f.sub(9.26,5.27,LOADING,-11)
    for x in (-.43,.43):
        pallet.beam('Wood',(x,-.523,.053),(x,.523,.053),.119,.106,c=.592)
    for i in range(5):
        pallet.box('Wood',0,(i-2)*.188,.106,1.43,.184,.063,c=.66,grain=1,offset=True)
    brick_load(pallet.sub(z=.169),3,3,3)
    save(f)


def awning(f):
    """A tied, striped linen sunshade. Sewn bands follow the sag of the ropes."""
    w, d = 5.42, 3.64
    def point(a,b):
        x, y = (a-.5)*w, (b-.5)*d
        sag = (.26-.08*b)*sin(pi*a)+.145*sin(pi*b)
        fold = sin(pi*a)*(.032*sin(11*pi*a+.22*b)+.023*sin(6*pi*b+4*a))
        return (x, y, 3.48-.84*b-sag+fold)
    for i in (0,1):
        for j in (0,1):
            x,y,z = point(i,j)
            foot = base(f,x,y)
            f.rod('Wood',(x,y,foot-.216),(x,y,z+.151),.083,n=9,c=.657,end=.821)
            bind(f,x,y,z+.019,.066)
            u,v = x*1.39,y*1.54
            heel = base(f,u,v)
            f.rod('Wood',(u,v,heel-.117),(u*1.021,v*1.028,heel+.312),
                  .051,n=7,c=.673)
            f.rod('Rope',(x,y,z+.057),(u*1.014,v*1.019,heel+.182),.014,n=5)
    for side in (0,1):
        f.rod('Wood',point(side,0),point(side,1),.05,n=7,c=.695)
    for i in range(28):
        a, b = i/28, (i+1)/28
        for j in range(10):
            p = [point(a,j/10),point(b,j/10),point(b,(j+1)/10),point(a,(j+1)/10)]
            shade = (27,77,128) if i%7 else (191,160,110)
            if i in (0,27):
                shade = (112,53,26)
            f.face('Linen',p,shade)
        p,q = point(a,1),point(b,1)
        def drop(v,t):
            return (v[0],v[1]+.04*sin(21*t),v[2]-.168-.049*cos(24*t))
        f.face('Linen',[q,p,drop(p,a),drop(q,b)],(191,144,87))
        f.rod('Rope',p,q,.017,n=5)
        f.rod('Rope',point(a,0),point(b,0),.017,n=5)


def lime_bed(f):
    """Slaked mortar, a mixing paddle and short stave sides."""
    f.box('Wood',0,0,0,1.716,.951,.107,c=.52,grain=1)
    for sign in (-1,1):
        for i in range(2):
            f.box('Cedar',0,.465*sign,.093+i*.172,1.73,.087,.17,c=.563,grain=1)
            f.box('Wood',.79*sign,0,.108+i*.163,.082,.868,.16,c=.796,grain=2)
        for x in (-.671,.671):
            f.box('Wood',x,.511*sign,.083,.084,.081,.442,c=.654)
    f.box('Lime',0,0,.104,1.508,.864,.196,.044,c=.921,chip=.57)
    f.beam('Wood',(-.42,-.125,.241),(.89,.261,1.207),.057,.046,c=.706)
    f.beam('Limestone',(-.509,-.155,.257),(-.235,-.065,.39),.207,.049,c=.831)


def stores():
    f = piece('Stores').sub(22.083,5.62,12.382,8.)
    # Stone leveling bed under the partly covered benches. The posts and
    # stakes go individually to the native slope, clear of the stonework.
    f.box('Blocks',0,0,-1.126,5.263,3.473,1.053,c=.689)
    f.box('Dust',0,0,-.08,5.24,3.481,.08,.025,c=.86,chip=.418)
    for i in range(2):
        f.box('Limestone',-.198,1.904+.324*i,-1.,2.126,.326,.831-.171*i,
              .018,c=.74,offset=True)
    awning(f)
    lime_bed(f.sub(-1.38,.371))
    pail(f.sub(-.273,.783,0,71))
    pail(f.sub(-1.851,-.66,0,13),False)
    trestle(f.sub(1.337,.391,0,-12))
    brick_load(f.sub(.68,-.927,0,2),3,3,6)
    brick_load(f.sub(1.84,-.982,0,-7),2,3,5)
    f.rod('Wood',(-2.71,-1.82,2.52),(2.71,-1.82,2.52),.084,n=7,c=.613)
    for i in range(5):
        x = -1.46+i*.258
        f.rod('Wood',(x,-1.806,base(f,x,-1.806)-.073),(x+.591,-1.827,2.561),.071,
              n=7,c=f.rng.uniform(.531,.883),end=.761)
    # Three descending cut stone stacks beside the awning.
    for i in range(3):
        x,y = 4.81, i*.92-.996
        z = base(f,x,y)
        f.box('Bedrock',x,y,z-.35,1.308,.867,.56,.039,c=.92,chip=.481)
        for j in range(3-i):
            f.box('Limestone',x,y,z+.21+j*.384,1.207,.719,.384,.034,
                  c=f.rng.uniform(.741,.911),chip=.568,offset=True)
    save(f)


def working_track():
    """A tread worn between the postern and the loading stage. Keep the edge
    buried and sample the actual triangle surface at each strip vertex.
    """
    f = piece('Track')
    controls = [(-22.32,-2.63),(-22.51,2.45),(-21.34,6.4),(-17.38,9.691),
                (-9.53,11.27),(-1.41,10.33),(7.41,9.83),(12.98,8.609),
                (15.83,7.24),(16.947,5.302),(17.08,2.22),(16.91,.497)]
    pts = []
    for p,q in zip(controls,controls[1:]):
        n = max(1,round(dist(p,q)/.96))
        for i in range(n):
            pts.append(tuple(a+(b-a)*(i/n) for a,b in zip(p,q)))
    pts.append(controls[-1])
    rows = []
    for i,(x,y) in enumerate(pts):
        a,b = pts[max(0,i-1)]
        c,d = pts[min(i+1,len(pts)-1)]
        h = hypot(d-b,c-a)
        u,v = (b-d)/h,(c-a)/h
        side = 1.024+.12*sin(i*.43)
        row = []
        for t,rise in ((-1.412,-.056),(-.858,.019),(-.61,.029),(0.,.043),
                       (.62,.028),(.892,.023),(1.403,-.055)):
            m = (t+f.rng.uniform(-.075,.075))*side
            px,py = x+u*m,y+v*m
            elev = base(f,px,py)+(rise if 0<i<len(pts)-1 else -.04)
            row.append((px,py,elev))
        rows.append(row)
    for left,right in zip(rows,rows[1:]):
        for j in range(len(left)-1):
            c = (.581,.763,.785,.746,.731,.611)[j]
            f.face('Dust',[left[j],right[j],right[j+1],left[j+1]],c)
    # Chips stuck in the verge. None reused as a floating pebble on a slab.
    for x,y,r in ((-24.58,1.512,1.41),(-18.292,2.53,1.76),(-8.11,4.566,1.16),
                  (15.1,2.062,1.13),(18.981,.871,1.211),(25.611,1.43,1.68),
                  (20.401,9.134,1.12),(26.213,10.007,1.61),(9.08,7.97,.843)):
        for j in range(21):
            a = f.rng.random()*pi*2
            d = r*f.rng.random()
            u,v = x+d*cos(a),y+d*sin(a)
            z = base(f,u,v)
            rad = f.rng.uniform(.049,.194)*(1.-.52*d/r)
            f.drum('Limestone' if j%4 else 'ArchBrick',u,v,z-.079,rad,
                   .079+rad*.784,n=5,c=f.rng.uniform(.59,.871),top=rad*.47,
                   smooth=False,a=f.rng.uniform(0,360))
    save(f)


def yard():
    scaffold()
    bedding()
    hoist()
    landing()
    stores()
    working_track()

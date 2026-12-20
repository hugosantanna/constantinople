"""An interrupted paving course in the lane beside the masons' court.

The Milion, the Mese and the Augustaion are historical orientation points.
The lane, repair, workers, tools, flag sizes and layers here are invented.
See Docs/PavingCrew.md for placement, sources and field checks.

Call build() in the city bake after Shore. Running this file on its own
checks the meshes and the existing visit paths in memory, without exporting.
"""
from math import atan2, cos, degrees, hypot, pi, radians, sin, tau

from mason import Frame, Piece, inspection, matfactors, shade, stop


# Relative to the Hagia Sophia datum in metres. courts.relief_road gives the
# BasilicaApron strip a visible surface 1 mm below its smooth collision top.
ORIGIN = (-114., 99., -.427)
WORKERS = (
    ('SandTamper', 'tamp', -112.76, 99.35, -.426, 180.),
    ('FlagSetter', 'fit', -115.22, 98.18, -.426, 0.),
    ('LineChecker', 'check', -112.77, 96.62, -.426, 135.),
)
CONTACTS = {'tamp': (-113.36, 99.35, -.408), 'fit': (-114.62, 98.18, -.363)}

_BED = CONTACTS['tamp'][2]-ORIGIN[2]
_FLAG = CONTACTS['fit'][2]-ORIGIN[2]
_INK = (56, 42, 35, 255)
_CORD = (232, 186, 108, 255)
_WINE = (135, 39, 47, 255)
_BLUE = (57, 87, 103, 255)


def _slab(p, q, x, y, z, w, length, mat='Limestone', worn=False,
          tilt=0., yaw=0., thick=.091, tone=.92, outline=None):
    """Dressed or battered perimeter, with a planar top for the mallet."""
    a = p.sub(x,y,z,yaw)
    r = a.rng
    c,s = cos(radians(tilt)),sin(radians(tilt))
    u,v = w*.5,length*.5
    def pt(i,j,h=0.):
        return (i,j*c-h*s,j*s+h*c)

    if outline is None:
        outline = []
        for i,j in ((-1,-1),(1,-1),(1,1),(-1,1)):
            chip = r.uniform(.021,.118) if worn else r.uniform(.012,.025)
            pair = [(i*(u-chip),j*v),(i*u,j*(v-chip*.72))]
            outline.extend(pair if i*j<0 else pair[::-1])
            if worn:
                # Local losses along the arris of the old flags.
                t = r.uniform(-.38,.35)
                for off,k in ((-.22,1.),(0.,.902),(.18,.992)):
                    outline.append((-i*(t+off)*u,j*v*k) if i==j else
                                   (i*u*k,-j*(t+off)*v))
    # A separate bevel catches a clean highlight on the new course.
    m = len(outline)
    rim,shoulder,sole = [],[],[]
    for i,j in outline:
        cut = r.uniform(.011,.037) if worn else r.uniform(.006,.009)
        rim.append(pt(i*(1-cut/u),j*(1-cut/v)))
        shoulder.append(pt(i,j,-cut*r.uniform(.76,1.036)))
        sole.append(pt(i*.99,j*.99,-thick))
    size = matfactors(mat)
    ox,oy = r.random(),r.random()
    def uv(pos):
        return (pos[0]/size[0]+ox,(pos[1]*c+pos[2]*s)/size[1]+oy)
    center = pt(0.,0.)
    for k in range(m):
        l = (k+1)%m
        points = [center,rim[k],rim[l]]
        a.face(mat,points,[shade(tone),shade(.95*tone),shade(.95*tone)],
               uv=[uv(pos) for pos in points])
        a.face(mat,[rim[k],shoulder[k],shoulder[l],rim[l]],tone*r.uniform(.71,.959))
        a.face(mat,[shoulder[k],sole[k],sole[l],shoulder[l]],
               [shade(tone*g) for g in (.67,.34,.34,.67)])
        if tilt:
            a.face(mat,[pt(0.,0.,-thick),sole[l],sole[k]],tone*.48)
    if q is None:
        return
    if tilt:
        # Keep the lip and its slope tangible. Vertical faces enclose the
        # rubble and chocks below, so a foot cannot get stuck underneath.
        q.sub(x,y,0.,yaw+90.).profile('Collision',[
            (-v*c,-.032),(v*c,-.032),(v*c,z+v*s-.005),(-v*c,z-v*s-.005)],
            0.,w-.022)
    else:
        q.slab('Collision',x,y,z-.002,w-.013,length-.013,z+.083)


def _chip(p,x,y,z,r,h,mat='Bedrock',tone=.795):
    """A small, uneven spall, with its bottom sunk into the layer below."""
    rng = p.rng
    n = rng.randint(4,6)
    a = rng.random()*tau
    ring = []
    for i in range(n):
        b = a+tau*i/n
        t = rng.uniform(.71,1.16)
        ring.append((x+r*t*cos(b), y+.76*r*t*sin(b), z-h*.243))
    cap = [(x+.731*(u-x),y+.764*(v-y),z+h*rng.uniform(.51,.96)) for u,v,_ in ring]
    for i in range(n):
        j = (i+1)%n
        p.face(mat,[ring[i],ring[j],cap[j],cap[i]],tone*rng.uniform(.53,.74))
        p.face(mat,[cap[i],cap[j],(x,y,z+h)],tone*rng.uniform(.83,1.12))


def _bed(p,q):
    # No excavation in the underlying street. Dark joints, a cooler exposed
    # base and pale raised shoulders give the shallow sand bed its depth.
    p.slab('Gravel',0.,.275,.007,1.817,5.511,.074,c=.396)
    p.slab('Gravel',0.,1.68,.013,1.71,1.591,.037,c=.681)
    for a,b in ((-.899,-.755),(-.755,.755),(.755,.899)):
        for u,v in ((-.411,-.31),(-.31,.79),(.79,.923)):
            def grit(i,j):
                edge = abs(i)>.88 or j<-.4 or j>.91
                return (i,j,_BED-(.002 if edge else 0.)),shade(.483 if edge else .843,.065)
            pts,cols = zip(*(grit(i,j) for i,j in ((a,u),(b,u),(b,v),(a,v))))
            p.face('Dust',pts,cols)
    edge = ((-.899,-.411),(.899,-.411),(.899,.923),(-.899,.923))
    for (x,y),(u,v) in zip(edge,edge[1:]+edge[:1]):
        p.face('Dust',[(x,y,.005),(u,v,.005),(u,v,_BED-.002),(x,y,_BED-.002)],.491)
    q.slab('Collision',0.,.245,_BED,1.774,1.32,.074)
    # The east bay is tamped flat. A comb of short ridges remains in the west.
    r = p.rng
    for j in range(17):
        x = -.713+j*.037
        h = r.uniform(.005,.015)
        y = -.236+r.uniform(-.075,.071)
        y2 = r.uniform(.45,.637)
        for side in (-1,1):
            points = [(x+.012*side,y,_BED-.001),(x,y+.08,_BED+h),
                      (x+.019,y2,_BED+.005),(x+.019+.011*side,y2+.026,_BED-.001)]
            p.face('Dust',points if side<0 else points[::-1],.737 if side<0 else .96)
    # Loose flints thin out as they approach the levelled sand.
    for i in range(68):
        x = r.uniform(-.821,.821)
        y = r.uniform(.922,1.601)
        if x>.255 and .985<y<1.528:
            continue
        _chip(p,x,y,.013,r.uniform(.017,.076),r.uniform(.008,.055),
              r.choice(('Bedrock','Limestone','OldBrick','SlabGrey')),r.uniform(.572,.91))
    for side in (-1,1):
        for i in range(31):
            y = r.uniform(-2.323,2.932)
            if (side<0 and abs(y+.82)<.49) or (side>0 and abs(y-.35)<.498):
                continue
            x = side*r.uniform(.952,1.166)
            _chip(p,x,y,.0,r.uniform(.017,.055),r.uniform(.009,.027),
                  'Bedrock' if i%4 else 'Limestone',r.uniform(.56,.96))


def _spoil(p,x,y,z,u,v,h,mat):
    # Crown a disorderly handful of gravel. Each ring shares vertices with
    # its neighbour and recedes beneath the actual surface at the perimeter.
    n = 19
    r = p.rng
    rings = []
    for radius,lift in ((1.,-.006),(.69,h*.242),(.35,h*.827)):
        ring = []
        for i in range(n):
            a = tau*i/n
            t = radius*r.uniform(.823,1.147)
            ring.append((x+u*t*cos(a),y+v*t*sin(a),z+lift*r.uniform(.746,1.23)))
        rings.append(ring)
    for i in range(n):
        j = (i+1)%n
        for k,(outer,inner) in enumerate(zip(rings,rings[1:])):
            col = (.61,.79,.931)[k:k+2]
            p.face(mat,[outer[i],outer[j],inner[j],inner[i]],
                   [shade(a,.049) for a in (col[0],col[0],col[1],col[1])])
        p.face(mat,[rings[-1][i],rings[-1][j],(x,y,z+h)],r.uniform(.83,.97))
    for j in range(13):
        a = r.random()*tau
        t = r.uniform(.69,1.12)
        _chip(p,x+u*t*cos(a),y+v*t*sin(a),z-.001,r.uniform(.016,.057),
              r.uniform(.016,.049),r.choice(('OldBrick','SlabGrey','Limestone')),r.uniform(.49,.97))


def _disturbance(p,q):
    _spoil(p,-1.112,.57,.0,.382,.518,.153,'Dust')
    q.drum('Collision',-1.112,.57,-.024,.25,.134,n=8)
    _spoil(p,.889,1.569,.0,.374,.413,.117,'Gravel')
    _spoil(p,-.934,1.799,.0,.353,.57,.126,'Gravel')
    _spoil(p,-.72,1.184,.013,.334,.227,.087,'Dust')
    _spoil(p,-.947,-2.351,.0,.247,.294,.061,'Dust')
    _spoil(p,.337,3.069,.0,.549,.22,.054,'Gravel')
    # A few lengths of reused brick and flakes interrupt the ballast edge.
    for x,y,angle in ((-.142,1.46,31.),(-.483,1.389,58.),(.157,1.185,113.),
                      (-.795,2.225,40.),(.957,1.915,-21.),(-.911,2.435,63.)):
        f = p.sub(x,y,0.,angle)
        f.floorpoly('OldBrick',[(-.106,-.076),(.063,-.095),(.111,-.039),
                                (.077,.073),(-.044,.078),(-.115,.0)],
                    p.rng.uniform(.038,.067),.08,c=p.rng.uniform(.663,.849))


def _tilted(p,q):
    _slab(p,q,-.454,1.956,.24,.833,.871,'SlabGrey',True,19.,-.24,.088,.78)
    _slab(p,q,.448,1.919,.177,.817,.764,'Bedrock',True,12.,.39,.084,.881)
    for x,y,h,a in ((-.693,2.06,.19,19.),(-.288,2.06,.19,19.),(.556,2.106,.132,12.)):
        # Timber chocks seen below the lifted edge, wider at the heel.
        f = p.sub(x,y,0.,90.)
        f.profile('Cedar',[(-.312,-.015),(.287,-.015),(.287,h+.287*sin(radians(a))),
                           (-.312,h-.312*sin(radians(a)))],0.,.125,c=.814)
    # An iron pry resting on a block, its tapered nose disappearing under
    # the lifted flag. The handle lies along the open end of the repair.
    p.box('Bedrock',-.487,2.548,-.005,.173,.192,.288,.014,c=.829,chip=.93)
    p.rod('Iron',(-.45,2.08,.169),(-.542,3.241,.565),.022,n=8,c=.889)
    p.rod('Iron',(-.45,2.08,.169),(-.445,1.963,.115),.023,n=7,end=.48)
    p.rod('Wood',(-.527,3.051,.478),(-.549,3.31,.596),.031,n=9,c=.9)
    q.box('Collision',-.487,2.548,.0,.167,.186,.28)
    q.beam('Collision',(-.45,2.08,.169),(-.548,3.299,.593),.043,.052)


def _course(p,q):
    # Four new flags, the nearest still to bed opposite the setter.
    for i,(x,y,w,d,z) in enumerate((
        (-.454,-1.998,.869,.894,.049),(.448,-1.998,.872,.894,.045),
        (-.454,-.976,.869,1.111,_FLAG),(.448,-.976,.872,1.111,.057))):
        _slab(p,q,x,y,z,w,d,'Limestone' if i in (0,2,3) else 'MarbleCut',
              tone=(.909,.841,.99,.952)[i])
    # Three final remnants of the far older surface. The two broken shards
    # meet along a jagged open crack.
    _slab(p,q,.453,2.671,.036,.877,.678,'SlabGrey',True,tone=.756)
    seam = [(-.417,-.227),(-.202,-.185),(-.124,-.081),(.079,-.114),
            (.191,.048),(.268,.041),(.429,.207)]
    for j in (0,1):
        a = p.sub(-.452,2.736,.0)
        points = ([(-.394,-.275),(.399,-.275),(.429,-.21)]+seam[::-1] if j==0 else
                  [(x,y+.02) for x,y in seam]+[(.394,.275),(-.362,.275),(-.417,.209)])
        a.floorpoly('Bedrock' if j else 'SlabGrey',points,.039-.007*j,.054,c=.7+.08*j)
    q.slab('Collision',-.452,2.736,.033,.856,.554,.076)


def _barrow(p,q):
    # A two-person hand litter. The through-handles are also its bearers.
    a = p.sub(0.,-3.405,0.,-4.2)
    b = q.sub(0.,-3.405,0.,-4.2)
    for s in (-1,1):
        for r in (-1,1):
            a.beam('Wood',(s*.536,r*.312,-.032),(s*.466,r*.251,.278),
                   .093,.084,c=.782)
        a.box('Cedar',s*.501,0.,.138,.089,.744,.088,c=.86,grain=2)
        a.box('Wood',0.,s*.272,.213,2.137,.081,.092,.012,c=.837,grain=1)
        for t in (-1,1):
            a.rod('Wood',(t*.996,s*.272,.257),(t*1.276,s*.272,.257),
                  .036,n=9,c=.884,end=.782)
            for i in range(4):
                a.rod('Rope',(t*(.687+.019*i),s*.272,.257),
                      (t*(.702+.019*i),s*.272,.257),.064,n=8,c=.854)
        b.box('Collision',0.,s*.272,.197,2.528,.076,.094)
    for i in range(7):
        a.box('Cedar',(i-3)*.184,0.,.299,.179,.816,.058,.006,
              c=a.rng.uniform(.731,.95),grain=2)
    b.box('Collision',0.,0.,-.043,1.265,.777,.391)
    # Fresh stock on thin laths, and a folded cover hanging over one end.
    for j in range(2):
        for s in (-1,1):
            a.box('Wood',s*.255,.0,.352+j*.117,.052,.628,.027,c=.668,grain=2)
        _slab(a,None,.027*j,-.03,.471+j*.117,.841,.514,
              yaw=-2.6+4.1*j,thick=.096,tone=.968-j*.058)
    b.box('Collision',.013,-.025,.342,.837,.515,.243)

    # A two-limbed square, diagonally across the waiting stock. The
    # angled brace meets both limbs below their brass pins.
    f = a.sub(.253,-.216,.586,11.)
    f.box('Wood',0.,.158,0.,.051,.381,.027,.003,c=.829,grain=2)
    f.box('Wood',-.158,-.003,.001,.274,.055,.024,.003,c=.84,grain=1)
    f.beam('Cedar',(-.186,0.,.016),(-.001,.196,.016),.032,.017,c=.907)
    for x,y in ((0.,.196),(-.186,.0),(.0,.0)):
        f.drum('Bronze',x,y,.019,.011,.012,n=8,c=.939)
    for i in range(12):
        def cloth(j):
            t = j/12.
            x = -.612+.374*t
            s = sin(t*5*pi)
            z = .602+.009*s
            return [(x,-.229,z),(x,.202,z-.001),(x,.251,.557+.009*s),
                    (x,.412,.383+.016*s),(x,.428+.02*s,.227+.017*s),
                    (x,.429+.025*s,.205+.017*s),(x,.433+.023*s,.17+.02*s)]
        u,v = cloth(i),cloth(i+1)
        for j in range(len(u)-1):
            tint = _CORD if i in (1,10) or j==4 else _BLUE
            a.face('Linen',[u[j],v[j],v[j+1],u[j+1]],tint)


def _bucket(p,q,x,y,z,scale=1.):
    a = p.sub(x,y,z,k=scale)
    # Tapered split staves over a sunk bottom, two hammered binding hoops.
    n = 15
    for i in range(n):
        t = tau*i/n
        s = tau*(i+.988)/n
        h = a.rng.uniform(.33,.346)
        def point(angle,r,height):
            return (r*cos(angle),r*sin(angle),height)
        for k,l,shade0 in (((.157,-.012),(.187,h),a.rng.uniform(.62,.893)),
                          ((.187,h),(.167,h),.935),((.167,h),(.139,.02),.55)):
            a.face('Wood',[point(t,*k),point(s,*k),point(s,*l),point(t,*l)],shade0,
                   uv=[(0.,0.),(.073,0.),(.073,.19),(0.,.19)])
    for u,v in ((.019,.164),(.246,.185)):
        a.lathe('Iron',0.,0.,u,[(0.,v-.009),(.004,v),(.033,v+.004),(.037,v-.003)],
                n,c=.909,caps=False)
    a.lathe('Dust',0.,0.,0.,[(.197,.17),(.23,.097),(.247,.036),(.244,0.)],n,
            c=(233,202,151,255),caps=False,warp=.054)
    for j in range(10):
        def loop(i):
            t = pi*i/10
            return (.193*cos(t),.103*sin(t),.277+.201*sin(t))
        a.rod('Iron',loop(j),loop(j+1),.009,n=5,c=.911)
    for s in (-1,1):
        a.rod('Iron',(s*.163,0.,.276),(s*.206,0.,.276),.021,n=8,c=.917)
    q.sub(x,y,z,k=scale).drum('Collision',0.,0.,-.03,.178,.363,n=9)


def _line(p,q):
    # A twisted hemp setting-out line. One rag tied to the taller peg
    # helps the crew find it without using modern barricades or markings.
    for i,y in enumerate((-2.53,1.096)):
        h = .523 if i==0 else .324
        p.box('Wood',0.,y,-.081,.065,.064,h+.081,.006,c=.874,grain=3)
        for j in range(4):
            p.drum('Rope',0.,y,.142+.014*j,.048,.012,n=8,c=.906)
        q.box('Collision',0.,y,-.027,.059,.057,h+.027)
    def line(i,j):
        u = i/12.
        angle = tau*j/6
        return (.012*sin(pi*u)+.006*cos(angle),-2.53+3.626*u,
                .163-.027*sin(pi*u)+.006*sin(angle))
    for i in range(12):
        for j in range(6):
            p.face('Linen',[line(i,j),line(i+1,j),line(i+1,j+1),line(i,j+1)],_CORD)
    p.box('Linen',0.,-2.53,.36,.079,.079,.082,c=_WINE)
    for j in range(8):
        def tie(i,t):
            u = i/8.
            return (u*.272,-2.522+.054*sin(u*6.73)+.011*t,
                    .434-.081*t-.159*u*u+.012*sin(t+u*6.4))
        p.face('Linen',[tie(j,0.),tie(j+1,0.),tie(j+1,1.),tie(j,1.)],
               _WINE if j!=6 else _CORD)
    # A straightedge with worn bronze shoes, laid across the finished flags.
    a = p.sub(-.229,-1.927,.047,-11.)
    a.box('Wood',0.,0.,-.003,1.312,.064,.076,.008,c=.951,grain=1)
    for s in (-1,1):
        a.box('Bronze',s*.636,0.,-.004,.049,.069,.079,c=.838)
        for j in (0,1):
            a.box('Linen',s*(.49+.022*j),.0,.071,.009,.058,.004,c=_INK)


def _margin(p,q):
    _bucket(p,q,.542,1.218,.014)
    _bucket(p,q,-1.134,-1.738,0.,.931)
    r = p.rng
    # Discarded arrises and fractured slabs sit beside the disturbed end.
    for j in range(8):
        a = tau*j/8
        _chip(p,1.179+.197*cos(a),2.382+.401*sin(a),.0,r.uniform(.077,.135),
              r.uniform(.049,.112),'SlabGrey',.77)
    for i in range(3):
        a = p.sub(1.215+.023*i,2.378-.017*i,.067*i,17.2-i*9.8)
        a.floorpoly('Bedrock' if i!=1 else 'Limestone',
                    [(-.261,-.193),(-.13,-.316),(.154,-.209),(.197,.158),
                     (.08,.29),(-.177,.162)],.119,.106,c=.718+.064*i)
    q.box('Collision',1.215,2.38,-.023,.432,.501,.259)
    # The mason has set a spare mallet and two chisels on the old flags.
    a = p.sub(.354,2.667,.036,-18.)
    a.rod('Wood',(-.262,0.,.061),(.214,0.,.061),.021,n=10,c=.802,end=1.234)
    a.box('Cedar',.183,0.,-.002,.149,.276,.128,.013,c=.956,grain=2)
    a.box('Iron',.173,0.,-.003,.036,.281,.131,c=.749)
    for j in range(2):
        a.rod('Iron',(-.251,.121+.06*j,.016),(.037,.081+.066*j,.016),
              .017,n=8,c=.859,end=.43)
        a.rod('Iron',(-.264,.121+.06*j,.016),(-.243,.121+.06*j,.016),
              .019,n=7,c=.756)


# The work lamp reuses the commercial metal dish, with a separate night wick.
_LAMP = (-.823,-2.552,1.878)


def _mast(p,q):
    """A short timber gallows lashed to the barrow bearer behind the cord."""
    x,y,h = _LAMP
    p.box('Wood',x,-3.072,-.06,.085,.085,2.568,.006,c=.825,grain=3)
    p.box('Cedar',x,-2.791,2.355,.083,.779,.089,.006,c=.902,grain=2)
    p.beam('Wood',(x,-3.073,1.987),(x,-2.704,2.405),.048,.062,c=.822)
    for z in (.285,.306,.327,2.299,2.319,2.339):
        p.drum('Rope',x,-3.072,z,.068,.017,n=9)
    p.rod('Iron',(x,y,h+.413),(x,y,2.456),.009,n=7)
    p.drum('Iron',x,y,2.441,.025,.017,n=8)
    q.box('Collision',x,-3.072,-.067,.094,.094,2.573)


def _patch(p,q):
    _bed(p,q)
    _course(p,q)
    _tilted(p,q)
    _line(p,q)
    _barrow(p,q)
    _margin(p,q)
    _disturbance(p,q)
    _mast(p,q)


def _views():
    def view(tag,x,y,z,target,wait,warp=False,lens=78.,night=False):
        u,v,w = target
        pitch = degrees(atan2(w-z-1.699,hypot(u-x,v-y)))
        yaw = degrees(atan2(v-y,u-x))
        return stop(tag,x,y,z,pitch,yaw,wait,warp,night)+[lens]
    scene = (-114.,99.15,.082)
    return [
        view('Approach',-115.135,110.29,-.458,scene,1.67,True),
        view('Lift',-114.20,103.88,-.426,(-114.095,100.352,-.314),2.28),
        view('_Pass',-111.055,103.09,-.426,scene,.11),
        view('Sand',-112.248,101.292,-.426,CONTACTS['tamp'],3.615,lens=63.),
        view('Survey',-110.160,98.568,-.426,scene,2.23,lens=92.),
        view('_Turn',-110.592,94.327,-.426,scene,.11),
        view('Barrow',-113.292,93.201,-.426,(-114.,96.186,-.133),1.78),
        view('_Returns',-116.672,94.023,-.458,scene,.12),
        view('Joint',-115.931,96.144,-.458,CONTACTS['fit'],3.5,lens=66.),
        view('Course',-117.207,100.679,-.458,scene,1.964,lens=93.),
        view('AfterWork',-111.089,102.128,-.426,(-114.,99.586,-.207),3.4,True,82.,True),
    ]


def build():
    art = Frame(Piece('PavingCourse',df=False))
    body = Frame(Piece('PavingCourseBody','Proxy'))
    _patch(art,body)
    art.mesh.save(at=ORIGIN,limit=124.)
    body.mesh.save(at=ORIGIN)
    from stonework import lamp
    a = Frame(None,*ORIGIN)
    a.instance('LampDish',*_LAMP,limit=74.)
    a.instance('EveningWick',*_LAMP,limit=68.,style='Wick')
    x,y,z = _LAMP
    lamp(a.pt(x,y,z+.248),'Vesper',79.,503,2395)
    inspection('PavingCrew',_views())


def _verify():
    """Trace a fresh patch over the current cooked city without saving it."""
    import json
    import numpy as np
    import shapely as shp
    from stonework import DATA, OUT, TESTS, surfaces
    from sight import Probe, TriangleMesh

    world = json.loads((DATA/'world.json').read_text('utf8'))
    surfaces.update(world['materials'])
    work = Frame(Piece('PavingCourse',df=False))
    solid = Frame(Piece('PavingCourseBody','Proxy'))
    _patch(work,solid)
    bounds = ((-120.,90.,-.85),(-108.,113.,2.58))
    def traced(frame,visual):
        probe = Probe(visual,bounds,lambda n,m: not n.startswith('PavingCourse'),world)
        frame.mesh.flush()
        (verts,faces), = frame.mesh.batches
        assert not set(frame.mesh.surfaces)-set(surfaces)
        assert all(np.isfinite(verts[k]).all() for k in ('pos','normal','uv'))
        xyz = np.ascontiguousarray(verts['pos']+ORIGIN,'f4')
        indices = np.ascontiguousarray(faces[:,:3],'i4')
        probe.keep.append(TriangleMesh(probe.engine,xyz,indices))
        probe.names = np.r_[probe.names[:-1],np.array([frame.mesh.name,'Sky'])]
        print(frame.mesh.name,len(faces),'triangles')
        return probe,xyz
    art,verts = traced(work,True)
    body,_ = traced(solid,False)
    def levels(probe,xy):
        at = np.asarray(xy)
        top = np.full(at.shape[:-1]+(1,),1.58)
        return 1.58-probe.cast(np.concatenate((at,top),axis=-1),[0.,0.,-1.])[0]
    for label,kind,x,y,z,yaw in WORKERS:
        assert abs(levels(body,[x,y])-z)<.001, label
        if kind in CONTACTS:
            u,v,h = CONTACTS[kind]
            a = radians(yaw)
            assert hypot(x+.60*cos(a)-u,y+.60*sin(a)-v)<.0001, label
            sample = np.mgrid[-.12:.121:.02,-.11:.111:.02].transpose(1,2,0)
            assert np.max(abs(levels(art,sample+[u,v])-h))<.0005, label
    # Check the centre and a player's radius as the route crosses the kerb.
    t = np.arange(0.,tau,.25)
    offset = .286*np.stack((np.cos(t),np.sin(t)),axis=1)
    gap = 0.
    stops = _views()
    for i,row in enumerate(stops):
        tag,x,y,z = row[:4]
        xy = np.array([x,y])
        previous = xy if row[7] else stops[i-1][1:3]
        path = np.linspace(previous,xy,1+int(np.ceil(np.linalg.norm(xy-previous)/.049)))
        heights = levels(body,path)
        assert abs(heights[-1]-z)<.003, tag
        gap = max(gap,np.max(abs(levels(body,path[:,None,:]+offset)-heights[:,None])))
        if tag in ('Sand','Joint'):
            target = CONTACTS['tamp' if tag=='Sand' else 'fit']
            eye = np.array([x,y,z+1.699])
            d = np.linalg.norm(target-eye)
            depth,hit = art.cast(eye,(target-eye)/d)
            assert abs(depth-d)<.001 and art.names[hit]=='PavingCourse', tag
    print('Maximum cross-step',round(float(gap),4),'m')
    assert gap<.08

    # Neighbours can follow the closing segment back to their first point.
    bounds = shp.box(*verts.min(0)[:2],*verts.max(0)[:2])
    def distance(points):
        return bounds.distance(shp.LineString(points) if len(points)>1 else shp.Point(points[0]))
    neighbours = json.loads((OUT/'Neighbours.json').read_text('utf8'))
    moving = [(distance(r['xy']+r['xy'][:1] if len(r['xy'])>1 else r['xy']),r['label'])
              for r in neighbours if r['label'] not in {a[0] for a in WORKERS}]
    routes = []
    for f in TESTS.glob('*.json'):
        if f.stem=='PavingCrew':
            continue
        rows = json.loads(f.read_text('utf8')).get('stops',[])
        for i,row in enumerate(rows):
            if len(row)>=8 and -1.<=row[3]<=2.:
                xy = [row[1:3]] if row[7] or i==0 else [rows[i-1][1:3],row[1:3]]
                routes.append((distance(xy),f.stem+'/'+row[0]))
    for checks in (moving,routes):
        d,label = min(checks)
        print('Nearest',label,round(float(d),3),'m')
        assert d>.5,label


if __name__=='__main__':
    _verify()

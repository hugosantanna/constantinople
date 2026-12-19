"""Two working landings on conjectural plots along the Golden Horn.

The 1148 grant to Venice included workshops and dwellings at S. Marciani.
Pisa was entitled to a landing from 1111. Its precise site is unknown.
Schreiner, pp. 152-153 and fig. 7, discusses two low single-pitch buildings
at PISA I in a *later* account (1192). Whether that site was the earlier
landing is uncertain. The roof forms at Pisa are a comparison only.
https://doi.org/10.11588/propylaeum.911.c12071

Preiser-Kapeller quotes Magdalino on earthen banks, piles and fenced yards.
Both boats point across the shoreline. For timber piers compare Ginalis
and Ercan Kydonakis on the *different* harbour of Theodosius.
https://books.ub.uni-heidelberg.de/propylaeum/catalog/view/911/1531/96879#page=6
https://books.ub.uni-heidelberg.de/propylaeum/catalog/view/911/1531/96874#page=4

Plot boundaries, gradients, workshops, winches, colour schemes and all
cargo arrangements are artistic choices. See ambience_landing for the
material comparisons and the invented knots. No story state lives here.

World metres. Local +Y heads offshore, +X generally west. Each approach
fits the reserved 36 m strip. The player contact layer is opt-in.
"""
from math import atan2, cos, degrees, hypot, pi, sin
from mason import Frame, Piece
from stonework import inspection, lamp, stop
from shore_plan import SEA
from quarters_models import slope
from wharf import cord
from tide_model import CRAFT, eyes
import ambience_landing as landing


HIGH = -30.85
LOW = SEA + 1.504
BACK, APRON, STONE, TOE, TIP = -7.68, 9.2, 24.2, 31.7, 41.15
_SITES = {'Venice': Frame(None,-1602.,-476.,HIGH,-169.),
          'Pisa': Frame(None,-1082.,-477.,HIGH,160.)}
_STALL = {'Venice': (5.6,1.65), 'Pisa': (-5.3,1.46)}
_RED = (153,42,48,255)
_INDIGO = (47,82,113,255)
_FLAX = (223,203,153,255)
_SEA = (69,125,119,255)
_RUSSET = (169,90,60,255)


def _grade(d):
    return (LOW-HIGH)*max(0.,min(1.,(d-APRON)/(TOE-APRON)))


def _aim(origin,target):
    x,y,z = (b-a for a,b in zip(origin,target))
    return degrees(atan2(z,hypot(x,y))), degrees(atan2(y,x))


def _workers(site):
    f = _SITES[site]
    x,d = _STALL[site]
    s = 1 if site=='Venice' else -1
    rows = (
        ('Counter','merchant',x+s*.42,d-1.32,x,d),
        ('Record','check',x+s*2.03,d+1.11,x,d),
        ('Witness','observe',x-s*2.03,d+1.36,x,d+.26),
        ('Porter','bale',-s*5.39,2.51,-s*6.62,3.05),
        ('Lifting','lift',-s*8.03,3.07,-s*6.62,3.05),
        ('Store','check',-s*7.29,4.41,-s*6.62,3.05),
        ('Rigger','lift',s*3.48,34.89,s*4.32,36.53),
        ('Sailor','bale',s*3.45,39.29,s*4.32,37.49),
    )
    for label,activity,u,v,tx,ty in rows:
        loc = f.pt(u,v,_grade(v))
        yield (site+label,activity,*loc,_aim(loc,f.pt(tx,ty,_grade(ty)))[1])


def _lane(site):
    """Two offset tracks with short turning arcs, preserving every break."""
    f = _SITES[site]
    stations = (-.56,2.,4.4,6.8,APRON,11.7,14.2,16.7,19.2,21.7,
                STONE,26.7,29.2,TOE,34.2,36.7,38.6)
    path = []
    for sign in (1,-1):
        run = stations[::sign]
        path.extend((sign*.82,d) for d in run)
        for i in range(1,6):
            path.append((sign*.82*cos(i*pi/6),run[-1]+sign*.82*sin(i*pi/6)))
    return [f.pt(u,d,_grade(d)) for u,d in path]


def _camera(site,label,eye,aim,fov,night=False):
    f = _SITES[site]
    heel = f.pt(*eye)
    pitch,yaw = _aim((*heel[:2],heel[2]+1.70),f.pt(*aim))
    return stop(site+label,*heel,pitch,yaw,2.1,True,night)+[fov]


WORKERS = tuple(worker for site in _SITES for worker in _workers(site))
LOOPS = {site:_lane(site) for site in _SITES}
CLUES = {}
VIEWS = {}
for _idx,(_site,_f) in enumerate(_SITES.items()):
    _x,_d = _STALL[_site]
    CLUES[_site] = _f.sub(_x,_d).pt(*landing.SEALS[_idx])
    VIEWS[_site] = _camera(_site,'Yard',(_x*.68,_d+4.91,0.),(_x,_d,1.64),68.)


def _stops(site,i):
    x,d = _STALL[site]
    u,v,h = landing.SEALS[i]
    s = 1-2*i
    return [
        _camera(site,'Landing',(-s*20.,47.,14.),(0.,18.,.95),66.),
        _camera(site,'Arcade',(-s*4.7,8.1,0.),(s*1.82,-2.95,2.23),84.),
        VIEWS[site],
        _camera(site,'Seal',(x+u,d+v+1.33,0.),(x+u,d+v,h),29.),
        _camera(site,'Pier',(-s*.78,TOE+.7,_grade(TOE)),
                (s*4.18,37.45,_grade(TIP)+1.39),83.),
        _camera(site,'Vesper',(s*8.96,8.17,0.),(x,-.6,1.77),73.,True),
    ]


def _strip(p,material,u,width,a,b,h=.18,c=.86,z=0.,heights=None):
    """One straight grade. The same endpoints cut the art and contacts."""
    za,zb = (_grade(a),_grade(b)) if heights is None else heights
    section = [(a,za+z-h),(b,zb+z-h),(b,zb+z),(a,za+z)]
    p.sub(a=90.).profile(material,section,-u,width,c)


def _approach(p,m):
    _strip(p,m,0.,5.13,-9.96,BACK,.51,heights=(-.179,0.))


def _court(p,i,w):
    m = ('Flags','PaleFlags')[i]
    length = APRON-BACK
    middle = (APRON+BACK)*.5
    p.slab(('Rubble','Blocks')[i],0.,middle,-.113,2*w,length,1.18,c=.761)
    p.slab('Mortar',0.,middle,-.004,2*w-.016,length-.016,.111,c=.672)
    # Straight cart passage between changes in stone and setting direction.
    for left,right,material in ((-w,-2.49,m),(-2.49,-1.92,'Steps'),
                                (-1.92,1.92,('Setts','Flags')[i]),
                                (1.92,2.49,'Steps'),(2.49,w,m)):
        rows = 10 if material==m else 7
        count = max(1,round((right-left)/2.31))
        step = (right-left)/count
        for j in range(rows):
            for k in range(count):
                p.slab(material,left+(k+.5)*step,BACK+(j+.5)*length/rows,0.,
                       step-.004,length/rows-.004,.125,c=p.rng.uniform(.769,.925))
    _approach(p,'Steps')
    for sign in (-1,1):
        for j in range(7):
            u = sign*(2.76+(w-2.76)*(j+.5)/7)
            p.slab('Steps',u,APRON-.18,.145,(w-2.76)/7-.017,.423,.227,.012,c=.87)
        for j in range(6):
            d = -6.91+j*3.04
            p.box('Cedar',sign*(w-.19),d,-.131,.147,.159,1.19,c=.699)
            if j:
                p.beam('OldDoor',(sign*(w-.19),d-3.04,.84),
                       (sign*(w-.19),d,.84),.098,.142,c=.741)
        for j in range(4):
            u = sign*(w-.19-j*(w-3.02)/3)
            p.box('Cedar',u,8.99,.12,.153,.152,.96,c=.724)
            if j:
                cord(p,(u,8.99,.932),(u+sign*(w-3.02)/3,8.99,.932),.026,.23,6)


def _road(p,i,r):
    _strip(p,('Blocks','Rubble')[i],0.,r*2,APRON,STONE,1.418,z=-.004)
    for j in range(15):
        a = APRON+j
        _strip(p,('Flags','Setts')[i],0.,2*r-.57,a+.002,a+.998,
               .17,c=p.rng.uniform(.781,.913))
        for side in (-1,1):
            _strip(p,'Steps',side*(r-.143),.285,a+.004,a+.996,.356,z=.137)


def _pile(p,x,d,r=.143,head=.61):
    # End grain and a narrow lashing stay above the gangway. Lowest pile
    # tip at -38.5 is below even the deepest terrain at d=42.
    z = _grade(d)
    p.drum('OldDoor',x,d,-7.65,r,z+head+7.65,8,c=.694,top=r*.9,smooth=False)
    p.drum('Cedar',x,d,z+head-.047,r*.932,.061,8,c=.918,smooth=False)
    for k in (1,2):
        p.drum('Rope',x,d,z+head-.057-.043*k,r*1.08,.042,8,c=.773)


def _timbers(p,i,r,s):
    z = LOW-HIGH
    # Transverse boarding, cut to the same grade as the stone lane.
    _strip(p,'OldDoor',0.,2*r-.281,STONE,TOE,.113,.433,-.005)
    for j in range(26):
        a = STONE+(TOE-STONE)*j/26
        b = STONE+(TOE-STONE)*(j+1)/26
        _strip(p,'Wood',0.,2*r,a+.002,b-.002,.116,c=p.rng.uniform(.68,.938))
    span = 5.65+r
    p.slab('OldDoor',s*(5.65-r)*.5,(TIP+TOE)*.5,z-.005,span-.257,
           TIP-TOE-.051,.116,c=.433,grain=2)
    for j in range(34):
        a = TOE+(TIP-TOE)*(j+.5)/34
        p.slab('FloorBoard',s*(5.65-r)*.5,a,z,span,(TIP-TOE)/34-.004,
               .121,c=p.rng.uniform(.682,.916),grain=1)
    # Sills, bearers and diagonal shores sit underneath the decking.
    for x in (-r+.19,0.,r-.19):
        _strip(p,'Cedar',x,.228,STONE,TOE,.292,.77,-.115)
    for x in (s*(.21-r),0.,s*(r-.19),s*3.72,s*5.43):
        p.slab('Cedar',x,(TOE+TIP)*.5,z-.117,.22,TIP-TOE,.314,c=.74,grain=2)
    rows = (24.53,26.92,29.32,31.98,34.19,36.46,38.77,40.87)
    for j,d in enumerate(rows):
        on_flat = d>TOE
        w = span if on_flat else r*2
        ox = s*(5.65-r)*.5 if on_flat else 0.
        p.slab('Cedar',ox,d,_grade(d)-.387,w,.221,.21,c=.76,grain=1)
        for h in (-1,1):
            x = h*((5.45 if on_flat and h==s else r-.19))
            _pile(p,x,d,head=.951 if not on_flat else .586)
            if 0<j<3:
                cord(p,(x,rows[j-1],_grade(rows[j-1])+.781),
                     (x,d,_grade(d)+.781),.027,.129,5)
            if j:
                a = rows[j-1]
                u = h*(r-.19) if j==3 else x
                p.beam('OldDoor',(u,a,_grade(a)-.49),
                       (x,d,_grade(d)-1.417),.17,.14,c=.729)
        if on_flat:
            x = s*(r-.19)
            p.drum('OldDoor',x,d,-7.65,.156,7.65+z-.427,8,c=.621,smooth=False)
    for sign in (-1,1):
        x = sign*(r-.19)
        for j in range(5):
            d = STONE-2.83*j
            p.box('Cedar',x,d,_grade(d)+.043,.148,.15,.946,c=.732)
            if j:
                p.beam('Wood',(x,d,_grade(d)+.91),
                       (x,d+2.83,_grade(d+2.83)+.91),.122,.106,c=.8)


def _craft(f,p,i,s):
    """Reuse the existing lower-quay hulls and their gunwale eyes.

    Fixed art instances have their own mooring lines. They never receive
    the index or physics callbacks of a legacy animated berth.
    """
    index = (0,1)[i]
    name = CRAFT[index][0]
    angle = -s*90.
    x = s*(8.15 if i==0 else 7.22)
    d = 36.95
    z = SEA-HIGH
    f.instance(name,x,d,z,angle,limit=800.)
    hull = Frame(None,x,d,z,angle)
    for eye in eyes(index):
        grip = hull.pt(*eye)
        posts = (31.98,40.87) if i==0 else (34.19,38.77)
        y = min(posts,key=lambda v:abs(v-grip[1]))
        cord(p,grip,(s*5.45,y,LOW-HIGH+.421),.029,.129,8)


def _crate(p,w=.93,d=.72,h=.811):
    p.box('Panel',0.,0.,.008,w,d,h-.022,c=.825)
    for sign in (-1,1):
        u = sign*(w*.5-.098)
        for z in (0.,h-.077):
            p.box('Cedar',u,0.,z,.109,d+.07,.077,c=.701,grain=2)
        for y in (-d*.5,d*.5):
            p.box('Cedar',u,y,0.,.097,.079,h,c=.749)
            p.drum('Iron',u,y,h-.003,.019,.008,6,c=.848)


def _bundle(p,dye,w=1.,d=.68,h=.568):
    # Small goods share the distinctive lashings of the inspection bench.
    p.box('Linen',0.,0.,0.,w,d,h,.103,c=dye)
    for x in (-w*.266,w*.266):
        p.box('Sackcloth',x,0.,.003,.055,d+.012,h+.004,.017,c=.83)


def _jar(p):
    p.lathe('Amphora',0.,0.,0.,[(0.,.082),(.133,.147),(.399,.224),
                          (.562,.207),(.649,.109),(.747,.069),(.777,.092)],n=11,c=.92)
    p.drum('Cedar',0.,0.,.774,.068,.038,8,c=.751)
    for side in (-1,1):
        pt = (side*.19,0.,.58)
        for x,z in ((.201,.729),(.082,.738)):
            nxt = (side*x,0.,z)
            p.rod('Pottery',pt,nxt,.028,n=5)
            pt = nxt


def _stack(p,n):
    for j in range(n):
        _crate(p.sub(0.,j*.79,0.,a=3*(-1)**j))
        _bundle(p.sub(.004,j*.79,.811,a=-4.),(_FLAX,_RUSSET,_SEA)[j%3],.879,.62,.468)


def _hoist(p):
    """A lashed pair of sheers with block, sling and a guy to the stern post."""
    top = (4.71,36.91,5.12)
    for side in (-1,1):
        d = 36.91+side*1.22
        p.rod('Cedar',(3.08,d,-.231),(4.826,36.91-side*.101,5.477),
              .134,n=9,c=.857,end=.792)
        p.box('Iron',3.11,d,0.,.335,.354,.14,c=.767)
        cord(p,top,(5.45,36.425+4.445*side,.422),.029,.121,7)
    p.rod('Rope',(4.738,36.91,5.097),(4.818,36.91,5.336),.187,n=9,c=.794)
    p.rod('Cedar',(3.54,35.983,1.369),(3.54,37.84,1.369),.071,n=7,c=.733)
    p.rod('Cedar',(3.54,36.532,1.369),(3.54,37.273,1.369),.186,n=9,c=.77)
    for j in range(10):
        v = 36.63+j*.056
        p.rod('Rope',(3.54,v,1.369),(3.54,v+.051,1.369),.197,n=9,c=.864)
    p.rod('Rope',(3.35,36.862,1.369),(4.601,36.862,4.907),.034,n=6,c=.91)
    p.rod('OldDoor',(4.718,36.746,4.898),(4.718,37.095,4.898),.19,n=12,c=.79)
    p.rod('Iron',(4.718,36.688,4.898),(4.718,37.13,4.898),.066,n=8,c=.871)
    p.rod('Rope',(4.91,36.921,4.932),(4.91,36.921,1.76),.031,n=7)
    p.drum('Iron',4.91,36.921,1.704,.089,.138,9,c=.95)
    _crate(p.sub(4.91,36.921,.313),.88,.88,.729)
    for x in (4.69,5.13):
        for y in (36.45,37.392):
            p.rod('Rope',(x,y,.309),(x,y,1.027),.025,n=6)
            p.rod('Rope',(x,y,1.027),(4.91,36.921,1.764),.029,n=6)
        p.rod('Rope',(x,36.45,.31),(x,37.392,.31),.023,n=6)


def _rollers(p):
    """Short drum windlass feeding a bank of skids for lighter bales."""
    for y in (36.01,37.72):
        p.box('OldDoor',-3.801,y,-.026,3.454,.145,.303,c=.775,grain=1)
        p.box('Cedar',-2.68,y,0.,.233,.22,1.613,c=.792)
        p.beam('Wood',(-2.68,y,1.28),(-3.63,y,.143),.118,.097,c=.842)
        p.box('Iron',-2.68,y,1.36,.252,.235,.075,c=.846)
    for j in range(7):
        x = -3.31-j*.317
        p.rod('Wood',(x,35.879,.31),(x,37.85,.31),.119,n=8,c=.828)
    p.rod('Cedar',(-2.68,35.729,1.13),(-2.68,38.04,1.13),.172,c=.713)
    for j in range(7):
        y = 36.606+j*.08
        p.rod('Rope',(-2.68,y,1.13),(-2.68,y+.076,1.13),.185,n=10,c=.883)
    for y in (35.782,37.994):
        for u,z in ((.441,.442),(-.443,.442)):
            p.rod('Wood',(-2.68-u,y,1.13-z),(-2.68+u,y,1.13+z),.041,n=6,c=.91)
    _bundle(p.sub(-4.53,36.861,.428),_SEA,1.16,1.124,.731)
    for side in (-1,1):
        y = 36.86+.298*side
        p.rod('Rope',(-2.665,36.858,1.307),(-4.89,y,1.163),.029,n=7)
        p.rod('Rope',(-4.89,y,1.163),(-5.13,y,.781),.028,n=7)
        p.rod('Rope',(-5.13,y,.781),(-4.89,y,.428),.028,n=7)


def _door(p,w,h,wood):
    p.box('Char',0.,.014,0.,w+.14,.085,h+.101,c=.729)
    for side in (-1,1):
        x = side*(w*.25+.012)
        p.box(wood,x,.055,0.,w*.5-.026,.128,h,c=.834,grain=3)
        p.box('Cedar',side*(w*.5+.09),.051,0.,.189,.218,h+.137,c=.728)
        for v in (.235,h-.26):
            p.box('Iron',side*(w*.345+.02),.139,v,w*.364,.051,.092,c=.777)
        p.box('Bronze',side*.102,.139,h*.475,.053,.048,.221,c=.931)
    p.box('Cedar',0.,.035,h+.004,w+.51,.292,.203,c=.841,grain=1)


def _screen(p,wood):
    p.box('Char',0.,.025,0.,1.232,.084,1.364,c=.754)
    for sign in (-1,1):
        p.box('Cedar',sign*.591,.056,-.006,.087,.122,1.367,c=.68)
        p.box(wood,sign*.859,.124,.012,.474,.088,1.231,c=.804,grain=3)
        for z in (.149,1.046):
            p.box('Cedar',sign*.859,.175,z,.468,.048,.072,c=.681,grain=1)
    for j in range(-2,3):
        p.box('Wood',j*.192,.115,.012,.034,.048,1.279,c=.733)
    p.box('Wood',0.,.066,1.244,1.373,.236,.146,c=.697,grain=1)
    p.slab('Limestone',0.,.056,.018,1.357,.322,.122,.011,c=.773)


def _cloth(p,dye,w,h):
    """Weighted edge and two narrow woven bands, hanging from a rail."""
    def point(j,t):
        x = (j/12.-.5)*w
        return (x,.031+.067*sin(pi*j/2+.47*t)+.082*sin(pi*t),
                -t*h-.037*t*cos(j*pi/4.)+.031*t*x)
    for j in range(12):
        for a,b in ((0.,.36),(.36,.83),(.83,.862),(.862,.927),(.927,.969),(.969,1.)):
            c = _FLAX if a in (.83,.927) else dye
            quad = [point(j,a),point(j+1,a),point(j+1,b),point(j,b)]
            p.face('Linen',quad,c)


def _loft(p):
    # Two full floors under a hipped pan roof. A projecting gallery faces
    # the quay, with closed storage below and an external beam for loads.
    p.box('Blocks',0.,0.,0.,10.74,5.21,3.02,c=.793)
    p.box('BuffWash',0.,0.,3.017,10.686,5.174,2.997,c=.984)
    for j in (-1,0,1):
        _door(p.sub(3.376*j,2.602),2.07 if not j else 1.62,2.232,'OldDoor')
        _screen(p.sub(3.37*j,2.582,3.877),'OakRed')
    for j in range(-1,2):
        _screen(p.sub(j*3.29,-2.583,3.897,a=180.),'OldDoor')
    for sign in (-1,1):
        q = p.sub(sign*5.333,0.,3.796,a=-sign*90)
        _screen(q,'OakRed')
        for y in (-2.558,2.55):
            p.box('Cedar',sign*5.311,y,0.,.181,.178,5.97,c=.759)
    for z in (2.83,5.751):
        p.box('OldDoor',0.,0.,z,10.907,5.388,.241,c=.721)
    p.slab('FloorBoard',0.,3.075,3.044,10.901,1.178,.173,c=.897)
    p.box('Cedar',0.,3.538,3.957,10.842,.112,.101,c=.826,grain=1)
    for j in range(7):
        x = (j-3)*1.758
        p.box('Cedar',x,3.53,2.894,.145,.158,2.891,c=.75)
        p.beam('OldDoor',(x,2.56,2.137),(x,3.534,2.896),.153,.156,c=.815)
        if j:
            for k in range(1,7):
                p.box('Wood',x-k*1.758/7,3.527,3.034,.062,.07,.956,c=.806)
        if j in (1,3,6):
            _cloth(p.sub(x-.83,3.627,4.041),(_RED,_RUSSET)[j==3],1.36,1.52)
    p.box('OldDoor',0.,3.523,5.571,10.952,.24,.22,c=.868,grain=1)
    # The overhang needs longer rafters on the gallery side.
    a,b,c,d = (-5.8,-3.02,5.893),(5.8,-3.02,5.893),(5.8,4.016,5.893),(-5.8,4.016,5.893)
    u,v = (-3.69,.27,7.616),(3.69,.27,7.616)
    for points in ((a,b,v,u),(b,c,v),(c,d,u,v),(d,a,u)):
        slope(p,'RosePans',points,True)
    for l,r in ((a,u),(b,v),(c,v),(d,u),(u,v)):
        p.rod('RoofClay',l,r,.103,n=7,c=.95)
    for x in (-4.986,-3.32,-1.661,0.,1.661,3.32,4.986):
        p.beam('Wood',(x,2.51,6.479),(x,3.914,5.82),.116,.115,c=.745)
    p.box('Cedar',0.,3.47,5.342,.206,3.207,.217,c=.753,grain=2)
    p.beam('Wood',(0.,3.532,4.729),(0.,4.822,5.401),.136,.119,c=.781)
    p.rod('Cedar',(-.173,4.911,5.233),(.171,4.911,5.233),.15,c=.897,n=9)
    for x in (-.05,.05):
        p.rod('Rope',(x,4.912,5.266),(x,4.912,3.17),.018,n=5)
    p.drum('Iron',0.,4.912,3.061,.089,.143,8,c=.836)


def _lean(p,cover,back,front):
    """A long roof with a wall plate higher on the inland side."""
    left,right = -5.742,5.742
    a,b,c,d = (right,3.025,front),(left,3.025,front),(left,-2.93,back),(right,-2.93,back)
    slope(p,cover,(a,b,c,d),True)
    for u,v in ((b,c),(c,d),(d,a)):
        p.beam('Cedar',(u[0],u[1],u[2]-.092),(v[0],v[1],v[2]-.092),.143,.183,c=.834)
    for j in range(-5,6):
        p.beam('Cedar',(j*1.048,-2.891,back-.141),
               (j*1.048,2.938,front-.141),.121,.169,c=.826)


def _arcade(p):
    _lean(p,'WeatheredPans',5.214,3.871)
    p.box('PaleBrick',0.,-2.397,0.,10.596,.392,4.994,c=.889)
    for sign in (-1,1):
        p.sub(a=90.).profile('ShellWash',[(-2.45,0.),(2.475,0.),
                              (2.475,3.884),(-2.45,4.983)],sign*5.101,.414,.831)
        side = p.sub(sign*5.308,0.,0.,a=-sign*90.)
        side.box('Blocks',0.,0.,.004,4.976,.109,.568,c=.804)
        side.box('OldBrick',0.,0.,.551,4.959,.121,.168,c=.853)
        side.box('PaleBrick',0.,0.,3.296,4.881,.112,.235,c=.798)
        for u in (-1.157,1.157):
            _screen(side.sub(u,0.,1.48),'OakBlue')
        for u in (-2.371,2.371):
            side.box('Limestone',u,-.106,.006,.263,.283,3.731,c=.828)
    # Three actual open bays. The piers carry pale brick spandrels.
    for j in range(4):
        x = (j-1.5)*3.368
        p.box('Limestone',x,2.28,0.,.604,.612,1.94,c=.795)
        p.box('Blocks',x,2.28,0.,.726,.73,.413,c=.813)
        p.box('PaleBrick',x,2.28,1.934,.604,.612,1.939,c=.84)
        p.box('Limestone',x,2.28,1.756,.776,.727,.189,.018,c=.896)
    for j in (-1,0,1):
        x = j*3.368
        p.spandrel('PaleBrick',x,2.28,1.936,1.382,.612,3.873,n=24,c=.841)
        p.voussoirs('Limestone',x,2.284,1.936,1.38,.696,.194,n=13,
                    accent='OldBrick',every=3,c=.922)
        if not j:
            _door(p.sub(x,-2.211),1.926,2.527,'OakBlue')
        else:
            _screen(p.sub(x,-2.211,1.212),'OakBlue')
            _stack(p.sub(x,-1.17),3)
            _jar(p.sub(x-j*.857,.768))
            _jar(p.sub(x-j*.89,.264))
            p.rod('Wood',(x-1.472,1.59,3.123),(x+1.472,1.59,3.123),.058,c=.831)
            for u in (-1.21,1.21):
                p.rod('Rope',(x+u,1.59,3.116),(x+u,1.59,4.211),.021,n=5)
            _cloth(p.sub(x,1.59,3.12),_INDIGO if j>0 else _SEA,1.91,1.149)
    p.box('Cedar',0.,2.26,3.714,10.826,.711,.157,c=.757,grain=1)


def _shed(p,i):
    _lean(p,('UmberPans','MarlPans')[i],4.214-i*.563,3.13-i*.384)
    p.box(('OldBrick','OliveWash')[i],0.,-2.347,0.,10.756,.542,3.974-i*.563,c=.841)
    for j in (-2,-1,0,1,2):
        x = j*2.564
        p.box('OldDoor',x,2.312,0.,.219,.236,3.064-i*.384,c=.837)
        p.box('Blocks',x,2.312,0.,.376,.378,.333,c=.813)
        for sign in (-1,1):
            if abs(j+sign)<=2:
                p.beam('Cedar',(x,2.312,2.047-i*.384),
                       (x+sign*.918,2.312,2.896-i*.384),.128,.167,c=.791)
        p.beam('Cedar',(x,-2.266,3.867-i*.555),
               (x,2.441,2.904-i*.384),.197,.224,c=.775)
    p.box('Cedar',0.,2.323,2.837-i*.384,10.773,.241,.198,c=.785,grain=1)
    for j in range(4):
        u = (j-1.5)*2.564
        _stack(p.sub(u-.419,-1.44,a=(-1)**j*3.),3 if j!=i else 2)
        if (i+j)%2:
            _jar(p.sub(u+.471,.61))
            _jar(p.sub(u+.472,.037))
        else:
            _crate(p.sub(u+.597,-.068),.863,1.121,1.119)
        if i:
            _cloth(p.sub(u,2.471,2.649),(_SEA,_INDIGO)[j%2],2.046,.754)
    # A closed rear bay and short boards at the exposed store ends.
    for side in (-1,1):
        for k in range(5):
            p.box('Wood',side*5.158,-.071,.071+k*.225,.162,4.823,.208,c=.746,grain=2)


def _shade(p):
    """Loose sailcloth over the exposed inventory racks, tied at four corners."""
    for side in (-1,1):
        u = side*2.36
        for v,h in ((-1.92,3.36),(1.92,2.68)):
            p.box('Cedar',u,v,0.,.144,.135,h+.228,c=.8,grain=3)
            p.box('Rope',u,v,h+.029,.163,.157,.139,c=.844)
            p.beam('Wood',(u,v,h-.668),(side*1.706,v,h-.013),.097,.083,c=.74)
        p.beam('OldDoor',(u,-1.92,3.36),(u,1.92,2.68),.119,.112,c=.777)
    for v,h in ((-1.92,3.36),(1.92,2.68)):
        p.box('Cedar',0.,v,h-.098,5.118,.13,.133,c=.716,grain=1)
    def corner(j,k):
        t = min(1.,k/6)
        u = (j/20.-.5)*5.08
        y = -1.982+t*3.974+.018*sin(j*pi/2.)
        h = 3.467-.68*t-.259*sin(t*pi)
        h -= (.05+.041*cos(t*pi))*sin(pi*j/20.)+.019*cos(j*pi/2)
        if k==7:
            h -= .224+.063*sin(j*pi/4)**2
            y += .047*cos(j*pi/2)
        return (u,y,h)
    for j in range(20):
        colour = (_SEA,_SEA,_FLAX,_INDIGO,_FLAX)[j%5]
        for k in range(7):
            p.face('Linen',[corner(j,k),corner(j+1,k),corner(j+1,k+1),
                            corner(j,k+1)],colour)


def _rack(p):
    """A timber crate for a consignment of small, stoppered amphorae."""
    p.box('Panel',0.,0.,0.,2.069,1.482,.176,c=.739,grain=1)
    for side in (-1,1):
        for v in (-.672,.672):
            p.box('Wood',side*.947,v,.161,.124,.109,.692,c=.786)
        for z in (.259,.578):
            p.box('Wood',side*.99,0.,z,.067,1.428,.12,c=.874,grain=2)
            p.box('Cedar',0.,side*.735,z,2.031,.077,.124,c=.871,grain=1)
    for j in range(3):
        for k in range(2):
            _jar(p.sub((j-1)*.562,(k-.5)*.578,.175,a=(j*19-k*14),k=1.109))


def _coil(p,x,d,yaw):
    """A small working end left beside the outer cleat."""
    q = p.sub(x,d,LOW-HIGH,a=yaw)
    for j in range(2):
        r = .264+j*.066
        q.lathe('Rope',0.,0.,0.,[(0.,r-.021),(.042,r-.028),(.06,r),
                       (.038,r+.024),(0.,r+.019),(0.,r-.021)],
                n=14,c=.879,caps=False)
    q.rod('Rope',(0.,.334,.028),(.49,.329,.036),.028,n=5,c=.872)
    q.rod('Rope',(.49,.329,.036),(.848,.138,.026),.028,n=5,c=.867)


def _goods(p,s,i):
    _crate(p.sub(-s*6.62,3.05,a=s*6.))
    _bundle(p.sub(-s*6.62,3.05,.81,a=-s*3.),(_RUSSET,_INDIGO)[i],.778,.654,.444)
    if i:
        _shade(p.sub(10.942,1.84))
        _stack(p.sub(10.446,1.824,a=-3.),3)
        _stack(p.sub(11.796,1.11,a=3.),2)
        _rack(p.sub(-11.54,2.276,a=-4.))
        _crate(p.sub(-12.124,4.011,a=-5.),1.339,.921,.765)
        _bundle(p.sub(-12.144,4.031,.764,a=-7.),_INDIGO)
    else:
        _stack(p.sub(-10.41,2.449,a=6.),3)
        for j in range(3):
            _jar(p.sub(-(11.36+j*.56),3.768))
        _stack(p.sub(10.921,1.481,a=-6.),2)
        _stack(p.sub(12.067,1.46,a=-6.),3)
        _rack(p.sub(11.421,5.905,a=8.))
        _crate(p.sub(13.123,5.68,a=7.),.853,.984,.696)
    _coil(p,s*4.39,40.05,31. if i else 149.)
    _coil(p,s*3.126,32.654,86. if not i else -87.)
    _bundle(p.sub(s*4.474,33.194,LOW-HIGH,a=-7.),_FLAX)
    _bundle(p.sub(s*4.478,33.219,LOW-HIGH+.568,a=2.),(_RED,_SEA)[i],.822,.577,.415)


def _lamp(f,p,x,d,h):
    q = p.sub(x,d,h)
    q.beam('Cedar',(0.,-.114,.482),(0.,.823,.482),.087,.081,c=.753)
    q.rod('Iron',(0.,.65,.48),(0.,.65,.104),.018,n=5,c=.701)
    q.lathe('Bronze',0.,.65,0.,[(0.,.056),(.087,.158),(.117,.164)],n=10,c=.857)
    q.lathe('Flame',.059,.657,.113,[(0.,.039),(.067,.047),(.139,.006)],n=6)
    lamp(f.pt(x+.063,d+.65,h+.19),'Vesper',86,578,2190)


def _contacts(new,i,s,w,r,x,d):
    court = new('CourtWalk',True)
    court.slab('Collision',0.,(BACK+APRON)*.5,0.,2*w,APRON-BACK,.359)
    _approach(court,'Collision')
    grade = new('GradeWalk',True)
    _strip(grade,'Collision',0.,2*r,APRON,TOE,.318)
    deck = new('DeckWalk',True)
    deck.slab('Collision',s*(5.65-r)*.5,(TIP+TOE)*.5,LOW-HIGH,5.65+r,TIP-TOE,.336)
    block = new('Obstacles',True)
    # Major solids and edges only. No contact on rigging, small cargo,
    # lamps, knots or the boat hull. Keep the cart path open end to end.
    shed = block.sub(-s*8.26,-4.88)
    shed.box('Collision',0.,-2.347,0.,10.756,.543,3.41)
    for u in (-5.15,5.15):
        shed.box('Collision',u,0.,0.,.194,4.84,1.206)
    for j in range(-2,3):
        shed.box('Collision',j*2.564,2.312,0.,.327,.347,2.49)
    for j in range(4):
        u = (j-1.5)*2.564
        shed.box('Collision',u-.419,-.658,0.,1.019,2.38,1.218)
        shed.box('Collision',u+.588,.122,0.,.769,1.051,.973)
    if not i:
        block.box('Collision',8.26,-4.88,0.,10.758,5.274,5.81)
    else:
        arcade = block.sub(-8.26,-4.88)
        arcade.box('Collision',0.,-2.33,0.,10.604,.427,4.94)
        for sign in (-1,1):
            arcade.box('Collision',sign*5.101,.016,0.,.439,4.934,3.774)
            arcade.box('Collision',sign*3.368,-.404,0.,1.05,2.331,1.292)
        for j in range(4):
            arcade.box('Collision',(j-1.5)*3.368,2.28,0.,.677,.663,3.87)
        for u in (8.582,13.302):
            for v in (-.08,3.76):
                block.box('Collision',u,v,0.,.144,.138,2.653)
    block.box('Collision',x,d,0.,(2.85,2.14)[i],(1.08,.93)[i],1.12)
    storage = ((10.48,2.61,1.081,2.324,1.188),(11.74,1.51,1.043,1.554,1.183),
               (-11.54,2.276,2.11,1.531,1.009),(-12.124,4.011,1.362,.949,1.28)) if i else (
               (-10.48,3.211,1.143,2.36,1.188),(11.54,2.276,2.283,2.365,1.205),
               (11.421,5.905,2.144,1.584,1.01),(13.123,5.68,.859,.985,.696))
    for u,v,a,b,h in ((-s*6.62,3.05,.962,.824,1.206),*storage):
        block.box('Collision',u,v,0.,a,b,h)
    for sign in (-1,1):
        block.box('Collision',sign*(w-.19),.702,0.,.167,15.34,.924)
        block.box('Collision',sign*(w+2.843)*.5,8.99,0.,w-2.843,.188,.93)
        _strip(block,'Collision',sign*(r-.19),.157,12.7,31.12,1.01,z=.974)
    block.box('Collision',s*3.869,36.867,LOW-HIGH,3.32,2.24,1.632)
    block.box('Collision',s*4.474,33.194,LOW-HIGH,1.05,.733,.986)


def build(contacts=False):
    """Bake both sites after the lower quay materials and hulls are present.

    Eight optional proxy actors consist of three walk surfaces and a coarse
    obstacle set for each site. All visible pieces are non-colliding art.
    """
    views = []
    for i,(site,f) in enumerate(_SITES.items()):
        s = 1-2*i
        w,r = ((16.41,2.42),(14.6,2.194))[i]
        x,d = _STALL[site]
        parts = []

        def new(suffix,proxy=False):
            mode = 'Proxy' if proxy else 'Art'
            mesh = Piece('Ledger'+site+suffix,mode,df=suffix in ('Court','Workshop'))
            parts.append((suffix,mesh))
            return Frame(mesh)

        _court(new('Court'),i,w)
        _road(new('Road'),i,r)
        pier = new('Pier')
        _timbers(pier,i,r,s)
        _craft(f,pier,i,s)
        (_hoist,_rollers)[i](new('Handling').sub(z=LOW-HIGH))
        shop = new('Workshop')
        (_loft,_arcade)[i](shop.sub(s*8.26,-4.88))
        _shed(shop.sub(-s*8.26,-4.88),i)
        _goods(new('Stores'),s,i)
        seal=new('Seal')
        # Limit the regional weave to actual cloth on the seal bench.
        from district_surfaces import dress_prop
        landing.make(seal.sub(x,d),i)
        dress_prop(seal.mesh,'landing',i,(x,d,0.))
        _lamp(f,shop,s*(3.011,3.208)[i],-2.318,1.971)
        _lamp(f,shop,-s*5.693,-2.56,1.746)
        if contacts:
            _contacts(new,i,s,w,r,x,d)
        for suffix,mesh in parts:
            limit = {'Seal':148.,'Stores':224.,'Handling':480.}.get(suffix,0.)
            mesh.save(at=f.pt(0.,0.,0.),yaw=f.a,limit=limit)
        views.extend(_stops(site,i))
    inspection('LedgerFlight',views)

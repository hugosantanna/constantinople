"""The lower water hall at Daphne, an invented playable space (grade E).

All X and Y coordinates are in the district grid. Heights in the generators
are measured from the foot of the stair. Perimeter walls, doorways, and the
stairs belong to the adjoining underground passages. No excavation plan or
find is implied by the layout, antique fragments or high water marks here.
"""
from math import asin, cos, hypot, pi, sin, tau

from mason import Frame, shade, unit
import stonework as sw


DECK = -9.40
WATER = -.154
BED = -.254
SPRING = 2.55
RISE = 1.94
X = (-46., -41.85, -37.55, -32.43, -25.58, -21.)
Y = (320., 325.38, 329.58, 334.42, 339.)
CENTRE = ((X[3]+X[4])/2, (Y[1]+Y[2])/2)
VENTS = {(3, 1): .216, (0, 2): .156}
PATHS = (
    ((-46.,323.), (-35.,323.), (-35.,332.), (-28.,332.), (-21.,332.)),
    ((-35.,320.), (-35.,323.)),
    ((-28.,332.), (-28.,339.)),
    ((-39.7,323.), (-39.7,332.), (-35.,332.)),
)
# Touching edges are deliberate. The bridge uses different courses of stone.
WALKS = (
    (-38.62, 320., -33.4, 321.5),
    (-46., 321.5, -33.4, 324.5),
    (-41.12, 324.5, -38.28, 330.5),
    (-41.12, 330.5, -21., 333.5),
    (-29.6, 333.5, -26.4, 339.),
    (-32.5, 335.02, -29.6, 338.55),
    (-30.65, 329.66, -27.72, 330.5),
)
BRIDGE = (-36.62, 324.5, -33.38, 330.5)
RAY = 'FH_ReservoirDaylight'


def bay(p, x, y, rx, ry, hole, tint):
    """Four unfolded sectors of two crossing elliptical barrel vaults.

    At their diagonals the two sections have the same height, even across
    unequal spans. Feed brick courses their accumulated intrados distance.
    """
    for side in range(4):
        g = p.sub(x, y, a=90.*side)
        w, d = (ry,rx) if side%2 else (rx,ry)
        steps = [(.5-i/20)*pi for i in range(21)]
        us = [-cos(pi*i/20) for i in range(21)]
        if hole:
            us = sorted([v for v in us if abs(v)>hole]+[-hole,0.,hole])
            steps = [-asin(v) for v in us]
        # Share the same centre station at the groin in all four sectors.
        us[len(us)//2] = 0.
        previous = None
        length = 0.
        for u, angle in zip(us, steps):
            a = -sin(angle)
            z = SPRING+RISE*cos(angle)
            edge = max(hole, abs(u))
            end = (w*u, d*edge, z)
            rim = (w*u, d, z)
            normal = unit((-RISE*a, 0., -w*cos(angle)))
            if previous is not None:
                f, h, n, rgb = previous
                nxt = length+hypot(end[0]-f[0], end[2]-f[2])
                verts = [(f,n,rgb,0.), (h,n,rgb,0.),
                         (rim,normal,tint*(1.-.32*abs(a)**4),1.),
                         (end,normal,tint*(1.-.32*abs(a)**4),1.)]
                if f == h:
                    del verts[0]
                if end == rim:
                    verts.pop()
                g.face('OldBrick', [v for v,_,_,_ in verts],
                       [shade(c) for _,_,c,_ in verts],
                       normal=[n for _,n,_,_ in verts],
                       detail=[(v[1]+.31*side, length+t*(nxt-length))
                               for v,_,_,t in verts])
                length = nxt
            previous = end, rim, normal, tint*(1.-.32*abs(a)**4)


def ribs(f, q, span, seed, border):
    """Strip of wedge bricks with setback lime mortar and occasional repair."""
    radius = span/2-.315
    rise = 1.635
    depth = .282 if border else .382
    f.spandrel('GroveVaultAshlar02',0.,0.,SPRING,radius+.053,depth,4.606,
               17,.71,rise+.049)
    q.spandrel('Collision',0.,0.,SPRING,radius,depth,4.61,10,1.,rise)
    # One planar block per wedge, with a pale key and one repaired foot.
    count = 17 if span<4.7 else 21 if span<6. else 25
    for j in range(count):
        first = pi*(j+.029)/count
        last = pi*(j+.971)/count
        key = j==count//2
        repair = seed%5==0 and j<4
        pale = key or repair or (j+seed)%7==0
        mat = 'Limestone' if key else 'FadedStep' if pale else 'ArchBrick'
        r0 = radius-(.028 if key else 0.)
        r1 = rise-(.038 if key else 0.)
        h = .278 if key else .211
        face = [(s*cos(t),SPRING+k*sin(t)) for s,k,t in
                ((r0,r1,first), (r0,r1,last),
                 (r0+h,r1+h,last), (r0+h,r1+h,first))]
        f.profile(mat, face, 0., depth+(.084 if key else .043),
                  f.rng.uniform(.64,.86))
    f.arch('RedBrick',0.,0.,SPRING,radius+.202,depth+.016,.085,.79,
           n=count,rise=rise+.202)


def vaults(p, q):
    # This opaque cover is below the upper foundations. Its downward face
    # catches any light leak at a junction or the interior of a vent.
    p.box('GroveVaultAshlar02',-33.5,329.5,4.61,25.,19.,.119,c=.53)
    q.box('Collision',-33.5,329.5,4.49,25.,19.,.239)
    for x in (-45.937,-21.063):
        p.box('OldBrick',x,329.5,4.372,.126,19.,.327,c=.627)
    for y in (320.061,338.939):
        p.box('OldBrick',-33.5,y,4.376,24.748,.122,.305,c=.627)
    for i, (x, u) in enumerate(zip(X, X[1:])):
        x0 = (x+u)*.5
        for j, (y, v) in enumerate(zip(Y, Y[1:])):
            bay(p, x0, (y+v)*.5, (u-x)*.5, (v-y)*.5, VENTS.get((i,j),0.),
                .65+.045*((3*i+j*2)%5))
        for j, y in enumerate(Y):
            dy = .188 if j==0 else -.188 if j==len(Y)-1 else 0.
            ribs(p.sub(x0,y+dy),q.sub(x0,y+dy),u-x,i+8*j,bool(dy))
    for j, (y, v) in enumerate(zip(Y, Y[1:])):
        y0 = (y+v)*.5
        for i, x in enumerate(X):
            dx = .188 if i==0 else -.188 if i==len(X)-1 else 0.
            ribs(p.sub(x+dx,y0,a=90.),q.sub(x+dx,y0,a=90.),v-y,
                 7+i*4+j,bool(dx))


def drum(p, stone, r, top, variant):
    """Old red levels and salt staining share the shaft's surface and UVs."""
    n = 32 if variant!=2 else 16
    def edge(i):
        a = tau*i/n
        w = (.5+.25*sin(5.*a+variant)+.25*cos(12.*a))
        crust = .023*sin(a*4.+variant)+.044*cos(a*11.)
        levels = (.348, .469, .561+crust, .665+.019*w-.021*w*w*w,
                  .757+.007*sin(a*8.+variant),.8+.031*w, .928, top)
        radii = (r+.012, r+.003, r, r-.001, r-.002, r-.002, r-.003, r*.887)
        tints = [(83,101,82),(113,129,109),(154,156,132),(164,155,132),
                 (185,177,149),(201,200,187),(224,224,219),(206,206,201)]
        data = []
        for z,radius,color in zip(levels,radii,tints):
            v = (radius*cos(a),radius*sin(a),z)
            uv = (a*r+.713*variant, .41*variant-z)
            normal = unit((cos(a),sin(a),.018))
            data.append((v,uv,normal,shade(color)))
        return data
    left = edge(0)
    for i in range(n):
        right = edge(i+1)
        for j in range(len(left)-1):
            corners = (left[j],right[j],right[j+1],left[j+1])
            paint = j==3 and (i+variant*7)%15!=2
            color = [k[3] for k in corners]
            if paint:
                red = 169+(19*i+7*variant)%51
                color = [(red,64,42,255),(red-10,68,45,255),
                         (red,72,52,255),(red+9,67,42,255)]
            p.face('RedLime' if paint else stone,[k[0] for k in corners],color,
                   detail=[k[1] for k in corners],
                   normal=None if variant==2 else [k[2] for k in corners])
        left = right


def column(p, variant):
    stone = ('Cipollino','Pavonazzetto','GroveVaultAshlar02','Porphyry')[variant]
    r = (.258,.289,.318,.241)[variant]
    top = (2.076,2.085,2.022,2.038)[variant]
    # A common plinth takes a variety of reused drums and capitals.
    p.box('TideMossFace',0.,0.,-.28,1.138,1.12,.407,.032,c=.78,chip=.91)
    p.box('Limestone',0.,0.,.102,1.017,1.015,.104,.014,c=.705,chip=.64)
    p.lathe('TideSeaCut',0.,0.,.193,
            [(0.,.419),(.059,.424),(.094,.39),(.141,.35),(.169,r+.038)],
            16,.755,False)
    drum(p,stone,r,top,variant)
    p.drum('TideLimestone',0.,0.,top-.058,r*.944,.135,16,.763,r+.052,b=.016)
    if variant==0:
        # Petit volutes flank this abacus.
        p.box('FadedStep',0.,0.,2.13,.716,.65,.258,.04,.845,chip=.59)
        for hand in (-1,1):
            u = hand*.319
            p.rod('FadedStep',(u,-.358,2.248),(u,.358,2.248),.154,.859,14)
            for k in (-1,1):
                p.rod('Limestone',(u,k*.348,2.248),(u,k*.375,2.248),.118,.84,12)
                p.rod('TideLimestone',(u,k*.371,2.248),(u,k*.394,2.248),.065,.8,10)
    elif variant==1:
        p.lathe('Limestone',0.,0.,2.139,
                [(0.,.309),(.117,.352),(.188,.409),(.258,.457)],16,.9,False)
        for i in range(12):
            a = p.sub(a=i*30.)
            a.beam('FadedStep',(0.,.294,2.148),(0.,.438,2.329),.061,
                   .075,c=.807,end=1.56)
    elif variant==2:
        p.box('OldBrick',0.,0.,2.081,.695,.756,.314,c=.67)
        p.box('PaleBrick',0.,0.,2.222,.848,.828,.148,.011,c=.772,chip=.6)
        p.drum('FadedStep',0.,0.,.351,.363,.089,12,c=.79,b=.014)
        for z in (.436,1.197,1.832):
            h = r*(1.024-.046*(z-.436))
            p.lathe('TideSeaCut',0.,0.,z,[(0.,h),(.024,h)],20,.74,False)
    else:
        p.lathe('TideLimestone',0.,0.,2.094,[(0.,.26),(.032,.297),(.072,.317),
                (.141,.326),(.157,.371),(.214,.403),(.237,.397),(.31,.416)],
                18,.85,False)
        for z,k in ((.498,1.023),(1.222,.989),(1.725,.94)):
            p.drum('GroveVerdigris',0.,0.,z,k*r+.008,.066,20,b=.011)
            p.box('UmberBronze',0.,-r*k,z-.011,.077,.054,.101,.009)
            p.rod('Gilt',(0.,-r*k-.02,z+.037),(0.,-r*k-.04,z+.037),.021,n=7)
    p.box('TideSeaCut',0.,0.,2.364,.969,.958,.111,.016,c=.843,chip=.813)
    p.box('Limestone',0.,0.,2.464,1.107,1.114,.154,.022,c=.862,chip=.793)
    p.box('ArchBrick',0.,0.,2.598,.724,.724,.22,c=.752)


def supports(p, q, pieces):
    names = []
    for i, suffix in enumerate(('Striated','Leaves','Patched','Clamps')):
        stone = Frame(sw.Piece('FH_Reservoir'+suffix))
        column(stone,i)
        names.append(stone.mesh.save(auto=False))
    pieces.extend(names)
    for i, x in enumerate(X):
        for j, y in enumerate(Y):
            dx = .298 if i==0 else -.298 if i==len(X)-1 else 0.
            dy = .298 if j==0 else -.298 if j==len(Y)-1 else 0.
            if dx or dy:
                w, d = .591 if dx else 1.06, .591 if dy else 1.06
                g = p.sub(x+dx,y+dy)
                g.box('TideMossFace',0.,0.,-.276,w,d,.536,c=.72)
                g.box('GroveVaultAshlar02',0.,0.,.243,w-.08,d-.08,2.25,c=.87)
                g.box('RedLime',0.,0.,.668,w-.066,d-.066,.094,c=(194,48,36))
                g.box('Limestone',0.,0.,2.281,w-.04,d-.04,.085,.012,c=.83)
                g.box('FadedStep',0.,0.,2.446,w,d,.155,.02,c=.87,chip=.592)
                g.box('OldBrick',0.,0.,2.58,w-.044,d-.044,.23,c=.675)
                q.box('Collision',x+dx,y+dy,-.283,w,d,2.87)
                continue
            variant = ((0,2,1), (3,1,2), (1,0,3), (2,3,0))[i-1][j-1]
            p.instance(names[variant],x,y,a=90*((i+j*2)%4))
            q.box('Collision',x,y,-.27,1.13,1.12,.474)
            q.drum('Collision',x,y,.181,.371,2.05,8,top=.283,smooth=False)
            q.box('Collision',x,y,2.181,1.019,1.02,.531)


def shoal(p, q):
    """The shallow, continuous bed is one ordinary step below the path."""
    q.box('Collision',-33.5,329.5,BED-.178,25.,19.,.178)
    p.box('TideMossFace',-33.5,329.5,BED-.184,25.,19.,.179,c=.554)
    # Ripple normals break up the reflected lamp line. No displacement
    # shader from the open sea is allowed to move the enclosed pool.
    def node(i,j):
        x = -46.+i*.5
        y = 320.+j*.5
        a,b,c = x*4.9+y*2.8, y*5.3-x*2.72, 1.48*x-1.77*y
        z = WATER+.0042*sin(a)+.0031*sin(b)+.0026*sin(c)
        n = unit((-.023*cos(a)+.016*cos(b),-.019*cos(b)+.013*cos(c),1.))
        tint = .589+.079*cos(1.73*x+.58*y)+.053*cos(y*2.619)
        return (x,y,z),n,shade(tint)
    for j in range(38):
        for i in range(50):
            x,y = -46.+i*.5, 320.+j*.5
            if any(x>=l and x+.5<=r and y>=t and y+.5<=b for l,t,r,b in WALKS):
                continue
            f = [node(i,j),node(i+1,j),node(i+1,j+1),node(i,j+1)]
            p.face('Water',[v for v,_,_ in f],[v for _,_,v in f],
                   normal=[v for _,v,_ in f])


def landing(p, q, extent, bridge=False):
    left, top, right, end = extent
    w,d = right-left, end-top
    x,y = (right+left)*.5, (end+top)*.5
    q.box('Collision',x,y,-.314,w,d,.314)
    if bridge:
        p.box('TideSeaCut',x,y,-.132,w,d,.116,c=.71)
    else:
        p.box('TideMossFace',x,y,-.317,w,d,.301,c=.786)
    nx = 3 if bridge else max(1,round(w/1.211))
    ny = 7 if bridge else max(1,round(d/.981))
    for j in range(ny):
        t,b = top+d*j/ny,top+d*(j+1)/ny
        prior = left
        for i in range(nx):
            e = right if i==nx-1 else left+w*(i+1)/nx
            if i!=nx-1 and not bridge:
                e += p.rng.uniform(-.15,.15)
            material = 'FadedStep' if bridge else (
                'TideSeaCut' if (i+3*j)%8==0 else 'TideLimestone')
            color = p.rng.uniform(.59,.853) if bridge else p.rng.uniform(.49,.729)
            p.box(material,(e+prior)*.5,(t+b)*.5,-.092,e-prior-.009,b-t-.009,
                  .091+p.rng.uniform(-.003,.001),.011,c=color,chip=1.21,offset=True)
            prior = e


def crossing(p, q):
    landing(p,q,BRIDGE,True)
    for side in (-1.,1.):
        x = -35.+side*1.501
        q.box('Collision',x,327.5,-.058,.212,5.96,.795)
        p.box('TideLimestone',x,327.5,-.047,.225,5.99,.169,.019,c=.793)
        for n in range(4):
            y = 324.68+n*1.88
            p.box('Limestone',x,y,.107,.241,.253,.202,.016,c=.765,chip=.54)
            p.lathe('GroveVerdigris',x,y,.285,[(0.,.099),(.046,.101),
                    (.073,.052),(.346,.042),(.367,.077),(.444,.077),(.471,.041)],
                    10,c=.844,smooth=False)
            p.drum('BronzeEdge',x,y,.619,.06,.025,10,b=.005)
            p.round('UmberBronze',x,y,.743,.069,.101,10)
            if n==3:
                continue
            # Shallow catenaries are fixed outside the route, with a single
            # rigid collision strip per side instead of per-link collision.
            def point(i):
                u = i/10.
                return (x,y+1.88*u,.705-.222*(4.*u*(1.-u)))
            for i in range(10):
                p.rod('UmberBronze',point(i),point(i+1),.022,c=.873,n=6)
            for i in (2,5,8):
                a,b,c = point(i)
                p.drum('GroveVerdigris',a,b,c-.044,.036,.088,7,b=.01)
        for j in range(5):
            p.box('TideMossFace',x,324.71+j*1.39,-.301,.261,.306,.321,c=.83)
    for y in (324.76,330.24):
        p.box('Porphyry',-35.,y,-.031,2.806,.16,.034,c=.67)
        for d in (-.093,.093):
            p.box('Bronze',-35.,y+d,-.027,2.806,.017,.031,c=.815)


def wear(p):
    # Low spots hold spilled water. Vary both the grain of the patches
    # and the shape of the exposed pale foottrack at the landings.
    for i in range(23):
        l,t,r,b = WALKS[i%len(WALKS)]
        x,y = p.rng.uniform(l+.42,r-.42),p.rng.uniform(t+.321,b-.321)
        g = p.sub(x,y,a=p.rng.uniform(-19.,19.))
        w,d = p.rng.uniform(.106,.31), p.rng.uniform(.054,.167)
        nodes = []
        for j in range(13):
            a=tau*j/13
            k=p.rng.uniform(.53,1.12)
            nodes.append((w*k*cos(a),d*k*sin(a),.0014+i*.00009))
        for j in range(13):
            g.face('GroveWetFlags',[(0.,0.,nodes[j][2]),nodes[j-1],nodes[j]],.828)


def shell(g):
    """A re-set conch, its damaged lobes edged in remnants of gilt beading."""
    from mason import cross, minus
    count = 11
    def vertex(s, t, back=False):
        angle = (s-.5)*2.788
        flute = (.5-.5*cos(tau*count*s))**.72
        nick = .184 if .726<s<.794 else .078 if .098<s<.133 else 0.
        reach = (.95+.052*flute-nick)*t
        x = 1.49*sin(angle)*reach
        z = 1.002+2.041*cos(angle)*reach
        y = -.117 if back else (.376-.181*sin(pi*t)+.095*flute*reach+
                                 .117*sin(angle)**2*reach)
        return (x,y,z)
    def nrm(s,t):
        du = minus(vertex(s+.00012,t),vertex(s-.00012,t))
        dv = minus(vertex(s,t+.00012),vertex(s,t-.00012))
        return unit(cross(dv,du))
    m = count*6
    rings = (.075,.219,.402,.613,.785,.92,.979,1.)
    for i in range(m):
        l,r = i/m,(i+1)/m
        for j,(a,b) in enumerate(zip(rings,rings[1:])):
            uv = ((l,a),(l,b),(r,b),(r,a))
            points = [vertex(*q) for q in uv]
            gold = j==5 and i not in (5,6,7,16,18,27,31,32,49,50,51,52)
            mat = 'BronzeEdge' if gold else 'FadedStep'
            g.face(mat,points,.89 if gold else .834-.201*(i%6 in (0,5)),
                   normal=[nrm(*q) for q in uv],
                   detail=[(x,z) for x,y,z in points])
        # Solid returns are visible on walking around into the back chamber.
        g.face('FadedStep',[vertex(l,1.),vertex(l,1.,True),vertex(r,1.,True),
                            vertex(r,1.)],.754)
        g.face('TideSeaCut',[vertex(r,.075,True),vertex(r,1.,True),
                             vertex(l,1.,True),vertex(l,.075,True)],.814)
        if i%6==3 and i!=51:
            x,y,z = vertex(l,.953)
            g.rod('Gilt',(x,y-.022,z),(x,y+.043,z),.029,n=7,end=.686)
    for s in (0.,1.):
        for a,b in zip(rings,rings[1:]):
            edge=[vertex(s,a),vertex(s,a,True),vertex(s,b,True),vertex(s,b)]
            g.face('TideSeaCut',edge if s==0. else edge[::-1],.77)


def mouth(g):
    """A hammered sunburst and an open, verdigris-lined bronze outlet."""
    z=1.156
    def cone(mat,y,t,r,v,n=24):
        g.rod(mat,(0.,y,z),(0.,t,z),r,n=n,end=v/r)
    cone('UmberBronze',.078,.437,.49,.49)
    cone('GroveVerdigris',.43,.491,.471,.406)
    cone('UmberBronze',.483,.565,.343,.328)
    for i in range(16):
        t = tau*i/16
        a = (.238*cos(t),.537,z+.238*sin(t))
        b = (.422*cos(t),.495,z+.422*sin(t))
        g.beam('BronzeEdge' if i%3 else 'Bronze',a,b,.056,.043,c=.873,end=.42)
        g.rod('Gilt',b,(b[0],.529,b[2]),.025,n=6,end=.68)
    cone('BronzeEdge',.542,.602,.265,.232)
    cone('UmberBronze',.598,.709,.229,.141)
    cone('GroveVerdigris',.7,.958,.139,.148)
    cone('BronzeEdge',.93,.993,.168,.154)
    cone('Black',.985,.999,.112,.116)


def watercourse(p, jet, x, y):
    # Small waves intentionally intersect, with no sea-scale wind or foam.
    for i,r in enumerate((.126,.226,.332,.473,.64,.861,.997)):
        for a in range(36):
            if (a+5*i)%13==0 or (a+7*i)%11<2:
                continue
            pts = []
            for j,d in ((a,0.),(a,.016),(a+1,.016),(a+1,0.)):
                angle = j*tau/36
                h = r+d+.009*cos(5.*angle-.717*i)
                pts.append((x+h*cos(angle),y+h*sin(angle),WATER+.013+.001*i))
            jet.face('Jet',pts,.872-.049*i)
    for i in range(29):
        a = tau*i/29.
        r = .076+.121*(i%7)/6
        h = .036+.19*((i+3)%11)/11.
        jet.rod('Jet',(x+.64*r*cos(a),y+.64*r*sin(a),WATER-.017),
                (x+r*cos(a),y+r*sin(a),WATER+h),.012,n=4,end=.241)
        if i%3==0:
            p.round('Liquid',x+r*cos(a),y+r*sin(a),WATER+h+.052,.012,.027,5)


def fountain(p, q, jets):
    x,y = CENTRE
    g = p.sub(x-.447,y,a=90.)
    proxy = q.sub(x-.447,y,a=90.)
    spray = jets.sub(x-.447,y,a=90.)
    proxy.box('Collision',0.,0.,-.275,3.02,1.57,.821)
    proxy.box('Collision',0.,.114,.523,2.77,.944,1.733)
    proxy.box('Collision',0.,.096,2.209,1.89,.878,.798)
    proxy.box('Collision',0.,.634,.893,.44,.794,.506)
    g.box('TideMossFace',0.,0.,-.323,3.016,1.561,.467,.051,.764,chip=.9)
    g.box('TideSeaCut',0.,0.,.108,2.951,1.416,.228,.034,c=.695,chip=.74)
    g.box('Cipollino',0.,0.,.32,2.827,1.362,.253,.023,c=.711,chip=.68)
    g.box('UmberBronze',0.,0.,.356,2.852,1.377,.058,.007,c=.787)
    g.box('GroveVaultAshlar02',0.,0.,.54,2.437,.754,.713,.056,c=.829,chip=.77)
    g.box('Porphyry',0.,0.,.578,2.514,.784,.262,.023,c=.728)
    g.box('Limestone',0.,-.306,.757,1.318,.426,1.907,.034,c=.844,chip=.72)
    g.box('TideSeaCut',0.,-.384,2.551,.846,.332,.274,.011,c=.727)
    for side in (-1.,1.):
        g.box('Giallo',side*1.065,.32,.531,.114,.19,.681,.014,c=.727)
        g.rod('GroveVerdigris',(side*.87,-.347,.93),(side*.511,-.307,2.249),
              .045,c=.855,n=7)
        for i in range(4):
            u = side*(.309+i*.226)
            g.rod('BronzeEdge',(u,.374,.713),(u,.431,.713),.057,n=6,end=.581)
    shell(g)
    mouth(g)
    for k in (-1,0,1):
        def flow(u):
            return (.029*k*(1.+2.*u)+.016*sin(12.*u+k)*u,
                    .984+u*(.917+.086*k),1.155-1.347*u*u)
        for j in range(15):
            a,b = flow(j/15.),flow((j+1)/15.)
            if not k:
                g.rod('Liquid',a,b,.044-.023*j/15.,c=.982,n=8,end=.991)
            spray.rod('Jet',a,b,.026 if k else .076-.041*j/15.,n=7,end=.943)
    watercourse(g,spray,0.,1.881)
    # The old feed elbow remains behind the reused stone, set in its own plinth.
    g.drum('TideSeaCut',0.,-.742,-.265,.408,.397,12,c=.873,b=.027)
    g.lathe('GroveVerdigris',0.,-.742,.101,
            [(0.,.302),(.173,.267),(.217,.159),(.909,.158),(.986,.114)],14)
    for z in (.407,.886):
        g.drum('UmberBronze',0.,-.742,z,.182,.061,14,b=.011)
    g.rod('GroveVerdigris',(0.,-.742,1.003),(0.,-.482,1.155),.163,n=14)
    proxy.box('Collision',0.,-.794,-.261,.547,.466,1.415)


def lightshaft(g, w, d, dx, dy, power):
    """Feathered sheets through the slats, tied to atmospheric sunlight.

    Emission falls at the edge and disperses into the mist above the water.
    All sheets share one non-Nanite, non-shadow-casting piece.
    """
    for j in (-1,0,1):
        oy = .507*d*j
        for transverse in (False,True):
            for i in range(6):
                for k in range(4):
                    pts,colors = [],[]
                    for a,b in ((i,k),(i+1,k),(i+1,k+1),(i,k+1)):
                        u,v = a/3-1.,b/4.
                        width = 1.+.493*v
                        x = dx*v+(.161 if transverse else .708)*w*u*width
                        y = dy*v+oy+(.247 if transverse else .054)*d*u*width
                        pts.append((x,y,4.143-4.298*v))
                        edge = (1.-u*u)**1.39
                        colors.append(shade((.98-.828*v*v)*edge*power))
                    g.face(RAY,pts,colors)
    for i in range(111):
        t = g.rng.uniform(.022,.93)
        x = t*dx+g.rng.uniform(-.719,.719)*w
        y = t*dy+g.rng.uniform(-.82,.82)*d
        z = 4.143-4.298*t
        r = g.rng.uniform(.002,.008)
        g.face('HighGlass',[(x-r,y,z-r),(x,y-r,z+r),(x+r,y+r,z)],.752)


def vents(p, rays):
    for (i,j),k in VENTS.items():
        u,v = X[i+1]-X[i],Y[j+1]-Y[j]
        x,y = X[i]+u*.5,Y[j]+v*.5
        w,d = u*k*.5,v*k*.5
        g = p.sub(x,y)
        for side in (-1.,1.):
            g.box('HoneyLime',side*w,0.,4.096,.132,2*d+.112,.513,.016,c=.71)
            g.box('HoneyLime',0.,side*d,4.096,2*w-.132,.132,.513,.016,c=.76)
            g.box('Giallo',side*w,0.,4.018,.221,2*d+.224,.137,.013,c=.8)
            g.box('Giallo',0.,side*d,4.018,2*w-.221,.221,.137,.013,c=.844)
            g.box('UmberBronze',0.,side*.251*d,4.227,2*w,.041,.07,.007,c=.867)
        g.box('HighGlass',0.,0.,4.566,2*w,2*d,.034,c=.969)
        g.box('UmberBronze',-.365*w,0.,4.239,.051,2*d,.082,.006,c=.837)
        # The second aperture lights the flooded corner behind the return path.
        if i:
            lightshaft(rays.sub(x,y),w,d,-3.118,-.461,1.)
            sw.lamp(g.pt(-.214,-.117,3.754),'HouseSky',377,554,6090)
            sw.lamp(g.pt(-2.656,-.343,.569),'SkyFill',119,427,7000)
        else:
            lightshaft(rays.sub(x,y),w,d,1.071,2.09,.761)
            sw.lamp(g.pt(.073,.171,3.792),'HouseSky',224,499,6710)
            sw.lamp(g.pt(.982,1.817,.493),'SkyFill',86,423,7280)


def lamp(p):
    # Bronze saucer suspended from its own three chains. The point light
    # sits above the wick, clear of the shell casting the shadows.
    p.drum('UmberBronze',0.,0.,1.728,.131,.104,11,b=.017)
    p.rod('UmberBronze',(0.,0.,.826),(0.,0.,1.768),.014,n=6)
    p.drum('BronzeEdge',0.,0.,.787,.054,.089,9,b=.011)
    p.lathe('GroveVerdigris',0.,0.,0.,[(0.,.051),(.034,.076),(.071,.118),
             (.092,.196),(.141,.222),(.161,.216),(.159,.18),(.111,.139)],16)
    p.ring('BronzeEdge',0.,0.,.132,.218,.012,16,5)
    p.drum('GroveOilGlass',0.,0.,.112,.134,.043,14)
    p.lathe('GroveOilGlass',0.,0.,-.072,
            [(0.,.029),(.014,.06),(.091,.109),(.147,.107)],12,c=.857)
    p.drum('UmberBronze',0.,0.,-.092,.042,.049,9,b=.008)
    for i in range(3):
        g = p.sub(a=120.*i)
        g.rod('BronzeEdge',(0.,.03,-.077),(0.,.112,.042),.009,n=5)
        g.rod('UmberBronze',(0.,.202,.136),(0.,.034,.808),.009,n=5)
        g.rod('BronzeEdge',(0.,.189,.118),(0.,.223,.172),.022,n=6)
        g.lathe('GroveHoneyWick',0.,.108,.145,
                [(0.,.014),(.031,.026),(.053,.015),(.09,.002)],7)
    p.lathe('GroveHoneyWick',0.,0.,.151,[(0.,.026),(.042,.045),(.081,.031),
            (.149,.004)],9)


def lighting(p, pieces):
    hanger = Frame(sw.Piece('FH_ReservoirLamp'))
    lamp(hanger)
    name = hanger.mesh.save(auto=False)
    pieces.append(name)
    for i,j,lumens in ((0,0,122),(2,0,132),(1,1,89),
                       (2,2,144),(3,2,89),(4,2,126),(3,3,127),(4,0,57)):
        x,y = (X[i]+X[i+1])*.5,(Y[j]+Y[j+1])*.5
        p.instance(name,x,y,2.729,a=67*i+53*j)
        sw.lamp(p.pt(x,y,3.051),'Oil',lumens,549,2260+60*i)


def sounding(p):
    # The old scarlet line passes the former maximum on this battered staff.
    g = p.sub(-37.55,329.58,a=-90.)
    g.box('GroveVerdigris',0.,.297,.398,.135,.026,1.41,.004,c=.839)
    for i in range(17):
        z = .444+i*.081
        large = i%4==3
        g.box('BronzeEdge' if large else 'FadedStep',-.011 if large else -.029,
              .314,z,.091 if large else .05,.012,.018 if large else .009,
              c=.811 if large else .628)
    for z in (.431,.689,1.751):
        g.rod('UmberBronze',(0.,.245,z),(0.,.338,z),.021,.912,n=7,end=.816)


def fallen(p, q):
    """Spolia settling into the shallows beyond the western walking loop."""
    f = p.sub(-43.887,332.14,a=29.)
    proxy = q.sub(-43.887,332.14,a=29.)
    # One end of the fallen shaft still carries its collar and leaf basket.
    f.rod('Cipollino',(-1.247,-.142,.103),(.476,-.142,.171),.321,.667,16,end=1.106)
    f.rod('TideMossFace',(-1.354,-.142,.099),(-1.101,-.142,.109),.33,.72,16)
    for x,r in ((.338,.382),(.414,.394)):
        f.rod('FadedStep',(x,-.142,.167),(x+.053,-.142,.167),r,.774,16)
    f.rod('TideSeaCut',(.462,-.142,.171),(.945,-.142,.18),.354,.758,12,end=1.39)
    for i in range(7):
        t = pi*i/6.
        f.beam('Limestone',(.512,-.142+.357*cos(t),.175+.357*sin(t)),
               (.873,-.142+.481*cos(t),.176+.481*sin(t)),.101,.068,c=.675,end=1.641)
    f.box('TideSeaCut',1.001,-.142,-.267,.203,1.02,.966,.035,.71,chip=1.18)
    f.box('TideMossFace',1.111,-.142,-.252,.081,.926,.848,.021,c=.782)
    proxy.box('Collision',-.4,-.142,-.249,1.926,.643,.717)
    proxy.box('Collision',.843,-.142,-.251,.612,.949,.904)
    # A second fragment in the outer pool has lost an entire course.
    g = p.sub(-24.262,324.419,a=13.)
    g.box('TideMossFace',0.,0.,-.279,1.647,1.459,.464,.033,c=.73,chip=.847)
    g.box('TideSeaCut',0.,0.,.168,1.391,1.225,.219,.033,c=.778,chip=1.12)
    g.lathe('TideLimestone',0.,0.,.374,[(0.,.534),(.081,.573),(.122,.531),
              (.154,.457),(.193,.412),(.291,.384)],15,.718)
    g.lathe('Proconnesian',0.,0.,.651,[(0.,.383),(.168,.366),(.191,.309)],
            11,.641,warp=.039)
    q.box('Collision',-24.262,324.419,-.267,1.608,1.437,.655)
    q.drum('Collision',-24.262,324.419,.374,.511,.473,8,top=.351,smooth=False)


def gravel(f, x, y, r):
    # Slivers and brick chips are always below the walking step height.
    for i in range(19):
        a = f.rng.uniform(0.,tau)
        d = r*f.rng.uniform(.34,1.)
        h = f.rng.uniform(.107,.224)
        chip = f.sub(x+d*cos(a),y+d*sin(a),-.238,a=i*127.)
        chip.lathe('TideMossFace' if i%3==0 else 'TideSeaCut',0.,0.,0.,
                   [(0.,h),(.081,h*.787),(h*.836,h*.479)],
                   n=5,c=.651,smooth=False,warp=.24)


def service(p, q):
    """An abandoned windlass beside the southern way. No game interaction."""
    f = p.sub(-31.17,336.763,a=90.)
    proxy = q.sub(-31.17,336.763,a=90.)
    proxy.box('Collision',0.,.261,-.076,2.112,1.739,1.558)
    proxy.box('Collision',0.,1.44,-.223,.491,.527,1.633)
    for side in (-1.,1.):
        x = side*.76
        f.box('TideLimestone',x,.102,-.064,.39,1.676,.22,.022,c=.717,chip=.683)
        f.beam('OakRed',(x,-.528,.128),(x,1.447,1.383),.157,.129,c=.652)
        f.beam('PeelWood',(x,.826,.123),(x,1.331,1.361),.132,.193,c=.743)
        for y in (-.522,.796):
            f.box('GroveVerdigris',x,y,.132,.218,.231,.181,.014,c=.723)
        f.rod('GroveVerdigris',(x-.128,1.374,1.343),(x+.128,1.374,1.343),
              .171,.885,n=12)
        f.rod('UmberBronze',(x-.19,1.374,1.343),(x+.19,1.374,1.343),
              .079,.775,n=12)
        f.rod('OakRed',(x*.718-.046,1.374,1.343),(x*.718+.046,1.374,1.343),
              .216,.742,n=12)
    f.rod('OakTar',(-.654,1.374,1.343),(.654,1.374,1.343),.126,.957,n=12)
    for i in range(12):
        x = -.249+.041*i
        f.rod('Rope',(x,1.374,1.343),(x+.033,1.374,1.343),.15,.842,n=10)
    f.rod('Rope',(.016,1.511,1.341),(.016,1.526,.436),.021,.847,n=7)
    for side in (-1.,1.):
        f.rod('UmberBronze',(.016,1.526,.46),(side*.219,1.526,.243),.013,.884,n=6)
    f.lathe('PeelWood',0.,1.526,-.183,[(0.,.167),(.454,.223),(.454,.198),
            (.054,.15)],12,.72,smooth=False)
    for z,r in ((.162,.215),(.239,.228)):
        f.drum('UmberBronze',0.,1.526,z,r,.022,12,b=.004)
    f.drum('Water',0.,1.526,.033,.184,.013,12,c=.54)
    for i in range(4):
        f.ring('Rope',.29+.026*sin(i),-.48,.027+i*.03,.241-.011*i,.021,
               15,5,c=.769)
    # Broken handle alongside the rope, leaving its empty axle visible.
    f.beam('OakRed',(-.591,-.384,.059),(-.012,-.527,.05),.077,.087,c=.694)
    f.rod('GroveVerdigris',(-.591,-.384,.058),(-.591,-.223,.064),.036,.734,n=8)
    # Warm pool on the service sill gives a reverse landmark on leaving.
    f.box('TideSeaCut',-.751,-.912,-.017,.327,.387,.192,.019,c=.741)
    g = f.sub(-.751,-.912,.175)
    g.drum('UmberBronze',0.,0.,0.,.109,.079,10,b=.009)
    g.drum('GroveOilGlass',0.,0.,.074,.076,.122,10,b=.012)
    g.lathe('GroveHoneyWick',0.,0.,.187,
            [(0.,.023),(.031,.033),(.092,.004)],8)
    sw.lamp(g.pt(.138,-.12,.308),'Oil',63,271,2170)


def remains(p,q):
    sounding(p)
    service(p,q)
    fallen(p,q)
    for x,y,r in ((-43.86,332.19,1.536),(-42.56,333.28,.776),
                  (-24.276,324.28,1.31),(-24.086,325.29,1.066),
                  (-35.73,336.4,1.75),(-44.69,325.91,1.04)):
        gravel(p,x,y,r)


def build(world):
    names = []
    def scene(part, **flags):
        return Frame(sw.Piece('FH_Reservoir'+part,**flags), z=DECK)

    # The existing daylight, glass and vertex-colour controls suffice for
    # a fading shaft. This is a tint only. It loads no additional textures.
    sw.finish(RAY,0xb0b9bf,.982,both=True,thin=True,opacity=.019,
              glow=[1.076,1.473,1.828],sunGlass=True)
    world['materials'][RAY] = sw.surfaces[RAY]
    shell = scene('Body',mode='Proxy')
    masonry = scene('Vaults')
    floors = scene('Crossings')
    antique = scene('Spring')
    pool = scene('Water',nanite=False,cast=False,df=False)
    jets = scene('Spray',nanite=False,cast=False,df=False)
    light = scene('Shafts',nanite=False,cast=False,df=False)
    vaults(masonry,shell)
    supports(masonry,shell,names)
    shoal(pool,shell)
    for extent in WALKS:
        landing(floors,shell,extent)
    crossing(floors,shell)
    wear(floors)
    fountain(antique,shell,jets)
    remains(antique,shell)
    vents(masonry,light)
    lighting(masonry,names)
    for part in (masonry,floors,antique,pool,jets,light,shell):
        names.append(part.mesh.save())
    return dict(deck=DECK,bed=DECK+BED,water=DECK+WATER,walks=PATHS,
                bays=(len(X)-1)*(len(Y)-1),shafts=(len(X)-2)*(len(Y)-2),
                springs=[(round(CENTRE[0]-.447,3),CENTRE[1],DECK)],meshes=names)

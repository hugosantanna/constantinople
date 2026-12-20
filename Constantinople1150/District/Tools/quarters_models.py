"""Instanced exterior architecture for the slopes beyond the walk.

Bodies, eaves and ridge use the same local geometry for the Unreal piece
and the exported survey. Local +Y is the street. Keep every canopy, leaf
and fitting inside the planner's 10.5 x 8.8 metre development envelope.
"""
from math import cos, dist, sin, pi
from functools import lru_cache

from mason import Frame, Piece, cross, dot, minus, shade, unit
from quarters_plan import DOORS
import district_surfaces as local
from quarters_palette import PANS, WALLS


@lru_cache(None)
def style(levels, k):
    ground = ('Rubble','OldBrick','Battered','Blocks','PaleBrick','Rubble','OldBrick','Battered')
    # Different grades of household favour different amounts of brick,
    # salvaged stone and plaster. This is an art choice.
    wash = WALLS[(5*levels+3*k) % len(WALLS)]
    base = ground[k] if levels > 1 or k in (2,6) else wash
    upper = 'PaleBrick' if k == 1 else wash
    cover = PANS[(k+levels*3) % len(PANS)]
    eave = 3.37+(levels-1)*2.92+.14*((k*5)%4)
    kind = ('gable','hip','offset','hip','cross','gable','hip','offset')[k]
    width, depth = 4.93, 3.92
    corners = ((-width,-depth,eave),(width,-depth,eave),
               (width,depth,eave),(-width,depth,eave))
    ridge_y = -.52 if kind == 'offset' else 0.
    ridge_x = 1.38+.29*(k%3) if kind == 'hip' else width
    peak = eave+1.23+.17*((k+levels)%4)
    ridge = ((-ridge_x,ridge_y,peak), (ridge_x,ridge_y,peak))
    if kind == 'cross':
        ridge = ((0.,-depth,peak),(0.,depth,peak))
    return base, upper, cover, kind, corners, ridge


def slope(p, cover, points, near):
    """Orient the twelve tile channels to the gutter, including cross roofs."""
    a,b,c = points[:3]
    u = unit(minus(b,a))
    v = unit(cross(cross(u,minus(c,a)),u))
    step = dist(a,b)/max(1,round(dist(a,b)/.35))
    uv = [(dot(minus(t,a),u)/(12.*step),-.005-dot(minus(t,a),v)/4.2) for t in points]
    p.face(cover,points,.914,uv)
    if near:
        p.face('Panel',[(x,y,z-.073) for x,y,z in points[::-1]],.552)
        fascia(p,a,b)


def fascia(p,a,b):
    def low(t,h):
        return (t[0],t[1],t[2]-h)
    # Abut the two profiles at exactly one edge. The large tiled surface
    # never shares a plane with a wide beam when the roof pitch changes.
    p.face('Cedar',[low(a,.197),low(b,.197),low(b,.073),low(a,.073)],.71,
           uv=[(x/.48,y/1.81) for x,y in ((0.,0.),(0.,dist(a,b)),(.124,dist(a,b)),(.124,0.))])
    p.face('Panel',[low(a,.073),low(b,.073),b,a],.844)


def roof(p, shell, levels, k, near):
    # Keep the original 4.2 m field of pan and cover tiles, following
    # slope for both front and rear. Terminal masonry meets the soffit.
    from dwellings import ridge_line
    _, _, cover, kind, corners, crest = style(levels, k)
    a,b,c,d = corners
    u,v = crest
    height = a[2]
    rise = u[2]-height
    if kind == 'hip':
        surfaces = ((a,b,v,u), (b,c,v), (c,d,u,v), (d,a,u))
    elif kind == 'cross':
        surfaces = ((b,c,v,u), (d,a,u,v))
        for s in (-1,1):
            p.profile(shell, [(-4.5,height-.088), (4.5,height-.088),
                              (4.5,height+rise*.43/4.93-.028), (0.,height+rise-.029),
                              (-4.5,height+rise*.43/4.93-.028)], s*3.362, .276, .83)
    else:
        surfaces = ((a,b,v,u), (c,d,u,v))
        for s in (-1,1):
            q = p.sub(a=-90.*s)
            q.profile(shell, [(-3.5,height-.088), (3.5,height-.088),
                              (3.5,height+rise*.42/(3.92+s*u[1])-.028),
                              (-s*u[1],height+rise-.028),
                              (-3.5,height+rise*.42/(3.92-s*u[1])-.028)], 4.37, .26, .79)
    for points in surfaces:
        slope(p,cover,points,near)
    if near:
        p.box('Wood', 0,0,height-.187, 9.63,7.63,.153, c=.56)
        ridge_line(p, u, v, True)
        if kind == 'hip':
            for i, point in enumerate(corners):
                p.rod('RoofClay',point,u if i in (0,3) else v,.083,n=6,c=.721)
        else:
            for q,r in ((a,b),(b,c),(c,d),(d,a)):
                if kind == 'cross' and q[1] == r[1] or kind != 'cross' and q[0] == r[0]:
                    peak = min(crest, key=lambda pt: (pt[0]-q[0])**2+(pt[1]-q[1])**2)
                    fascia(p,q,peak)
                    fascia(p,peak,r)
    else:
        p.box('Wood',0,0,height-.134,9.83,7.8,.129,c=.55,omit=(5,))


def panel(p, name, x, y, z, width, height, colour):
    """Single outward-facing patch, e.g. a panel inside a timber casing."""
    l,r = x-width*.5, x+width*.5
    p.face(name, [(l,y,z),(l,y,z+height),(r,y,z+height),(r,y,z)], colour)


def door(p, k, near):
    x = DOORS[k]
    w = (1.22,1.71,1.03,1.44)[k%4]
    h = 2.16 if k%2 else 2.02
    panel(p, 'OldDoor' if k%2 else 'Char', x, .018, -.1, w, h+.1, .56)
    if not near:
        return
    p.box('Bedrock',x,.409,-1.17,w+.55,.923,1.215,c=.652)
    p.box('Limestone' if k%3 else 'Cedar',x,.054,h,w+.6,.292,.207,c=.926,grain=1)
    for s in (-1,1):
        p.box('Blocks' if k%2 else 'Wood',x+s*(w*.5+.064),.01,.041,.14,.222,h-.039,c=.748)
    if k in (0,1,3,6):
        r = w*.53
        p.arch('OldBrick',x,.046,h+.2,r,.178,.161,c=.93,n=9,rise=.47)
        for j in range(3):
            p.arch('Limestone',x,.137,h+.2,r-.022,.066,.207,n=1,start=24+j*60,span=12,rise=.46)


def house(p, levels, k, near, lot=None):
    base, upper, _, _, edge, _ = style(levels,k)
    if lot is not None:
        base,upper=local.wall(lot,base,upper)
    top = edge[0][2]
    rim = 3.26 if levels > 1 else top-.088
    p.box(base,0,0,-2.49,9.,7.,rim+2.49,c=.866,omit=(4,5))
    if levels > 1:
        p.box(upper,0,0,rim,9.,7.,top-rim-.088,c=.934,omit=(4,5))
        if near:
            p.box('Wood' if k%2 else 'Bedrock',0,0,rim-.126,9.211,7.211,.219,c=.766)
    door(p.sub(y=3.5),k,near)
    for side in range(4):
        q = p.sub(a=side*90).sub(y=4.5 if side%2 else 3.5)
        if not side:
            for x in (-2.31,.0,2.31):
                if abs(x-DOORS[k]) > 1.71:
                    panel(q,'Dark',x,.024,1.32,.648,.824,.67)
        elif k%3 == 1 or side == 2:
            panel(q,'Char',1.12,.016,1.56,.676,.682,.49)
        for level in range(1,levels):
            count = 2 if side else (4 if k in (1,4,7) else 3)
            for j in range(count):
                x = (j-(count-1)*.5)*(2.02 if count==4 else 2.67)
                z = rim+(level-1)*2.92+.796
                panel(q,'Dark',x,.017,z,1.018,1.249,.864)
                if near:
                    q.box('Wood',x,.039,z-.083,1.33,.296,.122,c=.738,grain=1)
                    if k in (1,4) and side == 0:
                        q.arch('PaleBrick',x,.044,z+1.211,.51,.138,.152,n=7,rise=.311,c=.852)
                    elif (k+j+level+side)%3:
                        shade_key = ('Shutter','Cedar','Wood')[(k+side+level)%3]
                        panel(q,shade_key,x-.57,.089,z+.047,.419,1.164,.87)
                        panel(q,shade_key,x+.515,.089,z+.047,.44,1.164,.79)
    roof(p,upper if levels > 1 else base,levels,k,near)


def verge(p, k):
    """Small planted bays or a cloth shade below the return windows."""
    side = 1 if DOORS[k]<0 else -1
    q = p.sub(side*2.624,3.5)
    if k in (0,2,4,6):
        # Weathered rubble in front of a short strip of herbs. The
        # projection stops inside the lot and misses the step at either end.
        q.box('Rubble',0,.382,-1.24,2.789,.744,1.791,c=.712,omit=(2,4))
        q.box('Bedrock',0,.697,.553,2.843,.165,.112,c=.834)
        q.box('Char',0,.401,.553,2.57,.406,.043,c=.571)
        rng = p.rng
        for j in range(38):
            x = rng.uniform(-1.176,1.176)
            y = rng.uniform(.244,.602)
            radius = rng.uniform(.102,.222)
            angle = j*2.39996
            u,v = radius*cos(angle),radius*sin(angle)
            h = rng.uniform(.19,.586)
            points = [(x-u,y-v,.554),(x+u,y+v,.554),
                      (x+u-.17*v,y+v+.17*u,.554+h),(x-u-.17*v,y-v+.17*u,.554+h)]
            uv = [(.057,.954),(.292,.954),(.292,.583),(.057,.583)]
            q.face('Garden_shrub_sorrel_01',points,[shade(.65),shade(.65),shade(.947),shade(.917)],
                   uv,normal=(.163,.423,.891))
    else:
        # A little linen awning drawn over a counter. Dip the selvage
        # between the stays and allow a hanging front edge.
        pigments = ((97,141,147,255),(138,79,61,255),(181,158,102,255),(91,119,78,255))
        tint = pigments[k//2]
        for s in (-1,1):
            q.beam('Wood',(s*1.218,.03,1.996),(s*1.218,.739,2.469),.094,.094,c=.755)
        q.box('Cedar',0,.337,1.037,2.618,.75,.114,c=.849,grain=1)
        for s in (-1,1):
            q.box('Wood',s*1.079,.554,-1.24,.123,.136,2.287,c=.829)
        def fold(i):
            t = i/8.
            x = (t-.5)*2.775
            z = 2.52-.153*sin(pi*t)
            return (x,.009,2.961),(x,.773,z),(x,.821,z-.183)
        for i in range(8):
            a,b,c = fold(i)
            r,s,t = fold(i+1)
            q.face('Linen',[a,r,s,b],tint)
            q.face('Linen',[b,s,t,c],tint)


def closework(p, levels, k):
    """Secondary fittings cull together. The closed shell remains in place."""
    from rooflines import crack
    verge(p,k)
    q = p.sub(y=3.5)
    x = DOORS[k]
    for z in (.42,1.68):
        q.box('Iron',x,.046,z,.92,.052,.068,c=.8)
    q.rod('Iron',(x+.22,.015,1.114),(x+.22,.14,1.114),.043,n=7)
    for j in range(8):
        def pull(t):
            return (x+.22+.073*cos(t*pi*.25), .115, 1.048+.073*sin(t*pi*.25))
        q.rod('Iron',pull(j),pull(j+1),.011,n=4)
    for a,b in ((-4.49,x-1.06),(x+1.06,4.49)):
        if b-a < .71:
            continue
        q.box('Rubble',(a+b)*.5,.028,-.894,b-a,.107,1.209,c=.704)
        for j in range(1+int((b-a)/1.26)):
            x1 = a+(b-a)*(j+.5)/(1+int((b-a)/1.26))
            q.box('Bedrock' if j%3 else 'PaleBrick',x1,.025,.31,
                  (b-a)/(1+int((b-a)/1.26))-.021,.138,.174,c=.721)
    crack(q,-3.557,2.142,.715,1)
    for xw in (-2.31,.0,2.31):
        if abs(xw-x) > 1.71:
            for t in (-1,0,1):
                q.rod('Iron',(xw+.168*t,.086,1.292),(xw+.168*t,.086,2.191),.023,n=5)
            q.box('Limestone',xw,.072,1.221,.94,.238,.126,c=.76)
    if k in (2,4,7):
        # A shaded loading door, with paired stanchions under the hood.
        q.beam('Panel',(x,-.04,2.76),(x,.763,2.464),2.18,.099,c=.814)
        for s in (-1,1):
            q.beam('Wood',(x+.917*s,0.,2.243),(x+.917*s,.717,2.399),.091,.11)
    if levels == 1:
        return
    count = 4 if k in (1,4,7) else 3
    for j in range(count):
        u = (j-(count-1)*.5)*(2.02 if count==4 else 2.67)
        for t in (-1,0,1):
            q.box('Wood',u+.261*t,.061,4.061,.049,.069,1.252,c=.841)
        if k%3:
            q.box('Cedar',u,.131,5.321,1.214,.147,.095,c=.77,grain=1)
    if k in (0,3,5):
        # A short projecting upper gallery with braces and a timber rail.
        q.box('Panel',0,.329,3.283,3.905,.815,.104,c=.814)
        q.box('Cedar',0,.686,4.153,3.924,.11,.102,c=.801,grain=1)
        for j in range(6):
            u = (j-2.5)*.743
            q.box('Wood',u,.688,3.387,.089,.091,.813,c=.623)
            if j%2 == 0:
                q.beam('Wood',(u,-.096,2.802),(u,.641,3.278),.116,.143,c=.831)
    if k in (1,2,6):
        q.box('Cedar',3.892,.087,3.22,.142,.208,2.814,c=.719)
        q.beam('Cedar',(3.873,.089,4.934),(3.106,.089,6.026),.142,.169,c=.718)


def tree(p, narrow, near):
    """Reduced crowns with the same cutout sprays as the original slope."""
    rng = p.rng
    height = rng.uniform(7.4,10.) if narrow else rng.uniform(4.5,5.9)
    radius = .78 if narrow else 1.64
    material = 'GreenSpray' if narrow else 'Garden_tree_small_02_leaves'
    p.rod('Stem',(0,0,-1.45),(.13,.091,height*.832),.16,n=5,c=.764,end=.384)
    count = (106 if narrow else 112) if near else 25
    for j in range(count):
        t = (j+.5)/count
        phi = j*2.39996
        u,v = cos(phi),sin(phi)
        scale = radius*(1-t**(2.53 if narrow else 3.17))**.7
        z = height*((.18 if narrow else .392)+(.74 if narrow else .461)*t)
        reach = scale*rng.uniform(.35,.786)
        breadth = (.348 if narrow else .647)*rng.uniform(.71,1.15)
        x,y = u*reach,v*reach
        h = rng.uniform(.72,1.36)
        if near and j%13 == 0:
            p.rod('Stem',(.09,.063,z-.724),(x,y,z),.058,n=4,end=.34)
        pairs = ((-1,0),(1,0),(1,1),(-1,1))
        points = [(x-v*breadth*a+.25*u*b,y+u*breadth*a+.25*v*b,z+h*b) for a,b in pairs]
        uv = [(.132+.101*a,.447-.416*b) if narrow else (.248+.232*a,.551-.515*b)
              for a,b in pairs]
        p.face(material,points,[shade(.68+.29*b) for a,b in pairs],uv,
               normal=[unit((u-a*v*.459,v+a*u*.459,.319+.461*b)) for a,b in pairs])


def garden(p, k, near):
    if k%2:
        tree(p.sub(-2.12,-.681),True,near)
        tree(p.sub(1.813,1.125),False,near)
    else:
        tree(p.sub(-1.881,.835),False,near)
        tree(p.sub(1.943,-.824),k == 2,near)
    if k == 3:
        return
    for x,w in ((-3.,3.471),(3.,3.471)):
        p.box('Rubble',x,3.29,-1.265,w,.378,2.465,c=.813)
        if near:
            p.box('Limestone',x,3.29,1.198,w+.051,.463,.149,c=.82)
    p.box('Battered',-4.51,0,-1.22,.401,6.257,2.716,c=.77)
    if near and k == 1:
        p.drum('Rubble',.192,-2.117,-1.17,.871,1.953,n=12,c=.761)
        p.ring('Bedrock',.192,-2.117,.801,.756,.133,12,5)
        p.drum('Dark',.192,-2.117,.774,.62,.034,n=12)


def suffix(lot):
    return local.variant(lot).capitalize()+str(lot.levels)+str(lot.seed%8)


def woodwork(piece, key):
    if key:
        override={'Wood':local.name('Timber',key),'Linen':local.name('Cloth',key)}
        piece.surfaces={override.get(k,k):v for k,v in piece.surfaces.items()}


def identifier(lot):
    if lot.levels:
        return ('QuarterHome' if lot.near else 'QuarterHill')+suffix(lot)
    return ('QuarterCourt' if lot.near else 'QuarterGrove')+str(lot.seed%4)


def create(lot):
    name = identifier(lot)
    p = Frame(Piece(name,df=False))
    if lot.levels:
        house(p,lot.levels,lot.seed%8,lot.near,lot)
        woodwork(p.mesh,local.variant(lot))
        if lot.near:
            fittings = Frame(Piece('QuarterJoinery'+suffix(lot),df=False))
            closework(fittings,lot.levels,lot.seed%8)
            woodwork(fittings.mesh,local.variant(lot))
            fittings.mesh.save(False)
    else:
        garden(p,lot.seed%4,lot.near)
    p.mesh.save(False)

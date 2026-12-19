"""Scenic analogue of the first three towers of Manuel's single line.

Dimensions are in metres relative to ORIGIN, +y toward the field. The present
fabric and its chronology are described in Docs/BlachernaiWorks.md. No
collision or unsurveyed traversable interiors are implied by these pieces.
"""
from bisect import bisect_right
from math import atan2, cos, degrees, hypot, pi, sin, tan

from district_land import ground_z
from mason import Frame, Piece, shade
from shapely.geometry import MultiPoint, Polygon
import landmark_sites

ORIGIN = (-4474., -562., 0.)
R = 6.40
BACK = -7.80
FIELD = -3.0
WALK_1 = 19.10
WALK_2 = 17.00
# The CC0 anchors and the KU inventory are not the same point on
# each tower. Use a common setting-out line, rounding between the two sets.
TOWERS = [(1, 34., 24.05), (2, 0., 23.85), (3, -34., 21.85)]


def ground(x, y):
    return float(ground_z(ORIGIN[0]+x, ORIGIN[1]+y))


def base(f, x, y):
    u, v, _ = f.pt(x, y, 0.)
    return ground(u, v) - f.z


def piece(label):
    return Frame(Piece('Blachernai'+label, df=False))


def save(f):
    # Fail on a chart change or an extension outside the protected corridor.
    # Work on the true placed hull, including off-axis return walls.
    allowed = Polygon(landmark_sites.site('blachernae-wall')['polygon'])
    hull = MultiPoint([(ORIGIN[0]+x, ORIGIN[1]+y) for x, y, z in f.mesh.P]).convex_hull
    if not allowed.covers(hull):
        raise ValueError(f.mesh.name+' outside the Blachernae wall reservation')
    f.mesh.save(at=ORIGIN)


class Run:
    """An oriented masonry line. Its right-hand normal faces outwards."""
    def __init__(self, points):
        self.p = list(points)
        self.u = [0.]
        normals = []
        for (x, y), (a, b) in zip(self.p, self.p[1:]):
            d = hypot(a-x, b-y)
            self.u.append(self.u[-1]+d)
            normals.append(((b-y)/d, (x-a)/d))
        self.n = [normals[0]]
        for (x, y), (a, b) in zip(normals, normals[1:]):
            s = 1. + x*a + y*b
            self.n.append(((x+a)/s, (y+b)/s))
        self.n.append(normals[-1])
        self.length = self.u[-1]

    def pt(self, u, shift=0.):
        j = min(len(self.u)-2, max(0, bisect_right(self.u, u)-1))
        t = (u-self.u[j])/(self.u[j+1]-self.u[j])
        a, b = self.p[j], self.p[j+1]
        n, m = self.n[j], self.n[j+1]
        return tuple((p+i*shift)*(1.-t)+(q+k*shift)*t
                     for p, q, i, k in zip(a, b, n, m))

    def cuts(self, a, b, margin=.0001):
        return [a]+[t for t in self.u if a+margin < t < b-margin]+[b]

    def along(self, f, u, shift, z=0.):
        x, y = self.pt(u, shift)
        a, b = self.pt(u-.08)
        c, d = self.pt(u+.08)
        return f.sub(x, y, z, degrees(atan2(d-b, c-a)))


def courses(top, bottom):
    """Mixed ashlar, reducing upwards. Heights include mortar joints."""
    z = top
    for heights in ((.38,.42,.36,.39), (.39,.48,.42), (.42,.47,.39),
                    (.55,.64,.48), (.52,.46), (.61,.53,.58),
                    (.44,.62,.49), (.53,.56,.47), (.49,.66,.57), (.6,.6,.6)):
        for h in heights:
            if z <= bottom+.025:
                return
            yield max(bottom, z-h), z, False
            z -= h
        if z <= bottom+.025:
            return
        yield max(bottom, z-.308), z, True
        z -= .308
    if z > bottom+.025:
        raise ValueError('check relief beneath wall')


def open_runs(line, a, b, holes):
    start = 0.
    for u, width, low, high in sorted(holes):
        if high <= a or low >= b:
            continue
        if u-width/2 > start+.035:
            yield start, u-width/2
        start = max(start, u+width/2)
    if line.length > start+.035:
        yield start, line.length


def facing(f, line, start, end, z, top, brick, new=False):
    """Relief returns into the bedding surface. Lay brick by integer courses
    of WallPlateE, which has 41 courses. Don't stretch it around a cylinder.
    """
    rng = f.rng
    gap = .003 if brick else rng.uniform(.008, .016)
    pit = .003 if brick else rng.uniform(.008, .018)
    push = (.022 if brick else rng.uniform(.034, .067))
    za, zb = z+gap, top-gap
    if brick:
        mat = 'RedBrick'
        tint = (254,218,183) if new else (245,236,218)
        u0, v0 = rng.random(), rng.randrange(36)/41.
        sy = max(1, round((zb-za)/.102))/41.
        sx = 4.184
    else:
        mat = 'Limestone' if rng.random() < .952 else 'Proconnesian'
        light = rng.uniform(.73, 1.) if not new else rng.uniform(.91, 1.)
        tint = shade(light, rng.uniform(-.022, .052))
        u0, v0, sx, sy = rng.random(), rng.random(), 1.53, (zb-za)/1.53
    steps = line.cuts(start, end, .037)
    front, seat = [], []
    for i, t in enumerate(steps):
        u = t+pit if i == 0 else (t-pit if i == len(steps)-1 else t)
        front.append(line.pt(u, push))
        seat.append(line.pt(t, -.011))
    for i in range(len(steps)-1):
        a, b = front[i:i+2]
        aa, bb = seat[i:i+2]
        va, vb = u0+steps[i]/sx, u0+steps[i+1]/sx
        f.face(mat, [(*a,za),(*b,za),(*b,zb),(*a,zb)], tint,
               [(va,v0+sy),(vb,v0+sy),(vb,v0),(va,v0)])
        edge = 'ArchBrick' if brick else mat
        f.face(edge, [(*a,zb),(*b,zb),(*bb,top),(*aa,top)], tint)
        f.face(edge, [(*a,za),(*aa,z),(*bb,z),(*b,za)], tint)
    a, b = front[0], front[-1]
    aa, bb = seat[0], seat[-1]
    f.face(edge, [(*a,za),(*a,zb),(*aa,top),(*aa,z)], tint)
    f.face(edge, [(*b,zb),(*b,za),(*bb,z),(*bb,top)], tint)


def dress(f, line, bottom, top, holes=(), fresh=False):
    for z, z1, brick in courses(top, bottom):
        for left, right in open_runs(line, z, z1, holes):
            u = left
            while u < right-.035:
                w = f.rng.uniform(.51, 1.12) if z > top-5 else f.rng.uniform(.69, 1.46)
                if brick or right-u < w+.35:
                    w = right-u
                facing(f, line, u, u+w, z, z1, brick, fresh and top-z < 2.0)
                u += w


def merlon(f, z, width, complete=3):
    # Throat courses and broad weathering stones. The lower part of an
    # unfinished merlon and the bedding directly behind it remain visible.
    for i, h in enumerate((.35, .29, .32)[:complete]):
        f.box('Limestone', 0, 0, z, width-.008*i, .723-.012*i, h,
              c=f.rng.uniform(.76,.97), offset=True, omit=(4,))
        z += h
    if complete == 3:
        f.box('Limestone', 0, 0, z-.007, width+.081, .79, .132, .026,
              c=.97, offset=True, chip=.44)


def parapet(f, line, z, unfinished=False):
    """Seat the parapet on the platform and carry it around corners."""
    n = round(line.length/1.98)
    pitch = line.length/n
    def wall_base(a, b):
        turns = line.cuts(a,b)
        curb = [line.pt(t,-.04) for t in turns]+[line.pt(t,-.809) for t in reversed(turns)]
        f.floorpoly('Limestone', curb, z+.577, .577, c=.81)
    if unfinished:
        wall_base(0,4*pitch)
        wall_base(9*pitch,line.length)
    else:
        wall_base(0,line.length)
    for i in range(n):
        u = (i+.5)*pitch
        fr = line.along(f, u, -.412, z)
        # On BW 01 leave a stretch entirely open to the outside deck.
        if unfinished and 4 <= i <= 8:
            if i == 4:
                merlon(fr, .0, 1.13, 2)
            continue
        merlon(fr, .577, pitch*.61, 2 if unfinished and i == 3 else 3)


def battens(f, width, height, double=False):
    """Closed vertical planks with hinge straps, facing +Y."""
    k = 12 if double else 7
    for j in range(k):
        x = ((j+.5)/k-.5)*width
        f.box('Wood', x, 0, 0, width/k-.006, .12, height, .006,
              c=f.rng.uniform(.34,.61), offset=True)
    for side in (-1,1) if double else (1,):
        span = width/2 if double else width
        ctr = width*side/4 if double else 0.
        for h in (.235, height*.48, height-.235):
            f.box('Iron', ctr, .065, h, span*.96, .036, .09, c=.35)
            for j in range(4):
                f.rod('Iron', (ctr+span*(j-1.5)/4,.08,h+.045),
                      (ctr+span*(j-1.5)/4,.101,h+.045), .018, n=6, c=.48)
        f.box('Iron', ctr-side*span*.28, .062, .94, .115, .049, .23, .012, c=.56)
        cx = ctr-side*span*.28
        for j in range(10):
            a, b = pi*j/5, pi*(j+1)/5
            f.rod('Iron', (cx+.079*cos(a),.111,.961+.092*sin(a)),
                  (cx+.079*cos(b),.111,.961+.092*sin(b)), .011, n=5, c=.72)


def tower_door(f, upper):
    """A shallow closed recess. The top deck is accessible from a hatch."""
    w, h = (1.32,1.95) if upper else (1.85,2.47)
    f.box('Char', 0, .083, -.02, w+.14, .08, h+.03, c=.24)
    battens(f.sub(0, .127), w-.02, h-.02, not upper)
    for s in (-1,1):
        for i in range(5):
            f.box('Limestone', s*(w/2+.155), .171, i*h/5, .315, .356,
                  h/5-.002, .014, c=f.rng.uniform(.68,.93), chip=.3, offset=True)
    f.box('Proconnesian', 0, .185, h, w+.82, .444, .237, .023, c=.74)
    r = w/2
    f.profile('Blocks', [(r*cos(i*pi/14),h+.237+.69*r*sin(i*pi/14))
                         for i in range(15)], .119, .216, c=.52)
    f.voussoirs('ArchBrick', 0, .17, h+.237, r, .312, .21,
                n=17, rise=r*.69, c=.87, gap=.009)
    f.box('Limestone', 0, .267, -.171, w+.92, .738, .171, .019, c=.83)


def hatch(f, z):
    f.box('Limestone', 0, 0, z-.071, 2.06, 1.71, .22, .046, c=.832)
    for i in range(8):
        f.box('Wood', (i-3.5)*.223, 0, z+.149, .218, 1.448, .072, .006,
              c=f.rng.uniform(.48,.71), offset=True)
    for s in (-1,1):
        f.box('Iron', 0, s*.511, z+.22, 1.76, .075, .038, c=.5)
        for k in range(3):
            f.rod('Iron', ((k-1)*.621,s*.511,z+.25), ((k-1)*.621,s*.511,z+.28),
                  .021, n=6, c=.67)


def trace(index):
    if index == 2:
        a = R*tan(pi/8)
        outer = [(R,BACK), (R,a), (a,R), (-a,R), (-R,a), (-R,BACK)]
        line = Run(outer)
        openings = [(line.u[i]+line.u[i+1])/2 for i in (1,2,3)]
    else:
        outer = [(R,BACK)]+[(R*cos(pi*j/24),R*sin(pi*j/24)) for j in range(25)]
        outer.append((-R,BACK))
        line = Run(outer)
        openings = [line.u[i] for i in (5,13,21)]
    return line, openings


def loophole(f, height):
    # Splayed sides have their own depth, including a dark recess at back.
    f.box('Char', 0, -.827, -.01, .62, .042, height+.02, c=.036)
    f.box('Proconnesian', 0, .019, -.129, .64, .216, .139, .017, c=.73)
    f.box('Limestone', 0, .018, height-.011, .71, .204, .168, .019, c=.73)
    for s in (-1., 1.):
        for i in range(3):
            f.box('Limestone', s*.194, .0, i*height/3, .215, .19,
                  height/3-.004, .009, c=f.rng.uniform(.67,.93), offset=True)


def light_well(line, openings):
    pts, start = [], 0.
    for center in openings:
        left, right = center-.099, center+.099
        pts += [line.pt(t) for t in line.cuts(start,left)[:-1]]
        pts += [line.pt(left),line.pt(center-.256,-.874),
                line.pt(center+.256,-.874),line.pt(right)]
        start = right
    return pts+[line.pt(t) for t in line.cuts(start,line.length)]


def tower(index, x, top):
    f = piece('BT%02d' % index).sub(x)
    line, slits = trace(index)
    rear = Run([(-R,BACK),(R,BACK)])
    foot = min(base(f, u, v) for u,v in line.p)-.40
    sill, crown = top-3.45, top-1.92
    # Real apertures with a dark termination, above a blind lower chamber.
    f.floorpoly('Mortar', line.p, sill, sill-foot, .72)
    f.floorpoly('Mortar', light_well(line, slits), crown, crown-sill, .64)
    f.floorpoly('Mortar', line.p, top-.094, top-crown-.094, .73)
    f.floorpoly('PaleFlags', line.p, top, .094, .72)
    dress(f, line, foot, top, [(u,.225,sill,crown) for u in slits])
    for u in slits:
        loophole(line.along(f, u, 0, sill).sub(a=180.), crown-sill)
    dress(f, rear, foot, top)
    for side, walk in ((-1,WALK_1 if index == 1 else WALK_2),
                       (1,WALK_2 if index == 3 else WALK_1)):
        tower_door(f.sub(side*R, -5.705, walk+.073, -90*side), True)
    door = f.sub(0, BACK, 0, 180)
    street = base(door, 0, .95)+.16
    tower_door(door.sub(z=street), False)
    door.box('Blocks', 0, .58, street-.485, 3.11, 1.37, .319, c=.76)
    parapet(f, line, top)
    parapet(f, Run([(-R+.809,BACK),(R-.809,BACK)]), top)
    hatch(f.sub(.18,-3.25,0,13 if index == 2 else 0.), top)
    if index == 3:
        # Isolated round shaft ends, not a fictitious legible inscription.
        for u,z,r in ((11.77,14.52,.209),(12.3,14.52,.181),(26.45,11.835,.22)):
            end = line.along(f,u,0,z)
            end.rod('Proconnesian', (0,.135,0), (0,-.11,0), r, n=14, c=.83)
            end.rod('Limestone', (0,-.108,0), (0,-.112,0), r*.152, n=7, c=.57)
    save(f)


def postern(f, threshold):
    """Closed in the scene, with a real 2.40 m opening and lofty reveal.
    The relieving opening, drip and sill follow the surviving *form*.
    """
    f = f.sub(y=FIELD, z=threshold)
    spring = 3.01
    # Front and back of the leaves are both visible from the inspection route.
    f.box('Char', 0,-1.33,0,2.415,.138,spring,c=.16)
    battens(f.sub(0,-1.21), 2.39, spring-.025, True)
    battens(f.sub(0,-1.45,0,180), 2.39, spring-.025, True)
    for side in (-1,1):
        for i in range(6):
            f.box('Limestone', side*1.383,-1.403,spring*i/6,
                  .381,3.25,spring/6-.004,.022,c=f.rng.uniform(.74,.94),
                  chip=.3,offset=True)
    f.box('Proconnesian', 0,-1.44,spring,3.352,3.44,.291,.036,c=.817)
    # Segmented drip above the opening. No modern blocking masonry or bars.
    f.arch('ArchBrick', 0,-1.453,spring+.293,1.164,3.193,.314,c=.77,n=19)
    for side in (0,180):
        out = f.sub(0,0 if not side else -3.,0,side)
        out.voussoirs('Limestone',0,.121,spring+.293,1.17,.219,.153,
                      n=17,c=.74,gap=.011)
        out.arch('Proconnesian',0,.181,spring+.293,1.306,.162,.066,c=.729,n=24)
        out.arch('Limestone',0,.096,spring+.293,1.361,.173,.072,c=.91,n=24)
        out.box('Proconnesian',0,.168,spring+.191,3.22,.275,.133,.024,c=.77)
    # A shallow landing bridges the two grades. Footings key into the slope.
    f.box('PaleFlags',0,-1.39,-.69,3.326,4.40,.695,.023,c=.673)
    for i in range(4):
        y = -3.81-.429*i
        z = -.092*(i+1)
        f.box('Limestone',0,y,-1.,3.093,.43,1.+z,.015,c=.688,offset=True)


def arcade(f, left, right, top, foot, gate):
    """Six deep, round-headed bays on the city side. 2.30 m clear."""
    pitch = (right-left)/6
    spring = top-2.073
    limits = []
    for i in range(6):
        x = left+(i+.5)*pitch
        r = 1.204 if i == gate else 1.15
        limits.extend((x-r,x+r))
        f.spandrel('Blocks', x,-6.6705,spring,r,1.341,top-.16,n=15,c=.8)
        f.arch('ArchBrick', x,-6.666,spring,r-.016,1.388,.254,n=17,c=.751)
        f.voussoirs('ArchBrick',x,-7.351,spring,r-.009,.177,.255,
                    n=21,c=.81,gap=.012)
        f.arch('Limestone',x,-7.354,spring,r+.254,.11,.078,n=17,c=.84)
    ends = [left]+limits+[right]
    for x1,x2 in zip(ends[::2],ends[1::2]):
        x = (x1+x2)/2
        w = x2-x1
        f.box('Mortar',x,-6.67375,foot,w,1.3475,top-.16-foot,c=.67,omit=(4,5))
        dress(f, Run([(x1,-7.3475),(x2,-7.3475)]), foot, top-.16)
        f.box('Limestone',x,-6.746,spring-.171,w+.219,1.482,.168,.019,c=.87)
        f.box('Limestone',x,-6.749,spring-.32,w+.074,1.43,.149,.01,c=.78)
        z = base(f, x,-7.35)
        f.box('Blocks', x,-6.737,z-.315,w+.154,1.496,.925,c=.78)
        f.box('Limestone',x,-6.736,z+.592,w+.221,1.605,.154,.019,c=.87)


def city_stair(f):
    """A measured stair rising along BW 01. Its position is conjectural."""
    start, end, y = 8.47, 25.52, -8.595
    bottom = base(f, start,y)-.07
    n = round((WALK_1-bottom)/.181)
    rise, step = (WALK_1-bottom)/n, (end-start)/n
    def level(x):
        return bottom+(x-start)*rise/step
    # The ascending masonry breast is supported on two arches and a solid toe.
    f.profile('Blocks', [(start+.037,bottom-.484),(17.4,bottom-.484),
                         (17.4,level(17.4)-.05),(start+.037,bottom-.05)], y,2.237,c=.79)
    for x in (19.42, 23.38):
        spring = level(x-1.977)-1.659
        f.spandrel('Blocks',x,y,spring,1.32,2.214,spring+1.389,n=15,c=.71)
        f.arch('ArchBrick',x,y,spring,1.299,2.288,.239,n=15,c=.87)
        f.profile('Blocks',[(x-1.32,spring+1.389),(x+1.32,spring+1.389),
                            (x+1.32,level(x+1.32)-.05),(x-1.32,level(x-1.32)-.05)],
                  y,2.217,c=.809)
    for a,b in ((17.4,18.1),(20.74,22.06),(24.70,25.56)):
        f.profile('Blocks',[(a,bottom-.6),(b,bottom-.6),
                            (b,level(b)-.05),(a,level(a)-.05)],y,2.208,c=.72)
    for i in range(n):
        x = start+(i+.5)*step
        z = bottom+(i+1)*rise
        f.box('Limestone',x,y,z-rise-.114,step,2.312,rise+.114,.018,
              c=f.rng.uniform(.76,.942),offset=True,chip=.3)
        if i%2 == 0:
            f.box('Limestone',x+step/2,y-.948,z-.225,step*2-.032,.379,.83,.02,
                  c=f.rng.uniform(.737,.882),offset=True)
    f.box('Blocks',26.424,y-.017,bottom-.56,1.808,2.284,WALK_1-bottom+.40,c=.74)
    f.box('PaleFlags',26.424,y,WALK_1-.16,1.808,2.39,.16,.013,c=.63)
    f.box('Limestone',26.424,y-.95,WALK_1,1.841,.391,.664,.025,c=.856)
    f.box('Limestone',27.161,y+.011,WALK_1,.359,1.531,.615,.025,c=.86)


def curtain(index):
    f = piece('BW%02d' % index)
    left, right, top, gate = ((R,34.-R,WALK_1,-1) if index == 1
                              else (-34.+R,-R,WALK_2,1))
    foot = min(base(f, x, y) for x in (left,right) for y in (FIELD,-7.48))-.36
    length = right-left
    centre = (right+left)/2
    holes = []
    if gate != -1:
        x = left+(gate+.5)*length/6
        threshold = base(f, x,FIELD+.28)+.127
        spring = threshold+3.303
        f.spandrel('Blocks',x,-4.5,spring,1.2,3.,top-.16,n=19,c=.731)
        postern(f.sub(x),threshold)
        gaps = [(left, x-1.2),(x+1.2,right)]
        holes.append((right-x,2.425,foot,spring+1.197))
    else:
        gaps = [(left,right)]
    for a,b in gaps:
        f.box('Blocks',(a+b)/2,-4.5,foot,b-a,3.,top-foot-.16,c=.715)
    arcade(f,left,right,top,foot,gate)
    f.box('PaleFlags',centre,-5.20,top-.16,length,4.4,.16,c=.646)
    face = Run([(right,FIELD),(left,FIELD)])
    dress(f,face,foot,top,holes,index==1)
    parapet(f,face,top,index==1)
    if index == 1:
        city_stair(f)
    save(f)


def return_wall(south):
    """Diminishing masonry lifts toward the adjacent reservation anchors.
    Leave clean headers for a future extension instead of a broken silhouette.
    """
    if south:
        f, sign, top = piece('SouthReturn').sub(39.13,-5.29,a=-18.3), 1, WALK_1-.039
    else:
        f, sign, top = piece('BendReturn').sub(-39.68,-4.12,a=66.), -1, WALK_2-.043
    stop = 27.88
    foot = min(base(f,sign*x,y) for x in (0.,stop) for y in (-1.85,1.85))-.39
    # The south shoulder rises, the north side drops steeply. Build from local
    # terrain at the far end so the last courses emerge cleanly from the slope.
    tail = base(f,sign*stop,1.85)+.51
    for z,z1,brick in courses(top,foot):
        reach = min(stop, 10.82+(stop-10.82)*(top-z1)/(top-tail))
        x = sign*reach/2
        f.box('Mortar',x,0,z,reach,3.863,z1-z,c=.746,omit=(4,))
        for side in (-1,1):
            start, end = (reach*sign,0.) if side*sign>0 else (0.,reach*sign)
            line = Run([(start,side*1.9315),(end,side*1.9315)])
            u = 0.
            while u < reach-.035:
                w = f.rng.uniform(.74,1.427)
                if brick or reach-u < w+.32:
                    w = reach-u
                facing(f,line,u,u+w,z,z1,brick)
                u += w
        # Roughly-laid, interlocking headers, including the exposed end face.
        for i in range(4):
            f.box('ArchBrick' if brick else 'Limestone',sign*(reach-.09),
                  (i-1.5)*.945,z+.007,.273,.935,z1-z-.014,
                  c=f.rng.uniform(.761,.904),offset=True)
    a,b = (10.62,2.03) if south else (-2.84,-10.62)
    parapet(f, Run([(a,1.9315),(b,1.9315)]), top)
    save(f)


def fortifications():
    for t in TOWERS:
        tower(*t)
    curtain(1)
    curtain(2)
    return_wall(True)
    return_wall(False)

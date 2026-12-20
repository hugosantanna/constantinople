"""Mangana • the seaward face of the southern postern tower.

Add after Shore. Leave the authored tower, wall, gate, aprons, boats,
stores and surveyed descent in place. The additional stair and lower
deck have their own collision. The upper level is a crew workplace.
See Docs/ManganaRepairs.md for chronology, operating limits and tests.
"""

from math import atan2, cos, degrees, hypot, pi, sin, tau

from hawser import cable
from mason import Frame, Piece
from shore_plan import GATE, HIGH, YAW, shore
from stonework import inspection, lamp, place, stop


# Coordinates in the survey frame are metres, local +V faces the water.
LOW, HIGH_DECK = 2.72, 5.46
BAY = (-28.74, 6.29)
LOAD, EYE, AXLE = .301, 1.12, 7.772
TRAVEL = 5.36


def world(u, v, z):
    return (*shore(u, v), HIGH + z)


def role(label, activity, u, v, z, heading):
    return (label, activity, *world(u, v, z), (YAW+heading+180.)%360.-180.)


WORKERS = [
    role('Setting the tower course', 'strike', -32.159, 5.041, HIGH_DECK, -90.),
    role('Pointing the curtain', 'strike', -22.10, 2.258, LOW, -90.),
    role('Taking up slack', 'lift', -28.74, 4.828, HIGH_DECK, 90.),
    role('Testing a joint', 'check', -30.089, 2.779, LOW, 180.),
]
GROUND = [
    role('Dressing a bedstone', 'strike', -26.587, 6.816, -.021, -90.),
    role('Rigging watch', 'check', -29.913, 7.138, -.021, -34.),
]
WITNESSES = [
    role('Waiting for the sling', 'observe', -24.617, 7.876, -.032, -120.),
    role('Watching the cutters', 'observe', -19.177, 6.956, -.021, -146.),
]
SUSPENDED = world(*BAY, LOAD)
HOIST = dict(base=SUSPENDED, top=world(*BAY, AXLE), eye=EYE,
             travel=TRAVEL, length=AXLE-LOAD-EYE, yaw=YAW,
             sling='ManganaSling', cable='ManganaCable')

# Lower stair rises towards negative U. The aperture in the guard is the
# full stair width. The adjoining timber runs stop at the landing line.
FOOT, HEAD = -20.10, -25.03
WAY, WIDTH = 4.698, 1.442
LEFT, RIGHT = -30.767, -20.362
BACK, MID, EDGE = 1.613, 3.968, 5.449
POLES = (-30.064, -27.531, -25.133, -22.727, -20.516)
STEPS = 17
LAMPS = ((-25.133, 5.324, 2.17, .59), (-27.531, 3.798, 4.747, -.582))
TAUPE = (217, 197, 163, 255)
BLUE = (91, 122, 143, 255)


def _wind(p, x, y, z, radius, turns=3):
    """One helical binding and a tucked, knotted end."""
    n = 12*turns
    a = p.rng.uniform(-.5, 1.3)
    r = radius + .012
    pts = []
    for i in range(n+1):
        t = i/n
        b = a + tau*t*turns
        pts.append((x+r*cos(b), y+r*sin(b), z+.029*turns*(t-.5)))
    end = pts[-1]
    pts.extend([(end[0]+.023, end[1]+.011, end[2]-.016),
                (end[0]+.034, end[1]+.023, z-.084)])
    cable(p, pts, .0145, .816, 5)


def _tie(p, x, y, z):
    # Two diagonal wraps around an upright and its longitudinal bearer.
    for s in (-1, 1):
        p.rod('Hawser01', (x-.153, y+.085+.014*s, z+.043*s),
              (x+.153, y+.085+.014*s, z-.043*s), .015, n=5, c=.764)
    _wind(p, x, y, z+.131, .084, 2)


def _post(p, q, x, y, top):
    """Barked uprights set on offcuts above the damp paving."""
    p.box('TideSeaAsh', x, y, -.111, .302, .279, .209, .014,
          c=.838, chip=1.19, offset=True)
    p.box('Cedar', x, y, .093, .243, .222, .054, .006, grain=1, c=.773)
    p.rod('TideWood', (x, y, .14), (x, y, top), .095, n=10,
          c=p.rng.uniform(.67, .887), end=.877)
    _wind(p, x, y, .274, .093, 2)
    q.box('Collision', x, y, -.117, .286, .278, .274)
    q.box('Collision', x, y, .123, .176, .176, top-.117)


def _boards(p, q, left, right, back, front, z, count):
    # Straight boards and irregular splits at real bearers only. Slight
    # depth variation catches light without making a lumpy walking proxy.
    width = (front-back)/count
    for j in range(count):
        y = back + width*(j+.5)
        cuts = [left]
        if right-left > 7.:
            cuts.append(POLES[1+j%2])
        cuts.append(right)
        for u, v in zip(cuts, cuts[1:]):
            top = z - p.rng.uniform(0, .004)
            p.slab('Wood' if (j+len(cuts))%4 else 'Cedar', (u+v)*.5, y, top,
                   v-u-.009, width-.009, .091, .005, grain=1, offset=True,
                   c=p.rng.uniform(.623, .876))
            # Flush square nail heads with a slightly proud edge.
            for x in (u+.061, v-.061):
                p.drum('Iron', x, y+.029, top-.008, .012, .011, n=5, c=.561)
    q.slab('Collision', (left+right)*.5, (back+front)*.5, z,
           right-left, front-back, .122)


def _guard(p, q, a, b, z, high=1.032):
    """Trace the outer perimeter only. Collision spans the visible rails."""
    u, v = b[0]-a[0], b[1]-a[1]
    d = hypot(u, v)
    for h, r in ((high, .044), (.49*high, .031)):
        p.rod('TideWood', (*a, z+h), (*b, z+h), r, n=7, c=.842, end=.879)
    yaw = degrees(atan2(v, u))
    f = p.sub((a[0]+b[0])*.5, (a[1]+b[1])*.5, z, yaw)
    g = q.sub((a[0]+b[0])*.5, (a[1]+b[1])*.5, z, yaw)
    # The board ends stop at the sides of the uprights.
    f.box('Wood', 0, -.028, -.009, d-.113, .048, .146, c=.779, grain=1)
    g.box('Collision', 0, 0, -.017, d, .106, high+.062)


def _tower_return(p, q):
    """Outboard putlogs support the turn around the actual tower masonry."""
    end = -34.506
    h = HIGH_DECK
    _boards(p, q, end, LEFT-.005, 4.443, 6.037, h, 6)
    for x in (-34.311, -32.876, -31.389):
        p.beam('Wood', (x, 4.138, h-.176), (x, 6.143, h-.176), .155, .189, c=.81)
        p.beam('TideWood', (x, 4.116, h-1.947), (x, 5.929, h-.183),
               .143, .142, c=.674)
        p.box('TideOldDoor', x, 4.338, h-2.024, .208, .237, 1.813, c=.712, grain=3)
        # The eye of the rope passes round the bearing.
        p.rod('Hawser01', (x-.092, 4.601, h-.059), (x+.091, 4.489, h-.269),
              .021, n=6)
    p.beam('Wood', (end, 5.716, h-.274), (-30.505, 5.716, h-.274), .159, .187)
    for x, y in ((end+.092, 5.94), (end+.092, 4.564), (-32.833, 5.94),
                 (LEFT-.097, 5.94)):
        p.rod('TideWood', (x, y, h-.316), (x, y, h+1.215), .068, n=8, c=.836)
        _wind(p, x, y, h+1.025, .067)
    _guard(p, q, (end+.092, 4.564), (end+.092, 5.94), h)
    _guard(p, q, (end+.092, 5.94), (LEFT-.097, 5.94), h)
    _guard(p, q, (LEFT-.097, 5.94), (POLES[0], 5.325), h)


def _staging(p, q):
    # Forward and rear poles both carry real transverse deck bearers.
    for j, x in enumerate(POLES):
        top = (HIGH_DECK if j < 3 else LOW) + 1.232 + .074*sin(1.71*j)
        for y in (1.895, 3.798):
            _post(p, q, x, y, top)
        if j < 3:
            _post(p, q, x, 5.324, top-.031)
        for h in ((LOW, HIGH_DECK) if j < 3 else (LOW,)):
            end = 5.541 if j < 3 else 4.008
            p.beam('Wood', (x, 1.505, h-.165), (x, end, h-.165), .176, .159, c=.772)
            for y in ([1.895, 3.798, 5.324] if j < 3 else [1.895, 3.798]):
                _tie(p, x, y, h-.169)
        if j != 0:
            # Brace on the wall side leaves the walkway below usable.
            p.beam('TideCedar', (POLES[j-1], 1.818, .378), (x, 1.818, LOW-.211),
                   .097, .106, c=.655)
            q.box('Collision', .5*(x+POLES[j-1]), 1.818, .344,
                  x-POLES[j-1], .108, LOW-.493)
    for h, right in ((LOW, RIGHT), (HIGH_DECK, HEAD)):
        _boards(p, q, LEFT, right, BACK, MID, h, 9)
        _boards(p, q, LEFT, HEAD, MID+.005, EDGE, h, 6)
        for y, x in ((1.895, right), (3.798, right), (5.324, HEAD)):
            p.beam('TideWood', (LEFT, y, h-.316), (x, y, h-.316), .164, .173, c=.702)
        if h == LOW:
            _guard(p, q, (POLES[0], 5.324), (POLES[2], 5.324), h)
        else:
            # The upper rail ends at the hoist posts. Its hauled line
            # passes between the posts without cutting through the timber.
            _guard(p, q, (POLES[0], 5.324), (BAY[0]-.557, 5.311), h)
            _guard(p, q, (BAY[0]+.557, 5.311), (POLES[2], 5.324), h)
        # Cut the short return off at the tower, leaving its face exposed.
        if h == LOW:
            _guard(p, q, (LEFT+.091, 4.441), (POLES[0], 5.324), h)
    # A criss-cross end truss, then open bays for the ascent and hoist.
    for x in (POLES[0], POLES[-1]):
        p.beam('Wood', (x+.062, 1.896, .238), (x+.062, 3.803, LOW-.291), .09, .102)
        p.beam('Cedar', (x-.063, 3.798, .231), (x-.063, 1.91, LOW-.33), .079, .091, c=.728)
        q.box('Collision', x, 2.845, .137, .207, 1.898, LOW-.239)
    for y in (1.895, 3.798, 5.324):
        # Extra support for the short cantilever beside the low sea parapet.
        p.beam('TideWood', (POLES[0], y, 1.53), (LEFT+.06, y, LOW-.178), .12, .122)
    _guard(p, q, (POLES[-1], 1.895), (POLES[-1], 3.798), LOW)
    _guard(p, q, (POLES[2], 3.798), (POLES[-1], 3.798), LOW)
    _guard(p, q, (POLES[2], 2.701), (POLES[2], 5.324), HIGH_DECK)
    _tower_return(p, q)


def _stairs(p, q):
    """Seventeen timber treads on stringers. A continuous slope serves feet."""
    tread = (FOOT-HEAD)/STEPS
    bottom = -.021
    rise = (LOW-bottom)/STEPS
    for i in range(STEPS):
        x, h = FOOT-(i+.5)*tread, bottom+(i+.5)*rise
        p.slab('Wood', x, WAY, h, tread-.004, WIDTH, .082, .008, c=p.rng.uniform(.71, .95),
               grain=2, offset=True)
        p.box('Cedar', x+.418*tread, WAY, h-rise-.029, .039, WIDTH-.079, rise,
              c=.656, grain=2)
        for side in (-1, 1):
            p.drum('Iron', x-.074, WAY+side*.528, h-.014, .013, .017, n=6)
    for s in (-1, 1):
        y = WAY+s*(WIDTH*.5-.085)
        p.beam('TideWood', (FOOT, y, bottom-.137), (HEAD-.033, y, LOW-.137),
               .143, .232, c=.827)
        for i in (0, 4, 9, 13, 17):
            x, z = FOOT-i*tread, bottom+i*rise
            # The last outside rail is lashed to the existing scaffold post.
            if i < STEPS or s < 0:
                p.rod('TideWood', (x, y, -.113), (x, y, z+1.134), .059, n=8, end=.912)
                _wind(p, x, y, z+.996, .056, 2)
            if i > 0 and s > 0:
                p.box('Wood', x, WAY, z-.336, .14, WIDTH-.048, .136, grain=2, c=.776)
        for dz, r in ((.61, .033), (1.008, .05)):
            end = HEAD-.026 if s < 0 else POLES[2]
            p.rod('TideWood', (FOOT+.029, y, bottom+dz), (end, y, LOW+dz),
                  r, n=7, c=.847)
        # Stringer, lower braces and rail form a continuous side barrier.
        q.profile('Collision', [(HEAD, -.127), (FOOT, -.127),
                  (FOOT, bottom+1.066), (HEAD, LOW+1.066)], y, .143)
    q.profile('Collision', [(HEAD, -.135), (FOOT, -.135),
              (FOOT, -.012), (HEAD, LOW)], WAY, WIDTH)
    # Timber laths and old boards below the sloping rail close the return.
    for i in range(1, STEPS):
        x = FOOT - i*tread
        high = bottom+i*rise-.157
        p.box('TideOldDoor', x, WAY+.54, -.106, .252, .061, high+.106,
              c=p.rng.uniform(.593, .718), grain=3)
    p.beam('TideCedar', (HEAD+.037, WAY+.59, .257), (FOOT-1.906, WAY+.59, .739),
           .073, .132, c=.712)
    for i in range(6):
        p.box('TideOldDoor', HEAD+.084, WAY+(i-2.5)*.206, -.064, .047, .195,
              LOW-.289, c=p.rng.uniform(.577, .754), grain=3)
    p.beam('Wood', (HEAD+.037, WAY-.568, .156), (HEAD+.037, WAY+.567, LOW-.426),
           .067, .091, c=.713)
    # Crew ladder behind the visitor lane. Only the first landing has stairs.
    x0, x1, y = -24.512, -25.276, 2.24
    for t in (-.262, .262):
        p.rod('Wood', (x0, y+t, LOW-.046), (x1, y+t, HIGH_DECK+.74),
              .043, n=8, c=.946)
    for j in range(10):
        t = (j+1)/12.3
        x, z = x0+(x1-x0)*t, LOW+t*(HIGH_DECK+.74-LOW)
        p.rod('Cedar', (x, y-.336, z), (x, y+.336, z), .033, n=7, c=.807)
    q.profile('Collision', [(x0-.077, LOW-.02), (x0+.086, LOW-.02),
              (x1+.085, HIGH_DECK+.73), (x1-.077, HIGH_DECK+.73)], y, .652)


def _wheel(p, x, y, z, r, width):
    # Axle along local X. Turned wood rim and two small cheek plates.
    def rim(t, size, along):
        return (x+along, y+size*cos(t), z+size*sin(t))
    sections = ((-.5*width, .091), (-.5*width, r), (-.29*width, r),
                (0., r-.033), (.29*width, r), (.5*width, r), (.5*width, .091))
    n = 24
    for i in range(n):
        a, b = tau*i/n, tau*(i+1)/n
        for (u, ra), (v, rb) in zip(sections, sections[1:]):
            p.face('Cedar', [rim(a, ra, u), rim(b, ra, u), rim(b, rb, v), rim(a, rb, v)],
                   .785 if ra > .1 else .62)
    p.rod('Wood', (x-width*.62, y, z), (x+width*.62, y, z), .104, n=16, c=.88)
    p.rod('Iron', (x-.213, y, z), (x+.213, y, z), .045, n=10, c=.68)
    for side in (-1, 1):
        a = x+side*.132
        p.box('Wood', a, y, z-.127, .071, .201, .583, .009, c=.811, grain=3)
        p.rod('Iron', (a+side*.032, y, z), (a+side*.048, y, z), .092, n=10, c=.789)


def _derrick(p, q):
    """Braced hoist with overhead sheave, hauled end and landing rope."""
    x, y = BAY
    cy = y-.219
    # Twin gallows timbers, blocked into separate uprights by the loading bay.
    for s in (-1, 1):
        a = x + .557*s
        _post(p, q, a, 5.311, AXLE+.749)
        p.box('TideWood', a, 5.528, AXLE+.325, .169, 2.391, .182,
              b=.009, grain=2, c=.825)
        p.beam('Wood', (a, 5.296, AXLE-.573), (a, 6.486, AXLE+.376), .144, .126)
        p.beam('Wood', (a, 5.278, AXLE-.37), (a, 4.367, AXLE+.378), .113, .12)
        _wind(p, a, 5.311, AXLE+.565, .086)
        for h in (LOW, HIGH_DECK):
            _wind(p, a, 5.311, h+.894, .086, 3)
    p.box('TideCedar', x, cy, AXLE+.418, 1.439, .255, .207, .011, c=.767, grain=1)
    p.box('Wood', x, 4.546, AXLE+.482, 1.356, .143, .114, .007, c=.766, grain=1)
    _wheel(p, x, cy, AXLE, .236, .119)
    # Lip and low retaining beam at the loading gap. Keep the swept volume
    # of the ascending basket clear of the receiving boards.
    _boards(p, q, x-.509, x+.509, EDGE+.005, 5.647, HIGH_DECK, 1)
    for side in (-1, 1):
        u = x+side*.482
        p.beam('Cedar', (u, 5.124, HIGH_DECK-.153), (u, 5.641, HIGH_DECK-.153),
               .107, .118, c=.802)
        p.beam('TideWood', (u, 5.315, HIGH_DECK+.711), (u, 5.579, HIGH_DECK+.353),
               .102, .104, c=.817)
    p.beam('Wood', (x-.548, 5.576, HIGH_DECK+.354), (x+.548, 5.576, HIGH_DECK+.354),
           .099, .103, c=.754)
    q.box('Collision', x, 5.576, HIGH_DECK-.016, 1.063, .115, .434)
    # The eye-side rope is a separate downward, scalable mesh. Its upper
    # endpoint remains tangent to this fixed arc for the entire lift.
    path = [(x, cy+.219*cos(tau*i/32.), AXLE+.219*sin(tau*i/32.)) for i in range(17)]
    # A short split purchase shares the two lined grips with the other
    # hoists. Keep both standing parts straight for the full hauling stroke.
    grip = 4.828 + .42
    path.append((x, grip, HIGH_DECK+1.801))
    cable(p, path, .021, .986, 8)
    for side in (-1, 1):
        u = x+side*.11
        cable(p, [(x, grip, HIGH_DECK+1.801), (u, grip, HIGH_DECK+1.535),
                  (u, grip, HIGH_DECK+.786), (x, grip, HIGH_DECK+.559)], .016, .918, 8)
    cable(p, [(x, grip, HIGH_DECK+.559), (x-.425, 4.98, HIGH_DECK+.023)],
          .021, .986, 8)
    for h in (.559, 1.801):
        p.drum('Hawser01', x, grip, HIGH_DECK+h-.036, .031, .072, n=8, c=.696)
    # The spare end lies in a loose coil clear of the worker's feet.
    turns = []
    for i in range(76):
        r = .17-.096*i/75.
        a = i*tau/25.
        turns.append((x-.595+r*cos(a), 4.98+r*sin(a), HIGH_DECK+.022))
    cable(p, turns, .021, .771, 6)
    # Keep the moving basket in an enclosed shaft. The rope enclosure
    # blocks access at ground level. Neither moving mesh has collision.
    for sx in (-1, 1):
        for sy in (-1, 1):
            u, v = x+sx*.696, y+sy*.651
            p.rod('Wood', (u, v, -.138), (u, v, .929), .047, n=7, c=.796)
            _wind(p, u, v, .789, .045, 2)
            for z in (.381, .763):
                if sx < 0:
                    p.rod('Hawser01', (u, v, z), (u+1.392, v, z), .022, n=7)
                if sy < 0:
                    p.rod('Hawser01', (u, v, z), (u, v+1.302, z), .022, n=7, c=.813)
    for s in (-1, 1):
        q.box('Collision', x+s*.696, y, -.071, .099, 1.201, .974)
        q.box('Collision', x, y+s*.651, -.071, 1.485, .101, .974)


def _basket(p):
    # The profile suggests a broad basket of lime raised in a two-part
    # sling, inspired by the mixing trough and carrier in the Palermo mosaic.
    p.lathe('Basket', 0, 0, 0, [(0, .257), (.034, .274), (.371, .384),
            (.403, .381), (.412, .35), (.326, .326)], n=20, c=.822, warp=.009)
    for j in range(6):
        p.ring('Hawser01', 0, 0, .048+j*.069, .275+.0216*j, .012, n=21, sides=5,
               c=.629 if j in (0, 5) else .88)
    for k in range(13):
        a = k*tau/13.
        p.rod('Wood', (.271*cos(a), .271*sin(a), .022),
              (.384*cos(a), .384*sin(a), .387), .009, n=4, c=.7)
    p.lathe('Mortar', 0, 0, .33, [(0., .335), (.032, .263), (.061, .118), (.053, 0.)],
            n=17, c=.981, caps=False, warp=.126)
    for s in (-1, 1):
        cable(p, [(-.197, .149*s, -.023), (-.247, .178*s, .041),
                  (-.34, .201*s, .379), (-.332, .195*s, .469),
                  (0., 0., 1.048), (.332, .195*s, .469),
                  (.34, .201*s, .379), (.247, .178*s, .041),
                  (.197, .149*s, -.023), (-.197, .149*s, -.023)], .022, .891, 7)
    p.drum('Hawser01', 0, 0, .988, .051, .114, n=8, c=.793)
    p.drum('Iron', 0, 0, 1.087, .044, .052, n=9, c=.675)


def _patch(p, x, y, z, width, yaw=0., lifts=5):
    """Fresh stepped masonry over the existing outer skin, between slits."""
    f = p.sub(x, y, z, yaw)
    for j in range(lifts):
        brick = j in (1, 2, 3)
        height = .121 if brick else .268
        edge = .208 if j == lifts-1 else .108 if j == 0 else .0
        length = width-2*edge
        blocks = max(2, round(length/(.371 if brick else .627)))
        if j % 2 == 0:
            blocks += 1
        stride = length/blocks
        # Scale and phase differ on every course to avoid straight seams.
        tx = .059*cos(j*2.691)
        f.box('Mortar', tx, .071+.0027*j, -.004, length+.066, .16, height+.008,
              .009, c=.934, chip=.449, offset=True)
        for k in range(blocks):
            u = tx + stride*(k+.5) - length*.5
            material = ('OldBrick' if k % 3 else 'RedBrick') if brick else 'TideSeaCut'
            f.box(material, u, .134+p.rng.uniform(0., .021), .013,
                  stride-p.rng.uniform(.019, .036), .093, height-.024, .011,
                  c=p.rng.uniform(.738, .976), chip=1.331, offset=True)
        # Uneven trowel tails reveal the fresh bed without scoring the tower.
        for s in (-1, 1):
            k = f.sub(tx + s*length*.5, .072, 0.)
            outline = [(-.021*s, .003), (s*.073, .006), (s*.107, height*.34),
                       (s*.071, height*.776), (.008*s, height+.001)]
            k.profile('TideMortar', outline, 0., .119, c=.924)
        f = f.sub(z=height)


def _trowel(p):
    # Pointed blade, tang and turned handle. Local +X is the handle.
    p.floorpoly('Iron', [(-.223, 0.), (-.083, -.058), (.008, -.042),
                          (.007, .049), (-.074, .061)], .009, .007, .821)
    p.rod('Iron', (-.038, 0., .006), (.059, 0., .044), .012, n=6, c=.782)
    p.rod('Cedar', (.043, 0., .039), (.183, 0., .061), .02, n=9, end=1.131)
    p.rod('Iron', (.045, 0., .039), (.072, 0., .044), .021, n=9, c=.67)


def _strike_bed(f, g, ground=False):
    # Both deck masons and the stone cutter strike the centre of the top
    # surface. This target is also used in the native animation check.
    w = 1.086 if ground else .945
    d = .343
    for s in (-1, 1):
        for t in (-1, 1):
            f.box('Wood', s*w*.345, t*.103, -.025, .083, .074, .576,
                  .006, c=.765, grain=3)
        f.beam('Cedar', (-w*.332, s*.127, .057), (w*.37, s*.127, .471), .04, .057, c=.813)
    f.box('OldDoor', 0, 0, .516, w, d, .102, .007, c=.872, grain=1)
    f.slab('TideSeaCut', 0, 0, .80, .494, .312, .196, .013,
           c=.953, offset=True, chip=.958)
    for j in range(6):
        # Tool bites at the cut edge, scribed to different depths.
        x = (j-2.5)*.066
        f.rod('TideMortar', (x, .156, .689+.032*sin(j)),
              (x+.034, .156, .746+.022*cos(j)), .004, n=4, c=.573)
    g.box('Collision', 0., 0., -.027, w, d, .646)
    g.box('Collision', 0., 0., .607, .49, .304, .193)
    f.rod('Iron', (-.417, -.113, .631), (-.312, .103, .631), .013, n=6, c=.85, end=.65)
    for j in range(11):
        a = j*2.39996
        b = f.sub(.365+.07*cos(a), .12*sin(a), .617, j*51.)
        b.box('Limestone', 0, 0, 0, .028+.01*cos(j), .016+.011*sin(j), .014, c=.849)


def _trough(f, g):
    """Raised mixing trough in a corner below the planks."""
    for x in (-.451, .451):
        f.box('TideWood', x, 0, -.061, .133, .471, .449, .012, c=.782)
    f.box('TideOldDoor', 0, 0, .349, 1.203, .53, .062, .005, c=.82)
    for s in (-1, 1):
        f.box('Cedar', 0., .234*s, .392, 1.214, .058, .267, .007, c=.712, grain=1)
        f.box('Wood', s*.531, 0., .395, .071, .411, .274, .006, c=.889, grain=2)
    f.slab('Mortar', 0, 0, .567, 1.017, .416, .169, .023, c=.889, chip=1.163)
    for j in range(9):
        t = j*2.39996
        f.round('Mortar', .36*cos(t), .077*sin(t), .523, .081, .065+.048*cos(t)*cos(t), n=8,
                c=.867+.076*sin(j))
    f.rod('Wood', (.214, -.067, .538), (.887, -.083, 1.367), .024, n=9, c=.907)
    f.beam('Iron', (.193, -.064, .474), (.269, -.064, .61), .173, .024)
    g.box('Collision', 0, 0, -.061, 1.209, .52, .726)
    g.rod('Collision', (.231, -.067, .546), (.886, -.082, 1.368), .045, n=5)


def _materials(p, q, x, y, z, rows=3):
    # Alternating split ashlar and low fired brick. Leave a wedge of
    # irregularly stacked offcuts and a trowel at the working edge.
    f, g = p.sub(x, y, z), q.sub(x, y, z)
    for i in range(rows):
        for j in (-1, 1):
            a = f.sub(j*.208, .016*sin(i+j), .134*i, 2.178*cos(i-j))
            a.box('TideSeaAsh' if i % 2 == 0 else 'OldBrick', 0, 0, -.004, .396,
                  .333, .138, .013, c=.834+.074*sin(i-j), chip=1.283, offset=True)
    _trowel(f.sub(.144, 0, rows*.134-.004, -21.))
    g.box('Collision', 0, 0, -.049, .826, .373, .134*rows+.053)


def _sheet(p, x, y, z):
    """A striped work cloth draped over a guard rail."""
    f = p.sub(x, y, z)
    # y, height and relative depth of folds from inner edge to hanging hem.
    folds = ((-.081, -.35, .026), (-.059, .001, .01), (-.021, .056, .001),
             (.037, .049, .001), (.067, -.017, .004), (.107, -.386, .034),
             (.121, -.57, .061), (.122, -.604, .063), (.129, -.686, .068))

    def at(i, j):
        t = i/15
        v, h, a = folds[j]
        return (t*1.636-.818, v+a*sin(5.724*pi*t+.317*j),
                h+.603*a*cos(4*pi*t)+.157*a*sin(7*pi*t))
    for i in range(15):
        for j in range(len(folds)-1):
            c = BLUE if (i in (1, 2, 12, 13)) != (j == 6) else TAUPE
            f.face('Linen', [at(i, j), at(i+1, j), at(i+1, j+1), at(i, j+1)], c)


def _work(p, q):
    # Narrow veneers follow the masonry surface. They neither pierce the
    # existing arrow slits nor change the walkable limits of the tower.
    _patch(p, -32.405, 4.2065, 5.535, 2.24, lifts=8)
    _patch(p, -31.0415, 2.956, 2.826, 1.919, -90., 6)
    _patch(p, -22.788, 1.33, 2.873, 3.17, lifts=7)
    _patch(p, -27.118, 1.33, 5.526, 2.677, lifts=6)
    # A local worktop centred on each exact .5 m reach. The target on
    # the stone itself stands .8 m above the prescribed heel level.
    for u, v, z in [(-32.159, 4.541, HIGH_DECK), (-22.10, 1.758, LOW),
                    (-26.587, 6.316, -.021)]:
        _strike_bed(p.sub(u, v, z), q.sub(u, v, z), z < 0.)
    _trough(p.sub(-26.339, 4.916, -.021), q.sub(-26.339, 4.916, -.021))
    _materials(p, q, -25.45, 6.037, -.021, 4)
    _materials(p, q, -23.548, 2.153, LOW, 2)
    _materials(p, q, -33.516, 4.756, HIGH_DECK, 3)
    _materials(p, q, -25.601, 4.072, -.021, 5)
    # Mortar bed, gauge line and plumb bob at the lower tower face.
    p.box('Cedar', -30.584, 2.779, LOW+.639, .337, 1.077, .08, grain=2)
    for s in (-1, 1):
        p.beam('TideOldDoor', (-31.137, 2.779+s*.39, LOW+.226),
               (-30.494, 2.779+s*.39, LOW+.662), .104, .084)
    q.box('Collision', -30.596, 2.779, LOW-.017, .359, 1.085, .758)
    p.box('Mortar', -30.589, 2.779, LOW+.717, .261, .417, .083, .018, c=.878)
    _trowel(p.sub(-30.59, 3.13, LOW+.718, 88.))
    x, y = -30.531, 2.445
    p.box('Wood', -30.765, y, LOW+1.938, .621, .039, .057, c=.88, grain=1)
    p.rod('Hawser01', (x, y, LOW+1.953), (x, y, LOW+.891), .006, n=5)
    p.lathe('Iron', x, y, LOW+.812, [(0, 0), (.067, .036), (.082, .031),
            (.106, .012)], n=10, c=.754)
    _sheet(p, -23.881, 3.798, LOW+1.032)
    _sheet(p, -33.615, 5.94, HIGH_DECK+1.032)
    # The lamp bodies and night-only wicks reuse the street lamps.
    for x, y, z, d in LAMPS:
        p.beam('Cedar', (x, y, z+.636), (x, y+d*1.172, z+.636), .074, .078)
        p.beam('Wood', (x, y, z+.311), (x, y+d*.653, z+.627), .058, .063, c=.746)
        p.rod('Iron', (x, y+d, z+.403), (x, y+d, z+.635), .011, n=7)


def _geometry():
    # Everything is in the postern frame except the two independently
    # movable meshes. Keep collision independent of the detailed art.
    art = Frame(Piece('ManganaStaging', df=False))
    q = Frame(Piece('ManganaStagingCollision', 'Proxy', cast=False, df=False, nanite=False))
    _staging(art, q)
    _stairs(art, q)
    _derrick(art, q)
    detail = Frame(Piece('ManganaMasonry', df=False))
    _work(detail, q)
    sling = Frame(Piece('ManganaSling', nanite=False, df=False))
    _basket(sling)
    line = Frame(Piece('ManganaCable', nanite=False, df=False))
    cable(line, [(0., 0., 0.), (0., 0., -1.)], .021, .986, 9)
    return art.mesh, detail.mesh, q.mesh, sling.mesh, line.mesh


def _view(name, xy, level, aim, lens, dusk, pause=1.913, warp=False):
    x, y = xy
    u, v, z = aim
    pitch = degrees(atan2(z-level-1.699, hypot(u-x, v-y)))
    yaw = YAW + degrees(atan2(v-y, u-x))
    return stop(name, *world(x, y, level), pitch, yaw, pause, warp, dusk) + [lens]


def viewpoints():
    """Actual approach and return. Only the starting pose is a teleport."""
    low, high = LOW, HIGH_DECK
    start = (-2.75, 8.615)
    near = (-17.925, 8.314)
    foot = (-19.352, WAY)
    up = (-26.194, WAY)
    turn = (-26.17, 3.161)
    output = {}
    for name, dusk in [('RepairWalk', False), ('RepairDusk', True)]:
        poses = [
            ('FromGate', start, -.012, (-29., 3.8, 4.92), 53.),
            ('AlongApron', (-13.722, 8.535), -.012, (-29.72, 4.43, 4.896), 62.),
            ('Lift', near, -.012, (-28.35, 5.61, 3.451), 66.),
            ('_Pass', (-21.578, 7.981), -.012, (-27., 5.66, 1.25), 76.),
            ('Cutter', (-23.108, 6.745), -.012, (-26.632, 6.394, 1.043), 62.),
            ('Return', (-21.578, 7.981), -.012, (-19.815, 5.46, 1.29), 78.),
            ('_Turn', near, -.012, (-18.326, 4.61, .661), 76.),
            ('ToStair', (-18.193, WAY), -.012, (*up, low+1.04), 76.),
            ('FirstStep', foot, -.012, (*up, low+1.22), 79.),
            ('Above', up, low, (-29.209, 5.11, low+.905), 76.),
            ('Joint', turn, low, (-30.401, 2.66, low+1.187), 63.),
            ('AtWork', (-23.684, 3.153), low, (-22.193, 2.126, low+1.167), 73.),
            ('TurnBack', turn, low, (-29., 4.776, low+.974), 81.),
            ('Landing', up, low, (*foot, 1.26), 74.),
            ('Paving', foot, -.012, (-18.193, WAY, .95), 79.),
            ('_Away', (-18.193, WAY), -.012, (*near, 1.37), 82.),
            ('Farewell', near, -.012, (-28.46, 4.331, 5.037), 71.),
            ('_Home', (-13.722, 8.535), -.012, (*start, 1.452), 77.),
            ('Postern', start, -.012, (0., .0, 2.84), 72.),
        ]
        output[name] = [_view(k, point, level, aim, fov, dusk,
                              .213 if k.startswith('_') else 2.66, i == 0)
                        for i, (k, point, level, aim, fov) in enumerate(poses)]
    # Separate stationary checks include the upper crew deck and two
    # matched views from the public quay. No route climbs the crew ladder.
    output['RepairDetail'] = [
        _view(k, point, level, aim, fov, night, 3.437, True)
        for k, point, level, aim, fov, night in [
            ('LiftDay', (-25.001, 8.807), -.012, (-28.74, 5.619, 3.94), 97., False),
            ('Ropes', (-27.389, 7.843), -.012, (-28.74, 6.29, 1.418), 82., False),
            ('Tower', (-30.177, 4.821), high, (-32.159, 4.791, high+1.16), 68., False),
            ('Sheave', (-29.42, 3.181), high, (-28.74, 5.82, high+1.705), 75., False),
            ('Chisel', (-23.372, 2.885), low, (-22.10, 1.874, low+1.023), 64., False),
            ('Bedding', (-28.862, 3.133), low, (-30.356, 2.705, low+1.12), 61., False),
            ('LiftNight', (-25.001, 8.807), -.012, (-28.74, 5.619, 3.94), 97., True),
            ('PublicDay', (-16.673, 25.312), -1.962, (-30.901, 4.717, 5.597), 36., False),
            ('PublicDusk', (-16.673, 25.312), -1.962, (-30.901, 4.717, 5.597), 36., True),
        ]]
    return output


def build():
    art, detail, collision, sling, line = _geometry()
    for mesh in (art, detail, collision):
        place(mesh.save(False), (*GATE, HIGH), YAW)
    place(sling.save(False), SUSPENDED, YAW, static=False, style=HOIST['sling'])
    place(line.save(False), HOIST['top'], YAW, (1., 1., HOIST['length']),
          static=False, style=HOIST['cable'])
    for x, y, z, d in LAMPS:
        at = world(x, y+d, z)
        place('LampDish', at, YAW, limit=58.)
        place('EveningWick', at, YAW, limit=51., style='Wick')
        lamp(world(x, y+d, z+.243), 'Vesper', 64, 467, 2270)
    for name, poses in viewpoints().items():
        inspection(name, poses)


def _verify():
    """Check a fresh, unsaved site against the current city and street survey."""
    import json
    import numpy as np
    from math import ceil
    from shapely import LineString, Point, box, union_all
    from shapely.affinity import rotate, translate
    from shore_plan import coast
    from sight import Probe, TriangleMesh
    from stonework import DATA, OUT, TESTS, surfaces

    scene = json.loads((DATA/'world.json').read_bytes())
    surfaces.update(scene['materials'])
    pieces = _geometry()
    art, detail, proxy, sling, line = pieces
    labels = {p.name for p in pieces}
    routes = viewpoints()
    people = WORKERS + GROUND + WITNESSES
    day, dusk = routes['RepairWalk'], routes['RepairDusk']
    assert day[0][7] and not any(s[7] for s in day[1:])
    assert day[0][1:4] == day[-1][1:4]
    assert [s[:8] for s in day] == [s[:8] for s in dusk]
    assert not any(s[8] for s in day) and all(s[8] for s in dusk)

    samples = [np.array([s[1:4] for s in routes['RepairDetail']])]
    for a, b in zip(day, day[1:]):
        start, end = np.array(a[1:4]), np.array(b[1:4])
        leg = np.linspace(start, end, 1+ceil(np.linalg.norm(end-start)/.045))
        if b[0] in ('Above', 'Paving'):
            u, _ = coast(*leg[:, :2].T)
            leg[:, 2] = HIGH-.012 + np.clip((FOOT-u)/(FOOT-HEAD), 0., 1.)*(LOW+.012)
        samples.append(leg)
    path = np.vstack(samples)
    feet = np.array([s[2:5] for s in people])
    pos = np.vstack([path, feet])
    assert np.linalg.norm(path[:, None, :]-feet[None, :, :], axis=2).min() > .7
    bounds = (pos.min(0)-[1, 1, 1], pos.max(0)+[1, 1, 5])

    def local_to_world(points):
        return np.column_stack(world(*np.asarray(points).T))

    def probe(visual, meshes):
        g = Probe(visual, bounds, lambda name, desc: name not in labels, scene)
        for mesh in meshes:
            vertices = local_to_world(mesh.P).astype('f4')
            faces = np.asarray(mesh.I)[:, :3].astype('i4')
            g.keep.append(TriangleMesh(g.engine, vertices, faces))
            g.names = np.array([*g.names[:-1], mesh.name, 'Sky'])
        return g

    body, visible = probe(False, [proxy]), probe(True, [art, detail])
    down = np.array([0., 0., -1.])
    floor = body.cast(pos+[0., 0., .245], down)[0]
    assert np.abs(floor-.245).max() < .021
    t = np.arange(48)*tau/48
    rays = np.column_stack((np.cos(t), np.sin(t), np.zeros_like(t)))
    for g in (body, visible):
        room = .19 + g.cast(pos+[0., 0., .19], -down)[0].min()
        assert room > 1.85
        clearance = np.full(len(pos), np.inf)
        for h in (.325, .419, .61, .806, 1.121, 1.39, 1.54, 1.676):
            hits = g.cast(pos[:, None, :]+[0., 0., h], rays[None, :, :])[0]
            clearance = np.minimum(clearance, hits.min(1))
        print(len(pos), 'sampled positions, headroom', round(float(room), 3),
              'm, route clearance', round(float(clearance[:len(path)].min()), 3), 'm')
        assert clearance[:len(path)].min() > .31 and clearance[len(path):].min() > .285
    for label, activity, x, y, z, yaw in people:
        if activity == 'strike':
            a = np.deg2rad(yaw)
            origin = np.array([x+.5*cos(a), y+.5*sin(a), z+.94])
            depth, hit = visible.cast(origin, down)
            assert visible.names[hit] == detail.name and abs(depth-.14) < .001, label

    load = local_to_world(np.unique(sling.P, axis=0) + [*BAY, LOAD])
    for g in (body, visible):
        assert g.cast(load, down)[0].min() > .22
        assert g.cast(load, -down)[0].min() > TRAVEL+.75
    assert abs(HOIST['top'][2]-HOIST['length']-SUSPENDED[2]-EYE) < 1e-6
    assert HOIST['length'] > TRAVEL and min(p[2] for p in line.P) == -1.

    with np.load(OUT/'MapAll.npz') as grid:
        paving = path[np.abs(path[:, 2]-HIGH) < .03]
        ix = np.rint((paving[:, 0]-grid['x'])/grid['unit']).astype(int)
        iy = np.rint((paving[:, 1]-grid['y'])/grid['unit']).astype(int)
        assert grid['reach'][iy, ix].all()
    # Conservative ground envelopes for scaffold, basket, tools and storage.
    area = union_all([box(-30.921, 1.308, -19.98, 5.599),
                      box(-29.517, 5.31, -27.984, 7.026),
                      box(-27.219, 5.769, -24.963, 6.486)])
    upper = area.union(box(-34.507, 4.066, -30.767, 6.144))

    def track(xy):
        pts = [coast(*p[:2]) for p in xy]
        return Point(pts[0]) if len(pts) == 1 else LineString(pts)

    neighbours = json.loads((OUT/'Neighbours.json').read_bytes())
    existing = []
    for rec in neighbours:
        if rec['label'] in {s[0] for s in people}:
            continue
        xy = rec['xy']
        existing.append(area.distance(track(xy+xy[:1] if len(xy) > 1 else xy)))
    cargo = []
    for item in scene['wares']['places']:
        lo, hi = scene['wares']['types'][item['kind']]['bounds']
        shape = rotate(box(*lo[:2], *hi[:2]), item['yaw']-YAW, (0., 0.))
        cargo.append(area.distance(translate(shape, *coast(*item['at'][:2]))))
    checks = []
    for file in TESTS.glob('*.json'):
        if file.stem in routes:
            continue
        stops = json.loads(file.read_bytes()).get('stops', [])
        for i, row in enumerate(stops):
            if len(row) < 8:
                continue
            leg = [row[1:4]] if i == 0 or row[7] else [stops[i-1][1:4], row[1:4]]
            low, top = min(p[2] for p in leg)-HIGH, max(p[2] for p in leg)-HIGH
            if low <= 8.85 and top >= -2.05:
                checks.append((upper if top > 1.5 else area).distance(track(leg)))
    for kind, distances in [('neighbours', existing), ('cargo', cargo), ('route legs', checks)]:
        print(len(distances), kind, 'nearest', round(min(distances), 3), 'm')
        assert min(distances) > .5


if __name__ == '__main__':
    _verify()

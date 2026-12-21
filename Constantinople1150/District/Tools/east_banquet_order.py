"""Open thresholds and the dining order, measured in the hall's own axes.

The carved birds, coffer and service door are original interpretations.
The suspended handles follow the earlier eyewitness account in EastBanquet.
"""
from math import cos, pi, sin, tau

import stonework as sw
from mason import Frame
from palace_banquet import (BAYS, VIEWS, WEST_DOOR, SERVING, STONE, WALL, RED,
                            METAL, TIMBER, TRIM, GOLD, _model, _hall, _bars,
                            _frame, _hanging, _rosette, _ribbon)

Q = 'Collision'


def service_door(p):
    """Replace exactly one window, without a projecting exterior step."""
    p.spandrel(RED, 0., 14.24, 2.651, .98, .824, 6.329, n=14)
    w = p.sub(y=14.652, a=180)
    _frame(w, 0., 0., .011, 2.651, .98, .98, .204)
    _frame(p, 0., 13.823, .011, 2.651, .98, .98, .143)
    _bars(w, 0., .415, 2.411, 2.651, .98, .98, 7)
    w.box(TIMBER, 0., .414, 2.339, 2.178, .786, .159, .015, grain=1)
    w.box('PalaceSilver', 0., .026, 2.386, 1.968, .064, .066)
    w.slab('MarbleCut', 0., .447, .013, 2.177, 1.227, .106, .014, chip=.82)
    for s in (-1, 1):
        # Each inward leaf clears the narrow return behind the window pier.
        t = w.sub(.937*s, .861, a=-93*s).sub(-.453*s, 0.)
        for i in range(4):
            t.box(TIMBER, (i-1.5)*.227, 0., .024, .222, .097, 2.282,
                  .009, c=.79+.052*i, grain=3, offset=True)
        t.beam('Cedar', (.333*s, .077, .387), (-.368*s, .077, 1.913), .111, .071)
        for h in (.246, 1.007, 2.047):
            t.box(TIMBER, 0., .074, h, .906, .082, .143, .011, grain=1)
            t.box(METAL, .08*s, -.057, h+.024, .812, .03, .084)
            for k in (-1., 0., 1.):
                t.rod('Bronze', (.08*s+.334*k, -.069, h+.071),
                      (.08*s+.334*k, -.091, h+.071), .02, n=6)
        t.rod(METAL, (-.286*s, .012, 1.151), (-.286*s, -.137, 1.151), .042)
        t.arch('Bronze', -.286*s, -.119, 1.074, .075, .033, .019, n=14, span=360)
        w.drum('Bronze', s*.953, .85, .043, .067, 2.256, n=7)
    _rosette(w, 0., -.005, 4.657, .486, 'Giallo', TRIM)


def _envelope(q):
    """Solid building fabric only. Both doors open to the surrounding paving."""
    q.slab(Q, 0., 42.5, 0., 30., 85., 3.158)
    q.slab(Q, 0., 80.367, .106, 11.984, 7.474, .143)
    q.slab(Q, 0., 80.621, .231, 11.682, 6.879, .161)
    q.box(Q, 0., .869, 2.884, 4.452, .676, 8.846)
    q.box(Q, 0., 84.12, 0., 17.982, .712, 11.74)
    q.box(Q, 0., 79.86, 4.501, 7.12, .653, 6.73)
    for y in (.877, 84.123):
        q.profile(Q, [(-8.983, 11.717), (8.983, 11.717), (0, 15.394)], y, .606)
    for side in (-1, 1):
        q.box(Q, 5.625*side, .87, 0., 6.816, .69, 11.74)
        for y in (.865, 84.135):
            q.box(Q, 11.806*side, y, 0., 5.617, .659, 6.301)
            q.profile(Q, [(side*8.412, 6.285), (side*14.682, 6.285),
                          (side*8.412, 8.29)], y, .659)
            for u in (2.915, 3.588, 7.636):
                q.box(Q, side*u, y+(-.461 if y<2. else .461), 0., .625, .625, 3.929)
        q.sub(side*2.205, 1.229, a=-side*95.7).box(
            Q, -side*1.109, -.048, 0., 2.243, .296, 2.865)
        q.box(Q, side*6.032, 79.86, 0., 4.965, .653, 11.21)
        # Raised table and its surrounding bank, kept separate from the risers.
        q.box(Q, side*2.514, 79.991, .219, 1.294, .342, 1.057)
        # Four thin, near-planar roof sheets. Keep the void below the truss.
        for x0, z0, x1, z1 in ((0., 15.642, 9.58, 11.763), (8.821, 8.318, 15.724, 6.124)):
            q.profile(Q, [(side*x0, z0), (side*x1, z1), (side*x1, z1-.193),
                          (side*x0, z0-.193)], 42.5, 86.012)
        b = q.sub(a=-90*side)
        # A solid shell between and behind the window grilles. The western
        # service door passes through both this wall and the inner arcade.
        windows = [(0.53, 84.47)] if side==1 else [
            (.53, WEST_DOOR-.98), (WEST_DOOR+.98, SERVING-.98), (SERVING+.98, 84.47)]
        for a, z in windows:
            b.box(Q, -side*(a+z)/2, 14.234, 0., z-a, .843, 6.287)
        if side<0:
            b.box(Q, WEST_DOOR, 14.24, 2.339, 1.977, .824, 3.971)
            for s in (-1, 1):
                b.box(Q, WEST_DOOR+s*.967, 13.335, .009, .204, .997, 2.311)
            b.box(Q, SERVING, 14.031, 0., 1.96, 1.367, .644)
            b.box(Q, SERVING, 14.234, 2.2, 1.96, .843, 4.087)
        for a, z in ((.55, 1.5), (82.5, 84.46)):
            b.box(Q, -side*(a+z)/2, 8.72, 0., z-a, .703, 11.811)
        for a, z in ((1.15, 3.21), (80.79, 83.84)):
            b.box(Q, -side*(a+z)/2, 11.28, 0., z-a, .621, 5.841)
        for v in BAYS:
            k = b.sub(-side*v)
            k.box(Q, 0., 8.72, 3.457, 9., .705, 8.34)
            k.box(Q, 0., 11.284, 3.095, 5.59, .434, 4.314)
            for s in (-1, 1):
                k.box(Q, 3.278*s, 8.681, 0., .824, .817, 3.464)
                k.box(Q, 2.678*s, 12.326, 0., .268, 2.955, 5.487)
                k.box(Q, 1.791*s, 11.152, 0., .927, .242, .773)
            # Curved banquette backs. Leave the standing space in front
            # of the table reachable from the arcade on either side.
            k.box(Q, 0., 12.485, 0., 5.28, 2.632, .874)
            k.drum(Q, 0., 11.286, 0., .993, .652, n=14)
        for v in VIEWS:
            b.box(Q, -side*v, 8.72, 2.793, 1.616, .692, .687)
    q.box(Q, 0., 81.861, .224, 7.221, 3.754, 1.213)
    q.drum(Q, 0., 80.15, .225, 1.371, .901, n=18)


def _bay(p):
    # Masonry behind the inner arch, up to the underside of the lean-to.
    p.spandrel(WALL, 0., 11.29, 3.105, 2.585, .357, 7.413, n=16, rise=1.897)
    for s in (-1, 1):
        p.box(WALL, s*2.681, 11.29, 3.095, .2, .357, 4.314)
        # Marble impost and a small inset tile over each green jamb.
        p.box(TRIM, s*3.288, 8.227, .522, .563, .042, 2.511)
        p.box('Cipollino', s*3.288, 8.196, .585, .464, .036, 2.374)
        _rosette(p, s*3.288, 8.173, 1.798, .221, TRIM, 'Giallo')
    p.box(TRIM, 0., 8.32, 6.588, 9., .162, .184)
    p.box('Giallo', 0., 8.281, 6.73, 9., .209, .093)
    p.box('Pavonazzetto', 0., 8.335, 6.818, 9., .139, 1.21)
    p.box(TRIM, 0., 8.288, 8.017, 9., .238, .113)
    # The laurel motif reads from the ground as an uninterrupted dark line.
    p.face('DaphneLaurel', [(-4.5, 8.244, 7.211), (4.5, 8.244, 7.211),
           (4.5, 8.244, 7.611), (-4.5, 8.244, 7.611)],
           uv=[(0.,1.),(6.,1.),(6.,0.),(0.,0.)])
    for x in (-3.211, 3.211):
        p.profile('Verde', [(x-.86, 7.414), (x, 6.842), (x+.86, 7.414),
                            (x, 7.981)], 8.225, .047)
        _rosette(p, x, 8.191, 7.414, .388, 'Giallo', STONE)
    # The applique starts against a dark porphyry ground.
    p.profile(TRIM, [(-1.067, 7.414), (0., 6.835), (1.067, 7.414),
                     (0., 7.991)], 8.214, .079)
    _rosette(p, 0., 8.164, 7.414, .491, 'Giallo', GOLD)
    # Dress the inner reveal too. At eye level the stone surrounds the bed.
    p.voussoirs('Pavonazzetto', 0., 8.164, 3.46, 3.096, .069, .147,
                n=23, rise=2.833, accent='Giallo', every=4, gap=.014)
    for s in (-1, 1):
        p.box('Giallo', 2.827*s, 11.057, .109, .105, .123, 2.767)
    # The underside of a projecting stone string was previously visible
    # through the open conch where the backing wall now meets the shell.
    p.box('Verde', 0., 11.064, 5.46, 5.496, .122, .223)


def _passage(p):
    p.spandrel('Verde', 0., 8.72, 2.167, .808, .692, 3.482, n=13, rise=.627)
    p.arch(STONE, 0., 8.331, 2.167, .808, .159, .116, n=12, rise=.627)


def _bracket(f):
    """Shielded light, hung from the wall and clear of the couch."""
    f.box(METAL,0.,0.,-.432,.148,.111,.542,.024)
    f.rod(METAL,(0.,0.,0.),(0.,-.861,0.),.028,n=7)
    f.rod(METAL,(0.,0.,-.388),(0.,-.474,0.),.019,n=7)
    for h in (-.348,.051):
        f.rod(GOLD,(0.,-.041,h),(0.,-.082,h),.034,n=6)
    f.arch(GOLD,0.,-.788,-.061,.049,.022,.017,n=12,span=360)
    f.rod(METAL,(0.,-.788,-.113),(0.,-.788,-.393),.013,n=6)
    t=f.sub(0.,-.788,-.723)
    t.lathe(METAL,0.,0.,0.,[(0.,.047),(.031,.103),(.089,.183),(.114,.183),
            (.112,.152),(.076,.111)],n=12)
    t.drum('OilInAmber',0.,0.,.072,.123,.053,n=12,top=.163)
    t.ring(GOLD,0.,0.,.121,.176,.013,n=14,sides=5)
    t.lathe('CourtWick',0.,0.,.123,[(0.,.009),(.021,.027),(.063,.021),
            (.117,0.)],n=7)
    for i in range(3):
        a=i*tau/3
        t.rod(GOLD,(.167*cos(a),.167*sin(a),.104),(0.,0.,.361),.009,n=5)
    sw.lamp(t.pt(0.,0.,.217),'Oil',137.,553.,2380.)

def _bird(p, side):
    """A chased drinking bird and curled tail, facing a central vessel."""
    def inlay(m, loop, y, d):
        p.profile(m, [(s*side, z) for s,z in loop], y, d)
    inlay('GreenSmalt', [(2.655,-.019),(3.804,.573),(3.512,-.034),
        (3.171,-.281),(2.302,-.381)], -.038, .048)
    for k in range(3):
        inlay('Giallo', [(2.253,-.323+k*.087),(3.044,-.286+k*.192),
            (3.467,.004+k*.176),(3.022,-.181+k*.188)], -.074, .034)
    inlay('Giallo', [(.472,.147),(.849,.721),(1.153,.751),(1.543,.215),
        (2.121,.134),(2.967,.265),(2.716,-.239),(2.261,-.523),(1.772,-.616),
        (1.177,-.527),(.985,-.127),(.996,.429),(.827,.479)], -.091, .061)
    inlay('PalatineVein', [(1.358,-.175),(1.497,.086),(2.747,.087),
        (2.205,-.332),(1.718,-.41)], -.134, .039)
    for k in range(4):
        inlay('BlueSmalt', [(1.515+k*.18,-.008),(1.701+k*.18,-.049),
            (1.609+k*.181,-.257+k*.027)], -.164, .027)
    for k in (1.464, 1.839):
        p.beam('Giallo', (k*side, -.081, -.414), ((k-.147)*side, -.081, -.711), .043)
        p.beam('Giallo', ((k-.146)*side, -.081, -.705), ((k-.36)*side, -.081, -.717), .034)
    _ribbon(p, side*1.039, -.142, .572, .045, .028, 'Black', 10)


def _crown(p):
    # The high end is a separate order from the short bays, with room
    # for a rig above the table and for two covered carriers beside it.
    p.box(WALL, 0., 79.86, 8.435, 16.944, .648, 2.782)
    p.box(TRIM, 0., 79.484, 8.46, 16.795, .152, 2.479)
    p.box('Verde', 0., 79.385, 8.647, 16.689, .092, 2.087)
    for h in (8.411, 10.849):
        p.box(STONE, 0., 79.433, h, 16.837, .397, .231, .031)
        p.box('Giallo', 0., 79.207, h+.1, 16.885, .076, .048)
    p.arch('Pavonazzetto', 0., 79.431, 4.48, 3.564, .469, .413, n=25, rise=2.72)
    p.voussoirs('Verde', 0., 79.177, 4.48, 3.636, .095, .249, n=29,
                accent=TRIM, every=3, rise=2.792, gap=.021)
    p.arch(GOLD, 0., 79.114, 4.48, 3.564, .076, .069, n=27, rise=2.72)
    # Two pairs in opposing directions drink from paired, two-handled cups.
    for s in (-1,1):
        p.box(WALL, s*6.041, 79.86, 6.439, 4.963, .65, 2.037)
        f = p.sub(4.146*s, 79.325, 9.708)
        for k in (-1, 1):
            _bird(f, k)
            f.arch('Giallo', .307*k, -.114, -.044, .143, .074, .056, n=14, span=360)
        f.profile(GOLD, [(-.417,.123),(.417,.123),(.262,-.177),(.074,-.316),
                         (.046,-.589),(.308,-.701),(-.308,-.701),(-.046,-.589),
                         (-.074,-.316),(-.262,-.177)], -.133, .062)
        for k in range(3):
            f.profile('BlueSmalt', [(-.066,.225+k*.166),(.066,.225+k*.166),
                                    (0.,.352+k*.166)], -.102, .048)
        u = 3.961*s
        p.box(TRIM, u, 79.385, .221, .856, .928, .356, .032)
        p.lathe('Verde', u, 79.385, .573,
                [(0.,.398),(.135,.381),(.211,.319),(3.277,.287),(3.366,.339)], n=18)
        p.drum(GOLD, u, 79.385, 3.898, .349, .121, n=16)
        p.drum('Pavonazzetto', u, 79.385, 4.003, .323, .324, n=8, top=.486)
        p.box(STONE, u, 79.385, 4.298, .995, .972, .194, .035)
        p.box('Giallo', s*6.318, 79.398, 7.209, 4.088, .432, .326, .021)
        p.box(TRIM, s*6.318, 79.322, 7.518, 4.105, .364, .184)
        _hanging(p, 4.721*s, 79.074, 7.304, 2.814, 6.381, s)
        # A brass standard to either side lights the serving stands.
        x, y = 5.061*s, 77.58
        p.lathe(METAL, x, y, .229, [(0., .341),(.078,.324),(.216,.129),(.277,.146),
                (.412,.082),(2.025,.054),(2.198,.201),(2.285,.219),(2.317,.138)], n=12)
        for h in (.579, 2.26, 2.47):
            p.drum(GOLD, x, y, h, .109 if h<2.4 else .217, .049, n=12)
        p.drum('OilInAmber', x, y, 2.519, .135, .318, n=10, top=.209)
        p.ring(METAL, x, y, 2.822, .202, .026, n=12, sides=5)
        sw.lamp(p.pt(x, y, 2.89), 'Oil', 227., 614., 2290.)
    _rosette(p, 0., 79.292, 9.708, .809, 'Giallo', GOLD)


def _hoist(p):
    """In repose. Three ropes pass through real slots and end in free rings.

    Liutprand gives the leather coverings, rings, number and purpose. The
    beam grid, axle, attachment and all dimensions are our reconstruction.
    """
    # The longitudinal bearers span existing trusses at 73.5 and 82.5.
    for s in (-1, 1):
        p.box(TIMBER, 1.747*s, 78., 10.763, .272, 9.39, .419, .012, grain=2)
        for y in (73.5, 82.5):
            p.box(METAL, 1.747*s, y, 10.723, .319, .189, 1.006)
        p.box(TIMBER, 0., 78.+s*1.049, 10.426, 3.953, .218, .371, .018, grain=1)
        p.box(TRIM, 0., 78.+s*1.049, 10.412, 4.035, .268, .064)
    # The centre panel is split around the shafts rather than intersecting them.
    for lo, hi in ((-1.84,-.842),(-.688,-.077),(.077,.688),(.842,1.84)):
        p.box(TIMBER, (lo+hi)/2, 78., 10.473, hi-lo, 1.913, .149, .012, grain=2)
    for x, y, drop in ((-.765,78.457,3.231),(.765,78.457,3.326),(0.,77.543,3.207)):
        for a,b in ((77.04,y-.081),(y+.081,78.96)):
            p.box(TIMBER, x, (a+b)/2, 10.473, .155, b-a, .149)
        p.ring('Bronze', x, y, 10.47, .14, .049, n=10, sides=6)
        # An exposed axle and cheeks above the coffer. A break in the
        # gilt winding on one cord shows the older fibre beneath it.
        for s in (-1, 1):
            p.box(TIMBER, x+.171*s, y+.173, 10.559, .096, .423, .716, .012)
        p.rod(METAL, (x-.279,y+.173,11.018),(x+.279,y+.173,11.018),.057)
        p.rod('Bronze', (x-.124,y+.173,11.018),(x+.124,y+.173,11.018),.197,n=16)
        p.rod('Rope', (x,y,drop+.14), (x,y,11.046), .037, n=7)
        p.rod('DullGold', (x,y,drop+.207), (x,y,6.711), .045, n=8)
        p.rod('DullGold', (x,y,7.294 if x<0. else 6.703), (x,y,10.436), .045)
        for k in range(11):
            h = drop+.409+k*.665
            if x<0. and 6.67<h<7.294:
                continue
            p.drum('Bronze', x, y, h, .052, .032, n=8)
        p.lathe(METAL, x, y, drop+.125,
                [(0.,.087),(.082,.104),(.127,.061),(.274,.052)], n=10)
        p.arch(GOLD, x, y, drop, .147, .047, .044, n=22, span=360)
        p.drum(GOLD, x, y, drop+.228, .089, .037, n=10)


def build(q):
    _envelope(q)
    for key, decorate in (('Arcade',_bay), ('Passage',_passage)):
        t = Frame(_model(key))
        decorate(t)
        t.mesh.save(False)
    p = _hall(_model('HighEnd'))
    for side in (-1,1):
        for y in BAYS:
            p.instance('FH_BanquetArcade', 0., y, a=-90*side)
        for y in VIEWS:
            p.instance('FH_BanquetPassage', 0., y, a=-90*side)
        for y in ((6.,42.,69.) if side<0 else (24.,60.)):
            f = p.sub(side*10.982,y,a=-90*side)
            _bracket(f.sub(2.663,0.,2.948))
        q.box(Q, side*3.961, 79.385, .218, .796, .891, 4.247)
        q.drum(Q, side*5.061, 77.58, .217, .346, 2.605, n=8)
    _crown(p)
    _hoist(p)
    p.mesh.save()

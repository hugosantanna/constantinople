"""The crossed marble walk, off-axis fountain and three beds of Onopous."""
from math import acos, atan2, ceil, cos, degrees, hypot, pi, sin, tau



def sheltered_walk(p):
    """Radial marble courses stop flush at the two crossed strips."""
    start = 18.542
    courses = ((.116,'Verde'),(.18,'Giallo'),(.275,'Proconnesian'),
               (1.447,'Cipollino'),(2.618,'Cipollino'),(2.721,'Proconnesian'),
               (2.785,'Giallo'),(2.901,'Verde'))
    for side in (-1,1):
        a = start
        for end, material in courses:
            b = start+end
            for low, high in ((-28., -20.705), (-15.295, 0.)):
                n = ceil((high-low)/1.338)
                for j in range(n):
                    t = (high-low)/n
                    p.slab(material, side*(a+b)*.5, low+t*(j+.5), -.002,
                           b-a-.003, t-.009, .021,
                           c=p.rng.uniform(.612, .799), offset=True)
            # Clip each course separately to its junction with the aisle.
            def edge(r, t):
                angle = acos(2.705/r)*t
                return (side*r*cos(angle), r*sin(angle), -.002)
            for j in range(22):
                lo, hi = (j+.004)/22, (j+.996)/22
                f = [edge(a+.002,lo),edge(b-.002,lo),
                     edge(b-.002,hi),edge(a+.002,hi)]
                p.face(material,f[::side],p.rng.uniform(.617,.806))
            a = b


def pavement(p):
    sheltered_walk(p)
    # Metals are limited to the portico. Warm stone provides the gold notes
    # underfoot. A single plane of closely fitted coloured stones makes each
    # roundel, avoiding decals and z fighting on the long approach.
    def disc(y, light, dark, petals):
        g = p.sub(y=y)
        n = petals * 4

        def points(radius):
            return [(cos(j*tau/n)*radius(j), sin(j*tau/n)*radius(j), .002)
                    for j in range(n)]

        def field(inner, outer, colour):
            for j in range(n):
                k = (j+1)%n
                g.face(colour(j), [inner[j], outer[j], outer[k], inner[k]])

        last = points(lambda j: .291)
        for j in range(n):
            g.face(dark, [(0.,0.,.002), last[j-1], last[j]])
        for radius, material in (
            (lambda j:.351, lambda j:'Giallo'),
            (lambda j:.486, lambda j:light),
            (lambda j:(1.728,1.041,.703,1.041)[j%4],
             lambda j: dark if j%4 in (0,3) else 'Giallo'),
            (lambda j:1.839, lambda j: light),
            (lambda j:1.916, lambda j:'Black'),
            (lambda j:2.078, lambda j:'Verde' if j%2 else 'Porphyry'),
            (lambda j:2.162, lambda j:'Giallo'),
            (lambda j:2.39, lambda j:'Pavonazzetto'),
            (lambda j:2.471, lambda j:'Verde'),
            (lambda j:2.7/max(abs(cos(j*tau/n)),abs(sin(j*tau/n))),
             lambda j:'Cipollino')):
            current = points(radius)
            field(last, current, material)
            last = current

    def run(x, y, angle, length):
        g = p.sub(x, y, a=angle)
        n = ceil(length / 1.34)
        for side in (-1, 1):
            for x0,x1,key in ((2.043,2.175,'Verde'),(2.175,2.232,'Giallo'),
                              (2.232,2.574,'Cipollino'),(2.574,2.70,'Porphyry')):
                g.slab(key, length*.5, side*(x0+x1)*.5, .001,
                       length-.002, x1-x0-.002, .039, c=.846)
            for i in range(n):
                for j in range(2):
                    g.slab('Proconnesian' if j==0 else 'Pavonazzetto',
                           length*(i+.5)/n, side*(j+.5)*1.021, 0.,
                           length/n-.009, 1.012, .033,
                           c=g.rng.uniform(.674,.855), offset=True)

    run(-23., -18., 0., 20.3)
    run(2.7, -18., 0., 20.3)
    run(0., -28., 90., 7.3)
    run(0., -15.3, 90., 12.6)
    run(0., 2.7, 90., 20.3)
    disc(-18., 'Proconnesian', 'Verde', 8)
    disc(0., 'Cipollino', 'Porphyry', 12)


def basin(p, q, jets):
    # The low rim and the bowl are kept separate, so the water can be seen
    # from the paths. All water is decorative and catchment is by gravity.
    p.drum('Limestone', 0., 0., -.054, 2.335, .203, 12, .787, b=.014, a=15.)
    p.drum('Porphyry', 0., 0., .147, 2.159, .089, 12, .856, b=.009, a=15.)
    p.drum('Verde', 0., 0., .227, 2.057, .377, 12, .917, a=15.)
    p.drum('Water', 0., 0., .568, 1.811, .046, 12, .845, a=15.)
    p.drum('Giallo', 0., 0., .527, 2.08, .051, 12, a=15.)
    for i in range(12):
        # Face of each slab centres on i*30 degrees. Staggering the
        # coping joints leaves a single wide block at each tap.
        g = p.sub(a=i*30.)
        g.lathe('Pavonazzetto' if i%3 else 'Giallo', 0., 0., .574,
                [(0.,1.716), (0.,2.105), (.081,2.13), (.164,2.122),
                 (.188,2.099), (.188,1.758), (.151,1.736), (0.,1.716)],
                n=2, a=-14.88, span=29.76, caps=False, smooth=False, c=.949)
        g.box('Giallo', 1.987, 0., .296, .034, .862, .172)
        for j in (-1,0,1):
            g.sub(2.004,j*.272,a=90.).profile(
                'Porphyry', [(-.118, .382), (0.,.31), (.118,.382), (0.,.461)],
                0., .022)
        g.rod('CarvedGold', (2.012,0.,.386), (2.032,0.,.386), .036, n=8)

    q.drum('Collision', 0., 0., -.055, 2.329, .214, 12, a=15.)
    q.drum('Collision', 0., 0., .142, 2.108, .625, 12, a=15.)
    q.drum('Collision', 0., 0., .735, .715, .775, 12)
    q.drum('Collision', 0., 0., 1.49, .242, .373, 10)
    p.lathe('Cipollino', 0., 0., .528, [(0., .48), (.14,.447),
            (.18,.293), (.245,.242), (.36,.222), (.506,.199),
            (.604,.229), (.687,.329)], n=18)
    p.lathe('GreenCopper', 0.,0.,1.19, [(0.,.288),(.048,.41),(.207,.665),
            (.302,.708),(.316,.658), (.25,.621), (.126,.317)],
            n=24, smooth=False)
    p.ring('CarvedGold', 0., 0., 1.47, .691, .027, n=24, sides=5)
    p.drum('Water', 0., 0., 1.375, .634, .094, 24)
    p.lathe('Bronze', 0., 0., 1.44, [(0.,.237),(.116,.178),(.182,.111),
            (.261,.153),(.355,.085),(.424,.01)], 12, smooth=False)
    for i in range(4):
        g = p.sub(a=i*90.)
        j = jets.sub(a=i*90.)
        g.rod('Bronze', (.633,0.,1.438),(.777,0.,1.438),.067,n=10)
        g.rod('Gilt', (.756,0.,1.438),(.784,0.,1.438),.075,n=10)
        end = (.762,0.,1.438)
        for n in range(1,10):
            u = n/9.
            start, end = end, (.762+.585*u, 0., 1.438+.106*u-.939*u*u)
            j.rod('Jet', start, end, .026-.01*u, n=6)
        for n in (1,2):
            g.ring('Water', 1.347, 0., .614, n*.111, .006, 18, sides=4, c=.941)


def bed(p, q, x, y, a, b, clip):
    """Low curbs keep the planted ground out of the pedestrian circuits."""
    g, h = p.sub(x,y), q.sub(x,y)
    rim = [(-a+clip,-b), (a-clip,-b), (a,-b+clip), (a,b-clip),
           (a-clip,b), (-a+clip,b), (-a,b-clip), (-a,-b+clip)]
    g.floorpoly('PeninsulaTurf', rim, .371, .434, .746)
    h.floorpoly('Collision', rim, .445, .497)
    for u,v in zip(rim, rim[1:]+rim[:1]):
        dx, dy = v[0]-u[0],v[1]-u[1]
        length = hypot(dx,dy)
        r = g.sub(*u, a=degrees(atan2(dy,dx)))
        r.box('OldBrick', length/2,0.,-.045,length+.087,.266,.417, c=.793)
        parts = ceil(length / 1.12)
        for i in range(parts):
            r.box('Proconnesian', length*(i+.5)/parts,0.,.34,
                  length/parts-.006,.306,.111,.012,c=g.rng.uniform(.655,.916),
                  chip=.87, offset=True)

    for j in range(31):
        u = g.rng.uniform(-a+.41, a-.41)
        v = g.rng.uniform(-b+.41, b-.41)
        if abs(u)+abs(v)>a+b-clip-.531 or u*u+v*v<.41:
            continue
        kind = ('GroveGrass', 'GroveFern', 'GroveRush', 'GroveFern')[j%4]
        g.instance(kind, u, v, .354, j*41., k=g.rng.uniform(.727,1.179), limit=70.)
        if j%4==0:
            g.instance('Bloom1', u-.21, v+.19, .356, j*127., k=1.745, limit=39.)


def plant(p, q):
    # An asymmetric pair at the foot of the walk frames the portico
    # without obscuring the view all the way to Daphne.
    for side in (-1, 1):
        x = 8.17*side
        bed(p,q,x,7.58,3.824,3.55,1.855)
        p.instance('GroveCypressLean' if side==1 else 'GroveCypressHigh',
                   x, 7.58, .337, 47.*side, k=.868 if side==1 else .68, limit=216.)
        q.drum('Collision', x, 7.58, .31, .257, 4.09, n=8)
        for y in (5.508, 9.648):
            p.instance('GroveBramble', x-.928*side, y, .346, y*71., k=1.229, limit=113.)
    bed(p,q,9.75,-8.6,3.239,3.189,1.988)
    for key in ('FigBark', 'FigLeaves'):
        p.instance(key, 9.75, -8.6, .352, 46., k=1.198, limit=165.)
    q.drum('Collision', 9.75, -8.6, .349, .287, 2.25, n=9)


def furnishings(p, q):
    for x, y, yaw in ((-13.45, -8.36, 90.), (9.51,-4.57,0.), (12.2,-12.534,180.)):
        p.instance('CivicBenchGarden', x, y, -.009, yaw, limit=94.)
        q.sub(x,y,a=yaw).box('Collision', 0.,0.,-.037, 2.117,.615,.549)
    # A rinse bucket and two different clay pitchers are set aside for
    # the next delivery. Their individual bodies follow the surface.
    for item, x, y, angle, radius, height in (
        ('Bucket', -11.48,-8.07, -13., .153,.46),
        ('Amphora_Tall', -11.38,-7.42, 65., .151,.719),
        ('Jug', -11.326,-7.707, 75., .09,.244),
        ('Basket_Shallow',10.96,-4.541, -49., .285,.131),
        ('Basket_Round',11.378,-4.943, 96., .212,.49)):
        p.instance('Ware_'+item, x, y, -.009, angle, limit=47.)
        q.drum('Collision', x, y, -.018, radius, height, n=8)
    # Sea-green glass-like wet sheen across the spill and a scattering of
    # fallen leaves catch the low grazing sun at the foot of the trees.
    for j in range(24):
        a = j*2.4
        x = -8.7+cos(a)*(2.17+.331*sin(j*2.))
        y = -8.35+sin(a)*(2.11+.484*cos(j*3.))
        p.sub(x,y,-.006,j*137.).face('GroveRainPool',
                [(-.1,0.,0.),(-.008,-.066,0.),(.071,-.038,0.),(.116,.047,0.),
                 (-.011,.06,0.)], .732)
    for j in range(66):
        x = p.rng.uniform(5.,14.)
        y = p.rng.uniform(-4.08,-2.974)
        u = p.sub(x, y, -.006, j*135., p.rng.uniform(.527,1.451))
        u.face('GroveFallenLeaf', [(-.061,0.,.002),(.007,-.024,.004),(.047,0.,.001),
               (.021,.019,.004)], c=.843)


def garden(p, q, jets):
    basin(*(g.sub(-8.7,-8.35) for g in (p,q,jets)))
    plant(p, q)
    furnishings(p, q)

"""Stoudios at Psamathia. These two small yards are original settings.

A. The Istanbul Documentation Project locates Stoudios in Psamathia near
the Golden Gate [1]. The colophon of British Library Add MS 19352, f. 208r,
ties a manuscript of 1066 to a priest of this monastery and its abbot [2].
The gold initials on its pages suggested small flecks of colour here.

C. A skin under tension and a curved knife draw on the general parchment
process [3]. The Getty shows a modern frame. Flush boards, rounded spine,
ties and metal fittings follow a comparative account of Byzantine books [4].

D. The colours, woodwork, tools and marks are invented. The location of
outdoor work near the monastery in 1150 is conjectural (E). The two yards
do not establish either workshop boundaries or an exact trade distribution.

[1] https://mcid.mcah.columbia.edu/istanbul-documentation-project/imrahor-camii-monastery-saint-john-stoudios
[2] https://searcharchives.bl.uk/catalog/032-002169239
[3] https://www.getty.edu/art/exhibitions/making/
[4] https://guildofbookworkers.org/sites/default/files/standards/2010-Burke_Michael.pdf
"""
from math import cos, hypot, pi, sin

TITLE = 'Stoudios in Psamathia'
STORY = 'Pale skins catch the light while a scribe waits for the ink to dry.'
SOURCES = (
    'https://mcid.mcah.columbia.edu/istanbul-documentation-project/imrahor-camii-monastery-saint-john-stoudios',
    'https://searcharchives.bl.uk/catalog/032-002169239',
    'https://www.getty.edu/art/exhibitions/making/',
    'https://guildofbookworkers.org/sites/default/files/standards/2010-Burke_Michael.pdf',
)
MOTIFS = ('Parchment stretcher and crescent knife', 'Open psalter and clasped binding')

CREAM = (248, 231, 183, 255)
PARCHMENT = (231, 206, 151, 255)
RUSSET = (139, 51, 44, 255)
BLUE = (51, 83, 109, 255)
INK = (52, 48, 59, 255)
GILT = (244, 183, 77, 255)


def _skin(f):
    # Outline advances clockwise in XZ, each strained point tethered to
    # the corresponding peg. Shallow scallops form between the pulls.
    tethers = (
        (-.50, 1.91, -.67, 2.16), (-.16, 2.025, -.18, 2.16),
        (.16, 2.011, .17, 2.16), (.49, 1.927, .68, 2.16),
        (.685, 1.84, .91, 1.895), (.509, 1.54, .91, 1.581),
        (.462, 1.24, .91, 1.23), (.589, .969, .91, .91),
        (.714, .738, .91, .63), (.488, .613, .65, .422),
        (.092, .657, .13, .422), (-.178, .637, -.217, .422),
        (-.503, .593, -.62, .422), (-.706, .701, -.91, .606),
        (-.544, 1.013, -.91, .971), (-.459, 1.3, -.91, 1.3),
        (-.593, 1.564, -.91, 1.543), (-.694, 1.818, -.91, 1.883),
    )
    edge = []
    for i, (x, z, u, h) in enumerate(tethers):
        y = .072 + .019*sin(i*1.45)
        f.rod('Cedar', (u,.038,h), (u,.144,h), .021, c=.91, n=6)
        for s in (-1, 1):
            dx, dz = (.021, 0.) if abs(u) < .9 else (0., .021)
            f.rod('Rope', (u+s*dx,.11,h+s*dz), (x,y+s*.008,z), .009, n=4)
        f.rod('Linen', (x,y-.02,z), (x,y+.022,z), .022, n=5, c=PARCHMENT)
        edge.append((x,y,z))
        a,b = tethers[(i+1) % len(tethers)][:2]
        edge.append((.461*(x+a), .044+.009*cos(i), 1.31+.461*(z+b-2.62)))

    def middle(pt):
        x,y,z = pt
        return x*.748, .036+.16*(y-.06), 1.31+.748*(z-1.31)

    # Tension creases the rim. The central writing area stays flat.
    def outer(i):
        a = edge[(i-1) % len(edge)]
        b = edge[(i+1) % len(edge)]
        x,y,z = edge[i % len(edge)]
        tangent = b[0]-a[0], b[1]-a[1], b[2]-a[2]
        dx,dy,dz = tangent
        radial = y-.036
        rise = radial/.19
        nx = -.65*rise*x + .43*dy*dz
        nz = -.65*rise*(z-1.31) - .43*dy*dx
        l = hypot(nx,1.,nz)
        return nx/l, 1./l, nz/l

    centre = (.013,.021,1.31)
    flat = (0.,1.,0.)
    for i,a in enumerate(edge):
        b = edge[(i+1) % len(edge)]
        m,n = middle(a),middle(b)
        f.face('Linen', [centre,m,n], CREAM, normal=flat)
        f.face('Linen', [m,a,b,n], [CREAM,PARCHMENT,PARCHMENT,CREAM],
               normal=[flat,outer(i),outer(i+1),flat])


def _knife(f):
    # Two loops support the wooden grip of a crescent blade.
    f.rod('Wood', (-.225,.154,.362),(.225,.154,.362),.026,n=8,c=.81)
    for s in (-1,1):
        f.rod('Cedar',(s*.159,.024,.446),(s*.159,.135,.446),.019,n=6)
        for j in (-1,1):
            f.rod('Rope',(s*.159,.115,.449),(s*.159,.154+j*.023,.36),.008,n=4)
        f.rod('Iron',(s*.118,.154,.365),(s*.118,.154,.286),.012,n=6)
    arc = [(x,.173+3.7*x*x) for x in (.183,.145,.096,.053,0.,-.053,-.096,-.145,-.183)]
    f.profile('Iron', [(-.18,.309),(.18,.309)] + arc, .154,.009,c=.95)


def _scraps(f):
    # Short curled strips in a rush basket below the crossbar.
    f.lathe('Basket',0,0,0,[(-.27,.133),(.24,.223),(.278,.236),(.282,.21),
                             (.21,.193),(.09,.104)],n=11,c=.795,caps=False)
    f.drum('Basket',0,0,.063,.113,.041,n=10,c=.445)
    for j in range(6):
        r = f.sub(a=j*137.)
        def point(t,s):
            return (.104*cos(t), .026*s+.063*sin(t), .071+(.187+.051*(j%3))*sin(t))
        for i in range(5):
            a,b = i*.54, (i+1.)*.54
            r.face('Linen', [point(a,-1),point(b,-1),point(b,1),point(a,1)],
                   PARCHMENT if j%2 else CREAM)


def _stretcher(f):
    for s in (-1,1):
        x = .91*s
        f.box('Wood',x,0,-.42,.137,.151,2.751,b=.009,c=.58,grain=3)
        f.box('Cedar',x,0,-.376,.167,1.08,.507,c=.649,grain=2)
        for y in (-.489,.489):
            f.beam('Wood',(x,y,.115),(x,0,.531),.085,.08,c=.731)
    for z in (.422,2.16):
        f.box('Wood',0,0,z-.062,2.184,.14,.124,c=.672,grain=1)
    _skin(f)
    _knife(f)
    _scraps(f.sub(-.492,.322))


def _runner(f):
    # Striped linen drapes across the near edge of the worktop.
    f.face('Linen',[(-.235,-.381,.875),(.235,-.381,.875),
                    (.235,.382,.875),(-.235,.382,.875)],BLUE)

    def pleat(u,v):
        wave = sin(5*pi*u)*cos(v)
        return (.235*u+.018*v*wave, .382+v*(.064+.037*wave),
                .875-v*(.572+.034*cos(.5*pi*u)+.021*wave))

    widths = (0.,.684,.712,.748,.847,.874,.921,.958,1.)
    for i in range(18):
        a,b = i/9.-1.,(i+1)/9.-1.
        colours = (BLUE,PARCHMENT,BLUE,RUSSET if i%3 else GILT,BLUE,PARCHMENT,BLUE,RUSSET)
        for j,colour in enumerate(colours):
            c,d = widths[j:j+2]
            f.face('Linen',[pleat(a,c),pleat(b,c),pleat(b,d),pleat(a,d)],colour)


def _binding(f):
    # Flush boards, curved leather back, two straps, four small bosses.
    f.box('Linen',0.,0.,.016,.364,.256,.074,c=PARCHMENT)
    for z in (-.001,.089):
        f.box('Linen',0.,0.,z,.365,.257,.019,c=RUSSET)
    f.rod('Linen',(-.181,-.113,.053),(.181,-.113,.053),.055,n=12,c=RUSSET)
    for x in (-.128,.128):
        f.box('Linen',x,.13,.008,.023,.011,.089,c=INK)
        f.rod('UmberBronze',(x,.12,.098),(x,.151,.098),.008,n=8)
        # Small loops over the fore-edge pins.
        for k in range(8):
            def clasp(t,r,y):
                return (x+r*cos(t),y,.098+r*sin(t))
            a,b = k*pi/4, (k+1)*pi/4
            f.face('UmberBronze',[clasp(a,.016,.144),clasp(a,.009,.144),
                                 clasp(b,.009,.144),clasp(b,.016,.144)])
            f.face('UmberBronze',[clasp(a,.016,.144),clasp(b,.016,.144),
                                 clasp(b,.016,.133),clasp(a,.016,.133)])
        for y in (-.082,.082):
            f.drum('UmberBronze',x,y,.107,.013,.009,n=7,top=.008)
    # Four leaves and a dark lozenge pressed into the leather.
    ring = [(0.,-.084,.108),(.093,0.,.108),(0.,.084,.108),(-.093,0.,.108)]
    for i,(a,b) in enumerate(zip(ring,ring[1:]+ring[:1])):
        f.beam('Linen',a,b,.007,.003,c=(88,36,29,255))
        leaf = f.sub(a=i*90.)
        leaf.floorpoly('Linen',[(.006,.0),(.036,-.012),(.059,.0),(.036,.012)],
                       .111,.004,c=(184,82,42,255))
    f.drum('UmberBronze',0,0,.107,.011,.007,n=7,top=.006)


def _desk_book(f):
    # The holder slopes toward the reader. Its top is z=.127-.4*y.
    f.sub(a=90.).profile('Cedar',[(-.245,-.004),(.245,-.004),(.245,.029),(-.245,.225)],
                         0.,.69,c=.695)
    f.sub(a=90.).profile('Linen',[(-.204,.207),(.204,.044),(.204,.062),(-.204,.225)],
                         0.,.594,c=RUSSET)
    f.box('Wood',0,.218,.028,.653,.029,.057,c=.75,grain=1)
    for s in (-1,1):
        # One page rises from the gutter and falls towards its fore edge.
        heights = ((.0,.162),(.029,.184),(.068,.192),(.25,.187),(.295,.176))
        def point(x,y,h):
            return (x*s,y,h-.4*y)
        for (a,z),(b,h) in zip(heights,heights[1:]):
            for y in (-.204,.204):
                side = [point(a,y,.142),point(b,y,.142),point(b,y,h),point(a,y,z)]
                f.face('Linen',side if s*y<0. else side[::-1],PARCHMENT)
            if a==.068:
                continue
            leaf = [point(a,-.204,z),point(b,-.204,h),point(b,.204,h),point(a,.204,z)]
            f.face('Linen',leaf if s==1 else leaf[::-1],CREAM)
        fore = [point(.295,-.204,.142),point(.295,.204,.142),
                point(.295,.204,.176),point(.295,-.204,.176)]
        f.face('Linen',fore if s==1 else fore[::-1],PARCHMENT)

        # Cut marks into the same surface as the page, so no ink decals
        # can shimmer or lift away from the paper in grazing light.
        def patch(x1,x2,y1,y2,colour):
            # Both leaves read left to right from the street.
            if s>0:
                x1,x2 = .318-x2,.318-x1
            def leaf(x,y):
                return point(x,y,.192-(x-.068)*.005/.182)
            row = [leaf(x1,y1),leaf(x2,y1),leaf(x2,y2),leaf(x1,y2)]
            f.face('Linen',row if s==1 else row[::-1],colour)

        patch(.068,.25,-.204,-.166,CREAM)
        for i in range(13):
            y = -.166+i*.024
            h = .007 if i else .011
            cut = .217+.021*sin(4*i+s)
            tone = BLUE if i==7 else INK
            # Abstract initials and broken lines follow the curve of the leaf.
            if i==0:
                for j in range(13):
                    patch(.068+.014*j,.082+.014*j,y,y+h,(GILT,BLUE,RUSSET,BLUE)[j%4])
                patch(.068,.25,y+h,y+.024,CREAM)
                continue
            initial = i in (1,2,7)
            size = .026 if initial else .008
            x1,x2 = .068,.068+size
            patch(x1,x2,y,y+.024,(RUSSET if i==1 else GILT) if initial else CREAM)
            lo,hi = x2,.25
            space = .154+.026*sin(i*6.94+s)
            last = min(cut,hi-.004) if (i+s)%5 else .194
            patch(lo,space,y,y+h,tone)
            patch(space,space+.006,y,y+h,CREAM)
            patch(space+.006,last,y,y+h,tone)
            patch(last,hi,y,y+h,CREAM)
            patch(lo,hi,y+h,y+.024,CREAM)
        patch(.068,.25,.146,.204,CREAM)


def _inks(f):
    for i,(x,y) in enumerate(((.0,.0),(.123,.071))):
        f.lathe('Pottery',x,y,0,[(-.005,.053),(.069,.062),(.092,.035),(.107,.035),
                               (.11,.026),(.077,.024)],n=9,c=.867 if i else .73,caps=False)
        f.drum('Linen',x,y,.082,.025,.009,n=8,c=RUSSET if i else INK)
    for i in (-1.,1.):
        f.rod('Cedar',(i*.008,0.,.087),(i*.071,-.04,.304+i*.04),.007,n=6,c=.93)


def _scribe(f):
    for s in (-1,1):
        for y in (-.276,.276):
            f.box('Wood',s*.768,y,-.412,.088,.085,1.247,c=.566,grain=3)
            f.beam('Cedar',(.77*s,y,.46),(.486*s,y,.799),.061,.057,c=.642)
        f.box('Wood',s*.768,0,.176,.075,.684,.09,c=.59,grain=2)
        f.box('Wood',0,s*.276,.747,1.675,.069,.077,c=.728,grain=1)
    f.box('Wood',0,.0,.216,1.586,.059,.077,c=.54,grain=1)
    f.box('Cedar',0.,0.,.812,1.808,.76,.061,b=.007,c=.766,grain=1)
    _runner(f.sub(-.571))
    _binding(f.sub(-.571,.108,.875,a=6.))
    _desk_book(f.sub(.055,-.006,.874,a=-4.))
    _inks(f.sub(.587,-.079,.874,a=7.))
    # Thin trimming knife beside the two pigments.
    q = f.sub(.622,.182,.873,a=-9.)
    q.rod('Wood',(.0,0.,.016),(.158,0.,.016),.017,n=8,c=.793)
    q.rod('UmberBronze',(-.012,0.,.016),(.014,0.,.016),.019,n=7)
    q.floorpoly('Iron',[(-.01,-.01),(-.131,-.01),(-.168,-.003),
                         (-.114,.015),(-.01,.015)],.016,.01,c=.952)


def make(p,variant):
    if variant == 0:
        _stretcher(p)
    elif variant == 1:
        _scribe(p)
    else:
        raise ValueError(variant)

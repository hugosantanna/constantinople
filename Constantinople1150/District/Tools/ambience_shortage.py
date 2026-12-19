"""The mender's lane, an invented street story set around 1150.

B  Household scarcity features in the twelfth-century Ptochoprodromic
   poems. Garland [1] discusses their humour and exaggeration. They cannot
   identify a poor district, give a crime rate or locate either scene.
C  The tenth-century Byzantine panel at the Met [2] fits a casket lock
   plate. Only the principle of a fastened wooden box is borrowed.
C  A bronze tetarteron of 1092–1118 in the Smithsonian [3] is 20.2 mm
   across. Our plain discs share that diameter. Their thickness has been
   increased for visibility and the historical dies are omitted.
C  The Getty's fourth-century wheeled horses from Egypt [4] are a distant
   comparison for a simple plaything, centuries earlier and elsewhere.
D  The family, toy design, patched shelter, wool coat, cloth stall, forced
   till and missing goods are fictional. The two scenes share a torn strip
   of madder-red cloth. Neither scene assigns the theft to any community.
"""
from math import atan2, cos, pi, sin

TITLE = "The mender's lane"
STORY = 'Someone has mended the little horse’s wheel, but the cloth seller’s till stands splintered and empty.'
SOURCES = (
    'https://researchers.une.edu.au/en/publications/the-rhetoric-of-gluttony-and-hunger-in-twelfth-century-byzantium-5/',
    'https://www.metmuseum.org/art/collection/search/464017',
    'https://americanhistory.si.edu/collections/object/nmah_925094',
    'https://www.getty.edu/art/collection/object/103ZGQ',
)
MOTIFS = ('A patched coat and a little wooden horse', 'The cloth seller’s broken till')

_MADDER = (151, 67, 68, 255)
_FADE = (165, 105, 94, 255)
_WOAD = (66, 83, 105, 255)
_HEM = (51, 60, 72, 255)
_FLAX = (230, 207, 155, 255)
_MOSS = (115, 129, 93, 255)


def _horse(p):
    # Both surviving wheels on the far side and one on the near side are
    # dark wood. A pale replacement and a fresh peg mark a careful repair.
    for x in (-.107, .107):
        p.rod('Wood', (x, -.083, .046), (x, .083, .046), .012, n=6, c=.56)
        for s in (-1, 1):
            new = s > 0 and x > 0
            p.rod('Cedar' if new else 'Wood', (x, .043*s, .046),
                  (x, .067*s, .046), .047, n=9, c=.99 if new else .44)
            p.rod('Cedar', (x, .064*s, .046), (x, .078*s, .046),
                  .015, n=6, c=.64 if new else .94)
    p.box('Wood', 0., 0., .046, .314, .088, .023, c=.73)
    p.profile('Cedar', [(-.133, .067), (-.124, .158), (-.142, .206),
                        (-.175, .155), (-.182, .166), (-.157, .233),
                        (-.104, .244), (.04, .225), (.087, .308),
                        (.089, .335), (.115, .312), (.136, .332),
                        (.145, .298), (.192, .262), (.179, .232),
                        (.121, .25), (.107, .188), (.13, .067),
                        (.093, .067), (.065, .154), (-.073, .153), (-.096, .067)],
              0., .045, c=.97)
    p.profile('Linen', [(-.071,.237), (-.022,.253), (.027,.237),
                        (.026,.185), (-.022,.17), (-.068,.185)], 0., .059, c=_MADDER)
    p.profile('Linen', [(-.069,.193), (-.022,.18), (.026,.193),
                        (.026,.185), (-.022,.172), (-.068,.185)], 0., .061, c=_FLAX)
    p.rod('Wood', (.133, -.024, .278), (.133, .024, .278), .007, n=6, c=.19)
    cord = ((.151,.0,.06), (.215,.021,.005), (.245,.041,.004),
            (.278,.072,.004), (.318,.115,-.034), (.316,.124,-.143))
    for a,b in zip(cord, cord[1:]):
        p.rod('Rope', a, b, .004, n=4)


def _coat(p):
    # A pair of through-pegs holds the shoulders, leaving the neck open.
    p.rod('Wood', (-.93, -.148, 1.88), (.93, -.148, 1.88), .032, n=7, c=.67)
    for s in (-1, 1):
        p.rod('Wood', (.202*s, -.16, 1.88), (.202*s, .066, 1.90), .017, n=5, c=.68)
    side = [(.104, 1.966), (.314, 1.92), (.453, 1.759), (.684, 1.294),
            (.526, 1.212), (.30, 1.606), (.267, 1.43), (.346, .954),
            (.208, .93), (.025, .95)]
    outline = [(0., 1.79), *side, (0., 1.04), *((-x,z) for x,z in side[::-1])]
    p.profile('Linen', outline, 0., .075, c=_WOAD)
    for s in (-1, 1):
        p.beam('Linen', (0., .041+.001*s, 1.79), (s*.109, .041, 1.965), .013, .025, c=_FLAX)
        p.beam('Linen', (.605*s, 0., 1.235), (.578*s, 0., 1.298), .094, .186, c=_MADDER)
        # Narrow ridges at shoulder and armpit, broad folds at the hem.
        for u,v,w in (((.117,1.935), (.224,1.715), (.187,1.934)),
                      ((.231,1.872), (.381,1.721), (.302,1.899)),
                      ((.285,1.633), (.141,1.483), (.275,1.57))):
            mid = ((u[0]+w[0])*.5*s, .074, (u[1]+w[1])*.5)
            point = (v[0]*s, .037, v[1])
            p.face('Linen', [(u[0]*s,.037,u[1]), mid, point], (72,91,114,255))
            p.face('Linen', [mid, (w[0]*s,.037,w[1]), point], _HEM)
            p.face('Linen', [mid, (u[0]*s,.037,u[1]), (w[0]*s,.037,w[1])], _WOAD)
        x = .148*s
        pleat = ((x, .037, 1.21 if s>0 else 1.532), (x-.067, .037, .95),
                 (x, .082, .931), (x+.058, .037, .949))
        p.face('Linen', [pleat[0], pleat[2], pleat[1]], _HEM)
        p.face('Linen', [pleat[0], pleat[3], pleat[2]], _WOAD)
        p.face('Linen', [pleat[1], pleat[2], pleat[3]], _WOAD)
    p.box('Linen', 0., .037, 1.026, .026, .018, .767, c=_HEM)
    for z in (1.676, 1.715, 1.754):
        p.box('Linen', 0., .049, z, .064, .013, .009, c=_FLAX)
    # Elbow and pocket are darned with scraps from different garments.
    p.profile('Linen', [(-.59, 1.454), (-.505, 1.605), (-.395, 1.546),
                        (-.48, 1.395)], .041, .012, c=_MOSS)
    p.profile('Linen', [(.078, 1.227), (.282, 1.249), (.262, 1.435),
                        (.059, 1.417)], .041, .012, c=_MADDER)
    for i in range(5):
        for x, sign in ((.076, -1), (.279, 1)):
            a, z = x-.017*i/4, 1.256+.037*i
            p.beam('Linen', (a-.015*sign, .049, z), (a+.011*sign, .038, z+.009),
                   .008, .007, c=_FLAX)
        x, z = -.582+.017*i, 1.465+.029*i
        p.beam('Linen', (x-.012, .038, z), (x+.025, .049, z-.019),
               .008, .008, c=_FLAX)


def _shelter(p):
    # The salvaged uprights are unequal. A sagging ridge and two seams
    # tie the canvas to the lean-to, with a whole corner sewn back on.
    def cloth(i, j):
        t = i/14.
        x = 2.67*t-1.335
        if j <= 3:
            v = j/3.
            return (x, -.516+1.018*v, 2.59+.13*x-.344*v
                    -(.095+.044*sin(pi*v))*sin(pi*t)-.056*sin(pi*v))
        a, b, h = cloth(i, 3)
        return (a, b+.065+.027*cos(5*pi*t), h-.125-.057*sin(11*pi*t)**2)

    for s in (-1, 1):
        x = 1.244*s
        rear, front = 2.57+.13*x, 2.201+.13*x
        p.beam('Wood', (x+.023*s, -.48, -.51), (x, -.484, rear+.103), .104, .118, c=.67)
        p.beam('Wood', (x-.062*s, .515, -.48), (x, .493, front+.076), .096, .092, c=.767)
        p.beam('Wood', (x, -.498, rear-.056), (x, .526, front-.039), .081, .077, c=.756)
        for z in (front-.132, front-.106, front-.084):
            p.drum('Rope', x, .494, z, .074, .021, n=7)
        p.beam('Cedar', (x, -.477, rear-.556), (x, .163, rear-.311), .077, .067, c=.82)
    for j in (0, 3):
        for i in range(0, 14, 2):
            a, b = cloth(i, j), cloth(i+2, j)
            width = .052 if i%4 else .055
            p.beam('Wood', (*a[:2], a[2]-.024), (*b[:2], b[2]-.024), width, .053, c=.57)
    for i in range(14):
        for j in range(4):
            mat, tint = 'Sackcloth', (.98, .82, .924, .86)[i//4]
            if (i in (2, 3, 4) and j in (2, 3)) or (i == 9 and j == 0):
                mat, tint = 'Linen', _FADE
            elif (i in (10, 11, 12) and j in (1, 2)) or i == 0:
                mat, tint = 'Linen', _MOSS
            p.face(mat, [cloth(i, j), cloth(i+1, j), cloth(i+1, j+1), cloth(i, j+1)], tint)
    for x in (-1.104, -.898, -.686, -.473, -.26, -.044, .164, .37, .571, .787, .997):
        p.box('Wood', x, -.451, -.49, .198, .054, 1.566+.07*sin(x*19), c=.63+.117*cos(x*13))
    p.box('Cedar', 0., -.401, .913, 2.449, .089, .095, c=.484, grain=1)
    p.beam('Wood', (-1.24, -.316, 1.885), (1.239, -.316, 1.885), .257, .091, c=.769)
    _coat(p.sub(-.258, -.179))
    p.box('Bedrock', .766, .015, -.468, .534, .533, .939, c=.791)
    p.box('Cedar', .767, .016, .449, .716, .542, .067, b=.009, c=.888)
    _horse(p.sub(.748, .111, .516, a=13.))


def _till(p):
    # The torn-out lip of the front board leaves fresh wood visible. The
    # inside of the casket is lined, with an unweathered patch on the bottom.
    p.box('Wood', 0., 0., -.002, .858, .469, .052, c=.5)
    p.box('Wood', 0., -.21, .045, .836, .041, .227, c=.6)
    for s in (-1, 1):
        p.box('Wood', .398*s, 0., .044, .043, .406, .229, c=.742)
        p.box('Iron', .339*s, .236, .013, .046, .016, .256, c=.731)
    p.box('Linen', 0., 0., .047, .761, .389, .008, c=_WOAD)
    p.box('Linen', -.039, .022, .054, .447, .22, .003, c=(119, 132, 149, 255))
    b = [(-.419, .043), (.419, .043), (.419, .27), (.124, .27),
         (.067, .218), (.052, .256), (.014, .147), (-.006, .193),
         (-.023, .165), (-.074, .246), (-.118, .202), (-.174, .27), (-.419, .27)]
    p.profile('Wood', b, .212, .041, c=.738)
    for x, z, x1, z1 in ((-.154, .253, -.064, .17), (-.072, .222, -.024, .15),
                         (.026, .167, .084, .265), (.049, .201, .125, .266)):
        p.beam('Cedar', (x, .229, z), (x1, .245, z1), .021, .017, c=1.)

    # Raised lid. Iron hinges on the far edge still hold, the front
    # strap has lost its nails and an empty mortise is exposed.
    p.beam('Wood', (0., -.213, .255), (0., -.309, .708), .851, .038, c=.786)
    for s in (-1, 1):
        p.beam('Iron', (.292*s, -.19, .235), (.292*s, -.291, .696), .047, .022, c=.661)
        p.rod('Iron', (.292*s-.052, -.2, .27), (.292*s+.052, -.2, .27), .024, n=6)
        for y,z in ((-.285,.655), (-.22,.349)):
            p.rod('Bronze', (.292*s, y, z), (.292*s, y+.026, z), .012, n=6, c=.87)
        for z in (.063,.237):
            p.rod('Bronze', (.339*s,.24,z), (.339*s,.255,z), .009, n=6, c=.881)
    p.beam('Cedar', (0., -.29, .621), (0., -.308, .703), .176, .051)
    p.beam('Iron', (0., -.254, .571), (0., -.282, .674), .117, .019, c=.393)
    for x in (-.035, .035):
        p.rod('Wood', (x, -.282, .651), (x, -.256, .651), .009, n=5, c=.181)
    # One rivet still pins a skewed iron lock to the front. A fragment of
    # the hasp, still closed through its eye, hangs against the key plate.
    p.profile('Iron', [(-.129, .146), (.013, .121), (-.01, .006), (-.151, .037)],
              .254, .048, c=.79)
    p.rod('Bronze', (-.107, .226, .128), (-.107, .284, .128), .019, n=6)
    p.rod('Wood', (-.076, .272, .079), (-.076, .284, .079), .011, n=7, c=.201)
    p.box('Wood', -.076, .281, .056, .009, .008, .022, c=.201)
    p.arch('Iron', -.061, .27, .132, .031, .027, .017, n=6, c=.814)
    p.profile('Iron', [(-.061,.146), (-.015,.174), (.123,.076), (.129,.037),
                       (.08,.04)], .283, .023, c=.853)
    p.rod('Wood', (.086,.288,.069), (.086,.297,.069), .01, n=6, c=.183)
    # Scattered splinters lie across the worktop, away from the coins.
    for x,y,a,length in ((.081,.349,31,.194),(-.142,.31,-8,.127),(-.238,.38,20,.073)):
        p.sub(x, y, a=a).beam('Cedar', (-length/2, 0, .009),
                              (length/2, 0, .003), .022, .019, c=.978, end=.17)


def _tipped(p):
    # Revolve a shallow earthenware bowl about a tilted axis. The outer
    # rim and the foot touch the table at the same height.
    angle = atan2(.117, .156-.065)
    c, s = cos(angle), sin(angle)
    profile = [(0., 0.), (0., .065), (.016, .072), (.089, .129),
               (.117, .156), (.131, .155), (.132, .139), (.103, .128),
               (.036, .047), (.034, 0.)]

    def point(j, h, r):
        x, y = r*cos(j*pi/6.), r*sin(j*pi/6.)
        return (x, c*y+s*h, .065*s-.001+c*h-s*y)

    for j in range(12):
        for i, (a, b) in enumerate(zip(profile, profile[1:])):
            pts = [point(j, *a), point(j+1, *a), point(j+1, *b), point(j, *b)]
            if a[1] == 0:
                pts.pop(0)
            if b[1] == 0:
                pts.pop()
            p.face('Pottery', pts, .953 if i in (4, 5) else .679)


def _vendor(p):
    for s in (-1, 1):
        p.box('Wood', .94*s, -.391, -.485, .109, .096, 2.529, c=.663, grain=3)
        p.box('Wood', .94*s, .361, -.452, .114, .108, 1.319, c=.746, grain=3)
        p.beam('Wood', (.94*s, -.387, .487), (.94*s, .312, .86), .064, .078, c=.69)
    p.box('Wood', 0., .353, .682, 1.936, .086, .161, c=.62, grain=1)
    p.box('Wood', 0., -.018, .823, 2.227, .956, .097, b=.009, c=.844, grain=1)
    p.rod('Wood', (-1.063, -.399, 1.957), (1.063, -.399, 1.957), .033, n=7, c=.56)
    # A tattered roll remains at the right of a mostly bare rack. A
    # matching length unfurls over the front of the table.
    def rag(i):
        x = .205+.108*i
        z = 1.28+.246*i/6+.046*sin(i*2.5)
        return [(x, -.477, 1.647), (x, -.436, 1.965), (x, -.396, 1.996),
                (x, -.35, 1.955), (x, -.308+.024*sin(i*3.), z)]
    for i in range(6):
        a, b = rag(i), rag(i+1)
        for j in range(4):
            p.face('Linen', [a[j], b[j], b[j+1], a[j+1]], _FLAX if i == 4 else _MADDER)
    _till(p.sub(-.461, -.019, .920))
    # Dark counting cloth makes even the few small coins left legible.
    p.box('Linen', .256, .186, .919, .487, .536, .005, c=_HEM)
    for x in (.04,.472):
        p.box('Linen', x, .186, .923, .013, .535, .002, c=_MOSS)
    _tipped(p.sub(.291, .066, .924, a=26.))
    for i, (x,y) in enumerate(((.16,.286), (.091,.313), (.173,.342),
                               (.266,.294), (.315,.356), (.393,.405), (.199,.414))):
        p.drum('Bronze', x, y, .9238, .0101, .0025, n=8, c=.8+.1*(i%3))
    for tint, y in ((_MADDER, .123), (_FLAX, -.162)):
        z = 1.048
        p.rod('Linen', (.56, y, z), (.999, y, z), .136, n=10, c=tint)
        p.rod('Wood', (.517, y, z), (1.043, y, z), .029, n=7, c=.794)
    def spill(i):
        x = .56+i*.089
        z = .416+.048*cos(2.34*i)
        y = .512+.027*sin(i*2.)
        return [(x, .182, .949), (x, .288, .927), (x, .432, .924),
                (x, .473, .893), (x, y, z+.066), (x, y+.002, z+.038), (x, y, z)]
    for i in range(5):
        a, b = spill(i), spill(i+1)
        for j in range(6):
            tint = _FLAX if j == 4 or i == 0 else _MADDER
            p.face('Linen', [a[j], b[j], b[j+1], a[j+1]], tint)


def make(p, variant):
    (_shelter, _vendor)[variant](p)

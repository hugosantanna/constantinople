"""Silk merchants along the Mese, the city's principal avenue.

B  Koray Durak, Commercial Constantinople (2022), chapter 10, especially
note 26, links the Mese and Forum of Constantine with raw and imported silk.
The earlier evidence for this trade informs the setting around 1150.
https://doi.org/10.1017/9781108632614.014
https://www.researchgate.net/publication/359298981_Commercial_Constantinople

C  Anne Hedeager Krag, Oriental and Byzantine silks in St Cnut's reliquary
shrine (2019), pp. 43-44, discusses repeated medallions on the Eagle Silk
(c. 1050-1100). This is a comparison for patterned weaving only.
https://download.museumodense.dk/files/publikationer/Oriental_and_byzantine_silks_in_st_cnuts_reliquary_shine.pdf#page=4

D  The counters, stock, copper fittings, eight-petal flowers, dyes and
shop positions are original inventions. The model uses the two-sided
Linen shader to stand in for silk. No textile image or insignia is copied.
"""
from math import cos, pi, sin
from mason import cross, minus, unit


TITLE = 'Mese'
STORY = 'Blue silk spills from cedar chests and catches the light under violet awnings.'
MOTIFS = ('Silk lengths with woven rosettes', 'Open cedar chest with silk bolts')
SOURCES = (
    'https://doi.org/10.1017/9781108632614.014',
    'https://www.researchgate.net/publication/359298981_Commercial_Constantinople',
    'https://download.museumodense.dk/files/publikationer/'
    'Oriental_and_byzantine_silks_in_st_cnuts_reliquary_shine.pdf#page=4',
)

CYAN = (25, 156, 176, 255)
VIOLET = (112, 60, 151, 255)
HONEY = (231, 167, 63, 255)
IVORY = (246, 221, 166, 255)
INDIGO = (35, 55, 102, 255)
# Columns at either end of this strip carry the narrow selvedges.
_COLS = (0., .028, .104, .302, .5, .698, .896, .972, 1.)


def _weave(p, shape, width, length, dye, petals, centres):
    """Inset the ornaments into the folding sheet with shared edges.

    The four sides of each repeat have four segments apiece. Every corner
    on a colour change is evaluated on the same surface with a matching
    warp and weft direction, including the little points of the rosette.
    """
    def patch(points, tint):
        # Preserve smooth folds across seams and the diamond tips.
        normals = []
        for u, v in points:
            along = minus(shape(u+.001, v), shape(u-.001, v))
            down = minus(shape(u, v+.001), shape(u, v-.001))
            normals.append(unit(cross(along, down)))
        p.face('Linen', [shape(u, v) for u, v in points], tint,
               uv=[(u*width/.42, v*length/.42) for u, v in points], normal=normals)

    def band(top, bottom, tint, sides=False):
        for j, (a, b) in enumerate(zip(_COLS, _COLS[1:])):
            if sides and 2 <= j <= 5:
                continue
            colour = IVORY if j in (0, 7) else tint
            patch([(a, top), (b, top), (b, bottom), (a, bottom)], colour)

    trim = HONEY if dye != HONEY else IVORY
    previous = 0.
    for centre, half in centres:
        top, bottom = centre-half, centre+half
        band(previous, top, dye)
        border = []
        for i in range(4):
            v = top+half*i*.5
            band(v, top+half*(i+1)*.5, dye, sides=True)
            border.append((_COLS[2+i], top))
        border += [(.896, top+half*i*.5) for i in range(4)]
        border += [(_COLS[6-i], bottom) for i in range(4)]
        border += [(.104, top+half*(4-i)*.5) for i in range(4)]
        for radius, field in ((.946, dye), (.838, trim), (.738, INDIGO), (.201, petals)):
            ring = []
            for i in range(16):
                angle = (i-6)*pi/8.
                r = .351 if radius == .738 and i%2 else radius
                ring.append((.5+.396*r*cos(angle), centre+half*r*sin(angle)))
            for i in range(16):
                patch([border[i-1], border[i], ring[i], ring[i-1]], field)
            border = ring
        for i in range(16):
            patch([border[i-1], border[i], (.5, centre)], IVORY if i%2 else HONEY)
        previous = bottom
    for end, colour in ((.878, dye), (.90, trim), (.954, INDIGO), (.973, IVORY), (1., dye)):
        band(previous, end, colour)
        previous = end


def _sample(p, x, width, length, phase, dye, petals, repeats):
    """Three lengths folded over one round pole, with different drops."""
    def folded(u, v):
        ripple = sin(pi*4.2*u + phase + .81*v)
        return (x+width*(u-.5)*(1.-.045*v)+.018*v*cos(phase),
                -.284+.097*v+.051*v*ripple+.018*v*sin(8*pi*u),
                2.412-v*(length+.035*sin(pi*u)+.018*ripple))

    _weave(p, folded, width, length, dye, petals, repeats)
    # Follow the back, crest and lip of the pole before the cloth falls.
    turn = ((-.396, 2.211), (-.396, 2.412), (-.38, 2.454),
            (-.34, 2.468), (-.299, 2.454), (-.284, 2.412))
    for j, (a, b) in enumerate(zip(_COLS, _COLS[1:])):
        left, right = x+width*(a-.5), x+width*(b-.5)
        tint = IVORY if j in (0, 7) else dye
        for (y, z), (v, h) in zip(turn, turn[1:]):
            p.face('Linen', [(left,y,z),(right,y,z),(right,v,h),(left,v,h)], tint)


def _bolt(p, x, y, z, width, radius, tint):
    """Show the rolled ends around a darker wooden spindle."""
    a, b = x-width*.5, x+width*.5
    p.rod('Cedar', (a-.039,y,z), (b+.039,y,z), .031, n=6, c=.57)
    end_a, end_b = [], []
    for j in range(8):
        angle = j*pi*.25
        e = (y+radius*cos(angle), z+radius*sin(angle))
        end_a.append((a,*e))
        end_b.append((b,*e))
    p.face('Linen',end_a[::-1],tint)
    p.face('Linen',end_b,tint)
    # Two ivory stripes belong to the cloth. No overlapping face layers.
    sections = (a, x-width*.337, x-width*.303, x+width*.303,
                x+width*.337, b)
    for j in range(8):
        first, second = end_a[j-1][1:], end_a[j][1:]
        na = (0.,cos((j-1)*pi*.25),sin((j-1)*pi*.25))
        nb = (0.,cos(j*pi*.25),sin(j*pi*.25))
        for i,(l,r) in enumerate(zip(sections,sections[1:])):
            p.face('Linen',[(l,*first),(l,*second),(r,*second),(r,*first)],
                   IVORY if i%2 else tint, normal=[na,nb,nb,na])


def _bay(p):
    for s in (-1, 1):
        x = 1.288*s
        p.box('Wood', x,-.34,-.41, .119,.121,3.28, c=.69, grain=3)
        p.drum('UmberBronze', x,-.34,2.849, .089,.053, n=8, c=.76)
        p.lathe('Cedar', x,-.34,2.89,
                [(0.,.062),(.064,.037),(.128,.065),(.224,0.)], n=7, c=.83)
        p.beam('Wood', (x,-.495,2.743), (x,.537,2.534), .093,.082, c=.667)
        p.beam('Cedar', (x,-.34,2.018), (x,.413,2.582), .073,.071, c=.751)
        p.box('Wood', s*1.154,.30,-.375, .132,.14,1.254, c=.75, grain=3)
        p.beam('Cedar', (s*1.155,.30,.393), (s*.742,.30,.857), .096,.096, c=.74)
    p.box('Cedar', 0.,.08,.838, 2.447,.79,.079, b=.012, c=.81, grain=1)
    p.box('Wood', 0.,-.292,.747, 2.633,.136,.109, c=.68, grain=1)
    p.box('Wood', 0.,.322,.746, 2.335,.098,.112, c=.6, grain=1)
    p.rod('Cedar', (-1.412,-.34,2.412), (1.412,-.34,2.412), .056, n=8, c=.76)

    # Two supporting rails. Three slack scallops follow the front rail.
    for y, z in ((-.464,2.748), (.507,2.557)):
        p.rod('Cedar', (-1.41,y,z), (1.41,y,z), .043, n=7, c=.59)

    def awning(j):
        x = 2.828*(j/18.-.5)
        scallop = sin(pi*(j%6)/6.)
        bend = .018*sin(j*1.571)
        return ((x,-.501,2.811), (x,.017,2.721-.065*sin(pi*j/18.)+bend),
                (x,.498,2.622), (x,.562,2.578),
                (x,.565+bend,2.492-.113*scallop),
                (x,.564+bend,2.462-.113*scallop))

    for j in range(18):
        a, b = awning(j), awning(j+1)
        for k in range(5):
            tint = HONEY if k == 4 else INDIGO if j%6 in (0,5) else VIOLET
            p.face('Linen', [a[k], b[k], b[k+1], a[k+1]], tint)
    for j in (0,6,12,18):
        x,y,z = awning(j)[-1]
        p.lathe('Linen', x,y,z,
                [(-.111,.025),(-.044,.012),(.011,.009)],
                n=5, c=HONEY)
    _sample(p, -.835,.645,1.215, .61, HONEY, CYAN, ((.432,.225),))
    _sample(p, 0.,.905,1.385, 1.19, CYAN, HONEY, ((.242,.191),(.639,.191)))
    _sample(p, .835,.645,1.078, 2.83, VIOLET, IVORY, ((.413,.233),))
    _bolt(p, -.60,.176,1.036,.865,.123,VIOLET)
    _bolt(p, .552,.224,1.017,.908,.104,CYAN)
    # A banded measuring rod tucked against the front edge of the stock.
    p.box('Wood', .017,.404,.916, 1.717,.033,.027, c=.62, grain=1)
    for x in (-.79,-.385,.023,.424,.824):
        p.box('UmberBronze', x,.404,.918, .019,.036,.027, c=.823)


def _chest(p):
    # A hinged lid tilted just past vertical, built in plank courses.
    def lid(x, t, relief=0.):
        return x, -.324-.267*t+.964*relief, .833+.964*t+.267*relief

    for i in range(5):
        p.beam('Cedar', lid(0.,i*.157), lid(0.,i*.157+.155),
               1.778,.063, c=.64+.037*i)
    for s in (-1,1):
        x = s*.748
        p.box('Wood', x,.024,-.338, .177,.733,.651, c=.65, grain=2)
        p.box('Cedar', s*.86,.025,.301, .074,.761,.529, c=.754)
        p.beam('UmberBronze', lid(x,.015,-.032), lid(x,.768,-.032),
               .061,.021, c=.708)
        p.beam('Wood', lid(s*.852,.012,.039), lid(s*.852,.782,.039),
               .069,.066, c=.797)
        # Retaining cords stretch from the inner rim to the open lid.
        p.rod('Rope', (s*.85,.219,.822), lid(s*.852,.562,.056), .012, n=5, c=.76)
        p.rod('UmberBronze', (x-.077,-.334,.829), (x+.077,-.334,.829),
              .041, n=8, c=.68)
        for side in (-1,1):
            p.box('UmberBronze', x,.022+side*.363,.288, .065,.061,.546, c=.671)
        for z in (.409,.536,.768):
            p.rod('UmberBronze', (x,.382,z), (x,.428,z), .014, n=6, c=.88)
    p.beam('Wood', lid(-.811,.748,.045), lid(.811,.748,.045), .073,.083, c=.825)
    p.beam('UmberBronze', lid(0.,.507,.037), lid(0.,.821,.037), .081,.02, c=.84)
    for s in (-1,1):
        p.beam('Wood', lid(.809*s,.735,.046), lid(.53*s,.465,.046), .058,.057, c=.71)
    p.box('Wood', 0.,.023,.265, 1.831,.803,.089, c=.69, grain=1)
    p.box('Cedar', 0.,-.319,.334, 1.68,.061,.494, c=.73)
    for i in range(3):
        p.box('Cedar', 0.,.368,.345+i*.161, 1.693,.063,.158, c=.77-.046*i, grain=1)
    p.box('Wood', 0.,.368,.81, 1.668,.083,.044, c=.625, grain=1)
    p.box('UmberBronze', 0.,.421,.65, .116,.03,.182, b=.009, c=.815)
    p.rod('UmberBronze', (0.,.407,.758), (0.,.468,.758), .024, n=8)

    def hoop(i):
        return .066*sin(i*pi/5.), .465, .69+.066*cos(i*pi/5.)
    for i in range(10):
        p.rod('UmberBronze', hoop(i), hoop(i+1), .01, n=4, c=.844)
    p.box('Linen', 0.,.018,.352, 1.561,.614,.352, b=.041, c=INDIGO)

    # One bolt is partly unrolled. A blue sample lies between the stock
    # and the lip of the chest and gathers into a fold as it spills out.
    p.box('Linen', -.426,.012,.68, .734,.568,.188, b=.028, c=HONEY)
    p.box('Linen', -.426,.012,.846, .701,.523,.107, b=.026, c=VIOLET)
    for j, (y, z) in enumerate(((-.116,.806),(.122,.806),(.003,.9747))):
        _bolt(p, .391, y, z, .632 if j == 2 else .649,.109,(IVORY,VIOLET,HONEY)[j])
    _bolt(p, -.42,-.101,1.052,.601,.095,CYAN)
    for j, (y, z) in enumerate(((-.10,.958),(.246,.953),(.383,.893),(.433,.865))):
        if not j:
            last = y, z
            continue
        for i, (a,b) in enumerate(zip(_COLS,_COLS[1:])):
            l, r = -.429+.669*(a-.5), -.429+.669*(b-.5)
            p.face('Linen', [(l,*last),(r,*last),(r,y,z),(l,y,z)],
                   IVORY if i in (0,7) else CYAN)
        last = y, z

    def spill(u, v):
        fold = sin(4.32*pi*u-.86*v)
        return (-.429+.669*(u-.5)+.028*v,
                .433+.097*v+.065*v*fold,
                .865-v*(.594+.045*sin(pi*u)+.009*fold))

    _weave(p, spill, .669, .594, CYAN, HONEY, ((.434,.369),))


def make(p, variant):
    (_bay, _chest)[variant](p)

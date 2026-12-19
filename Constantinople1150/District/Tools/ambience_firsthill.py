"""First hill, a notary's desk and a merchant's balance.

B. The enclosed Augustaion south of Hagia Sophia and the Milion outside
it at the head of the Mese are the orientation points [1]. "First hill"
is a production area. Its limits have no claim to medieval authority.
Byzantine taboullarioi drew up private acts under official supervision
[2, p. 29]. They were distinct from the palace secretariat.

C. Pens, dividers and inkpots follow a Constantinopolitan lectionary of
1057-63 [3], by analogy across occupations. The equal-arm beam, suspended
pans and trestles follow C. Morrisson's discussion [4, p. 382]. Both
comparisons concern equipment. The address and dimensions are unknown.

D. The two shopfronts and their furnishings, colours and proportions are
invented for side streets outside the precinct. The desk holds a client's
draft. Interrupted ink strokes stand in for the writing. All forms are
original. Sources below in order.
"""
from math import cos, pi, sin

TITLE = 'Augustaion approaches'
STORY = "The scribe's pens rest beside a half-written deed as the market scales settle."
SOURCES = (
    'https://www.thebyzantinelegacy.com/augustaion',
    'https://www.cambridge.org/core/books/reading-in-the-byzantine-empire-and-beyond/'
    'byzantium-a-bookish-world/967E377F90AB8D1CC6EA8E8B78A42362',
    'https://www.clevelandart.org/art/1942.1511',
    'https://www.ancientportsantiques.com/wp-content/uploads/Documents/AUTHORS/'
    'Morrisson2012-ByzantineMarkets.pdf#page=23',
)
MOTIFS = ("Notary's desk under a mulberry awning", 'Balance and graduated weights')

_WINE = (115, 31, 47, 255)
_MADDER = (157, 51, 56, 255)
_INK = (44, 39, 46, 255)
_OCHRE = (229, 177, 94, 255)
_PAPER = (248, 227, 181, 255)


def _frontal(p, x, y, z, width, drop):
    """The woven lozenge and braid follow the folds of the cloth."""
    def textile(j):
        t = j/8.
        wave = cos(5*pi*t+.27)
        u = x+width*(t-.5)
        v = y+.021+.012*wave
        h = z-drop-.011*wave
        # Warp threads turn over the edge, then fall freely.
        half = .055*max(0., 1.-abs(j-4)*.5)
        mid = z-drop*.46
        return [(u,y-.062,z-.005), (u,y+.005,z), (u,v,mid+half),
                (u,v,mid-half), (u,v,h+.043), (u,v,h+.021), (u,v,h)]

    ribs = [textile(j) for j in range(9)]
    for a,b in zip(ribs,ribs[1:]):
        for k,col in enumerate((_WINE,_WINE,_OCHRE,_WINE,_OCHRE,_WINE)):
            strip = [a[k],b[k],b[k+1],a[k+1]]
            if strip[1]==strip[2]:
                strip.pop(2)
            if strip[0]==strip[-1]:
                strip.pop()
            if len(strip)>2:
                p.face('Linen',strip,col)


def _shade(p):
    """Cantilevered shelter with six scallops sewn into the lower hem."""
    for side in (-1,1):
        x = 1.034*side
        p.box('Wood',x,-.48,-.44,.117,.117,3.092,c=.747,grain=3,omit=(4,))
        p.beam('Wood',(x,-.474,2.512),(x,.479,2.195),.084,.096,c=.79)
        p.beam('Wood',(x,-.476,1.744),(x,.347,2.232),.063,.077,c=.746)
        p.box('Gilt',x,-.48,1.82,.125,.125,.037,c=.77)
        p.lathe('Gilt',x,-.48,2.645,[(0,.055),(.027,.055),(.052,.027),
                                     (.089,.064),(.134,.04),(.178,.0)],n=7,c=.81)
    for y,z in ((-.48,2.552),(.501,2.25)):
        p.rod('Cedar',(-1.187,y,z),(1.187,y,z),.038,n=6,c=.753)

    def seam(j):
        t = j/36.
        u = (j%6)/6.
        x = (t-.5)*2.44
        r = .009*cos(2*pi*u)
        sag = .077*sin(pi*u)
        return [(x,-.551,2.628+r), (x,-.071,2.44+r), (x,.508,2.298+r*.43),
                (x,.581+r,2.24),
                (x,.565+r,2.155-sag), (x,.567+r,2.126-sag),
                (x,.566+r,2.099-sag)]

    ribs = [seam(j) for j in range(37)]
    for i,(a,b) in enumerate(zip(ribs,ribs[1:])):
        red = _WINE if (i//6)%2 else _MADDER
        body = _OCHRE if i in (1,34) else red
        for k,tint in enumerate((body,body,body,red,_OCHRE,red)):
            p.face('Linen',[a[k],b[k],b[k+1],a[k+1]],tint)


def _draft(p):
    """Rolled margins on a sloped board. Local datum is the tabletop."""
    p.box('Cedar',0,0,-.002,.588,.486,.064,.006,c=.83,grain=1)
    p.box('Wood',0,-.196,.058,.501,.062,.092,c=.912)
    p.beam('Wood',(0,-.222,.139),(0,.212,.072),.538,.041,c=.73)
    slope = .067/.434
    # Offset the top of the sloped board along its normal. Leave a thin
    # visible edge to the vellum even after static-mesh quantisation.
    datum = .139-slope*.222+.0205*(1.+slope*slope)**.5+.0012

    def point(x,y,lift=0.):
        return (x,y,datum-slope*y+lift)

    def line(x0,x1,y,h,col,height=.001):
        p.face('Linen',[point(x0,y,height),point(x1,y,height),
                        point(x1,y+h,height),point(x0,y+h,height)],col)

    line(-.177,.177,-.19,.383,_PAPER,0.)
    for y,r in ((-.188,.035),(.189,.021)):
        p.rod('Linen',point(-.181,y,r-.002),point(.181,y,r-.002),r,n=10,c=_PAPER)
    # Broken lines of ink at varying densities, with a blank for a subscription.
    for row,count in enumerate((4,5,4,6,5,5,4,6,5,3)):
        y = -.132+row*.023
        x = -.139+.044*(row==0)
        edge = .129 if row!=9 else .041
        widths = [p.rng.uniform(.55,1.54) for _ in range(count)]
        scale = (edge-x)/sum(widths)
        for width in widths:
            line(x,x+.81*scale*width,y,p.rng.uniform(.002,.005),_INK)
            x += scale*width
    # A pair of dividers with a rivet, beside the draft.
    for d in (-1,1):
        p.rod('Bronze',point(.215,-.084,.003),point(.215+d*.04,.087,.0005),
              .006,n=5,end=.39)
    p.drum('Gilt',*point(.215,-.084,.003),.012,.01,n=7)


def _desk(p):
    _shade(p)
    for x in (-.772,.772):
        for y in (-.218,.34):
            p.box('Cedar',x,y,-.385,.094,.09,1.225,c=.742,grain=3,omit=(4,))
            p.box('Bronze',x,y,.187,.106,.1,.045,c=.872)
        p.box('Wood',x,.061,.205,.082,.586,.071,c=.744,grain=2)
    p.box('Wood',0.,-.21,.224,1.578,.076,.113,c=.7,grain=1)
    p.box('Cedar',0.,.308,.692,1.642,.094,.161,c=.74,grain=1)
    p.box('Wood',0.,.054,.82,1.845,.768,.088,.009,c=.83,grain=1)
    _frontal(p,0.,.438,.911,.625,.442)
    _draft(p.sub(.033,.035,.908,-5.))

    # The ceramic well, its dark liquid surface, and three reeds in a pen case.
    q = p.sub(.554,.061,.908,-12.)
    q.box('Cedar',0.,0.,-.003,.301,.259,.051,c=.691,grain=1)
    q.lathe('Blackware',.021,.049,.043,[(0.,.056),(.063,.067),(.091,.034),
                                      (.115,.034),(.115,.024),(.096,.024)],n=9,c=.8)
    q.drum('Linen',.021,.049,.138,.025,.006,n=9,c=_INK)
    q.lathe('Bronze',-.081,-.061,.045,[(0.,.043),(.126,.039),
                                      (.132,.047),(.142,.041),(.142,.034),(.121,.034)],n=8)
    for j in range(3):
        q.rod('Linen',(-.081+.012*(j-1),-.061,.161),
              (-.081+.063*(j-1),-.11+.03*j,.356-.048*(j%2)),.0071,c=_OCHRE,n=5,end=.55)

    # Three tied packets, their uneven ends facing the street.
    q = p.sub(-.565,.04,.908,8.)
    for i in range(3):
        x = (i-1)*.097
        tip = .184-.0165*(i%2)
        q.rod('Linen',(x,tip,.043),(x,-tip,.043),.045,n=8,c=_PAPER)
        q.rod('Linen',(x,.055,.043),(x,.031,.043),.047,n=8,c=_WINE)
        q.rod('Linen',(x,tip-.002,.043),(x,tip+.0015,.043),.022,n=6,c=(150,116,75,255))


def _pan(p):
    """Three suspension lines land on exact vertices of a twelve-sided rim."""
    p.lathe('Gilt',0.,0.,0.,[(0.,.084),(.023,.168),(.081,.212),(.097,.216),
                             (.096,.2),(.041,.157),(.016,.078)],n=12,c=.865)
    for j in range(3):
        a = pi/2+j*2*pi/3
        x,y = .21*cos(a),.21*sin(a)
        p.rod('Bronze',(x,y,.089),(0.,0.,.568),.0078,n=5,c=.96)
        p.drum('Gilt',x,y,.077,.014,.031,n=6,c=.91)


def _balance(p):
    # The trestles splay toward the ground. Three rails tie the frame.
    for side in (-1,1):
        x = .872*side
        for s in (-1,1):
            p.beam('Wood',(x,.473*s,-.403),(x,.049*s,1.953),.089,.104,c=.783)
        p.box('Cedar',x,0.,.286,.109,.776,.082,c=.864,grain=2)
        p.box('Cedar',x,0.,1.694,.124,.298,.117,c=.797,grain=2)
        p.box('Gilt',x,.148,1.704,.049,.014,.076,c=.866)
    p.box('Cedar',0.,0.,1.881,2.053,.163,.161,.009,c=.812,grain=1)
    p.box('Wood',0.,-.11,.318,1.806,.088,.09,c=.691,grain=1)
    p.box('Wood',0.,.11,.318,1.806,.088,.09,c=.701,grain=1)
    for side in (-1,1):
        p.box('Linen',side*.873,0.,1.873,.111,.182,.177,c=_WINE)
        p.box('Gilt',side*.873,0.,1.871,.029,.19,.181,c=.827)
        p.beam('Wood',(side*.87,.13,1.298),(side*.642,.045,1.934),.054,.053,c=.756)

    # Fixed clevis. The central tongue attached to the arm sits between its jaws.
    for s in (-1,1):
        p.profile('Bronze',[(0.,1.497),(-.035,1.51),(-.09,1.77),(-.09,1.913),
                            (-.057,1.913),(-.057,1.779),(0.,1.555),
                            (.057,1.779),(.057,1.913),(.09,1.913),(.09,1.77),
                            (.035,1.51)],.043*s,.017,c=.88)
        p.profile('Gilt',[(-.107,1.959),(0.,1.894),(.107,1.959),(0.,2.023)],
                  .084*s,.011,c=.904)
    p.profile('Gilt',[(-.046,1.522),(.046,1.522),(.006,1.808),(-.006,1.808)],
              0.,.046,c=.927)
    p.rod('Gilt',(0.,-.074,1.536),(0.,.074,1.536),.031,n=8)
    p.box('Bronze',0.,0.,1.509,1.064,.048,.054,c=.938,grain=1)
    for s in (-1,1):
        p.beam('Gilt',(s*.062,0.,1.534),(s*.461,0.,1.534),.024,.053,c=.861)
        p.drum('Bronze',s*.489,0.,1.472,.034,.116,n=7,c=.921)
        p.drum('Gilt',s*.489,0.,1.497,.037,.017,n=8)
        _pan(p.sub(s*.489,0.,.926))

    # Low shelf and an ordered set of stone weights with bronze grips.
    p.box('Cedar',0.,0.,.398,1.596,.637,.083,.008,c=.848,grain=1)
    _frontal(p,-.294,.318,.484,.556,.246)
    for x,r in ((-.495,.129),(-.161,.111),(.136,.092),(.397,.073),(.612,.057)):
        a = p.sub(x,-.016,.48,k=r)
        a.lathe('Bedrock',0.,0.,0.,[(0.,.858),(.143,1.),(.808,.894),(.977,.654)],
                n=7,smooth=False,c=.944)
        for s in (-1,1):
            a.rod('Bronze',(.395*s,0.,.918),(.274*s,0.,1.346),.089,n=5,c=.897)
        a.rod('Bronze',(-.296,0.,1.326),(.296,0.,1.326),.088,n=5)


def make(p,variant):
    """Build one static footprint in metres with the working face toward +Y."""
    (_desk,_balance)[variant](p)

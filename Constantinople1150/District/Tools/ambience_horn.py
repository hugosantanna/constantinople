"""The landward side of the Golden Horn quays, about 1150.

A, documented setting. The 1148 Venetian grant included houses and workshops
at the scala S. Marciani. Schreiner places the landing stages in relation to
the Neorion and Hikanatissa gates. His fig. 7 synthesises several dates.
https://doi.org/10.11588/propylaeum.911.c12071

C, maritime parallels. Pulak and colleagues describe coiled rope, oak rigging
toggles and pitch on YK 1 at Yenikapı, on the other side of the peninsula,
in the late tenth or early eleventh century. The blocks and sheaves from the
Serçe Limanı wreck in southwest Turkey (c. 1025) inform the wooden tackle
(Whitewright 2008, Appendix 1, site 045).
https://doi.org/10.1111/1095-9270.12083
https://www.ancientportsantiques.com/wp-content/uploads/Documents/ETUDESarchivees/Navires/Documents/Whitewright2008-SailingRigsVol2.pdf#page=41

D, interpretation. The riggers, their particular streets, the pitched spar,
two single blocks, cloth colours, mending pattern and splicing bench are
invented. No quay, boundary, shipyard or later colony is added here.
"""
from math import cos, dist, pi, sin, tau

from mason import cross, minus, unit

TITLE = 'Golden Horn'
STORY = 'Behind the quays, a green seam in sun-bleached sailcloth catches the light.'
SOURCES = (
    'https://doi.org/10.11588/propylaeum.911.c12071',
    'https://doi.org/10.1111/1095-9270.12083',
    'https://www.ancientportsantiques.com/wp-content/uploads/Documents/ETUDESarchivees/Navires/Documents/Whitewright2008-SailingRigsVol2.pdf#page=41',
)
MOTIFS = ('Patched sail and wooden tackle', 'Hawser bench and pitch pot')

_FLAX = (247, 232, 190, 255)
_TIDE = (45, 133, 132, 255)
_DEEP = (26, 69, 82, 255)
_HEM = (175, 169, 136, 255)


def _line(p, path, radius, axis, c=.90, n=5):
    """Continuous round cord, with the warp turning along the laid line."""
    previous = None
    length = 0.
    for i,centre in enumerate(path):
        tangent = unit(minus(path[min(i+1,len(path)-1)],path[max(i-1,0)]))
        a = unit(cross(axis,tangent))
        b = cross(tangent,a)
        normals = [tuple(cos(tau*j/n)*u+sin(tau*j/n)*v for u,v in zip(a,b))
                   for j in range(n)]
        ring = [tuple(x+radius*d for x,d in zip(centre,normal)) for normal in normals]
        if previous is None:
            p.face('Rope',ring[::-1],c)
        else:
            old,old_normals = previous
            end = length + dist(path[i-1],centre)/.42
            for j in range(n):
                k = (j+1)%n
                u,v = (j*tau*radius/(n*.42),(j+1)*tau*radius/(n*.42))
                p.face('Rope',[old[j],old[k],ring[k],ring[j]],c,
                       [(u,length),(v,length),(v,end),(u,end)],
                       normal=[old_normals[j],old_normals[k],normals[k],normals[j]])
            length = end
        previous = ring,normals
    p.face('Rope',ring,c)


def _height(x):
    return 2.54+.38*x


def _sail(p):
    # The top wraps onto the spar. Loose folds deepen toward the scalloped foot.
    def point(u,v):
        root = -1.049+1.441*u
        x = root+v*(.235-.148*u)+.035*sin(pi*v)
        y = -.071+.351*v+sin(pi*v)*.187+(.076*v+.027*sin(pi*v))*sin(7*pi*u+v)
        z = (_height(root)-.025)*(1-v)+(.829-.206*u-.251*sin(pi*u))*v
        return x,y,z+.028*sin(7*pi*u)*v

    cols = [0.,.025,.071,.143,.213,.285,.357,.428,.50,.571,.642,.713,.785,.856,.897,.97,1.]
    rows = [0.,.034,.27,.457,.65,.814,.887,.91,.973,1.]
    # Independent panels share edge normals and the same warp direction.
    grid = {}
    for i,u in enumerate(cols):
        for j,v in enumerate(rows):
            du = minus(point(u+.001,v),point(u-.001,v))
            dv = minus(point(u,v+.001),point(u,v-.001))
            grid[i,j] = point(u,v),unit(cross(du,dv)),(3.43*u,4.25*v)
    for i in range(len(cols)-1):
        for j in range(len(rows)-1):
            colour = _FLAX
            if i in (0,15) or j in (0,8):
                colour = _HEM
            elif i in (1,14) or j==7:
                colour = _TIDE
            elif i==13 or j==5:
                colour = _DEEP
            elif i in (5,6,7) and j==3:
                colour = (115,162,153,255)
            corners = ((i,j),(i+1,j),(i+1,j+1),(i,j+1))
            pts,normals,uv = zip(*(grid[key] for key in corners))
            p.face('Linen',pts,colour,uv,normal=normals)

    # Small diagonal stitches actually pass through both panels.
    for i in (5,8):
        for j in range(4):
            u,v = cols[i],.472+.048*j
            p.rod('Rope',point(u-.014,v),point(u+.014,v+.019),.006,n=4,c=.62)
    for i in (0,4,8,12,16):
        x,y,z = grid[i,0][0]
        _line(p,[(x,-.163,z+.063),(x,-.105,z+.122),(x,-.025,z+.078),
                 (x+.005,-.018,z-.01),(x+.009,y+.036,z-.1)],.015,
              (1,0,0),n=4,c=.898)


def _block(p):
    # Twin timber cheeks show a darker sheave on its exposed wooden pin.
    outline = [(-.079,-.07),(-.042,-.142),(.043,-.142),(.079,-.07),
               (.084,.046),(.047,.125),(-.047,.125),(-.084,.046)]
    for side in (-1,1):
        p.profile('Cedar',outline,side*.047,.034,c=.91)
    p.rod('Char',(0,-.024,0),(0,.024,0),.063,n=10,c=.87)
    p.rod('Wood',(0,-.078,0),(0,.078,0),.026,n=6,c=.92)


def _tackle(p):
    # The standing end is hitched to the spar. A single line runs under the
    # travelling sheave, over the fixed one, then down to the belaying pin.
    low,high = 1.587,2.461
    path = [(.66,-.11,_height(.66))]
    path.extend((.738-.078*cos(pi*j/6),-.063,low-.078*sin(pi*j/6)) for j in range(7))
    path.extend((.894-.078*cos(pi*j/6),-.063,high+.078*sin(pi*j/6)) for j in range(7))
    path.extend([(1.074,-.044,1.849),(1.212,-.063,1.194),(1.272,-.064,1.153),
                 (1.312,-.058,1.071),(1.291,-.04,.749)])
    _line(p,path,.018,(0,1,0))
    _block(p.sub(.738,-.063,low))
    _block(p.sub(.894,-.063,high))
    p.rod('Wood',(1.225,-.26,1.152),(1.225,.079,1.203),.041,n=7)
    for side in (-1,1):
        p.rod('Rope',(.894,-.063+side*.052,high+.092),
              (.894,-.107+side*.049,_height(.894)),.021,n=5)
        p.rod('Rope',(.738,-.062+side*.048,low-.105),
              (.738,-.061+side*.09,1.316),.022,n=5)
    # A single hank with three visible turns and a toggle through its eye.
    loops = []
    for j in range(49):
        a = tau*j/16
        loops.append((.738+.223*sin(a)*(1.-.27*cos(a)),-.157+.004*j,
                      .895+.425*cos(a)))
    _line(p,loops,.034,(0,1,0),c=.795,n=4)
    p.rod('Cedar',(.548,-.059,1.224),(.911,-.055,1.254),.033,n=6)
    for side in (-1,1):
        p.rod('Rope',(.738,-.059+side*.093,1.337),(.738,-.057,1.237),.017,n=4)


def _rack(p):
    for x in (-1.225,1.225):
        z = _height(x)
        p.box('Wood',x,-.26,-.491,.17,.173,z+.694,c=.697)
        p.box('Char',x,-.039,-.316,.262,1.06,.536,c=.845,grain=2)
        p.beam('Cedar',(x,.397,.088),(x,-.236,1.064),.101,.096,c=.748)
        p.box('Wood',x,-.258,z+.163,.185,.184,.057,c=.802)
        for sign in (-1,1):
            _line(p,[(x-sign*.074,-.272,z-.133),
                     (x-sign*.092,-.037,z-.114),
                     (x+sign*.081,-.002,z+.106),
                     (x+sign*.047,-.252,z+.136)],.023,(1,0,0),n=4,c=.94)
    p.rod('Cedar',(-1.538,-.108,_height(-1.538)),(1.507,-.108,_height(1.507)),
          .089,n=9,c=.826,end=.837)
    _sail(p)
    _tackle(p)


def _cloth(p):
    # Sea-green wiping cloth falling off the edge of the bench.
    turns = [(-.004,.866),(.213,.859),(.372,.859),(.404,.833),(.423,.685),
             (.398,.457),(.401,.419),(.39,.362)]
    def point(i,j):
        t = i/8.
        y,z = turns[j]
        fold = sin(4*pi*t+.3*j)
        return (.22+.439*t-.034*sin(pi*j/7),
                y+.004*j*fold,z+.004*(.5+.5*fold)+.014*j/7*cos(3*pi*t))

    for j in range(len(turns)-1):
        for i in range(8):
            colour = _FLAX if j==5 or i==1 else _DEEP if i==0 or i==7 else _TIDE
            p.face('Linen',[point(i,j),point(i+1,j),point(i+1,j+1),point(i,j+1)],
                   colour,[(i*.124,j*.228),((i+1)*.124,j*.228),((i+1)*.124,(j+1)*.228),
                           (i*.124,(j+1)*.228)])


def _splicing(p):
    # Three rough boards on through-wedged braces. Feet embed in the slope.
    for side in (-1,1):
        x = .829*side
        p.box('Wood',x,0,.631,.157,.806,.137,c=.862,grain=2)
        for edge in (-1,1):
            p.beam('Wood',(x*1.116,.427*edge,-.399),(x,.214*edge,.706),
                   .118,.142,c=.814)
        p.beam('Char',(x,.334,.143),(x,-.345,.143),.094,.106,c=.813)
        p.beam('Cedar',(x,.298,.353),(x*.633,.292,.782),.071,.059,c=.78)
    p.box('Char',0.,-.032,.157,1.917,.114,.108,c=.761,grain=1)
    for i in range(3):
        p.box('Wood',.012*(i-1),.25*(i-1),.757,2.177-.017*i,.244,.095,
              c=.867-.062*(i%2),grain=1)
    _cloth(p)

    # A broad continuous hawser climbs by one diameter per turn at the rear.
    # Its end follows the corner and hangs free at the left.
    cord = [(-1.161,.236,.425),(-1.189,.261,.718),(-1.178,.264,.839),
            (-1.119,.274,.887),(-.989,.284,.885)]
    for i in range(65):
        whole,t = divmod(i,16)
        a = t*tau/16
        rise = whole+min(1.,max(0.,(t-6)/4))
        r = .31-.009*rise+.01*sin(3*a)
        cord.append((-.511+r*sin(a),-.022+r*cos(a),.885+.070*rise))
    cord += [(-.343,.247,1.165),(-.253,.151,1.197),(-.283,.024,1.205),
             (-.391,-.061,1.184),(-.556,-.084,1.1)]
    _line(p,cord,.041,(0,0,1),n=6,c=.936)
    # A tapering fid and a worn handle rest on the rag.
    p.rod('Cedar',(.334,.271,.892),(.603,.079,.878),.029,n=8,c=.918,end=.231)
    p.rod('Char',(.278,.313,.894),(.366,.249,.89),.037,n=7,c=.94)

    # Small blackware pot with a recessed pitch surface and a tarred brush.
    x,y = .736,-.121
    p.lathe('Blackware',x,y,.851,[(0,.135),(.052,.187),(.199,.226),(.309,.186),
                                  (.333,.204),(.361,.201),(.363,.177),(.303,.165),
                                  (.231,.195)],n=12,c=.9,caps=False)
    p.drum('Char',x,y,1.082,.193,.036,n=12,c=.317,top=.18)
    p.rod('Wood',(.694,-.105,1.105),(.924,-.079,1.542),.025,n=6,c=.948)
    p.rod('Char',(.698,-.106,1.103),(.777,-.096,1.24),.029,n=6,c=.431)


def make(p,variant):
    if variant == 0:
        _rack(p)
    elif variant == 1:
        _splicing(p)
    else:
        raise ValueError('Unknown Golden Horn motif')

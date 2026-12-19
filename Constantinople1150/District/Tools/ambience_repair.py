"""Repairing an imaginary fire-damaged kitchen wall, Constantinople c.1150.

A (text). The Book of the Eparch, XVIII.3, discusses fire hazards and
forbids bakers' ovens beneath homes. XXII.1 names carpenters and gypsum
workers [1]. These are earlier regulations. This scene concerns domestic
cooking and makes no claim about enforcement in 1150.
B (craft). Mortar mixing, tools and carriers occur in Byzantine imagery.
See Crostini [2], especially figs. 2 and 15 and the discussion of the
twelfth-century Octateuch Vat. gr. 746. These are narrative images.
C (analogy). Timber putlogs have comparisons in Byzantine church masonry
[3]. The damaged pantry vessel draws on the rounded household cooking
pots in the Museum of Byzantine Culture's survey [4].
D (artwork). Scaffold, ties, eaves, tile courses, repair stages, household
objects, colours and dimensions are original interpretations.
E (story). The residents, incident, location and damage are fictional.

[1] https://brittlebooks.library.illinois.edu/brittlebooks_closed/Books2009-03/0001romlaw/0001romlaw.pdf#page=68
[2] https://differentvisions.org/gypsum-and-mortar/
[3] https://www.researchgate.net/publication/344171617_EARLY_BYZANTINE_CHURCHES_IN_OLYMPOS
[4] https://www.mbp.gr/wp-content/uploads/2022/09/Calendar_MBP_2006.pdf#page=27
"""
from math import cos, exp, pi, sin, tau


TITLE = 'After the kitchen fire'
STORY = 'Fresh lime covers the scars of a kitchen fire as the household sorts what it can save.'
MOTIFS = ('A new roof over the scorched wall', 'Mixing lime and sorting the salvage')
SOURCES = (
    'https://brittlebooks.library.illinois.edu/brittlebooks_closed/Books2009-03/0001romlaw/0001romlaw.pdf#page=68',
    'https://differentvisions.org/gypsum-and-mortar/',
    'https://www.researchgate.net/publication/344171617_EARLY_BYZANTINE_CHURCHES_IN_OLYMPOS',
    'https://www.mbp.gr/wp-content/uploads/2022/09/Calendar_MBP_2006.pdf#page=27',
)

FRONT = -.46
BACK = -.84
FOOT = -.54
IRON_BLUE = (61, 106, 129, 255)
OAT = (225, 207, 167, 255)


def _soot(x, z):
    # A plume rising from the window follows the breeze to the right.
    height = max(0., z-2.26)
    dx = x - (.697+.218*height+.073*sin(5.1*z))
    width = .71 + .158*height + .108*cos(6.2*z)
    plume = exp(-1.67*(dx/width)**2 - 2.13*max(0., 2.38-z)**2)
    stipple = .029*sin(19.8*x+5.7*z)+.053*cos(8.73*x-3.4*z)
    tone = max(.112, min(.863, .813+stipple-.68*plume))
    return (int(239*tone), int(235*tone), int(249*tone), 255)


def _wall(p):
    # A stepped, broken crest above a recessed window. The outer face
    # is sampled independently of the back to shade only the sooted side.
    edge = [(-2.23, 5.139), (-1.46, 5.139), (-.788, 5.139), (-.224, 5.139),
            (-.12, 5.091), (-.099, 4.91), (.079, 4.887), (.097, 4.613),
            (.232, 4.523), (.349, 4.527), (.433, 4.165), (.642, 4.151),
            (.738, 3.987), (.901, 3.819), (1.088, 3.816), (1.144, 3.661),
            (1.292, 3.701), (1.431, 3.997), (1.694, 4.017), (1.754, 4.423),
            (1.989, 4.419), (2.051, 4.593), (2.22, 4.556)]
    cuts = [FOOT, .357, .971, 1.33, 1.92, 2.287, 2.556, 2.87, 3.24, 3.516]
    left, right, low, high = edge[5][0], edge[16][0], cuts[2], cuts[5]
    for (x,h), (u,k) in zip(edge,edge[1:]):
        for z,v in zip(cuts, cuts[1:]):
            if x>=left and u<=right and z>=low and v<=high:
                continue
            corners = [(x,z),(x,v),(u,v),(u,z)]
            p.face('OldBrick', [(a,FRONT,b) for a,b in corners],
                   [_soot(a,b) for a,b in corners])
        corners = [(x,cuts[-1]),(x,h),(u,k),(u,cuts[-1])]
        p.face('OldBrick', [(a,FRONT,b) for a,b in corners],
               [_soot(a,b) for a,b in corners])
        p.face('OldBrick', [(x,BACK,h),(u,BACK,k),(u,FRONT,k),(x,FRONT,h)],
               [_soot(x,h), _soot(u,k), _soot(u,k), _soot(x,h)])
        p.face('OldBrick', [(x,BACK,FOOT),(u,BACK,FOOT),(u,BACK,k),(x,BACK,h)], .768)
    for i in (0,-1):
        x,h = edge[i]
        points = [(x,BACK,FOOT),(x,FRONT,FOOT),(x,FRONT,h),(x,BACK,h)]
        p.face('OldBrick', points if i==-1 else points[::-1], .777)
    p.face('OldBrick', [(-2.23,BACK,FOOT),(-2.23,FRONT,FOOT),
                        (2.22,FRONT,FOOT),(2.22,BACK,FOOT)], .59)

    # The old dark room behind the reveal and two emergency shutter boards.
    rim = [(left,low),(right,low),(right,high),(left,high)]
    for (x,z),(u,v) in zip(rim,rim[1:]+rim[:1]):
        p.face('OldBrick', [(x,-.793,z),(u,-.793,v),(u,FRONT,v),(x,FRONT,z)], .328)
    p.box('Char', (left+right)/2, -.784, .952, 1.401, .066, 1.363, c=.278)
    for j in range(5):
        x = .067+.271*j
        p.box('Char', x, -.707, .967, .25, .098, 1.029+.19*cos(2.2*j),
              grain=3, c=.548+.115*sin(3*j))
    p.beam('Wood', (-.229,-.409,1.774), (1.393,-.393,1.508), .117, .157, c=.773)
    p.beam('Char', (.375,-.515,.875), (1.256,-.47,2.486), .109, .139, c=.835)
    p.box('Lime', .609, -.509, .846, 1.66, .442, .145, b=.012, c=.546)
    p.box('Char', .623, -.453, 2.245, 1.777, .211, .178, grain=1, c=.545)

    # Residual courses stand a little proud of the burnt substrate.
    for x,z,w,a in ((-.124,4.957,.211,.45), (.096,4.572,.307,.51),
                    (.328,4.229,.193,.32), (.556,4.107,.318,.24),
                    (.816,3.801,.252,.19), (1.033,3.673,.265,.24),
                    (1.603,3.968,.293,.48), (1.829,4.368,.261,.47),
                    (2.094,4.416,.246,.55), (1.718,3.292,.372,.48),
                    (1.556,3.193,.304,.31), (1.113,2.838,.411,.154)):
        p.box('RoofClay', x, -.482, z, w, .139, .076, c=a)
    for x,w,z in ((.293,.119,4.21), (1.55,.123,4.015), (1.928,.096,4.358)):
        p.beam('Char', (x,-.706,z-.21), (x-.037,-.024,z+.159), w, w*.784, c=.611)


def _plaster(p):
    # Different passes of lime. Broken edges are actual relief, including
    # the cut-out around the burned header.
    edge = [(-2.244,FOOT+.016),(-1.136,FOOT+.016),(-1.189,.384),(-.85,.399),
            (-.807,.799),(-.427,.875),(-.431,1.042),(-.206,1.094),(-.237,1.389),
            (-.326,1.357),(-.317,1.958),(-.237,2.013),(-.34,2.241),
            (-.517,2.267),(-.54,2.612),(-.315,2.701),(-.378,2.883),
            (-.195,3.026),(-.18,3.418),(.158,3.512),(.119,3.706),(.27,3.826),
            (.245,4.166),(-.231,4.218),(-.275,4.605),(-.474,4.563),(-.553,5.118),
            (-2.244,5.118)]
    p.profile('Lime', edge, -.449, .102, c=(213, 214, 201, 255))
    p.profile('Lime', [(-2.217,.434),(-1.246,.534),(-1.191,1.124),
                       (-.935,1.229),(-.731,1.964),(-.93,2.026),
                       (-.919,2.427),(-1.26,2.432),(-1.279,2.618),
                       (-2.217,2.598)], -.392, .038, c=.975)
    p.profile('Lime', [(2.24,FOOT+.027),(2.24,3.382),(1.994,3.319),
                       (1.908,2.592),(1.643,2.599),(1.616,2.146),
                       (1.468,2.024),(1.527,1.353),(1.664,1.203),
                       (1.605,.721),(.971,.672),(.853,.446),
                       (.373,.368),(.365,FOOT+.027)], -.452, .099, c=.768)

    # Empty putlog sockets and one still-exposed tie, no ornament.
    for x,z in ((-1.862,2.61), (-.65,2.596), (-1.174,3.96), (1.916,2.619)):
        p.box('Char', x, -.395, z, .149, .073, .143, c=.293)
    p.box('Wood', -1.118, -.404, 3.097, 2.063, .134, .113, grain=1, c=.572)

def _eaves(p):
    def height(y):
        return 5.161-.338*y

    # A short weather roof over the new plaster. The last two bare
    # rafters show the sequence of rebuilding.
    p.box('Wood', -1.029, -.568, 5.079, 2.59, .178, .215, grain=1, c=.836)
    p.box('Wood', -1.052, -.113, 5.073, 2.492, .123, .093, grain=1, c=.779)
    for x in (-2.139, -.922, -.224):
        p.beam('Wood', (x,-.533,4.69), (x,-.093,5.146), .099, .104, c=.799)
    for j in range(7):
        x = -2.237+.392*j
        y = .182+.023*sin(3.8*j)
        p.beam('Wood', (x,-.779,height(-.779)), (x,y,height(y)),
               .113, .133, c=.747+.103*cos(j))
    for j in range(3):
        y = -.66+.306*j
        p.beam('Wood', (-2.351,y,height(y)+.083),
               (.228-.039*j,y,height(y)+.083), .078, .063, c=.941)

    # Broad pans with projecting front edges and curved covers spanning
    # the seams. A fresh course stops halfway along the exposed rafters.
    for j in range(6):
        x = -2.316+j*.348
        y0, y1 = (-.816, .193) if j<5 else (-.809, -.298)
        p.beam('RoofClay', (x+.174,y0,height(y0)+.129),
               (x+.174,y1,height(y1)+.129), .337, .047, c=.795+.09*cos(2.*j))
        def cover(y,r,k):
            a = k*pi/4
            return x+r*cos(a), y, height(y)+.143+r*sin(a)
        for k in range(4):
            for radius,order in ((.069,(k,k+1)), (.049,(k+1,k))):
                a,b = order
                p.face('RoofClay', [cover(y0,radius,a),cover(y1,radius,a),
                                    cover(y1,radius,b),cover(y0,radius,b)], .926)
            p.face('RoofClay', [cover(y1,.069,k), cover(y1,.049,k),
                                cover(y1,.049,k+1),cover(y1,.069,k+1)], .861)


def _knot(p, x, z):
    # Cross turns over the ledger and one trailing end.
    for s in (-1,1):
        p.rod('Rope', (x-.108,.603,z+.106*s), (x+.108,.603,z-.106*s),
              .021, n=4, c=.958)
        p.rod('Rope', (x+.108*s,.603,z-.106), (x+.03*s,.446,z-.149),
              .019, n=4, c=.821)
        p.rod('Rope', (x+.108*s,.603,z+.106), (x+.04*s,.458,z+.143),
              .019, n=4, c=.908)
    p.rod('Rope', (x+.029,.455,z-.126), (x+.12,.517,z-.271), .013, n=4, c=.798)


def _ladder(p, x, y, z, lean, pitch):
    def point(t, s):
        return x+.207*s, y+t*lean, z+t
    for s in (-1,1):
        p.beam('Wood', point(0.,s), point(pitch+.121,s), .07, .076, c=.727)
    for i in range(8):
        t = .194+i*(pitch-.219)/7.
        p.rod('Wood', point(t,-1.117), point(t,1.117), .023, n=5,
              c=.824+.131*sin(i*1.979))


def _cloth(p):
    # A striped work cloth drying over a rail, with a lime-stained edge.
    steps = ((.419,-.311),(.446,.011),(.469,.067),(.525,.065),
             (.558,.016),(.582,-.289),(.579,-.562),(.597,-.596),
             (.592,-.658),(.589,-.697))
    def node(i,j):
        y,z = steps[j]
        s = max(0.,-z)
        t = i/10
        return (-1.86+t*.727+.11*s,
                y+.061*sin(4*pi*t+s)*s,
                4.614+z+.024*cos(13.*t+2.*s)*s)
    for i in range(10):
        for j in range(len(steps)-1):
            color = OAT if j in (6,8) else (151,56,44,255) if j==7 else IRON_BLUE
            p.face('Linen',[node(i,j),node(i+1,j),node(i+1,j+1),node(i,j+1)], color)


def _frame(p):
    uprights = (-2.023,-.117,1.937)
    for i,x in enumerate(uprights):
        p.box('OldBrick', x,.45,-.526,.354,.366,.689, c=.667)
        p.rod('Wood', (x-.022*cos(i),.42,-.09), (x+.013*sin(i),.46,(5.654,5.414,4.829)[i]),
              .091,n=7,end=.718,c=.877-.08*i)
    for j,z in enumerate((1.452,3.393)):
        # The timbers sit in the wall and cantilever over the outer poles.
        p.rod('Wood', (-2.31,.541,z), (2.286,.541,z), .068, n=7, c=.755)
        for x in uprights:
            p.beam('Wood', (x,-.609,z+.116), (x,.689,z+.116),
                   .117,.126,c=.818)
            _knot(p,x,z)
        for k in range(3):
            x0 = -2.263+.037*sin(k*4.9+j)
            x1 = 2.184+.069*cos(k*2.861+j)
            p.box('Wood',(x0+x1)*.5,-.239+.217*k,z+.172,x1-x0,.211,.072,
                  grain=1, c=.678+.105*k)
    for x1,x2,h in ((-2.027,-.115,.091),(-.123,1.93,2.016)):
        p.rod('Wood',(x1,.511,h+.15),(x2,.504,h+1.287),.047,n=7,c=.692)
    p.rod('Wood',(-2.216,.508,4.614),(2.187,.508,4.614),.054,n=6,c=.812)
    for x in uprights:
        p.drum('Rope',x,.458,4.553,.101,.113,n=8,c=.839)
    _cloth(p)
    _ladder(p, 1.247,.968,-.314,-.186,2.612)
    _ladder(p,-.646,.211,1.682,.134,2.522)
    # Tie each pair of stiles to the horizontal pole it rests against.
    for x,y,z,direction in ((1.247,.641,1.452,-1),(-.646,.441,3.393,1)):
        for side in (-1, 1):
            a = x+.207*side
            p.rod('Rope',(a-.049,y-.042*direction,z-.052),
                  (a+.047,y-.042*direction,z+.051),.015,n=4,c=.906)
            for s in (-1,1):
                p.rod('Rope',(a+.047*s,y-.042*direction,z+.051*s),
                      (a+.052*s,y+.101*direction,z+.037*s),.015,n=4,c=.915)


def _site(p):
    _wall(p)
    _plaster(p)
    _eaves(p)
    _frame(p)
    _hoist(p)
    _patches(p)

def _hoist(p):
    # A short timber davit at the broken end of the roof. The line
    # comes back to the post, leaving the access ladder free.
    p.beam('Wood', (2.119,.349,4.746), (1.144,.947,4.939), .123, .129, c=.867)
    p.beam('Wood', (1.932,.445,4.161), (1.482,.736,4.867), .109, .113, c=.744)
    p.rod('Rope', (1.353,.815,4.901), (1.238,.889,4.921), .105, n=7, c=.887)
    p.rod('Rope', (1.291,.89,4.913), (1.294,.861,3.658), .017, n=6, c=.976)
    p.rod('Rope', (1.354,.828,4.925), (1.936,.502,2.312), .014, n=5, c=.916)
    p.drum('Rope', 1.946,.444,2.242,.091,.148,n=8,c=.786)
    p.drum('Rope', 1.295,.859,3.637,.035,.082,n=6,c=.745)
    # A partly filled earthenware hod in a cradle.
    q = p.sub(1.294,.859,3.091,a=12.)
    q.lathe('RoofClay',0,0,0,[(0.,.121),(.206,.184),(.236,.184),
                              (.242,.153),(.137,.128)], n=9, caps=False, c=.707)
    q.drum('Wood',0,0,.0,.136,.032,n=9,c=.721)
    q.lathe('Lime',0,0,.0,[(.141,.135),(.205,.155),(.23,.101),(.241,0.)],
            n=9,caps=False,c=.897)
    for i in range(3):
        x,y = cos(i*tau/3),sin(i*tau/3)
        a,b = (.119*x,.119*y,.019),(.187*x,.187*y,.228)
        q.rod('Rope',a,b,.014,n=4,c=.824)
        q.rod('Rope',b,(0,0,.574),.014,n=4,c=.886)
    q.drum('Rope',0,0,.028,.144,.034,n=9,c=.812)


def _patches(p):
    # Small nicks and isolated first coats of pale render.
    for x,z,s in ((-.217,.428,.74),(-.67,2.302,.51),
                  (-.219,2.718,.57),(.257,3.196,.91),(1.808,1.953,.8)):
        q = p.sub(x,-.424,z,k=s)
        q.profile('Lime', [(-.154,.034),(-.143,.223),(-.014,.248),
                           (.118,.156),(.134,.071),(.019,.095),
                           (-.013,.016)], 0, .129, c=(177,169,151,255))
    # A few new pans have made it onto the upper deck.
    for i in range(5):
        q = p.sub(.561-.008*i,-.083,3.629+i*.043,a=2.7*sin(i*4.817))
        q.box('RoofClay',0,0,0,.346,.492,.0465,c=.714+.138*sin(i*3.93))
    for x,s in ((-1.615,.936),(-1.314,.714)):
        q = p.sub(x,.01,1.685,k=s)
        q.lathe('Wood',0,0,0,[(0.,.11),(.214,.149),(.238,.152),(.241,.131),(.176,.117)],
                n=7,c=.835,caps=False)
        q.drum('Lime',0,0,.167,.123,.041,n=7,c=.915)
    p.rod('Wood',(-1.632,.018,1.842),(-1.823,-.146,2.499),.023,n=6,c=.789)

def _mixing(p):
    # A low staved tub. The swirled surface is built up towards a blade
    # partially buried in the mix.
    p.lathe('Wood',0,0,0,[(-.321,.326),(.102,.354),(.481,.403),
                          (.491,.363),(.184,.321)],n=10,smooth=False,c=.819,caps=False)
    for z,r in ((.137,.371),(.401,.406)):
        p.lathe('Iron',0,0,z,[(0.,r-.023),(.004,r),(.045,r+.003),(.052,r-.009)],
                n=10,caps=False,c=.764,smooth=False)
    p.lathe('Lime',0,0,0,[(.215,.328),(.382,.374),(.412,.311),(.39,.228),
                          (.428,.181),(.452,.121),(.401,0.)],n=10,caps=False,c=.94,warp=.054)
    for x,y,z,r in ((.211,.223,.404,.044),(.179,.276,.412,.026),
                    (-.166,.268,.406,.051),(-.239,.161,.405,.032)):
        p.round('Lime',x,y,z-.019,r,r*.731,n=4,c=.86)
    # Square-ended mixing hoe and an iron ferrule seated against the rim.
    p.profile('Iron',[(-.22,.237),(.082,.244),(.043,.487),(-.093,.502)],
              .038,.034,c=.799)
    p.rod('Wood',(-.038,.036,.433),(.521,-.253,1.819),.031,n=7,c=.873)
    p.rod('Iron',(-.051,.041,.421),(.014,.01,.567),.045,n=6,c=.749)
    p.rod('Char',(.455,-.218,1.655),(.528,-.257,1.834),.034,n=7,c=.939)


def _burnt(p, length, h, shade):
    # Jagged end grain and a partially burnt tongue. The faceted black
    # end matters most at head-on street views.
    x = length*.5
    p.profile('Char',[(-x,0.),(x,0.),(x-.064,h*.26),(x-.179,h*.383),
                      (x-.031,h*.658),(x-.156,h*.724),(x-.05,h),
                      (-x+.016,h),(-x+.058,h*.463)],0,.179,c=shade)
    p.box('Wood', -length*.173,0,.022,length*.524,.183,h*.893,grain=1,c=.532)
    p.profile('Char',[(x-.319,-.005),(x-.067,.013),(x-.204,.099),
                      (x-.241,.065),(x-.287,.102)],.074,.049,c=.464)


def _tiles(p):
    # Pans in one pile and shorter arched covers nested alongside.
    for i in range(5):
        q = p.sub(-.242+.005*i,.012,.069*i,a=3.8*cos(i*1.82))
        q.profile('RoofClay',[(-.201,.082),(-.184,0.),(.186,0.),
                              (.207,.091),(.174,.091),(.155,.037),
                              (-.152,.037),(-.169,.082)],0,.502,c=.684+.151*sin(4.*i))
    for i in range(4):
        p.arch('RoofClay', .191+.013*sin(2.9*i),-.042+.014*i,.056*i,
               .13,.475,.046,c=.842-.118*sin(i*2.93),n=6,rise=.072)


def _pot(p):
    # Two handles once met a flared rim. One stub and about a quarter
    # of the lip have broken away. The pale fracture follows the opening.
    n = 16
    def wall(j,k):
        a = tau*j/n
        # Lower the profile at the damaged shoulder without inverting it.
        missing = {1:.06, 2:.91, 3:.79, 4:1., 5:.813, 6:.36}.get(j%n, 0.)
        profile = [(.005,.116),(.082,.197),(.188,.225),(.296-.084*missing,.201),
                   (.336-.101*missing,.151+.043*missing),
                   (.417-.167*missing,.162+.027*missing),
                   (.415-.167*missing,.142+.027*missing),
                   (.332-.101*missing,.133+.042*missing),
                   (.284-.082*missing,.182),(.184,.204),(.034,.113)]
        z,r = profile[k]
        return r*cos(a), r*sin(a), z

    for i,c in enumerate((.396,.485,.744,.842,.903,1.,.665,.61,.528,.303)):
        for j in range(n):
            mat = 'Lime' if i==5 and 0<=j<=6 else 'Pottery'
            col = (227,179,146,255) if mat=='Lime' else c*(.912+.064*cos(3.2*j))
            p.face(mat,[wall(j,i),wall(j+1,i),wall(j+1,i+1),wall(j,i+1)],col)
    p.drum('Pottery',0,0,-.004,.12,.054,n=10,c=.292)
    p.profile('Pottery',[(-.214,.129),(-.281,.182),(-.298,.299),
                         (-.277,.39),(-.134,.401),(-.139,.361),
                         (-.243,.352),(-.255,.286),(-.244,.211),(-.184,.18)],
              0,.059,c=.792)
    p.rod('Pottery',(.194,0,.165),(.261,.012,.196),.039,n=7,c=.646)
    p.rod('Lime',(.252,.011,.193),(.265,.013,.199),.036,n=7,c=(203,146,98,255))


def _salvage(p):
    _mixing(p.sub(-.746,.111))
    # Low cross-bearers under the recovered material.
    for x in (-.111,.921):
        p.box('Wood',x,0.,-.387,.157,1.124,.571,grain=2,c=.635)
    for y in (-.444,-.223):
        for i in range(3):
            q = p.sub(.396+.036*sin(i+11*y),y+.007*i,.178+.151*i,
                      a=180*(i%2)+.691*cos(3*i+7*y))
            _burnt(q,1.454+.051*i,.161,.674+.146*sin(i*4.2+y))
    for i in range(3):
        p.box('Wood',.427,.003+i*.193,.161,1.377,.186,.089,c=.621+i*.062,grain=1)
    _tiles(p.sub(.657,.263,.242,a=-3.))
    # A blade left with a little lime on it rests beside the tiles.
    q = p.sub(-.077,.364,.238,a=-12.)
    q.floorpoly('Iron', [(-.078,-.053),(-.061,-.132),(-.014,-.347),
                         (.029,-.315),(.086,-.073),(.062,-.055)], .025,.018,c=.769)
    q.rod('Iron',(0,-.131,.019),(0,-.071,.103),.016,n=5)
    q.rod('Wood',(0,-.088,.095),(.007,.106,.12),.027,n=6,c=.917)
    q.floorpoly('Lime', [(-.043,-.206),(.006,-.279),(.037,-.217),
                         (.031,-.162),(-.026,-.127)], .041,.022,c=.966)
    p.box('Wood',.652,-.279,.625,.859,.526,.069,c=.79,grain=1)
    _pot(p.sub(.773,-.272,.689,a=3.))
    # A loose piece of the same pot, resting on the sorting plank.
    p.profile('Pottery',[(.286,.689),(.448,.691),(.492,.738),(.402,.766),
                         (.355,.734)],-.127,.097,c=.937)


def make(p, variant):
    if variant==0:
        _site(p)
    elif variant==1:
        _salvage(p)
    else:
        raise ValueError(variant)

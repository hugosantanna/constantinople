"""Fishing yards on the Propontis shore, an interpretation for c. 1150.

Grade B. Pulak, Ingram and Jones (first link, PDF pp. 3-4) place the harbours on
the south coast and suggest fishing craft could still enter the silted
Theodosian basin after the last excavated wrecks. Anagnostakis and
Leontsini (second link, p. 291) discuss earlier accounts of nets near
Hebdomon and salted fish sent from Constantinople across the Propontis.
The title refers to the sea. The limits of the design zone are modern.

Grade C. The floats, weights and fishing fork draw on the eleventh-century
Serçe Limanı gear described by Galili and Rosen (third link, PDF p. 6).
That is a maritime comparison in southern Turkey.

Grade D. The blue cloth, tying methods, fish, curing bench, locations and sizes
are inventions. These are domestic yards, with no claim of a licensed
fish market or specific shoreline treatment.
"""
from math import cos, hypot, pi, sin


TITLE = 'Propontis shore'
STORY = 'The morning catch flashes silver beside blue cloth and salt.'
SOURCES = (
    'https://www.ancientportsantiques.com/wp-content/uploads/Documents/PLACES/Bosphorus-BlackSea/Yenikapi-Pulak2014.pdf#page=4',
    'https://www.pomedor.mom.fr/sites/pomedor.mom.fr/files/Anagnostakis%20%26%20Leontsini_2024-The%20Byzantines%20and%20the%20Sea.pdf#page=11',
    'https://www.ancientportsantiques.com/wp-content/uploads/Documents/PLACES/Levant/Dor-Galili2010.pdf#page=6',
)
MOTIFS = ('Gathered net and silver catch', 'Salt measure and curing bench')

_BLUE = (33, 97, 154, 255)
_WAVE = (56, 155, 171, 255)
_FOAM = (230, 223, 182, 255)
_DARK = (21, 46, 65, 255)


def _fish(p, flat=False):
    """A narrow back and bright flanks, with a forked tail and relief eyes."""
    def at(x,y,z):
        return (z,x,y) if flat else (x,y,z)

    def skin(points,colour):
        # The Shore stage registers this double-sided, low-roughness finish.
        p.face('SilverFish',[at(*q) for q in points],colour)

    sections = ((0.,.01,.007),(.059,.044,.029),(.116,.055,.039),
                (.197,.053,.034),(.264,.037,.026),(.355,.012,.01))
    def ring(row,i):
        h,w,d = sections[row]
        a = pi*i/4
        return (w*cos(a),d*sin(a),h)

    # A dark back, a bright lateral seam and a warm pale underside.
    back = (64,139,164,255)
    seam = (210,240,251,255)
    belly = (255,251,232,255)
    tint = (_DARK,back,seam,belly,seam,belly,seam,back)
    for j in range(len(sections)-1):
        for i in range(8):
            a,b = ring(j,i),ring(j,i+1)
            c,d = ring(j+1,i+1),ring(j+1,i)
            u,v = tint[i],tint[(i+1)%8]
            skin([a,b,c,d],[u,v,v,u])
    skin([ring(0,i) for i in reversed(range(8))],_DARK)
    skin([ring(5,i) for i in range(8)],_BLUE)

    # Fins enter the body and the two lobes share an indented tail edge.
    for s in (-1,1):
        skin([(0,0,.328),(.016*s,0,.341),(.05*s,.004*s,.439),
              (0,0,.378)],back)
        # A sliver of wine colour behind the operculum.
        skin([(.032,.021*s,.076),(.001,.036*s,.094),(-.03,.023*s,.069)],
             (140,82,88,255))
        skin([(-.014,.027*s,.081),(.016,.029*s,.074),
              (-.015,.047*s,.16)],(108,157,163,255))
        # Raised eyes sit astride the first full ring.
        centre = (.006,.026*s,.059)
        def eye(k):
            a = k*pi*.4
            return (centre[0]+.009*cos(a),centre[1]-.002*s*cos(a)+.002*s*sin(a),
                    centre[2]+.009*sin(a))
        for i in range(5):
            skin([eye(i),eye(i+1),(.006,.031*s,.059)],(9,20,21,255))
    skin([(.046,0,.091),(.08,.004,.136),(.048,0,.16)],_DARK)
    skin([(.036,0,.239),(.056,.006,.273),(.023,0,.297)],back)
    skin([(-.033,0,.23),(-.059,.003,.267),(-.023,0,.292)],seam)


def _cloth(p,width,points):
    """Two woven bands at the hem, with folds growing towards the free edge."""
    def at(i,j):
        u = i/12.
        y,z,slack = points[j]
        bulge = sin(6*pi*u+.68*slack)+.34*cos(10*pi*u+.53)
        return (width*(u-.5)+.018*slack,
                y+.038*slack*bulge,
                z-.058*slack*sin(pi*u)+.012*slack*bulge+.035*slack*u)
    for j in range(len(points)-1):
        tint = {-4:_WAVE, -3:_FOAM}.get(j-len(points),_BLUE)
        for i in range(12):
            colour = _FOAM if i in (0,11) else _WAVE if i in (1,10) else tint
            p.face('Linen',[at(i,j),at(i+1,j),at(i+1,j+1),at(i,j+1)],colour)


def _net(p):
    """The net gathers heavily at one end. Continuous knotted diamond courses."""
    def point(i,j):
        u,v = i/14.,j/10.
        bow = sin(pi*u)
        return (-1.105+1.407*u+.173*v*bow+.081*v*v,
                -.126+.151*v+.095*v*sin(3*pi*u+v)+.042*bow+.022*v*v*bow,
                2.025-.201*bow-v*(.64+.59*u+.475*bow))

    # Woven strips follow the hanging surface so the holes are true openings.
    for j in range(10):
        for i in range(j%2,15,2):
            x,y,z = point(i,j)
            for k in (-1,1):
                if not 0<=i+k<=14:
                    continue
                a,b,h = point(i+k,j+1)
                t = .007/hypot(a-x,h-z)
                u,v = (z-h)*t,(a-x)*t
                p.face('Linen',[(x-u,y,z-v),(x+u,y,z+v),
                                (a+u,b,h+v),(a-u,b,h-v)],
                       (125,161,147,255) if k<0 else (76,123,119,255))
    for i in range(0,14,2):
        for j in (0,10):
            p.rod('Rope',point(i,j),point(i+2,j),.015,n=4,c=.73)
        x,y,z = point(i,0)
        if i%4==0:
            p.rod('Wood',(x-.048,y,z+.009),(x+.064,y,z-.018),.041,
                  n=6,c=(230,200,171,255))
        else:
            x,y,z = point(i,10)
            p.drum('Iron',x,y,z-.082,.033,.09,n=5,top=.016,c=.781)
    for i in (0,14):
        # Selvage cord follows the leading and trailing edges.
        for j in range(0,10,2):
            p.rod('Rope',point(i,j),point(i,j+2),.009,n=3,c=.75)
        x,y,z = point(i,0)
        p.rod('Rope',(x,-.229,2.106),(x,y,z),.016,n=5)


def _rack(p):
    for s in (-1,1):
        x = 1.26*s
        p.drum('Wood',x,-.217,-.414,.079,2.709+.073*s,n=8,top=.068,c=.66)
        p.beam('Wood',(x,.367,-.34),(x,-.204,1.161),.083,.092,c=.76)
        p.drum('Rope',x,-.217,2.128,.081,.071,n=7,c=.786)
    p.rod('Wood',(-1.671,-.164,2.092),(1.43,-.164,2.092),.054,n=7,c=.807)
    _net(p)
    _cloth(p.sub(-1.478,-.164,2.092),.372,[
        (-.091,-.336,.34),(-.061,.048,0.),(.017,.066,0.),(.076,.037,0.),
        (.123,-.44,.62),(.154,-.713,.91),(.158,-.767,.96),
        (.167,-.793,.98),(.174,-.891,1.)])

    for x,z,k,a in ((.509,1.33,1.17,-13),(.698,1.50,.84,38),
                    (.894,1.201,1.28,8),(1.101,1.415,1.03,-29)):
        f = p.sub(x,-.101,z,a,k)
        _fish(f)
        p.rod('Rope',(x,-.165,2.109),(x,-.101,z+.345*k),.009,n=3,c=.736)
        f.drum('Rope',0,0,.341,.024,.02,n=5,c=.824)

    # The tilted fishing fork rests against the projecting end of the rail.
    def pole(h,off=0.):
        return (1.08+.163*h+off,.378-.231*h,h)
    p.rod('Wood',pole(-.293),pole(2.512),.032,n=7,c=.862)
    p.rod('Rope',pole(2.29),pole(2.401),.039,n=6,c=.76)
    p.rod('Iron',pole(2.388),pole(2.539),.034,n=6,end=.65,c=.84)
    for i in (-1,0,1):
        root = pole(2.584,.087*i) if i else pole(2.522)
        if i:
            p.rod('Iron',pole(2.495),root,.017,n=5)
        p.rod('Iron',root,pole(2.84-.046*abs(i),.106*i),.017,n=5,end=.12)


def _salt(p):
    """A stave tub of coarse salt with a scooping bowl and carved grip."""
    p.lathe('Wood',0,0,0,[(-.006,.209),(.232,.272),(.249,.272),
            (.253,.249),(.188,.236),(.023,.189)],12,c=.862,smooth=False)
    for z,r in ((.041,.226),(.168,.259)):
        p.lathe('Iron',0,0,z,[(0,r-.011),(.004,r),(.032,r+.007),(.035,r-.004)],
                n=12,c=.842,caps=False)
    p.lathe('Linen',0,0,.179,[(0,.237),(.044,.207),(.079,.105),(.091,0)],
            12,c=(250,248,232,255),caps=False,warp=.045,smooth=False)
    for i in range(15):
        a = i*2.39996
        r = .074+.041*(i%4)
        p.lathe('Linen',r*cos(a),r*sin(a),.294-.35*r,
                [(-.027,.017),(.003,.026),(.022,0.)],4,c=.874+.041*(i%4),
                caps=False,smooth=False)

    q = p.sub(-.086,.022,.242,-18)
    q.lathe('Wood',0,0,0,[(-.037,.028),(.025,.088),(.047,.095),
            (.052,.082),(.006,.027)],9,c=.748)
    q.rod('Wood',(-.043,.0,.005),(-.313,.0,.198),.024,n=6,c=.926,end=.82)
    q.rod('Rope',(-.251,.0,.153),(-.305,.0,.192),.023,n=5,c=.86)


def _bench(p):
    for x in (-.833,.833):
        for y in (-.298,.298):
            p.box('Wood',x,y,-.408,.123,.125,1.329,c=.743,grain=3)
        p.box('Wood',x,0,.756,.142,.825,.172,c=.665,grain=2)
        p.beam('Wood',(x,.28,.31),(.38*x,.28,.898),.077,.101,c=.692)
    p.box('Wood',0,-.298,.276,1.72,.081,.119,c=.637,grain=1)
    p.box('Wood',0,0,.913,2.161,.899,.102,b=.011,c=.881,grain=1)
    _salt(p.sub(-.699,.023,1.014))

    # The cloth is held by the cutting board. The edge falls in loose folds.
    _cloth(p.sub(.411,0,1.015),.956,[
        (-.339,-.001,0.),(.441,.006,0.),(.469,-.004,0.),(.494,-.192,.52),
        (.515,-.406,.85),(.526,-.472,.94),(.527,-.516,.98),(.521,-.588,1.)])
    p.box('Wood',.392,-.018,1.006,.969,.735,.067,.008,c=.871,grain=1)
    for x,y,a,k in ((.04,-.266,7,1.14),(.735,-.037,183,1.35),
                    (.036,.078,5,1.06),(.605,.26,183,.934)):
        _fish(p.sub(x,y,1.072+.039*k,a,k),True)

    # The knife lies across the bare strip between the board and salt.
    q = p.sub(-.272,-.089,1.015,84)
    q.beam('Wood',(-.249,.003,.021),(-.031,.003,.016),.043,.04,c=.912)
    q.rod('Rope',(-.18,.003,.018),(-.129,.003,.018),.026,n=6,c=.82)
    q.floorpoly('Iron',[(-.068,-.024),(.124,-.024),(.239,.003),
                (.272,.052),(.161,.037),(-.068,.037)],.012,.019,c=.93)


def make(p,variant):
    if variant == 0:
        _rack(p)
    elif variant == 1:
        _bench(p)
    else:
        raise ValueError('Unknown Propontis motif')

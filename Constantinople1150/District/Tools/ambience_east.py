"""Roses for a procession on the Marmara side of the Great Palace.

B  Brigitte Pitarakis in 'Cultivating Paradise' [1, pp. 27–28] discusses
   gardens on the sea terraces under ninth-century emperors. The Mesokepion
   was inside the palace. These pieces belong to the surrounding lanes.
C  Pitarakis records wreaths on trellises, laurel and ceremonial roses in
   tenth-century practice, and floral dressing of carts in processions.
   Their combination and continued use here around 1150 are interpretations.
C  The open wheels take a cue from the much lighter racing vehicles surveyed
   by Thomas Thomov [2]. His subject is a chariot, not a gardener's cart.
D  The little stopping place, supports, blooms, livery, cart construction
   and precise sites are original inventions. All dimensions are in metres.
"""
from math import cos, sin, tau

TITLE = 'Palace terraces'
STORY = 'Rose carts and laurel wreaths line the lanes above the Marmara before a procession.'
SOURCES = (
    'https://e-book.fwf.ac.at/api/object/o%3A2136/download#page=43',
    'https://www.academia.edu/75738216/Samonas_the_Charioteer_a_graffito_drawing_of_a_victorious_charioteer_at_Hagia_Sophia_Constantinople_Istanbul_',
)
MOTIFS = ('Rose wreath on a cedar trellis', 'Flower cart on a stone landing')

# Woven edges, thin folded leaves and cupped blooms all use the double-sided
# neutral weave. The change of colour runs from the vein to the outer edge.
_GREEN = ((46, 84, 62, 255), (82, 128, 64, 255), (112, 150, 78, 255))
_PETAL = ((190, 28, 65, 255), (243, 99, 127, 255), (255, 220, 184, 255))
_YOLK = (250, 167, 47, 255)
_TEAL = (35, 99, 101, 255)
_EDGE = (232, 184, 94, 255)


def _rose(p, x, y, z, r, tilt, phase, hue, stalk):
    # Five cupped petals. A narrow calyx rises from a stem tucked deep
    # in the wreath or cart, joining the backs of the five petals.
    c, s = cos(tilt), sin(tilt)

    def point(a, size, rise):
        u, v = size*r, rise*r
        return (x + u*cos(a), y + v*c - u*s*sin(a), z + v*s + u*c*sin(a))

    mid = point(0., 0., .661)
    dark = tuple(round(a*.56) for a in hue[:3]) + (255,)
    rim = tuple(a + (255-a)//3 for a in hue[:3]) + (255,)
    cup = [point(phase+j*tau/5, .295,.37) for j in range(5)]
    seam = [point(phase+j*tau/5+.058,.761,.441) for j in range(5)]
    for j in range(5):
        a = phase + (j-.5)*tau/5
        left = point(a-.232,1.,.64+.072*sin(2*a))
        right = point(a+.232,.99,.668+.062*cos(3*a))
        p.face('Linen', (mid,cup[j],cup[j-1]), (_YOLK, dark, dark))
        p.face('Linen', (cup[j-1],seam[j-1],left), (dark,hue,rim))
        p.face('Linen', (cup[j-1],left,right,cup[j]), (dark,rim,rim,hue))
        p.face('Linen', (cup[j],right,seam[j]), (dark,hue,hue))
        p.face('Linen', (stalk,cup[j-1],cup[j]), (_GREEN[0],_GREEN[1],_GREEN[1]))


def _leaf(p, base, tip, wide, light):
    vein = tuple(.48*a + .52*b for a,b in zip(base,tip))
    a = tuple(m+w for m,w in zip(vein,wide))
    b = tuple(m-w for m,w in zip(vein,wide))
    a = (a[0],a[1]-.019,a[2])
    b = (b[0],b[1]-.017,b[2])
    edge = _GREEN[1+light]
    p.face('Linen', (base, a, tip), (_GREEN[0], edge, _GREEN[1]))
    p.face('Linen', (tip, b, base), (_GREEN[1], _GREEN[0], _GREEN[0]))


def _band(p, mat, x, y, z, section, n, tint):
    """A closed hoop in the XZ plane. Each section pair is (radius, depth)."""
    loops = []
    for i in range(n):
        a = tau*i/n
        loops.append([(x + r*cos(a), y + d, z + r*sin(a)) for r,d in section])
    for i, row in enumerate(loops):
        prev = loops[i-1]
        for j in range(len(row)):
            p.face(mat, (prev[j-1],row[j-1],row[j],prev[j]), tint)


def _ribbon(p, x, y, z, length, direction):
    def edge(i, u):
        t = i/8
        return (x + direction*(.18*t + .062*sin(5*t)) + .101*u,
                y + .06*sin(8*t) + .043*t*u, z - length*t - .06*t*u)
    for i in range(8):
        for a,b,tint in ((-.5,-.34,_EDGE),(-.34,.5,_TEAL)):
            p.face('Linen', (edge(i,a),edge(i,b),edge(i+1,b),edge(i+1,a)), tint)


def _wreath(p):
    r = .592
    _band(p,'Linen',0,0,0,((r-.078,.0),(r-.043,.072),(r+.057,.083),
                            (r+.096,-.023),(r+.012,-.101)),24,_GREEN[0])
    for j in range(48):
        a = tau*j/48.
        c,s = cos(a),sin(a)
        for side in (-1,1):
            reach = side*(.121+.058*cos(17*a+side))
            trail = .181+.056*sin(13*a+side)
            f = .081+.064*cos(19*a+side)
            base = (r*c,.012,r*s)
            tip = ((r+reach)*c-trail*s, f, (r+reach)*s+trail*c)
            _leaf(p, base, tip, (.045*c+.017*s*side,.021,.045*s-.017*c*side),j%2)
    for j in range(24):
        a = tau*(j//3 + .181*(j%3) + .057*sin(j//3*3))/8.
        d = r + (.051 if j%3==1 else -.021)
        tilt = .34*sin(a)+.267*cos(3*a)
        _rose(p,d*cos(a),.066,d*sin(a),.073+.011*sin(a*4),
              tilt,a*2,_PETAL[(0,1,0,2,1,0)[j%6]],(d*cos(a),0.,d*sin(a)))
    # Loose leaves cover the bindings at the back. Blooms face the street.
    for j in range(39):
        a = j*tau/39
        c,s = cos(a),sin(a)
        side = (1,-1)[j%2]
        d = r+side*(.087+.044*cos(9*a))
        _leaf(p, (r*c,-.036,r*s), (d*c+.167*s,-.143+.026*sin(13*a),d*s-.167*c),
              (.039*c-.021*s*side,.009,.039*s+.021*c*side),j%3==1)
    for side in (-1,1):
        _ribbon(p,side*.074,.066,-.577,.621+side*.09,side)


def _trellis(p):
    # Twin stone slippers receive the uprights. The narrow rafters rest on
    # the top rails. Two taut lengths of cord take the wreath's weight.
    for side in (-1,1):
        x = 1.146*side
        p.box('Bedrock',x,0.,-.414,.483,.867,.693,b=.034,c=.94)
        p.box('Bedrock',x,0.,.272,.356,.481,.224,b=.022,c=.86)
        p.box('Cedar',x,0.,.483,.147,.172,2.399,c=.71,grain=3)
        p.box('Bronze',x,0.,.49,.182,.21,.118,c=.83)
        p.box('Bronze',x,0.,2.628,.185,.204,.081,c=.88)
        p.beam('Cedar',(x,.0,2.058),(side*.48,0.,2.822),.087,.102,c=.8)
        p.box('Cedar',x,0.,2.805,.151,.863,.106,c=.83,grain=2)
        p.box('Cedar',0.,.284*side,2.899,2.943,.091,.12,c=.89,grain=1)
        p.rod('Rope',(.358*side,.0,2.815),(.273*side,0.,2.212),.018,n=5)
    p.box('Cedar',0.,0.,2.746,2.688,.134,.094,c=.71,grain=1)
    for j in range(11):
        p.box('Cedar',(j-5)*.261,0.,3.011,.11,.983,.061,c=.81+.047*cos(j*2),grain=2)
    _wreath(p.sub(0.,0.,1.716))


def _wheel(p,side):
    # The bronze cap is let through the wooden navel, with a single axle
    # across the vehicle and a small clear gap to the outside of the box.
    y = side*.462
    _band(p,'Cedar',0.,y,0.,((.337,.04),(.397,.04),(.397,-.04),(.337,-.04)),16,.89)
    for i in range(8):
        a = tau*(i+.25)/8.
        p.beam('Cedar',(.061*cos(a),y,.061*sin(a)),
               (.359*cos(a),y,.359*sin(a)),.044,.038,c=.74)
    p.rod('Cedar',(0.,side*.385,0.),(0.,side*.529,0.),.093,n=10)
    p.rod('Bronze',(0.,side*.526,0.),(0.,side*.561,0.),.064,n=8,end=.65)


def _cart(p):
    # The slab keeps both wheels and the pair of parking props on grade.
    p.box('Bedrock',-.123,0.,-.408,2.092,1.168,.528,b=.018,c=.96)
    q = p.sub(-.324,0.,.515)
    q.rod('Cedar',(0.,-.513,0.),(0.,.513,0.),.068,n=8,c=.68)
    for side in (-1,1):
        _wheel(q,side)
        y = .257*side
        q.box('Cedar',.366,y,.045,2.303,.08,.126,c=.79,grain=1)
        q.rod('Cedar',(1.50,y,.108),(1.633,y,.108),.036,n=7,c=.71)
        q.beam('Cedar',(.971,y,-.401),(.861,y,.107),.067,.071,c=.71)
        q.beam('Cedar',(.916,y,-.196),(.703,y,.074),.04,.045,c=.74)
        q.box('Cedar',0.,.339*side,.209,1.432,.054,.194,c=.75,grain=1)
        q.box('Cedar',0.,.339*side,.404,1.43,.056,.115,c=.93,grain=1)
        q.box('Linen',0.,.366*side,.431,1.308,.011,.058,c=_TEAL)
        q.box('Cedar',.691*side,0.,.214,.063,.667,.309,c=.91,grain=2)
        for x in (-.604,.604):
            q.box('Bronze',x,.341*side,.187,.048,.072,.367,c=.88)
            q.rod('Bronze',(x,.375*side,.46),(x,.391*side,.46),.019,n=6,end=.47)
        q.box('Cedar',0.,.336*side,.515,1.471,.081,.066,c=.93,grain=1)
    q.box('Cedar',.0,.0,.161,1.482,.728,.064,c=.85,grain=1)

    # Laurel sprays packed across the bed follow three low mounds. Some
    # blooms turn towards the street, others face the sky.
    q.box('Linen',0.,0.,.219,1.354,.63,.332,c=_GREEN[0])
    for j in range(13):
        x = (j-6)*.101
        for i in range(5):
            y = .126*(i-2)
            a = 2.4*j+1.7*i
            tip = (x+.114*cos(a),y*1.42+.081*sin(a),.676+.087*(1+sin(3*a)))
            _leaf(q,(x*.92,y*.86,.529),tip,(.057*sin(a),.057*cos(a),.013),(i+j)%2)
    for i in range(3):
        for j in range(7):
            x,y = (j-3)*.183+.029*sin(7*i+j),.193*(i-1)+.018*cos(j)
            h = .662+.045*sin(2*j+i)+.055*(i%2)
            a = 2.39996*j+i
            tilt = (1.99,1.38,.631)[i]+.29*sin(a)
            _rose(q,x,y,h,.075+.011*cos(a),tilt,a,_PETAL[(j+2*i)%3],(x,y,.5))


def make(p, variant):
    (_trellis,_cart)[variant](p)

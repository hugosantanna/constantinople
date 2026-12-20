"""Two trading houses by the Golden Horn, imagined near 1150.

A. The 1148 Venetian grant included existing workshops and houses at the
scala S. Marciani. The Pisans had a landing by the grant of 1111. Its exact
site and size are unknown [1, pp. 152-153]. The relative order west to east
draws on a later synthesis [1, fig. 7]. Site choices here are conjectural.

C. Equal arms, paired pans, an indicator and barrel weights draw on Hocker's
discussion of the eleventh-century Serçe Limanı finds [2]. The model scales
up the balance for a small parcel. Writing implements and wax are general
comparisons [3]. Small cord seals protected correspondence [4]. Marks on
amphoras could identify handlers, owners, makers or goods [5, p. 239].

D. Both wax tallies, pack shapes, tilted scale and raised bench are art
direction. The double knots and oversized ochre discs with three cuts are
invented details. No civic, guild or customs emblem is inferred.
See SOURCES in order.
"""
from math import cos, pi, sin, tau

TITLE = 'Venetian and Pisan landings'
STORY = 'Each quay has a faded blue double knot and an ochre seal marked with three cuts.'
MOTIFS = ('Packing bench and empty sling', 'Equal-arm balance and wrapped parcel')
SOURCES = (
    'https://doi.org/10.11588/propylaeum.911.c12071',
    'https://nauticalarch.org/wp-content/uploads/2016/01/INAQ1993-20-4.pdf#page=13',
    'https://www.bl.uk/stories/blogs/posts/keep-taking-the-wax-tablets',
    'https://libguides.ku.edu.tr/byzantine_art_and_architecture/byzantinesealsandcoins',
    'https://edizionicafoscari.unive.it/media/pdf/books/978-88-6969-114-0/978-88-6969-114-0-ch-07_g5t9y5y.pdf#page=13',
)

_BLUE = (73,129,189,255)
_SLATE = (40,77,133,255)
_FOAM = (130,179,215,255)
_OCHRE = (242,147,41,255)
_WHEAT = (222,193,134,255)
_IVORY = (234,224,183,255)
_MADDER = (162,46,58,255)
_LEES = (100,29,53,255)
_PETROL = (29,80,101,255)
_INDIGO = (45,49,112,255)

# Local points on the exposed face of each seal for the inspection camera.
SEALS = ((-.530,.570,.762),(.604,.464,1.412))


def _third(p):
    """Matching pairs of short bound knots, one tail cut, one still sealed."""
    p.rod('Linen',(-.106,.0,0),(.102,.0,0),.021,n=5,c=_SLATE)
    for side in (-1,1):
        x = side*.051
        p.rod('Linen',(x,0,.073),(x,.014,.005),.016,n=5,c=_BLUE)
        p.lathe('Linen',x,0,0,[(-.04,.019),(-.019,.04),(.021,.039),
                               (.048,.018)],n=6,c=_BLUE)
        p.rod('Linen',(x-.033,.022,-.026),(x+.032,.028,.027),.014,n=5,c=_FOAM)
        p.rod('Linen',(x+.026,.031,-.03),(x-.027,.038,.033),.012,n=5,c=_SLATE)
    p.rod('Linen',(-.051,.002,-.024),(-.093,.005,-.104),.017,n=5,c=_BLUE)
    p.rod('Linen',(.051,.007,-.021),(.026,.006,-.121),.013,n=5,c=_BLUE)
    p.rod('Linen',(.026,-.006,-.146),(.026,.027,-.146),.046,n=12,c=_OCHRE)
    p.rod('Linen',(.026,.026,-.146),(.026,.033,-.146),.035,n=10,c=_WHEAT)
    for i in (-1,0,1):
        p.box('Char',.026+.014*i,.033,-.164,.005,.003,.037,c=.73)


def _pack(p,w,d,h,dye):
    """Rounded cloth bunches either side of two tight lashings."""
    ring = [(-.80,-1.),(.79,-1.),(.98,-.55),(1.,.44),
            (.77,.889),(.18,1.),(-.69,.939),(-1.,.48),(-.98,-.58)]
    bands = [(-.5,.79),(-.413,.988),(-.279,.917),(-.24,.899),
             (.088,1.012),(.235,.887),(.278,.905),(.407,1.),(.5,.764)]
    loops = [[(x*w,y*r*d*.5,(1.+z*r)*h*.5) for y,z in ring] for x,r in bands]
    p.face('Linen',loops[0][::-1],dye)
    p.face('Linen',loops[-1],dye)
    for i,(left,right) in enumerate(zip(loops,loops[1:])):
        for j in range(len(ring)):
            pts = [left[j-1],left[j],right[j],right[j-1]]
            if i in (2,5):
                p.face('Rope',pts,.84)
            else:
                p.face('Linen',pts,dye)


def _ledger(p,count):
    """Wax set into a wooden tablet, propped for a clerk. The tally faces +Y."""
    p.sub(a=90.).profile('Cedar',[(-.08,-.011),(.078,-.011),(-.041,.222),
                                   (-.079,.207)],0,.39,c=.851)
    def at(x,z):
        return x,.078-(z+.011)*.119/.233+.002,z
    p.face('Char',[at(x,z) for x,z in ((-.17,.012),(-.17,.193),
                                       (.17,.193),(.17,.012))],.54)
    for i in range(count):
        x = (i-.5*(count-1))*.069
        p.beam('Linen',at(x-.01,.058),at(x+.011,.152),.007,.006,c=_WHEAT)
    p.rod('Bronze',(-.108,.111,.006),(.164,.113,.009),.01,n=5,c=.963,end=.36)


def _table(p,w,depth,height):
    for side in (-1,1):
        x = side*w*.408
        for sign in (-1,1):
            y = sign*depth*.350
            p.box('Wood',x,y,-.385,.113,.13,height+.321,c=.65,offset=True)
            p.beam('Cedar',(x,y,height*.44),(x*.603,y,height-.078),.084,.066,c=.75)
        p.box('Wood',x,0,height-.19,.139,.926*depth,.122,c=.696,grain=2)
    p.box('Char',0.,depth*.395,height-.203,w*.949,.103,.155,c=.86,grain=1)
    for i in (-1,0,1):
        p.box('Wood',.009*i,depth*i/3.,height-.083,
              w-.016*(i+1),depth/3.-.006,.083,c=.787+.07*i,grain=1)


def _awning(p):
    # A high ridge and stitched, scalloped front skirt over the clearing bay.
    for sign in (-1,1):
        x = sign*1.289
        p.box('Cedar',x,-.46,-.443,.16,.164,3.056,c=.723)
        p.beam('Wood',(x,-.436,2.489),(x,.642,2.429),.104,.089,c=.788)
        p.beam('Char',(x,-.461,1.822),(x,.397,2.477),.074,.077,c=.871)
        p.beam('Cedar',(x,-.466,2.581),(0.,-.465,3.237),.123,.112,c=.786)
        p.beam('Wood',(x,.504,2.421),(0.,.517,3.129),.08,.084,c=.819)
        p.beam('Wood',(x,-.581,2.604),(x,.586,2.445),.104,.097,c=.88)
        # Two studded pins fasten the skin above each side rail.
        for y,z in ((-.482,2.703),(.519,2.569)):
            p.rod('Bronze',(x,y,z-.141),(x,y,z+.036),.016,n=5)
            p.drum('Bronze',x,y,z+.023,.038,.028,n=6,c=.884,top=.021)
    p.beam('Wood',(0,-.632,3.286),(0,.621,3.119),.123,.112,c=.832)
    p.box('Char',0,-.466,2.467,2.632,.113,.163,c=.82,grain=1)

    for side in (-1,1):
        # Top winding and the turn over the eave share a single row.
        def point(j,v):
            u = j/16
            x = side*u*1.517
            y = -.657+1.319*min(v,1.)
            z = 3.407-.73*u-.178*min(v,1.)-.036*sin(pi*u)+.011*cos(j*pi/2)
            if v<=1.:
                z -= .045*sin(pi*v)*sin(pi*u)
            else:
                y += .028*(v-1.)+.013*sin(j*pi/2)
                z -= (v-1.)*(.144+.093*sin(j*pi/4)**2)
            return (x,y,z)
        for j in range(16):
            for a,b in ((0.,.25),(.25,.68),(.68,1.),(1.,1.81),(1.81,2.)):
                dye = _WHEAT if a>1. else (_LEES if j%4==3 else _MADDER)
                if j in (0,14) and a<1.81:
                    dye = _IVORY
                quad = [point(j,a),point(j+1,a),point(j+1,b),point(j,b)]
                uv = [(j*.21,a*2.3),((j+1)*.21,a*2.3),
                      ((j+1)*.21,b*2.3),(j*.21,b*2.3)]
                p.face('Linen',quad[::side],dye,uv[::side])


def _packing(p):
    _table(p,2.847,.978,.983)
    _awning(p)
    _pack(p.sub(.591,-.062,.981,a=-3.),1.073,.611,.467,_WHEAT)
    _pack(p.sub(.563,-.059,1.433,a=4.),.799,.48,.35,_MADDER)
    _ledger(p.sub(.689,.358,.983),2)
    # The broad sling remains on its two hooks, hanging slack and empty.
    for side in (-1,1):
        x = -.558+side*.44
        p.rod('Char',(x,-.47,2.523),(x,-.247,2.493),.042,n=6)
        for j in range(2):
            end = -.558+side*(.239-.096*j)
            p.rod('Rope',(x,-.287+.031*j,2.49),(end,-.317+.226*j,1.242),.015,n=5)
    def loop(j):
        t = j/10.
        z = 1.242-.12*sin(pi*t)
        return (-.797+.478*t,-.317,z),(-.701+.286*t,-.091,z)

    for i in range(10):
        a,b = loop(i)
        c,d = loop(i+1)
        p.face('Sackcloth',[a,c,d,b],.958 if i in (0,9) else .753)
    # A loose tie drapes over the edge of the cleared space.
    q = p.sub(-.556,.534,.908)
    for side in (-1,1):
        a = side*.051
        q.rod('Linen',(a,.001,.067),(a*1.4,-.062,.092),.017,n=5,c=_BLUE)
        q.rod('Linen',(a*1.4,-.062,.092),(a*6.,-.384,.089),.017,n=5,c=_BLUE)
        q.rod('Linen',(a*6.,-.384,.089),(a*4.,-.568,.088),.016,n=5,c=_SLATE)
    _third(q)


def _crosshead(p):
    # A single kingpost carries the balance from the projecting arm.
    p.box('Wood',0,-.383,-.419,.191,.17,3.71,c=.67)
    p.beam('Cedar',(0,-.512,2.993),(0,.327,2.993),.13,.149,c=.846)
    p.beam('Wood',(0,-.39,2.566),(0,.144,2.993),.094,.093,c=.792)
    p.box('Char',0,-.422,2.642,1.843,.104,.123,c=.919,grain=1)
    for side in (-1,1):
        p.beam('Cedar',(side*.052,-.427,1.969),
               (side*.782,-.427,2.714),.106,.113,c=.774)
        p.beam('Wood',(0,-.4,.337),(side*.813,-.35,.856),.108,.094,c=.873)
    p.lathe('Bronze',0,-.381,3.275,[(0,.113),(.046,.136),(.081,.063),
                                    (.147,.083),(.247,0)],n=7,c=.966)
    p.rod('Wood',(-1.036,-.244,2.69),(1.036,-.244,2.69),.085,n=8,c=.894)
    for x in (-.82,.82):
        p.beam('Wood',(x,-.44,2.68),(x,-.236,2.686),.104,.094,c=.82)

    # The loose packing cloth falls behind the pans, drawn up at one corner.
    def pt(j,v):
        t = j/16.
        return ((t-.5)*1.809+.069*v,
                -.209+.025*sin(7*pi*t+v)+.032*sin(pi*v),
                2.694-v*(1.324-.709*t+.253*sin(pi*t)))
    for j in range(16):
        for a,b in ((0.,.14),(.14,.49),(.49,.81),(.81,.876),(.876,.936),(.936,1.)):
            dye = _PETROL if j%4==0 else _INDIGO
            if j in (0,15) or a==.876:
                dye = _IVORY
            elif a==.81:
                dye = _SLATE
            p.face('Linen',[pt(j,a),pt(j+1,a),pt(j+1,b),pt(j,b)],dye,
                   [(j*.271,a*3),((j+1)*.271,a*3),((j+1)*.271,b*3),(j*.271,b*3)])


def _weight(p,stamped=True):
    p.lathe('Bronze',0,0,0,[(-.004,.07),(.038,.103),(.111,.101),
                              (.173,.065)],n=7,c=.929)
    if stamped:
        p.drum('Char',0,0,.171,.039,.012,n=5,c=.876)


def _balance(p):
    axis = 2.478
    # The vertical pointer tilts with the beam against a fixed fork.
    for y in (.066,.184):
        p.beam('Char',(0,y,axis-.043),(0,y,2.989),.044,.033,c=.924)
    p.rod('Bronze',(0,.03,axis),(0,.229,axis),.064,n=9,c=.991)
    p.rod('Bronze',(-.67,.125,axis-.136),(.67,.125,axis+.136),.035,n=7,c=.972)
    p.rod('Bronze',(.019,.22,axis-.031),(-.069,.22,axis+.34),.024,n=6,c=.937,end=.20)

    for side in (-1,1):
        x,y = side*.578,.125
        base = 1.476 if side==1 else 1.242
        high = axis+.117*side
        p.rod('Bronze',(x,.074,high),(x,.172,high),.046,n=6,c=.824)
        for j in range(3):
            angle = j*tau/3-pi*.5
            p.rod('Rope',(x+.304*cos(angle),y+.304*sin(angle),base+.092),
                  (x,y,high),.011,n=5,c=.793)
        p.lathe('Bronze',x,y,base,[(0,.154),(.098,.318),(.098,.286),
                                    (.019,.165),(.019,0.)],n=12,c=.997)
        if side<0:
            _weight(p.sub(x,y,base+.019))
            _weight(p.sub(x+.127,y+.069,base+.022,k=.46),False)
        else:
            _pack(p.sub(x,y,base+.017),.347,.249,.187,_IVORY)
            q = p.sub(x,.428,1.558)
            # Both lengths actually enter the pack above the bronze lip.
            for sign in (-1,1):
                q.rod('Linen',(sign*.051,0.,.069),(sign*.096,-.212,.096),
                      .016,n=5,c=_BLUE)
            _third(q)


def _weighing(p):
    _table(p,2.134,.83,.828)
    _crosshead(p)
    _balance(p)
    _pack(p.sub(.503,-.004,.826,a=6.),.87,.528,.326,_PETROL)
    _ledger(p.sub(-.452,.275,.828,a=6.),3)
    for x,y,k in ((-.806,-.058,1.),(-.546,-.092,.783)):
        _weight(p.sub(x,y,.828,k=k),k>=.85)


def make(p,variant):
    if variant==0:
        _packing(p)
    elif variant==1:
        _weighing(p)
    else:
        raise ValueError('Unknown landing study')

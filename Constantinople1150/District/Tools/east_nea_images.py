"""Original portraits in coloured tesserae for the Nea.

The surviving accounts describe sacred images. These particular faces,
colours and positions are a proposal. Neither text nor imported paintings
are used on the medallions.
"""
from math import pi,tau,sin,cos

from mason import Frame,triangulate
import stonework as sw


DARK=(18,11,14,255)
WALNUT=(62,30,14,255)
RUSSET=(106,47,19,255)
ROSE=(172,75,39,255)
HONEY=(204,119,58,255)
LIGHT=(246,184,102,255)
MILK=(248,221,171,255)
PEACOCK=(11,51,66,255)
INDIGO=(14,22,48,255)
CHERRY=(91,19,24,255)


class Panel:
    """Layer shallow relief on the small gold ground. Local +Y faces out."""
    def __init__(self,key,ceiling):
        self.p=Frame(sw.Piece('FH_EastNea'+key))
        self.ceiling=ceiling
        self.h=.003

    def point(self,x,y,h):
        return (-y,x,-h) if self.ceiling else (x,h,y)

    def tile(self,c,outline,m='Lime'):
        self.h+=.00142
        pts=[self.point(x,z,self.h) for x,z in outline]
        for tri in triangulate(tuple(outline)):
            self.p.face(m,[pts[i] for i in tri[::-1]],c)

    def oval(self,c,x,z,w,h,m='Lime',n=20):
        self.tile(c,[(x+w*cos(tau*j/n),z+h*sin(tau*j/n)) for j in range(n)],m)

    def stroke(self,c,pts,width,m='Lime'):
        self.h+=.00125
        last=None
        for i,(u,v) in enumerate(pts):
            a,b=pts[max(0,i-1)]
            d,e=pts[min(i+1,len(pts)-1)]
            du,dv=d-a,e-b
            k=width/(du*du+dv*dv)**.5
            row=[self.point(u-s*dv*k,v+s*du*k,self.h) for s in (-1,1)]
            if last is not None:
                face=[last[0],row[0],row[1],last[1]]
                self.p.face(m,face[::-1],c)
            last=row


def _portrait(key,elder=False,ceiling=False):
    p=Panel(key,ceiling)
    t,o,l=p.tile,p.oval,p.stroke
    p.p.rod('UmberBronze',p.point(0,0,-.047),p.point(0,0,.002),1.,n=48,c=.858)
    o(.912,0,0,.978,.978,'Gilt',48)
    o(.929,0,0,.947,.947,'BlueSmalt',48)
    o(.868,0,0,.905,.905,'GoldVault',48)
    o(RUSSET,0,.245,.56,.56,'Lime',36)
    o(.941,0,.245,.543,.543,'Gilt',36)
    if ceiling:
        t(.783,[(-.521,.172),(.521,.172),(.521,.322),(-.521,.322)],'RedSmalt')
        t(.873,[(-.076,.313),(.076,.313),(.076,.769),(-.076,.769)],'RedSmalt')
        for x,z in ((-.446,.252),(.446,.252),(0,.712)):
            o(.98,x,z,.036,.036,'PalaceSilver',9)
    # Clavus, shoulder folds and dark outlines of a seated bust.
    robe=PEACOCK if not elder else CHERRY
    t(INDIGO,[(-.761,-.464),(-.644,-.331),(-.245,-.17),(.215,-.163),(.584,-.261),
              (.764,-.449),(.603,-.651),(.399,-.784),(.173,-.862),(-.192,-.861),
              (-.447,-.767),(-.654,-.581)])
    t(robe,[(-.704,-.474),(-.592,-.343),(-.215,-.197),(.227,-.202),(.59,-.31),
            (.714,-.452),(.519,-.698),(.302,-.808),(-.214,-.823),(-.428,-.739)])
    t((154,40,25,255),[(-.417,-.281),(-.185,-.161),(.15,-.161),(.071,-.373),
                        (-.411,-.695),(-.554,-.47)])
    t(ROSE,[(-.169,.02),(.192,.005),(.187,-.211),(-.077,-.371),(-.218,-.208)])
    l(.953,[(-.596,-.378),(-.264,-.58),(.198,-.26),(.516,-.307)],.018,'Gilt')
    for k in range(3):
        l((42,92,117,255),[(.206+.082*k,-.277),(.074+.137*k,-.466),
                            (-.33+.255*k,-.764)],.016)
    hair=(105,90,65,255) if elder else WALNUT
    o(DARK,0,.198,.331,.427)
    # Unequal curls keep the tilework from reading as a mirrored mask.
    for s in (-1,1):
        for j in range(5):
            o(hair,s*(.269-.008*j),.322-.112*j,.084+.013*j,.137,n=11)
        o(RUSSET,.297*s,.156,.047,.099)
        o(HONEY,.301*s,.148,.031,.064)
    t(hair,[(-.301,.304),(-.258,.517),(-.12,.602),(.105,.603),(.256,.515),
            (.309,.233),(.247,-.063),(.16,-.236),(.016,-.296),(-.154,-.245),(-.237,-.093)])
    t(ROSE,[(-.267,.287),(-.227,.43),(-.088,.508),(.015,.491),(.191,.502),
            (.281,.346),(.255,.119),(.176,-.064),(.006,-.166),(-.188,-.075)])
    t(HONEY,[(-.244,.29),(-.173,.436),(-.047,.478),(.025,.462),(.171,.473),
             (.243,.315),(.205,.106),(.135,.028),(.022,.012),(-.195,.062)])
    for s in (-1,1):
        k=.006*s
        t(LIGHT,[(s*.055,.298),(s*.171,.376),(s*.214,.307),(s*.162,.277)])
        t(LIGHT,[(s*.082,.133),(s*.211,.201),(s*.187,.1),(s*.108,.065)])
        l(DARK,[(s*.032,.269),(s*.096,.305+k),(s*.187,.291),(s*.226,.261)],.011)
        o(DARK,s*.127,.225+k,.094,.046,n=14)
        o(MILK,s*.127,.219+k,.079,.031,n=13)
        o(WALNUT,s*.111,.226+k,.034,.039,n=10)
        o(DARK,s*.107,.222+k,.021,.03,n=10)
        o(MILK,s*.106-.01,.239+k,.009,.008,n=7)
        l(RUSSET,[(s*.064,.161),(s*.135,.151),(s*.203,.199)],.007)
        l(MILK if elder else RUSSET,[(s*.263,.44),(s*.293,.317),(s*.309,.259)],.009)
    t(RUSSET,[(-.037,.273),(-.003,.209),(-.055,.078),(.018,.042),(.071,.064),(.014,.083)])
    t(LIGHT,[(-.011,.262),(.03,.226),(.034,.101),(.058,.078),(.004,.08)])
    l(DARK,[(-.052,.052),(-.033,.059),(-.014,.043),(.02,.033),(.057,.055)],.006)
    t(hair,[(-.138,-.034),(-.062,.024),(.067,.026),(.143,-.025),(.048,-.005),(-.043,-.01)])
    t(CHERRY,[(-.093,-.034),(.006,-.015),(.086,-.031),(.024,-.067),(-.044,-.056)])
    l(LIGHT,[(-.042,-.056),(.011,-.064),(.049,-.049)],.007)
    for j in (-2,-1,0,1,2):
        l(MILK if elder else RUSSET,[(.082*j,-.076),(.072*j,-.127),(.053*j,-.222+.018*abs(j))],.009)
    # A bound Gospel book, with a cruciform arrangement of cabochons.
    t(DARK,[(.204,-.376),(.531,-.325),(.568,-.624),(.311,-.778),(.253,-.758)])
    t(.923,[(.223,-.386),(.516,-.346),(.547,-.61),(.29,-.745)],'Gilt')
    t(CHERRY,[(.263,-.417),(.497,-.384),(.512,-.593),(.308,-.694)])
    for x,z in ((.395,-.521),(.326,-.545),(.467,-.497),(.381,-.45),(.412,-.602)):
        o(.912,x,z,.025,.025,'PalaceSilver',9)
    p.p.mesh.save(False)


def register():
    _portrait('Youth')
    _portrait('Elder',True)
    _portrait('Majesty',ceiling=True)


def icon(p,x,y,z,r,yaw=0.,elder=False):
    p.instance('FH_EastNeaElder' if elder else 'FH_EastNeaYouth',x,y,z,yaw,k=r,limit=107.)

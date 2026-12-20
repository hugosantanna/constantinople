"""Original glass and gold tesserae for the Mangana church.

The icon is drawn in the 1024-unit working square below. All colour fields,
letters, tessera heights, inclusions and tilts are generated from this file.
No scans or image dependencies. See Docs/StGeorgeChurch.md for sources.
"""
from math import cos, sin, tau
import sys
import cv2
import numpy as np

import stonework as sw


STARS='GeorgeStars'
PATRON='GeorgePatron'
COBALT='GeorgeCobalt'
PITCH={STARS:1.65, PATRON:2.25, COBALT:1.75}


def register(world):
    from district_surfaces import material
    module=sys.modules[__name__]
    for key,px in ((STARS,1024),(PATRON,2048),(COBALT,1024)):
        material(module,key,key,px)
        world['materials'][key]=sw.surfaces[key]
    return list(PITCH)


def rgb(c):
    return (c>>16,(c>>8)&255,c&255)


def points(path):
    out=[]
    for p in path:
        if len(p)==2:
            out.append(np.asarray(p))
        else:
            a=out[-1]
            b,d,c=np.reshape(p,(3,2))
            for t in np.arange(1,17)/16.:
                out.append(a*(1-t)**3+3*b*t*(1-t)**2+3*d*t*t*(1-t)+c*t**3)
    return np.asarray(out)


class Design:
    def __init__(self,size,base):
        self.plate=np.full((size,size,3),rgb(base),'u1')
        self.s=size/1024.

    def poly(self,c,*args):
        xy=np.rint(points(args)*self.s).astype('i')
        cv2.fillPoly(self.plate,[xy],rgb(c))

    def disc(self,c,x,y,r,ry=None,angle=0):
        cv2.ellipse(self.plate,(round(x*self.s),round(y*self.s)),
                    (round(self.s*r),round(self.s*(r if ry is None else ry))),
                    angle,0,360,rgb(c),-1)

    def line(self,c,w,*args):
        xy=np.rint(points(args)*self.s).astype('i')
        cv2.polylines(self.plate,[xy],False,rgb(c),max(1,round(w*self.s)))

    def star(self,x,y,r,colour,n=8):
        self.poly(colour,*[(x+k*r*cos(tau*i/(2*n)),y+k*r*sin(tau*i/(2*n)))
                           for i in range(2*n) for k in [1 if i%2==0 else .35]])


def heaven(d):
    # A staggered pair of eight-pointed stars, with an olive and pearl
    # rosette at each alternate crossing. Mean gold area exceeds two thirds.
    for x,y in ((256,256),(768,768)):
        d.disc(0xb78536,x,y,201)
        d.disc(0xe5be66,x,y,192)
        d.disc(0xad7834,x,y,166)
        d.disc(0xdfac50,x,y,157)
        for i in range(32):
            a=tau*(i+.5)/32.
            d.disc(0xffe8a9,x+179*cos(a),y+179*sin(a),8.8)
        for r,c in ((231,0x8a4836),(206,0x1b394b),(173,0x325d70),(137,0xe2ae53),(91,0xffefb7)):
            d.star(x,y,r,c)
        d.disc(0x8d3f32,x,y,23)
    for x,y in ((768,256),(256,768)):
        for i in range(8):
            a=tau*i/8
            for r,w,h,c in ((66,57,17,0xad753d),(62,48,11,0xffe6a3)):
                d.disc(c,x+r*cos(a),y+r*sin(a),w,h,45*i)
        d.disc(0x295a54,x,y,27)
        d.disc(0xf5cd79,x,y,15)



def cobalt(d):
    """Sixteen panels over the windows with a star in a pointed oval."""
    lapis=0x163270
    rim=0x0c224f
    sky=0x2b6297
    ochre=0xcf9142
    gilt=0xf2cf7d
    pearl=0xfdf1d0
    blue=0x5091b0
    # Continue the fine borders without a hard discontinuity in U.
    for s in (1,-1):
        def y(v):
            return 512+s*(512-v)
        for z,w,c in ((19,38,rim),(52,31,ochre),(48,17,gilt),
                      (83,28,sky),(116,17,pearl),(139,12,rim)):
            d.line(c,w,(-3,y(z)),(1027,y(z)))
        for j in range(24):
            d.disc(pearl,21+42.667*j,y(82),8.)
        for j in (0,512,1024):
            d.line(sky,29,(j-256,512),(j-149,y(310),j-48,y(321),j,y(189)),
                   (j+48,y(321),j+149,y(310),j+256,512))
            d.line(blue,9,(j-256,512),(j-149,y(310),j-48,y(321),j,y(189)),
                   (j+48,y(321),j+149,y(310),j+256,512))
        for i in (-1,1):
            d.poly(gilt,(512+i*211,y(344)),(512+i*327,y(195)),(512+i*327,y(301)))
            d.poly(pearl,(512+i*254,y(321)),(512+i*413,y(257)),(512+i*381,y(301)))
    for x in (0,512,1024):
        if x==512:
            for w,h,c in ((183,295,rim),(169,276,ochre),(159,261,gilt),
                          (147,242,lapis),(132,215,sky),(113,192,rim)):
                d.disc(c,x,512,w,h)
            for j in range(28):
                a=tau*j/28
                d.disc(pearl,x+138*cos(a),512+227*sin(a),7.)
            for k,c in ((1.,gilt),(.69,ochre),(.48,pearl)):
                d.poly(c,*[(x+k*r*131*cos(tau*j/16),512+k*r*222*sin(tau*j/16))
                            for j in range(16) for r in [1 if j%2==0 else .313]])
            d.disc(0x865042,x,512,19,33)
        else:
            for j in range(8):
                a=j*tau/8
                for w,h,c in ((56,24,blue),(44,14,pearl)):
                    d.disc(c,x+89*cos(a),512+119*sin(a),w,h,45*j)
            d.disc(ochre,x,512,44,59)
            d.disc(gilt,x,512,39,48)
            d.disc(lapis,x,512,25,34)
            d.disc(pearl,x,512,12,15)


def epigraphy(d,x,y,text):
    # Greek capitals using a lunate sigma. Separate strokes keep the
    # narrow iota distinct from a joint in the tesserae.
    glyphs={
        'A':(((0,1),(.5,0),(1,1)),((.19,.62),(.81,.62))),
        'G':(((0,1),(0,0),(1,0)),),
        'I':(((.5,0),(.5,1)),((.18,0),(.82,0)),((.18,1),(.82,1))),
        'O':(((.5,0),(-.19,0,-.19,1,.5,1),(1.19,1,1.19,0,.5,0)),),
        'C':(((.95,.14),(-.22,-.49,-.22,1.49,.95,.86)),),
        'E':(((1,0),(0,0),(0,1),(1,1)),((0,.5),(.79,.5))),
        'P':(((0,1),(0,0),(.48,0),(1.21,0,1.21,.54,.48,.54),(0,.54)),),
        'W':(((0,1),(.31,1),(.31,.79),(-.12,.49,.08,0,.5,0),
              (.91,0,1.12,.49,.69,.79),(.69,1),(1,1)),)
    }
    for ch in text:
        if ch!=' ':
            for line in glyphs[ch]:
                seq=[tuple((x+v*31 if i%2==0 else y+v*49) for i,v in enumerate(p))for p in line]
                d.line(0x692f27,7,*seq)
        y+=69 if ch!=' ' else 30


def head(d):
    skin=0xb3764e
    light=0xe0a56a
    ochre=0xcc905e
    ivory=0xffd99c
    dark=0x462c27
    umber=0x764635
    # Upper curls have their own mid-tones and highlights.
    d.disc(0x2c2522,510,333,185,187)
    curls=((352,348,39),(362,289,43),(389,232,46),(441,185,43),(495,179,51),
           (550,185,47),(594,195,43),(642,224,47),(668,276,41),(679,330,35),
           (668,382,41),(645,439,32),(366,417,40),(380,462,24))
    for i,(x,y,r) in enumerate(curls):
        d.disc(0x2c2320,x,y,r+7)
        d.disc(0x67402c,x,y,r-4)
        d.disc(0x3e2b23,x+4,y+4,r-8)
        p=[(x+r*.98*cos(.43*i+t)*(.97-t/11),y+r*.96*sin(.43*i+t)*(.97-t/11))
           for t in np.arange(.12,7.,.15)]
        d.line(0x98623f,6,*p)
    # Neck and ears.
    d.poly(dark,(416,452),(584,453),(594,584),(646,624),(513,707),(378,625),(424,586))
    d.poly(0x8b5037,(429,486),(573,485),(584,592),(617,622),(517,681),(399,623),(437,586))
    d.poly(ochre,(446,548),(545,567),(587,631),(511,670),(434,605))
    d.line(light,8,(454,595),(495,645),(527,645))
    for s in (-1,1):
        x=510+s*132
        d.disc(dark,x,423,24,57,s*11)
        d.disc(ochre,x,423,18,48,s*11)
        d.line(umber,7,(x+s*12,401),(x-s*2,411),(x+s*6,433),(x-s*1,452))
    outline=[(377,377),(373,253,415,236,514,232),(620,228,664,280,647,388),
             (634,475,568,575,505,578),(449,578,393,492,377,377)]
    d.poly(0x32241f,*outline)
    d.poly(0x945336,(386,369),(380,269,436,250,511,244),(616,240,652,283,634,385),
           (621,467,561,557,504,569),(456,568,401,476,386,369))
    d.poly(skin,(398,364),(396,276,453,253,503,250),(605,251,638,302,619,385),
           (603,458,546,557,503,556),(467,555,405,461,398,364))
    d.poly(ochre,(403,335),(414,260,468,258,540,260),(576,272,587,299,595,328),
           (552,304),(520,333),(493,326),(452,302))
    d.poly(light,(428,306),(442,261,504,259,543,279),(499,287),(489,318),(451,298))
    d.line(ivory,6,(455,281),(476,272),(492,273))
    # Locks extending over the brow.
    for x,y,r in ((387,312,35),(405,258,38),(438,247,31),(477,236,28),(515,232,30),
                  (553,232,27),(590,251,26),(623,280,31),(647,324,22)):
        d.disc(0x302421,x,y,r,r*.95)
        d.disc(0x5a3729,x,y-6,.79*r,.73*r)
        d.disc(0x362720,x-5,y-8,.6*r,.58*r)
        d.line(0xa26b3e,4,(x-7,y-18),(x+12,y-11,x+8,y+9,x-11,y+7))
    # Warm cheeks, elongated eyes and arched brows.
    for s in (-1,1):
        def fp(*coords):
            return tuple(509+s*u if i%2==0 else u for i,u in enumerate(coords))
        d.poly(0xad603d,fp(18,422),fp(56,401),fp(109,395),fp(89,448),fp(62,479),fp(36,464))
        d.poly(ochre,fp(15,413),fp(51,397),fp(92,397),fp(68,417),fp(32,440))
        d.line(light,9,fp(53,407),fp(74,403),fp(92,397))
        d.line(ivory,4,fp(34,409),fp(52,405))
        d.line(umber,7,fp(26,448),fp(60,475),fp(67,497))
        d.line(0x904e35,8,fp(19,393),fp(52,398),fp(83,392))
        d.poly(0x664133,fp(13,366),fp(34,333,53,316,81,332),fp(111,364),
               fp(78,385),fp(43,389),fp(15,380))
        d.poly(0x32231e,fp(19,370),fp(46,333,73,340,108,362),
               fp(75,389,47,395,19,370))
        d.poly(0xe2c792,fp(27,369),fp(51,344,72,352,94,363),fp(80,379,52,387,27,369))
        x=509+s*57-5
        d.disc(dark,x,366,17,20)
        d.disc(0x69452e,x-2,369,12,13)
        d.disc(0x241d1c,x,365,9,13)
        d.disc(0xf3e6be,x-5,359,4.7)
        d.line(0x2b2322,7,fp(22,368),fp(53,337,74,348,108,362))
        d.line(0x9d613e,5,fp(21,353),fp(37,333,68,321,92,345))
        d.line(light,5,fp(29,341),fp(56,312,79,323,98,343))
        d.line(0x3c2924,11,fp(11,340),fp(38,305,71,290,110,333))
        d.line(0x5d3428,6,fp(13,339),fp(18,325),fp(42,312))
    # Narrow nose and two short upper-lip planes.
    d.poly(0x844736,(499,335),(521,334),(523,405),(540,440),(514,458),(480,441),(495,421))
    d.poly(0xd39259,(498,343),(510,348),(508,410),(519,437),(491,436),(497,408))
    d.line(0xf0b974,7,(500,355),(498,396),(493,427))
    d.line(ivory,5,(493,434),(508,436))
    d.line(0x58312a,7,(478,442),(492,448),(511,451),(529,441))
    d.line(light,6,(485,454),(476,474))
    d.line(ochre,5,(516,454),(527,474))
    d.poly(0x9f4431,(463,487),(492,474),(504,478),(517,474),(549,485),(517,500),(489,501))
    d.line(dark,6,(466,487),(492,482),(505,486),(517,482),(547,485))
    d.line(0xdb8557,6,(486,492),(508,495),(524,491))
    d.line(0x824534,6,(484,507),(510,511),(531,505))
    d.poly(ochre,(477,523),(503,508),(532,518),(524,539),(502,545))
    d.line(light,7,(492,521),(514,520))
    d.line(ivory,4,(496,521),(504,521))


def patron(d):
    gold=0xdfb258
    pearl=0xf4e2b7
    red=0x96392e
    ink=0x342825
    # Raised disc leaves the letters clear of the filets.
    for radius,tone in ((332,0x9f6839),(323,0xf0c870),(298,0x9b633d),(291,0xecbb5a)):
        d.disc(tone,511,401,radius,.974*radius)
    for radius,tone in ((284,red),(276,0xffe39a),(268,0x966238),(259,0xedc064),(242,0xdeb055)):
        d.disc(tone,511,377,radius)
    for i in range(52):
        a=tau*i/52
        d.disc(0xffe2a1,511+251*cos(a),377+251*sin(a),6)
    epigraphy(d,114,152,'O AGIOC')
    epigraphy(d,887,122,'GEWPGIOC')
    # Chlamys and a cuirass of overlapping scales.
    d.poly(ink,(46,1024),(78,797,68,693,323,620),(454,566),(600,557),(743,609),
           (923,669,924,790,994,1024))
    d.poly(0x365466,(109,1024),(144,709),(425,581),(571,582),(846,705),(903,1024))
    for i in range(5):
        for j in range(10):
            x=242+j*59+(i%2)*29
            y=990-62*i+.00016*(x-512)**2
            d.disc(ink,x,y,32,52)
            d.disc(0x62797d,x,y-5,27,48)
            d.disc(0xa2b0aa,x,y-14,21,47)
            d.disc(0x254554,x-4,y-21,20,42)
            d.line(0xd3c69c,6,(x,y-11),(x,y+26))
    for c,width in ((ink,111),(0x873527,94),(gold,78),(0x85372e,60)):
        d.line(c,width,(321,632),(414,746,563,789,702,620))
    for i in range(15):
        t=i/14
        x=321+318*t+61*t*t
        y=625+425*t*(1.-t)
        d.disc(pearl,x,y,12)
        if i%2:
            d.disc(0x396562,x,y,8)
    for s in (-1,1):
        def fp(*coords):
            return tuple(511+s*v if i%2==0 else v for i,v in enumerate(coords))
        d.poly(0x552631,fp(118,592),fp(246,605),fp(438,665,441,790,497,1024),
               fp(193,1024),fp(117,805))
        d.poly(red,fp(142,603),fp(305,631),fp(410,679,446,875,472,1024),
               fp(219,1024),fp(177,853))
        d.poly(0xa34132,fp(177,618),fp(311,654),fp(390,712,426,904,435,1024),
               fp(220,792))
        d.line(0x742b2b,20,fp(221,657),fp(304,748),fp(357,914))
        d.line(0xce6041,10,fp(224,648),fp(313,723),fp(364,865))
        d.line(0xcf663f,11,fp(308,670),fp(388,774),fp(429,929))
        d.line(gold,24,fp(140,598),fp(182,825),fp(224,1024))
        d.line(pearl,7,fp(135,599),fp(177,825),fp(219,1024))
    head(d)
    # Gold fibula, studded shield and a lance in the right hand.
    for radius,c in ((69,ink),(62,gold),(50,0x843922),(43,0xa87738),(33,0x2f6569)):
        d.disc(c,311,696,radius)
    d.star(311,696,28,pearl)
    for i in range(11):
        d.disc(pearl,311+50*cos(tau*i/11),696+50*sin(tau*i/11),6)
    for r,c in ((245,ink),(234,0xe3ad4d),(218,0x2e5159),(176,0xd19241),(170,0x336578)):
        d.disc(c,890,1015,r,r*1.21,5)
    for i in range(31):
        d.disc(pearl,889+194*cos(tau*i/31),1015+236*sin(tau*i/31),8)
    for angle in (0,45,90,135):
        d.disc(0xd0a052,890,1015,158,18,angle)
    d.disc(ink,890,1015,78,80)
    d.disc(gold,890,1015,69,70)
    d.disc(0xa4562f,890,1015,53,52)
    d.disc(0xeab95c,885,1003,34,34)
    d.line(ink,39,(211,438),(245,1024))
    d.line(0xba7735,24,(211,438),(245,1024))
    d.line(0xf3c46e,6,(218,438),(251,1024))
    d.poly(ink,(198,240),(250,418),(212,456),(179,417))
    d.poly(0xaeb8ac,(200,280),(242,416),(211,446),(190,413))
    d.poly(0x4d666a,(200,280),(214,444),(190,413))
    d.line(pearl,5,(205,309),(215,430))
    for j in range(3):
        d.line(gold,9,(190,448+13*j),(235,445+13*j))
    d.poly(0x452824,(151,830),(209,767),(281,802),(271,932),(210,969),(128,951))
    d.poly(0xac6744,(163,850),(212,785),(266,809),(256,928),(174,955),(138,931))
    d.line(ink,39,(221,901),(242,1016))
    d.line(0xba7735,24,(221,901),(242,1016))
    d.line(0xf3c46e,5,(225,901),(246,1016))
    d.poly(0xac6744,(164,847),(197,806),(223,807),(235,919),(187,936),(158,914))
    for i in range(4):
        y=812+i*29
        x=244-i*5
        d.line(ink,32,(x-48,y+10),(x-25,y),(x+25,y+5))
        d.line(0xc98551,23,(x-48,y+10),(x-25,y),(x+25,y+5))
        d.line(0xe4aa6a,7,(x-32,y+5),(x+22,y+9))
    d.line(0x793e2e,40,(170,865),(199,823),(246,807))
    d.line(0xcf8851,31,(170,865),(199,823),(246,807))
    d.line(0xeeb87f,7,(172,850),(214,814),(236,809))
    d.poly(0x8f4e35,(158,886),(163,846),(188,820),(204,815),(198,850),(185,897),(172,902))
    d.line(0xd99d6a,8,(167,860),(180,848),(192,839))
    d.line(0x6e3d2e,5,(165,870),(181,865),(194,859))
    d.line(0x6e3d2e,5,(162,897),(180,891),(190,885))
    d.line(0xd3a569,7,(163,919),(187,924),(201,917))
    for margin,c,w in ((21,ink,45),(23,0x38736c,31),(22,gold,19),(40,0x84372c,11)):
        a,b=margin,1024-margin
        d.line(c,w,(a,a),(b,a),(b,b),(a,b),(a,a))
    for i in range(28):
        for x,y in ((22,26+36*i),(1002,26+36*i),(26+36*i,21),(26+36*i,1002)):
            d.disc(pearl,x,y,7.5)


def make(key,size):
    """Different tilts on different tesserae, with a narrow recessed bed.

    UV rows are built with periodic noise, then the normals differentiate
    the entire plate. The reflective gold layer stops at the lime joint.
    """
    side=PITCH[key]
    n,base,paint={STARS:(144,0xdfad56,heaven),PATRON:(253,0xe0af5b,patron),
                  COBALT:(159,0x183778,cobalt)}[key]
    d=Design(size,base)
    paint(d)
    rng=np.random.default_rng(7243+n)
    detail=rng.uniform(-1,1,(n,n,6)).astype('f4')
    colour=np.empty_like(d.plate)
    height=np.empty((size,size),'f4')
    rough=np.empty_like(height)
    metal=np.empty_like(height)
    cavity=np.empty_like(height)
    for j in range(0,size,96):
        chunk=slice(j,min(j+96,size))
        v,u=np.mgrid[chunk,0:size].astype('f4')+.5
        a,b=u/size,v/size
        v=n*b+.24*np.sin(tau*3*a)+.17*np.sin(tau*5*a+tau*3*b)
        iy=np.floor(v).astype('i')
        u=n*a+.23*np.sin(tau*2*a+tau*3*b)+.227*np.sin(tau*8*b)+.173*np.sin(tau*iy*41./n)
        ix=np.floor(u).astype('i')
        p,q,s,t,l,w=np.moveaxis(detail[iy%n,ix%n],2,0)
        x,y=u-ix-.5,v-iy-.5
        edge=np.maximum(np.abs(x),np.abs(y))
        bevel=np.clip((edge-.348-.034*s)*7.82,0.,1.)
        mix=np.clip((edge-.435-.022*s)*12.,0.,1.)
        grain=rng.uniform(-1,1,a.shape).astype('f4')
        height[chunk]=(.00039*(p*x+q*y)+.00019*l+.000036*grain-.00061*bevel-.00046*mix)
        # A narrow band of split cubes follows the painted outlines while
        # the broader colour areas turn in ranks on individual tesserae.
        cy=np.clip(np.rint(b*size-y*size/n-.5).astype('i'),0,size-1)
        cx=np.clip(np.rint(a*size-x*size/n-.5).astype('i'),0,size-1)
        val=d.plate[chunk]*.56+d.plate[cy,cx]*.44
        au=((val[:,:,0]>155)&(val[:,:,1]>111)&(val[:,:,2]<152)&(val[:,:,0]-val[:,:,1]<64)).astype('f4')
        if key==PATRON:
            face=((a-.5)/.145)**2+((b-.42)/.234)**2
            au*=face>1.
        base=val*(1.+.069*t+.047*l+.022*grain)[:,:,None]
        base+=(8.9*s)[:,:,None]
        colour[chunk]=np.clip(base*(1.-.76*mix[:,:,None])+np.array([41,51,73] if key==COBALT else [85,65,46])*.76*mix[:,:,None],0.,255.)
        cavity[chunk]=mix*61.+bevel*11.
        rough[chunk]=.504-.176*au+.085*w+.30*mix+.025*grain
        metal[chunk]=au*(.744+.15*l)*(1.-mix)
    dx=(np.roll(height,1,1)-np.roll(height,-1,1))*(.5*size/side)
    dy=(np.roll(height,1,0)-np.roll(height,-1,0))*(.5*size/side)
    z=127.5/np.sqrt(dx*dx+dy*dy+1.)
    normal=np.dstack((127.5+dx*z,127.5+dy*z,127.5+z))
    arm=np.dstack((250.-cavity,255.*rough,255.*metal))
    def encode(im):
        return np.clip(im+.5,0.,255.).astype('u1')
    return colour,encode(normal),encode(arm),(side,side)

"""An original tessellated pavement for the upper hall.

Vita Basilii 89 describes radiating stone bands, a peacock and four
eagles in a *bedchamber*. This is a design analogy for a different
space. No ancient drawing or measured pavement underlies these birds.
The mortar, fall of the rows and slight tilt of every cube are generated
at the scale of the room rather than screen resolution.
"""
from math import pi, sin, cos, radians, tau
import numpy as np
from finishes import cv2, maps, writeimage, norm, TEXTURES

INK=0x362d2a
NIGHT=0x172c38
PLUM=0x682f30
RED=0x9c4b39
CLAY=0xc5734b
AMBER=0xe4ae62
PALE=0xe9ce97
CREAM=0xebdfc4
GROUND=0xd7c5a6
OLIVE=0x616541
LEAF=0x738960
JADE=0x285e53
MINT=0x6eaa97
SKY=0x5a94b0
OCEAN=0x2b6480
BLUE=0x2b456c

def rgb(c):
    return (c>>16,(c>>8)&255,c&255)

class Inlay:
    """Square drawing field of 1000 units. Positive y points to the door."""
    def __init__(self,n):
        self.image=np.full((n,n,3),rgb(GROUND),np.uint8)
        self.k=n/1000.

    def point(self,x,y):
        return (round((x+500)*self.k),round((y+500)*self.k))

    def lines(self,m,w,pts,closed=False):
        xy=np.array([self.point(x,y) for x,y in pts],np.int32)
        cv2.polylines(self.image,[xy],closed,rgb(m),max(1,round(w*self.k)),cv2.LINE_8)

    def poly(self,m,pts,edge=None,w=5):
        xy=np.array([self.point(x,y) for x,y in pts],np.int32)
        cv2.fillPoly(self.image,[xy],rgb(m))
        if edge is not None:self.lines(edge,w,pts,True)

    def oval(self,m,x,y,w,h=None,angle=0.):
        axis=(max(1,round(w*self.k)),max(1,round((h or w)*self.k)))
        cv2.ellipse(self.image,self.point(x,y),axis,angle,0.,360.,rgb(m),-1)

    def bead(self,x,y,colors):
        for m,r in colors:self.oval(m,x,y,r)

    def field(self):
        for r,m in ((500,INK),(492,AMBER),(485,PLUM),(460,INK),(454,CREAM),(445,OLIVE),
                    (439,GROUND)):
            self.oval(m,0,0,r)
        for i in range(64):
            a=tau*i/64.
            def pt(r,t):
                return r*sin(a+t),r*cos(a+t)
            self.poly(PALE if i%2 else CLAY,[pt(463.,0),pt(473.,-.042),
                      pt(483.,0),pt(473.,.042)])
        for i in range(128):
            a=tau*(i+.5)/128
            self.oval(RED,450*sin(a),450*cos(a),2.9)

def spray(p,side):
    """Leaf, berry and stalk beneath the feet."""
    def xy(s,t=0.):
        return (side*(105+228*sin(s)),363-235*(1-cos(s))+t)
    p.lines(INK,12,[xy(s) for s in np.linspace(-.39,1.29,32)])
    p.lines(OLIVE,6,[xy(s,-1.) for s in np.linspace(-.39,1.29,32)])
    for j in range(6):
        s=.025+j*.219
        x,y=xy(s)
        p.lines(OLIVE,6,[(x,y),(x+side*5,y-29),(x-side*9,y-51)])
        p.oval(OLIVE,x+side*18,y-38,12,25,side*36)
        p.oval(LEAF,x+side*18,y-37,7,19,side*36)
        p.oval(JADE,x+side*19,y+8,20,9,-side*17)
        p.bead(x-side*9,y-53,[(PLUM,10),(CLAY,7),(AMBER,3)])
    p.bead(0,397,[(PLUM,23),(AMBER,16),(RED,9)])

def peacock(p):
    p.field()
    # The eyes are staggered. The feather widths decrease towards the breast.
    for tier,(count,r,l,w,start) in enumerate([(25,363,198,35,108),(20,270,189,32,108),
                                           (16,186,136,28,107)]):
        for i in range(count):
            angle=(2*i/(count-1)-1)*start
            a=radians(angle)
            def pt(h,x=0):
                return (h*sin(a)+x*cos(a),41.-h*cos(a)+x*sin(a))
            for shade,scale in [(NIGHT,1.),(JADE,.91),(MINT if (i+tier)%2 else LEAF,.78)]:
                p.oval(shade,*pt(r-.34*l),w*scale,.623*l*scale,angle)
            for s in (-1,1):
                for j in range(7):
                    h=r-l*(.806-.081*j)
                    p.lines(JADE,4.,[pt(h),pt(h+.12*l,s*w*(.556+.19*sin(pi*j/7)))])
            p.lines(AMBER,4.,[pt(r-l*.987),pt(r-24)])
            for k,(m,q) in enumerate([(INK,.815),(AMBER,.736),(RED,.615),
                                     (MINT,.538),(BLUE,.423),(NIGHT,.277)]):
                p.oval(m,*pt(r-4+k*2.),w*q,1.207*w*q,angle)
            p.oval(PALE,*pt(r+1,-.21*w),3.4)
    for s in (-1,1):
        spray(p,s)
        p.lines(INK,17,[(s*39,234),(s*46,316),(s*33,355)])
        p.lines(AMBER,9,[(s*39,234),(s*46,316),(s*33,355)])
        for i in (-1,0,1):
            p.lines(INK,7,[(s*33,355),(s*(43+21*i),371)])
    p.oval(NIGHT,0,129,132,164)
    p.oval(BLUE,0,121,119,159)
    for s in (-1,1):
        p.oval(INK,s*94,149,63,140,s*20)
        p.oval(RED,s*94,148,56,128,s*20)
        for i in range(6):
            x=s*(45+17*i)
            p.poly(AMBER if i%2 else CLAY,[(x,57+8*i),(x+s*12,99),
                   (x-s*11,213),(x-s*37,256-7*i),(x-s*33,186)],PLUM,4)
        p.oval(NIGHT,s*84,82,64,83,s*23)
        p.oval(JADE,s*84,82,54,74,s*23)
        for j in range(3):
            for i in range(3):
                x=s*(62+21*i+3*j)
                p.oval(MINT,x,54+27*j-7*i,9,16,s*14)
                p.oval(JADE,x,47+27*j-7*i,8,9,s*14)
    # Neck tapers towards the crest. Rings of limestone pick out the eye.
    for x,w,m in ((0,65,NIGHT),(0,56,OCEAN),(-8,39,BLUE),(-13,30,OCEAN)):
        p.oval(m,x,95,w+11,141)
        p.lines(m,w*1.44,[(x,95),(x-6,20),(x-35,-62),(x-31,-141),(x-4,-207)])
    p.lines(SKY,12,[(-33,88),(-39,32),(-65,-63),(-62,-140),(-28,-201)])
    for j in range(5):
        for i in range(3+(j%2)):
            x=(i-1-.5*(j%2))*22
            p.lines(MINT,5,[(x-8,77+26*j),(x,87+26*j),(x+8,77+26*j)])
    for i in range(-2,3):
        x=-22+i*25
        h=-343+4*i*i
        p.lines(NIGHT,6,[(2,-234),(x,h)])
        p.bead(x,h,[(NIGHT,14),(MINT,9),(AMBER,5)])
    p.poly(AMBER,[(39,-247),(84,-235),(115,-204),(37,-213)],INK,6)
    p.oval(NIGHT,2,-230,62,48,-9.)
    p.oval(OCEAN,2,-230,54,41,-9.)
    p.poly(CREAM,[(-40,-236),(-8,-251),(36,-247),(55,-227),(19,-216),(-8,-222)])
    p.bead(20,-235,[(INK,16),(AMBER,11),(NIGHT,8)])
    p.oval(CREAM,23,-239,3.5)
    p.lines(PALE,5,[(-26,-206),(-12,-200),(4,-204)])

def eagle(p):
    p.field()
    # Single head and paired open wings. The outside row has longer primaries.
    for s in (-1,1):
        def reflect(pts):
            return [(s*x,y) for x,y in pts]
        def part(m,pts,line=INK,w=7):
            p.poly(m,reflect(pts),line,w)
        part(RED,[(42,-77),(102,-146),(193,-151),(268,-115),(355,-169),
                  (385,-73),(341,91),(275,180),(123,91),(61,114)])
        for i in range(8):
            q=i/7
            x=131+201*q
            y=-72-68*q
            u=151+253*q
            v=212-226*q*q
            part(AMBER if i%2 else CLAY,
                 [(x-21,y),(x+10,y-15),(u+11,v-34),(u,v),(u-21,v-19)],PLUM,6)
            p.lines(PLUM,4,reflect([(x-3,y+24),(u-6,v-29)]))
        part(PLUM,[(35,-79),(135,-173),(231,-188),(292,-215),(322,-270),
                   (352,-201),(352,-145),(296,-61),(205,15),(99,28)])
        p.lines(AMBER,11,reflect([(81,-95),(147,-150),(233,-167),
                              (303,-198),(322,-240)]))
        for j in range(3):
            for i in range(5-j):
                x=105+43*i+j*12
                y=-95-23*i+35*j
                p.oval(CLAY,s*x,y,25,35,-s*31)
                p.oval(PALE,s*x,y,15,19,-s*31)
                p.oval(RED,s*x,y-7,12,14,-s*31)
        for i in range(3):
            r=i*38
            part(RED if i!=1 else CLAY,[(3+r*.36,104),(45+r*.32,112),
               (73+r,350-r*.2),(20+r,377-r*.23)],INK,7)
            p.lines(AMBER,7,reflect([(22+.37*r,154),(46+r,339-r*.16)]))
        p.lines(INK,22,reflect([(52,125),(100,200),(161,241)]))
        p.lines(AMBER,11,reflect([(52,125),(100,200),(161,241)]))
        for i in (-1,0,1):
            pts=reflect([(165+i*21,270),(169+i*23,242),(152,216)])
            p.lines(INK,14,pts)
            p.lines(AMBER,7,pts)
            p.poly(INK,[pts[0],(pts[0][0]-s*12,284),(pts[0][0]-s*6,264)])
    p.oval(INK,0,28,111,169)
    p.oval(PLUM,0,25,101,158)
    for j in range(6):
        for i in range(4-(j%2)):
            x=(i-1.5+.5*(j%2))*(39 if j<5 else 31)
            y=13+26*j
            p.lines(CLAY,14,[(x-12,y-9),(x,y),(x+12,y-9)])
            p.lines(PALE,5,[(x-12,y-7),(x,y+1),(x+12,y-7)])
    p.poly(RED,[(-79,-84),(-54,-167),(-76,-220),(-67,-269),(-28,-303),(17,-296),
            (67,-271),(79,-210),(49,-185),(60,-112),(86,-64),(34,11),
            (4,-18),(-35,6)],INK,9)
    p.poly(AMBER,[(35,-271),(103,-273),(145,-251),(142,-196),
                   (111,-232),(59,-224)],INK,7)
    p.lines(PLUM,6,[(65,-240),(112,-244),(139,-225)])
    p.bead(28,-251,[(INK,22),(PALE,14),(INK,8)])
    p.oval(CREAM,33,-254,4)
    p.lines(PALE,11,[(-46,-274),(8,-272),(54,-281)])
    for i in range(-1,2):
        p.lines(AMBER,12,[(i*26,-174),(i*29,-147),(i*35,-132)])
    p.lines(PALE,9,[(-67,-90),(-26,-53),(8,-74),(38,-56),(66,-97)])

def bed(key,n,count,seed,draw):
    art=Inlay(n)
    draw(art)
    rng=np.random.default_rng(seed)
    # A grid of small hand-cut cubes. The courses follow a shallow bend
    # in the centre, running concentrically in the rim. Boundaries in the
    # drawing cut the cube so fine lines extend across successive rows.
    y,x=np.mgrid[:n,:n].astype('f')/n-.5
    r=np.hypot(x,y)
    theta=np.arctan2(y,x)/tau+.5
    def variation(size):
        grid=rng.standard_normal((size,size),dtype='f')
        return cv2.resize(grid,(n,n),interpolation=cv2.INTER_CUBIC)
    h=x*count+.26*np.sin(y*20)+.16*variation(26)
    v=(y-.056*np.cos(x*5.))*count+.21*variation(21)
    edge=r>.442
    v=np.where(edge,(r-.442)*count+.072*variation(42),v)
    length=np.maximum(1.,np.round((np.floor(v)+.442*count+.5)*tau))
    h=np.where(edge,theta*length,h)
    h+=np.floor(v)%2*.5+.049*variation(72)
    v+=.037*variation(70)
    u=h%1-.5
    w=v%1-.5
    k=(np.floor(h).astype(np.int32)*731+np.floor(v).astype(np.int32))%103093
    def stone(contrast):
        return rng.standard_normal(103093,dtype='f')[k]*contrast
    lip=.5-np.maximum(abs(u),abs(w))
    lip-=.17*np.maximum(0.,abs(u)+abs(w)-.802)
    # A slim mortar seam along a change of colour, including cut pieces.
    cuts=np.any(art.image!=np.roll(art.image,1,0),2)|np.any(art.image!=np.roll(art.image,1,1),2)
    lip[cuts]=np.minimum(lip[cuts],.028)
    joint=np.clip(1.3-lip*12.,0.,1.)
    joint=cv2.GaussianBlur(joint,(3,3),.53)
    grit=rng.standard_normal((n,n),dtype='f')
    wash=.028*variation(10)+.016*variation(24)
    light=np.clip(.982+stone(.073)+wash+.023*grit,.73,1.26)
    color=art.image.astype('f')*light[:,:,None]
    mortar=(.62*joint)[:,:,None]
    color=color*(1.-mortar)+np.array([85,74,62],dtype='f')*mortar
    writeimage(TEXTURES/(key+'_C.png'),color)
    # Height in units of a texel, slight edge roll and individual bedding.
    height=(stone(.116)+u*stone(.18)+w*stone(.18)-joint*.54+grit*.018)
    writeimage(TEXTURES/(key+'_N.png'),norm(cv2.GaussianBlur(height,(3,3),.51),.88))
    rough=np.clip(.438+stone(.076)+.231*joint-wash+.016*grit,.26,.83)
    occlusion=1.-.178*joint
    writeimage(TEXTURES/(key+'_M.png'),255*np.stack((occlusion,rough,np.zeros_like(rough)),2))

BIRDS={'PalacePeacock':(2048,247,713908,peacock,4.466),
       'PalaceEagle':(1024,149,88511,eagle,2.062)}

def materials(refresh=False):
    for key,(size,count,seed,subject,d) in BIRDS.items():
        if refresh or any(not (TEXTURES/(key+suffix)).exists() for suffix in ('_C.png','_M.png','_N.png')):
            bed(key,size,count,seed,subject)
        maps(key,.68,repeat=(d,d))

def disk(p,key,z):
    r=BIRDS[key][-1]*.5
    # Match the surrounding stone course. Leaving a two-texel margin avoids
    # any repeat at the edge of the stone when the visitor stands on it.
    n=96 if r>2 else 48
    def pt(i):
        return cos(i*tau/n),sin(i*tau/n)
    for i in range(n):
        a,b=pt(i),pt(i+1)
        p.face(key,[(0.,0.,z),(r*a[0],r*a[1],z),(r*b[0],r*b[1],z)],
               uv=[(.5,.5)]+[(.5+.498*x,.5+.498*y) for x,y in (a,b)])

if __name__=='__main__':
    materials(True)

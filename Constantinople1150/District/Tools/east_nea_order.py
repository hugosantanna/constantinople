"""Shared dimensions, stone order and actual wall apertures for the Nea."""
from contextlib import contextmanager
from math import cos,sin,pi,tau,radians

from mason import Frame
from palace_mason import pair
import stonework as sw


PIN=(167.,514.)
GRADE=-15.
AZIMUTH=-33.5
# Clear half spans, column centre, clear width of a corner bay.
A=3.82
POST=4.30
SIDE=4.78
INSIDE=8.90
B=(INSIDE-SIDE)*.5
C=SIDE+B
WALL=9.22
NECK=6.78
SPRING=9.27
LEVEL=4.68


def location(x,y,z=0.):
    a=radians(AZIMUTH)
    return (round(PIN[0]+x*cos(a)-y*sin(a),4),
            round(PIN[1]+x*sin(a)+y*cos(a),4),round(GRADE+z,4))


@contextmanager
def site(name):
    with pair('EastNea'+name,GRADE) as (p,q):
        yield p.sub(*PIN,a=AZIMUTH),q.sub(*PIN,a=AZIMUTH)


def _capital(p):
    # A basket cut away behind eight pairs of folded leaves. Each raised
    # rib runs to a separate abacus corner or to the centre of its face.
    p.lathe('PalatineVein',0,0,0,[(5.917,.324),(5.992,.394),(6.071,.401),
            (6.192,.427),(6.353,.451),(6.512,.497),(6.568,.526)],28,c=.657)
    for j in range(8):
        f=p.sub(a=j*45)
        r=.145 if j%2 else .084
        last=None
        for z,width,reach,rib in ((6.014,.039,.38,.047),(6.112,.131,.397,.081),
              (6.193,.084,.412,.084),(6.257,.174,.419,.093),(6.338,.106,.434,.087),
              (6.394,.168,.449,.095),(6.487,.109,.465,r),(6.549,.018,.478,.061)):
            row=[(reach+rib*h,width*t,z) for t,h in
                 ((-1.,0.),(-.62,.71),(-.21,.52),(0.,1.),(.21,.52),(.62,.71),(1.,0.))]
            if last:
                for k in range(6):
                    f.face('PalatineVein',[last[k],last[k+1],row[k+1],row[k]],
                           .925 if k in (2,3) else .836)
            last=row
        for s in (-1,1):
            f.rod('PalaceSilver',(.443,0,6.146),(.477,s*.103,6.267),.01,n=5,c=.792,end=.38)
        if j%2==0:
            f.rod('Gilt',(.495,0,6.525),(.572,0,6.525),.055,n=10,c=.715)
    p.box('PalatineBlock',0,0,6.523,1.082,1.082,.152,.02,c=.912,chip=.95)
    p.box('PalatineVein',0,0,6.662,1.17,1.17,.129,.019,c=.937,chip=.67)


def _column():
    p=Frame(sw.Piece('FH_EastNeaShaft'))
    p.box('PalatineVein',0,0,-.022,1.255,1.255,.241,.029,c=.928,chip=1.26)
    p.lathe('Proconnesian',0,0,0,[(.204,.568),(.252,.613),(.318,.593),
            (.358,.486),(.403,.467),(.446,.501),(.519,.49),(.569,.426)],32,c=.853)
    p.lathe('Verde',0,0,0,[(.528,.432),(.621,.407),(.703,.398),
            (1.877,.394),(3.626,.379),(5.833,.339),(5.974,.352)],32,c=.935,phase=.314)
    for z,r in ((.553,.431),(5.887,.361),(5.961,.392)):
        p.drum('PalaceSilver',0,0,z,r,.057,22,c=.861)
    _capital(p)
    p.mesh.save(False)


def shaft(p,q,x,y,h,z=0.,angle=0.):
    if 'FH_EastNeaShaft' not in sw.mesh_records:_column()
    f=q.sub(x,y,z,angle,k=h/NECK)
    p.instance('FH_EastNeaShaft',x,y,z,angle,k=h/NECK)
    f.box('Collision',0,0,-.02,1.243,1.243,.369)
    f.drum('Collision',0,0,.32,.435,5.71,12,top=.362)
    f.box('Collision',0,0,6.004,1.065,1.065,.784)


def band(f,x,y,z,width,repeat=None):
    # Precisely one 36 cm course vertically. U wraps at the returns.
    n=repeat or max(1,round(width/1.44))
    a,b=x-width*.5,x+width*.5
    f.face('PalatineVine',[(a,y,z),(b,y,z),(b,y,z+.36),(a,y,z+.36)],.954,
           [(0,1),(n,1),(n,0),(0,0)])


def opening(p,q,x,y,z,r,h,d,high,wall='PalatineBond',window=False):
    """An opening along local X with its spring h metres above the sill."""
    p.spandrel(wall,x,y,z+h,r,d,high,n=16,c=.905)
    q.spandrel('Collision',x,y,z+h,r,d,high,n=9)
    if window:
        q.box('Collision',x,y,z,2*r,.044,h+r*.62)
        # A narrow bronze screen lets real exterior light enter. A few
        # individual pale panes survive beside the open centre.
        f=p.sub(x,y,z)
        f.box('PalatineVein',0,0,-.073,2*r+.218,d+.223,.091,.011,c=.918)
        f.arch('Bronze',0,0,h,r-.025,.059,.037,n=12,c=.771)
        for a in (-.655,0.,.655):
            f.box('Bronze',r*a,0,0,.023,.045,h+r*(1.-a*a)**.5,c=.82)
        for k in range(1,4):
            f.box('Bronze',0,.018,h*k/3.,2*r,.026,.021,c=.865)
        f.box('HighGlass',-.831*r,-.004,0,.331*r,.018,h*.995,c=.828)
        for side,m in ((-1,'OldBrick'),(1,'PalatineVein')):
            t=(d*.5+.012)*side
            f.arch(m,0,t,h,r,.109,.076,n=15,c=.836)
            for a in (-1,1):
                f.box(m,a*(r+.037),t,0,.079,.109,h,c=.935)


def blocks(p,q,a,b,z,top,d,m='PalatineBond',y=0.,tint=.902):
    if b-a<.002:return
    x=(a+b)*.5
    p.box(m,x,y,z,b-a,d,top-z,c=tint)
    q.box('Collision',x,y,z,b-a,d,top-z)


def door(p,q,x,w,h,top,d,metal=True):
    r=w*.5
    rise=min(r,1.37)
    f=p.sub(x)
    p.spandrel('PalatineBond',x,0,h,r,d,top,n=20,rise=rise)
    q.spandrel('Collision',x,0,h,r,d,top,n=12,rise=rise)
    for s in (-1,1):
        y=s*(.5*d+.033)
        f.voussoirs('PalatineVein',0,y,h,r,.182,.236,17,'RedMarble',5,c=.903,rise=rise)
        f.arch('Giallo',0,y,h,r+.244,.149,.055,n=23,rise=rise+.244)
        for side in (-1,1):
            u=side*(r+.118)
            f.box('PalatineVein',u,y,0,.242,.173,h,.019,c=.911)
            f.box('Porphyry',u,y,.358,.093,.207,h-.621,.011,c=.951)
            f.box('Giallo',u,y,h-.158,.393,.258,.163,.015,c=.922)
            f.box('PalatineVein',u,y,-.023,.314,.215,.411,.016,c=.885)
    if not metal:return
    # Heavy leaves folded flat on their own reveals. Low hinges and
    # bronze bosses are real geometry at hand height.
    for side in (-1,1):
        leaf=f.sub(side*(r-.051),d*.5-.057)
        leaf.box('BronzeDoor',0,0,.018,.106,d-.127,h-.048,.013,c=.85)
        for z in (.219,1.263,h-.436):
            leaf.box('UmberBronze',0,0,z,.127,d-.096,.146,.009,c=.935)
            for a in (-1,1):
                leaf.rod('Gilt',(-side*.043,a*.142,z+.073),(-side*.088,a*.142,z+.073),
                         .024,n=7,c=.727,end=.451)

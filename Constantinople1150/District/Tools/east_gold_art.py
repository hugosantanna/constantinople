"""Carved masonry, revetment and inlay specific to the lower ceremonial court.

P and Q are a palace_mason.pair of district Frames. The observer faces local
+Y on vertical surfaces. Z zero is the walk, not the ground below the vaults.
"""
from math import cos, sin, pi, tan, radians, sqrt, hypot, ceil
import stonework as sw
from mason import triangulate, signedsweep
from palace_mason import shaft

TAU=2*pi
SIDES=(-1,1)
BOND='PalatineBond'
BLOCK='PalatineBlock'
VEIN='PalatineVein'
VINE='PalatineVine'
GOLD='Gilt'
FIRE='GoldVault'
DARK='Black'
RED='Porphyry'
GREEN='Verde'
WHITE='Proconnesian'
SILVER='PalaceSilver'
OAK='PalaceOak'
HIT='Collision'


def fascia(f,mat,x,y,z,w,h,u=None,c=.97):
    """Aligned course, including the whole relief from coping to soffit."""
    n=u if u else max(1,round(w/sw.matfactors(mat)[0]))
    a=x-w*.5
    b=x+w*.5
    f.face(mat,[(a,y,z),(b,y,z),(b,y,z+h),(a,y,z+h)],c,
           uv=[(0,1),(n,1),(n,0),(0,0)])


def tile(f,m,x,y,z,w,d,c=.99):
    a,b=x-w*.5,x+w*.5
    i,j=y-d*.5,y+d*.5
    f.face(m,[(a,i,z),(b,i,z),(b,j,z),(a,j,z)],c,
           uv=[(0,0),(1,0),(1,1),(0,1)])


def strip(f,mat,y1,y2,z1,z2,n=8,c=.96):
    """One trapezium of a regular polygonal roof, viewed from above."""
    s=tan(pi/n)
    f.face(mat,[(-s*y1,y1,z1),(s*y1,y1,z1),(s*y2,y2,z2),(-s*y2,y2,z2)],c)


def crown(p,mat,n,a,b,r,h,c=.93):
    """Closed annular frustum with visible soffit and no interior cap."""
    t=tan(pi/n)
    for k in range(n):
        f=p.sub(a=k*360/n-90)
        patch=[(-a*t,a,r),(a*t,a,r),(b*t,b,r),(-b*t,b,r)]
        f.face(mat,patch[::-1],c)
        f.face(mat,[(x,y,z+h) for x,y,z in patch],c)
        for i,j in ((0,1),(2,3)):
            l,m=patch[i],patch[j]
            f.face(mat,[l,m,(m[0],m[1],r+h),(l[0],l[1],r+h)],c)


def arcwall(f,b,y,w,d,base,spring,r,top,stone=BOND,rise=None,proxy=True):
    """Pier pair plus arch with a real hole, used even for clerestories."""
    for s in SIDES:
        f.box(stone,s*(w*.25+r*.5),y,base,w*.5-r,d,top-base,c=.93)
    f.spandrel(stone,0,y,spring,r,d,top,16,c=.96,rise=rise)
    if not proxy:return
    for s in SIDES:
        b.box(HIT,s*(w*.25+r*.5),y,base,w*.5-r,d,top-base)
    b.spandrel(HIT,0,y,spring,r,d,top,10,rise=rise)


def leadlight(f,x,y,z,r,h,stone=VEIN,depth=.62):
    """Spaced leaded alabaster strips leave a real aperture for daylight."""
    f=f.sub(x,y,z)
    for s in SIDES:
        face=f.sub(a=90+s*90)
        face.arch(stone,0,-depth*.5,h,r,.14,.129,.91,12)
        for hand in SIDES:
            face.box(stone,hand*(r+.064),-depth*.5,0,.127,.146,h)
        face.box(stone,0,-depth*.5,-.086,2*r+.39,.29,.112,.012,c=.9)
    for i in (-1,0,1):
        x=i*r*.506
        f.box('Bronze',x,0,0,.04,.071,h+sqrt(r*r-x*x))
        if i!=0:
            f.box('Ivory',x,0,0,.109,.054,h+sqrt(r*r-x*x)-.01,c=.97)
    for k in range(1,4):
        f.box('Bronze',0,0,h*k/3,2*r,.084,.037)
    for s in SIDES:
        a=(0,0,h)
        b=(s*r*.707,0,h+r*.707)
        f.rod('Bronze',a,b,.021,n=5)


def veining(f,w,h,stone=GREEN,z=.1,steps=3,trim=VINE):
    """Book-matched slab pairs, dividing fillets and a true-depth plinth.

    The front face of the supporting wall is at local Y = 0.
    """
    u,v=sw.matfactors(stone)
    f.box(WHITE,0,-.066,z,w,.148,.247,.015,c=.94)
    f.box(RED,0,-.052,z+.24,w-.003,.132,.102,c=.92)
    f.box('Giallo',0,-.069,z+.335,w,.171,.042)
    lo=z+.362
    hi=h-.445
    dx=w/(2*steps)
    for k in range(steps):
        x0=-w*.5+dx*(2*k+1)
        a,b=f.rng.random(),f.rng.random()
        for s in SIDES:
            left=x0+min(0,s*dx)
            right=left+dx
            c0,c1=(a,a+dx/u) if s==1 else (a+dx/u,a)
            f.face(stone,[(left,-.048,lo),(right,-.048,lo),(right,-.048,hi),(left,-.048,hi)],
                   .93,[(c0,b+(hi-lo)/v),(c1,b+(hi-lo)/v),(c1,b),(c0,b)])
        f.box('Giallo',x0,-.05,lo,.024,.024,hi-lo)
        for s in SIDES:
            f.box(WHITE,x0+s*(dx-.029),-.032,lo,.055,.081,hi-lo)
    f.box(VEIN,0,-.055,hi,w,.138,.065,.009,c=.97)
    f.box('Giallo',0,-.051,hi+.065,w,.111,.322)
    fascia(f,trim,0,-.11,hi+.064,w,.324)
    f.box(WHITE,0,-.054,h-.059,w,.148,.061,.008)


def octafoil(f,r,z,stones=(GREEN,RED,'Giallo'),n=8):
    """Concentric coloured marble ribbons and a ring of lancet tips."""
    for j in range(n):
        a=f.sub(a=j*360/n-90)
        u=tan(pi/n)
        for m,lo,hi in ((DARK,.14,.947),(VEIN,.945,.983),(RED,.982,1)):
            strip(a,m,r*lo,r*hi,z,z,n)
        outer=.937*r
        k=stones[j%len(stones)]
        pts=[(0,.193*r,z+.002),(.66*u*r,.57*r,z+.002),
             (0,outer,z+.002),(-.66*u*r,.57*r,z+.002)]
        a.face(k,pts)
        a.face(WHITE,[(-.59*u*r,.57*r,z+.003),(0,.266*r,z+.003),
                       (0,.835*r,z+.003)],.91)
        a.face('Giallo',[(0,.266*r,z+.003),(.59*u*r,.57*r,z+.003),
                          (0,.835*r,z+.003)])
        a.face(stones[(j+1)%len(stones)],[(0,.37*r,z+.004),
               (.32*u*r,.56*r,z+.004),(0,.739*r,z+.004),(-.32*u*r,.56*r,z+.004)])
    f.drum(WHITE,0,0,z-.02,r*.169,.026,n=16)
    f.drum(RED,0,0,z-.015,r*.114,.023,n=16)


def paving(p,R,n=8):
    """Radiant opus sectile, one weave in each field around the centre."""
    t=tan(pi/n)
    for j in range(n):
        f=p.sub(a=360*j/n-90)
        for mat,x,y in ((WHITE,.22,.393),(DARK,.393,.41),
                        (GREEN,.41,.43),('Giallo',.43,.44),
                        (VEIN,.44,.829),(DARK,.829,.845),
                        (RED,.845,.948),(WHITE,.948,.972),(GREEN,.972,1)):
            strip(f,mat,R*x,R*y,.027,.027,n)
        x,y=.579*R*t,.44*R
        for s in SIDES:
            # Broad borders flank the carpet of roundels.
            f.face(RED if j%2 else GREEN,[(s*(t*y if s<0 else x*.69),y,.029),
                   (s*(x*.69 if s<0 else t*y),y,.029),
                   (s*(x*1.109 if s<0 else t*R*.829),R*.829,.029),
                   (s*(t*R*.829 if s<0 else x*1.109),R*.829,.029)],.84)
        for k in range(-3,4):
            x=k*t*R*.245
            for mat,u,v in ((VEIN,.106,.04),(DARK,.078,.029),('Giallo',.052,.022)):
                z=.03+.04*(.11-u)
                f.face(mat,[(x,.894*R-v*R,z),(x+t*R*u,.894*R,z),
                            (x,.894*R+v*R,z),(x-t*R*u,.894*R,z)])
        rad=min(.168,.505*t)*R
        a=f.sub(0,.629*R)
        octafoil(a,rad,.033,(RED,GREEN,RED,GREEN),8)
    octafoil(p,R*.352,.036,(RED,GREEN,'Giallo',GREEN),16)


def pendant(p,x,y,z,r=.24,length=.66,lamp=98):
    """Bronze pierced dish with a single glass oil lamp at its centre."""
    f=p.sub(x,y,z)
    f.lathe('Bronze',0,0,-.32*r,[(0,.27*r),(.073*r,.47*r),(.28*r,.976*r),
            (.383*r,r),(.454*r,.74*r),(.36*r,.29*r)],12,c=.86)
    for k in range(3):
        s=f.sub(a=k*120)
        s.rod('Bronze',(0,r*.84,0),(0,0,length),.008,n=5)
    f.drum('GreenCopper',0,0,.05*r,.53*r,.53*r,10,top=.41*r)
    f.round('CourtWick',0,0,.543*r,.139*r,.434*r,7)
    if lamp:sw.lamp(f.pt(0,0,r*1.045),'Oil',lamp,616,2260)


def chandelier(p,z,h,r,n,span=0.):
    """Hoop on three suspension rods. Do not create n point lights."""
    a=p.sub(z=z)
    for j in range(n):
        f=a.sub(a=j*360/n-90)
        t=tan(pi/n)*r
        f.box('Bronze',0,r,-.064,2*t+.036,.088,.151,.012,c=.94)
        for l in (-.06,.06):
            f.box(GOLD,0,r,l-.009,2*t+.05,.106,.022)
        f.drum('Bronze',0,r,.072,.038,.286,n=7)
        f.beam(GOLD,(0,r,.32),(0,r+.19,.13),.034)
        f.rod('Bronze',(0,r,-.041),(0,r,-.297),.011,n=5)
        f.round(GOLD,0,r,-.375,.046,.111,7)
        pendant(f,0,r+.129,-.49,.178,.762,0)
    for j in range(3):
        f=a.sub(a=120*j)
        f.rod('Bronze',(0,r,.09),(0,0,r+1.56),.019,n=7)
        for i in range(4):
            u=(i+.5)/4
            f.round(GOLD,0,r*(1-u),u*(r+1.45),.048,.157,7)
        sw.lamp(f.pt(0,r+.22,-.306),'Oil',235 if r>1 else 106,867 if r>1 else 548,2310)
    a.lathe('Bronze',0,0,r+1.35,[(0,.084),(.151,.252),(.334,.119),(.42,.052)],12)
    if not span:
        a.rod('Bronze',(0,0,r+1.70),(0,0,h-z),.025,n=9)
        return
    for j in range(3):
        a.sub(a=j*120+30).rod('Bronze',(0,0,r+1.70),(0,span,h-z),.012,n=6)


def lantern(p,q,level,r,depth,n,h,light,arch,chapel=False):
    """Drum with through-cut arched windows, not black painted slots."""
    a=r+depth
    b=r*tan(pi/n)
    sill=.305 if chapel else .433
    spring=level+sill+light
    cap=level+h
    for j in range(n):
        f=p.sub(a=j*360/n-90)
        v=q.sub(a=j*360/n-90)
        f.box(BOND,0,r+depth*.5,level,2*b,depth,sill)
        arcwall(f,v,r+depth*.5,2*b,depth,level+sill,spring,arch,cap,proxy=False)
        v.box(HIT,0,r+depth*.5,level,2*b,depth,h)
        for s in SIDES:
            tri=[(s*b,r),(s*b,a),(s*a*tan(pi/n),a)]
            f.floorpoly(BOND,tri,cap,h,c=.9)
            v.floorpoly(HIT,tri,cap,h)
        leadlight(f,0,r+depth*.5,level+sill,arch,light,WHITE,depth)
        f.arch(FIRE,0,r-.044,spring,arch+.133,.109,.067,c=.99,n=11)
        e=f.sub(0,a,a=180)
        for side in SIDES:
            x=side*(b-.137)
            e.box(BLOCK,x,0,level,.239,.226,h-.08)
            e.box(VEIN,x,0,level+.072,.316,.341,.176,.011)
            e.box(VEIN,x,0,spring-.114,.307,.338,.156,.014)
        e.voussoirs('PaleBrick',0,-.03,spring,arch+.136,.1,.13,11,BLOCK,c=.95)
        fascia(f,'DaphneLaurel' if not chapel else VINE,0,r-.034,level+.034,
               2*b,sill-.046)
    crown(p,VEIN,n,r-.087,a+.179,cap-.077,.18)
    crown(p,'PaleBrick',n,r-.11,a+.106,cap-.243,.124)
    crown(p,GOLD,n,r-.171,r+.1,cap-.184,.048)
    return cap


def cupola(p,q,z,r,h,n,thick,chapel=False):
    """Two separate curved skins, raised lead seams and mosaic soffit."""
    scale=r/9.67
    sides=4*n
    outer=r+thick
    crown_h=h+.51
    def skin(t,outer_skin):
        b=radians(t)
        return (sin(b)*(crown_h if outer_skin else h),
                cos(b)*(outer if outer_skin else r))
    profile=[skin(t,True) for t in range(0,91,5)]
    p.lathe('Lead',0,0,z,profile,sides,caps=False,c=.846 if chapel else .72)
    q.lathe(HIT,0,0,z,profile,2*n,caps=False)
    rows=[(0,5,GOLD),(5,12,'BlueSmalt'),(12,60,FIRE),(60,64,'GreenSmalt'),
          (64,67,GOLD),(67,72,'BlueSmalt'),(72,87,FIRE),(87,90,GOLD)]
    for a,b,m in rows:
        steps=ceil((b-a)/4)
        curve=[skin(b-(b-a)*j/steps,False) for j in range(steps+1)]
        p.lathe(m,0,0,z,curve,sides,caps=False,c=.97)
    p.lathe('Lead',0,0,z,[(-.147,outer+.1),(.067,outer+.067),
                        (.084,outer-.014)],sides,caps=False)
    for k in range(n):
        f=p.sub(0,0,z,360*k/n-90)
        for outside in (False,True):
            stop=85 if outside else 61
            width=(.063 if outside else .071)*sqrt(scale)
            track=[skin(j,outside) for j in range(0,stop+1,5)]
            for (low,dx),(high,dy) in zip(track,track[1:]):
                f.beam('Lead' if outside else GOLD,(0,dx,low),(0,dy,high),
                       width*1.6,width*1.28,c=1. if outside else .98)
        # Each reserve carries its own chevroned lily, laid on the curvature.
        ang=pi/n
        def point(t,a,inset):
            v,w=skin(t,False)
            return ((w-inset)*sin(-a*ang),(w-inset)*cos(a*ang),v-inset)
        for a,b,lo,hi in ((16,29,.008,.254),(29,42,.254,.013),
                          (43,50,.012,.145),(50,56,.145,.009)):
            for s in SIDES:
                pts=[point(a,1,.060*scale+.009),point(b,1,.060*scale+.009),
                     point(b,1+s*hi,.060*scale+.009),point(a,1+s*lo,.060*scale+.009)]
                f.face('GreenSmalt' if k%2 else 'BlueSmalt',pts if s==1 else pts[::-1])
        for s in SIDES:
            x=1+s*.417
            for t in (9,36,68):
                u=1 if t==68 else x
                pts=[point(t+y,u+v,.071*scale+.027) for y,v in
                     ((-2,0),(0,-.108),(2,0),(0,.108))]
                f.face(GOLD if t!=36 else 'GreenSmalt',pts)
            if s==1:continue
    # A gilded weather cap, deliberately no cross over the imperial hall.
    f=p.sub(z=z+crown_h)
    f.lathe('Lead',0,0,-.18,[(0,.84*sqrt(scale)),(.272,.682*sqrt(scale)),
            (.38,.266*sqrt(scale)),(.62,.158*sqrt(scale))],18)
    f.round(GOLD,0,0,.37,.182*sqrt(scale),.305*sqrt(scale),12)
    if chapel:
        f.box(GOLD,0,0,.516,.099,.113,.962,.015)
        f.box(GOLD,0,0,1.043,.101,.798,.113,.012)


def handrail(p,q,x,y,z,w,h=.99):
    """Pierced rhomb panels with turned stone uprights. Axis local X."""
    if w<.42:return
    n=max(1,round(w/2.34))
    a=p.sub(x,y,z)
    b=q.sub(x,y,z)
    b.box(HIT,0,0,-.11,w,.263,h+.052)
    a.box(BLOCK,0,0,-.141,w,.271,.383,.012)
    a.box(VEIN,0,0,h-.101,w,.316,.127,.016,c=.95)
    k=w/n
    for i in range(n+1):
        x=i*k-w*.5
        a.box(VEIN,x,0,.196,.197,.224,h-.177,.012,c=.84)
        a.box(WHITE,x,0,h-.167,.33,.322,.195,.014,c=.96)
        if i==n:continue
        z1,z2=.216,h-.052
        for j in range(3):
            x1=x+.053+j*(k-.106)/3
            x2=x1+(k-.106)/3
            a.beam(BLOCK,(x1,0,z1),(x2,0,z2),.078,.086,c=.84)
            a.beam(BLOCK,(x1,0,z2),(x2,0,z1),.083,.076,c=.9)
            a.box('Giallo',(x1+x2)*.5,0,(z1+z2)*.5-.064,.132,.129,.132)

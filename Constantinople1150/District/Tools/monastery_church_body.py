"""Columns, curved supports and arched passages around an open central bay."""
from math import cos, pi, sin
from mason import Frame
from monastery_church_stone import BRECCIA, CELADON, STONES, STRATA, WINE
from monastery_craft import BRICK, STONE, WALL, barrel, column, hoop, solid, star
from monastery_site import NAOS, at, finish, pair
from monastery_church_vaults import GOLD, GILT, LEAD, drum, drum_piece, square_terrace

INNER=10.87
EDGE=11.78
END=5.57
ARM=3.35
BAY=(INNER+END)/2
SPRING=8.23
LOW=4.82
ARM_BASE=6.42
SHOULDER=LOW+2.65+.102
HIGH=SPRING+5.+.125
ARM_HEIGHT=ARM_BASE+ARM+1.05
WIDTH=EDGE-INNER
HALF=(INNER+EDGE)/2
WALL_AXES=(0,90,180,-90)
CORNERS=tuple((i*BAY,j*BAY)for i in (-1,1)for j in (-1,1))


def dado(f,width,h=2.65,m=STRATA,scale=.91,metal=True):
    """Apply book-matched veneer to a plane whose exposed normal is +Y."""
    if width<.22:
        return
    f.box(STONE,0,.039,0,width,.084,h,c=scale)
    r=width*.5
    # Thin polished reveals around individual sheets and over the footing.
    n=max(1,round(width/1.28))
    w=(width-.158)/n
    # Work a new cut for each pair of leaves. Adjacent panels reflect
    # one cut across their joint, while the next pair gets another vein.
    pitch=STONES[m][1] if m in STONES else 2.9
    for i in range(n):
        if i%2==0:
            u0=f.rng.uniform(0.,1.)
            v0=f.rng.uniform(0.,1.)
        x1=-r+.081+i*w
        x2=x1+w-.024
        h0,h1=.34,h-.31
        u1=u0+(x2-x1)/pitch
        v1=v0+(h1-h0)/pitch
        ua,ub=(u1,u0) if i%2 else (u0,u1)
        f.face(m,[(x1,.092,h0),(x1,.092,h1),(x2,.092,h1),(x2,.092,h0)],scale,
               [(ua,v1),(ua,v0),(ub,v0),(ub,v1)])
        if i:
            f.box(BRECCIA,x1-.012,.082,h0,.023,.036,h1-h0,c=.77)
    for base,t,d,finish in ((.01,.21,.127,BRECCIA),(.224,.055,.143,STONE),
                             (.287,.036,.092,WINE),(h-.283,.069,.089,BRECCIA),
                             (h-.211,.06,.115,STRATA),(h-.145,.107,.145,STONE)):
        f.box(finish,0,d*.5,base,width,d,t,c=.89)
    if metal:
        f.box(GILT,0,.083,h-.319,width,.014,.021)


def curved_pier():
    """An L pier with a carved inner quadrant instead of a free shaft."""
    p,b=pair('GreatSupport')
    def shape(cut):
        r=1.64-cut
        interior=[(ARM+r*cos(t*pi/32),ARM+r*sin(t*pi/32))for t in range(17)]
        return [(ARM,END),(END,END),(END,ARM),*interior]
    p.floorpoly(BRICK,shape(0),SPRING,SPRING)
    b.floorpoly('Collision',shape(.224),SPRING,SPRING)
    for z0,z1,m,delta in (
            (0,.18,BRECCIA,.197),(.19,.33,STONE,.217),
            (.33,.45,WINE,.118),(.45,2.68,STONE,.098),
            (2.68,2.75,BRECCIA,.11),(2.75,2.78,GILT,.15),(2.78,2.91,STONE,.193),
            (2.91,3.05,WINE,.141),(3.05,5.31,CELADON,.085),
            (5.31,5.39,GILT,.111),(5.39,5.6,STONE,.177),(5.6,5.71,BRECCIA,.143),
            (5.71,6.15,STONE,.07),(6.15,6.39,STONE,.199)):
        p.floorpoly(m,shape(delta),z1,z1-z0,c=.95)
    # The seam of each marble stave is faced with bronze or dark green stone.
    for i in range(9):
        t=pi*i/16
        r=1.534
        x,y=ARM+r*cos(t),ARM+r*sin(t)
        p.rod(BRECCIA if i%2 else 'Bronze',(x,y,.443),(x,y,2.68),.019,n=6)
        if i%2:
            f=p.sub(ARM+1.506*cos(t),ARM+1.506*sin(t),0,90.+i*11.25)
            hoop(f,BRECCIA,0,0,1.821,.117,.014,n=20,minor=5)
            star(f,0,.014,1.821,.115)
    p.mesh.save(False)
    b.mesh.save(False)


def arcade(p,b,side):
    """The slimmer supports carry low openings beneath the broad barrel."""
    r=.19
    dx=2.07 if side in (-90,90) else 1.001
    spring=3.72
    for x in (-dx,dx):
        column(p,b,x,0,0,spring,r,BRECCIA if side in (-90,90) else CELADON,'Figured')
    for x,span,rise in ((0.,2*dx,1.17),(-(ARM+dx)/2,ARM-dx,.93),((ARM+dx)/2,ARM-dx,.93)):
        p.arch(STONE,x,0,spring,.5*span,.49,.279,n=20,rise=rise)
        for s in (-1,1):
            p.arch(GILT,x,.251*s,spring,.5*span+.047,.023,.026,n=20,rise=rise+.047)
            p.arch(BRECCIA,x,.25*s,spring,.5*span+.135,.028,.077,n=20,rise=rise+.135)
        b.arch('Collision',x,0,spring,.5*span,.49,.279,n=12,rise=rise)
    for s in (-1.,1.):
        x=s*dx
        for y in (-.252,.252):
            f=p.sub(x,y,0,0. if y>0 else 180.)
            star(f,0,.006,spring+.226,.094,n=6)
    # The central and outer spans meet against the shafts beneath them.
    # Metal ties span the opening over the capitals, as in the side chapels.
    p.box('Bronze',0,-.015,spring-.031,2*ARM+.12,.062,.085,.01,c=.86)


def passage():
    """One length of the ambulatory with two-sided marble jambs."""
    p,b=pair('Ambulatory')
    depth=END-ARM
    width=INNER-END
    w=1.75
    rise=1.43
    head=2.89
    for k in (-1,1):
        dx=.5*(width*.5-w)
        x=k*(w+dx)
        solid(p,b,BRICK,x,0,0,2*dx,depth,SHOULDER)
        for s in (-1,1):
            f=p.sub(x,s*depth/2,0,0 if s==1 else 180)
            dado(f,dx*2,m=CELADON)
            f.box(STONE,0,.045,head-.21,dx*2+.06,.197,.219,.014,c=.95)
            f.box(STONE,0,.012,head+1.75,dx*2+.03,.081,.121,c=.9)
    p.spandrel(BRICK,0,0,head,w,depth,SHOULDER,n=24,rise=rise)
    b.spandrel('Collision',0,0,head,w,depth,SHOULDER,n=14,rise=rise)
    for s in (-1,1):
        f=p.sub(0,s*depth/2,0,0 if s>0 else 180)
        f.arch(STONE,0,.018,head,w,.139,.28,n=25,rise=rise)
        f.arch(BRECCIA,0,.096,head,w+.113,.02,.068,n=25,rise=rise+.113)
        f.arch(GILT,0,.097,head,w+.205,.03,.017,n=25,rise=rise+.205)
        for i in range(11):
            x=2.071*cos((i+1)*pi/12)
            z=head+1.78*sin((i+1)*pi/12)
            star(f,x,.015,z,.074,GILT)
    for s in (-1,1):
        f=p.sub(s*w,0,0,90*s)
        dado(f,depth-.05,h=2.97,m=CELADON)
    p.mesh.save(False)
    b.mesh.save(False)


def backing(p,b):
    """Outer arches of all four cross arms. Arch to pendentive joint at y=5."""
    thick=END-5.
    b.spandrel('Collision',0,5+thick/2,ARM_BASE,ARM,thick,HIGH,n=20)
    p.spandrel(BRICK,0,5+thick/2,ARM_BASE,ARM,thick,HIGH,n=30,c=.9)
    for s in (-1,1):
        x=s*(END+ARM)*.5
        # The broad arm springs below the spherical transition.
        solid(p,b,BRICK,x,5+thick/2,SPRING-.005,END-ARM,thick,HIGH-SPRING+.005)
    f=p.sub(0,5,0,180)
    f.arch(STONE,0,.027,ARM_BASE,ARM,.187,.261,n=32)
    f.arch(GILT,0,.126,ARM_BASE,ARM+.033,.017,.032,n=32)
    f.arch(BRECCIA,0,.105,ARM_BASE,ARM+.104,.057,.103,n=32)
    f.arch(STONE,0,.019,SPRING,4.664,.067,.322,n=36)
    f.arch(GILT,0,.062,SPRING,4.674,.026,.034,n=36)
    f.arch(WINE,0,.062,SPRING,4.775,.022,.128,n=36)
    # Glazed, deep-blue roundels with golden stars between the two arches.
    for i in range(-3,4):
        x=1.201*i
        z=11.25-.20*x*x
        d=.68 if not i else .421
        f.rod('BlueSmalt',(x,-.07,z),(x,.047,z),d,.9,n=24)
        hoop(f,GILT,x,.063,z,d,.035,n=25,minor=6)
        star(f,x,.066,z,d*.78,n=8)
    # Stepped course visible above the barrel on the exterior.
    for z,m,proj,h in ((10.89,STONE,.058,.13),(11.18,WALL,.026,.65),
                        (12.23,STONE,.043,.12),(HIGH-.38,WALL,.078,.23)):
        p.box(m,0,END,z,END*2+2*proj,2*proj,h,c=.86)
    for j in range(29):
        p.sub((j-14)*.378,END+.042,HIGH-.52,45).box(BRICK,0,0,0,.235,.235,.167,c=.84)
    for i in range(-4,5):
        x=1.13*i
        g=p.sub(x,END,0)
        g.arch(BRICK,0,.084,11.29,.391,.127,.113,n=11)
        for s in (-1,1):
            g.drum(STONE,s*.446,.112,10.99,.055,.34,n=9,c=.87)
        g.box(STONE,0,.085,11.16,.068,.059,.343,c=.82)
        g.box(STONE,0,.088,11.31,.273,.063,.057,c=.86)


def arm_cover(p,b):
    """Lead-clad barrel spanning the gap between adjacent corner chapels."""
    length=EDGE-END
    f=p.sub(0,(END+EDGE)/2,0)
    g=b.sub(0,(END+EDGE)/2,0)
    barrel(f,2*ARM,length,ARM_BASE,ARM,GOLD,thickness=1.05,n=40,exterior=LEAD)
    # The brick weather face starts just outside the lead vault.
    g.arch('Collision',0,0,ARM_BASE,ARM,length,1.05,n=22)
    r=ARM+1.05
    for i in range(1,14):
        t=pi*i/14
        x=(r+.021)*cos(t)
        z=ARM_BASE+(r+.021)*sin(t)
        if z>SHOULDER-.04:
            f.rod('LeadStone',(x,-length/2,z),(x,length/2,z),.024,n=6,c=.86)
    for j in range(1,6):
        y=length*(j/6-.5)
        f.arch('LeadStone',0,y,ARM_BASE,r,.036,.018,n=29,c=.87)
    for j in (-1,1):
        dx=.5*(END+ARM)
        f.slab(LEAD,j*dx,0,SHOULDER+.033,END-ARM+.035,length+.158,.16,c=.94)
        g.slab('Collision',j*dx,0,SHOULDER,END-ARM,length,.16)


def roofs():
    for major in (True,False):
        drum_piece(major)
    p,b=pair('ChurchCrown')
    p,b=p.sub(z=NAOS),b.sub(z=NAOS)
    drum(p,b,SPRING)
    square_terrace(p,b,0,0,END*2+.302,HIGH,5.008)
    finish(p,b)
    p,b=pair('ChapelRoof')
    p,b=p.sub(z=NAOS),b.sub(z=NAOS)
    drum(p,b,LOW,False,CORNERS)
    # Offset the outside flashing onto the exterior walls.
    square_terrace(p,b,0,0,INNER-END+.18,SHOULDER,2.34)
    p.mesh.save(False)
    b.mesh.save(False)
    ref=Frame(None)
    for x,y in CORNERS:
        for k in ('ChapelRoof','ChapelRoofBody'):
            at(ref,'FH_George'+k,x,y)
    p,b=pair('CrossArm')
    p,b=p.sub(z=NAOS),b.sub(z=NAOS)
    backing(p,b)
    arm_cover(p,b)
    p.mesh.save(False)
    b.mesh.save(False)
    for angle in WALL_AXES:
        for k in ('CrossArm','CrossArmBody'):
            at(ref,'FH_George'+k,yaw=angle)


def structure():
    curved_pier()
    passage()
    p,b=pair('ArmArcades')
    for side in WALL_AXES:
        f=p.sub(0,0,NAOS,side)
        g=b.sub(0,0,NAOS,side)
        for key in ('GreatSupport','GreatSupportBody'):
            at(f,'FH_George'+key)
        for key in ('Ambulatory','AmbulatoryBody'):
            for k in (-1,1):
                at(f,'FH_George'+key,k*BAY,.5*(ARM+END))
        arcade(f.sub(0,5.846),g.sub(0,5.846),side)
    finish(p,b)
    roofs()

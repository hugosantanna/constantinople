"""An interpretation of the Augusteus inside the First Hill Daphne study.

D–01 controls the 18 by 16 m room, six shafts, west axis and east doors.
D–02 controls roof heights. The fittings, paving, wear and closure of the
old passage belong to the game. All ordinates are metres above the floor.
The eastern wall and moving plate are owned by the gallery.
"""
from math import sin, cos, sqrt, pi

import stonework as sw
from mason import Frame
from palace_augusteus_floor import floor
from palace_augusteus_order import order
from palace_augusteus_roof import roof


ORIGIN=(-33.,341.,-.76)
SILL=6.651
SPRING=7.898
RADIUS=.492
TIE=9.20
SIDE_WINDOWS=(-6.25,-3.75,-1.25,1.25,3.75,6.25)
BACK_WINDOWS=(-3.75,-1.25,1.25,3.75)


def _light():
    """A bronze screen passes real light through each semicircular opening."""
    p=Frame(sw.Piece('FH_AugusteusGrille'))
    h=SPRING-SILL
    for side,m,accent in ((1,'Chalk','Giallo'),(-1,'ArchBrick','Limestone')):
        y=.269*side
        p.voussoirs(m,0,y,h,RADIUS,.156,.181,15,accent,4,c=.91,gap=.007)
        p.arch('MarbleCut',0,y,h,RADIUS+.176,.145,.037,n=22,c=.84)
        for i in (-1,1):
            p.box(m,i*(RADIUS+.068),y,-.013,.156,.144,h+.013,.009,c=.93)
            p.box('MarbleCut',i*(RADIUS+.098),y,h-.063,.237,.206,.077,.007,c=.913)
        p.box('MarbleCut',0,.321*side,-.089,1.522,.229,.111,.017,c=.886)
    p.arch('Bronze',0,0,h,RADIUS-.037,.065,.047,n=20,c=.68)
    for x in (-.474,-.238,0.,.238,.474):
        tall=h+sqrt(RADIUS**2-x*x)-.016
        p.box('Bronze',x,0,-.003,.023 if abs(x)<.46 else .047,.042,tall,c=.66)
    for z in (.322,.646,.968,h,h+.224):
        r=sqrt(RADIUS**2-max(z-h,0.)**2)
        p.box('Bronze',0,.012,z-.006,r*2,.033,.021,c=.58)
    p.mesh.save(False)
    return p.mesh.name


def _windows(p,q,grille,lo,hi,marks):
    """Continuous outer return and deep reveals on the inside."""
    a=lo
    for x in (*marks,hi+RADIUS):
        b=x-RADIUS
        p.box('Limestone',(a+b)*.5,0,SILL,b-a,.534,TIE-SILL,c=.935,offset=True)
        q.box('Collision',(a+b)*.5,0,SILL,b-a,.534,TIE-SILL)
        if x<=hi:
            p.spandrel('Limestone',x,0,SPRING,RADIUS,.534,TIE,n=20,c=.94)
            q.spandrel('Collision',x,0,SPRING,RADIUS,.534,TIE,n=10)
            p.instance(grille,x,0,SILL)
        a=x+RADIUS


def _lining(p, x, width, missing=False):
    """Paired cuts from one slab, with occasional surviving painted fields."""
    p.box('Giallo',x,.301,1.366,width,.1,3.941,.012,c=.805,offset=True)
    h=3.754
    high=5.023
    if missing:
        u=p.rng.choice((0.,.178,.361))
        p.face('DaphnePlaster',[(x-width*.5+.087,.352,high),(x+width*.5-.087,.352,high),
               (x+width*.5-.087,.352,1.5),(x-width*.5+.087,.352,1.5)],.837,
               [(u,0),(u+.63,0),(u+.63,1),(u,1)])
        # A sheared lower corner still held by its bedding. The loss reveals
        # the painted wall below, continuing into the robbed dado.
        side=1 if x<0 else -1
        edge=x-side*(width*.5-.11)
        outline=[(0.,0.),(.57,0.),(.51,.127),(.408,.149),(.337,.274),
                 (.254,.263),(.206,.387),(.122,.485),(.109,.578),(0.,.73)]
        p.profile('Pavonazzetto',[(edge+side*a,1.49+z) for a,z in outline],
                  .359,.019,c=.79)
    else:
        stone=p.rng.choice(('Pavonazzetto','Pavonazzetto','Proconnesian'))
        u,v=p.rng.random(),p.rng.random()
        for sign in (-1,1):
            a=x+sign*.004
            b=x+sign*(width*.5-.085)
            u1=u+(width*.5-.085)/2.73
            pts=[(a,.353,high),(b,.353,high),(b,.353,1.502),(a,.353,1.502)]
            uv=[(u,v),(u1,v),(u1,v+h/2.73),(u,v+h/2.73)]
            p.face(stone,pts[::sign],(229,218,199,255),uv[::sign])
    for side in (-1,1):
        p.box('Chalk',x+side*(width*.5-.077),.341,1.462,.073,.062,3.603,.008,c=.94)
    p.box('Chalk',x,.338,5.014,width-.103,.063,.088,.007,c=.81)
    p.box('RedMarble',x,.321,5.104,width-.151,.059,.043,c=.724)
    p.box('Pavonazzetto',x,.29,5.309,width,.079,.51,.006,c=.87,offset=True)


def _dado(p,x,width,robbed):
    if not robbed:
        p.box('Giallo',x,.307,.26,width,.096,.803,.011,c=.91)
        p.box('Verde',x,.332,.30,width-.12,.112,.723,.014,c=.86,offset=True)
        return
    # Broken lower slabs reveal the older brick bond at hand height.
    # Small bronze cramps remain in the holes left by the removed panel.
    f=p.sub(x)
    f.box('OldBrick',0,.288,.255,width,.093,.828,c=.78)
    side=1 if x<0 else -1
    outline=[(.064,.26),(.92,.26),(.829,.312),(.651,.403),(.656,.436),
             (.352,.632),(.348,.754),(.239,.843),(.218,.998),(.064,1.013)]
    f.profile('Verde',[(side*(a-width*.5),z) for a,z in outline],.354,.069,c=.78)
    f.profile('Giallo',[(side*(a-width*.5),z) for a,z in
              ((.084,.859),(.388,.72),(.4,.603),(.852,.352),(1.102,.26),(.083,.26))],
              .338,.026,c=.65)
    for a,z in ((.293,.727),(-.079,.486),(.317,.338)):
        v=side*a*width
        f.box('Black',v,.335,z,.097,.009,.054,.003,c=.69)
        f.box('GreenCopper',v,.352,z+.016,.058,.051,.026,.003,c=.72)
        f.box('UmberBronze',v,.377,z-.013,.058,.017,.037,.004,c=.68)


def _pilaster(p,x):
    p.box('Porphyry',x,.337,0,.432,.204,.265,.018,c=.87,chip=.66)
    p.box('MarbleCut',x,.367,.254,.377,.172,.154,.012,c=.94)
    p.box('Proconnesian',x,.345,.401,.279,.171,5.177,.015,c=.92,offset=True)
    p.box('Pavonazzetto',x,.392,5.514,.357,.14,.159,.016,c=.88)
    p.box('Porphyry',x,.382,5.676,.402,.146,.081,.009,c=.94)
    p.box('Chalk',x,.355,5.744,.449,.229,.099,.01,c=.92)
    for i in (-1,0,1):
        p.rod('Giallo',(x,.464,5.529),(x+.102*i,.461,5.651-.042*abs(i)),
              .021,n=6,c=.82,end=.42)


def _revet(p,back):
    for m,z,d,h,c in [('Black',0,.153,.16,.83),('MarbleCut',.146,.193,.131,.86),
                      ('Porphyry',1.067,.171,.162,.93),('Chalk',1.218,.252,.146,.92),
                      ('Verde',1.354,.184,.059,.8),('Pavonazzetto',1.411,.173,.089,.94)]:
        p.box(m,0,.293,z,15.61 if back else 17.46,d,h,.009,c=c)
    if back:
        seams=(-7.48,-5.,-2.5,-1.47,1.47,2.5,5.,7.48)
    else:
        seams=(-8.698,-7.50,-5.,-2.5,0.,2.5,5.,7.50,8.686)
    for i,(a,b) in enumerate(zip(seams,seams[1:])):
        if back and a<0<b:
            # This bay carries the closed western passage.
            continue
        x=(a+b)*.5
        width=b-a
        scar=(i==1 if back else i==(2 if p.a==0 else 6))
        robbed=scar or (i==5 if back else i==(3 if p.a==0 else 2))
        _dado(p,x,width,robbed)
        _lining(p,x,width,scar)
    for x in seams[1:-1]:
        _pilaster(p,x)

    # Keep the entire 400 mm frieze in its UV bounds, with no partial
    # repeats at changes of direction.
    length=15.502 if back else 17.364
    n=10 if back else 11
    l=length*.5
    p.box('Chalk',0,.318,5.831,length,.177,.086,.007,c=.88)
    p.box('Limestone',0,.31,5.911,length,.118,.411,c=.872)
    p.face('DaphneLaurel',[(-l,.371,6.315),(l,.371,6.315),(l,.371,5.915),(-l,.371,5.915)],
           .84,[(0,0),(n,0),(n,1),(0,1)])
    for m,z,h,d in [('Giallo',6.31,.05,.204),('Proconnesian',6.36,.119,.288),
                    ('Chalk',6.477,.128,.361)]:
        p.box(m,0,.307,z,length+.057,d,h,.012,c=.86)


def _bond(p,lo,hi,back):
    """Coursed pale stone facing with recessed ribbons of brick."""
    span=hi-lo
    centre=(hi+lo)*.5
    p.box('Rubble',centre,-.056,-1.89,span,.472,2.101 if back else 2.115,c=.807)
    p.box('Limestone',centre,-.294,.18,span,.143,.319,.022,c=.904)
    for z in (.637,3.22,5.667):
        p.box('OldBrick',centre,-.246,z,span,.096,.326,c=.95)
        p.box('PaleBrick',centre,-.246,z+.318,span,.109,.079,c=.91)
    p.box('MarbleCut',centre,-.279,6.431,span,.211,.125,.015,c=.928)
    p.box('ArchBrick',centre,-.269,8.718,span,.167,.173,c=.91)
    p.box('MarbleCut',centre,-.292,8.872,span,.241,.141,.013,c=.884)
    xs=(-7.46,-2.52,2.52,7.46) if back else (-7.50,-2.5,2.5,7.5)
    for x in xs:
        p.box('Limestone',x,-.267,.484,.365,.162,5.985,.012,c=.93,offset=True)
        p.box('MarbleCut',x,-.283,6.222,.509,.204,.219,.011,c=.91)
        p.box('PaleBrick',x,-.304,1.262,.401,.155,.312,c=.96)


def _wall(p,q,grille,lo,hi,back=False):
    span=hi-lo
    centre=(lo+hi)*.5
    p.box('Limestone',centre,0,-1.89,span,.534,SILL+1.89,c=.926)
    q.box('Collision',centre,.049,-1.89,span,.77,SILL+1.89)
    _windows(p,q,grille,lo,hi,BACK_WINDOWS if back else SIDE_WINDOWS)
    _bond(p,lo+.017,hi-.017,back)
    # The returns are bedded a few millimetres lower. Avoid coincident
    # surfaces where the long cornices and running trim cross each other.
    _revet(p.sub(z=-.006) if back else p,back)


def _wreath(p):
    """Pair gilded bronze leaves, with one slipped from its socket."""
    p.rod('Verde',(0,.391,0),(0,.496,0),.798,n=48,c=.818)
    p.arch('UmberBronze',0,.506,0,.784,.053,.057,n=48,c=.75,span=360)
    p.arch('Gilt',0,.527,0,.715,.034,.011,n=48,c=.79,span=360)
    p.arch('Gilt',0,.527,0,.503,.039,.014,n=48,c=.65,span=360)
    for s in (-1,1):
        for k in range(11):
            t=pi*(k+.52)/11.
            x,z=.612*s*sin(t),-.612*cos(t)
            if s==1 and k==2:
                p.rod('UmberBronze',(x,.49,z),(x,.533,z),.027,n=8,c=.58)
                continue
            # Leaf veins cast small shadows across the field.
            dx,dz=.178*s*cos(t+.27),.178*sin(t+.27)
            a=(x-.50*dx,.495,z-.50*dz)
            b=(x+.63*dx,.522,z+.63*dz)
            v=(x,.584,z)
            c=(x+.344*dz,.495,z-.344*dx)
            d=(x-.344*dz,.495,z+.344*dx)
            p.face('Gilt',[a,v,c],.91)
            p.face('Bronze',[c,v,b],.875)
            p.face('Gilt',[v,d,b],.714)
            p.face('Bronze',[v,a,d],.83)
            p.rod('Gilt',a,v,.009,n=6,c=.91,end=.62)
            p.rod('Gilt',v,b,.006,n=6,c=.91,end=.34)
    p.rod('Porphyry',(0,.491,0),(0,.512,0),.416,n=32,c=.804)
    p.arch('Bronze',0,.512,0,.405,.039,.029,n=32,c=.87,span=360)
    for i in range(8):
        a=pi*i/4
        p.rod('Giallo',(.077*cos(a),.524,.077*sin(a)),(.329*cos(a),.524,.329*sin(a)),
              .042,n=8,end=.27)
    p.rod('Gilt',(0,.492,0),(0,.563,0),.091,n=16,end=.747)


def _sealed(p,q):
    # Reused material in a former west opening. A rough limestone closure
    # survives behind the wreath, with a second layer of red tile at foot.
    p.box('Rubble',0,.331,.427,2.275,.218,2.79,c=.775)
    p.box('OldBrick',0,.37,.457,2.181,.182,.844,c=.91)
    p.profile('OldBrick',[(1.144*cos(i*pi/26),3.196+1.144*sin(i*pi/26))
              for i in range(27)],.342,.198,c=.893)
    p.voussoirs('Pavonazzetto',0,.382,3.197,1.074,.33,.301,21,'Porphyry',5)
    p.arch('Giallo',0,.428,3.197,1.371,.235,.06,n=31)
    for s in (-1,1):
        p.box('Proconnesian',s*1.212,.378,.42,.291,.302,2.78,.013,c=.92)
        p.box('Giallo',s*1.208,.381,3.105,.38,.36,.096,.01,c=.88)
        p.box('Verde',s*1.216,.382,.388,.405,.375,.469,.023,c=.86)
        p.box('Porphyry',s*1.213,.52,1.,.123,.041,1.98,.009,c=.818)
    _wreath(p.sub(z=2.504))
    q.box('Collision',0,.491,.371,2.836,.167,3.17)


def _frame(name):
    return Frame(sw.Piece('FH_Augusteus'+name),*ORIGIN)


def build(world):
    q=Frame(sw.Piece('FH_AugusteusBody','Proxy'),*ORIGIN)
    p=_frame('Carpet')
    floor(p,q)
    p.mesh.save()
    p=_frame('Walls')
    grille=_light()
    _wall(p.sub(y=-8.),q.sub(y=-8.),grille,-9.,8.95)
    _wall(p.sub(y=8.,a=180),q.sub(y=8.,a=180),grille,-8.95,9.)
    west=p.sub(x=-9.,a=-90)
    back=q.sub(x=-9.,a=-90)
    _wall(west,back,grille,-8.241,8.241,True)
    _sealed(west,back)
    p.mesh.save()
    p=_frame('Order')
    order(p,q)
    p.mesh.save()
    p=_frame('Roof')
    roof(p,q)
    p.mesh.save()
    q.mesh.save()
    return dict(centre=ORIGIN,room=[18.,16.],ridge=12.2,tie=TIE,
                columns=[(x,y) for x in (-38.,-33.,-28.) for y in (336.,346.)],
                clerestory=len(BACK_WINDOWS)+2*len(SIDE_WINDOWS),
                treadle=(-37.45,341.,ORIGIN[2]),dais=.447,sockets=4)

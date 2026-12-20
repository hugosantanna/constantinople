"""Houses on the lanes leading to the Mangana grove stair.

Courtyard fronts and fittings are invented domestic architecture. The
hinge is the actual model origin. A shaded, full-depth passage gives
residents room to walk past the door before it closes.
"""
from dataclasses import dataclass
from math import cos, sin, pi
from mason import Frame, Piece
from stonework import finish, place
from grove_site import X, Y, Z

WOOD='WardManganaTimber'
COAT='WardManganaPlaster'
DOOR=1.24


@dataclass(frozen=True)
class Front:
    x: float
    y: float
    yaw: float
    kind: int

    def frame(self):
        return Frame(None,self.x,self.y,0.,self.yaw)

    def local(self, u, v):
        return self.frame().pt(u,v,0.)[:2]

    def outline(self):
        return [self.local(u,v) for u,v in ((-5.16,-8.),(5.16,-8.),(5.16,1.30),(-5.16,1.30))]


# A bend, two short closes and an open foreground in front of the tomb.
HOMES=tuple(Front(*r) for r in (
    (-12.,-87.,-84.,0), (7.8,-81.5,107.,2),
    (-12.9,-73.7,-102.,4), (12.1,-67.5,86.,1),
    (-8.3,-59.7,-83.,3), (14.6,-54.6,72.,5),
    (-6.4,-46.8,-92.,1), (11.2,-41.5,103.,0),
    (-11.4,-33.5,-112.,5), (7.9,-28.,95.,4),
    (-14.6,-18.6,-72.,2), (9.7,-14.3,115.,3),
    (-32.,-37.7,-28.,3),(-31.7,-10.9,-135.,0),
    (29.,-38.3,19.,1),(30.4,-9.6,159.,5)
))


def leaf(k=0):
    # +X spans the opening. Hinges on the left jamb, studded face towards the lane.
    p=Frame(Piece('GroveLeaf'+str(k),df=False,nanite=False))
    w=DOOR
    colour=((177,194,184),(126,163,165),(197,160,138),(160,186,151))[k]
    for i in range(7):
        plank=(w-.014)/7
        p.box(WOOD,.007+(i+.5)*plank,0,.035,plank-.002,.067,2.141,.004,
              tuple(round(t*p.rng.uniform(.95,1.03)) for t in colour),grain=3)
    for z in (.34,1.676):
        p.box(WOOD,w/2,-.053,z-.07,w-.04,.052,.155,.008,.81,grain=1)
        p.box('Iron',.38,.043,z-.037,.78,.026,.074,.006,.67)
        p.rod('Iron',(0.,0.,z-.113),(0.,0.,z+.113),.032,n=8)
        for x in (.082,.301,.54,.719):
            p.round('UmberBronze',x,.054,z,.018,n=6)
    p.beam(WOOD,(.118,-.066,.425),(1.092,-.066,1.601),.096,.048,c=.71)
    p.box('Iron',1.066,.04,1.011,.138,.036,.201,.011,.61)
    p.round('Bronze',1.066,.082,1.147,.031,n=9)
    for i in range(12):
        def arc(a):
            return (1.066+.065*cos(a),.105+.009*sin(a),1.076+.077*sin(a))
        p.rod('Bronze',arc(i*pi/6.),arc((i+1)*pi/6.),.009,c=.8,n=6)
    if k%2:
        for x in (.15,.46,.78,1.088):
            for z in (.138,1.93):
                p.round('Iron',x,.034,z,.018,n=6)
    p.mesh.save(False)


def windows(frame, glow, k, upper, side=False):
    edge=3.36 if upper else 0.
    wide=upper and k in (0,2,4)
    h,w=(1.23,1.05) if upper else (.84,.71)
    base=edge+(1.014 if upper else 1.32)
    bays=((-2.721,-.907,.907,2.721) if wide else (-2.477,0.,2.477)) if upper else (-2.72,2.72)
    if side:
        bays=(-1.605,1.714) if upper else ((1.41,) if k%2 else (-1.314,))
    for i,x in enumerate(bays):
        p=frame.sub(x=x,z=base)
        p.box('Char',0,.024,0,w,.046,h,c=.32)
        lit=(i*3+k+int(side)+int(upper))%4!=0
        if lit:
            glow.sub(x=x,z=base).box('GroveLinenLight',0,.052,.05,w-.06,.007,h-.092,c=.85)
        p.box('Limestone' if not upper else WOOD,0,.088,-.117,w+.35,.32,.114,.011,.68,grain=1)
        p.box(WOOD,0,.039,h-.022,w+.28,.177,.138,.006,.665,grain=1)
        for sign in (-1,1):
            p.box(WOOD,sign*(w*.5+.038),.047,-.012,.107,.139,h+.006,.007,.758)
        if upper:
            p.box(WOOD,0,.092,0,.065,.054,h-.019,.004,.65)
            p.box(WOOD,0,.101,h*.691,w-.038,.075,.057,c=.63,grain=1)
            if (i+k)%3==1:
                p.voussoirs('OldBrick',0,.039,h+.115,w*.5+.01,.099,.113,11,
                            accent='Bedrock',rise=.257)
        else:
            for j in range(4):
                p.rod('Iron',(-.219+.146*j,.112,0.),(-.219+.146*j,.112,h),.013,c=.715,n=5)
        if not lit or (upper and (i+k)%3!=1):
            for sign in (-1,1):
                # The angle opens away from the wall in both directions.
                s=p.sub(sign*(w*.5+.017),.132,0.,a=-sign*(0. if not lit else 153.-7*i))
                for j in range(3):
                    s.box(WOOD,-sign*(j+.5)*w/6,.0,.01,w/6-.005,.041,h-.043,
                          c=(123+7*k,141+10*k,123+9*k))
                for z in (.13,h-.211):
                    s.box(WOOD,-sign*w*.25,.024,z,w*.48,.028,.076,c=.707,grain=1)


def tiles(p,material,verts):
    from quarters_models import slope
    slope(p,material,verts,False)
    for a,b in zip(verts,verts[1:]+verts[:1]):
        if a[2]==b[2] and a[2]==min(q[2] for q in verts):
            p.beam(WOOD,(a[0],a[1],a[2]-.087),(b[0],b[1],b[2]-.087),.12,.164,c=.622)


def roof(p,hit,z,k):
    tile=('WeatheredPans','UmberPans','MarlPans','RussetPans','WeatheredPans','MarlPans')[k]
    q=p.sub(y=-3.529)
    h=hit.sub(y=-3.529)
    a,b,c,d=((-4.96,-4.,z),(4.96,-4.,z),(4.96,4.,z),(-4.96,4.,z))
    peak=z+(1.72,1.59,1.42,1.94,1.37,1.72)[k]
    center=.47 if k==2 else 0.
    length=4.96 if k in (0,2,3) else 1.41+.14*k
    u,v=(-length,center,peak),(length,center,peak)
    planes=[[a,b,v,u],[c,d,u,v]]
    if length<4.95:
        planes.extend([[b,c,v],[d,a,u]])
        for i,g in enumerate((a,b,c,d)):
            q.rod('RoofClay',g,u if i in (0,3) else v,.091,n=7,c=.62)
    else:
        for sign in (-1,1):
            g=q.sub(a=sign*-90.)
            g.profile(COAT,[(-3.516,z-.16),(3.516,z-.16),(3.516,z+.134),
                            (-sign*center,peak-.024),(-3.516,z+.134)],4.369,.262,.728)
            for x in (-.24,0.,.24):
                g.box('Char',x,4.505,z+.26,.098,.019,.358,c=.327)
    for f in planes:
        tiles(q,tile,f)
        h.face('Collision',f)
    q.box(WOOD,0.,0.,z-.208,9.825,7.925,.179,c=.624,grain=1)
    for x in range(-9,10):
        q.box(WOOD,x*.509,0.,z-.314,.084,7.914,.108,c=.733,grain=2)
    n=round(2*length/.388)
    for i in range(n):
        x=-length+2*length*i/n
        q.rod('RoofClay',(x,center,peak+.018),(x+2*length/n,center,peak+.018),
              .118,c=.72+.04*(i%3),n=8,end=.105)
    if k in (1,3,5):
        q.box('OldBrick',-2.478,-1.307,z+.011,.691,.64,2.015,.022,.663)
        q.box('Bedrock',-2.478,-1.307,z+2.022,.778,.743,.131,.019,.673)
        q.box('Char',-2.478,-1.307,z+2.153,.463,.483,.026,c=.415)


def model(k):
    upper=k in (0,2,3,5)
    h=6.711 if upper else 3.758
    wall=(COAT,'Rubble','Battered','OldBrick',COAT,'Blocks')[k]
    tint=((208,234,220),(169,182,174),(172,181,189),(177,181,171),(200,195,161),(168,151,139))[k]
    p=Frame(Piece('GroveFront'+str(k),df=False))
    g=Frame(Piece('GroveLamp'+str(k),cast=False,df=False,nanite=False))
    b=Frame(Piece('GroveShell'+str(k),'Proxy'))
    depth=7.064
    spring=3.267 if upper else h-.211
    for side in (-1,1):
        x=side*(4.5+.745)*.5
        p.box(wall,x,-depth*.5,-.098,4.5-.745,depth,spring+.098,c=tint)
        p.box('Rubble',x,-.044,-.163,4.5-.746,.25,.61,.024,.677)
        p.box(WOOD,side*4.42,.013,.431,.166,.134,spring-.399,c=.727)
        b.box('Collision',x,-depth*.5,-.123,4.5-.745,depth,spring+.123)
        # The porch shows a real recessed passage and paving.
        # Give the shadowed return a visible depth cue at an oblique angle.
        # Match the narrower outside jamb instead of intruding on the route.
        p.box('Blocks',side*.74,-1.12,.004,.064,2.203,2.21,c=(108,89,71))
        for station in (-.78,-1.694):
            p.box(WOOD,side*.692,station,.024,.074,.123,2.192,.006,.446,grain=3)
        p.box(WOOD,side*.699,-1.118,.052,.055,2.112,.174,.005,.44,grain=2)
    p.box(wall,0,-(depth+2.244)*.5,-.14,1.49,depth-2.244,spring+.14,c=.46)
    p.box('Dark',0,-2.23,0,1.36,.046,2.2,c=.57)
    p.box(wall,0,-1.122,2.209,1.49,2.244,spring-2.209,c=tint)
    # A person cannot catch the visitor between the back wall and the closing leaf.
    b.box('Collision',0,-(depth+.314)*.5,-.117,1.49,depth-.314,spring+.117)
    b.box('Collision',0,-.127,2.194,1.49,.383,spring-2.194)
    p.slab('Bedrock',0.,-.882,.024,1.365,2.521,.04,c=.68)
    for sign in (-1,1):
        p.box(WOOD,sign*.701,.023,.022,.148,.31,2.313,.011,.738,grain=3)
        p.box('Bedrock',sign*.716,.045,-.051,.192,.366,.311,.019,.75)
        p.box('Iron',sign*.701,.181,1.76,.155,.029,.088,.003,.57)
    p.box(WOOD,0,.091,2.196,1.86,.37,.188,.017,.72,grain=1)
    if k%2==0:
        p.voussoirs('OldBrick',0,.064,2.394,.776,.262,.207,15,accent='Limestone',rise=.462)
    else:
        p.beam(WOOD,(-1.149,.066,2.684),(1.149,.066,2.684),.178,.181,c=.621)
    windows(p,g,k,False)
    if upper:
        p.box(COAT,0,-3.532,spring,9.01,depth+.012,h-spring-.195,c=tint)
        b.box('Collision',0,-3.532,spring,9.01,depth,h-spring)
        windows(p.sub(y=.006),g.sub(y=.006),k,True)
        for z in (spring-.092,h-.39):
            p.box(WOOD,0,-3.532,z,9.221,depth+.24,.187,c=.826,grain=1)
        for x in (-4.436,-1.82,1.82,4.436):
            p.box(WOOD,x,.028,spring+.093,.136,.140,h-spring-.483,c=.65,grain=3)
    else:
        b.box('Collision',0,-3.532,spring,9.,depth,h-spring)
    for angle,x,y in ((90.,-4.5,-3.532),(-90.,4.5,-3.532),(180.,0.,-depth)):
        q=p.sub(x,y,0.,angle)
        r=g.sub(x,y,0.,angle)
        windows(q,r,k,False,True)
        if upper:
            windows(q,r,k,True,True)
    if k in (0,2,3):
        # Corbelled gallery with pitched hood, accessible from the roof.
        width=4.88 if k==2 else 6.13
        p.box(WOOD,0,.563,3.226,width,1.273,.154,c=.61,grain=1)
        b.box('Collision',0,.563,3.208,width,1.273,.172)
        for i in range(7):
            x=width*(i-3)/6.13
            p.beam(WOOD,(x,.029,2.632),(x,1.069,3.227),.113,.134,c=.671)
        p.box(WOOD,0,1.138,4.21,width,.146,.123,.013,.818,grain=1)
        for i in range(31):
            x=width*(i-15)/30.51
            p.box(WOOD,x,1.138,3.38,.069,.084,.83,c=.647)
        for x in (-width*.48,width*.48):
            p.box(WOOD,x,1.138,3.38,.117,.118,2.412,c=.72)
        tiles(p,'WeatheredPans',[(-width*.53,-.048,6.071),(width*.53,-.048,6.071),
                                 (width*.53,1.358,5.777),(-width*.53,1.358,5.777)])
        if k in (2,3):
            for j in range(9):
                def drop(t,z):
                    return (-1.75+t*1.121,1.218+.055*cos(5*pi*t),z+.025*sin(2*pi*t))
                a,d=j/9,(j+1)/9
                p.face('WardManganaCloth',[drop(a,4.31),drop(d,4.31),drop(d,3.546),drop(a,3.546)],
                       (117,158,153) if k==2 else (162,120,93))
    if k in (1,4,5):
        for x in (-1.32,1.32):
            p.beam(WOOD,(x,.04,2.161),(x,1.222,2.458),.133,c=.71)
        tiles(p,'UmberPans',[(-1.566,0,2.946),(1.566,0,2.946),(1.566,1.428,2.519),(-1.566,1.428,2.519)])
    roof(p,b,h,k)
    for part in (p,b,g):
        part.mesh.save(False)


def build():
    finish('GroveLinenLight',0x82644a,.87,glow=[.203,.094,.024])
    for k in range(6):
        model(k)
    for k in range(4):
        leaf(k)
    for i,front in enumerate(HOMES):
        at=(X+front.x,Y+front.y,Z)
        yaw=front.yaw
        for part in ('Front','Shell'):
            place('Grove'+part+str(front.kind),at,yaw)
        place('GroveLamp'+str(front.kind),at,yaw,limit=212.,style='HouseGlow')
        x,y=front.local(-DOOR/2,.117)
        place('GroveLeaf'+str(i%4),(x+X,y+Y,Z),yaw,limit=160.,static=False,style='GroveLatch')

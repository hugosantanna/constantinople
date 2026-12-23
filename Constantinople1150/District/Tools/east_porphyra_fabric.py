"""Square walls of the Porphyra and an independent, four-sided roof.

Local positive Y faces the harbour. Vertical measurements are relative to
the existing open court. See EastPorphyra.md for the interpretive limits.
"""
from marmara_site import C,S,ANGLE,SEA,TERRACE
from palace_mason import pair,flight,lantern

X,Y=32.30,694.10
LAND=SEA+TERRACE
R=5.42
I=4.81
T=R-I
MID=(R+I)/2
UP=6.29
EAVE=2*R
CORNICE=EAVE-UP
APEX=EAVE+3.123
STAIR=3.566
FOOT=2.729
TURN=-2.895
RISERS=21
ENTRY=3.489
SOUTH=0
WEST=90
NORTH=180
EAST=-90
SIDES=(-1,1)
ROSE='Porphyry'
WHITE='Proconnesian'
CLOUD='PalatineVein'
CREAM='TideCream'
EDGE='PalatineBlock'
BOND='PalatineBond'
GOLD='Giallo'
BRASS='DullGold'
BRONZE='Bronze'
GREEN='Verde'
OAK='PalaceOak'
HIT='Collision'


def place(x,y,z=0.):
    return (round(X+x*C-y*S,5),round(Y+x*S+y*C,5),round(LAND+z,5))


def origin(p):
    return p.sub(X,Y,LAND,ANGLE)


def panel(f,x0,x1,z0,z1,depth=0.,split=1.09):
    """Polished cut slabs separated by a narrow, recessed stone fillet."""
    if x1-x0<.03 or z1-z0<.027:return
    n=max(1,round((x1-x0)/split))
    w=(x1-x0)/n
    for j in range(n):
        x=x0+(j+.5)*w
        pale=f.rng.uniform(.816,.983)
        f.box(ROSE,x,-T*.5-depth-.013,z0,w-.007,.053,z1-z0,
              .006,c=(247*pale,238*pale,252*pale),offset=True)
        if j:
            f.box(CLOUD,x-w*.5,-T*.5-depth-.036,z0,.014,.022,z1-z0,c=.828)


def panels(f,x0,x1,z0,z1):
    for low,high,spacing in ((.001,.223,1.64),(.242,.914,1.31),
                              (.953,3.453,1.117),(3.513,CORNICE,1.364)):
        panel(f,x0,x1,max(z0,low),min(z1,high),split=spacing)
    for z,h,m in ((.141,.068,ROSE),(.212,.031,WHITE),(.913,.037,CLOUD),
                  (.921,.013,GOLD),(3.449,.067,WHITE),(3.492,.029,GOLD)):
        if z<z0 or z+h>z1:continue
        f.box(m,.5*(x0+x1),-T*.5-.035-(.013 if m==GOLD else 0.),
              z,x1-x0,.046,h,.004,c=.963)


def mullion(p,q,x,sill,spring):
    """Alternating collars on a paired window shaft."""
    f=p.sub(x,0,sill)
    h=spring-sill
    f.box(WHITE,0,0,-.034,.361,T+.092,.107,.014,c=.907)
    for s in SIDES:
        y=s*.165
        f.lathe(WHITE,0,y,.071,[(0,.162),(.068,.167),(.083,.151),(.119,.124),
                  (.147,.142),(.184,.103)],12,c=.907)
        f.drum(ROSE,0,y,.214,.112,h-.558,14,top=.097,c=.934)
        f.drum(GOLD,0,y,.223,.123,.047,12,c=.91)
        f.drum(CLOUD,0,y,h-.374,.123,.069,12)
        f.lathe(WHITE,0,y,h-.324,[(0,.118),(.067,.119),(.201,.178),
                (.243,.173)],10,c=.95)
        for j in range(7):
            a=f.sub(0,y,h-.281,j*360/7.)
            a.rod(CLOUD,(.099,0,0),(.181,.025,.148),.014,.956,n=5,end=1.446)
    f.box(CLOUD,0,0,h-.105,.437,.793,.132,.014,c=.937)
    q.box(HIT,x,0,sill,.283,T+.016,h+.036)


def aperture(f,b,x,n,r,sill,spring,rise,top,upper):
    """An actual arched opening. No backing panel crosses the view."""
    width=2*r*n
    if sill>0.:
        f.box(BOND,x,0,0,width,T,sill,c=.912)
        b.box(HIT,x,0,0,width,T,max(sill+.244,1.04))
        if upper:
            panels(f,x-width/2,x+width/2,.0,sill)
        f.box(WHITE,x,-.043,sill-.088,width+.242,T+.384,.123,.016,c=.947)
        f.box(CLOUD,x,-.077,sill-.187,width+.187,T+.271,.137,.014,c=.889)
        f.box(GREEN,x,-.031,sill-.208,width+.162,T+.19,.048,c=.784)
    for j in range(n):
        u=x+(j-(n-1)/2)*r*2
        f.spandrel(BOND,u,0.,spring,r,T,top,n=18,rise=rise,c=.858)
        b.spandrel(HIT,u,0.,spring,r,T,top,n=13,rise=rise)
        f.voussoirs('PaleBrick',u,T*.5+.042,spring,r-.018,.147,.22,19,
                    EDGE,5,c=.917,rise=rise-.012)
        f.arch(CLOUD,u,T*.5+.081,spring,r+.224,.099,.054,.867,n=21,rise=rise+.226)
        f.arch(CREAM,u,0,spring,r-.049,T+.056,.086,c=.866,n=18,rise=rise-.051)
        if upper:
            f.spandrel(ROSE,u,-T*.5-.027,spring,r,.075,top,n=18,rise=rise,c=.931)
            f.arch(CLOUD,u,-T*.5-.081,spring,r-.023,.11,.142,c=.98,n=20,rise=rise-.02)
            f.arch(GOLD,u,-T*.5-.09,spring,r+.128,.103,.024,.94,n=22,rise=rise+.126)
        if j:mullion(f,b,u-r,sill,spring)
        if sill>1. and not upper:
            # Narrow, glazed-bar-free service lights. Flat iron protects the stair.
            for m in (-1,0,1):
                xx=m*r*.501
                end=spring+rise*(1.-(xx/r)**2)**.5
                f.box('Iron',u+xx,.033,sill,.027,.043,end-sill,c=.91)
            for h in (.314,.753):
                f.box(BRONZE,u,.011,sill+h*(spring-sill),2*r,.047,.032,c=.881)
            b.box(HIT,u,.027,sill,2*r,.074,spring+rise-sill)
    for s in SIDES:
        u=x+(width*.5+.076)*s
        z=max(0.,sill+.019)
        f.box(EDGE,u,T*.5+.031,z,.189,.14,spring-z,.012,c=.903)
        f.box(CLOUD,u,T*.5+.059,spring-.095,.347,.182,.139,.013,c=.966)
        f.box(CREAM,u-.079*s,.0,z,.068,T+.081,spring-z,c=.89)
        if upper:
            f.box(CLOUD,u-.014*s,-T*.5-.069,z,.143,.118,spring-z,.012,c=.938)
            f.box(GOLD,u+.072*s,-T*.5-.069,z,.021,.129,spring-z,c=.877)


def storey(p,q,side,upper,slots):
    """Build the masonry exactly between the window and door reveals."""
    h,z=(CORNICE,UP) if upper else (UP,.0)
    ends=R if side in (SOUTH,NORTH) else I
    f=p.sub(z=z,a=side).sub(0,MID)
    b=q.sub(z=z,a=side).sub(0,MID)

    def pier(a,v):
        if v<=a:return
        x,w=(v+a)*.5,v-a
        f.box(BOND,x,0.,0.,w,T,h,c=.85)
        b.box(HIT,x,0.,0.,w,T,h)
        if upper:panels(f,max(a,-I),min(v,I),0.,h)
        for m,level,d in ((EDGE,.091,.28),('PaleBrick',.726,.102),
                           (CLOUD,1.068,.102),(EDGE,2.621,.067),
                           ('PaleBrick',3.367,.114),(CREAM,4.032,.163)):
            if level+d>h:continue
            f.box(m,x,T/2+.009,level,w-.008,.066,d,c=.839)
    last=-ends
    for x,n,r,sill,spring,rise in slots:
        assert x-n*r>last and spring+rise<h and x+n*r<ends
        pier(last,x-n*r)
        aperture(f,b,x,n,r,sill,spring,rise,h,upper)
        last=x+n*r
    pier(last,ends)


def exterior(p,q):
    # The return stair borrows light from the high north and west openings.
    storey(p,q,SOUTH,False,[(-2.713,1,.379,2.073,3.661,.424),
                             (.0,1,.359,2.073,3.661,.424),
                             (2.713,1,.379,2.073,3.661,.424)])
    storey(p,q,NORTH,False,[(-ENTRY,1,1.054,.0,2.519,.867),
                             (3.59,1,.494,3.911,5.206,.428)])
    storey(p,q,WEST,False,[(-2.36,1,.633,3.83,5.117,.497),
                            (2.164,1,.582,1.617,3.197,.583)])
    storey(p,q,EAST,False,[(-2.354,1,.594,1.617,3.197,.583),
                            (2.646,1,.567,1.138,2.934,.618)])
    # The three sea openings are intentionally the widest in the pavilion.
    storey(p,q,SOUTH,True,[(0.,3,1.059,.791,2.673,.969)])
    storey(p,q,WEST,True,[(2.991,1,.816,1.172,2.705,.841)])
    storey(p,q,EAST,True,[(-1.973,2,.846,.896,2.692,.869)])
    storey(p,q,NORTH,True,[(-2.963,1,.582,1.257,2.663,.615),
                           (1.381,1,.591,1.283,2.677,.619)])
    # Narrow string courses carry around the whole building. Keep the harbour
    # elevation quiet. The visitor discovers most of the colour upstairs.
    for side in (SOUTH,WEST,NORTH,EAST):
        f=p.sub(a=side)
        for z,h,m,d in ((.0,.272,EDGE,.164),(.274,.161,CLOUD,.096),
                        (5.914,.218,EDGE,.116),(6.121,.151,CLOUD,.171),
                        (6.269,.09,GREEN,.076),(9.997,.113,CLOUD,.12),
                        (10.09,.374,'PaleBrick',.078),(10.464,.233,EDGE,.162),
                        (10.658,.227,CLOUD,.267)):
            # Use mitred ends to avoid coincident faces at the corners.
            def run(lo,hi):
                loop=[(lo,R-.039),(hi,R-.039),(hi+d,R+d),(lo-d,R+d)]
                f.floorpoly(m,loop,z+h,h,c=.893)
            if side==NORTH and z<.89:
                run(-R,-ENTRY-1.299)
                run(-ENTRY+1.299,R)
            else:run(-R,R)
        for s in SIDES:
            x=s*(R-.247)
            f.box('PaleBrick',x,R+.026,.287,.47,.097,5.691,.014,c=.793)
            f.box(EDGE,x,R+.049,6.292,.436,.107,3.737,.011,c=.788)
            for i in range(4):f.box(CLOUD,x,R+.071,6.916+i*.92,.464,.119,.094,c=.865)
        for i in range(35):
            a=f.sub((i-17)*.308,R+.134,10.19,a=45.)
            a.box(CREAM,0,0,.0,.168,.168,.173,.006,c=.82)


def roof(p,q):
    """Weathered sheet lead, dressed corners and folded standing seams."""
    out=5.973
    top=APEX
    for angle in (SOUTH,WEST,NORTH,EAST):
        a=p.sub(a=angle)
        b=q.sub(a=angle)
        tri=[(-out,out,EAVE),(0.,0.,top),(out,out,EAVE)]
        a.face('Lead',tri,.838,[(0.,0.),(out/2.,-1.568),(out,0.)])
        b.face(HIT,tri)
        a.box('Lead',0.,out-.031,EAVE-.117,2*out,.086,.126,c=.941)
        a.face('Cedar',[(-out,out,EAVE-.106),(out,out,EAVE-.106),
                (I,I,EAVE-.106),(-I,I,EAVE-.106)],.712)
        for j in range(-8,9):
            x=j*.663
            k=abs(x)/out
            h=top+(EAVE-top)*k
            a.beam('Lead',(x,out,EAVE+.01),(x,abs(x),h+.009),
                   .045,.069,c=.991)
        for j in range(1,5):
            v=out*j/5
            h=top+(EAVE-top)*j/5
            a.beam('Lead',(-v,v,h+.007),(v,v,h+.007),.051,.043,c=.736)
        a.rod('Lead',(-out+.063,out-.063,EAVE+.033),(0,0,top),.064,.981,n=8)
    p.drum('Lead',0,0,top-.143,.294,.199,10,top=.137)
    p.round(BRONZE,0,0,top-.012,.097,.193,10)


def stair(p,q):
    """A private return stair. The second flight opens at the landward corner."""
    p.box('TidePaleFlags',0,0,.0,I*2,I*2,.027,c=.88)
    p.slab(WHITE,ENTRY,-MID,.043,2.046,T+.291,.043,.014,c=.926)
    # The existing Boukoleon court is the lower collider.
    start,end=FOOT,TURN
    rise=UP*.5
    flight(p,q,start,-1.084,0.,90,2.031,start-end,rise,RISERS,EDGE,base=0.)
    flight(p,q,end,-STAIR,rise,-90,2.404,start-end,rise,RISERS,CLOUD,base=0.)
    def platform(x0,x1,y0,y1,z,base,m):
        x,y=(x0+x1)/2,(y0+y1)/2
        p.slab(m,x,y,z,x1-x0,y1-y0,.146,c=.939)
        p.box(CREAM,x,y,base,x1-x0,y1-y0,z-.142-base,c=.817)
        q.slab(HIT,x,y,z,x1-x0,y1-y0,z-base)
    platform(-I,end,-I,-.071,rise,0.,EDGE)
    # A continuous upper slab except for the stair, with real headroom over
    # the lower landing. Over the shaft the timber roof is visible throughout.
    platform(-I,I,-2.358,I,UP,UP-.311,ROSE)
    platform(start,I,-I,-2.358,UP,UP-.311,ROSE)
    p.box(CREAM,(end+start)/2,-2.235,.0,start-end,.251,UP,c=.928)
    q.box(HIT,(end+start)/2,-2.235,.0,start-end,.251,UP)
    # West return includes an opening around the central stair wall.
    p.box(CREAM,(-I+end)*.5,-2.234,UP-.312,end+I,.261,.347,c=.833)
    # Interior passage under the upper chamber.
    u=ENTRY-1.041
    for l,r in ((-I,u),(ENTRY+1.041,I)):
        p.box(BOND,(l+r)*.5,.039,0,r-l,.211,UP-.304,c=.829)
        q.box(HIT,(l+r)*.5,.039,0,r-l,.211,UP-.304)
    p.spandrel(BOND,ENTRY,.039,2.473,1.041,.212,UP-.312,22,rise=.951,c=.875)
    q.spandrel(HIT,ENTRY,.039,2.473,1.041,.212,UP-.312,16,rise=.951)
    p.arch(EDGE,ENTRY,.048,2.473,1.014,.326,.26,.871,n=21,rise=.922)
    # A full-height screen separates the last steps from the bedchamber.
    f=p.sub(0,-2.229,UP,a=180)
    b=q.sub(0,-2.229,UP,a=180)
    for x0,x1 in ((-I,-ENTRY-1.027),(-ENTRY+1.027,I)):
        x=(x0+x1)/2
        f.box(CREAM,x,0.,0.,x1-x0,.251,CORNICE,c=.827)
        b.box(HIT,x,0.,0.,x1-x0,.251,CORNICE)
        panels(f.sub(y=.18),x0,x1,.0,CORNICE)
    f.spandrel(ROSE,-ENTRY,0.,2.488,1.027,.257,CORNICE,19,rise=.957)
    b.spandrel(HIT,-ENTRY,0.,2.488,1.027,.257,CORNICE,17,rise=.957)
    f.arch(CLOUD,-ENTRY,.0,2.488,.998,.336,.168,.928,n=20,rise=.932)
    # A modest round-profile handrail repeats under the stair slit.
    for j,(x0,x1,y,z) in enumerate(((start,end,-2.023,0.),(end,start,-2.453,rise))):
        p.rod(OAK,(x0,y,z+.912),(x1,y,z+rise+.912),.051,.91,n=9)
        d=(x1-x0)/RISERS
        side=1 if j==0 else -1
        v=-2.235+side*.149
        # A different interval of pale stone follows each tread. The red line
        # beside the handrail is the first hint of the chamber above.
        for k in range(RISERS):
            x=x0+d*(k+.5)
            h=z+rise*(k+.69)/RISERS
            p.box(EDGE,x,v,h-.075,abs(d)-.005,.071,.489,.009,c=.799)
            p.box(CLOUD,x,v,h+.346,abs(d)-.004,.081,.089,.009,c=.942)
        for dz,w,m in ((.533,.064,WHITE),(.617,.084,ROSE),(.681,.029,GOLD)):
            p.beam(m,(x0,v,z+dz),(x1,v,z+rise+dz),.066,w,c=.863)
        for k in range(7):
            x=x0+(x1-x0)*k/6
            p.rod(BRONZE,(x,y,z+.912+rise*k/6),(x,-2.232,z+.905+rise*k/6),.029,n=6)
    # Hang lights away from the upper flight's headroom.
    lantern(p,ENTRY,-1.431,UP-.305,1.585,1.032,'Hood',179,721)
    lantern(p,-3.679,-1.403,UP-.304,.116,.717,'Hood',95,477)


def structure():
    with pair('PurplePavilion') as (p,q):
        t,b=origin(p),origin(q)
        exterior(t,b)
        stair(t,b)
        roof(t,b)

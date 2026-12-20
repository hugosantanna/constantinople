"""Liturgical furniture and a votive space for St George at Mangana.

These details are an interpretation. The floor leaves the 10 m crossing
unobstructed. Closer lamps surround it above the camera's walking height.
"""
from math import cos, pi, sin, tau

from george_mosaic import PATRON
from monastery_church_body import BAY, CORNERS, EDGE
from monastery_church_front import EAST_BASE, NARTHEX
from monastery_church_vaults import GILT
from monastery_craft import STONE, column, hoop, inlay, pendant, solid, star
from monastery_site import NAOS, at, finish, frame, lamp, pair

BEMA=7.12
MOSAIC_Y=4.227
MOSAIC_X=-EDGE-.126
ALTAR=12.53
SOLEA=.143
RING_Z=5.18


def field(p,x,y,w,d,m='FG_Sectile',size=2.4,z=.006):
    """Cut a marble panel around a centred repeat."""
    area=[(x+i*w*.5,y+j*d*.5) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    inlay(p,m,area,z,size,(x,y))


def wheels(p):
    """Set the disks in concentric borders with rays cut from two stones."""
    def pt(r,j,n):
        a=tau*j/n
        return r*cos(a),r*sin(a)
    def tile(f,m,points,z=.011):
        inlay(f,m,points,z,1.54)
    def border(f,ri,ro,m,n=56):
        for j in range(n):
            tile(f,m,[pt(ri,j,n),pt(ro,j,n),pt(ro,j+1,n),pt(ri,j+1,n)])
    def wheel(f,r,n=32):
        # The same circle cuts the outside of a disk and the inside of the
        # next band. Each upper face can be read on its own at eye height.
        for j in range(n):
            a,b=(pt(r,u,n) for u in (j,j+1))
            inlay(f,'FG_Sectile',[(0,0),a,b],.011,3.112*r)
            c,d=(pt(1.119*r,u,n) for u in (j,j+1))
            tile(f,'Verde',[a,c,d,b])
            e=pt(1.231*r,j,n)
            g=pt(1.231*r,j+1,n)
            tile(f,'Porphyry' if j%2 else 'Cipollino',[c,e,d])
            tile(f,STONE,[d,e,g])
        border(f,1.231*r,1.284*r,'Porphyry',n)
    # Central quincunx and four small, quarter-turned satellite rondels.
    field(p,0,0,8.1,8.1,'Cipollino',5.4)
    wheel(p,1.94,80)
    for i in range(4):
        f=p.sub(a=90*i)
        field(f,0,4.096,8.282,.09,'Verde',2.)
        field(f,0,4.185,8.46,.088,'Porphyry',1.6)
        wheel(f.sub(2.703,2.703,0,45),.864)
        # Linked points and dark bands continue the rays to each entrance.
        tile(f,'Verde',[(-1.864,3.833),(0,2.541),(1.864,3.833),(0,4.02)])
        tile(f,STONE,[(-1.442,3.763),(0,2.664),(1.442,3.763),(0,3.936)],.014)
        tile(f,'Porphyry',[(-.738,3.513),(0,2.813),(.738,3.513),(0,3.819)],.017)
    # Carry the processional line right through the narthex and porch.
    for x,y,w,d,angle,repeat in ((-7.5,0,6.44,2.85,0,2.23),(5.594,0,2.632,2.86,0,2.46),
                                (0,8.143,7.717,2.247,90,2.32),(0,-7.493,6.41,2.247,90,2.32),
                                (NARTHEX,0,21.45,2.397,90,2.397),(-15.74,0,1.021,2.735,0,2.176)):
        f=p.sub(x,y,0,angle)
        field(f,0,0,w,d,size=repeat)
        for s in (-1,1):
            field(f,0,s*(.5*d+.046),w,.087,'Verde')
            field(f,0,s*(.5*d+.107),w,.032,'RedMarble')
    for x,y in CORNERS:
        field(p,x,y,4.342,4.342,size=2.165)
        for i in range(4):
            f=p.sub(x,y,0,90*i)
            field(f,.046,2.221,4.442,.082,'Verde')
    # Continue the paving in the breaks through the double arcade.
    for s in (-1,1):
        for a in (0,90):
            f=p.sub(a=a)
            for i in (-1,1):
                field(f,i*4.727,s*BAY,2.581,2.082,size=2.07)


def cross(f,x,y,z,w,m=GILT):
    """Low relief processional cross with slightly expanding arms."""
    profile=[(-.129,-.5),(.129,-.5),(.068,.11),(.438,.065),(.438,.283),(.068,.219),
             (.122,.527),(-.122,.527),(-.068,.219),(-.438,.283),(-.438,.065),(-.068,.11)]
    f.sub(x,y,z).profile(m,[(u*w,v*w) for u,v in profile],0,.077*w)


def vigil():
    f=frame('ChurchCandle',df=False)
    f.lathe('Bronze',0,0,0,[(0,.098),(.023,.102),(.049,.069),(.063,.027),(.147,.021),
                            (.16,.024),(.17,.099),(.206,.111),(.197,.037)],14)
    f.ring(GILT,0,0,.194,.104,.008,n=16,sides=5)
    f.drum('Beeswax',0,0,.193,.033,.198,n=11)
    f.lathe('Flame',0,0,.392,[(0,0),(.016,.015),(.035,.013),(.091,.0)],8,caps=False)
    f.mesh.save(False)


def shrine(p,b):
    """A single painted-in-tesserae George on the narthex's east wall."""
    f=p.sub(MOSAIC_X,MOSAIC_Y,0,90)
    q=b.sub(MOSAIC_X,MOSAIC_Y,0,90)
    r=.919
    lower=1.06
    upper=lower+2*r
    f.box('Verde',0,-.009,lower-.126,2.145,.128,2.107,.021)
    f.face(PATRON,[(-r,.062,lower),(-r,.062,upper),(r,.062,upper),(r,.062,lower)],
           1.,[(0.,1.),(0.,0.),(1.,0.),(1.,1.)])
    for s in (-1,1):
        x=(r+.045)*s
        f.box('Bronze',x,.093,lower-.118,.099,.102,2.074,.008)
        f.rod(GILT,(.932*s,.144,.996),(.932*s,.144,2.991),.013,n=7)
        for j in range(11):
            star(f,x,.144,1.119+j*.172,.033)
        f.drum('Porphyry',1.106*s,.115,.964,.073,2.013,n=16)
        for z in (.891,2.881):
            f.box(STONE,1.106*s,.117,z,.227,.246,.121,.009)
        pendant(f,1.447*s,.434,1.651,3.28,k=.736)
        f.rod('Bronze',(1.447*s,-.126,3.254),(1.447*s,.54,3.283),.023,n=9)
    for z in (lower-.047,upper+.047):
        f.box('Bronze',0,.106,z,1.861,.089,.101,.008)
        f.rod(GILT,(-.939,.152,z),(.939,.152,z),.014)
    f.box(STONE,0,.083,3.002,2.547,.357,.124,.018)
    f.arch(STONE,0,-.017,3.119,1.094,.267,.113,n=22,rise=.491)
    f.arch('Verde',0,.143,3.119,1.08,.119,.049,n=22,rise=.483)
    f.arch(GILT,0,.199,3.119,1.099,.027,.019,n=22,rise=.498)
    f.profile('BlueSmalt',[(1.091*cos(i*pi/22),3.11+.512*sin(i*pi/22)) for i in range(23)],.018,.112)
    for i in range(-2,3):
        star(f,i*.324,.075,3.336-.16*(i*.324)**2,.179 if not i else .083)
    solid(f,q,STONE,0,.149,0,1.87,.467,.855,.025,c=.83)
    f.box('Verde',0,.169,.834,2.183,.61,.094,.013)
    f.box(STONE,0,.169,.921,2.254,.686,.061,.01)
    for i in (-1,0,1):
        x=.601*i
        f.box('RedMarble',x,.393,.091,.55,.034,.659,.009)
        hoop(f,STONE,x,.423,.427,.206,.033,n=22,minor=6)
        cross(f,x,.437,.381,.321,STONE)
    for j,k in enumerate((.864,.633,.704,.713,.557,.796,.894)):
        at(f,'FH_GeorgeChurchCandle',(j-3)*.301,.352,.982,scale=k,limit=31.)
    lamp(f,0.,1.081,2.189,'Oil',88,339,3070)


def chancel(p,b):
    """An open templon with low marble closure slabs and colonnettes."""
    for part,m in ((p,STONE),(b,'Collision')):
        outline=[(6.632,-1.84),(6.632,1.84),(6.907,2.11),(6.907,3.313),
                 (EAST_BASE,3.313)]
        outline.extend((EAST_BASE+3.312*sin(i*pi/30),3.313*cos(i*pi/30)) for i in range(1,31))
        outline.extend([(6.907,-3.313),(6.907,-2.11)])
        part.floorpoly(m,outline,SOLEA,.181)
    field(p,9.817,0,5.639,3.46,'FG_Sectile',1.773,SOLEA+.005)
    f=p.sub(BEMA,0,SOLEA,90)
    q=b.sub(BEMA,0,SOLEA,90)
    for s in (-1,1):
        for x in (1.087,2.183,3.279):
            column(f,q,s*x,0,0,2.431,.098,'Verde','Figured')
        for x in (1.635,2.731):
            g=f.sub(x*s)
            h=q.sub(x*s)
            solid(g,h,STONE,0,0,.012,.939,.156,.924,.017)
            g.box('Cipollino',0,0,.943,.946,.208,.096,.016)
            for j in (-1,1):
                t=g.sub(a=0 if j>0 else 180)
                t.box('Porphyry',0,.077,.114,.778,.039,.688,.022)
                hoop(t,STONE,0,.139,.456,.287,.042,n=24,minor=6)
                hoop(t,GILT,0,.163,.456,.283,.019,n=24,minor=5)
                cross(t,0,.152,.397,.462,STONE)
                for z in (.193,.728):
                    for u in (-1,1):
                        star(t,.311*u,.102,z,.064)
    for w,h,z,m in ((6.774,.138,2.431,STONE),(6.811,.055,2.57,'Verde'),(6.936,.091,2.628,STONE)):
        f.box(m,0,0,z,w,.342,h,.01)
    q.box('Collision',0,0,2.431,6.934,.341,.288)
    f.arch(STONE,0,0,2.701,1.089,.237,.136,n=24,rise=.475)
    f.arch(GILT,0,.112,2.701,1.119,.049,.048,n=24,rise=.5)
    cross(f,0,0,3.605,.655)
    for j in range(-5,6):
        star(f,j*.566,.173,2.498,.062)
        if abs(j)>1:
            at(f,'FH_GeorgeChurchCandle',j*.555,.018,2.719,limit=32.,scale=.761+(j%2)*.189)
    for x in (-2.64,-1.624,1.624,2.64):
        pendant(f,x,0,1.526,2.436,k=.853)
    lamp(f,0,.763,3.412,'Oil',114,517,2469)


def ciborium(p,b):
    """A small, four-sided canopy under the sanctuary half-dome."""
    f=p.sub(ALTAR,0,SOLEA)
    q=b.sub(ALTAR,0,SOLEA)
    for s in (-1,1):
        for i in (-1,1):
            column(f,q,s*1.147,i*1.147,0,2.634,.117,'Porphyry','Carved')
    for i in range(4):
        t=f.sub(a=90*i)
        t.arch('Verde',0,1.147,2.634,1.147,.187,.249,n=20,rise=.618)
        t.arch(STONE,0,1.239,2.634,1.141,.081,.078,n=20,rise=.606)
        t.arch(GILT,0,1.292,2.634,1.138,.039,.022,n=20,rise=.607)
        edges=[]
        for j in range(17):
            a=pi*j/16
            x=1.284*cos(a)
            y=1.284
            z=2.641+.802*sin(a)
            edges.append([(x,y,z),(x*.749,y*.749,3.669+.33*sin(a)),
                          (x*.301,y*.301,4.166),(x*.041,y*.041,4.412)])
        for a,b0 in zip(edges,edges[1:]):
            for j in range(3):
                quad=[a[j],b0[j],b0[j+1],a[j+1]]
                t.face('Bronze',quad,.859)
                inset=[(.978*x,.978*y,z-.023) for x,y,z in quad]
                t.face('BlueSmalt',inset[::-1],.879)
                if j==0:
                    t.face('Bronze',[quad[1],quad[0],inset[0],inset[1]],.913)
        for j,v in enumerate(edges[::4]):
            for a,b0 in zip(v,v[1:]):
                t.rod(GILT,a,b0,.019,n=6)
            if j<4:
                star(t,v[0][0],1.303,v[0][2]-.126,.081)
        t.beam('Bronze',(-1.147,1.147,2.669),(1.147,1.147,2.669),.064,.081)
    q.box('Collision',0,0,2.625,2.559,2.559,1.057)
    f.round(GILT,0,0,4.341,.122,n=16)
    cross(f.sub(a=90),0,0,4.822,.596)
    # Top of the holy table and the stones beneath its cloth.
    solid(f,q,'Porphyry',0,0,.001,.838,1.411,.84,.033)
    f.box(STONE,0,0,.811,1.041,1.685,.134,.016)
    f.box('WhiteSilk',0,0,.943,1.062,1.697,.019,.004)
    for i in (0,180):
        t=f.sub(a=i+90)
        t.box('WhiteSilk',0,.519,.402,1.696,.026,.548,.005)
        t.box(GILT,0,.536,.441,1.697,.007,.028)
        for x in (-.565,0,.565):
            cross(t,x,.541,.671,.238)
    for s in (-1,1):
        at(f,'FH_GeorgeChurchCandle',.232,.698*s,.962,scale=1.046,limit=41.)
        pendant(f,.889,s*.844,1.379,3.956,.713)
    # Slender gold-edged Gospel book.
    f.box('Verde',-.216,0,.966,.36,.273,.049,.008)
    f.box('Vellum',-.213,0,1.014,.342,.261,.041,.002)
    f.box('Bronze',-.216,0,1.055,.36,.273,.012,.003)
    f.box(GILT,-.199,0,1.068,.259,.026,.006)
    f.box(GILT,-.236,0,1.069,.034,.177,.006)
    lamp(f,-.962,0,1.904,'Oil',94,513,2530)


def memorial(p,b):
    """An uninscribed chest in the south-west room. Placement is conjecture."""
    f=p.sub(-BAY,BAY+1.298)
    q=b.sub(-BAY,BAY+1.298)
    solid(f,q,'Verde',0,0,0,2.71,1.355,.188,.026)
    solid(f,q,'Porphyry',0,0,.185,2.424,1.139,.774,.044)
    f.box(STONE,0,0,.938,2.61,1.278,.138,.024)
    f.box('RedMarble',0,0,1.071,2.572,1.237,.123,.037)
    f.sub(a=90).profile('Porphyry',[(-.614,1.19),(.614,1.19),(0,1.426)],0,2.494)
    q.box('Collision',0,0,.945,2.559,1.238,.459)
    for i in (0,180):
        t=f.sub(a=i)
        for x in (-.784,0,.784):
            hoop(t,STONE,x,.576,.591,.275,.027,n=24,minor=5)
            cross(t,x,.589,.521,.471,STONE)
        t.rod('Bronze',(-1.241,.591,1.201),(1.241,.591,1.201),.025,n=6)
        t.rod(GILT,(-1.226,.576,.29),(1.226,.576,.29),.019,n=6)
    for s in (-1,1):
        f.lathe('Bronze',1.492*s,-.626,0,[(0.,.151),(.057,.176),(.102,.073),(.551,.042),
                      (.673,.053),(.702,.118),(.746,.117)],12)
        at(f,'FH_GeorgeChurchCandle',1.492*s,-.626,.746,scale=.945,limit=32.)


def chorus(p):
    """Open bronze lamp ring. A walking camera can look through it to the drum."""
    f=frame('ChurchRoundel',df=False)
    hoop(f,'Bronze',0,0,0,.201,.021,n=24,minor=6)
    hoop(f,GILT,0,.009,0,.171,.012,n=24,minor=6)
    for a in (0,180):
        g=f.sub(a=a)
        star(g,0,.011,0,.171,n=8)
        g.round('BlueSmalt',0,.038,-.037,.041,n=12)
    f.mesh.save(False)
    f=p.sub(z=RING_Z)
    r=2.743
    for z,m,t in ((0.,'Bronze',.032),(.11,GILT,.015),(-.11,GILT,.015)):
        f.ring(m,0,0,z,r,t,n=96,sides=6)
    for j in range(16):
        g=f.sub(a=22.5*j)
        at(g,'FH_GeorgeChurchRoundel',0,r,0,limit=64.)
        h=g.sub(a=11.25)
        pendant(h,0,r,-.757,.09,k=1.122)
        h.rod('Bronze',(0,r,-.121),(0,r,.134),.028,n=7)
        if j%2:
            # Eight broad hangers terminate in the moulding below the drum.
            for a in (-1,1):
                g.rod('Bronze',(a*.116,r,.137),(0.,r+.031,.659),.014,n=6)
            g.rod('Bronze',(0.,r+.031,.645),(0.,4.971,13.32-RING_Z),.016,n=6)
            hoop(g,'Bronze',0.,r+.031,.717,.071,.014,n=12,minor=5)
    lamp(f,0,0,-.511,'Oil',322,871,2600)
    lamp(f,0,0,4.285,'SkyFill',721,1368,5341)


def lighting(p):
    chorus(p)
    # One low-cost pool per chamber. Gold in the domes stays visible by day.
    for x,y in CORNERS:
        for s in (-1,1):
            pendant(p,x+s*.681,y,3.921,9.624,k=1.07)
        lamp(p,x,y,4.344,'Oil',114,592,2662)
        lamp(p,x,y,6.437,'SkyFill',169,766,5390)
    for x,y in ((0.,BAY),(0.,-BAY),(-BAY,0)):
        pendant(p,x,y,4.057,9.817,1.11,104,521)
        lamp(p,x,y,5.74,'SkyFill',211,742,5321)
    for y in (-8.787,0,8.787):
        pendant(p,NARTHEX,y,3.751,7.221,1.041,103,548)
    lamp(p,NARTHEX,0,4.28,'SkyFill',158,734,5260)
    lamp(p,10.,0,5.087,'SkyFill',228,881,4802)
    for s in (-1,1):
        pendant(p,12.41,s*BAY,3.332,5.924,k=.824,light=69,radius=389)
    pendant(p,0.,12.36,3.496,5.981,k=.892,light=69,radius=366)


def contents():
    vigil()
    p,b=pair('ChurchFurnishings')
    p,b=p.sub(z=NAOS),b.sub(z=NAOS)
    shrine(p,b)
    chancel(p,b)
    ciborium(p,b)
    memorial(p,b)
    finish(p,b)
    p=frame('ChurchLightwork',df=False,cast=False).sub(z=NAOS)
    lighting(p)
    finish(p,limit=65.)
    p=frame('ChurchPavement',df=False,cast=False).sub(z=NAOS)
    wheels(p)
    finish(p)

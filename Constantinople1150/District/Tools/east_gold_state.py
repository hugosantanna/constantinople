"""Furniture of the Chrysotriklinos and the Pharos treasury.

Original coloured stone and smalt inlays follow period types. No facsimile
panels, modern lettering, inscribed conjectures or exposed invented relics.
"""
from math import pi, sin, cos, sqrt
from mason import triangulate, signedsweep
from east_gold_art import (TAU,SIDES,GOLD,FIRE,DARK,RED,GREEN,WHITE,SILVER,
                           OAK,HIT,VEIN,VINE,fascia,pendant)


def image(f,x,y,z,k=1.,orans=False,ceiling=False):
    """Gold-ground bust in local XZ. Christ or the praying Mother of God.

    Face tesserae, veil, folds and highlights are flat mineral inlays with
    an aggregate sub-4 cm bedding. Slight separations suppress depth tremor.
    """
    p=f.sub(x,y,z,k=k)
    ink=(39,29,39)
    umber=(82,46,32)
    blue=(33,65,179)
    darkblue=(22,29,102)
    white=(231,235,245)
    shell=(255,208,162)
    shadow=(181,117,87)
    wine=(119,37,68)
    red=(187,52,46)
    gilt=(255,238,208)
    def fill(t,c,pts,m=FIRE):
        if signedsweep(pts)<0:pts=pts[::-1]
        v=[(a,-.00235*t,b) for a,b in pts]
        if ceiling:v=[(d,a,c) for a,c,d in v]
        uv=[(a/.814,-b/.814) for a,b in pts]
        for tri in triangulate(tuple(pts)):
            p.face(m,[v[i] for i in tri],c,[uv[i] for i in tri])
    def oval(t,c,a,b,w,h,n=16,m=FIRE):
        fill(t,c,[(a+w*cos(i*TAU/n),b+h*sin(i*TAU/n)) for i in range(n)],m)
    def bar(t,c,a,b,w,h):
        fill(t,c,[(a-w,b-h),(a+w,b-h),(a+w,b+h),(a-w,b+h)])
    def mirror(t,c,pts):
        for s in SIDES:fill(t,c,[(s*a,b) for a,b in pts])
    # A framed field with a punched-gold nimbus.
    oval(0,ink,0,0,1.057,1.057,48)
    oval(1,gilt,0,0,1.033,1.033,48)
    oval(2,blue,0,0,1,1,48,'Foil')
    oval(3,gilt,0,0,.926,.926,48)
    for j in range(28):
        a=j*TAU/28
        oval(4,white,.963*cos(a),.963*sin(a),.013,.013,6,'Ivory')
    oval(4,umber,0,.28,.555,.555,40)
    oval(5,white,0,.28,.531,.531,40,GOLD)
    if not orans:
        bar(6,wine,0,.29,.509,.083)
        bar(6,wine,0,.55,.081,.247)
        bar(7,gilt,0,.29,.508,.056)
        bar(7,gilt,0,.55,.056,.247)
        for s in SIDES:oval(8,red,.448*s,.29,.027,.043,10)
    # Bust and the mantle turning over the shoulder.
    fill(7,ink,[(-.72,-.545),(-.647,-.249),(-.459,-.107),(-.18,.024),
         (.18,.024),(.491,-.107),(.634,-.264),(.71,-.57),(.472,-.785),
         (.191,-.89),(-.102,-.91),(-.449,-.8)])
    fill(8,wine,[(-.676,-.542),(-.542,-.207),(-.111,-.022),(.189,-.011),
         (.595,-.238),(.679,-.541),(.356,-.799),(-.15,-.878),(-.557,-.692)])
    fill(9,darkblue,[(-.1,-.117),(.426,-.329),(.609,-.296),(.683,-.563),
         (.428,-.781),(.171,-.876),(-.094,-.891),(-.493,-.706)])
    fill(10,blue,[(-.161,-.738),(.521,-.406),(.676,-.526),
         (.568,-.662),(.356,-.774),(.016,-.873),(-.205,-.818)])
    for i in range(3):
        fill(11,(112,123,200),[(-.416+i*.174,-.714-i*.073),(.477+i*.04,-.364-i*.105),
             (.492+i*.04,-.398-i*.105),(-.23+i*.14,-.687-i*.061)])
    ring=[(-.577,-.24),(-.267,.231),(-.232,.547),(-.112,.638),(.111,.659),
          (.246,.544),(.312,.003),(.52,-.197),(.174,-.329),(-.022,-.248)]
    if orans:
        fill(11,ink,ring)
        fill(12,wine,[(a*.91,b*.957) for a,b in ring])
        mirror(13,gilt,[(.324,-.036),(.399,-.169),(.373,-.158),(.277,-.066)])
    else:
        fill(11,ink,[(-.368,-.163),(-.316,.406),(-.162,.647),(.017,.691),
              (.192,.639),(.317,.453),(.283,.049),(.377,-.129),(.108,-.015),(-.194,-.083)])
        mirror(12,umber,[(.076,.588),(.227,.529),(.284,.339),(.231,.129),
              (.286,-.059),(.168,.032),(.133,.266)])
    # Tilt and broken highlights reserved for the face.
    oval(13,umber,0,.301,.221,.292,22)
    fill(14,shadow,[(-.204,.441),(-.074,.556),(.119,.51),(.202,.409),
          (.167,.134),(.076,.053),(-.081,.047),(-.18,.169)])
    fill(15,shell,[(-.144,.433),(-.073,.528),(.109,.49),(.166,.393),
          (.142,.207),(.071,.111),(-.072,.126),(-.152,.197),(-.173,.292)])
    for s in SIDES:
        a=s*.103
        fill(16,ink,[(s*.017,.338),(s*.068,.363),(s*.157,.347),(s*.16,.327),
                     (s*.102,.342),(s*.028,.319)])
        oval(16,ink,a,.294,.064,.029,10)
        oval(17,white,a,.291,.052,.019,10,'Ivory')
        oval(18,ink,a-.006,.294,.024,.023,9)
        fill(16,shadow,[(s*.077,.236),(s*.154,.259),(s*.13,.189)])
    fill(18,umber,[(-.026,.338),(.006,.336),(-.012,.227),(.032,.218),
                   (.011,.196),(-.039,.214)])
    fill(17,red,[(-.069,.159),(.02,.173),(.071,.151),(.005,.141)])
    if not orans:
        fill(17,ink,[(-.184,.206),(-.093,.121),(.023,.103),(.131,.138),
              (.189,.252),(.157,.064),(.057,-.084),(-.084,-.073),(-.166,.049)])
        fill(18,umber,[(-.102,.103),(-.019,.058),(.099,.096),(.061,-.013),(-.047,-.046)])
        mirror(19,ink,[(.002,.192),(.045,.195),(.126,.146),(.081,.153),(.011,.178)])
        # Closed, gem-set Gospel cover. No conjectural lettering.
        for t,col,r in ((14,ink,1.),(15,gilt,.934),(16,red,.789)):
            bar(t,col,-.422,-.429,.206*r,.294*r)
        bar(17,gilt,-.422,-.429,.03,.18)
        bar(17,gilt,-.422,-.429,.121,.029)
        for s in SIDES:
            for d in SIDES:oval(17,gilt,-.422+s*.109,-.429+d*.181,.028,.029,7)
        oval(18,shell,-.343,-.641,.101,.056,10)
    else:
        fill(17,gilt,[(0,.539),(.047,.59),(0,.636),(-.047,.59)])
    for s in (SIDES if orans else (1,)):
        a=.567 if orans else .413
        t=.134 if orans else -.071
        def arm(level,c,pts):fill(level,c,[(s*(a+xx),t+yy) for xx,yy in pts])
        arm(14,ink,[(-.154,-.639),(-.109,-.259),(.023,-.166),(.174,-.277),
                    (.163,-.494),(.047,-.614)])
        arm(15,blue if orans else red,[(-.12,-.593),(-.086,-.283),(.038,-.203),
                    (.146,-.298),(.116,-.468),(.022,-.568)])
        arm(16,gilt,[(-.085,-.308),(-.073,-.248),(.124,-.226),(.127,-.283)])
        arm(17,shadow,[(-.073,-.236),(-.113,-.059),(.031,.04),(.113,-.082),(.048,-.218)])
        arm(18,shell,[(-.055,-.22),(-.073,-.088),(.027,.006),(.081,-.07),(.039,-.204)])
        for j in range(4):
            dx=j*.034-.065
            dy=.077-.025*abs(j-1) if orans else (.081,.118,-.018,-.049)[j]
            arm(19,shell,[(dx,-.113),(dx-.007,dy),(dx+.012,dy+.018),(dx+.024,-.09)])


def drape(f,b,y,w,h,cloth='PalaceCarmine'):
    """Drawn silk panels hanging in gathering folds, edged on both sides."""
    p=f.sub(0,y)
    p.rod('Bronze',(-w*.53,0,h),(w*.53,0,h),.049,n=10)
    for s in SIDES:
        p.round(GOLD,s*w*.524,0,h-.083,.085,.192,9)
        def at(u,t):
            k=(1-t)
            gather=sin(pi*t)**2
            inside=.095+.018*sin(3*pi*t)+(.259*t**2+.09*k**2)
            x=w*.49-inside*w*(1-u)
            hem=(.083+.112*sin(pi*u)+.038*sin(15*pi*u))*k**4
            zz=.074+hem+t*(h-.096)-.126*(1-u)*gather
            yy=-.057-.08*gather+(.054+.041*abs(t-.41))*cos(14*pi*u+.65*t)
            return (s*x,yy,zz)
        cols=[0,.046]+[.05+.873*i/24 for i in range(25)]+[.94,1.]
        rows=(0,.055,.135,.263,.41,.51,.65,.794,.92,1)
        for j,(u,v) in enumerate(zip(cols,cols[1:])):
            for m,(a,d) in enumerate(zip(rows,rows[1:])):
                pts=[at(u,a),at(v,a),at(v,d),at(u,d)]
                mat='GoldBand' if j in (0,len(cols)-2) or m in (0,len(rows)-2) else cloth
                uv=[(i*2,(1-g)*4) for i,g in ((u,a),(v,a),(v,d),(u,d))]
                p.face(mat,pts[::s],.96,uv[::s])
        x=(at(0,.409)[0]+at(1,.409)[0])*.5
        q=p.sub(x,-.116,h*.409)
        radius=abs(x-at(0,.409)[0])+.05
        for k in (-.025,.025):
            loop=[(radius*cos(i*TAU/16),.137*sin(i*TAU/16),k) for i in range(17)]
            for u,v in zip(loop,loop[1:]):q.rod(GOLD,u,v,.019,n=5)
        q.rod(GOLD,(0,-.128,0),(-s*.11,-.162,-.352),.016,n=6)
        q.lathe('GoldBand',-s*.11,-.162,-.593,
                [(0,.047),(.152,.02),(.198,.041),(.241,.014)],8)
        # Keep the folds outside the player path, including the draped hem.
        b.box(HIT,s*w*.411,y-.06,.022,w*.157,.311,h)


def silver(f,x,y,z,w,h,swung=False):
    """Recessed silver-faced oak leaf with raised borders and bossed studs."""
    p=f.sub(x,y,z)
    p.box(OAK,0,0,0,w,.121,h,.021,c=.91)
    for s in SIDES:
        face=p.sub(a=90+s*90)
        for j in range(3):
            t=face.sub(0,-.061,(j+.5)*h/3)
            t.box(SILVER,0,0,-h*.144,w*.924,.033,h*.288,.01,c=.81)
            for k in SIDES:
                t.box(GOLD,k*w*.407,-.022,-h*.128,.041,.042,h*.256)
                t.box('Bronze',0,-.023,k*h*.12-.021,w*.828,.04,.042)
                t.round(GOLD,k*w*.32,-.043,-.038,.039,.078,7)
            v=min(w*.224,h*.091)
            t.profile('Bronze',[(0,v),(-v,0),(0,-v),(v,0)],-.043,.062)
            t.round(GOLD,0,-.083,-.095,.093,.193,10)
        face.box('Bronze',0,-.076,0,w,.043,.053)
    if swung:
        p.box('Bronze',0,0,h-.025,w+.019,.171,.037)


def settle(f,b,x,y,z,w,ang=0,n=2):
    p=f.sub(x,y,z,ang)
    a=b.sub(x,y,z,ang)
    p.box(OAK,0,0,.394,w,.653,.114,.024,c=.87)
    p.box('PalaceCarmine',0,0,.508,w-.067,.611,.11,.052,offset=True)
    for k in range(n):
        u=(k/(n-1)-.5)*(w-.312)
        p.box(OAK,u,0,.071,.119,.58,.364,.021,c=.84)
        p.box('Bronze',u,0,.054,.177,.609,.122,.009)
    a.box(HIT,0,0,0,w,.654,.593)


def keys(f):
    f.ring('Bronze',0,0,0,.146,.014,16,6)
    for j in range(4):
        r=f.sub(a=37*j)
        r.ring('DullGold',.164,0,.024,.044,.009,9,5)
        r.rod('Bronze',(.207,0,.014),(.39,0,.015),.013,n=7)
        for i in range(3):
            r.box('Bronze',.381-.026*i,.021,.004,.013,.057-i*.009,.021)


def clock(f,b):
    """Clepsydra study. A header, screen, float index, catch vessel and drain.

    The Tripeton's timepiece is textual. Its water-fed principle and the
    reconstruction here are conjectural. No link to the simulation clock.
    """
    f.box(WHITE,0,.15,.008,2.546,1.53,.252,.036,c=.9)
    f.box(RED,0,.477,.231,2.256,.677,3.211,.045,c=.87)
    f.box(GREEN,0,.46,3.304,2.477,.8,.216,.032)
    f.profile(WHITE,[(-1.304,3.452),(0,3.978),(1.304,3.452)],.499,.854)
    f.profile(GOLD,[(-.993,3.52),(0,3.875),(.993,3.52)],.061,.047)
    b.box(HIT,0,.14,.016,2.52,1.52,3.675)
    for s in SIDES:
        u=s*.985
        f.drum('Giallo',u,.083,.237,.146,3.042,12,top=.116)
        for z in (.26,3.136):f.box(WHITE,u,.083,z,.366,.363,.207,.025)
        f.rod('Bronze',(s*1.198,.373,.286),(s*1.198,.373,2.658),.043,n=9)
        f.rod('Bronze',(s*1.198,.373,2.64),(s*.411,-.134,2.788),.043,n=8)
    fascia(f,VINE,0,.044,2.936,1.726,.297)
    # Reservoir with a separate nozzle set slightly to the side of the staff.
    x,y=-.218,-.181
    f.lathe('Bronze',x,y,2.427,[(0,.084),(.056,.141),(.11,.294),
             (.339,.362),(.401,.373),(.441,.297),(.463,.236)],20)
    f.drum(GOLD,x,y,2.842,.345,.056,16)
    f.rod(GOLD,(x,y,2.498),(x,y,2.35),.038,n=9)
    f.rod('Water',(x,y,2.354),(x,y,.945),.013,n=7,end=.46)
    for j in range(6):
        f.round('Water',x-.007,y,.923+j*.083,.019,.038,6)
    # Bronze basin cut through a dark stone scupper.
    f.lathe('BoukoleonPlinth',0,y,.253,[(0,.435),(.082,.452),(.107,.316),
              (.168,.338),(.279,.254),(.46,.283),(.512,.463)],18)
    f.lathe('Bronze',0,y,.76,[(0,.365),(.067,.47),(.183,.531),
               (.21,.528),(.243,.475),(.167,.434),(.046,.297)],24)
    f.drum('Water',0,y,.896,.468,.038,24)
    for r in (.063,.122,.211):
        f.ring('GroveRainPool',x,y,.934,r,.009,16,4)
    f.rod(GOLD,(.282,y,.902),(.282,y,2.602),.021,n=8)
    f.lathe(GOLD,.282,y,.916,[(0,.112),(.052,.128),(.132,.081),(.144,.03)],12)
    f.box('Bronze',.606,.048,.949,.322,.156,1.68,.018)
    for j in range(13):
        h=.991+j*.131
        f.box(GOLD,.582,-.052,h,.236 if j%3==0 else .124,.052,.026)
        if j%3==0:f.round('Garnet',.701,-.066,h-.03,.036,.078,8)
    f.profile(GOLD,[(.263,1.665),(.263,1.825),(.606,1.746)],y,.051)
    pendant(f,-.646,-.153,2.05,.118,.864,49)


def throne(f,b):
    """Low benched seat. No mechanical lions from the Magnaura."""
    # Approach by three nested steps, with a narrow smooth collision ramp.
    for j in range(3):
        f.box((WHITE,RED,'Giallo')[j],0,j*.231,-.012,3.15-j*.29,
              3.343-j*.467,(j+1)*.147+.024,.027,c=.94)
    b.sub(a=90).profile(HIT,[(-1.68,0),(1.67,-.04),(1.67,.454),
                                  (-.965,.454),(-1.681,.083)],0,2.652)
    a=f.sub(0,.42,.457)
    a.box(OAK,0,0,.196,1.739,1.104,.341,.023)
    a.box(RED,0,0,.121,1.781,1.141,.147,.018)
    a.box(GOLD,0,0,.493,1.865,1.218,.112,.019)
    a.box('PalaceCarmine',0,-.017,.598,1.474,.981,.193,.091)
    a.box(OAK,0,.451,.549,1.675,.178,1.327,.046)
    a.box(GOLD,0,.399,.612,1.504,.154,1.267,.016)
    for mat,y,r,z in ((GOLD,.441,.831,1.796),('PalaceCarmine',.314,.693,1.774)):
        a.profile(mat,[(-r,.669),(r,.669)]+[(r*cos(j*pi/16),z+.577*r*sin(j*pi/16))
                                           for j in range(17)],y,.173)
    # Rolled silk back and a pearled arch with individually set garnets.
    fascia(a,'PalaceCarmine',0,.223,.939,1.093,1.092,2)
    a.arch(GOLD,0,.229,1.701,.578,.056,.043,n=14,rise=.314)
    for j in range(9):
        a.round('Garnet' if j%2 else 'Beryl',.594*cos(j*pi/8),.192,
                1.672+.333*sin(j*pi/8),.029,.058,7)
    for s in SIDES:
        a.box(GOLD,s*.598,.221,.815,.049,.063,.889,.012)
        for j in range(7):a.round('Ivory',s*.598,.19,.883+j*.113,.025,.049,7)
    b.box(HIT,0,.42,.41,1.956,1.208,2.232)
    for s in SIDES:
        for d in SIDES:
            x,y=s*.816,d*.483
            h=1.23 if d<0 else 2.127
            a.lathe(GOLD,x,y,0,[(0,.128),(.126,.135),(.163,.089),
                     (h-.114,.073),(h-.064,.115),(h,.108)],12)
            a.round('Garnet',x,y,h-.028,.088,.153,10)
            a.drum('Giallo',x,y,h-.029,.098,.041,n=12)
        a.box(GOLD,s*.818,0,1.087,.187,1.144,.115,.039)
        a.box(RED,s*.818,-.016,1.165,.16,.804,.107,.034)
        for i in range(3):
            a.drum('Bronze',s*.816,i*.184-.228,.594,.035,.526,8)
            a.round(GOLD,s*.816,i*.184-.228,.802,.062,.089,7)
    for j in range(13):
        a.round('Beryl' if j%2 else 'Garnet',.119*(j-6),-.613,.522,.041,.063,7)
    a.box(OAK,0,-.778,.062,.958,.437,.114,.029)
    a.box('PalaceCarmine',0,-.778,.154,.927,.431,.105,.044)
    b.box(HIT,0,-.371,.438,.947,.489,.255)


def rose_garden(p):
    """Silver-framed rose garden, a new cartoon for a recorded motif.

    The occupied bay and every flower arrangement are interpretations.
    Draw directly in tesserae over the book-matched marble panels.
    """
    def mark(layer,points,tint,mat=FIRE):
        if signedsweep(points)<0:points=points[::-1]
        p.face(mat,[(x,-.121-.0016*layer,z) for x,z in points],
               tint,[(x/.712,-z/.712) for x,z in points])
    def bud(layer,x,z,r,c,n=9):
        mark(layer,[(x+r*cos(j*TAU/n),z+r*sin(j*TAU/n)) for j in range(n)],c)
    p.box(SILVER,0,-.063,-.128,3.562,.109,2.995,.033)
    p.box(GOLD,0,-.087,-.057,3.402,.057,2.844,.011)
    mark(0,[(-1.66,0),(1.66,0),(1.66,2.731),(-1.66,2.731)],(34,75,91))
    for s in SIDES:
        for j in range(9):
            x=(j-4)*.367
            z=1.372+s*1.287
            mark(1,[(x-.13,z),(x,z+.049),(x+.13,z),(x,z-.049)],(255,235,193),SILVER)
        for j in range(7):
            x=s*1.562
            z=.369+j*.325
            mark(1,[(x-.046,z),(x,z+.112),(x+.046,z),(x,z-.112)],(255,235,199),SILVER)
    for j in range(-3,4):
        dx=(0,.483,.977,1.276)[abs(j)]*(1 if j>0 else -1)
        dz=(2.278,1.972,2.209,1.307)[abs(j)]
        bend=.321*(1 if dx>=0 else -1)
        def stem(t):
            u=sin(pi*t)
            return (dx*t+bend*u*.671,.393+(dz-.393)*t-u*.092)
        for k in range(12):
            x,z=stem(k/12)
            xx,zz=stem((k+1)/12)
            mark(2,[(x-.027,z),(x+.027,z),(xx+.023,zz),(xx-.023,zz)],(163,188,104))
        for k in range(2,9):
            x,z=stem(k/10)
            s=(-1)**(k+j)
            mark(3,[(x,z),(x+.127*s,z+.191),(x+.237*s,z+.196),(x+.14*s,z+.063)],
                 (99,174,87) if k%2 else (146,193,107))
            mark(4,[(x,z),(x+.077*s,z+.108),(x+.204*s,z+.167)],(221,217,133))
        radius=.106+.018*(j%3)
        for i in range(5):
            phase=i*TAU/5+.321*j
            x,z=dx+radius*cos(phase),dz+radius*sin(phase)
            bud(5+i,x,z,radius*.893,(152,42,49))
            bud(11+i,x,z,radius*.692,(248,92,79) if j%2 else (226,69,72))
            bud(17+i,x-.016,z+.008,radius*.385,(249,156,117))
        bud(23,dx,dz,.071,(255,226,115))
    mark(27,[(-.274,.251),(.274,.251),(.191,.408),(-.191,.408)],.92,SILVER)
    mark(28,[(-.156,.358),(.156,.358),(.461,.691),(-.461,.691)],(193,177,154),SILVER)
    mark(29,[(-.439,.626),(.439,.626),(.462,.699),(-.462,.699)],(254,234,216))

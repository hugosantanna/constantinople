"""Original hand-modelled garden pieces. Root at the soil or the pot foot.

Use the district's clay, foliage, wood and pigment maps. Solid outlines and
folded leaves work from above too. No sheet cutouts or per-leaf actors.
"""
from math import cos, pi, sin, tau

import stonework as sw
from mason import Frame, blend, circle, dim, plus, shade

PREFIX = 'FH_Garden_'
POTS = ('rose', 'iris', 'herbs')
VINES = ('grape', 'ivy')


def stem(f, line, radius, wood='Stem', colour=.9, n=5):
    for i, (a, b) in enumerate(zip(line, line[1:])):
        size = 1.-.73*i/(len(line)-1)
        f.rod(wood, a, b, radius*size, colour, n, end=1.-.73/(len(line)-1)/size)


def bowl(f, kind):
    """Three different foot rings, shoulder profiles and slip decorations."""
    if kind == 'rose':
        glaze, band, h, r = 'Amphora', 'Milk', .438, .278
        profile = [(.0,.155),(.028,.159),(.054,.147),(.119,.195),(.171,.236),
                   (.266,.265),(.324,.27),(.354,.266),(.374,.256),(.394,.257)]
    elif kind == 'iris':
        glaze, band, h, r = 'Glaze', 'Ivory', .371, .248
        profile = [(.0,.134),(.026,.14),(.038,.135),(.085,.192),(.153,.231),
                   (.209,.24),(.247,.242),(.271,.233),(.307,.207),(.327,.226)]
    else:
        glaze, band, h, r = 'Pottery', 'Paprika', .309, .244
        profile = [(.0,.162),(.018,.174),(.029,.169),(.071,.18),(.118,.209),
                   (.189,.232),(.226,.232),(.246,.226),(.265,.227)]
    well = .193 if kind=='iris' else r-.037
    profile += [(h-.032,r), (h-.007,r+.003), (h,r-.005), (h,r-.027),
                (h-.009,r-.033), (h-.034,well-.001), (h-.095,well)]
    f.lathe(glaze,0.,0.,0.,profile,32, .918,warp=.006)
    f.drum('ClayLoam',0.,0.,h-.085,well+.001,.037,32,c=.31)
    # A turned lip, a painted filet above the foot and an undulating band
    # between concentric grooves. Small deviations in the paint follow yaw.
    f.ring(band,0.,0.,h-.025,r+.001,.004,32,5,c=.9)
    z = profile[5][0]
    def radius(level):
        i=4 if level<z else 5
        z1,r1=profile[i]
        z2,r2=profile[i+1]
        return r1+(level-z1)/(z2-z1)*(r2-r1)
    for j in (-1,1):
        f.ring(band,0.,0.,z+.023*j,radius(z+.023*j),.0046,32,5,c=.812)
    for i in range(96):
        def point(j,d):
            a = j*tau/96
            u = sin(11*a+.23*sin(a*2))*.014
            return circle(0.,0.,radius(z+u+d)+.002,a,z+u+d)
        f.face(band,[point(i,-.0028),point(i+1,-.0028),point(i+1,.0028),point(i,.0028)],.926)
    for s in (-1,1):
        t = f.sub(a=0. if s>0 else 180.)
        if kind == 'rose':
            handle=[(.253,0,.226),(.307,0,.284),(.321,0,.359),(.302,0,.387),(.254,0,.386)]
        else:
            handle=[(.201,-.09,z-.003),(.266,-.086,z+.019),(.289,0,z+.03),
                    (.265,.084,z+.019),(.208,.09,z-.003)]
        for u,v in zip(handle, handle[1:]):
            t.rod(glaze,u,v,.019,.924,9)
    for j in range(11):
        t = f.sub(*circle(0.,0.,f.rng.uniform(.069,r-.073),j*2.4,h-.052))
        t.drum('ClayLoam',0,0,0,f.rng.uniform(.011,.025),.01,n=6,c=f.rng.uniform(.35,.77))
    return h-.053


def leaflet(f, length, lift, width, pulse, colour):
    """Three folded segments around a darker midrib, growing along +X."""
    vein = shade(colour)
    edge = dim(vein,.728)
    root = (0.,0.,0.)
    end = (length,0.,lift)
    mid = (length*.44,0.,lift*.56+pulse)
    for s in (-1,1):
        a = (length*.27,width*.9*s,lift*.31+pulse*.69)
        b = (length*.63,width*s,lift*.73+pulse*.51)
        f.face('VineGreen',[root,mid,a],[edge,vein,edge])
        f.face('VineGreen',[mid,b,a],[vein,edge,edge])
        f.face('VineGreen',[mid,end,b],[vein,vein,edge])


def bloom(f, colour):
    """Rounded, cupped petals inclined outwards on the cane."""
    tilt=f.rng.uniform(.42,1.08)
    c,s=cos(tilt),sin(tilt)
    def bend(x,y,z):
        return (x*c+z*s,y,-x*s+z*c)
    for j in range(12):
        outer=j<6
        a=j*tau/6+.43*(j//6)
        h=f.rng.uniform(.019,.035) if outer else .048
        radius=f.rng.uniform(.048,.061) if outer else .039
        mid=bend(*circle(0.,0.,radius*.57,a,h*.32))
        dark=dim(colour,.49 if outer else .401)
        pale=dim(colour,1.33)
        rim=[bend(0.,0.,0.)]
        for k,u in enumerate((-.84,-.63,-.35,-.06,.24,.4,.58)):
            r=radius*(.55+.43*sin(k*pi/6))
            rim.append(bend(*circle(0.,0.,r,a+u,h*(.65+.35*sin(k*pi/6)))))
        for i,(p,q) in enumerate(zip(rim,rim[1:]+rim[:1])):
            f.face('Linen',[mid,p,q],[colour,dark if i==0 else pale,dark if i==7 else pale])
    for j in range(6):
        f.rod('Saffron',bend(0.,0.,.001),bend(*circle(0.,0.,.009,j*1.05,.034)),.0034,n=4)


def rose(f):
    # Crown shoots and shorter peripheral shoots, with open flowers and buds.
    for i in range(11):
        r = f.rng
        a = i*137.51+r.uniform(-8.,8.)
        g = f.sub(a=a)
        h = r.uniform(.53,.795) if i<4 else r.uniform(.3,.572)
        reach = r.uniform(.03,.192) if i<4 else r.uniform(.24,.35)
        line = [(.052,0.,0.),(.117,-.021,h*.33),
                (reach*.78,.017,h*.71), (reach,.035,h)]
        stem(g,line,.0075,'Bark',.82,6)
        pairs=((1,.02),(1,.3),(1,.58),(2,.02),(2,.3),(2,.58),(0,.36),(0,.72))
        for j,(k,fraction) in enumerate(pairs):
            u = blend(line[k],line[k+1],fraction)
            t = g.sub(*u,(-1)**j*r.uniform(41.,94.))
            end=(.067,0.,.03)
            t.rod('Stem',(0.,0.,0.),end,.0022,n=3)
            shade0 = (85+r.randint(13,67),r.randint(143,218),r.randint(129,217))
            for turn in (-59,0,59):
                b=t.sub(*(end if turn==0 else (.033,0.,.015)),a=turn)
                leaflet(b,.063 if turn else .071,r.uniform(-.014,.031),.024,.014,shade0)
        t=g.sub(*line[-1],r.uniform(0.,60.),r.uniform(.76,1.19))
        t.drum('VineGreen',0.,0.,-.018,.011,.024,n=6,top=.015)
        if i in (3,6,9):
            t.round('Linen',0.,0.,.002,.018,.043,n=8,c=(221,45,61))
        else:
            bloom(t,r.choice(((255,65,82,255),(238,114,121,255),(232,28,51,255))))


def iris(f):
    for j in range(33):
        r=f.rng
        a = f.sub(a=j*137.+r.uniform(-17.,17.))
        length,reach = r.uniform(.29,.571),r.uniform(.083,.394)
        vein = (r.randrange(81,151),r.randrange(143,223),r.randrange(190,254),255)
        # Fan of glaucous sword leaves. The tips lean out, the bases overlap.
        path=[(.056,0.,0.),(.089,0.,length*.34),
              (reach*.59,.018,length*.81),(reach,.027,length)]
        for s in (-1,1):
            pts=[plus(pt,offset) for pt,offset in zip(path,((0.,s*.011,0.),
                  (-.007,.026*s,0.),(-.009,.017*s,.005),(0.,0.,0.)))]
            for i in range(3):
                a.face('VineGreen',[path[i],pts[i],pts[i+1],path[i+1]],
                       [vein,dim(vein,.6),dim(vein,.77),vein])
    for i in range(6):
        a=f.sub(a=60.*i+19.)
        line=[(.03,0.,0.),(.11,.023,.293),(.14,.034,.48),
              (a.rng.uniform(.125,.207),0.,a.rng.uniform(.507,.724))]
        stem(a,line,.009,'VineGreen',.721)
        g=a.sub(*line[-1],a=i*106.)
        g.drum('VineGreen',0,0,-.042,.011,.05,6,top=.016)
        purple=(108,78,251,255) if i%3 else (158,144,245,255)
        for j in range(3):
            t=g.sub(a=120.*j)
            # Upright standards, falls curving back and a golden beard.
            t.face('Linen',[(0.,0.,0.),(.031,-.021,.046),(.027,.0,.092),
                             (.029,.02,.049)],purple)
            t.face('Linen',[(.031,-.021,.046),(.048,-.019,.083),(.037,.0,.097),
                             (.017,.014,.087),(.029,.02,.049)],dim(purple,.79))
            t.face('Linen',[(0.,0.,0.),(.052,-.026,.025),(.057,.023,.022)],purple)
            t.face('Linen',[(.052,-.026,.025),(.077,-.024,-.01),
                             (.068,.002,-.03),(.075,.028,-.016),(.057,.023,.022)],dim(purple,.74))
            t.rod('Saffron',(0.,0.,.003),(.054,0.,.027),.005,n=4)


def herbs(f):
    for j in range(18):
        g = f.sub(a=j*137.38)
        r=g.rng
        h = r.uniform(.279,.441)
        reach = r.uniform(.09,.312)
        line = [(.057,0.,0.),(.148,.031,h*.48),(reach,.047,h)]
        stem(g,line,.0054,'VineGreen',.58)
        for k in range(5):
            i = int(k>=2)
            start=blend(line[i],line[i+1],(.24+.33*k) if not i else .075+(k-2)*.29)
            for s in (-1,1):
                t=g.sub(*start,a=74*s+83*k)
                leaflet(t,.084,r.uniform(.0,.041),.021,.023,
                        (r.randrange(108,179),r.randrange(141,217),r.randrange(171,255)))
        if j%3:
            t=g.sub(*line[-1])
            for i in range(5):
                t.round('Linen',.01*cos(i*2.4),.01*sin(i*2.4),-.018+.008*i,.011,
                        .015,n=5,c=(217,155,198))


def lobed_leaf(f, dark):
    """A toothed outline folded into five lobes. Local face looks along +Y."""
    if dark:
        edge=[(.023,-.003),(.091,-.024),(.057,-.046),(.077,-.103),
              (.032,-.091),(.0,-.169)]
        colour=(73,110,165,255)
    else:
        edge=[(.025,.006),(.072,.005),(.067,-.014),(.097,-.025),(.064,-.043),
              (.102,-.068),(.088,-.07),(.085,-.101),(.035,-.091),
              (.038,-.118),(.023,-.117),(.0,-.157)]
        colour=(126,171,132,255)
    colour=dim(colour,f.rng.uniform(.49,1.26))
    root=(0.,0.,0.)
    roll=f.rng.uniform(-.99,.99)
    def turn(x,y,z):
        return x*cos(roll)-z*sin(roll),y,x*sin(roll)+z*cos(roll)
    core=turn(0.,.007,-.064)
    # Alpha weights are used by the world-space wind function. Keep the
    # petiole stationary and give the farthest lobes about a centimetre.
    def tint(pt,tone):
        return (*tone[:3],min(32,round(172*(pt[0]**2+pt[2]**2)**.5)))
    for s in (-1,1):
        surround=[root]+[turn(s*x,.19*x-.18*z+f.rng.uniform(-.009,.006),z) for x,z in edge]
        for a,b in zip(surround,surround[1:]):
            f.face('ManganaVine',[core,a,b],[tint(core,dim(colour,.69)),tint(a,colour),tint(b,colour)])
        for j in (2,4 if dark else 8):
            x,y,z=surround[j]
            points=[turn(0.,.008,-.068),turn(.0,.008,-.06),(.91*x,.91*y+.003,.91*z-.005)]
            f.face('ManganaVine',points,[tint(v,dim(colour,1.36)) for v in points])


def grapes(t):
    """Compact green fruit on spurs between the shoots."""
    t.rod('Stem',(0.,0.,0.),(.008,.044,-.113),.005,n=4)
    for j,n in enumerate((5,8,7,5,3,1)):
        for i in range(n):
            a = tau*(i+.471*j)/n
            r = n*.004
            x,y,z = circle(.009,.052,r,a,-.051-.023*j+t.rng.uniform(-.007,.007))
            t.round('VineGreen',x,y,z,.015,.031,n=5,
                    c=(t.rng.randrange(189,249),t.rng.randrange(147,219),99))


def trellis(t):
    # A low clay trough with a real interior and an irregular split-wood frame.
    for s in (-1,1):
        t.beam('Cedar',(.819*s,.061,.0),(.864*s,.054,2.894),.052,.056,c=.72)
        t.box('Pottery',.341*s,.214,0.,.042,.391,.282,.008,c=.72,chip=.63)
    for y in (.029,.392):
        t.box('Pottery',0.,y,.0,.686,.041,.263,.008,c=.736)
        t.box('Amphora',0.,y,.227,.71,.05,.048,.012,c=.82)
    t.slab('ClayLoam',0.,.213,.207,.658,.352,.197,.003,c=.4)
    for i in range(6):
        z=.484+.431*i
        t.beam('Wood',(-.923,.099,z),(.939,.103,z+.047*sin(i)),.034,.033,c=.83)
        for s in (-1,1):
            x=s*(.819+.045*z/2.894)
            for j in (-1,1):
                t.rod('Rope',(x+j*.039,.044,z+.049),(x-j*.039,.131,z-.043),
                      .006,.844,4)
            if i%2:
                t.beam('Iron',(x,-.078,z),(x,.136,z),.012,.012)


def climber(f, ivy):
    """A woody trunk with bending arms and a denser sunlit canopy at the top."""
    rng=f.rng
    if not ivy:
        trellis(f)
    start = -.003 if ivy else .153
    y = .054 if ivy else .149
    x = -.235 if ivy else .021
    trunk=[(x,y,start), (x-.045,y+.016,.56), (x+.028,y+.014,1.02),
           (x+.096,y,1.49), (x+.056,y+.017,1.93),
           (x+.117,y+.014,2.393), (x+.219,y,2.72)]
    if ivy:
        trunk=[(.337,y,start),(.146,y,.47),(-.231,y+.009,.794),
               (-.353,y+.012,1.23),(.026,y+.01,1.592),
               (.29,y,2.218),(.458,y,2.759)]
    stem(f,trunk,.025 if not ivy else .018,n=8)
    for i in range(1,7):
        for s in (-1,1):
            if ivy and (i,s) in ((1,1),(4,-1)):
                continue
            x0,y0,z0=trunk[i]
            if ivy:
                stem(f,[trunk[i],(x0+.03*s,-.039,z0+.117)],.008)
            direction = s*rng.uniform(.47,.892)
            height = rng.uniform(-.245,.334) if i<6 else rng.uniform(-.452,.012)
            if ivy:
                direction=s*rng.uniform(.61,.891)
                height=(((.401,.12),(-.287,.688),(.82,-.681),
                        (.294,.933),(.216,-.82),(-.568,-.334))[i-1][int(s>0)])
            if s<0 and i==1 and not ivy:
                direction=-.403
            limb=[trunk[i]]
            count=5+int(abs(x0-direction)*5.)
            for j in range(count):
                k=(j+1)/count
                dx=x0+(direction-x0)*k
                dz=z0+k*height+sin(k*pi)*(rng.uniform(.042,.19) if ivy else .131)
                dz=min(2.87,max(.412,dz))
                dy=y+.015*sin(k*4.7)
                limb.append((dx,dy,dz))
                tx = dx+rng.uniform(-.075,.075)
                ty = dy+rng.uniform(.033,.105)
                tz = min(2.92,dz+(-1)**j*rng.uniform(.077,.181))
                p=f.sub(tx,ty,tz,rng.uniform(-27,27),rng.uniform(.65,1.38))
                f.rod('Stem',limb[-1],(tx,ty,tz),.0042,.85,n=4)
                lobed_leaf(p,ivy)
                if i>=4 or j%3==1 or ivy:
                    q = f.sub(dx,dy+.03,dz,rng.uniform(-31,31),rng.uniform(.54,1.08))
                    f.rod('Stem',limb[-1],(dx,dy+.03,dz),.0041,n=4)
                    lobed_leaf(q,ivy)
                if not ivy and i>=3 and s*(-1)**i==1 and j==3:
                    grapes(f.sub(*limb[-1]))
            stem(f,limb,.0085,n=5)


def mesh(kind):
    key=PREFIX+kind
    if key in sw.mesh_records:
        return key
    f=Frame(sw.Piece(key,df=False,nanite=False))
    if kind in POTS:
        h=bowl(f,kind)
        {'rose':rose, 'iris':iris, 'herbs':herbs}[kind](f.sub(z=h))
    elif kind in VINES:
        climber(f,kind=='ivy')
    else:
        raise ValueError(kind)
    return f.mesh.save(False)

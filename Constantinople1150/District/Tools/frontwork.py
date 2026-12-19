"""Joinery, cloth, ceramics and basketry for housefronts.py. All parts
are modelled at their mounting plane in metres. No copied art or lettering.
"""
from math import cos, sin, pi, tau
from openings import tile


def bearer(p, style):
    # Ledger and street beam. The side arms are tenoned into the wall,
    # beyond the clear width of the existing doorway and its arch.
    p.box('Wood', 0, .034, 2.851, 2.318, .186, .133, .012, c=.71, grain=1)
    p.box('Cedar', 0, .891, 2.581, 2.384, .127, .129, .012, c=.79, grain=1)
    for s in (-1, 1):
        a = p.sub(x=1.052*s)
        a.box('Wood', 0, .085, 2.102, .133, .205, .848, .012, c=.66, grain=3)
        a.box('Cedar', 0, .434, 2.467, .134, 1.169, .119, .011, c=.81, grain=2)
        if style == 'console':
            # Stepped cheek with a hollow cut at the foot.
            curve = [(.204 + .513*(1-cos(t*pi/16)), 2.147 + .327*sin(t*pi/16)) for t in range(9)]
            a.sub(a=90).profile('Cedar', [(.096, 2.147), *curve, (.096, 2.474)], 0, .108, .78)
            for j in range(3):
                a.box('Pine', 0, .117, 2.092+j*.048, .193-j*.016, .257-j*.018, .046, .006, c=.84)
            a.box('Cedar', 0, .954, 2.448, .18, .098, .146, .012, c=.73)
        else:
            a.beam('Wood', (0, .102, 2.158), (0, .822, 2.522), .099, .10, c=.745)
            if style == 'fork':
                a.beam('Pine', (0, .434, 2.316), (0, .272, 2.501), .082, .088, c=.84)
                a.box('Iron', 0, .759, 2.458, .146, .042, .134, .004, c=.76)
        for y, z in ((.13, 2.174), (.153, 2.52), (.782, 2.531)):
            a.rod('Pine', (-.079, y, z), (.079, y, z), .017, n=8, c=.91)
        a.rod('Iron', (0, .918, 2.646), (0, .98, 2.646), .018, n=8, c=.61)
    for i in range(-2, 3):
        x = i*.51
        p.beam('Cedar', (x, -.034, 3.015), (x, 1.052, 2.654), .074, .079, c=.73+.073*cos(4*i))


def edge(p, style):
    p.box('Wood', 0, 1.049, 2.566, 2.424, .065, .123, .009, grain=1, c=.72)
    if style == 'steps':
        for j in range(-7, 8):
            x = j * .157
            p.profile('Cedar', [(x-.067, 2.575), (x-.067, 2.522), (x-.034, 2.522),
                                (x-.034, 2.491), (x+.034, 2.491), (x+.034, 2.522),
                                (x+.067, 2.522), (x+.067, 2.575)], 1.05, .048, .75+.084*cos(j))
        p.box('Pine', 0, 1.076, 2.556, 2.436, .038, .038, .005, grain=1, c=.94)
    if style == 'lozenges':
        for z in (2.576, 2.663):
            p.box('Pine', 0, 1.081, z, 2.412, .012, .012, grain=1, c=.95)
        for j in range(-6, 7):
            x = j*.177
            p.profile('Ochre' if j%2 else 'Reddle', [(x-.067, 2.627), (x, 2.667),
                       (x+.067, 2.627), (x, 2.586)], 1.082, .006, .84)
    for j in range(-2, 3):
        p.rod('Iron', (j*.51, 1.076, 2.627), (j*.51, 1.094, 2.627), .015, n=7, c=.61)


def roof(y):
    return 3.059 - .332*y


def cover(p, style):
    if style in ('tiles', 'boards'):
        for j in range(-6, 7):
            x = .19*j
            p.beam('Pine' if j%3 else 'Cedar', (x, -.018, roof(-.018)), (x, 1.11, roof(1.11)),
                   .188, .049, c=p.rng.uniform(.69, .95), uvseed=p.rng.random())
        if style == 'tiles':
            for j in range(-6, 7):
                for i in range(2):
                    y = 1.17 - .557*i
                    t = y-.633
                    dz = .024 + .019*i
                    tile(p, (j*.192, y, roof(y)+dz), (j*.192, t, roof(t)+dz),
                         .081, p.rng.uniform(.701, .994), 6)
        else:
            for j in range(-6, 6):
                x = (j+.5)*.19
                p.beam('Wood', (x, -.01, roof(-.01)+.031), (x, 1.121, roof(1.121)+.031),
                       .046, .028, c=.71+.09*cos(j))
    elif style == 'reed':
        for i in range(41):
            y = .012 + i*.027
            a, b = (1.196 + p.rng.uniform(0, .058) for _ in range(2))
            p.rod('Ware_Straw', (-a, y, roof(y)), (b, y, roof(y)), .014,
                  c=p.rng.uniform(.59, .98), n=5, end=.93)
        for j in range(-2, 3):
            x = j*.51
            p.rod('Rope', (x, -.02, roof(-.02)+.014), (x, 1.1, roof(1.1)+.014), .009, n=6)
            p.rod('Rope', (x, 1.1, roof(1.1)+.014), (x, 1.055, 2.626), .009, n=6)
        p.rod('Wood', (-1.247, 1.064, 2.65), (1.247, 1.064, 2.65), .035, n=9)
    else:
        # Five sewn panels. Sag between the five rafters, with two short
        # cantilevers at the sides. A turned-down hem has a woven border.
        dye = {'indigo':'Indigo', 'madder':'DyerRed', 'flax':'Flax'}[style]
        def cloth(x, y):
            return roof(y) - .049*sin(pi*x/.51)**2*sin(pi*y/1.1) + .006*cos(41*x+2*y)
        def hem(x, t):
            return (x, 1.107 + .022*t*sin(x*17) + .022*t, cloth(x, 1.107) -
                    t*(.15+.057*cos(tau*x/.51)+.017*cos(35*x)))
        for i in range(48):
            l, r = (j*.051 for j in (i-24, i-23))
            m = 'MilkCloth' if i%10 in (3, 5) else dye
            for j in range(7):
                a, b = (v*1.107/7 for v in (j, j+1))
                pts = [(x,y,cloth(x,y)) for x,y in ((l,a),(r,a),(r,b),(l,b))]
                fabric(p, m, pts, .89)
            for a,b,mat in ((0.,.73,m), (.73,.84,'MilkCloth'), (.84,1.,dye)):
                fabric(p, mat, [hem(l,a),hem(r,a),hem(r,b),hem(l,b)], .94)
        p.rod('Cedar', (-1.245, 1.064, 2.653), (1.245, 1.064, 2.653), .034, n=9)


def fabric(p, material, pts, tone):
    # These are opaque materials, so give the reverse its own outward face.
    p.face(material, pts, tone)
    p.face(material, pts[::-1], tone*.82)


def shade(p, style):
    # At the window head. Stand off from the stone cap and the wooden lintel.
    for x in (-.464, .464):
        p.box('Wood', x, .10, .135, .051, .302, .067, .006, grain=2, c=.74)
        p.rod('Iron', (x, .221, .145), (x, .221, .088), .019, n=7, c=.64)
    p.rod('Cedar', (-.537,.222,.092), (.537,.222,.092), .036, n=10, c=.76)
    if style == 'flax':
        p.rod('Flax', (-.411,.224,.095), (.411,.224,.095), .073, n=15, c=.86)
        for j in range(16):
            def at(i, t):
                x = (i-8)*.05
                return x, .289+.013*sin(i*1.4)+.019*t, .106 - t*(.279+.065*cos(6*x)-.115*x)
            for a, b, mat in ((0.,.79,'Flax'),(.79,.88,'Mulberry'),(.88,1.,'Flax')):
                fabric(p, mat, [at(j,a),at(j+1,a),at(j+1,b),at(j,b)], .83)
    else:
        n,step = (17,.026) if style == 'reed' else (5,.072)
        for i in range(n):
            z = .056 - step*i
            if style == 'reed':
                p.rod('Ware_Straw', (-.422,.232,z), (.424,.232,z), .013,
                      n=5, c=p.rng.uniform(.66,.93))
            else:
                p.box('Cedar' if i%2 else 'Wood', 0,.229,z-.052,.851,.037,.061,.005,c=.84,grain=1)
        for x in (-.32,.32):
            p.rod('Rope',(x,.253,.114),(x,.253,z-.041),.009,n=6,c=.8)
        p.rod('Wood',(-.442,.231,z-.038),(.442,.231,z-.038),.028,n=7,c=.77)


def hoop(p, material, pos, rx, rz, thickness, count=18, twist=0.):
    """Upright loop with a small lay in depth for hanging fibre."""
    x, y, z = pos
    def point(i):
        t = tau*i/count
        return (x + rx*cos(t), y + twist*sin(3*t), z + rz*sin(t))
    for i in range(count):
        p.rod(material, point(i), point(i+1), thickness, n=6, c=.86+.06*sin(i))


def jug(p, x, scale, clay):
    a = p.sub(x,.125,.0, k=scale)
    a.lathe(clay, 0,0,0, [(0,.06),(.014,.066),(.041,.08),(.116,.103),(.166,.096),
            (.209,.056),(.245,.043),(.299,.046),(.304,.055),(.316,.052),
            (.316,.04),(.294,.036),(.213,.039),(.185,.065),(.158,.002)], 16, c=.89, warp=.017)
    a.ring('CreamSlip',0,0,.184,.081,.006,16,5,c=.8)
    curve = [(.04,.272),(.08,.282),(.117,.267),(.128,.213),(.121,.168),(.094,.131)]
    for (x,z),(u,v) in zip(curve,curve[1:]):
        a.rod(clay,(x,0,z),(u,0,v),.014,n=7,c=.8)


def work(p, style):
    if style in ('pitchers','bowls','grain','basket'):
        p.box('Cedar',0,.113,-.048,.664,.261,.048,.006,c=.73,grain=1)
        for x in (-.255,.255):
            p.box('Wood',x,.028,-.231,.058,.089,.206,.005,c=.68,grain=3)
            p.beam('Wood',(x,.035,-.214),(x,.203,-.036),.048,.049,c=.74)
            p.rod('Iron',(x,.034,-.075),(x,.081,-.075),.011,n=6,c=.63)
        if style == 'pitchers':
            for i,(x,scale) in enumerate(((-.209,.79),(-.014,.983),(.203,.842))):
                jug(p,x,scale,'Ware_ClayPale' if i==1 else 'Ware_Clay')
        elif style == 'bowls':
            jug(p,-.186,1.074,'Ware_Clay')
            for i in range(3):
                a = p.sub(.137,.127,.038*i)
                a.lathe('CreamSlip' if i!=1 else 'Glaze', 0,0,0, [(0,.048),(.013,.049),
                        (.037,.082),(.086,.116),(.094,.115),(.095,.105),(.046,.071),
                        (.024,.038),(.023,.002)],18,c=.91)
                a.ring('Glaze' if i!=1 else 'CreamSlip',0,0,.089,.115,.0045,18,5,c=.83)
        else:
            for i,x in enumerate((-.152,.146)):
                a=p.sub(x,.125,0,k=1 if i else .834)
                a.lathe('Ware_Wicker',0,0,0,[(0,.083),(.024,.088),(.151,.118),
                        (.173,.116),(.171,.104),(.041,.081),(.032,.002)],16,c=.86)
                for z,r in ((.02,.088),(.147,.116),(.17,.114)):
                    a.ring('Ware_Straw',0,0,z,r,.009,16,5,c=.79)
                if style=='grain':
                    a.round('Grain',0,0,.141,.104,.055,n=10,c=.82)
                else:
                    hoop(a,'Ware_Straw',(0,0,.181),.104,.127,.012,16)
    else:
        p.box('Wood',0,.032,.553,.653,.103,.098,.009,c=.736,grain=1)
        count = 2 if style=='coil' else 3
        for j in range(count):
            x=(j-(count-1)/2)*.591/count
            p.rod('Pine',(x,.039,.598),(x,.212,.635),.019,n=8,c=.92)
            p.rod('Iron',(x,.191,.611),(x,.191,.672),.008,n=6,c=.68)
            length = .44 + .106*cos(j*3.52)
            if style == 'braids':
                p.rod('Rope',(x,.129,.635),(x,.129,.617-length),.011,n=6,c=.73)
                for i in range(8):
                    dx,dy = .039*cos(i*2.4),.039*sin(i*2.4)
                    z = .519 - (length-.117)*i/8
                    a=p.sub(x+dx,.128+dy,z)
                    a.lathe('Wheat' if i%4 else 'DryRose',0,0,0,[(-.039,.009),(-.026,.033),
                            (0,.038),(.034,.021),(.061,.007)],9,c=.84+.105*sin(i),warp=.061)
                    a.rod('Ware_Straw',(0,0,.046),(-dx,-dy,.089),.006,n=5,c=.75)
            else:
                mat = {'skeins':('Mulberry','Saffron','Indigo'), 'wool':('Flax','MilkCloth','DryRose'),
                       'coil':('Rope','Ware_Straw')}[style][j]
                r=.106 if style=='coil' else .058
                for i in range(3):
                    hoop(p,mat,(x,.099+i*.034,.645-length*.5),r-.004*i,length*.5+.007*i,
                         .017,16,.008)
                if style!='coil':
                    for dz in (.09,length-.101):
                        p.ring('Rope',x,.135,.645-dz,.073,.008,n=13,sides=5,c=.72)

"""Reclining seats, ceramic service, raised gold bowls and the wine station.

All dimensions are in the local frame of the table before scaling. Service
is still being laid. Some covers have arrived and some seats remain wrapped.
"""
from math import sin, cos, pi, radians, tau

from mason import Frame
from palace_banquet import (BAYS, SERVING, TIMBER, GOLD, METAL, DRAPE,
                            _hall, _model, _rosette)


def _cushion(f, cloth, edge):
    """Stuffed pillow with drawn-in ends, button, seams and loose cord."""
    rows = []
    for i in range(9):
        u = i/4.-1.
        row = []
        for j in range(11):
            v = j/5.-1.
            x = .39*v*(1.-.09*u*u)
            y = .223*u*(1.-.134*v*v)+.024*cos(v*pi)
            loft = ((1.-u*u)*(1.-v*v))**.51
            h = .086+.149*loft-.039*(1.-v*v)**6*(1.-u*u)**6
            row.append((x,y,h+.018*sin(2*pi*v+u)))
        rows.append(row)
    for i in range(8):
        for j in range(10):
            mesh = (rows[i][j],rows[i][j+1],rows[i+1][j+1],rows[i+1][j])
            f.face(cloth, mesh, uv=[(x/.574,y/.517) for x,y,_ in mesh])
    loop = rows[0][:-1]+[r[-1] for r in rows[:-1]]+rows[-1][:0:-1]+[r[0] for r in rows[:0:-1]]
    for pt, nxt in zip(loop,loop[1:]+loop[:1]):
        x,y,z = pt
        X,Y,Z = nxt
        edge0, edge1 = (x*1.017,y*1.017,z-.017), (X*1.017,Y*1.017,Z-.017)
        f.face(edge, [edge0,edge1,nxt,pt])
        f.face(cloth, [(x*.877,y*.881,-.008),(X*.877,Y*.881,-.008),edge1,edge0], c=.772)
    f.drum(edge, 0.,0.,.195,.022,.012,n=8)
    for s in (-1.,1.):
        f.rod(edge, (.345*s,-.18,.091),(.384*s,-.207,.037),.009,n=5)
        f.drum(edge, .384*s,-.207,.009,.018,.041,n=6,top=.008)


def _seating(p, index):
    # Four pillow groups, each with its own pose on the curved seat.
    textiles = ('Samite0','Samite2','Indigo','MilkCloth')
    positions = ((39, 99, 151),(19, 68, 126),(46, 133),(64, 110, 161))[index]
    for j,deg in enumerate(positions):
        a = deg*pi/180
        f = p.sub(1.662*cos(a),1.662*sin(a),.615,deg-91+3*((j+index)%3))
        _cushion(f, textiles[(j+index)%4], 'DullGold' if j!=2 else 'PalaceBraid')
    # Bright piping and nails along the low timber fascia.
    p.lathe('DullGold',0.,0.,0.,[(.427,1.314),(.402,1.315)],n=18,caps=False,span=180.)
    for k in range(9):
        a = (k+.5)*pi/9
        f = p.sub(1.347*cos(a),1.347*sin(a),.213,k*20.-80.)
        f.rod(METAL,(0.,.004,0.),(0.,-.032,0.),.041,n=7)


def _cloth(f, purple=False, span=.378):
    """Runner following the marble rim and falling free in front."""
    m = 'PalaceCarmine' if purple else 'MilkCloth'
    color = (141,82,185) if purple else (255,255,244)
    def edge(i,j):
        u = i/8.-1.
        x = span*u
        r = (.996**2-x*x)**.5
        # Edges return round the front lip instead of passing through it.
        ridge = .013*(1.-u*u)*sin(3.*pi*u+.7)
        v = (0.,.115,.69,.939,.97,1.,1.033,1.235,1.42,1.447,1.516)[j]
        if j<=4:
            y, h = .866*r-v*1.896*r, .652+.19*ridge
        else:
            q = (v-1.)/.516
            y = -r-.017-ridge*(1.+q)+.024*q*sin(4.*pi*u+.9)-.029*q
            h = .633-.435*q-.031*q*cos(pi*u+.2)
        return (x,y,h),(.5+.5*u,v*1.48)
    for i in range(16):
        for j in range(10):
            a = [edge(k,h) for k,h in ((i,j),(i,j+1),(i+1,j+1),(i+1,j))]
            material = 'PalaceBraid' if j==8 or i in (0,15) else m
            f.face(material,[v[0] for v in a], color if material==m else .92,
                   uv=[v[1] for v in a])
        t = edge(i,10)[0]
        f.rod('DullGold' if purple else 'MilkCloth',t,
              (t[0]+.007,t[1]+.017,t[2]-.047-.014*cos(2.66*i)),.006,n=4)


def _dish(f):
    """24.4 cm bird dish. Use the project's public-domain, unwrapped field."""
    f.lathe('Earthenware',0.,0.,0.,[(0.,.041),(.009,.044),(.021,.079),
            (.041,.112),(.052,.122),(.054,.118)],n=18,caps=False,warp=.006)
    f.lathe('HoneyDip',0.,0.,0.,[(.047,.119),(.053,.123),(.054,.117)],n=18,caps=False)
    # Uninterrupted polar UVs keep the falcon upright across the foot.
    def at(i,j):
        a = i*tau/18
        r,h = ((0.,.014),(.49,.019),(.81,.036),(.954,.054))[j]
        x, y = r*cos(a), r*sin(a)
        return (.122*x,.122*y,h),(.507+.441*x,.503-.447*y)
    for j in range(3):
        for i in range(18):
            q = [at(i,j),at(i,j+1),at(i+1,j+1)]
            if j:
                q.append(at(i+1,j))
            f.face('SlipwareBird', [e[0] for e in q], uv=[e[1] for e in q])


def _cup(f, full, metal='PalaceSilver'):
    f.lathe(metal,0.,0.,0.,[(0.,.043),(.009,.048),(.033,.021),
            (.069,.019),(.094,.055),(.146,.074),(.15,.069),(.105,.05),(.091,.027)],n=11)
    f.lathe(GOLD,0.,0.,0.,[(.137,.072),(.151,.075)],n=11,caps=False)
    if full:
        f.drum('GeorgeWine',0.,0.,.125,.066,.005,n=11,c=.94)


def _ewer(f, material):
    # Raised foot, pinched lip, high strap handle returning to the shoulder.
    f.lathe(material,0.,0.,0.,[(0.,.081),(.017,.097),(.067,.075),(.131,.136),
            (.216,.154),(.287,.134),(.354,.064),(.442,.047),(.491,.064),
            (.496,.053),(.433,.038),(.376,.046)],n=18,warp=.013)
    f.drum('GeorgeWine',0.,0.,.411,.041,.006,n=15,c=.68)
    for z,r in ((.018,.096),(.217,.155),(.237,.153),(.397,.056),(.476,.061)):
        f.ring(GOLD,0.,0.,z,r,.006,n=14,sides=4)
    strap = [(-.046,0.,.438),(-.139,0.,.476),(-.194,0.,.433),
             (-.203,0.,.368),(-.175,0.,.311),(-.128,0.,.28)]
    for a,b in zip(strap,strap[1:]):
        f.rod(material,a,b,.017,n=7)
    for s in (-1,1):
        f.face('Giallo', [(.054,.026*s,.481),(.111,0.,.495),(.068,0.,.462)])
    f.rod(GOLD,(.055,0.,.46),(.11,0.,.49),.012,n=7)


def _loaf(p):
    p.lathe('HotCrust',0.,0.,0.,[(0.,.083),(.025,.111),(.055,.092),
            (.069,.048),(.074,0.)],n=13,warp=.065)
    for i in range(3):
        y = .033*(i-1)
        p.beam('Grain',(-.044,y-.016,.068),(.042,y+.021,.068),.009,.011)


def _setting(p, index):
    turn = (0.,31.,-49.)[index]
    _cloth(p.sub(y=.109, a=turn), index==1)

    def on_top(x, y, a=0., scale=1.):
        # Rest the feet on the highest of stone, gold inset or turned cloth.
        angle = radians(turn)
        u = x*cos(angle)+(y-.109)*sin(angle)
        v = (y-.109)*cos(angle)-x*sin(angle)
        z = .645 if x*x+(y-.109)**2 < .488**2 else .637
        if abs(u)<.378 and v<.866*(.996**2-u*u)**.5:
            z = .652+.00247*(1.-(u/.378)**2)*sin(3.*pi*u/.378+.7)
        return p.sub(x, y, z, a, scale)

    # A glazed pouring vessel, fruit or bread, and bowls at different
    # stages of laying. No modern matching place settings.
    _ewer(on_top(*((.051,.214),(.283,-.128),(-.19,.193))[index],
                 (-22.,-99.,48.)[index]), ('Glaze',METAL,'CreamSlip')[index])
    for i in range((3,2,1)[index]):
        a = (.167+i*.332-index*.051)*pi
        x,y = .708*cos(a),.109+.723*sin(a)
        _dish(on_top(x,y,180.*a/pi-90.))
        _cup(on_top(x+.203*sin(a)-.036*cos(a),y-.203*cos(a)-.036*sin(a)),i==0)
    if index!=2:
        _loaf(on_top(-.369,-.014,27.))
        _loaf(on_top(-.541,-.121,-36.,.87))
    else:
        for k in range(3):
            p.box('MilkCloth',.368,.431,.639+k*.032,.316,.248,.035,.012,c=.94-k*.04)
    _cup(on_top(.414,.242), False, 'Bronze')


def _wrapped(p):
    """There is still a cover tied over this table."""
    for j in range(28):
        def corner(i,k):
            a = i*tau/28
            r, h = ((.002,.658),(.989,.658),(1.029,.579),
                    (1.014,.439),(1.03,.216+.042*cos(6*a)))[k]
            r += (.025*sin(11*a+.7)+.021*sin(9*a))*(k/4.)**2
            return r*cos(a),.109+r*sin(a),h
        for k in range(4):
            p.face('Linen' if k<2 or k==3 else 'Flatweave0',
                   [corner(j,k),corner(j,k+1),corner(j+1,k+1),corner(j+1,k)],c=.783)
    p.ring('Rope',0.,.109,.451,1.021,.011,n=28,sides=4)

def _fruit(f):
    """Low piled apples and a few dark clusters within a raised rim."""
    f.drum('VineGreen',0.,0.,.253,.407,.032,n=17)
    for j in range(3):
        n = (13,8,3)[j]
        for i in range(n):
            a = tau*i/n+j*.573
            r = (.315,.197,.079)[j]
            x,y = r*cos(a),r*sin(a)
            z = .246+.081*j+.026*sin(i*4.)
            f.round('Apples' if i%3 else 'Saffron',x,y,z,.077,.145,8,c=.69+.09*(i%4))
            f.rod('Walnut',(x,y,z+.125),(x+.013,y-.005,z+.166),.006,n=4)
    for h in (-.81, 1.521, 3.122):
        t = f.sub(.276*cos(h),.276*sin(h),.356,a=h*180/pi)
        for i in range(4):
            for j in range(4-i):
                t.round('Grape',.043*i,.052*(j-.5*(3-i)),.041-.028*i+.011*(j%2),
                        .031,.065,6,c=.753+.067*j)
        t.rod('Olive',(.062,.017,.115),(-.076,.009,.119),.008,n=4)


def _bowl(t, filled):
    # Handles project far enough to take a lifting ring. The heavy dishes
    # are on their supports. Nobody is suspended under a load.
    t.lathe(GOLD,0.,0.,0.,[(0.,.263),(.047,.279),(.078,.198),(.11,.224),
            (.163,.325),(.229,.416),(.314,.482),(.343,.481),(.35,.452),
            (.319,.438),(.25,.386),(.181,.287),(.151,.213)],n=24)
    for z,r in ((.05,.265),(.304,.479)):
        t.ring('Bronze',0.,0.,z,r,.009,n=24,sides=5)
    for k in range(18):
        f = t.sub(a=k*20.)
        f.face('Bronze',[(.361,-.042,.182),(.459,0.,.278),(.361,.042,.182)])
    for i in range(3):
        f = t.sub(a=120.*i+30.)
        for s in (-1,1):
            f.rod(GOLD,(.126*s,.366,.209),(.126*s,.506,.394),.028,n=7)
        f.arch(GOLD,0.,.506,.394,.104,.059,.046,n=11)
    if filled:
        _fruit(t)


def _carrier(p, side):
    # A pair of poles lashed to a trestle. Purple cloth bends round them,
    # with two gold lines in the hanging border.
    for s in (-1,1):
        for k in (-1,1):
            p.box(TIMBER,.453*k,.283*s,.0,.09,.102,.616,.008,grain=3)
            p.drum(METAL,.453*k,.283*s,.022,.076,.049,n=8)
        p.box('Walnut',0.,.283*s,.124,1.022,.073,.079,grain=1)
        p.rod(TIMBER,(-.97,.327*s,.637),(.97,.327*s,.637),.047,n=10)
        for x in (-.892,.892):
            p.rod('Bronze',(x-.051,.327*s,.637),(x+.051,.327*s,.637),.051,n=10)
    p.box('Walnut',0.,0.,.53,1.286,.79,.093,.017,grain=1)
    p.box(TIMBER,0.,0.,.655,1.304,.867,.077,.012,grain=1)
    m = (138,85,201)
    for s in (-1,1):
        f=p.sub(a=90.-90.*s)
        for i in range(20):
            def point(k,y,h,v):
                u = (k-10)/10.
                crumple = cos(6.*pi*u+.31*side)
                return .647*u, y-.021*v*crumple, h-.035*v*sin(3.*pi*u)
            profile = [(0.,.739,0.),(-.432,.739,0.),(-.472,.651,.51),
                       (-.464,.361,1.),(-.463,.337,1.),(-.468,.259,1.)]
            for j,(a,b) in enumerate(zip(profile,profile[1:])):
                f.face(DRAPE if j!=3 else 'DullGold',
                    [point(i,*a),point(i,*b),point(i+1,*b),point(i+1,*a)],
                    m if j!=3 else .936)
    _bowl(p.sub(z=.739,a=side*27.,k=.905),side==1)


def _board(f):
    """Restocking from the hatch. The visitor can walk right up to the edge."""
    for x in (-.689,.689):
        for y in (-.259,.259):
            f.box('Cedar',x,y,0.,.091,.096,.815,.009,grain=3)
        f.box(TIMBER,x,0.,.116,.085,.618,.081,grain=2)
    f.slab('Cedar',0.,0.,.204,1.47,.604,.053,.008)
    f.box('Walnut',0.,0.,.692,1.491,.633,.118,grain=1)
    for i in range(4):
        f.box(TIMBER,0.,(i-1.5)*.183,.794,1.614,.181,.058,.008,
              c=.71+.044*i,grain=1,offset=True)
    for i in range(3):
        t=f.sub(.261*i-.221,.041,.204,a=16.*i-42.,k=.749)
        _ewer(t,'Earthenware')
    _ewer(f.sub(-.495,.075,.852,a=53.,k=1.193),'Glaze')
    _cup(f.sub(-.194,.059,.852),True)
    _cup(f.sub(-.206,-.189,.852),False,'Bronze')
    for i in range(4):
        f.lathe('CreamSlip',.443,.062,.852+i*.033,
                [(0.,.087),(.073,.166),(.081,.157),(.019,.074)],n=15)
    _dish(f.sub(.442,.062,.971,a=-46.))
    f.box('MilkCloth',.123,-.017,.852,.217,.601,.027,.011)
    f.box('MilkCloth',.123,-.339,.662,.217,.058,.207,.015)
    f.box(DRAPE,.123,-.37,.709,.217,.011,.034)


def _dais(p,q):
    seat = p.sub(0.,80.,.231,k=1.378)
    _seating(seat,1)
    _cloth(seat.sub(y=.109),True,.527)
    _bowl(p.sub(0.,80.151,1.131,a=-18.,k=1.207),True)
    for s in (-1,1):
        _cup(p.sub(.844*s,79.831,1.109,k=1.19),False,GOLD)
        _dish(p.sub(.917*s,80.421,1.109,a=-41.*s))
        _carrier(p.sub(3.794*s,78.069,.231),s)
        q.box('Collision',3.794*s,78.069,.224,1.414,.932,1.253)
        q.box('Collision',3.794*s,78.069,.781,1.922,.741,.166)
    # Only the upper panels carry medallions. Keep the large white fields
    # and dark skirting visible below the imperial table's sightline.
    for i in range(2,11):
        a=(i+.5)*pi/12.
        t=seat.sub(2.502*cos(a),2.502*sin(a),a=15.*i-82.5)
        _rosette(t,0.,-.002,1.95,.28,'Verde' if i%2 else 'Giallo',GOLD)


def build(q):
    # Group detail by state of readiness so the long hall can share meshes.
    for i in range(4):
        p=Frame(_model('Textiles'+str(i),df=False))
        _seating(p,i)
        p.mesh.save(False)
        p=Frame(_model('Setting'+str(i),df=False))
        if i==3:
            _wrapped(p)
        else:
            _setting(p,i)
        p.mesh.save(False)
    p=_hall(_model('Service',df=False))
    for side, stages in ((-1,(0,1,2,3,None,3,2,0,1)),(1,(1,0,3,0,None,1,2,1,0))):
        for i,(y,stage) in enumerate(zip(BAYS,stages)):
            place = p.sub(side*11.177,y,a=-90*side)
            if stage!=3:
                place.instance('FH_BanquetTextiles'+str((i+side)%4),limit=56.)
            if stage is not None:
                place.instance('FH_BanquetSetting'+str(stage),limit=53. if stage!=3 else 101.)
    _board(p.sub(-10.099,SERVING-1.468))
    q.box('Collision',-10.099,SERVING-1.468,0.,1.618,.739,.874)
    _dais(p,q)
    p.mesh.save(limit=98.)

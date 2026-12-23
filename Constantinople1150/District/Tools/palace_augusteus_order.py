"""The reused shafts, carved basket capitals and two surviving lamp trees."""
from math import cos, sin, tau

import stonework as sw
from mason import Frame


def _crown(a,t):
    """Expand a circular neck to the soft corners below the square abacus."""
    corner=(cos(a)**6+sin(a)**6)**(-1./6.)-1.
    return (.292+.138*t)*(1.+corner*t*t)


def _point(a,t,relief=0.):
    r=_crown(a,t)+relief
    return (r*cos(a),r*sin(a),5.927+t*.524)


def _carving(p):
    # Deep ground between the lobes. The leaf relief breaks the silhouette
    # under direct daylight from the clerestory.
    for i in range(48):
        a,b=tau*i/48.,tau*(i+1)/48.
        for s,t in ((0.,.34),(.34,.72),(.72,1.)):
            p.face('MarbleCut',[_point(a,s),_point(b,s),_point(b,t),_point(a,t)],.54)
    # A second order of smaller central leaves sits between the leading tips.
    rows=((.00,.12,.002),(.12,.49,.017),(.26,.95,.020),(.30,.67,.021),
          (.43,1.,.031),(.47,.69,.031),(.60,.92,.026),(.63,.58,.033),
          (.77,.69,.045),(.88,.43,.075),(.94,.26,.058),(1.,.08,.006))
    for offset in (False,True):
        for i in range(8):
            middle=tau*(i+(.50 if offset else 0.))/8.
            def leaf(j,f):
                h,w,d=rows[j]
                t=h*.726 if offset else h
                a=middle+(.198 if offset else .321)*w*f
                notch=.009 if offset else 0.
                r=d*(1.-abs(f)**.65)+.017*(1.-abs(f))**9+notch
                return _point(a,t,r if abs(f)<1. else -.003)
            for j in range(len(rows)-1):
                for a,b in ((-1.,-.62),(-.62,-.12),(-.12,0.),(0.,.12),(.12,.62),(.62,1.)):
                    tone=.97 if -.12<=a<.12 else .89 if abs(a+b)<1.2 else .82
                    p.face('Chalk',[leaf(j,a),leaf(j,b),leaf(j+1,b),leaf(j+1,a)],tone)
            if offset:
                continue
            for s in (-1,1):
                for tip in (2,4,6):
                    p.rod('Chalk',leaf(tip-2,0.),leaf(tip,.79*s),.0074,n=5,c=.9,end=.32)
    p.lathe('Proconnesian',0,0,0,[(5.786,.26),(5.819,.264),(5.837,.299),
            (5.884,.316),(5.923,.301),(5.941,.312)],28,c=.91)
    p.box('MarbleCut',0,0,6.425,.902,.902,.082,.012,c=.91,chip=.39)
    p.box('Chalk',0,0,6.498,.969,.969,.086,.018,c=.85,chip=.63)
    for i in range(4):
        # Single palmette above each broad carved leaf.
        f=p.sub(a=90*i)
        f.box('Giallo',0,.436,6.414,.14,.07,.092,.012,c=.85)
        for k in (-1,0,1):
            f.rod('Pavonazzetto',(0,.475,6.424),(.047*k,.478,6.487-.018*abs(k)),
                  .011,n=6,end=.47)


def _shaft(p,index,phase):
    # The same carved order on contrasting pairs of reused shafts.
    stone='Verde' if index==1 else 'Pavonazzetto'
    tint=(238,226,209,255) if index!=1 else (245,233,216,255)
    p.lathe(stone,0,0,0,[(.492,.331),(.576,.311),(.649,.302),
            (1.36,.298),(2.48,.291),(4.95,.263),(5.78,.249),(5.809,.264)],
            36,c=tint,phase=phase)


def _column():
    p=Frame(sw.Piece('FH_AugusteusShaft'))
    p.box('Verde',0,0,-.016,.984,.984,.139,.013,c=.93,chip=.91)
    p.box('Pavonazzetto',0,0,.118,.93,.93,.106,.017,c=.96,chip=1.27)
    p.lathe('Chalk',0,0,0,[(.215,.432),(.246,.452),(.269,.456),(.292,.452),
            (.323,.421),(.332,.379),(.36,.358),(.39,.355),(.405,.386),(.442,.39),
            (.474,.376),(.486,.345),(.525,.345),(.533,.326)],32,c=.93,phase=.21)
    p.drum('Giallo',0,0,.331,.377,.025,n=32,c=.90)
    _carving(p)
    p.mesh.save(False)
    return p.mesh.name


def _light_tree():
    """A three-point suspension. Place just one emitter per lamp tree."""
    p=Frame(sw.Piece('FH_AugusteusOil',df=False))
    p.lathe('Bronze',0,0,0,[(-.119,.022),(-.061,.04),(-.049,.087),(.00,.087),
                            (.016,.052),(.05,.042),(.15,.024),(.28,.018)],14)
    p.ring('UmberBronze',0,0,0,.286,.017,24,6)
    p.ring('Gilt',0,0,.044,.286,.009,24,5)
    for i in range(6):
        f=p.sub(a=60*i)
        f.rod('Bronze',(.02,0,.012),(.295,0,.012),.012,n=6)
        f.rod('Bronze',(.291,0,-.021),(.291,0,.063),.016,n=6)
        if i%2==0:
            f.rod('Bronze',(.291,0,.057),(.02,0,.716),.007,n=5)
            f.rod('Bronze',(.296,0,.049),(.38,0,.021),.019,n=6)
            f.lathe('OilInAmber',.389,0,0,[(-.064,.012),(-.042,.058),
                    (.018,.087),(.064,.091),(.082,.096),(.088,.073)],12)
            f.ring('Gilt',.389,0,.024,.086,.010,12,5)
            f.ring('UmberBronze',.389,0,.085,.092,.006,12,5)
            f.lathe('CourtWick',.389,0,.086,[(0,.006),(.02,.017),(.059,.01),(.087,.002)],7)
        else:
            f.lathe('GreenCopper',.291,0,0,[(-.14,.003),(-.09,.024),(-.04,.009),
                    (-.017,.018)],7)
    p.lathe('Gilt',0,0,.69,[(0,.018),(.04,.046),(.067,.038),(.096,.018)],10)
    p.mesh.save(False)
    return p.mesh.name


def order(p,q):
    shaft=_column()
    for y in (-5.,5.):
        for i,x in enumerate((-5.,0.,5.)):
            rotation=i*90+(90 if y>0 else 0)
            p.instance(shaft,x,y,a=rotation)
            _shaft(p.sub(x,y,a=rotation),i,.185+.276*i+(.183 if y>0 else 0.))
            q.box('Collision',x,y,-.03,.968,.968,.27)
            q.drum('Collision',x,y,.209,.448,.289,16)
            q.drum('Collision',x,y,.456,.312,5.43,16,top=.265)
            q.drum('Collision',x,y,5.795,.29,.716,16,top=.51)
        # Spanning timbers rest directly on the abaci. A gilt fillet on the
        # inward face picks up the horizontal band behind the columns.
        p.box('PalaceOak',-.056,y,6.579,17.512,.51,.356,.018,c=.8,grain=1)
        p.box('Cedar',-.061,y,6.914,17.507,.59,.101,.009,c=.82,grain=1)
        p.box('Giallo',-.075,y*.949,6.635,17.438,.033,.04,c=.79)
        q.box('Collision',-.052,y,6.577,17.498,.51,.427)
    # Clamp a reused shaft, with a separate dull patch across its crack.
    def fissure(x,h):
        r=.3-.00625*(h-1.36)
        return -5.+x,-5.+(r*r-x*x)**.5,h
    line=[(.038,1.42),(.029,1.509),(.045,1.581),(.039,1.66),(.06,1.702),
          (.041,1.745),(.045,1.836),(.065,1.896),(.047,1.978),(.042,2.104)]
    for a,b in zip(line,line[1:]):
        p.rod('UmberBronze',fissure(*a),fissure(*b),.003,n=5,c=.35)
    for h in (1.55,1.87):
        p.drum('UmberBronze',-5.,-5.,h,.303,.063,n=32,c=.69)
        p.box('GreenCopper',-4.938,-4.708,h-.011,.126,.034,.085,.006,c=.76)
        for x in (-4.978,-4.899):
            p.rod('Bronze',(x,-4.704,h+.03),(x,-4.681,h+.03),.011,n=7)

    tree=_light_tree()
    for x,y,h in ((-3.61,-5.,3.495),(3.71,5.,3.725)):
        p.instance(tree,x,y,h,a=27,limit=83.)
        p.rod('UmberBronze',(x,y,h+.761),(x,y,6.607),.011,n=7)
        p.drum('Bronze',x,y,6.53,.093,.067,n=12,top=.118)
        sw.lamp(p.pt(x,y,h+.165),'Oil',124.,674.,2220)
    sw.lamp(p.pt(-1.48,0,5.84),'SkyFill',685.,1075.,5540)

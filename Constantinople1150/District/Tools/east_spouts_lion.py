"""Two wall-mounted lion heads for the long side of the Sigma.

The Leonine castings are original. The short white tablets and collecting
troughs fit in the ends of the existing garden beds. See Docs/EastSpouts.md.
"""
from math import cos,sin,tau
from mason import Frame
import stonework as sw
from east_spouts import axial,ovoid,stream,sweep


KEY='FH_SigmaLion'
MOUTH=1.494
BACK=.742
TIP=.493
POOL=.547


def _mane(t):
    # Relief cut in two concentric orders of locks. The recessed shoulder
    # behind each one gives the silhouette depth without a texture decal.
    rim=t.sub(z=.118)
    axial(rim,'UmberBronze',[(-.043,.622),(.027,.643),(.059,.63),
                              (.076,.565),(.071,.529)],.89,36)
    rim.rod('GreenCopper',(-.021,0,0),(.074,0,0),.543,n=36,c=.629)
    for count,phase,root,reach,rake in ((20,.0,.286,.292,.197),(15,.37,.201,.261,-.194)):
        for j in range(count):
            angle=tau*(j+phase)/count
            before=None
            for h,w,bump,sweep in ((0.,.267,.013,0.),(.28,.541,.092,.154),
                                  (.613,.437,.077,.454),(.858,.237,.049,.863),
                                  (1.,.027,.012,1.)):
                radius=root+h*reach
                y=radius
                z=radius*(1.018-.044*sin(angle))
                depth=(.082 if count==20 else .112)+(.179 if count==20 else .185)*(1.-h)
                ring=[]
                for i,s in ((-1.,-.041),(-.489,.711),(0.,1.),(.499,.704),(1.,-.041)):
                    a=angle+rake*sweep+i*w*tau/count
                    ring.append((depth+s*bump,y*cos(a),z*sin(a)))
                if before:
                    for k in range(4):
                        c=(.728 if count==20 else .795)+.057*(j%3)-.097*(k%3==0)
                        rim.face('Bronze',[before[k],ring[k],ring[k+1],before[k+1]],c)
                before=ring


def _mask(t):
    """A broad frontal head with a working aperture between the jaws."""
    _mane(t)
    ovoid(t,'Bronze',.248,0,.176,.133,.319,.326,.872,16)
    ovoid(t,'Bronze',.316,0,-.092,.131,.196,.128,.804,12)
    # The open mouth has an inner return, separate from the lower jaw.
    axial(t,'UmberBronze',[(.302,.133),(.441,.119),(.456,.098),(.439,.087),
                           (.404,.079)],.845,18)
    t.rod('Niello',(.383,0,0),(.425,0,0),.093,n=18,c=.578)
    axial(t,'Bronze',[(.408,.072),(TIP-.017,.068),(TIP,.078),(TIP+.002,.047),
                       (TIP-.029,.043)],.944,16)
    t.rod('Niello',(.431,0,0),(TIP-.028,0,0),.047,n=12,c=.753)
    ovoid(t,'Bronze',.354,0,.224,.085,.118,.154,.812,12)
    for s in (-1.,1.):
        # Cupped ears rise above the mane, the brow forms a deep eye socket.
        ovoid(t,'Bronze',.209,s*.284,.443,.081,.115,.124,.842,10)
        ovoid(t,'UmberBronze',.256,s*.278,.447,.047,.079,.072,.642,8)
        ovoid(t,'Bronze',.314,s*.222,.131,.097,.111,.144,.79,10)
        ovoid(t,'UmberBronze',.351,s*.146,.256,.028,.099,.068,.724,10)
        sweep(t,'Bronze',[(.346,s*.041,.291,.033),(.397,s*.078,.302,.045),
                          (.393,s*.143,.333,.049),(.36,s*.207,.343,.041),
                          (.329,s*.265,.327,.03),(.292,s*.301,.271,.012)],
              .907,8,ref=(1.,0.,0.))
        sweep(t,'Bronze',[(.336,s*.073,.268,.011),(.381,s*.122,.226,.012),
                          (.374,s*.187,.219,.014),(.353,s*.222,.251,.008)],
              .841,6,ref=(1.,0.,0.))
        ovoid(t,'Giallo',.374,s*.149,.255,.024,.052,.027,.838,10)
        ovoid(t,'Niello',.395,s*.143,.256,.008,.016,.019,.711,8)
        ovoid(t,'Bronze',.403,s*.102,.079,.097,.113,.099,.929,12)
        # Scored cheek ridges and studs at the whisker roots.
        for i in range(3):
            z=.087-.043*i
            sweep(t,'Bronze',[(.454,s*.166,z,.019),(.403,s*.213,z-.01,.018),
                              (.334,s*(.296-i*.019),z+.026,.007)],.824,6,ref=(0.,0.,1.))
            t.rod('UmberBronze',(.463,s*.124,.11-.021*i),
                  (.499,s*.121,.11-.021*i),.009,n=6,c=.638)
        t.rod('Bronze',(.446,s*.114,.044),(.452,s*.104,-.064),
              .022,n=7,c=.899,end=.174)
    ovoid(t,'UmberBronze',.464,0,.148,.061,.108,.056,.944,12)
    for s in (-1.,1.):
        ovoid(t,'Niello',.512,s*.053,.144,.015,.029,.013,.723,8)


def _tablet(p,q):
    p.box('Proconnesian',.351,0,.112,.463,3.206,2.482,.029,c=.849)
    p.box('PalatineVein',.361,0,2.557,.539,3.305,.118,.016,c=.907)
    p.box('PalatineVein',.362,0,2.675,.649,3.43,.143,.029,c=.948)
    p.box('Verde',.589,0,.527,.135,1.884,1.977,.013,c=.864)
    p.box('Cipollino',.194,0,.348,.187,2.802,1.982,.021,c=.867)
    for s in (-1.,1.):
        p.box('Pavonazzetto',.62,s*1.191,.371,.174,.399,2.168,.018,c=.846)
        p.box('PalatineVein',.639,s*1.452,.362,.204,.139,2.213,.017,c=.9)
        for z in (.606,2.259):
            p.rod('Bronze',(.682,s*1.191,z),(.744,s*1.191,z),.112,n=14,c=.789,end=.821)
            p.rod('GreenCopper',(.742,s*1.191,z),(.772,s*1.191,z),.056,n=9,c=.834)
    p.rod('Proconnesian',(.624,0,MOUTH+.118),(.699,0,MOUTH+.118),.837,n=36,c=.862)
    p.rod('Verde',(.683,0,MOUTH+.118),(.728,0,MOUTH+.118),.773,n=36,c=.897)
    p.rod('PalaceSilver',(.699,0,MOUTH+.118),(.753,0,MOUTH+.118),.68,n=36,c=.747)
    _mask(p.sub(BACK,0,MOUTH))
    q.box('Collision',.414,0,.162,.615,3.266,2.644)
    q.box('Collision',.926,0,1.064,.589,1.142,1.134)


def _trough(p,q):
    # Low side walls close a shallow trough and keep the landing open.
    p.slab('PalatineBlock',1.179,0,.172,2.512,3.511,.197,.02,c=.844)
    p.slab('Proconnesian',1.192,0,.268,2.39,3.315,.116,.012,c=.893)
    p.box('Cipollino',1.471,0,.238,1.609,2.812,.117,.016,c=.773)
    p.box('PalatineVein',2.222,0,.25,.211,2.983,.337,.016,c=.929)
    p.box('Proconnesian',2.229,0,.562,.245,3.045,.099,.015,c=.876)
    for s in (-1.,1.):
        p.box('PalatineVein',1.338,s*1.372,.259,1.607,.231,.33,.019,c=.851)
        p.box('Proconnesian',1.348,s*1.372,.564,1.538,.279,.095,.014,c=.898)
    p.slab('Water',1.369,0,POOL,1.514,2.573,.054,c=.958)
    q.box('Collision',1.18,0,-.036,2.523,3.526,.303)
    q.box('Collision',1.414,0,.219,1.893,3.035,.447)
    stream(p,BACK+TIP-.006,MOUTH,1.834,POOL,.072,.041)


def install(p,q):
    """The two identical tablets are local instances at the chord of the arc."""
    f=Frame(sw.Piece(KEY))
    c=Frame(sw.Piece(KEY+'Body','Proxy'))
    _tablet(f,c)
    _trough(f,c)
    f.mesh.save(False)
    c.mesh.save(False)
    for side in (-1.,1.):
        p.instance(KEY,-6.462,10.287*side)
        q.instance(KEY+'Body',-6.462,10.287*side)

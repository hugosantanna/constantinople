"""Upper nave arcade, model units in metres. +Y faces the nave.

The 36 gallery columns above the green and porphyry lower orders are
independent of the four coupled western shafts. Keep the imported floor
at 13.40 and leave the 10.51 lower springing intact.

B for the disposition, materials and proportions, C for adapting them to
the idealised 1150 shell, D for individual carving and colour. Van Nice
pls 17–19, 29, 31 and 41 are surveys of later fabric. The 1847 resets
include new pieces at the SE bases (Lethaby & Swainson pp.148,160).
Use regular rather than present-day leaning axes. The short curved runs
follow the model's seven existing chords above their porphyry arcades.
"""
from marble import *
from exedra import ER,PHI0,PHI1
TURN=radians(PHI0-PHI1)/14.

# Van Nice pl.18. The central five intervals average ~3.25 m on each
# side. Keep the end faces at ±11.20 m to meet the existing great piers.
PITCH=3.25
NODES=(-PIER,)+tuple((j-2.5)*PITCH for j in range(6))+(PIER,)
# Van Nice pl.31, central shafts borne near 13.95 m, spring ~20.85 m.
# Salzenberg via Lethaby p.165 gives 22'5" (7.04 m) and 21' (6.59 m)
# in Prussian feet. Allow for survey variation and our 13.40 m floor.
BASE=13.95
SPRINGING=20.86
TURN_BASE=13.91
TURN_SPRING=20.50
CLOSURE=1.20
CAPITAL=1.098
FOOT=.654
BEARING=.58
TIE_DROP=.105

def annulet(p,z,r,h):
    # Gilt bronze bands and a clasp. Lethaby & Swainson fig.58.
    p.lathe('Bronze',0,0,z,[(0.,r),(.09*h,1.06*r),(.19*h,1.068*r),
        (.25*h,1.033*r),(.7*h,1.033*r),(.8*h,1.071*r),(.91*h,1.06*r),(h,r)],40)
    for y in (.26,.69):p.ring('Gilt',0,0,z+y*h,r*1.034,.009,40,5)
    p.box('Bronze',0,1.044*r,z,.074,.057,h,.008,c=.952)
    for b in [.15,.83]:p.rod('Gilt',(0,r*1.044,z+h*b),(0,r*1.044+.034,z+h*b),.012,n=8)

def medallion(p,r,back):
    # The upper capitals have paired bosses. Use the two common monogram
    # families in fig.75 as analogies. Their exact distribution here is
    # unknown. Lines stand proud of a recessed dark ground.
    def disc(mat,y,b,rad,c):
        p.rod(mat,(0,y,0),(0,b,0),rad,c=c,n=26)
    disc('MarbleCut',r*.86,r*1.20,.137,.9)
    disc('Proconnesian',r*1.19,r*1.203,.112,.38)
    def line(a,b,w=.013):
        p.beam('Chalk',(a[0],r*1.204,a[1]),(b[0],r*1.204,b[1]),w,.022)
    if back:
        lines=[(-.047,-.107),(-.047,.11),(.018,.095),(.066,.061),(.051,.023),
               (-.047,.008),(.038,.002),(.071,-.042),(.041,-.079),(-.047,-.092)]
        for a,b in zip(lines,lines[1:]):line(a,b,.016)
        line((-.11,.004),(-.047,.004))
        line((-.051,-.054),(.04,.04))
    else:
        line((-.066,-.096),(-.066,.099))
        line((.065,-.097),(.065,.099))
        line((-.066,.064),(.065,-.079),.02)
        line((-.066,-.086),(-.006,-.016))
        line((-.017,.105),(.077,.079))
        line((.011,.094),(.01,.033))
        line((-.11,.013),(-.064,.013))

def support(key,h,phase=0.):
    """Shaft bottom Ø .706 m, truly round in close-up. Model the height
    of shaft, base and bowl separately so leaves and bands keep their size.
    Salzenberg pl.XVI figs 1 and 5, Lethaby pp.165,254,294 and fig.56.
    """
    p=Frame(Piece(key))
    body='Proconnesian'
    r=.353
    p.box('MarbleCut',0,0,0,1.127,1.127,.181,.024,c=.956,offset=True)
    p.box(body,0,0,.174,1.083,1.083,.061,.011)
    p.lathe(body,0,0,0,[(.231,.507),(.259,.529),(.29,.523),(.311,.476),
        (.335,.422),(.394,.418),(.406,.46),(.426,.46),(.438,.421),
        (.463,.461),(.487,.455),(.511,.385)],56)
    annulet(p,.497,r,.157)
    z=h-CAPITAL
    p.lathe('Verde',0,0,FOOT-.048,[(u*(z-FOOT+.048),r*(1.-.113*u+.026*sin(pi*u)))
            for u in (0.,.104,.233,.417,.561,.687,.815,.97,1.)],56,c=.988,phase=phase)
    annulet(p,z-.153,r*.902,.176)
    t=p.sub(z=z)
    t.lathe('MarbleCut',0,0,0,[(0,.324),(.024,.358),(.058,.364),(.09,.341),
        (.13,.32),(.28,.355),(.53,.423),(.674,.486),(.741,.482),(.816,.441)],40,c=.926)
    for n in range(2):
        acanthus(t,.339+n*.082,.984-n*.269,1,12+n*4,body,.113+n*.251)
    for i in range(4):
        q=t.sub(a=90*i)
        for s in (-1,1):
            # Volutes on the bowl, each turned inwards.
            line=[]
            for j in range(20):
                f=j/19;angle=f*pi*3.58-.79
                radius=.093-.071*f
                line.append((s*(.396+radius*cos(angle)),.408,.669+radius*sin(angle)))
            for a,b in zip(line,line[1:]):q.rod(body,a,b,.016,n=6)
            q.rod('MarbleCut',(s*.396,.156,.669),(s*.396,.406,.669),.106,n=18)
        if i%2==0:medallion(q.sub(z=.513),.418,i==2)
    for m,a,b,w in [(body,.747,.779,1.023),('MarbleCut',.766,.847,1.054),
            (body,.831,.884,1.083),('MarbleCut',.869,.99,1.109),
            (body,.975,1.016,1.146),('MarbleCut',1.005,CAPITAL,2.*BEARING)]:
        if key.endswith('Turn'):
            # Two chord ends share a single abacus. At the upper surface
            # its plan is exactly the footprint of the two radial bearings.
            angle=TURN
            radius=ER*sin(angle)
            scale=w/(2.*BEARING)
            def corner(s,y):
                x=BEARING*(1.-y*tan(angle)/radius)
                return (s*scale*x*cos(angle),scale*(x*sin(angle)+y/cos(angle)))
            d=DEPTH
            outline=[(0.,-d*scale/cos(angle)),corner(1,-d),corner(1,d),
                     (0.,d*scale/cos(angle)),corner(-1,d),corner(-1,-d)]
            t.floorpoly(m,outline,b,b-a,c=.957)
        else:t.box(m,0,0,a,w,w,b-a,.009,c=.957)
    p.mesh.save(False)

def supports():
    support('GalleryMint',SPRINGING-BASE,.17)
    support('GalleryMintTurn',TURN_SPRING-TURN_BASE,.29)
    support('GalleryPlainTurn',TURN_SPRING-TURN_BASE,.57)

def cross_outline(w,h):
    # Small flared arms. The local centre is at the intersection.
    return [(w*a,h*b) for a,b in [(-.132,.62),(.132,.62),(.066,.462),(.066,.105),
        (.79,.11),(1.,.183),(1.,-.182),(.79,-.113),(.066,-.108),(.068,-.895),
        (.181,-1.),(-.181,-1.),(-.068,-.895),(-.066,-.108),(-.79,-.113),
        (-1.,-.182),(-1.,.183),(-.79,.11),(-.066,.105),(-.066,.462)]]

def border(p,w,h,y,d,m='MarbleCut'):
    for s in (-1,1):
        p.box(m,s*(w+d)*.5,y,-h*.5-d,d,.018,h+2*d,.003)
        p.box(m,0,y,s*(h+d)*.5-.5*d,w,.018,d,.003)

def lozenge(p,wide,high,y,d):
    points=[(wide,0.),(0.,high),(-wide,0.),(0.,-high)]
    for a,b in zip(points,points[1:]+points[:1]):
        # Build a mitred profile with a shallow bevel on either edge.
        def line(t):return [(t*a[0],t*a[1]),(t*b[0],t*b[1])]
        q=1.-d/high
        p.profile('MarbleCut',line(1.)+line(q)[::-1],y,.025,c=.973)

def closure(p,w,base):
    """Double-sided slab. Paired crosses flanking a lozenge toward the gallery
    (Lethaby fig.61), crosses in raised diamonds toward the nave (Salzenberg
    pl.XVI fig.5). The number of fields follows the available width.
    """
    p=p.sub(z=base)
    p.box('Proconnesian',0,0,-.007,w,.143,1.137,.009,c=.928,offset=True)
    for z,d,h in [(1.103,.179,.032),(1.126,.218,.042),(1.163,.271,CLOSURE-1.163)]:
        p.box('MarbleCut',0,0,z,w,d,h,.008,c=.958)
    live=w-.128
    n=max(1,round(live/1.06))
    for k in range(n):
        size=live/n
        a=p.sub((k+.5-n*.5)*size,.07,.555)
        width=min(size-.114,.822)
        border(a,width,.824,.008,.033)
        border(a,width+.074,.898,.004,.032,'Proconnesian')
        lozenge(a,width*.489,.411,.01,.066)
        lozenge(a,width*.367,.312,.008,.026)
        a.profile('MarbleCut',cross_outline(width*.212,.159),.008,.025)
        for i in range(4):
            t=i*pi/2+pi*.25
            b=width*.367*cos(t)*1.15
            z=.446*sin(t)
            a.rod('Chalk',(b,0,z),(b,.019,z),.036,n=10)
    q=p.sub(0,-.07,.563,180)
    w=live-.158
    border(q,w,.749,.009,.044)
    border(q,w+.111,.866,.006,.023,'Proconnesian')
    a=min(.376,.207*w)
    for b in [.309,.237,.16]:lozenge(q,a*b/.309,b,.008,.026)
    for s in (-1,1):
        x=s*w*.36
        q.profile('MarbleCut',[(x+u,.155+v) for u,v in cross_outline(min(.134,w*.089),.292)],.008,.025)
        q.rod('MarbleCut',(x,0,-.225),(x,.023,-.225),.087,n=16)
    q.rod('Chalk',(0,0,0),(0,.026,0),.067,n=12)

# Salzenberg pl.XVI figs 1 & 5. The marble fields are cut in the same
# surface as the arch. Neither the dark bed nor any detail continues
# under a different stone. These patterns are interpretive reductions.
from functools import lru_cache
from shapely.geometry import Polygon,LineString,box
from shapely.ops import unary_union,polygonize
from shapely import STRtree, set_precision

def panels(shape):
    if shape.is_empty:return
    if isinstance(shape,Polygon):yield shape
    elif hasattr(shape,'geoms'):
        for member in shape.geoms:yield from panels(member)

@lru_cache(maxsize=16)
def sectile(w,top,left,right,rise,turn):
    scale=1.-DEPTH*turn
    half=w*.5*scale
    radius=(right-left)*.5*scale
    dx=(right+left)*.5*scale
    def arc(d):
        return [(dx+(radius+d)*cos(t),(rise+d)*sin(t)) for t in np.linspace(0.,pi,33)]
    field=Polygon(arc(0)+[(-half,0.),(-half,top),(half,top),(half,0.)])
    layers=defaultdict(list)
    def fill(rank,m,points):
        shape=Polygon(points)
        if not shape.is_valid:shape=shape.buffer(0)
        layers[(rank,m)].append(shape)
    def disc(rank,m,x,z,r,n=16):
        fill(rank,m,[(x+r*cos(i*tau/n),z+r*sin(i*tau/n)) for i in range(n)])
    def stem(rank,m,points,d):
        layers[(rank,m)].append(LineString(points).buffer(d*.5,cap_style=2,
                                                         join_style=2,mitre_limit=1.4))
    h=top-.133
    for m,a,b in [('Proconnesian',0.,.027),('RedMarble',.027,.105),('Giallo',.105,.118)]:
        fill(6,m,arc(a)+arc(b)[::-1])
    def line(m,x0,x1,z0,z1,rank):
        layers[(rank,m)].append(box(x0,z0,x1,z1))
    line('RedMarble',-half,half,0.,.067,4)
    line('RedMarble',-half,half,h,top,7)
    line('Proconnesian',-half,half,h-.019,h+.006,8)
    line('Proconnesian',-half,half,top-.031,top,8)
    # Small palmettes of pale stone in a continuous red frieze.
    count=max(8,round(w/.206))
    for k in range(count):
        x=2.*half*((k+.5)/count-.5)
        for s in (-1,1):
            fill(9,'Proconnesian',[(x,h+.008),(x+s*.011,h+.073),(x+s*.043,h+.089),
                (x+s*.075,h+.079),(x+s*.028,h+.021)])

    def bird(x,s):
        # Mirror each half about the actual joint over the capital.
        # Leave more room for the crown medallion over the end arches.
        q=(half if turn else 1.26)
        height=h-.086
        def coord(a,b):return x+s*q*a,.077+height*b
        def pair(m,shape,layer=3):fill(layer,m,[coord(*pt) for pt in shape])
        def branch(m,shape,d,layer=2):stem(layer,m,[coord(*pt) for pt in shape],d)
        def curl(a,b,r,d):
            def point(i,t=0.):
                f=i/21.
                angle=7.3*f-.75
                rho=(1.+t-.84*f)*r
                return coord(a+d*rho*cos(angle),b+q*rho*sin(angle)/height)
            stem(2,'Proconnesian',[point(i) for i in range(22)],r*q*.095)
            for j in [1,5,9,13]:
                fill(3,'Chalk',[point(j),point(j+1,-.101),point(j+1.9,-.102),point(j+1.3,-.208),point(j+.3,-.162)])
            disc(3,'RedMarble',*coord(a,b),r*q*.127,8)
        pair('Proconnesian',[(.085,.028),(.139,.096),(.171,.111),(.195,.106),
            (.198,.14),(.171,.161),(.158,.155),(.15,.167),(.132,.175),
            (.154,.186),(.197,.177),(.225,.143),(.22,.089),(.207,.063),
            (.165,.046),(.135,.054)])
        pair('Verde',[(.116,.041),(.153,.079),(.186,.082),(.168,.062)],4)
        for a in (.153,.19):branch('Proconnesian',[(a,.005),(a,.062)],.011)
        branch('Chalk',[(.07,.007),(.089,.028),(.086,.043),(0.,.043)],.023)
        pair('Chalk',[(0.,.028),(.014,.167),(.047,.244),(.095,.275),
                        (.12,.263),(.071,.205),(.048,.128),(.093,.085),
                        (.1,.12),(.116,.101),(.11,.068),(.046,.065)])
        for b in (.13,.17,.21):
            pair('Chalk',[(.009,b),(.057,b+.013),(.111,b+.064),(.072,b+.053)])
        pair('Giallo',[(.227,.103),(.24,.143),(.272,.14),(.293,.174),(.252,.173),(.226,.155)])
        branch('Proconnesian',[(0.,.143),(.016,.229),(.084,.272),(.236,.297),(.284,.347)],.018)
        curl(.235,.359,.121,1)
        curl(.102,.325,.064,-1)
        curl(.365,.594,.132,-1)
        curl(.434,.855,.157,1)
        curl(.79,.823,.153,-1)
        curl(.101,.841,.077,-1)
        branch('Proconnesian',[(.256,.45),(.318,.477),(.458,.511),(.536,.57),
                                  (.542,.658),(.597,.734),(.759,.779),(.886,.901)],.022)
        branch('Proconnesian',[(.147,.935),(.226,.83),(.31,.754),(.417,.735),(.529,.636)],.022)
        for a,b in [(.329,.473),(.495,.566),(.495,.753),(.672,.778),(.201,.868)]:
            pair('Verde',[(a,b),(a+.045,b+.067),(a+.074,b+.072),(a+.061,b+.025)],3)
        for a,b in [(0,.784),(.148,.722),(.23,.5),(.404,.925),(.594,.794)]:
            pair('Chalk',[(a,b),(a+.061,b+.052),(a+.086,b+.041),(a+.06,b+.009)])
        # The two halves of the axial roundel meet across the radial joint.
        for rank,m,r in [(3,'Chalk',.212),(4,'RedMarble',.194),
                         (5,'Proconnesian',.154),(6,'Verde',.145)]:
            disc(rank,m,*coord(0.,.589),q*r,28)
        for k in range(4):
            a=pi*.25*(k-1.5)
            disc(7,'MarbleCut',x+s*q*.175*cos(a),.077+height*.589+q*.175*sin(a),.018,8)

    if left*scale+half>.37 and left*scale+half<.68:bird(-half,1)
    if half-right*scale>.37 and half-right*scale<.68:bird(half,-1)
    # Lethaby pp.170–171. A cross in a disc with seals hanging from
    # the arms, above the centre of each opening.
    centre=.5*(rise+.116+h)
    r=min(.249,.44*(h-rise-.138))
    disc(10,'Proconnesian',dx,centre,r,24)
    disc(11,'RedMarble',dx,centre,r*.857,24)
    tz=centre+r*.144
    fill(12,'Proconnesian',[(dx+a,tz+b) for a,b in cross_outline(.628*r,.761*r)])
    for side in (-1,1):
        x=dx+side*r*.433
        line('Proconnesian',x-.006,x+.006,tz-r*.434,tz-.04*r,12)
        disc(12,'Chalk',x,tz-r*.449,.09*r,8)
    # Node the boundaries only once. Both colours must use the very
    # same cut points or narrow slivers of the sky can show through.
    cut=[('Porphyry',field)]+[(m,unary_union(shapes)) for (rank,m),shapes in sorted(layers.items())]
    labels=[m for m,shape in cut]
    masks=[set_precision(shape,.0002) for m,shape in cut]
    search=STRtree(masks)
    network=set_precision(unary_union([shape.boundary for shape in masks]),.0002)
    area=masks[0].area
    tris=[]
    def emit_faces(m,shape):
        for polygon in panels(shape):
            rings=[np.array(ring.coords,dtype='f8')[:-1,:2] for ring in (polygon.exterior,*polygon.interiors)]
            xy=np.vstack(rings)
            end=np.cumsum([len(r) for r in rings]).astype('u4')
            ids=earcut.triangulate_float64(xy,end).reshape(-1,3)
            for u,v,b in xy[ids]:
                # Ensure winding into the nave (+Y) before the local transform.
                det=(v[0]-u[0])*(b[1]-u[1])-(b[0]-u[0])*(v[1]-u[1])
                if abs(det)<1.e-8:continue
                tris.append((m,tuple(map(tuple,(u,b,v) if det>0 else (u,v,b)))))
    for piece in polygonize(network):
        owners=search.query(piece.representative_point(),predicate='covered_by')
        if 0 in owners:emit_faces(labels[max(owners)],piece)
    built=sum(abs(signedsweep(t)) for _,t in tris)
    assert abs(area-built)<.0001,(area,built)
    return tuple(tris)

# The outward faces of the curved bays are wider than the inward faces.
# Miter along radial planes through each shaft. This keeps both abutments,
# the coloured stone and the profile of the arch on a single shared joint.
DEPTH=.576
def bay(p,w,curved=False,ends=(0.,0.),lamp=False):
    z=TURN_SPRING if curved else SPRINGING
    base=TURN_BASE if curved else BASE
    top=22.694 if curved else 22.611
    turn=2.*tan(TURN)/w if curved else 0.
    half=w*.5
    left,right=-half+(ends[0] or BEARING),half-(ends[1] or BEARING)
    radius=(right-left)*.5
    dx=.5*(left+right)
    rise=.84+.15*(radius-.623) if curved else radius*.983
    assert radius>.38 and top>z+rise+.419

    def pt(x,y,h):return (x*(1.-y*turn),y,h)
    def course(m,l,r,d,h0,h1,c=.969):
        outline=[pt(a,b,0.)[:2] for a,b in [(l,-d),(r,-d),(r,d),(l,d)]]
        if m!='GoldVault' or h0!=z:
            p.floorpoly(m,outline,h1,h1-h0,c)
            return
        # The spandrel is clad on its nave face. Do not put a second
        # rectangular end block or hidden gold surface beneath the stone.
        for j in (0,1,3):
            a,b=outline[j],outline[(j+1)%4]
            p.face(m,[(*a,h0),(*b,h0),(*b,h1),(*a,h1)],c)
        p.face(m,[(*a,h1) for a in outline],c)
        p.face(m,[(*a,h0) for a in reversed(outline)],c)
    # Two marble courses cross the full span. Built-in angle at the
    # corners, without a second face in front of the shaft.
    course('MarbleCut',-half,half,.655,13.379,base-.066)
    course('Proconnesian',-half,half,.674,base-.066,base)
    # The closures enter the column grooves a little. The shallow carving
    # stops short of the shafts. End pilasters mask the turn into each pier.
    al=-half+(ends[0]-.034 if ends[0] else .326)
    ar= half-(ends[1]-.034 if ends[1] else .326)
    closure(p.sub((al+ar)*.5),ar-al,base)
    for s,a in [(-1,left),(1,right)]:
        end=ends[s>0]
        if end:
            course('Proconnesian',*sorted((a,s*half)),DEPTH-.015,base-.01,z)
            course('MarbleCut',*sorted((a-.009*s,s*half)),DEPTH+.024,z-.213,z)
        # All impost stones terminate at the same vertical arris as the
        # arch they carry. The cavity over the arcade closes above it.
        course('GoldVault',*sorted((a,s*half)),DEPTH,z,top)
    q=p.sub(z=z)
    ring=[(dx+radius*cos(t),rise*sin(t)) for t in np.linspace(0.,pi,33)]
    ring.extend([(left,top-z),(right,top-z)])
    poly=[(a*(1.+DEPTH*turn),b) for a,b in ring]
    for tri in triangulate(tuple(poly)):
        q.face('GoldVault',[(poly[u][0],-DEPTH,poly[u][1]) for u in tri])
    # Unroll the soffit along the ellipse. Keep the gold tesserae at
    # their physical pitch right up to the springing.
    length=0.
    u,v=matfactors('GoldVault')
    for a,b in zip(ring[:32],ring[1:33]):
        span=dist(a,b)
        q.face('GoldVault',[pt(x,y,h) for (x,h),y in
               ((a,-DEPTH),(b,-DEPTH),(b,DEPTH),(a,DEPTH))],
               uv=[(s/u,y/v) for s,y in ((length,-DEPTH),(length+span,-DEPTH),
                    (length+span,DEPTH),(length,DEPTH))])
        length+=span
    q.face('GoldVault',[pt(a,b,top-z) for a,b in [(left,-DEPTH),(right,-DEPTH),
             (right,DEPTH),(left,DEPTH)]])
    faces=sectile(round(w,6),round(top-z,6),round(left,6),round(right,6),
                   round(rise,6),round(turn,9))
    for m,tri in faces:
        tint=(152,138,128,255) if m=='Porphyry' else shade(.968)
        q.face(m,[(a,DEPTH,b) for a,b in tri],tint)
    # Iron ties enter both blocks directly below the springing. Offset
    # the suspension clear of the tie and let it into the gold soffit.
    q.rod('Iron',(-half,0,-TIE_DROP),(half,0,-TIE_DROP),.029,n=10)
    if lamp:hang(p,dx,-.113,z+rise+.016,16.237,'Lamp_GlassSingle',0.,1.56)
    if curved:
        course('GoldVault',-half,half,.606,top,23.704)
        course('MarbleCut',-half,half,.679,top-.005,top+.136)
        course('Proconnesian',-half,half,.758,top+.132,top+.358)
    else:
        course('GoldVault',-half,half,.68,top,22.924)
        # Keep the ledge below the first mosaic in the sight line from
        # the nave. Bearing width and continuous cap meet the backing.
        course('MarbleCut',-half,half,.683,top-.005,top+.144)
        course('Proconnesian',-half,half,.71,top+.131,top+.396)

def passage(p):
    """Longitudinal barrel in the narrow gap behind the order, along X.
    Lethaby & Swainson p.161 and Van Nice pl.29 (profile simplified).
    A conventional groin here would fall through three openings.
    """
    y0=GAUGE+DEPTH-.008
    y1=20.75
    r=.5*(y1-y0)
    y=.5*(y0+y1)
    z=22.187
    h=.703
    u,v=matfactors('GoldVault')
    # Continuous strip. Its outer edge joins the vertical wall above the
    # side vaults and the inner edge starts below the rear of the cornice.
    n=32
    for i in range(n):
        t0=pi*i/n;t1=pi*(i+1)/n
        row=[(PIER,t0),(-PIER,t0),(-PIER,t1),(PIER,t1)]
        p.face('GoldVault',[(a,y+r*cos(t),z+h*sin(t)) for a,t in row[::-1]],
               normal=[unit((0.,-h*cos(t),-r*sin(t))) for a,t in row[::-1]],
               uv=[(a/u,t*r/v) for a,t in row[::-1]])
    for a,b in [(-11.22,-2.35),(-2.35,2.35),(2.35,11.22)]:
        q=p.sub(.5*(a+b),y1)
        rise=3.861
        q.spandrel('GoldVault',0,0,19.03,.5*(b-a),.114,23.108,n=24,rise=rise)

"""Open west portal, transept ends and the screened upper windows."""
from math import cos, pi, sin
from monastery_church_stone import BRECCIA, CELADON, STRATA
from monastery_craft import (BRICK, STONE, WALL, arch_bay, barrel,
                             hoop, solid, star)
from monastery_site import at, frame
from monastery_church_body import (ARM, ARM_BASE, BAY, EDGE,
                                   HALF, INNER, SHOULDER, WIDTH, dado)
from monastery_church_vaults import GILT, GOLD, LEAD, light

WEST=-16.18
EXON=-15.27
NARTHEX=(EXON-EDGE)*.5
NARTHEX_R=(-EDGE-EXON)*.5
COLONNADE=-15.
NORTH_DOOR=-2.80
EAST_BASE=12.655
PORTAL_HALF=1.68
PIVOT=PORTAL_HALF+.03

# Local floor through the central arch. The left and right pilasters never
# cross these clear limits. The northern step starts below the portico.
STEPS=((-17.62,0.,-90.,1.30,7.21),(NORTH_DOOR,-16.20,0.,1.20,3.08))


def leaves():
    """One 1.2 × 3 m chased plate in a structural surround per leaf."""
    p=frame('WestBronze',df=False,nanite=False)
    p.box('Bronze',PIVOT*.5,0,0,PIVOT,.129,3.14,.015,c=.83)
    for side in (-1,1):
        g=p.sub(0 if side==1 else PIVOT,0,0,0 if side==1 else 180)
        # The exposed face of an open leaf faces the crossing. Mirror U at
        # the return. Both pivots stay at X=0 in the leaf's own frame.
        l=(PIVOT-1.2)*.5
        uv=[(0.,1.),(0.,0.),(1.,0.),(1.,1.)]
        if side<0:
            uv=[(1.-u,v) for u,v in uv]
        g.face('FG_Portal',[(l,.075,.02),(l,.075,3.02),(l+1.2,.075,3.02),(l+1.2,.075,.02)],1.,uv)
        for x in (l*.5,PIVOT-l*.5):
            g.box('Bronze',x,.081,.01,l-.005,.069,3.107,.011,c=.86)
            for k in range(9):
                z=.185+.342*k
                g.round('Bronze',x,.112,z-.029,.029,n=8)
                if k%3==1:
                    star(g,x,.117,z,.077,GILT)
        for x in (l-.01,l+1.21):
            g.rod(GILT,(x,.113,.014),(x,.113,3.013),.009,n=7)
        g.box('Bronze',PIVOT*.5,.085,3.019,1.28,.077,.114,.012,c=.78)
        # Use full UV repeats. The relief's rosette at (.7083, .68) carries
        # a real domed shank, swivel and pendant ring instead of a flat pull.
        x=l+(.85 if side==1 else .35)
        z=.02+.96
        g.rod('Bronze',(x,.076,z),(x,.139,z),.063,n=20)
        g.rod(GILT,(x,.085,z),(x,.101,z),.072,n=20)
        g.rod('Bronze',(x,.101,z),(x,.159,z),.042,n=18)
        g.round('Bronze',x,.163,z-.036,.038,n=13)
        hoop(g,'Bronze',x,.145,z-.126,.119,.016,n=36,minor=9)
        hoop(g,GILT,x,.154,z-.126,.119,.009,n=36,minor=6)
        for z in (.189,1.249,2.856):
            g.box('Bronze',PIVOT*.5,.071,z-.027,1.22,.028,.054,c=.74)
    for z in (.096,1.474,2.809):
        p.drum('Bronze',0,0,z,.074,.24,n=16,c=.78)
        p.ring(GILT,0,0,z+.085,.071,.008)
    p.mesh.save(False)


def portal(f,width,d,head,framed):
    w=.5*width
    for i in (-1,1):
        g=f.sub(0,i*d*.5,0,0 if i==1 else 180)
        for s in (-1,1):
            g.box(STONE,(w+.136)*s,.033,0,.272,.246,head+.04,.018,c=.96)
            g.box(BRECCIA,(w+.122)*s,.172,.116,.097,.051,head-.24,.01,c=.96)
            g.box(STRATA,(w+.136)*s,.084,0,.334,.275,.18,.013)
            g.box(STRATA,(w+.136)*s,.084,head-.166,.365,.285,.177,.018)
        g.box(STONE,0,.073,head,width+.719,.301,.14,.013,c=.86)
        if framed:
            g.box(BRECCIA,0,.089,head+.141,width+.805,.321,.084,.013,c=.81)
            g.box(STONE,0,.117,head+.227,width+.851,.36,.111,.013,c=.92)
            for j in range(9):
                star(g,(j-4)*.404,.23,head+.068,.054,GILT)
    if framed:
        for i in (-1,1):
            # The leaves are turned inward. An open pair keeps the full
            # approach on axis and allows inspection of both chased panels.
            g=f.sub(i*PIVOT,.112,.008,-90)
            # The moving slab and pull guards belong to the leaf at runtime.
            # A fixed proxy here would leave an invisible wall after rotation.
            at(g,'FH_GeorgeWestBronze',static=False,
               style='GeorgeNorth' if i<0 else 'GeorgeSouth')


def pierced(f,q,g,length,d,h,openings=(),external=WALL,cap=True,inner=STONE):
    """Wall in local X with sorted (centre, width, sill, spring) intervals.

    Zero sill denotes a portal and the optional fifth item a pair of leaves.
    Front is +Y. Tops in the passage proxy are real arches.
    """
    start=-.5*length
    for x,w,sill,level,*extra in [*openings,(.5*length,0.,0.,0.)]:
        end=x-.5*w
        if end<start-1e-5:
            raise ValueError((length,x,w,start))
        if end-start>.001:
            centre=.5*(start+end)
            solid(f,q,external,centre,0,0,end-start,d,h,c=.97)
            if inner and h>2.90:
                dado(f.sub(centre,-d/2,0,180),end-start,m=inner)
            if external==WALL:
                f.box('Limestone',centre,d/2,.033,end-start,.117,.268,c=.82)
                f.box(BRICK,centre,d/2,.314,end-start,.105,.132,c=.85)
        if not w:
            break
        if sill:
            solid(f,q,external,x,0,0,w,d,sill)
            q.box('Collision',x,0,sill,w,d,h-sill)
            light(f.sub(x,0,sill),g.sub(x,0,sill),w,level-sill,d,h-sill,
                  outer=external,high=False)
            if inner and sill>.71:
                f.box(inner,x,-d*.5,.17,w,.132,sill-.233,c=.85)
                f.box(BRECCIA,x,-d*.5,.168,w,.136,.071,c=.9)
        else:
            rise=min(w/2,h-level-.15)
            arch_bay(f.sub(x),q.sub(x),w,d,level,h,rise,m=external,rim=.18)
            if extra:
                portal(f.sub(x),w,d,level-.027,extra[0]=='bronze')
                # Marble transom under a glass fanlight.
                f.box(STONE,x,0,level-.01,w,d,.154,c=.87)
                q.box('Collision',x,0,level-.01,w,d,.154)
                for i in range(14):
                    a,b=pi*i/14,pi*(i+1)/14
                    facet=[(x,0,level),(x+w*.5*cos(a),0,level+rise*sin(a)),(x+w*.5*cos(b),0,level+rise*sin(b))]
                    g.face('HighGlass',facet,.84)
                    g.face('HighGlass',facet[::-1],.84)
                    if not i%2:
                        f.rod('Bronze',facet[0],facet[1],.026,n=6)
        start=x+.5*w
    if cap:
        f.box(STONE,0,d*.5,h-.42,length,.13,.108,c=.92)
        f.box(BRICK,0,d*.5,h-.31,length,.22,.168,c=.88)
        f.box(STONE,0,d*.5,h-.144,length,.29,.124,c=.87)


def pediment(f,q,g,west=False):
    """A triplet of clerestory windows beneath a curved weather face."""
    h=ARM_BASE
    z=9.443
    r=ARM+1.05
    span=2.18
    depth=WIDTH+.26
    a=f.sub(0,.055)
    b=q.sub(0,.055)
    c=g.sub(0,.055)
    # The curve meets the standing lead roof at both haunches.
    section=[(-r,h),(-span,h),(-span,z),(span,z),(span,h),(r,h)]
    section.extend((r*cos(pi*i/36),h+r*sin(pi*i/36)) for i in range(1,36))
    a.profile(BRICK,section,0,depth)
    b.profile('Collision',section,0,depth)
    u=1.32
    sill=1.67 if west else .29
    lights=[(i*u,.891,sill,2.296) for i in (-1,0,1)]
    pierced(a.sub(z=h),b.sub(z=h),c.sub(z=h),span*2,depth,z-h,lights,BRICK,False,None)
    for j in (-1,1):
        t=a.sub(0,j*depth/2,0,0 if j>0 else 180)
        t.arch(STONE,0,.052,h,r-.305,.14,.119,n=36,c=.89)
        t.arch(BRICK,0,.084,h,r-.17,.149,.13,n=36,c=.89)
        t.arch(LEAD,0,-.075,h,r,.55,.054,n=36,c=.88)
    t=a.sub(0,depth*.5)
    for i in range(17):
        angle=pi*(i+1)/18
        x,y=(r-.219)*cos(angle),(r-.219)*sin(angle)
        t.rod(STONE,(x,.139,h+y),(x,.161,h+y),.055,c=.94,n=9)
    star(t,0,.038,h+3.63,.273)


def westwork(p,b,g):
    """Three faces of the narthex, its arcade into the nave and barrel roof."""
    # Western and inner faces have local X south. The leaves turn east.
    for x,outer in (((EXON+WEST)*.5,True),(-HALF,False)):
        f=p.sub(x,0,0,90)
        q=b.sub(x,0,0,90)
        z=g.sub(x,0,0,90)
        if outer:
            vents=[(-8.19,1.27,1.63,3.96),(-4.67,1.85,0.,2.87,'stone'),
                   (0,PORTAL_HALF*2,0.,3.22,'bronze'),(4.67,1.85,0.,2.87,'stone'),(8.19,1.27,1.63,3.96)]
            pierced(f,q,z,EDGE*2,WIDTH,5.81,vents,WALL,True,CELADON)
            for dx in (-10.68,-6.764,-3.036,3.036,6.764,10.68):
                j=f.sub(dx,WIDTH*.5)
                j.box(WALL,0,.12,0,.509,.301,5.43,.028,c=.89)
                j.box('Limestone',0,.126,.02,.662,.466,.468,.023,c=.8)
                j.box(STONE,0,.13,4.87,.633,.505,.23,.021,c=.92)
                j.drum(STONE,0,.243,.473,.117,4.413,n=15,c=.847)
                j.arch(BRICK,0,.10,4.99,.28,.31,.175,n=14)
            f.box(LEAD,0,0,5.807,EDGE*2+.38,WIDTH+.54,.123,.024,c=.89)
            for i in range(67):
                f.sub((i-33)*.344,.577,5.238,45).box(BRICK,0,0,0,.191,.191,.143)
        else:
            lights=[(-BAY,2.46,0.,2.94),(0,3.43,0.,3.295,'stone'),(BAY,2.46,0.,2.94)]
            pierced(f,q,z,EDGE*2,WIDTH,ARM_BASE,lights,BRICK,False,CELADON)
            for s in (-1,1):
                x=s*.5*(EDGE+ARM)
                solid(f,q,BRICK,x,0,ARM_BASE,EDGE-ARM,WIDTH,SHOULDER-ARM_BASE)
                f.slab(LEAD,x,0,SHOULDER+.027,EDGE-ARM+.062,WIDTH+.099,.142,c=.87)
                dado(f.sub(s*4.227,WIDTH*.5,0),4.735,h=3.09,m=STRATA)
            pediment(f,q,z,True)
    for s in (-1,1):
        f=p.sub(NARTHEX,s*HALF,0,0 if s>0 else 180)
        q=b.sub(NARTHEX,s*HALF,0,0 if s>0 else 180)
        z=g.sub(NARTHEX,s*HALF,0,0 if s>0 else 180)
        openings=[(0,1.6,0.,2.845,'stone')] if s<0 else [(0,1.16,1.49,3.247)]
        pierced(f,q,z,2*NARTHEX_R,WIDTH,5.53,openings)
        section=[((NARTHEX_R+.424)*cos(pi*i/32),5.53+(NARTHEX_R+.424)*sin(pi*i/32)) for i in range(33)]
        f.profile(BRICK,section,.022,WIDTH+.149)
        q.profile('Collision',section,.022,WIDTH+.149)
        f.arch(STONE,0,.551,5.53,NARTHEX_R+.14,.16,.202,n=20)
        f.arch(LEAD,0,.553,5.53,NARTHEX_R+.41,.2,.09,n=20)
    f=p.sub(NARTHEX)
    q=b.sub(NARTHEX)
    barrel(f,2*NARTHEX_R,EDGE*2,5.53,NARTHEX_R,GOLD,.45,32,LEAD)
    q.arch('Collision',0,0,5.53,NARTHEX_R,EDGE*2,.45,n=20)
    for j in (-2,-1,0,1,2):
        y=4.392*j
        f.arch(STONE,0,y,5.53,NARTHEX_R-.13,.254,.145,n=24)
        f.arch(GILT,0,y,5.53,NARTHEX_R-.14,.082,.019,n=24)
        for s in (-1,1):
            f.box(STONE,s*(NARTHEX_R-.071),y,5.327,.177,.402,.211,.012,c=.92)
    for j in range(-12,13):
        f.arch('LeadStone',0,j*.928,5.53,NARTHEX_R+.443,.048,.046,n=20,c=.87)


def straight_return(f,q,g,side):
    """Masonry to the left or right of the transverse arm."""
    length=INNER-ARM
    x=side*(INNER+ARM)*.5
    piers=[(side*BAY-x+u,1.007,1.927,4.38)for u in (-.852,.852)]
    pierced(f.sub(x),q.sub(x),g.sub(x),length,WIDTH,SHOULDER,piers,inner=STRATA)
    x0=side*(ARM+length*.5)
    f.slab(LEAD,x0,.047,SHOULDER+.043,length+.22,WIDTH+.252,.13,c=.91)
    for s in (-1,1):
        t=f.sub(side*BAY+s*1.858,WIDTH*.5)
        t.box(WALL,0,.056,.104,.404,.166,SHOULDER-.344,c=.99)
        for z in (.38,2.52,5.93,SHOULDER-.46):
            t.box(BRICK if z<5 else STONE,0,.12,z,.497,.251,.176,c=.88)
    f.arch(BRICK,side*BAY,WIDTH*.5+.046,4.03,1.704,.146,.185,n=24,c=.84)
    f.arch(STONE,side*BAY,WIDTH*.5+.113,4.03,1.891,.111,.064,n=24,c=.889)
    star(f,side*BAY,WIDTH*.5+.11,5.333,.242,STONE)


def lateral(p,b,g):
    for s in (-1,1):
        f=p.sub(0,s*HALF,0,0 if s>0 else 180)
        q=b.sub(0,s*HALF,0,0 if s>0 else 180)
        z=g.sub(0,s*HALF,0,0 if s>0 else 180)
        if s==1:
            pierced(f,q,z,ARM*2,WIDTH,ARM_BASE,[(0.,4.94,0.,3.44)],cap=False)
            for i in (-1,1):
                straight_return(f,q,z,i)
        else:
            # One narrow doorway just west of centre, at the north porch.
            # Enlarged from the drawing to follow a player through it.
            intervals=[(-BAY-.852,1.007,1.927,4.38),(-BAY+.852,1.007,1.927,4.38),
                       (-.693,1.03,1.71,4.263),(.693,1.03,1.71,4.263),
                       (-NORTH_DOOR,1.838,0.,2.845,'stone'),
                       (BAY-.852,1.007,1.927,4.38),(BAY+.852,1.007,1.927,4.38)]
            pierced(f,q,z,INNER*2,WIDTH,ARM_BASE,intervals,cap=False)
            for i in (-1,1):
                x=i*(ARM+INNER)*.5
                solid(f,q,WALL,x,0,ARM_BASE,INNER-ARM,WIDTH,SHOULDER-ARM_BASE)
                f.slab(LEAD,x,0,SHOULDER+.07,INNER-ARM+.21,WIDTH+.245,.201,c=.92)
                f.box(STONE,x,.466,SHOULDER-.346,INNER-ARM,.179,.127,c=.85)
        pediment(f,q,z)

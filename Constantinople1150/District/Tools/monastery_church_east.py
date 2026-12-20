"""The three sanctuary projections, the south exedra and the north walk."""
from math import cos, degrees, pi, sin, tan
from monastery_church_stone import BRECCIA, CELADON, STRATA
from monastery_craft import BRICK, PAVING, STONE, WALL, column, floor, solid, stairs
from monastery_site import NAOS, finish, frame, pair
from monastery_church_body import ARM, ARM_BASE, BAY, EDGE, HALF, INNER, SHOULDER, WIDTH, dado
from monastery_church_front import (COLONNADE, EAST_BASE,
                                    STEPS, WEST, lateral, leaves, pediment, pierced, westwork)
from monastery_church_vaults import GOLD, LEAD, cap, light


def shell(f,q,g,r,h,rise,depth,facets,light_width,pattern,cladding):
    """The outer wall has broad facets. Inside, closer columns soften its turns."""
    a=.5*pi/facets
    outer=r+depth
    roof=outer/cos(a)
    for j in range(facets):
        angle=degrees(2*a*(j-(facets-1)*.5))
        t=f.sub(a=angle)
        b=q.sub(a=angle)
        pane=g.sub(a=angle)
        left=r*tan(a)
        right=outer*tan(a)
        opening=.5*light_width if j in pattern else 0.
        for s in (-1,1):
            outline=[(s*opening,r),(s*left,r),(s*right,outer),(s*opening,outer)]
            t.floorpoly(WALL,outline,h,h,c=.96)
            b.floorpoly('Collision',outline,h,h)
        if opening:
            sill=max(.83,.335*h)
            spring=h-.69-opening
            solid(t,b,WALL,0,r+.5*depth,0,2*opening,depth,sill)
            b.box('Collision',0,r+.5*depth,sill,2*opening,depth,h-sill)
            light(t.sub(0,r+.5*depth,sill),pane.sub(0,r+.5*depth,sill),
                  2*opening,spring-sill,depth,h-sill,WALL,False)
            t.box(BRECCIA,0,r,.171,2*left,.062,.11)
            t.box(STONE,0,r,.287,2*left,.062,sill-.32,c=.91)
        else:
            if h>2.71:
                dado(t.sub(0,r,0,180),left*2,m=cladding,h=min(2.65,h-.35),metal=False)
            t.arch(BRICK,0,outer+.047,h*.564,left*.559,.123,.136,n=14)
            for s in (-1,1):
                t.box(BRICK,s*(left*.56+.068),outer+.043,.719,.124,.135,h*.564-.719,c=.93)
        # Three thin stone stringcourses and an applied brick arcade.
        for z,m,w,thick in ((0.,'Limestone',.36,.132),(.41,BRICK,.142,.076),
                              (h-.454,BRICK,.13,.096),(h-.308,STONE,.157,.139),
                              (h-.159,BRICK,.151,.076)):
            t.box(m,0,outer+.008,z,2*right+.046,thick,w,c=.88)
        for j0 in (-1,0,1):
            t.sub(j0*right*.573,outer+.092,h-.208,45).box(BRICK,0,0,0,.133,.133,.168,c=.92)
        k=t.sub(a=-degrees(a))
        k.drum(BRICK,0,roof,.031,.122,h-.064,n=9,c=.93)
        k.drum(STONE,0,roof+.018,h-.51,.171,.184,n=9,c=.88)
    # The semicircle is tangent to the inside panels. Carry it far enough
    # behind their corners to keep the spring sealed when seen from below.
    for t,m,w,z,colour in ((f,GOLD,r,h,.96),(f,LEAD,roof+.067,h+.056,.91),
                           (q,'Collision',roof+.067,h+.056,1.)):
        cap(t,w,z,rise+(.0 if m==GOLD else .443),m,m==GOLD,facets*4,11,colour,
            span=pi,band=2 if m==GOLD and facets==9 else 0)
    f.lathe('LeadStone',0,0,h,[(-.106,r-.06),(-.047,roof+.096),(.049,roof+.152),
                            (.089,roof+.121),(.084,r-.05)],facets*5,span=180.,caps=False)
    f.lathe(STONE,0,0,h,[(-.195,r-.03),(-.162,r-.074),(-.06,r-.081),
                         (.028,r-.043),(.044,roof),(-.195,r-.03)][::-1],facets*4,span=180.,caps=False)
    for i in range(2*facets+1):
        t=f.sub(a=90.*i/facets)
        last=None
        for k in range(12):
            beta=pi*.5*k/11.
            v=((roof+.073)*cos(beta),0,h+.056+(rise+.458)*sin(beta))
            if last:
                t.rod('LeadStone',last,v,.022,c=.87,n=5)
            last=v


def sanctuary(p,b,g):
    """The east end of the nave faces positive X."""
    f=p.sub(HALF,0,0,-90)
    q=b.sub(HALF,0,0,-90)
    t=g.sub(HALF,0,0,-90)
    # Each semi-dome meets a short length of vault between its spring and
    # the end wall. Short masonry cheeks continue the large supports.
    length=EAST_BASE-INNER
    for x,r,spring,top,thick,facets,light_width in (
            (0.,3.274,3.097,ARM_BASE,.841,9,.818),
            (-BAY,2.109,3.623,SHOULDER,.643,7,.684),
            (BAY,2.109,3.623,SHOULDER,.643,7,.684)):
        centre=x
        fy=INNER+length*.5
        u=p.sub(fy,centre,0,-90)
        v=b.sub(fy,centre,0,-90)
        outside=r+thick
        u.spandrel(BRICK,0,0,spring,r,length,top,n=28)
        v.spandrel('Collision',0,0,spring,r,length,top,n=16)
        for s in (-1,1):
            solid(u,v,WALL,s*(r+.5*thick),0,0,thick,length,top)
            dado(u.sub(s*r,0,0,90*s),length,m=CELADON if not x else STRATA)
        u.arch(STONE,0,-length/2,spring,r,.193,.211,n=28)
        # Stone front conceals the narrow shoulder between adjoining apses.
        end=p.sub(EAST_BASE,centre,0,-90)
        bk=b.sub(EAST_BASE,centre,0,-90)
        glass=g.sub(EAST_BASE,centre,0,-90)
        shell(end,bk,glass,r,spring,r,thick,facets,light_width,
              (facets//2-2,facets//2,facets//2+2),BRECCIA if not x else CELADON)
        if x:
            u.slab(LEAD,0,0,top+.019,2*outside+.13,length+.214,.164,c=.84)
            u.box(STONE,0,.5*length,top-.342,2*outside,.129,.136)
        # Vertical weather face behind the cap protects the lead returns.
        u.arch(BRICK,0,.5*length+.007,spring,r,.191,.492,n=24,rise=r)
        u.arch(LEAD,0,.5*length+.044,spring,r+.407,.252,.091,n=24,rise=r+.396)
    # Extend the central pediment to the top of the projecting main apse.
    # Avoid a low-set light behind the conch by lifting its sill.
    pediment(f.sub(0,EAST_BASE-HALF-WIDTH*.5),q.sub(0,EAST_BASE-HALF-WIDTH*.5),
             t.sub(0,EAST_BASE-HALF-WIDTH*.5))
    # Cover the remaining length beyond the end of the arm barrel.
    for part,material in ((f,LEAD),(q,'Collision')):
        part.arch(material,0,(EAST_BASE-EDGE)*.5+WIDTH*.5,ARM_BASE,ARM,
                  EAST_BASE-EDGE+.078,1.05,n=28)
    for s in (-1,1):
        left=3.274+.841
        right=BAY-2.109-.643
        outer=BAY+2.109+.643
        for start,stop in ((left,right),(outer,EDGE)):
            w=stop-start
            x=s*(start+stop)*.5
            y=(EAST_BASE-HALF)*.5
            solid(f,q,WALL,x,y,0,w,EAST_BASE-INNER,SHOULDER)
            f.box('Limestone',x,y+.5*(EAST_BASE-INNER),0,w,.171,.436,c=.86)
            f.slab(LEAD,x,y,SHOULDER+.023,w+.15,EAST_BASE-INNER+.188,.137,c=.94)
        x=s*(left+ARM)*.5
        solid(f,q,BRICK,x,0,ARM_BASE,left-ARM,WIDTH,SHOULDER-ARM_BASE)


def exedra(p,b,g):
    """Rounded southern projection, based on a trace in the proposed plan."""
    r=2.476
    f,q,t=(part.sub(0,EDGE) for part in (p,b,g))
    shell(f,q,t,r,3.44,r,.704,7,.888,(3,),CELADON)
    f.arch(BRICK,0,.014,3.44,r,.101,.431,n=24)
    f.arch(LEAD,0,.092,3.44,r+.418,.186,.053,n=24)
    # Keep the inside curved rather than dividing it off from the main floor.
    f.lathe(BRECCIA,0,0,.0,[(0,r-.298),(.372,r-.296),(.372,r-.037),(.0,r-.037)][::-1],48,span=180,caps=False)
    f.lathe(STONE,0,0,.0,[(.373,r-.307),(.46,r-.327),(.483,r-.294),(.483,r),(.37,r)][::-1],48,span=180,caps=False)
    q.lathe('Collision',0,0,.0,[(0,r-.299),(.49,r-.299),(.49,r),(0,r)][::-1],24,span=180,caps=False)


def porch(p,b,g):
    """North stoá, on the same floor as the church."""
    line=COLONNADE+.426
    z=3.823
    h=4.548
    ends=[WEST+.277,-13.31,-10.472,-7.869,-5.01,-.623,2.106,4.974]
    for x in ends:
        column(p,b,x,line,0,z,.198,'FG_Marble','Carved',colour=.879)
    for x0,x1 in zip(ends,ends[1:]):
        width=x1-x0
        x=(x0+x1)*.5
        p.box(STONE,x,line,z,width+.04,.44,.22,c=.91)
        p.box(BRICK,x,line,z+.223,width+.04,.574,.441,c=.927)
        p.box(STONE,x,line,h-.054,width+.114,.67,.149,c=.87)
        for j in range(8):
            p.sub(x0+(j+.5)*width/8,line-.264,z+.459,45).box(BRICK,0,0,0,.161,.161,.165,c=.87)
        if width>3.5:
            # West of the axis the porch deliberately leaves room to turn.
            p.beam('Bronze',(x0,line,z-.06),(x1,line,z-.06),.049,.065,c=.82)
    # Close the western end except for a light. The eastern part carries
    # on to a smaller sheltered bay as on the old ground-plan hypothesis.
    d=-EDGE-COLONNADE
    y=(COLONNADE-EDGE)/2
    f,q,t=(k.sub(WEST+.248,y,0,90) for k in (p,b,g))
    pierced(f,q,t,d,.493,h,[(.26,.689,1.241,2.896)])
    f,q,t=(k.sub(8.145,COLONNADE+.26,0,180) for k in (p,b,g))
    pierced(f,q,t,EDGE-4.51,.524,h,[(-1.78,.744,1.734,3.08),(1.78,.744,1.734,3.08)])
    f,q,t=(k.sub(EDGE-.25,y,0,-90) for k in (p,b,g))
    pierced(f,q,t,d,.50,h,[(0,.686,1.553,2.754)])
    a=WEST-.278
    z0=4.68
    x1=EDGE+.293
    run=-COLONNADE-EDGE+.506
    y0=COLONNADE-.303
    y1=y0+run
    # Close both sloping ends of the covered walk below the lead sheets.
    for x in (WEST+.248,EDGE-.25):
        for f,m in ((p,WALL),(b,'Collision')):
            f.sub(x,y,0,90).profile(m,[(-d/2,h-.01),(d/2,h-.01),
                (d/2,h+.889*(-EDGE-y0)/run),(-d/2,h+.889*(COLONNADE-y0)/run)],0.,.49)
    # Narrow courses fall away from the church, onto the garden side.
    for f,m in ((p,LEAD),(b,'Collision')):
        f.profile(m,[(a,z0-.073),(x1,z0-.073),(x1,z0),(a,z0)],y0,.133)
        f.face(m,[(a,y0,z0),(x1,y0,z0),(x1,y1,z0+.889),(a,y1,z0+.889)])
        f.face('FG_Brick' if m==LEAD else m,
               [(a,y0,h),(a,y1,h+.889),(x1,y1,h+.889),(x1,y0,h)])
        f.face(m,[(a,y0,z0),(a,y0,h),(x1,y0,h),(x1,y0,z0)])
        for x in (a,x1):
            v=[(x,y0,h),(x,y0,z0),(x,y1,z0+.889),(x,y1,h+.889)]
            f.face(m,v if x==a else v[::-1])
    for i in range(43):
        x=a+.051+(x1-a-.102)*i/42
        p.rod('LeadStone',(x,y0,z0+.011),(x,y1,z0+.9),.022,n=6,c=.933)
        p.beam('Cedar',(x,y0,h-.041),(x,y1,h+.84),.092,.132,c=.81)
    for x in (-12.,-8.,-.5,5.):
        p.rod('RainCopper',(x,y0,z0-.044),(x,y0-.464,z0-.153),.069,n=9)


def foundation(f,b):
    # Finish the two entrance flights in the actual court coordinate system.
    floor(f,b,STONE,(WEST+EAST_BASE)*.5,0,NAOS,EAST_BASE-WEST,EDGE*2,.403,.92)
    floor(f,b,PAVING,(WEST+EDGE)*.5,(COLONNADE-EDGE)*.5,NAOS,EDGE-WEST,-COLONNADE-EDGE,.404,.83)
    for a,x,y,r in ((-90,EAST_BASE,0,4.29),(-90,EAST_BASE,-BAY,2.871),
                    (-90,EAST_BASE,BAY,2.871),(0,0,EDGE,3.298)):
        for part,material in ((f,STONE),(b,'Collision')):
            piece=part.sub(x,y,0,a)
            pts=[(r*cos(pi*i/48),r*sin(pi*i/48)) for i in range(49)]
            piece.floorpoly(material,pts,NAOS,.412,c=.89)
    # Recessed side thresholds and the wide, shared landing.
    for x,y,a,run,w in STEPS:
        stairs(f.sub(x,y,0,a),b.sub(x,y,0,a),w,NAOS,run,2)
    floor(f,b,STONE,-16.247,0,NAOS,.157,7.113,.343)
    for s in (-1,1):
        stairs(f.sub(-17.29,s*4.67,0,-90),b.sub(-17.29,s*4.67,0,-90),2.044,NAOS,1.11,2)


def enclose():
    leaves()
    p,b=pair('Westwork')
    g=frame('ChurchLight',cast=False,df=False)
    p,b,g=(piece.sub(z=NAOS) for piece in (p,b,g))
    westwork(p,b,g)
    lateral(p,b,g)
    finish(p,b)
    p,b=pair('Eastwork')
    foundation(p,b)
    p,b=p.sub(z=NAOS),b.sub(z=NAOS)
    sanctuary(p,b,g)
    exedra(p,b,g)
    porch(p,b,g)
    finish(p,b,g)

"""The south-west offering mosaic above the bronze doors.

Measured dimensions are separated from the interpretive colour plate,
letter outlines, ornamental repeats and plaster return profiles. For the
photograph, published readings and reconstruction limits see the sources.
"""
from math import pi,cos,sin
import numpy as np
from shapely.geometry import Polygon,box
from shapely.affinity import scale,translate
from shapely.ops import unary_union
from archscript import form,WIDTH
from mason import surfaces
from mosaic import original
from stonework import inspection
from tympana import (GOLD,GILT,RED,NAVY,BLACK,TURQUOISE,BAND,
                     sheet,submit,field,flat,circ,lozenge)

BASE=6.45
HEIGHT=3.048
R=2.4384
SPRING=BASE+HEIGHT-R
BACK=.575
DEPTH=1.83
FRONT=BACK+DEPTH
REPEATS=20
SECTORS=REPEATS*4
HALF=2.874
RUBY=(113,10,8)
MOSS=(4,17,14)
AZURE=(35,139,251)

def lunette(radius,base):
    angles=np.linspace(pi,0.,SECTORS+1)
    return Polygon([(-radius,base),(radius,base)]+[
        (-radius*cos(a),SPRING+radius*sin(a)) for a in angles])

def titles():
    """Broken vertical lines and ligated pairs on either side of the gifts.

    The last two letters in Justinian's title follow the visible forms and
    the transcription in Athanor, including the unusual spelling.
    """
    signs=[]
    def line(x,top,groups,dy=.103):
        for i,group in enumerate(groups):
            height=dy*.875
            weights=[WIDTH[c] for c in group]
            span=min(.119,height*sum(weights))
            start=x-span*.5
            for c,w in zip(group,weights):
                width=span*w/sum(weights)
                z=top-i*dy-height
                # A second squeeze by WIDTH would make the iota only 3 mm
                # wide. Keep its upright at just over one row of glass.
                shape=form(c)
                if c=='Ι':
                    shape=scale(shape,2.7,1.,origin=(.5,.5))
                letter=scale(shape,width,height,origin=(0.,0.))
                letter=letter.buffer(.00085,join_style=2,mitre_limit=1.4)
                signs.append(translate(letter,start,z))
                start+=width
    line(-2.025,8.276,'ΙΟΥϹΤΙΝΙΑΝΟϹ')
    line(-1.895,8.276,['Ο','Α','Ο','Ι','Δ','Ι','Μ','ΟϹ','Β','Α','ϹΙ','ΛΕ','ΙΕ'],.096)
    line(1.861,8.265,'ΚωΝϹΤΑΝΤΙΝΟϹ')
    line(1.974,8.265,'ΟΕΝΑΓΙΟΙϹ')
    line(2.078,8.131,'ΜΕΓΑϹΒΑϹ')
    for i,c in enumerate('ΙΛΕΥϹ'):
        line(2.037+.069*i,7.286,c,.094)
    return unary_union(signs).simplify(.000093)

WIDTH_ART=4.899
HEIGHT_ART=3.303
BASE_V=.959
MARGIN=.052

def scene():
    """Locate the four figures, gifts and monograms on the 3:2 colour study.

    The paths here are in 768 by 512 plate units. They only control where
    the transition into the local glass begins. The source remains intact.
    """
    def path(coords):return Polygon(coords)
    left=path([(172,165),(153,171),(137,180),(124,196),(106,236),(104,254),
               (111,270),(125,282),(118,378),(123,440),(142,442),(144,460),
               (158,465),(216,466),(219,461),(198,443),(221,437),(222,411),
               (217,386),(241,386),(234,249),(255,254),(278,243),(298,241),
               (297,203),(268,166),(207,174)])
    right=path([(554,177),(524,162),(480,185),(479,231),(514,249),(544,261),
                (551,280),(543,333),(550,338),(547,404),(550,437),(567,443),
                (558,462),(562,465),(626,465),(630,444),(653,439),(650,334),
                (658,333),(656,228),(637,181),(616,165)])
    seat=path([(330,141),(309,185),(317,233),(299,247),(274,267),(275,410),
               (311,459),(499,459),(499,428),(492,398),(493,262),
               (448,229),(443,180),(424,141),(407,126),(359,126)])
    halos=[circ(x,y,r,60) for x,y,r in ((383,90,49),(187,140,43),(576,140,43),
           (287,96,26),(481,96,26),(303,254,26),(464,254,26),(247,199,42))]
    cross=box(243,133,252,159).union(box(239,138,257,145))
    from shapely.affinity import affine_transform
    shapes=unary_union([left,right,seat,cross,*halos])
    return affine_transform(shapes,[WIDTH_ART/768.,0.,0.,-HEIGHT_ART/512.,
                                    -WIDTH_ART*.5,BASE+BASE_V*HEIGHT_ART])

def glass(p):
    import shapely
    import donor_glass
    mat=original('Vestibule')
    outer=lunette(R,BASE)
    inside=lunette(R-MARGIN,BASE+MARGIN)
    # Remove nearly collinear points where two serif strokes meet. Use
    # these same outlines for the glass cutouts and the inserted letters.
    writing=titles()
    assert inside.contains(writing),writing.difference(inside).bounds
    # The reds at the edge are separate tesserae in the same plane. Four
    # courses of ground darken from the feet towards the back of the scene.
    ground=BASE+HEIGHT_ART*(BASE_V-388./512.)
    pitch=(ground-BASE-MARGIN)*.25
    greens=[(115,100,29),(83,82,29),(55,69,27),(30,56,24)]
    lower=[(tint,box(-R,BASE+MARGIN+i*pitch,R,BASE+MARGIN+(i+1)*pitch))
           for i,tint in enumerate(greens)]
    paper=scene()
    inner=paper.buffer(.008,quad_segs=3).intersection(inside)
    field_end=paper.buffer(.073,quad_segs=4).intersection(inside)
    assert not writing.intersects(inner),writing.intersection(inner).bounds
    # Replace pigment inside the two imperial haloes. Preserve the field
    # and lettering, with a single surface all the way through the join.
    portraits=donor_glass.layout(WIDTH_ART,HEIGHT_ART,BASE_V+BASE/HEIGHT_ART)
    openings=unary_union([part[0] for part in portraits])
    assert inner.covers(openings),openings.difference(inner).bounds
    # Use an actual strip on the face, avoiding any coincident decal.
    # The narrow transition needs its own cuts to follow the silhouettes.
    band=field_end.difference(inner)
    px,pz=np.meshgrid(np.linspace(-R,R,39),np.linspace(BASE,BASE+HEIGHT,28))
    squares=shapely.box(px[:-1,:-1],pz[:-1,:-1],px[1:,1:],pz[1:,1:])
    pieces=shapely.intersection(squares.ravel(),band)
    cuts=[inner.difference(openings),inside.difference(field_end)]+[b for b in pieces if b.area>1.e-9]
    colors=[]
    for tint,area in field(inside.difference(writing),lower,GOLD):
        for part in cuts:
            if area.intersects(part):colors.append((tint,area.intersection(part)))
    def show(cells,ink=False,rim=False):
        if ink:
            # Solve the small triangles in the serif corners before the
            # polygon fill. A straight ear cut can run the length of a
            # stroke within a few microns of its long edge.
            from shapely.ops import triangulate
            from archscript import polygons
            detail=[]
            for color,area in cells:
                for poly in polygons(area):
                    parts=[t for t in triangulate(poly) if poly.covers(t)]
                    detail.extend((color,t) for t in parts)
                    detail.append((color,poly.difference(unary_union(parts))))
            cells=detail
        xy,rgb,tri=sheet(cells)
        x,z=xy.T
        points=shapely.points(x,z)
        d=shapely.distance(points,paper)
        alpha=np.clip((.073-d)/.065,0.,1.)
        alpha=alpha*alpha*(3.-2.*alpha)
        # The lower lines are outside the emblems. Clamp the uncovered art
        # as well to guarantee there is no wrap into the neighbours.
        art=np.clip(np.column_stack((.5+x/WIDTH_ART,BASE_V-(z-BASE)/HEIGHT_ART)),.002,.998)
        if ink or rim:
            art[:]=(.5,-2. if rim else -1.)
            alpha[:]=1.
        # Keep small corners of the incised letters as precise as the
        # exported world coordinate grid. Discard only whole texture repeats.
        world=np.column_stack((x+p.x,-z)).astype('f4').astype('f8')
        tile=np.asarray(surfaces[mat]['metres'])
        uv=world-np.round([p.x/tile[0],-SPRING/tile[1]])*tile
        submit(p,mat,np.column_stack((x,np.full_like(x,BACK),z)),tri,rgb,
               uv=uv,alpha=alpha,art=art)
    show(colors)
    donor_glass.lay(p,BACK,portraits)
    show([(GOLD,writing)],True)
    # The trim shares the same continuous metric chart and the same joints.
    show([(RUBY,outer.difference(inside))],rim=True)

def chain(x,y,w,h):
    """Four round leaves around a square. Corners link adjacent squares."""
    for a,b in ((1,0),(0,1),(-1,0),(0,-1)):
        cx=x+a*.181*w
        cy=y+b*.181*h
        yield GILT,circ(cx,cy,.119*h,12)
        yield BLACK,circ(cx,cy,.161*h,12)
    yield GILT,box(x-.129*w,y-.129*h,x+.129*w,y+.129*h)
    yield BLACK,box(x-.174*w,y-.174*h,x+.174*w,y+.174*h)

def vault_pattern():
    """A single pair of repeats across the barrel, in unrolled metres."""
    width=pi*R/REPEATS
    rim=.154
    depth_steps=5
    h=(DEPTH-2.*rim)/depth_steps
    cells=[]
    span=2*width
    for d in (0.,DEPTH-rim):
        # Spaced black square beads in a chain of red and gold lozenges.
        for i in range(4):
            a=width*i*.5
            cx=a+.25*width;cy=d+rim*.5
            details=[(BLACK,box(cx-.019,cy-.019,cx+.019,cy+.019)),
                     (GOLD,lozenge(cx,cy,width*.174,rim*.28)),
                     (RUBY,lozenge(cx,cy,width*.215,rim*.42)),
                     (GOLD,lozenge(cx,cy,width*.25,rim*.48))]
            cells.extend(field(box(a,d,a+.5*width,d+rim),details,NAVY))
    for i in range(2):
        for j in range(depth_steps):
            x=(i+.5)*width
            y=rim+(j+.5)*h
            tablet=box(i*width,rim+j*h,(i+1)*width,rim+(j+1)*h)
            details=[]
            for a in (i*width,(i+1)*width):
                for b in (rim+j*h,rim+(j+1)*h):
                    details.extend([(GILT,box(a-.024,b-.019,a+.024,b+.019)),
                                    (RUBY,lozenge(a,b,.066,.053))])
                    for u in (.41,.71):
                        px=a+u*(x-a)
                        py=b+u*(y-b)
                        details.extend([(MOSS,box(px-.012,py-.011,px+.012,py+.011)),
                                        (BLACK,box(px-.031,py-.025,px+.031,py+.025))])
            # The central ornament sits in front of the links.
            if (i+j)%2:
                middle=[(GOLD,box(x-.043,y-.038,x+.043,y+.038)),
                        (BLACK,box(x-.069,y-.059,x+.069,y+.059)),
                        (GILT,lozenge(x,y,.131,.112)),
                        (RUBY,lozenge(x,y,.164,.136))]
            else:middle=list(chain(x,y,width,h))
            cells.extend(field(tablet,middle+details,(167,96,51)))
    # Never span a chord with a single triangle. At both lips these
    # divisions match the profile of the lunette, without a floating rim.
    steps=2*SECTORS//REPEATS
    slices=[box(span*i/steps,0.,span*(i+1)/steps,DEPTH) for i in range(steps)]
    return sheet([(t,shape.intersection(slab)) for t,shape in cells
                  for slab in slices if shape.intersects(slab)])

def vault(p):
    xy,rgb,tri=vault_pattern()
    repeats=REPEATS//2
    d=pi*R/repeats
    x,y=xy.T
    s=(x[None,:]+d*np.arange(repeats)[:,None]).ravel()
    v=np.tile(y,repeats)
    a=np.clip(s/R,0.,pi)
    j=np.minimum(np.floor(a*SECTORS/pi),SECTORS-1)
    f=a*SECTORS/pi-j
    start=j*pi/SECTORS;end=start+pi/SECTORS
    x=-R*((1.-f)*np.cos(start)+f*np.cos(end))
    z=SPRING+R*((1.-f)*np.sin(start)+f*np.sin(end))
    n=np.column_stack((np.cos(a),np.zeros_like(a),-np.sin(a)))
    q=(tri[None,:,:]+(np.arange(repeats)*len(xy))[:,None,None]).reshape(-1,3)
    submit(p,BAND,np.column_stack((x,BACK+v,z)),q,np.tile(rgb,(repeats,1)),
           normal=n,uv=np.column_stack((s,v)))

def outer_arch(p):
    # Face of the arch. Radial stations shared with the barrel are
    # particularly important at the crown, seen from directly below.
    def segment(radius,a):
        return (-radius*cos(a),SPRING+radius*sin(a))
    def ring(i,r,t):
        a=i*pi/SECTORS;b=(i+1)*pi/SECTORS
        return Polygon([segment(r,a),segment(t,a),segment(t,b),segment(r,b)])
    cells=[]
    for i in range(SECTORS):
        a=(i+.5)*pi/SECTORS
        edge=ring(i,R,R+.224)
        def diamond(height,length):
            c=R+.112
            return Polygon([segment(c-height,a),segment(c,a-length/c),
                            segment(c+height,a),segment(c,a+length/c)])
        x,z=segment(R+.112,a)
        ink=[(MOSS,circ(x,z,.011,8)),(GILT,diamond(.043,.032)),
             (RUBY if i%2 else TURQUOISE,diamond(.073,.051)),
             (GOLD,diamond(.099,.056))]
        cells.extend(field(edge,ink,NAVY))
        cells.append((GILT,ring(i,R+.224,R+.247)))
        cells.append((RUBY,ring(i,R+.247,R+.27)))
    # The corner ornaments are conjectural extensions of the surviving
    # linked motifs visible in the soffit and the two upper spandrels.
    rest=box(-HALF,SPRING,HALF,10.662).difference(lunette(R+.27,SPRING-.04))
    step=2*HALF/14.
    for j in range(9):
        for i in range(14):
            x=-HALF+step*(i+.5)
            z=SPRING+step*(j+.5)
            patch=box(x-.5*step,z-.5*step,x+.5*step,z+.5*step).intersection(rest)
            if patch.area<1.e-8:continue
            if (i+j)%2:
                centre=[(GOLD,circ(x,z,.033)),(NAVY,circ(x,z,.066)),
                        (GILT,circ(x,z,.107)),(RED,circ(x,z,.125))]
            else:centre=list(chain(x,z,step,step))
            cells.extend(field(patch,centre,GOLD))
    flat(p,cells,FRONT)

def returns(p):
    # Stepped blue and pale returns descend to the sill. The leaves are
    # incised in the return, with horizontal ledges above and below them.
    mid=(HALF+R)/2
    for sign in (-1,1):
        # In this frame +Y faces inwards. Local X advances as sign*depth.
        angle=sign*90.
        f=p.sub(sign*R,BACK+DEPTH*.5,BASE,angle)
        height=SPRING-BASE
        w=HALF-R
        side=p.sub(sign*HALF,BACK+DEPTH*.5,0.,-angle)
        side.face('GoldVault',[(-DEPTH*.5,0,SPRING),(-DEPTH*.5,0,10.662),
                               (DEPTH*.5,0,10.662),(DEPTH*.5,0,SPRING)])
        p.box('Chalk',sign*mid,(BACK+FRONT)*.5,BASE,w,DEPTH,height,
              omit=(int(sign<0),2,3,5))
        for v in (0.,height-.07):
            f.box('Proconnesian',0.,-.195,v,DEPTH+.089,.477,.07,.009)
            if v==0.:
                f.box('Chalk',0.,-.195,v+.018,DEPTH+.105,.495,.027,.005)
        # The two short faces continue the same vine around each corner.
        # For the spiral and berries see the Myrabella photograph.
        from plaster_vine import relief,ovolo
        for q,n,width in ((f,4,DEPTH),(p.sub(sign*mid,FRONT,BASE),1,w)):
            q.face('Chalk',[(-width*.5,0.,.07),(-width*.5,0.,height-.07),
                            (width*.5,0.,height-.07),(width*.5,0.,.07)],c=AZURE)
            ovolo(q,width,height-.035)
            for k in range(n):
                relief(q,width*(k/n-.5),.07,width/n,height-.14,grapes=(k+sign)%3==0)

def build(p,w):
    recipe=surfaces['GoldVault']
    surfaces[BAND]=dict(recipe,color=[x*y for x,y in zip(recipe['color'],(1.,2.,6.))])
    p.box('GoldVault',0,.516,5.823,w,.118,6.574,omit=(3,))
    outside=box(-w*.5,5.823,w*.5,12.397).difference(lunette(R,BASE))
    flat(p,[(GOLD,outside)],BACK)
    glass(p)
    vault(p)
    outer_arch(p)
    returns(p)
    views(p)

def views(p):
    inspection('Offerings',[
        ['Donors',p.x,34.245,0.,65.42,-90.,3.9,True,False,61.5],
        ['FromTheDoor',p.x,34.202,0.,51.,-90.,2.5,True,False,95.],
        ['Threshold',p.x,34.81,0.,60.86,-90.,2.1,True,False,57.],
        ['OffCentre',p.x-.879,34.15,0.,64.56,-73.,2.1,True,False,56.],
        ['Lamp',p.x,34.245,0.,65.42,-90.,2.66,True,True,61.5]])
    inspection('DonorFlight',[
        ['Offering',p.x,34.294,6.228,1.0,-90.,3.1,True,False,96.],
        ['Church',p.x-1.53,33.733,6.239,.9,-90.,2.2,True,False,100.],
        ['City',p.x+1.53,33.733,6.239,.9,-90.,2.2,True,False,100.],
        ['Mother',p.x,33.94,6.38,0.,-90.,2.2,True,False,96.],
        ['Child',p.x,33.17,6.677,.6,-90.,2.2,True,False,54.],
        ['Soffit',p.x,34.15,5.72,47.,-90.,2.31,True,False,97.],
        ['Return',p.x-.933,33.488,5.137,-1.,-152.,2.2,True,False,76.]])

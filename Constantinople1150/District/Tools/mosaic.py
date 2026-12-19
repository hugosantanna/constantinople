"""Continuous tessellated wall and vault linings, in metres.

The backing stops at the front edges. UV0 tiles the gold, its slopes and
its reflectance on a single mesh. UV1 projects the subject. Vertex alpha
represents the proportion of the glass that carries the figure's colour.
"""
from mason import ART,TEXTURES,Frame,Piece,matfactors,surfaces,shade,unit
from transfer import inject
from math import acos,cos,sin,pi,radians,hypot,ceil,sqrt
from bisect import bisect_right

def register(key,texture=None):
    name='Panel_'+key
    surfaces[name]=dict(surfaces['GoldVault'],mosaic=texture or name+'_C')
    return name

def ramp(d,width=.312):
    if d<=0.:return 0.
    if d>=width:return 1.
    k=d/width
    return k*k*(3.-2.*k)

def uv(u,v):
    # Keep unmapped vertices inside the source texture. The gold ground
    # continues across these vertices using its own physical coordinates.
    return (min(.998,max(.002,u)),min(.998,max(.002,v)))

def quad(p,mat,corners):
    points,ns,tiles,pigment,tint=zip(*corners)
    p.face(mat,points,c=tint,normal=ns,uv=tiles,detail=pigment)

def axis(a,b,d):
    n=max(1,ceil((b-a)/d))
    return [a+(b-a)*i/n for i in range(n+1)]

def wall(p,mat,y,z,width,thickness,height,projection,back='GoldVault',step=.076,relief=None,offset=0.):
    """Replace the complete +Y side, including the undecorated margins."""
    p.box(back,0,y,z,width,thickness,height,omit=(3,))
    face=y+thickness*.5
    u,v=matfactors(mat)
    xs=axis(-width*.5,width*.5,step)
    prev=[]
    for t in axis(z,z+height,step):
        row=[]
        for x in xs:
            art,mix=projection(x,t)
            depth=0.;n=(0.,1.,0.)
            if relief:
                depth=relief(x,t)
                # Finite differences of the continuous cove section.
                a=relief(x+.001,t)-relief(x-.001,t)
                b=relief(x,t+.001)-relief(x,t-.001)
                n=unit((a,.002,b))
            row.append(((x,face-depth,t),n,((x+offset)/u,-t/v),art,shade(.96,alpha=mix)))
        if prev:
            for j in range(len(xs)-1):
                quad(p,mat,(prev[j],row[j],row[j+1],prev[j+1]))
        prev=row

def original(key,asset=None):
    """One authored colour plate. Keep the plate and the tile UVs independent."""
    mat='Panel_'+key
    if mat not in surfaces:
        inject(mat+'_C',ART/'Original'/((asset or key)+'.png'))
        register(key)
    return mat

def lunette(p,key,y,z,width,thickness,height,spring,r,rise):
    # Fractions of each unrolled plate at the left / right springer and
    # crown. Keep the baseline clear of the lintel and the feet intact.
    royal=key=='RoyalLunette'
    u0,v0,du,dv=(.499,.961,.496,.84) if royal else (.5,.948,.489,.908)
    def scene(x,t):
        s=x/r
        h=(t-spring)/rise
        distance=(1.-hypot(s,max(0.,h)))*min(r,rise)
        side=ramp(distance,.107)
        base=ramp(t-spring,.114)
        return uv(u0+du*s,v0-dv*h),side*base
    wall(p,original(key),y,z,width,thickness,height,scene,step=.046)

def gate(p,width,depth,z,high):
    w=3.738
    h=1.5*w
    foot=z+(high-z-h)*.44
    def scene(x,t):
        # Follow the silhouette of the halo and the long chiton. Gold
        # returns around the figure before reaching any masonry junction.
        u=.5+x/w
        v=1.-(t-foot)/h
        half=.967+.242*ramp(v-.132,.282)-.319*ramp(v-.49,.34)
        half+=.183*ramp(v-.818,.132)
        alpha=ramp(half-abs(x),.285)*ramp(h*v,.222)*ramp(h*(1.-v),.212)
        return uv(u,v),alpha
    wall(p,'Panel_Chalkites',0,z,width,depth,high-z,scene,'PaleBrick')

# Thin coloured courses are in the plane of the other tesserae. The
# crown has a separate interpretation and retains the original glass ground.
_COURSES=[(5.555,(245,243,239)),(5.594,(245,243,239)),
          (5.612,(33,66,224)),(5.727,(33,66,224)),
          (5.749,(234,217,167)),(5.813,(234,217,167)),
          (5.832,(127,22,27)),(5.979,(127,22,27)),
          (5.994,(228,222,192)),(6.031,(228,222,192)),
          (6.048,(18,52,196)),(6.174,(18,52,196)),
          (6.193,(245,243,239))]
_RADII=[r for r,_ in _COURSES]
def course(r):
    i=bisect_right(_RADII,r)
    if not i or i>=len(_RADII):return (245,243,239)
    a,low=_COURSES[i-1]
    b,high=_COURSES[i]
    return tuple(round(x+(y-x)*(r-a)/(b-a)) for x,y in zip(low,high))

# Tape measurements follow the curved surface. The plate landmarks refer
# to a 600 by 900 grid over the original uncut artwork. In metres measured
# downwards from the top of the halo. Mango and Hawkins, table on p. 118.
# A slightly smaller scale at the top is a feature of the original.
APSE_LEVELS=((0.,22.),(.230,65.),(.76,168.),(1.04,231.),(1.158,254.),
             (1.498,318.),(3.148,621.),(4.62,831.),(4.89,876.))
def level_down(d):
    i=1
    while i<len(APSE_LEVELS)-1 and d>APSE_LEVELS[i][0]:i+=1
    lo,v=APSE_LEVELS[i-1]
    hi,w=APSE_LEVELS[i]
    return v+(w-v)*(d-lo)/(hi-lo)

def outside(x,y,rings):
    """Distance to the union of drawn outlines. Negative under the subject.
    The control points are on unrolled art in the units of the study plate.
    This gives the glass full coverage right up to the outer fillets, even
    where gold passes back between a garment and the staff or throne."""
    nearest=float('inf')
    for ring in rings:
        inside=False
        x0,y0=ring[-1]
        best=1.e9
        for x1,y1 in ring:
            u,v=x1-x0,y1-y0
            a,b=x-x0,y-y0
            if (y0>y)!=(y1>y) and a<u*b/v:inside=not inside
            k=min(1.,max(0.,(a*u+b*v)/(u*u+v*v)))
            best=min(best,(a-u*k)**2+(b-v*k)**2)
            x0,y0=x1,y1
        nearest=min(nearest,(-1 if inside else 1)*sqrt(best))
    return nearest

# The Virgin and Christ, cushion, gems and footstool. Follow the metal
# fittings separately from the posts. The gold shows through the gaps.
_MARY=(
 ((244,170),(203,200),(183,227),(157,295),(144,305),(143,323),
  (123,348),(108,393),(133,525),(140,589),(132,749),(445,754),
  (447,710),(460,693),(459,643),(472,633),(447,525),(439,398),
  (430,352),(419,341),(413,283),(396,229),(366,194),(334,173)),
 ((34,450),(48,427),(73,407),(111,398),(440,398),(477,401),(507,411),
  (524,432),(532,452),(522,472),(536,480),(546,498),(537,512),
  (531,520),(543,541),(535,556),(536,590),(35,590),(35,551),(29,541),
  (43,519),(26,498),(32,484),(46,473)),
 ((66,578),(120,578),(118,773),(87,805),(74,810),(74,777),(62,774)),
 ((462,581),(515,581),(513,753),(461,755)),
 ((51,824),(124,747),(533,748),(534,807),(451,878),(50,876)))
def rim(x,y):
    if not (-20.<x<620. and -20.<y<920.):return 0.
    gap=min(hypot(x-294.,y-125.)-105.,outside(x,y,_MARY))
    # About three courses of glass beyond a contour. The fragment shader
    # detects the warm ground only inside the narrow transition region.
    return ramp(28.-gap,31.)

def apse_colour(across,below):
    import apse
    y=level_down(below+apse.MOSAIC_HEIGHT*.5)
    v=y/900
    # The nimbus, head, crown of the Child and footrest have independent
    # transverse scales. No projection of the art onto the grille or roof.
    throne=ramp(y-298,140)
    centre=294.-8.5*throne
    halo=1.04/210.
    child=.565/111.
    scale=halo+(child-halo)*ramp(y-156.,92.)
    scale+=(apse.MOSAIC_WIDTH/517.-child)*throne
    scale+=(2.34/396.-apse.MOSAIC_WIDTH/517.)*ramp(y-719.,92.)
    head=ramp(y-61.,32.)*ramp(195.-y,38.)*(1.-ramp(abs(across)-.132,.244))
    scale+=(.25/59.-scale)*head
    u=(centre+across/scale)/600.
    return uv(u,v),rim(600.*u,y)*ramp(min(v,1.-v),.012)*ramp(min(u,1.-u),.021)

def cap(p,key,z,r,h,columns,rows,start,span):
    """Single inward-facing ellipsoid mesh, including a closed polar fan."""
    assert key=='Crown'
    mat=original('Pantokrator')
    u,v=matfactors(mat)
    count=columns
    levels=[i*pi*.5/rows for i in range(rows+1)]
    levels=sorted(set(levels+[acos(q/r) for q in _RADII+axis(5.28,5.539,.024)]))
    # Accumulate along the actual elliptical section. Near the bottom
    # a planar mapping would reduce vertical tessera size to zero.
    length=[0.]*len(levels)
    for i in range(len(levels)-2,-1,-1):
        a,b=levels[i:i+2]
        length[i]=length[i+1]+hypot(r*(cos(b)-cos(a)),h*(sin(b)-sin(a)))

    prev=[]
    for i,theta in enumerate(levels):
        pole=i==len(levels)-1
        rr=0. if pole else r*cos(theta)
        rise=z+h*sin(theta)
        rgb=course(rr)
        row=[]
        for j in range(count+1):
            t=radians(start+span*j/count)
            x,y=rr*cos(t),rr*sin(t)
            normal=unit((-h*cos(theta)*cos(t),-h*cos(theta)*sin(t),-r*sin(theta)))
            tiles=(length[i]*cos(t)/u,length[i]*sin(t)/v)
            art=uv(.493+.473*y/5.33,.498+.479*x/5.33)
            alpha=ramp(5.471-rr,.105)
            row.append(((x,y,rise),normal,tiles,art,(*rgb,round(alpha*255.))))
        if prev:
            for j in range(count):
                top=[row[j]] if pole else [row[j],row[j+1]]
                quad(p,mat,(*top,prev[j+1],prev[j]))
        prev=row

def source(key,paint=False):
    """Only project the licensed record. Originals stay intact."""
    mat='Panel_'+key
    if mat not in surfaces:
        # UE and Blender both source the same plate through the texture library.
        inject(mat+'_C',ART/'Inlays'/key/'source.jpg',maxsize=2048)
        register(key)
        if paint:surfaces[mat]['drawing']=True
    return mat

# Two related but different designs. The staff, inner edges of the wings,
# raised hand and hem are islands, not a single rectangular image margin.
_ANGELS=(
 (((154,87),(111,121),(100,141),(89,173),(55,193),(32,185),
   (33,206),(59,210),(100,220),(112,313),(95,472),(105,477),
   (104,492),(120,493),(141,473),(196,461),(211,493),(226,494),
   (215,458),(231,451),(228,394),(241,350),(251,217),(282,222),
   (301,201),(296,182),(255,197),(207,119),(185,107),(178,89)),
  ((38,41),(43,42),(49,490),(42,490)),
  ((123,118),(101,79),(81,79),(57,93),(45,124),(29,241),(31,450),(63,407),(82,343),(101,205)),
  ((196,121),(230,83),(248,77),(276,93),(294,149),(301,262),(303,411),(292,451),(270,398),(246,303),(240,213))),
 (((143,87),(114,110),(96,115),(73,150),(57,163),(44,143),(45,167),
   (67,192),(95,184),(111,266),(92,467),(110,476),(105,491),(122,493),
   (138,470),(196,455),(195,469),(229,490),(232,475),(213,458),(222,417),
   (228,364),(244,231),(246,182),(279,168),(304,154),(301,136),(277,141),
   (254,157),(226,122),(196,103),(175,99)),
  ((48,42),(56,42),(56,487),(48,487)),
  ((121,112),(102,74),(83,75),(60,90),(35,150),(30,224),(32,448),(57,404),(79,312),(103,185)),
  ((196,111),(232,72),(249,71),(276,87),(293,165),(294,401),(294,451),(263,400),(243,290),(236,191))))
def wing(x,y,michael):
    if not (-2.<x<337. and 0.<y<502.):return 0.
    gap=min(hypot(x-162.,y-64.)-56.,outside(x,y,_ANGELS[michael]),
            hypot(x-284.,y-(132. if michael else 180.))-24.)
    return ramp(15.-gap,17.)

def angel_colour(x,height,michael=False):
    # Height omits halo. Only the south side gives the complete envelope.
    # Project the companion between the same courses on the opposite side.
    u=.501+x*(.918-.084)/3.48
    v=.982-(height-.861)*(.982-.079)/4.90
    return uv(u,v),wing(u*335.,v*502.,michael)*ramp(min(u,1.-u),.019)*ramp(min(v,1.-v),.011)

def angel(p,cy,z,r,depth,thickness):
    """One bema barrel. The two halves meet in plain gold at its crown."""
    south=original('Gabriel')
    north=original('Michael','ArchangelMichael')
    u,v=matfactors(south)
    lo=cy-.5*depth;hi=cy+.5*depth
    outer=r+thickness
    previous=[]
    ys=axis(lo,cy-2.25,.46)[:-1]+axis(cy-2.25,cy+2.25,.058)[:-1]+axis(cy+2.25,hi,.46)
    half=axis(0.,6.32,.05)[:-1]+axis(6.32,pi*r*.5,.285)
    for arc in half+[pi*r-a for a in reversed(half[:-1])]:
        start=arc<=half[-1]
        theta=arc/r
        c,s=cos(theta),sin(theta)
        n=(-c,0.,-s)
        t=arc if start else pi*r-arc
        row=[]
        for y in ys:
            pigment,fade=angel_colour(y-cy if start else cy-y,t,start)
            pt=(r*c,y,z+r*s)
            row.append((pt,n,((y-cy)/u,arc/v),pigment,shade(.942,alpha=fade)))
        mat=north if start else south
        def top(y):return (outer*c,y,z+outer*s)
        back=[top(lo),top(hi)]
        if previous:
            for i in range(len(row)-1):
                quad(p,mat,(previous[i],row[i],row[i+1],previous[i+1]))
            p.face('GoldVault',[last[0],last[1],back[1],back[0]])
            p.face('GoldVault',[previous[0][0],last[0],back[0],row[0][0]])
            p.face('GoldVault',[row[-1][0],back[1],last[1],previous[-1][0]])
        else:
            p.face('GoldVault',[row[0][0],row[-1][0],back[1],back[0]])
        previous=row;last=back
    p.face('GoldVault',[previous[0][0],last[0],last[1],previous[-1][0]])

# The two rows are ordered as seen from the nave. The empty recesses
# preserve the gaps in the record. The south drawings are approximations.
NORTH=('Younger',None,None,'Chrysostom','Theophorus',None,None)
SOUTH=('Basil','Theologian',None,None,'Dionysios','Nicholas','Armenia')
def tympana():
    for side,subjects in [(-1,NORTH),(1,SOUTH)]:
        p=Frame(Piece('FathersNorth' if side<0 else 'FathersSouth'),0.,side*17.557,0.,180 if side>0 else 0)
        pitch=23.013/7.
        for index,key in enumerate(subjects):
            shift=(index-3)*pitch
            frame=p.sub(x=shift)
            centre=25.27
            def basin(x,z):
                # Shallow semi-domical niche arched at the head.
                a=abs(x)
                rr=hypot(a,max(0.,z-centre))
                return .194*ramp(1.247-rr,.34)*ramp(z-23.524,.163)+.087*ramp(1.126-rr,.978)*ramp(z-23.532,.23)
            def figure(x,z):
                rr=hypot(x,max(0.,z-centre))
                level=(z-23.606)/2.713
                fade=ramp(1.134-rr,.244)*ramp(z-23.577,.219)*ramp(26.384-z,.2)
                # Geometry absorbs the original camera perspective. The
                # wire spanning the north photographs is excluded at source
                # coordinates so that no modern cable crosses the figure.
                if key=='Younger':
                    a=.47+x*(.281-.023*level)
                    b=.787-.520*level
                    # Skip the two narrow wire intervals in the projected UV.
                    b+=.0034 if b>.657 else -.0034
                    a+=.006 if a>.68 else -.006
                elif key=='Theophorus':
                    a=.573+x*.226
                    b=.92-.831*level
                    b+=.004 if b>.686 else -.004
                elif key=='Chrysostom':
                    a=.503+x*.381;b=1.-level*.968
                elif key:
                    a=.5+x*.379;b=1.-level
                    # The surviving studies end at different heights.
                    if key in ('Nicholas','Dionysios','Armenia'):b-=.012
                else:return (.5,.5),0.
                return uv(a,b),fade
            mat=source(key,side>0) if key else 'GoldVault'
            wall(frame,mat,0.,22.921,pitch,1.419,3.826,figure,step=.059,relief=basin,offset=shift)
        p.mesh.save()


def clerestory():
    # Diffuse bounce from the high window reveals, dimmed with the other
    # daylight fills at dusk. Keep the specular response on the glass.
    from stonework import lamp
    for side in (-1,1):
        for x in (-7.11,0.,7.11):
            lamp((x,side*11.75,25.813),'SkyFill',212. if side<0 else 315.,1140,5530)
    for x in (-5.8,5.8):
        lamp((x,1.15,46.34),'SkyFill',311.,1640,5310)

def views():
    from stonework import inspection
    # Same viewpoint, same time of day, same geometry. The more
    # uncertain compositions are suppressed only in the Ground views.
    inspection('Layers',[
        [layer+label,*camera,2.345,True,False,fov]
        for label,camera,fov in [
            ('Crown',[-9.21,.0,0,80.38,0.],26.),
            ('Wings',[-3.45,3.84,0,58.5,-43.],38.),
            ('Bema',[16.907,3.41,0,50.1,-30.9],24.),
            ('Row',[0,-6,0,44.,90.],59.),
            ('East',[12.33,5.76,0,38.8,-11.],32.)]
        for layer in ['Proposed','Ground']])
    inspection('Smalt',[
        ['Christ', -43.326, 0.0, 0, 53, 0, 2.007, True, False],
        ['Portrait', -43.182, 34.132, 0, 58, -91, 2.007, True, False],
        ['Vestibule', -43.248, 33.336, 0.0, 56, -92, 2.007, True, False],
        ['Icon', 47.866, 119.784, -0.343, 65, 90, 2.007, True, False, 26.0],
        ['Apse', 21.523, -2.116, 0, 32, 5, 2.007, True, False],
        ['Crown', 0.146, 0.213, 0, 86, 0, 2.007, True, False],
        ['Imperial', -46.335, 0.0, 0.0, 48.0, 0.0, 1.617, True, False, 44.0],
        ['Inside', -43.335, 34.225, 0.0, 69.0, -90.0, 1.338, True, False, 44.0],
        ['Theotokos', 12.33, 5.76, 0.0, 42.2, -11., 1.823, True, False, 19.0],
        ['Medallion', -9.21, 0., 0.0, 80.38, 0., 1.405, True, False, 21.0],
        ['Across', 47.81, 110.93, -0.341, 37.623, 90.0, 1.628, True, False, 40.0]])
    inspection('Witnesses',[
        ['North', 0, 6, 0, 44, -90, 2.2, True, False, 53],
        ['South', 0, -6, 0, 44, 90, 2.2, True, False, 53],
        ['John', 0, 1, 0, 52, -90, 1.72, True, False, 21],
        ['Gregory', 4.9, -6, 0, 44, 87, 1.75, True, False, 23],
        ['Angel', 16.907, -3.41, 0, 50.1, 30.9, 2.03, True, False, 23],
        ['Vault', 22.642, 0.97, 0, 48.1, 16.5, 2.5, True, False, 48],
        ['Apse', 12.331, 5.76, 0, 38.623, -11, 1.77, True, False, 31],
        ['Dome', -8.275, 0, 0, 80.825, 0.0, 1.88, True, False, 29],
        ['Gate', -45.648, 0.31, 0, 52.21, -2.915, 1.82, True, False, 45],
        ['Porch', -43.293, 34.07, 0, 65.753, -90, 1.724, True, False, 66],
        ['Chalke', 47.875, 114.564, -0.343, 46.0, 90.0, 1.4, True, False, 39]])

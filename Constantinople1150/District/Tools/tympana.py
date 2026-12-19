"""The two rows of bishops beneath the clerestory, in nave coordinates.

Van Nice, pls 29 and 31 and Mango, Materials, drawings III–IV, give the
opening pitch and scale. Salzenberg, pp. 30–31 and pls XXVIII–XXIX,
Fossati's sheets and Mango & Hawkins (1972) supply the subjects, dress,
letters and ornament. Pitarakis (2020), p. 169, gives both sequences.
Measurements from plates are estimates, rounded to match the window axes.
All faces and restored labels are new interpretations. The first portrait
on the south wall has no identified name.
"""
from functools import lru_cache
from math import cos,sin,pi,hypot
import numpy as np
from shapely.affinity import scale,translate
from shapely.geometry import Polygon,box,Point,LineString
from shapely.ops import unary_union
from mason import ART,Piece,Frame,matfactors,earcut,surfaces
from transfer import inject
from mosaic import register
from archscript import form,WIDTH,polygons

NORTH=('Younger','Methodios','Thaumaturge','Chrysostom','Theophorus','Cyril','Athanasius')
SOUTH=('Unidentified','Anthimos','Basil','Theologian','Dionysios','Nicholas','Armenia')
ATLASES={
    'NorthWitnesses':('Younger','Chrysostom','Theophorus'),
    'Patriarchs':('Methodios','Thaumaturge','Unidentified'),
    'Alexandrians':('Cyril','Athanasius'),
    'SouthWitnesses':('Basil','Theologian','Dionysios'),
    'SouthernBishops':('Nicholas','Armenia','Anthimos')}
SHEETS={key:(name,j) for name,items in ATLASES.items() for j,key in enumerate(items)}
PITCH=3.207
HALF=23.013*.5
FACE=1.419*.5
SIDE=17.557
LOW,HIGH=22.921,26.747
# Width of the actual recess and width across the spandrel ornament.
R,OPEN,OUTER=.887,.959,1.208
SPRING=1.222
NARC=28
DADO={'Younger':.55,'Chrysostom':.54,'Theophorus':.505}

def level(key):
    # The gallery backing reaches 23.61 m. Keep the foot of the splayed
    # sill above it and the outer ornament below the 26.411 m window band.
    return 23.903 if key in NORTH else 23.920
def depth(key):
    return .120 if key=='Younger' else .151 if key in NORTH else .181

# Coordinates measured on the original uncut plates at height 780 units.
# Column boundaries bend around the three outstretched blessing hands.
# A constant one-third clamp would amputate the fingers of the next saint.
HEADS={
 'Younger':(125,99,75),'Chrysostom':(390,98,75),'Theophorus':(649,99,75),
 'Methodios':(125,96,76),'Thaumaturge':(389,96,76),'Unidentified':(648,97,76),
 'Cyril':(122,95,72),'Athanasius':(391,96,73),
 'Basil':(124,98,73),'Theologian':(390,98,74),'Dionysios':(649,98,74),
 'Nicholas':(125,97,73),'Armenia':(388,95,71),'Anthimos':(647,96,72)}
# For each plate, (row, end of one subject's sampling area).
CUTS={
 ('SouthWitnesses',1):((112,260),(157,220),(188,215),(210,228),(252,241),(307,249),(404,260)),
 ('SouthernBishops',1):((112,260),(153,212),(188,212),(214,226),(242,237),(310,244),(400,260)),
 ('SouthernBishops',2):((112,520),(154,487),(196,482),(223,492),(252,508),(320,513),(406,520))}
HANDS={
 'Theologian':((228,161),(241,163),(262,180),(266,214),(290,230),(313,224),(324,338),(264,341),(260,260),(242,227),(237,198),(225,187)),
 'Armenia':((217,156),(232,151),(253,165),(266,198),(289,222),(328,204),(332,343),(261,349),(258,253),(243,219),(235,197),(219,195)),
 'Anthimos':((490,161),(517,157),(531,176),(536,202),(560,226),(589,219),(584,347),(531,342),(524,262),(507,221),(502,200),(491,198))}
# Shared robe envelope, slightly fitted per style. The extra hem and toe
# room keeps the full silhouette within the lining on both narrow plates.
ROBE=((-25,134),(-71,167),(-84,194),(-98,256),(-112,300),(-96,419),(-88,526),(-78,610),(-81,721),(-83,734),(-71,739),(-76,756),(-52,758),(-22,743),(15,744),(43,757),(67,757),(63,737),(79,732),(71,611),(91,541),(87,472),(95,423),(109,330),(107,258),(95,245),(80,185),(71,169),(23,134))

def split(atlas,number,y):
    cut=CUTS.get((atlas,number))
    if not cut:return 260.*number
    return np.interp(y,*zip(*cut))

@lru_cache(None)
def outline(key):
    x,y,r=HEADS[key]
    pieces=[Point(x,y).buffer(r,quad_segs=32),Polygon([(x+a,b)for a,b in ROBE])]
    if key in HANDS:pieces.append(Polygon(HANDS[key]))
    return unary_union(pieces)

def projection(key,x,z):
    """Vectorized projection of local points on the flat niche back."""
    import shapely
    atlas,j=SHEETS[key]
    h,v,rad=HEADS[key]
    y0=v-rad
    # Reference scale is just under two metres including the halo.
    y=755.-(z-.070)*(755.-y0)/(SPRING+R-.112)
    t=h+x/0.00289
    l=split(atlas,j,y)+2.
    r=split(atlas,j+1,y)-2.
    # Signed distance from the separate halo, shoulder and glove outlines.
    shape=outline(key)
    pts=shapely.points(t,y)
    signed=shapely.distance(pts,shape.boundary)*np.where(shapely.contains(shape,pts),-1.,1.)
    def smooth(k):
        a=np.clip(k,0.,1.)
        return a*a*(3.-2.*a)
    cover=smooth((13.-signed)/16.)*smooth(np.minimum(t-l,r-t)/8.)
    u=np.clip(t,l,r)/(260*len(ATLASES[atlas]))
    return np.column_stack((u,np.clip(y/780.,.002,.998))),cover

# Read each inscription from top to bottom. Columns are separated by
# spaces. The short form of Theologos and the joined nus follow the
# drawings and preserved letter shapes. No title for the anonymous bay.
LEGENDS={
 'Younger':('ΙΓΝΑΤΙΟϹ','ΟΝΕΟϹ'),
 'Methodios':('ΜΕΘΟ','ΔΙΟϹ'),
 'Thaumaturge':('ΓΡΗΓΟ ΡΙΟϹ','ΟΘΑΥΜΑ ΤΟΥΡΓΟϹ'),
 'Chrysostom':('ΙωΑΝΝΗϹ','ΟΧΡΥϹΟϹ ΤΟΜΟϹ'),
 'Theophorus':('ΙΓΝΑ ΤΙΟϹ','ΟΘΕΟ ΦΟΡΟϹ'),
 'Cyril':('ΚΥΡΙ','ΛΟϹ'),
 'Athanasius':('ΑΘΑ','ΝΑϹΙΟϹ'),
 'Anthimos':('ΑΝΘΙ','ΜΟϹ'),
 'Basil':('ΒΑϹΙ','ΛΕΙΟϹ'),
 'Theologian':('ΓΡΗΓΟ','ΡΙΟϹ ΟΘΕΟ'),
 'Dionysios':('ΔΙΟΝΥ','ϹΙΟϹ'),
 'Nicholas':('ΝΙΚΟ','ΛΑΟϹ'),
 'Armenia':('ΓΡΗ','ΓΟΡΙΟϹ ΑΡΜΕΝΙΑϹ')}

def inscription(key):
    """Small inked capitals, returning the actual tessera outlines."""
    letters=[]
    for side,text in zip((-1,1),LEGENDS.get(key,())):
        columns=text.split()
        for i,col in enumerate(columns):
            raised=key in HANDS and side<0
            cx=(.592 if raised else .527)*side+(i-(len(columns)-1)*.5)*.141
            top=1.776 if abs(cx)<.578 else 1.721
            if raised:top=1.718
            step=.139 if len(col)<8 else .130
            glyphs=('Ι','ω','Α','ΝΝ','Η','Ϲ') if col=='ΙωΑΝΝΗϹ' else col
            for n,char in enumerate(glyphs):
                height=step*.855
                width=height*WIDTH[char]
                if char=='ΝΝ':width=.17
                z=top-height-step*n
                shape=translate(scale(form(char),width,height,origin=(0.,0.)),cx-width*.5,z)
                letters.append(shape)
                if char=='Ι' and n==i==0 and side<0 and key in ('Younger','Chrysostom','Theophorus'):
                    for direction in ((1,) if key=='Younger' else (-1,1)):
                        letters.append(Point(cx+direction*.026,z+height*.91).buffer(.007,quad_segs=3))
                if n==len(glyphs)-1 and key=='Theologian' and side>0 and i==1:
                    letters.append(LineString([(cx+.013,z-.012),(cx+.006,z-.03),(cx-.011,z-.038)]).buffer(.005,quad_segs=2))
    return unary_union(letters)

# Linear multipliers packed into vertex RGB. The game multiplies the
# channels by 1, 2 and 6 on the lining alone. UV0 is physical everywhere.
GOLD=(245,122,41)
GILT=(255,164,56)
RED=(144,9,9)
NAVY=(8,13,63)
PURPLE=(11,8,55)
TURQUOISE=(20,98,177)
GREEN=(10,89,74)
WHITE=(247,236,252)
SILVER=(206,207,238)
BLACK=(8,9,26)
OCHRE=(210,72,25)
BAND='TesseraBand'

def circ(x,y,r,n=16):
    return Polygon([(x+r*cos(j*2*pi/n),y+r*sin(j*2*pi/n)) for j in range(n)])

def lozenge(x,y,w,h):
    return Polygon([(x-w,y),(x,y+h),(x+w,y),(x,y-h)])

def plus(x,y,r):
    a=r*.38
    return box(x-a,y-r,x+a,y+r).union(box(x-r,y-a,x+r,y+a))

def quatrefoil(x,y,r):
    return unary_union([circ(x+dx*r*.49,y+dy*r*.49,r*.51,8)
                        for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))])

def field(shape,details,color):
    """Partition the surface into fully fitted pieces, first tint on top."""
    for ink,mark in details:
        if shape.is_empty:break
        if not shape.intersects(mark):continue
        region=shape.intersection(mark)
        if region.area>1.e-9:
            yield ink,region
            shape=shape.difference(mark)
    if shape.area>1.e-9:yield color,shape

def flowers(x,y,w,h):
    # Four heart-shaped leaves meet at the centre of a golden X.
    from shapely.affinity import rotate
    for j in range(4):
        shape=Polygon([(0,0),(.322,.27),(.356,.35),(.318,.422),(.245,.452),
                       (.153,.454),(.063,.413),(0,.352),(-.063,.413),
                       (-.153,.454),(-.245,.452),(-.318,.422),(-.356,.35),(-.322,.27)])
        heart=translate(scale(rotate(shape,90.*j,(0,0)),w,h,origin=(0,0)),x,y)
        yield RED if j%2 else TURQUOISE,heart.buffer(-.009,join_style=2)
        yield GILT,heart.buffer(.005,join_style=2)
    yield GILT,LineString([(x-w*.45,y-h*.455),(x+w*.45,y+h*.455)]).buffer(.009,cap_style=2)
    yield GILT,LineString([(x-w*.45,y+h*.455),(x+w*.45,y-h*.455)]).buffer(.009,cap_style=2)

def lower_tiles(key):
    # Program below the figure. Dark glass, central silver disc, gold rim
    # and four scallops. The band continues behind the robe when K is used.
    h=DADO.get(key,.53 if key in NORTH else .585)
    c=h*.508
    r=.45*h
    motif=GREEN if key=='Chrysostom' else RED
    design=[(SILVER,box(-R,h-.023,R,h))]
    for k in (-1,1):
        x=k*.595
        design.extend([(motif,quatrefoil(x,c,r*.21) if key=='Younger' else plus(x,c,r*.192)),
                       (WHITE,circ(x,c,r*.304)),(NAVY,circ(x,c,r*.357)),
                       (TURQUOISE,lozenge(x,c,r*.839,r*.829)),
                       (GILT,lozenge(x,c,r,r))])
        for i,j in ((-1,1),(1,1),(-1,-1),(1,-1)):
            q=x+i*r*.415
            z=c+j*r*.415
            design.extend([(GILT,plus(q,z,r*.178)),(motif,circ(q,z,r*.434,12)),
                           (SILVER,circ(q,z,r*.488,12))])
    design.extend(flowers(0.,c,.559,h-.067))
    return h,design

def arch(r):
    return Polygon([(-r,0.),(r,0.)]+[(r*cos(i*pi/NARC),SPRING+r*sin(i*pi/NARC))
                                    for i in range(NARC+1)])

def parts(shape):
    """Constrained planar triangles with holes retained around the ink."""
    for poly in polygons(shape.simplify(.00001)):
        if poly.area<1.e-9:continue
        rings=[np.asarray(loop.coords,dtype='f8')[:-1,:2] for loop in (poly.exterior,*poly.interiors)]
        xy=np.vstack(rings)
        ends=np.cumsum([len(r) for r in rings],dtype='u4')
        triangles=earcut.triangulate_float64(xy,ends).reshape(-1,3)
        if len(triangles):yield xy,triangles

def sheet(cells):
    """Keep shared geometry within a cell. Split RGB and UV1 at inlay edges."""
    points=[];color=[];faces=[];n=0
    for rgb,shape in cells:
        for uv,idx in parts(shape):
            points.append(uv)
            color.extend([rgb]*len(uv))
            faces.append(idx+n)
            n+=len(uv)
    return np.concatenate(points),np.asarray(color,'u1'),np.concatenate(faces)

def submit(p,material,xyz,tri,rgb,*,normal=None,uv=None,art=None,alpha=None):
    n=len(xyz)
    xyz=np.asarray(xyz,'f8').copy()
    if normal is None:normal=(0.,1.,0.)
    normals=np.broadcast_to(normal,(n,3)).copy()
    if uv is None:uv=np.column_stack((p.x*p.c+xyz[:,0],-p.z-xyz[:,2]))
    uv=uv/matfactors(material)
    if art is None:art=uv
    colors=np.empty((n,4),dtype='u1')
    colors[:,:3]=rgb
    colors[:,3]=255 if alpha is None else np.round(alpha*255)
    # Side frames are 0 or 180 degrees in the nave frame.
    xyz=xyz*np.array([p.c,p.c,1.])+np.array([p.x,p.y,p.z])
    normals[:,:2]*=p.c
    xyz=xyz.astype('f4')
    # Apply the exporter's zero-area tolerance on the stored float grid.
    edges=xyz[tri]
    d=np.cross(edges[:,1]-edges[:,0],edges[:,2]-edges[:,0])
    area=np.sum(d*normals[tri[:,0]],axis=1)
    idx=tri.copy()
    flip=area<0
    idx[flip]=idx[flip,::-1]
    keep=np.abs(area)>1.05e-8
    if not keep.all():
        used,new=np.unique(idx[keep],return_inverse=True)
        idx=new.reshape(-1,3)
        xyz=xyz[used];normals=normals[used];uv=uv[used]
        colors=colors[used];art=art[used]
    p.mesh.raw(material,xyz,normals,uv,idx,colors,art)

def flat(p,cells,face=FACE):
    q,rgb,tri=sheet(cells)
    x,z=q.T
    submit(p,BAND,np.column_stack((x,np.full_like(x,face),z)),tri,rgb)

def flank(key,left,right):
    # Leave a single opening for the frame, then continue the flat field
    # across both spandrels, the window sill and the field above the cornice.
    base=level(key)
    opening=arch(OUTER).union(box(-OPEN,-depth(key),OPEN,0.))
    wall=box(left,LOW-base,right,HIGH-base).difference(opening)
    h=.54 if key in NORTH else .585
    bottom=box(left,0.,right,h)
    yield GOLD,wall.difference(bottom)
    for sign,end in ((-1,-left),(1,right)):
        a,b=sorted([sign*OUTER,sign*end])
        centre=sign*PITCH*.5
        w=.64 if key in NORTH else .61
        # Opposite halves in adjoining bays share one rosette design.
        design=[(SILVER,box(a,h-.024,b,h))]
        design.extend(flowers(centre,(h-.014)*.5,w,h-.073))
        yield from field(box(a,0.,b,h),design,PURPLE)

def back(p,key):
    """Fit names and portrait to one physical lining. There is no second
    surface behind the letters. Their negative UV1.y selects ink in the
    same material instance, so toggling ShowImage reveals unbroken gold."""
    mat='Panel_'+key
    plane=arch(R)
    writing=inscription(key)
    assert plane.contains(writing) or writing.is_empty,key
    h,lower=lower_tiles(key)
    base=box(-R,0.,R,h)
    clear=plane.difference(writing).difference(base)
    assert not writing.intersects(base)
    # Curve the last courses around the shoulder, cuffs and halo. Segmented
    # contours ensure neighbouring figures cannot enter the filtering zone.
    from shapely.affinity import affine_transform
    cx,cy,rr=HEADS[key]
    dy=(SPRING+R-.112)/(755.-cy+rr)
    body=outline(key)
    def curve(t):
        return affine_transform(body.buffer(t,quad_segs=3).segmentize(15.),
                                [.00289,0.,0.,-dy,-cx*.00289,.070+755.*dy])
    inner=curve(-4.)
    outer=curve(13.)
    # Keep a shutter between the bishops, including the three blessing
    # gestures which cross the nominal boundaries of the sheet.
    atlas,j=SHEETS[key]
    rows=sorted(set([0.,780.]+[y for k in (j,j+1) for y,_ in CUTS.get((atlas,k),())]))
    def edge(n,delta):
        return [(split(atlas,n,y)+delta,y) for y in rows]
    window=Polygon(edge(j,3.)+edge(j+1,-3.)[::-1])
    limits=affine_transform(window,[.00289,0.,0.,-dy,-cx*.00289,.070+755.*dy])
    inner=inner.intersection(limits)
    outer=outer.intersection(limits)
    active=outer.difference(inner)
    # Partition the transition strips to keep the interpolation local.
    from shapely import box as boxes,intersection
    l,b,r,t=active.bounds
    u,w=np.meshgrid(np.linspace(l,r,17),np.linspace(b,t,33))
    squares=boxes(u[:-1,:-1],w[:-1,:-1],u[1:,1:],w[1:,1:])
    strips=intersection(squares.ravel(),active)
    cuts=[inner,plane.difference(outer)]+[q for q in strips if q.area>1e-9]
    cells=[]
    for ink,shape in [(GOLD,clear),*field(base,lower,NAVY)]:
        for area in cuts:
            if area.intersects(shape):cells.append((ink,shape.intersection(area)))
    xy,rgb,tri=sheet(cells)
    x,z=xy.T
    uv,alpha=projection(key,x,z)
    import shapely
    alpha[~shapely.intersects(outer.buffer(.000001),shapely.points(x,z))]=0.
    submit(p,mat,np.column_stack((x,np.full_like(x,FACE-depth(key)),z)),tri,rgb,art=uv,alpha=alpha)
    if not writing.is_empty:
        xy,rgb,tri=sheet([(GOLD,writing)])
        x,z=xy.T
        detail=np.column_stack((np.full_like(x,.5),np.full_like(x,-1.)))
        submit(p,mat,np.column_stack((x,np.full_like(x,FACE-depth(key)),z)),tri,rgb,art=detail)

@lru_cache(None)
def stamp(outer,steps,teal,arc):
    # A single cell unrolled along the arch. Clip before curving so each
    # triangle is contained within one short sector on the soffit.
    shape=box(-.5,0.,.5,1.)
    details=[(RED,box(-.5,0.,.5,.056)),(RED,box(-.5,.944,.5,1.))]
    if outer:
        details+=[(WHITE,plus(0,.5,.104)),(GREEN if teal else TURQUOISE,quatrefoil(0,.5,.217)),
                  (GOLD,quatrefoil(0,.5,.268)),(RED,lozenge(0.,.5,.414,.368)),
                  (GOLD,lozenge(0.,.5,.49,.446))]
        ground=PURPLE
    else:
        details+=[(WHITE,circ(0.,.5,.088,8)),(NAVY,quatrefoil(0.,.5,.284)),
                  (SILVER,quatrefoil(0.,.5,.337))]
        ground=GOLD
    cells=[]
    for tint,patch in field(shape,details,ground):
        for j in range(steps):
            lo=-.5+j/steps;hi=-.5+(j+1)/steps
            # Divide before mapping into each radial face. Facets now
            # share their exact edges with adjacent gold and lettering.
            shapes=(Polygon([(lo,0.),(hi,0.),(hi,1.)]),
                    Polygon([(lo,0.),(hi,1.),(lo,1.)])) if arc else (box(lo,0.,hi,1.),)
            for slab in shapes:
                if patch.intersects(slab):cells.append((tint,patch.intersection(slab)))
    return sheet(cells)

def surround(p,key):
    """Turn the blue flowers over the jamb and continue to the spring.
    Triangles meet across the outer lip at the same radial stations."""
    deep=depth(key)
    taper=OPEN-R
    for outer in (False,True):
        across=OUTER-OPEN if outer else hypot(taper,deep)
        mid=.5*(OUTER+OPEN if outer else OPEN+R)
        count=14 if outer else 28
        for kind in (0,1,2):
            n=count if kind==1 else (5 if outer else 10)
            loc,rgb,idx=stamp(outer,NARC//n if kind==1 else 1,key in ('Chrysostom','Basil','Armenia'),kind==1)
            q,v=loc.T
            f=((q[None,:]+.5+np.arange(n)[:,None])/n).ravel()
            t=np.tile(v,n)
            rad=OPEN+(OUTER-OPEN)*t if outer else R+t*taper
            y=np.full_like(f,FACE) if outer else FACE-deep*(1.-t)
            if kind==0:
                a=f*0.
                z=SPRING*f
                s=z
            elif kind==1:
                a=f*pi
                z=SPRING+np.sin(a)*rad
                s=SPRING+a*mid
            else:
                a=np.full_like(f,pi)
                z=SPRING*(1.-f)
                s=SPRING+pi*mid+SPRING*f
            x=-np.cos(a)*rad
            if kind==1:
                # Map each triangle affinely onto one flat facet of the
                # arch. Both radii and the reveal share the same meridians.
                m=np.minimum(np.floor(f*NARC),NARC-1)
                c=f*NARC-m
                b=m*pi/NARC
                end=b+pi/NARC
                inner=OPEN if outer else R
                span=OUTER-OPEN if outer else taper
                tip=c*inner+span*np.minimum(t,c)
                heel=rad-tip
                x=-np.cos(b)*heel-np.cos(end)*tip
                z=SPRING+np.sin(b)*heel+np.sin(end)*tip
            normal=None if outer else np.column_stack((deep*np.cos(a),np.full_like(a,taper),-deep*np.sin(a)))/across
            uv=None if outer else np.column_stack((s,t*across))
            tri=(idx[None,:,:]+(np.arange(n)*len(loc))[:,None,None]).reshape(-1,3)
            submit(p,BAND,np.column_stack((x,y,z)),tri,np.tile(rgb,(n,1)),normal=normal,uv=uv)
    # Splay the foot of the reveal down toward the nave. This angle is
    # reconstructed. A level ledge would hide the shoes behind the sill
    # even after allowing for the height of the gallery cornice.
    foot=np.array([(-R,FACE-deep,0.),(R,FACE-deep,0.),(OPEN,FACE,-deep),(-OPEN,FACE,-deep)])
    tint=np.tile(GOLD,(4,1))
    uv=foot[:,[0,2]].copy()
    uv[:,1]*=2.**.5
    submit(p,BAND,foot,np.array([(0,1,2),(0,2,3)]),tint,normal=(0.,2.**-.5,2.**-.5),uv=uv)
    for sign in (-1,1):
        tip=np.array([(sign*R,FACE-deep,0.),(sign*OPEN,FACE,0.),(sign*OPEN,FACE,-deep)])
        normal=np.array([-sign*deep,taper,0.])/hypot(deep,taper)
        uv=np.array([(0.,0.),(hypot(deep,taper),0.),(hypot(deep,taper),deep)])
        submit(p,BAND,tip,np.array([(0,1,2)]),tint[:3],normal=normal,uv=uv)

def build():
    views()
    # The five original files are copied byte for byte through transfer.
    for atlas,keys in ATLASES.items():
        texture=inject('Panel_'+atlas+'_C',ART/'Original'/(atlas+'.png'))
        for key in keys:register(key,texture)
    recipe=surfaces['GoldVault']
    surfaces[BAND]=dict(recipe,color=[x*y for x,y in zip(recipe['color'],(1.,2.,6.))])
    for side,items in [(-1,NORTH),(1,SOUTH)]:
        name='FathersNorth' if side<0 else 'FathersSouth'
        wall=Frame(Piece(name),0.,side*SIDE,0.,180 if side>0 else 0)
        wall.box('GoldVault',0.,0.,LOW,2.*HALF,2.*FACE,HIGH-LOW,omit=(3,))
        for j,key in enumerate(items):
            dx=(j-3)*PITCH
            p=wall.sub(dx,0.,level(key))
            left=-PITCH*.5 if j else -HALF-dx
            right=PITCH*.5 if j<6 else HALF-dx
            flat(p,flank(key,left,right))
            surround(p,key)
            back(p,key)
        wall.mesh.save()

def views():
    """Standing-eye offsets match AVisitor's architectural camera."""
    from stonework import inspection
    from math import atan2,degrees
    def detail(name,key,dist=6.3,dx=0.,rise=1.17,focus=1.17,lens=44.):
        side=-1 if key in NORTH else 1
        x=-side*((NORTH if side<0 else SOUTH).index(key)-3)*PITCH
        y=side*(SIDE-FACE+depth(key)-dist)
        pitch=degrees(atan2(focus-rise,hypot(dx,dist)))
        yaw=degrees(atan2(side*dist,-dx))
        return [name,x+dx,y,level(key)+rise-1.699,pitch,yaw,2.15,True,False,lens]
    inspection('BishopFlight',[
        detail('John','Chrysostom'),
        detail('NorthernEnd','Younger'),
        detail('SouthernEnd','Armenia'),
        detail('Blessing','Theologian'),
        detail('Letters','Chrysostom',2.35,0.,1.582,1.582,45.),
        detail('Reveal','Theophorus',3.74,-3.88,.487,1.08,55.),
        detail('Shoes','Nicholas',2.18,.42,.429,.304,60.),
        detail('Anonymous','Unidentified',4.19,-3.85,1.792,1.03,53.),
        detail('North','Chrysostom',16.974,lens=72.),
        detail('South','Theologian',16.974,lens=72.),
        detail('AcrossNorth','Chrysostom',34.75,0.,-8.62,1.16,39.),
        detail('AcrossSouth','Theologian',34.75,0.,-8.62,1.16,39.)])
    floor=[]
    for side,label,keys in ((-1,'North',NORTH),(1,'South',SOUTH)):
        floor.append([label,0.,-side*6.,0.,44.,side*90.,2.2,True,False,53.])
        for i,key in enumerate(keys):
            target=-side*(i-3)*PITCH
            # Stay west of the ambo steps and clear the hanging lamps.
            x=min(target,2.)
            y=-side*2.
            dx,dy=target-x,side*(SIDE-FACE+depth(key))-y
            pitch=degrees(atan2(level(key)+1.05-1.699,hypot(dx,dy)))
            floor.append([key,x,y,0.,pitch,degrees(atan2(dy,dx)),1.92,True,False,10.5])
    inspection('BishopStudy',floor)

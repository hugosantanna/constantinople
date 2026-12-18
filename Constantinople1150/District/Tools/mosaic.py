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

def lunette(p,key,y,z,width,thickness,height,spring,r,rise):
    u0,v0,du,dv={'RoyalLunette':(.496,.677,.475,.619),'Vestibule':(.506,.946,.395,.613)}[key]
    def scene(x,t):
        s=x/r
        h=(t-spring)/rise
        side=ramp((1.-hypot(s,max(0.,h)))*min(r,rise),.285)
        base=ramp(t-spring,.224)
        # Correct the foreshortening above the vestibule door.
        if key=='Vestibule':s*=1.-.061*max(0.,h)
        return uv(u0+du*s,v0-dv*h),side*base
    wall(p,'Panel_'+key,y,z,width,thickness,height,scene)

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
# centre uses the Imperial Door mosaic as an explicitly conjectural model.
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

def cap(p,key,z,r,h,columns,rows,start,span):
    """Single inward-facing ellipsoid mesh, including a closed polar fan."""
    crown=key=='Crown'
    assert crown or key=='Apse'
    mat='Panel_'+('RoyalLunette' if crown else key)
    u,v=matfactors(mat)
    count=columns if crown else columns*4
    # Resolve the transition over several vertices with a shared ring
    # of positions on either side, including narrow courses at the crown.
    levels=[i*pi*.5/rows for i in range(rows+1)]
    if crown:
        levels=sorted(set(levels+[acos(q/r) for q in _RADII+axis(5.154,5.518,.058)]))
    else:
        levels=axis(0,pi*.5,.087/max(r,h))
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
        rgb=course(rr) if crown else (245,243,239)
        row=[]
        for j in range(count+1):
            t=radians(start+span*j/count)
            x,y=rr*cos(t),rr*sin(t)
            normal=unit((-h*cos(theta)*cos(t),-h*cos(theta)*sin(t),-r*sin(theta)))
            tiles=(length[i]*cos(t)/u,length[i]*sin(t)/v)
            if crown:
                art=uv(.487+.115*y/5.487,.259+.143*x/5.487)
                alpha=ramp(5.558-rr,.354)
            else:
                # Sightline through the centre of the conch. Separate
                # surface distance for the two sides and top and bottom.
                f=cos(theta)**.799
                across=.5-(pi*.5-t)*f/.863
                up=(theta-.122)/1.175
                art=uv(across,1.-up)
                reach=.863*rr/max(1e-8,f)
                sides=ramp(min(across,1.-across)*reach,.331)
                ends=ramp(min(up,1.-up)*h*1.175,.246)
                alpha=sides*ends*ramp(min(t,pi-t)*rr,.239)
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

def angel(p,cy,z,r,depth,thickness):
    """Replace the inner surface of the east barrel with its gold lining."""
    mat=source('Gabriel')
    u,v=matfactors(mat)
    lo=cy-.5*depth;hi=cy+.5*depth
    outer=r+thickness
    previous=[]
    # The head is on the south side of the vault. Seen looking south,
    # west reads to the right. The foot is a little above spring level.
    ys=axis(lo,hi,.074)
    for theta in axis(0.,pi,.074/r):
        c,s=cos(theta),sin(theta)
        n=(-c,0.,-s)
        t=(pi-theta)*r
        row=[]
        for y in ys:
            w=3.993;h=5.815
            a=.5-(y-cy)/w;b=1.-(t-.861)/h
            fade=ramp(w*min(a,1.-a),.321)*ramp(h*min(b,1.-b),.225)
            pt=(r*c,y,z+r*s)
            row.append((pt,n,((y-cy)/u,t/v),uv(a,b),shade(.942,alpha=fade)))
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
    inspection('Smalt',[
        ['Christ', -43.326, 0.0, 0, 53, 0, 2.007, True, False],
        ['Portrait', -43.182, 34.132, 0, 58, -91, 2.007, True, False],
        ['Vestibule', -43.248, 33.336, 0.0, 56, -92, 2.007, True, False],
        ['Icon', 47.866, 119.784, -0.343, 65, 90, 2.007, True, False, 26.0],
        ['Apse', 21.523, -2.116, 0, 32, 5, 2.007, True, False],
        ['Crown', 0.146, 0.213, 0, 86, 0, 2.007, True, False],
        ['Imperial', -46.335, 0.0, 0.0, 48.0, 0.0, 1.617, True, False, 44.0],
        ['Inside', -43.335, 34.225, 0.0, 69.0, -90.0, 1.338, True, False, 44.0],
        ['Theotokos', 4.141, -0.25, 0.0, 31.19, 0.5, 1.823, True, False, 23.0],
        ['Medallion', 0, -0.733, 0.0, 87.8, 92.0, 1.405, True, False, 28.0],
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

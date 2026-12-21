"""Small, worked grape plots on the western palace slope.

Each pair of rows follows the contour. Pickers can enter the centre aisle
at either end. Soil, timber feet, fruiting wood and baskets use real grade.
"""
from math import ceil, cos, hypot, sin
import numpy as np
import district_land as land
from first_hill_garden_art import lobed_leaf
from east_grove_botany import _spray
from east_grove_site import ground
from mason import Frame, blend, plus
import stonework as sw

# x,y,yaw,bays. The axis is the open aisle. Dimensions in metres.
PLOTS=((-60.2,571.7,-23.,4),(-108.6,641.1,-51.,3),(-52.2,652.6,-19.,5))
PITCH=3.37
EDGE=2.428
HIT='Collision'
# The carrier turns off the existing lane. The last point is a picking
# position just off the path. Keep the aisle and the bend clear of shrubs.
PICKING=((-40.,572.),(-42.5,571.7),(-44.85,569.85),(-47.1,568.25),
         (-49.4,567.91),(-52.,568.22),(-54.,569.07),(-59.17,571.26),
         (-63.26,573.),(-65.16,573.8),(-64.75,574.77))


def _picker_path():
    """A narrow worn track joins the existing eastern trail at its shoulder."""
    centre=(-55.,572.,ground(-55.,572.))
    p=Frame(sw.Piece('FH_WestwoodAisle',cast=False,df=False),*(-v for v in centre))
    points=(*PICKING[:-1],(-67.71,574.89),(-69.884,575.811))
    line=[]
    for a,b in zip(points,points[1:]):
        n=ceil(hypot(a[0]-b[0],a[1]-b[1])/.478)
        line.extend(np.linspace(a,b,n,endpoint=False))
    line=np.array(line+[points[-1]])
    tangent=np.gradient(line,axis=0)
    normal=tangent[:,::-1]*(-1.,1.)/np.hypot(*tangent.T)[:,None]
    stripe=np.array([-1.36,-.934,-.683,.631,.914,1.29])
    widths=.931+.083*np.sin(np.arange(len(line))*.486)
    xy=line[:,None,:]+normal[:,None,:]*stripe[None,:,None]*widths[:,None,None]
    grade=land.ground_z(*xy.transpose(2,0,1))
    grade+=np.array([-.054,.018,.031,.032,.019,-.061])
    # Fade both edges physically into the compacted earth. The top of the
    # inherited lane is at +34 mm and remains the upper surface at the join.
    grade-=np.clip((xy[:,:,0]+42.5)/1.5,0.,1.)*.026
    grade[-5:]-=np.linspace(0.,.093,5)[:,None]
    band=np.dstack((xy,grade))
    for i,(a,b) in enumerate(zip(band,band[1:])):
        for j in range(len(stripe)-1):
            name='GroveCartGrit' if j==2 else 'GroveLeafVerge'
            p.face(name,[a[j],b[j],b[j+1],a[j+1]],.887+.047*sin(i*.311))
    p.mesh.save(at=centre,limit=226.)


def _ground(p,u,v):
    x,y,_=p.pt(u,v,0.)
    return ground(x,y)-p.z


def _worked(x,y,half,index):
    """Keep grass and stones out of the baskets at the end of the row."""
    if index==1:return y>0 and x<-half+2.414
    return y<0 and x>half-1.912


def _soil(p,x,y,n,index):
    """Narrow, cultivated strips with lowered edges across changes of grade."""
    prev=None
    for i in range(n*9+1):
        u=x+i*PITCH/9.
        band=[]
        for side,offset in ((-.81,-.046),(-.493,.019),(.504,.019),(.796,-.046)):
            v=y+side*p.rng.uniform(.832,1.141)
            band.append((u,v,_ground(p,u,v)+offset))
        if prev:
            for j in range(3):
                name='GroveWoodland' if j==1 else 'GroveLeafVerge'
                p.face(name,[prev[j],band[j],band[j+1],prev[j+1]],.791)
        prev=band
        if _worked(u,y,-x,index):continue
        # Hand-piled small stones thin out around the ends. No collision
        # ridges across the pickers' aisle or the route to the sorting board.
        if i%5 in (1,2):
            v=y+.641*(-1 if (i//4)%2 else 1)
            r=p.rng.uniform(.064,.159)
            p.drum('GrovePaleStone',u,v,_ground(p,u,v)-r*.83,r,1.313*r,
                   n=6,top=r*.609,c=p.rng.uniform(.593,.962))
        if i%7 not in (1,2):
            # The working side stays low and open. A few broken ribbons
            # of seeded grass and herb stalks escape the outer furrow.
            for j in range(6):
                dx=u+.156*sin(i+j*1.615)
                dy=y+(1. if y>0 else -1.)*(.682+.078*j+.167*sin(i*.68+j))
                z=_ground(p,dx,dy)
                angle=2.419*j-.366*i
                h=.178+.062*cos(i*.256)+.107*sin(j*3.18+i*.89)
                end=(dx+.098*cos(angle),dy+.117*sin(angle),z+h)
                _spray(p,'GroveHerbage',(dx,dy,z-.049),end,angle,.274,2+j%2,
                       (189,219,149) if j%2 else (227,214,164),17)


def _shelf(p,q,u,v):
    """A picking board on buried legs. The baskets stay level on a slope."""
    z=_ground(p,u,v)+.753
    for dx in (-.593,.593):
        for dy in (-.241,.241):
            base=_ground(p,u+dx,v+dy)-.151
            p.box('Cedar',u+dx,v+dy,base,.088,.083,z-base-.041,.007,c=.704,grain=3)
        p.box('Wood',u+dx,v,z-.146,.098,.662,.086,.008,c=.643)
    for j in range(3):
        p.box('Cedar',u,v+(j-1)*.216,z-.062,1.477,.21,.062,.007,c=.813,
              chip=.719,grain=1,offset=True)
    for name,x,y,a,k in (('ReedGrapes',-.39,.015,73.,1.196),
                         ('Ware_Basket_Shallow',.203,-.026,36.,.813),('Jug',.547,.078,-29.,.815)):
        p.instance(name,u+x,v+y,z,a,k,limit=54.)
    for i in range(3):
        p.instance('VineSprig'+str(i),u+.208,v-.046,z+.12,i*112.,.39,limit=37.)
    q.box(HIT,u,v,z-1.061,1.477,.656,1.061)
    q.drum(HIT,u-.39,v+.015,z-.01,.316,.419,n=9)


def _bower(p,q,u,v,z):
    """Two narrow ties span the first bay, with hanging fruit at the sides."""
    h=z+3.519
    for x in (u,u+PITCH):
        p.beam('Cedar',(x,-v-.204,h),(x,v+.204,h),.135,.148,c=.733)
        q.box(HIT,x,0.,h-.076,.14,2.*v+.41,.153)
        for s in (-1,1):
            p.beam('Stem',(x,v*s,h-.61),(x,(v-.629)*s,h-.012),.069,.077,.827)
    for j in range(9):
        x=u+j*PITCH/8.
        p.rod('Stem',(x,-v-.26,h+.091),(x,v+.23,h+.103),
              .037,p.rng.uniform(.631,.949),n=7,end=.813)
        for i in range(9):
            y=v*(i-4)*.25
            a=i*2.43+j*.919
            base=(x,y,h+.122)
            tip=(x+.56*cos(a),y+.635*sin(a),h+p.rng.uniform(-.061,.51))
            _spray(p,'GroveHerbage',base,tip,a+1.571,.674,1,(221,235,134),8)
            for r in (-1,1):
                t=blend(base,tip,.381+r*.217)
                lobed_leaf(p.sub(*t,a=a*57.296+r*27.,k=p.rng.uniform(1.083,1.827)),False)
    # The perennial trunks come up the outside of the timbers. Two leafy
    # turns join the canopy, with room to carry a basket on the centreline.
    for s in (-1,1):
        y=v*s
        for x in (u,u+PITCH):
            path=[(x+.093*cos(i*1.067),y+s*.096*sin(i*1.067),h-1.789+.25*i)
                  for i in range(9)]
            for j,(a,b) in enumerate(zip(path,path[1:])):
                p.rod('Stem',a,b,.038-.0021*j,.786,n=5)
                if j%2:
                    p.instance('VineSprig'+str(j//2),*a,j*117.,1.49,limit=72.)
        for i in range(4):
            root=(u+(i+.39)*PITCH*.251,y-.295*s,h+.117)
            end=plus(root,(.098,.076,-p.rng.uniform(.38,.826)))
            p.rod('Stem',root,end,.014,.788,n=5,end=.443)
            p.instance('VineSprig'+str(i),*end,i*76.,1.788,limit=81.)
            if i%2:
                from monastery_vine import cluster
                cluster(p,end,scale=1.426,pale=i==3)


def _yoke(p,q,x,y):
    """A loaded pair of panniers put down beside a forked carrying pole."""
    z=_ground(p,x,y)
    for s in (-1,1):
        u=x+.587*s
        foot=_ground(p,u,y)-.024
        p.instance('ReedGrapes' if s>0 else 'ReedBasket',u,y,foot,57.*s,1.421,limit=63.)
        q.drum(HIT,u,y,foot-.087,.36,.575,n=9)
        for j in (-1,1):
            p.rod('Rope',(u,y+.341*j,foot+.347),(u,y,z+.898),.012,.875,n=5)
        p.rod('Cedar',(u,y+.411,foot-.174),(u,y+.315,z+.932),.036,.786,n=6)
        p.rod('Stem',(u+.018,y+.322,z+.765),(u,y-.033,z+.917),.028,.927,n=6)
    p.rod('Cedar',(x-1.,y,z+.918),(x+.934,y,z+.908),.042,.916,n=9,end=.859)
    p.instance('Ware_Bucket',x,y-.138,_ground(p,x,y-.138)-.026,36.,1.1,limit=52.)
    q.box(HIT,x,y,z+.776,1.947,.111,.197)


def _rows(p,q,n,index):
    u=-n*PITCH*.5
    v=EDGE
    high=max(_ground(p,x,s*v) for x in (u,u+PITCH) for s in (-1,1))
    for s in (-1,1):
        y=v*s
        _soil(p,u,y,n,index)
        for j in range(n+1):
            x=u+j*PITCH
            base=_ground(p,x,y)
            h=high+3.614 if j<2 and index==0 else base+p.rng.uniform(1.854,2.133)
            p.rod('Stem',(x,y,base-.251),(x,y,h),.088,.769,n=9,end=.716)
            p.drum('Cedar',x,y,h-.018,.061,.027,n=9,c=.81)
            if j in (0,n):
                sign=1 if j==0 else -1
                foot=x+.772*sign
                p.rod('Stem',(foot,y,_ground(p,foot,y)-.101),(x,y,base+1.32),
                      .047,.736,n=6,end=.746)
            for level in (.739,1.298,1.783):
                for dz in (-.013,.013):
                    p.ring('Rope',x,y,base+level+dz,.083,.014,10,4,.83)
            if j==n:continue
            end=x+PITCH
            other=_ground(p,end,y)
            for level in (.739,1.298,1.783):
                p.rod('Cedar',(x-.051,y+.068,base+level),(end+.043,y+.068,other+level),
                      .026,.778,n=7,end=.873)
            q.profile(HIT,[(x-.076,base-.25),(end+.076,other-.25),
                           (end+.076,other+1.79),(x-.076,base+1.79)],y,.641)
            for k in range(2):
                root=x+PITCH*(.26+.484*k)
                z=_ground(p,root,y)
                name='FH_GeorgeVine'+str((index+j*2+k+int(s>0))%4)
                scale=p.rng.uniform(.931,1.083)
                p.instance(name,root,y,z-.018,90.*s,(.994,1.007,scale),limit=71.)
                for d in (-1,1):
                    x1,y1=root+p.rng.uniform(-.65,.69),y+d*.34
                    if index==0 and s==1 and j==0 and d==-1:continue
                    if d==s and _worked(x1,y,-u,index):continue
                    p.instance('GroveGrass',x1,y1,_ground(p,x1,y1)-.024,
                               p.rng.uniform(0.,360.),p.rng.uniform(.954,1.449),limit=53.)
            # Remain legible from the coastal stair even after the detailed
            # fruit clusters have faded. Bind young canes to the upper rail.
            for i in range(11):
                t=(i+.453)/11.
                a=i*2.412+j*.911
                root=(x+t*PITCH,y+.062,base+(other-base)*t+1.749)
                end=plus(root,(.426*cos(a),.334*sin(a),.162+.341*sin(a*1.62)))
                _spray(p,'GroveHerbage',root,end,a+1.571,.577,1,(199,239,152),7)
        if index==0:
            for x in (u,u+PITCH):
                q.box(HIT,x,y,_ground(p,x,y)+1.677,.166,.166,high-_ground(p,x,y)+1.954)
    if index==0:_bower(p,q,u,v,high)
    if index==1:_yoke(p,q,u+1.119,v+.956)
    else:_shelf(p,q,-u-.881,-v-.673)
    if index==2:
        p.instance('Hydria',u-.422,v,_ground(p,u-.422,v)-.027,49.,1.146,limit=61.)
        q.drum(HIT,u-.422,v,_ground(p,u-.422,v)-.115,.226,.717,n=9)


def build_rows():
    _picker_path()
    for i,(x,y,a,n) in enumerate(PLOTS):
        name='FH_WestwoodVines'+str(i)
        h=ground(x,y)
        p=Frame(sw.Piece(name,df=False,nanite=False),x,y,h,a)
        q=Frame(sw.Piece(name+'Body','Proxy'),x,y,h,a)
        _rows(p,q,n,i)
        # Author in world space for grade and shared plant instances, then
        # keep the pivot that controls culling at the centre of this plot.
        for frame,limit in ((p,221.),(q,0.)):
            frame.mesh.flush()
            for vertices,_ in frame.mesh.batches:
                vertices['pos']-=(x,y,h)
            frame.mesh.save(at=(x,y,h),limit=limit)

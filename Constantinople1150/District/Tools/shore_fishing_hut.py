"""One shore household, placed relative to the existing Porters plot.
A fictional domestic vignette. No lot, neighbour, wall or shoreline changes.
"""
from math import sin,cos,pi,tau,hypot,dist,atan2,degrees
from itertools import pairwise
import numpy as np

from district_land import ground_z
from mason import Frame
from monastery_craft import tube
from shore_plan import SEA
import shore_fishing_gear as gear
import stonework as sw

CENTRE=(457.45876,257.20473)
DOOR=(453.70732,254.43829,-30.96429)
TURN=(449.6,254.2)
WALK=((452.6,254.44),(452.18,253.8),(452.27,252.26),(452.36,249.71),
      (453.4,248.55),(456.7,248.2),(459.5,248.9),(462.1,249.44),
      (464.79,249.48),(466.96,249.37),(468.77,249.61))
RACK=(457.71,250.94,18.)
CASKS=((459.76,251.72,-14.),(460.43,251.44,27.))
BOAT=(465.6,251.17)


def home(lots):
    # Plot order changes as the rest of the city is filled in.
    h=min((row for row in lots if row.ward=='Porters'),
          key=lambda row:dist((row.x,row.y),CENTRE))
    if dist((h.x,h.y),CENTRE)>.018 or dist(h.record()['door'],DOOR)>.018:
        raise ValueError('Resurvey the isolated fishing yard against its original house')
    return h


def z(x,y):
    return float(ground_z(x,y))


def foot(x,y):
    return (x,y,z(x,y))


def bind(f,x,y,z0,r=.052):
    for j in range(4):
        f.ring('Rope',x,y,z0+.015*j,r,.008,13,5,c=.67+.036*j)


def dry_fish(p,q):
    x,y,yaw=RACK
    base=z(x,y)
    f=p.sub(x,y,base,yaw)
    g=q.sub(x,y,base,yaw)
    for s in (-1,1):
        u=1.492*s
        level=z(*f.pt(u,0,0)[:2])-base
        f.drum('Cedar',u,0,level-.11,.061,2.175-level,11,c=.59,top=.049,b=.009,smooth=False)
        f.drum('Wood',u,0,2.058,.039,.009,n=9,c=.84)
        g.drum('Collision',u,0,level-.065,.07,2.128-level,n=9)
        f.beam('Cedar',(u-s*.012,0,1.44),(u-s*.388,0,1.95),.052,.055,c=.62)
        for t in (-1,1):
            h=z(*f.pt(u,t*.369,0)[:2])-base
            f.rod('Wood',(u,t*.369,h-.041),(u,0.,.72),.03,c=.59,n=8)
        bind(f,u,0,1.887)
        bind(f,u,0,.697,.059)
    f.rod('Wood',(-1.634,0,1.966),(1.628,0,1.966),.043,n=12,c=.66)
    g.box('Collision',0,0,1.918,3.244,.087,.085)
    def cord(t):
        return (-1.492+t*2.984,-.045-.014*sin(4*pi*t),1.886-.147*sin(pi*t))
    tube(f,'Rope',[cord(i/36.) for i in range(37)],.009,7,.735)
    # Tail-bound, hanging at different heights. Each end of twine
    # reaches its own knot on the sagging cord, including the double loops.
    for i,(loc,size,drop,yaw) in enumerate(((.11,.409,.123,29.),(.231,.342,.194,-18.),
               (.329,.448,.099,21.),(.51,.383,.123,-27.),(.638,.489,.149,11.),
               (.735,.345,.222,18.),(.858,.411,.085,-21.))):
        u,v,h=cord(loc)
        center=h-drop-size*.372
        sub=f.sub(u,v,center,yaw)
        gear.fish(sub,size,0.,hang=True,dry=i in (0,2,3,6))
        tube(f,'Rope',[(u-.014,v,h+.004),(u-.009,v-.009,h-.023),
                       (u+.018,v,h-drop+.011),(u,v,h-drop-.008)],.0035,5,.77)
        # An actual double hitch around the peduncle, below the fork.
        for a in (-.004,.004):
            sub.ring('Rope',0,0,size*.367+a,size*.021,.0034,n=10,sides=5,c=.92)
        f.rod('Rope',(u-.021,v,h),(u+.021,v,h),.014,n=8,c=.81)
    # A low drying rack for the second net. Keep a gap by the door path.
    x0,y0=454.54,250.45
    h=z(x0,y0)
    f=p.sub(x0,y0,h,17.)
    g=q.sub(x0,y0,h,17.)
    for s in (-1,1):
        u=s*1.038
        t=z(*f.pt(u,0,0)[:2])-h
        f.rod('Cedar',(u,0,t-.06),(u,0,1.664+s*.072),.039,c=.53,n=10)
        g.drum('Collision',u,0,t-.06,.045,1.724+s*.072-t,n=9)
        bind(f,u,0,1.531+s*.072,.041)
    def web(t,w):
        wave=sin(t*pi)
        return ((t-.5)*2.076+.05*w*sin(3*pi*t),
                w*(.122+.056*sin(t*6*pi))-.032*wave,
                1.555+.144*(t-.5)-.142*wave-w*(1.144+.066*sin(t*4*pi)))
    gear.net(f,web,24,14,.0034,.0084,.582)
    for j in range(8):
        u=(j+.5)/8
        gear.cork(f,web(u,0.))
        gear.sinker(f,web(u,1.))
    g.box('Collision',0,.061,.152,2.065,.159,1.273)
    # A full, separate basket waiting beside the drying rack.
    x,y=455.47,249.93
    h=z(x,y)
    gear.basket(p.sub(x,y,h-.006,28.,1.17))
    q.drum('Collision',x,y,h-.032,.247,.331,n=12)


def barrel(p,q,where,opened):
    """Staves, lower chimes, dark hoops, loose salt, lid and ladle."""
    x,y,yaw=where
    base=z(x,y)
    f=p.sub(x,y,base,yaw)
    g=q.sub(x,y,base,yaw)
    # Solid blocking follows the ground at all four corners. The casks
    # stand plumb even where the ground falls steeply towards the boat.
    for i in (-1,1):
        for j in (-1,1):
            u,v=.158*i,.15*j
            bottom=z(*f.pt(u,v,0)[:2])-base-.036
            f.box('Bedrock',u,v,bottom,.164,.191,.113-bottom,.008,c=.69)
    for i in range(3):
        f.box('Wood',0,(i-1)*.189,.103,.586,.184,.047,.006,c=.57,grain=1)
    f=f.sub(z=.15)
    g.drum('Collision',0.,0.,-.088,.302,1.037,n=14)
    profile=[(.0,.256),(.045,.26),(.254,.294),(.426,.3),(.637,.286),(.775,.264),(.821,.258)]
    f.lathe('Wood',0,0,0,[(h,r-.016) for h,r in profile],24,.39,caps=False)
    for i in range(24):
        shade=.67+.12*cos(i*2.23)+.046*sin(i*.883)
        lift=.004*sin(i*1.77)
        f.lathe('Cedar' if i%4==2 else 'Wood',0,0,0,
                profile+[(.829+lift,.256),(.831+lift,.235),(.813,.231),(.603,.255)],
                n=2,a=15*i,span=14.7,c=shade,caps=False,phase=.31*i)
    for j,(h,r) in enumerate(((.058,.269),(.228,.296),(.60,.296),(.734,.278))):
        f.lathe('Iron',0,0,h,[(0.,r-.004),(.005,r),(.041,r),(.045,r-.003)],
                n=28,c=.66,caps=False)
        for k in range(7):
            a=tau*(k+j*.37)/7.
            f.rod('Iron',((r-.003)*cos(a),(r-.003)*sin(a),h+.023),
                  ((r+.008)*cos(a),(r+.008)*sin(a),h+.023),.008,n=6,c=.95)
    if not opened:
        f.drum('Wood',0,0,.765,.24,.038,n=24,c=.49)
        for j in range(-3,4):
            half=(.235**2-(j*.064)**2)**.5
            f.box('Cedar',0,j*.064,.8,half*2,.062,.023,.003,c=.697-.063*sin(3*j),grain=1)
        for s in (-1,1):
            f.box('Wood',s*.102,0,.822,.032,.413,.022,.003,c=.54,grain=2)
        return
    f.lathe('FH_Brine',0,0,0,[(.67,.236),(.781,.237),(.803,.192),(.854,.098),(.871,.017)],
            n=22,c=.93,warp=.045)
    # Irregular facets catch the light above the mound even when close.
    for i in range(136):
        a=2.39996*i
        r=.226*((i+.5)/136)**.5
        height=np.interp(r,[0,.017,.098,.192,.235],[.873,.871,.854,.803,.781])
        k=.009+.012*sin(4.1*i)**2
        f.sub(r*cos(a),r*sin(a),height-.006,i*137.5).box(
            'FH_Brine',0,0,0,k,.79*k,k*.74,c=.85+.12*sin(8.6*i)**2)
    bowl=f.sub(-.042,.039,.86,-56.)
    bowl.lathe('Cedar',0,0,0,[(.0,.032),(.024,.066),(.056,.082),
               (.066,.081),(.065,.071),(.039,.057),(.015,.022)],n=15,c=.83)
    bowl.rod('Cedar',(.061,0,.054),(.322,0,.161),.018,n=9,c=.78,end=.71)
    bowl.rod('Rope',(.211,0,.116),(.258,0,.135),.017,n=10,c=.74)
    bowl.drum('FH_Brine',0,0,.024,.058,.025,n=12,c=.93)
    for i in range(9):
        a=2.39996*i
        bowl.sub(.042*cos(a),.042*sin(a),.048,i*26).box('FH_Brine',0,0,0,.012,.016,.01,c=.971)


def dinghy(p,q):
    """Drawn-up skiff with strakes, frames, looms, thwarts and a shore line."""
    x,y=BOAT
    base=z(x,y)
    f=p.sub(x,y,base)
    g=q.sub(x,y,base)
    # The hull follows one straight keel. Two timber rollers bridge the
    # changing slope at the waterline. Coordinates below are local.
    left,right=-1.07,.98
    gradient=(z(x+right,y)-z(x+left,y))/(right-left)
    def keel(u):
        return z(x+left,y)-base+.11+(u-left)*gradient
    def half(t):
        return .649*(1.-abs(t)**2.33)+.032+(1.-t)*.049
    def rib(t,level,side):
        u=1.885*t
        v=side*half(t)*level**.585
        rise=level*.516+(.111+.094*level)*t*t
        return (u,v,keel(u)+rise)
    for u in (left,right):
        v=keel(u)-.059
        f.rod('Cedar',(u,-.848,v),(u,.848,v),.079,n=11,c=.61)
        for s in (-1,1):
            ground=z(x+u,y+s*.59)-base
            f.beam('Wood',(u,s*.59,ground-.03),(u,s*.425,keel(u)+.193),.102,.08,c=.53)
    points=[i/10 for i in range(-10,11)]
    tube(f,'Wood',[rib(t,0.,1) for t in points],.067,8,.49)
    for side in (-1,1):
        tube(f,'Cedar',[rib(t,1.,side) for t in points],.037,8,.72)
        for t in points[1:-1:2]:
            tube(f,'Wood',[(a,b*.94,c+.019) for a,b,c in
                           (rib(t,k/6,side) for k in range(7))],.024,6,.66)
        for j in range(6):
            a,b=j/6,(j+1)/6
            for t0,t1 in pairwise(points):
                pts=[rib(t0,a,side),rib(t1,a,side),rib(t1,b,side),rib(t0,b,side)]
                c=.73+.096*cos(8*j)+.022*sin(t0*5)
                uv=[(u*.88,s) for u,s in ((t0,.0),(t1,.0),(t1,.22),(t0,.22))]
                m='Wood' if j in (0,1,4,5) else 'Cedar'
                f.face(m,pts,c,uv)
                f.face(m,pts[::-1],c*.91,uv[::-1])
        for j in (2,5):
            tube(f,'Wood',[rib(t,j/6,side) for t in points],.009,5,.395)
        for k in range(-3,4):
            u,v,w=rib(k/4,1.,side)
            f.drum('Iron',u,v,w+.024,.011,.012,7,c=.55)
    for t in (-1.,1.):
        edge=[rib(t,j/6,-1) for j in range(6,0,-1)]
        edge.extend(rib(t,j/6,1) for j in range(7))
        for a,b in pairwise(edge):
            f.beam('Wood',a,b,.057,.053,c=.73)
        for j in range(6):
            a,b=j/6,(j+1)/6
            pts=[rib(t,a,-1),rib(t,b,-1),rib(t,b,1)]
            if j:pts.append(rib(t,a,1))
            f.face('Cedar',pts,.74)
            f.face('Cedar',pts[::-1],.66)
        f.beam('Wood',edge[0],edge[-1],.061,.065,c=.61)
    for t in (-.61,.0,.547):
        a,b=rib(t,.78,-1),rib(t,.78,1)
        f.beam('Cedar',a,b,.213,.047,c=.687)
    for sign in (-1,1):
        # Broad oar blades, collars and the turned grip ends run down
        # the leaning hull over the three seat boards.
        def shaft(u,offset=0.):
            return (u,sign*(.179+offset),keel(u)+.53)
        f.rod('Wood',shaft(-1.352),shaft(.94),.024,c=.718,n=10)
        f.rod('Rope',shaft(-.28),shaft(-.181),.029,c=.671,n=10)
        f.rod('Cedar',shaft(-1.531),shaft(-1.34),.018,c=.738,n=9)
        f.beam('Cedar',shaft(.875),shaft(1.373),.093,.025,c=.816)
    for j in range(-4,4):
        t=(j+.5)/4
        u,_,zz=rib(t,0.,1)
        g.box('Collision',u,0,zz-.072,.471,1.9*half(t),.619)
    # Mooring end passes back to a stake on the bank.
    a,b,c=rib(-1.,1.,-1)
    u=-2.39
    ground=z(x+u,y-.381)-base
    f.rod('Cedar',(u,-.381,ground-.12),(u,-.381,ground+.591),.053,c=.642,n=9)
    bind(f,u,-.381,ground+.39,.057)
    tube(f,'Rope',[(a,b,c),(a-.09,b-.061,c-.027),(u+.221,-.29,ground+.382),
                   (u,-.381,ground+.412)],.014,7,.79)
    g.drum('Collision',u,-.381,ground-.12,.057,.716,9)


def walk(p):
    # The irregular dirt track samples the same triangle surface as the
    # campaign ground. It changes neither shore collision nor walkable grade.
    pts=np.array(WALK)
    lengths=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
    t=np.linspace(0,lengths[-1],round(lengths[-1]/.156))
    spine=np.column_stack([np.interp(t,lengths,c) for c in pts.T])
    tangent=np.gradient(spine,axis=0)
    tangent/=np.linalg.norm(tangent,axis=1)[:,None]
    normal=np.c_[-tangent[:,1],tangent[:,0]]
    width=(.482+.061*np.sin(t*2.56)+.034*np.cos(t*13.8)+.055*np.cos(t*8.9))
    edges=np.linspace(-1.,1.,6)
    xy=spine[:,None,:]+(normal*width[:,None])[:,None,:]*edges[None,:,None]
    height=ground_z(*xy.transpose(2,0,1))
    rows=np.concatenate((xy,(height+.009)[:,:,None]),axis=2)
    for i in range(len(rows)-1):
        for j in range(len(edges)-1):
            a,b=rows[i],rows[i+1]
            c=.653+.11*(1.-abs(edges[j]))+.037*sin(2.32*(i+j))
            pts=(a[j],b[j],b[j+1],a[j+1])
            for group in ((0,1,2),(0,2,3)):
                batch=[pts[k] for k in group]
                p.face('ClayLoam',batch,c,[(x*.47,y*.47) for x,y,_ in batch])
    # Pebbles and a few half-buried shingle strips on the steepest stretch.
    for i in range(3,len(spine)-1,2):
        s=-1 if (i//2)%2 else 1
        if i%10==3:continue
        x,y=spine[i]+s*normal[i]*(width[i]+.095*sin(i))
        r=.025+.042*abs(sin(i*7.48))
        p.round('Bedrock',x,y,z(x,y)-.46*r,r,r*.89,n=7,c=.6+.111*sin(i))
    for i in range(8):
        x=462.02+i*.73
        y=249.49+.061*cos(i*5.84)
        p.sub(x,y,z(x,y),6.*sin(i)).box('Bedrock',0,0,-.082,.237,.71+.062*cos(i),.121,.018,
                                            c=.624+.07*cos(i),chip=.97,offset=True)


def build(street):
    h=home(street.lots)
    p=Frame(sw.Piece('FH_FishingHousehold',df=False))
    q=Frame(sw.Piece('FH_FishingHouseholdBody','Proxy'))
    dry_fish(p,q)
    for j,at in enumerate(CASKS):
        barrel(p,q,at,bool(j))
    dinghy(p,q)
    p.mesh.save(limit=96.)
    q.mesh.save()
    walk(Frame(path:=sw.Piece('FH_FishingTrack',df=False,cast=False)))
    path.save(limit=115.)
    def view(label,pos,target,height,pitchAdjust=0.,fov=62.):
        x,y=pos
        a,b=target
        yaw=degrees(atan2(b-y,a-x))
        pitch=degrees(atan2(z(a,b)+height-z(x,y)-1.66,hypot(a-x,b-y)))
        return sw.stop(label,*foot(x,y),pitch+pitchAdjust,yaw,3.2)+[fov]
    views=[view('FisherDoor',TURN,DOOR[:2],1.36),
           view('FisherHouse',(462.4,248.97),RACK[:2],1.41,fov=78.),
           view('FisherCatch',(458.63,248.59),RACK[:2],1.28,fov=67.),
           view('FisherSalt',(461.38,250.06),CASKS[1][:2],.89,fov=58.),
           view('FisherSkiff',(467.57,248.25),BOAT,.44,fov=72.)]
    sw.inspection('FisherHouse',views)
    return dict(door=h.record()['door'],turn=foot(*TURN),beach=foot(*WALK[-1]),
                rack=foot(*RACK[:2]),salt=foot(*CASKS[1][:2]),boat=foot(*BOAT),
                cameras=views)

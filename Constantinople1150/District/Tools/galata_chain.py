"""A short, slack chain at the quay. The port remains open.

The lengths of the links draw on much later examples. Neither the
mechanism nor the length displayed is a claim for the installation of 1150.
"""
from mason import *
from tidewear import Exposed
from wharf import cord,coil
from galata_site import FORT,BEARING,SEA,LIP

def link(p,origin,axis,turn):
    # Closed oval, nominally .50 x .18 m including the .04 m bar.
    u=unit(cross(axis,(0.,0.,1.)))
    v=unit(cross(u,axis))
    broad=plus(times(u,cos(turn)),times(v,sin(turn)))
    def vertex(x,y):return plus(origin,plus(times(axis,x),times(broad,y)))
    pts=[]
    for side in (1,-1):
        for i in range(9):
            a=pi*(i/8-.5)
            pts.append(vertex(side*(.16+.07*cos(a)),side*.07*sin(a)))
    for i,a in enumerate(pts):
        p.rod('Iron',pts[i-1],a,.0214,n=7,c=.84)
    # A forge-welded crosspiece avoids distorting the long axes.
    p.rod('UmberBronze',vertex(0,-.074),vertex(0,.074),.017,n=6,c=.683)

def boom(p):
    # Sample by arc length to avoid separating links near the slope.
    # The last links leave the partly floating timber cradle under water.
    pts=[]
    for t in np.linspace(0,1,361):
        u=17.81*t
        z=.506+2.216*max(0.,1-u/9.1)**1.9-1.421*max(0.,(u-14.22)/3.59)**2
        pts.append((.861*t*t,24.475+u,z))
    a=np.asarray(pts)
    metric=np.r_[0,np.cumsum(np.linalg.norm(np.diff(a,axis=0),axis=1))]
    def at(d):return tuple(np.interp(d,metric,c) for c in a.T)
    for j,t in enumerate(np.arange(.103,metric[-1],.413)):
        link(p,at(t),unit(minus(at(t+.058),at(t-.058))),j*pi/2+.197)
    for j in range(3):
        u=9.161+j*2.176
        x,y,z=pts[round(360*u/17.81)]
        f=p.sub(x,y,0,a=3.-j*5.)
        for k in (-1,0,1):
            f.rod('OldDoor',(-1.49,.409*k,.038),(1.49,.409*k,.038),.211,n=11,
                  end=.907,c=.761)
        for side in (-1,1):
            f.box('Wood',.897*side,0,.19,.203,1.525,.165,.012,c=.823,grain=2)
            for k in (-1,1):
                f.drum('Iron',.897*side,.41*k,.309,.051,.061,n=7)
            f.box('Wood',.212*side,0,.294,.125,.193,.416,.013,c=.669)
        f.box('Wood',0,0,.193,.648,.276,.211,.021,c=.729)
    p.mesh.flush()

def pile(f,x,y,z):
    f.drum('Wood',x,y,-2.7,.19,z+2.7,10,c=.718,top=.16)
    for h in (z-.231,z-.114):
        f.drum('Iron',x,y,h,.198,.093,10,c=.685)

def windlass(f):
    for s in (-1,1):
        f.box('Wood',s*1.224,0,0,.423,.426,1.823,.036,c=.772)
        for j in (-1,1):
            f.beam('Cedar',(s*1.224,0,.963),(s*1.224,1.221*j,.053),.237,c=.737)
        for h in (.145,1.51):
            f.box('Iron',s*1.224,0,h,.451,.46,.118,c=.744)
    f.rod('Wood',(-1.676,0,1.097),(1.676,0,1.097),.293,n=13,c=.785)
    for x in (-1.571,-.863,.863,1.571):
        f.rod('Iron',(x-.067,0,1.097),(x+.067,0,1.097),.413,n=12,c=.751)
    for i in range(16):
        x=(i-7.5)*.097
        f.sub(x=x,a=90.).arch('LeatherRed',0,0,1.097,.318,.081,.065,n=14,span=360.)
    for x in (-1.669,1.669):
        for i in range(3):
            a=pi*i/3.+x*.43
            y,z=cos(a),sin(a)
            f.rod('Cedar',(x,y,1.097+z),(x,-y,1.097-z),.064,n=7,c=.92)

def stage(f):
    # Open tow channel. The double-sided platform leaves the links free.
    for side in (-1,1):
        a=f.sub(x=side*3.412)
        for j in range(4):
            y=25.64+j*2.447
            a.box('OldDoor',0,y,.622,4.777,.31,.247,.021,c=.694)
            for k in (-1,1):
                x=2.067*k
                pile(a,x,y,LIP+.379+(j%2)*.131)
                if j<3:a.beam('Wood',(x,y,.627),(x,y+2.478,-.646),.24,c=.618)
        for j in range(26):
            a.box('Cedar',0,25.302+j*.319,.858,4.786,.309,.209,.019,
                  c=a.rng.uniform(.498,.897),grain=1)
        if side==1:
            # A hand windlass, with the drum transverse to the chain.
            windlass(a.sub(0,28.064,1.076,a=90.))
            # Short messenger from a link to the wound side of the drum.
            cord(f,(.041,28.163,1.301),(3.455,28.018,1.831),.053,.186)
            a.box('Wood',1.585,31.932,1.067,.68,.447,.303,.033,c=.657)
            a.box('Iron',1.585,31.932,1.372,.969,.273,.136,.031,c=.562)
        else:
            coil(a,1.11,30.777,1.079,.48,6,61.)
            cord(a,(1.414,30.963,1.131),(2.067,32.981,1.417),.031,.119)
            for j in range(3):a.ring('Rope',2.067,32.981,1.394+.052*j,.188,.033,14,5,c=.787)
        for i in (-1,1):
            g=a.sub(2.117*i,25.625,1.327)
            for h in (0,.084):g.ring('LeatherRed',0,0,h,.208,.042,12,6)
        f.rod('Iron',(side*.804,25.587,.845),(side*.804,25.587,2.537),.079,n=9)
    # Timber cheeks and a heavy roll above the apron.
    for s in (-1,1):
        f.box('OldDoor',s*.712,25.718,LIP,.314,1.232,1.819,.032,c=.711)
        f.box('Iron',s*.712,25.773,2.511,.37,1.142,.214,.012,c=.683)
    f.rod('Iron',(-.855,25.69,1.889),(.855,25.69,1.889),.166,n=14)
    f.rod('Wood',(-.523,25.69,1.889),(.523,25.69,1.889),.242,n=18,c=.718)
    f.mesh.flush()

def mooring(fairlead):
    p=Frame(Exposed('KastellionChain',df=False))
    stage(p)
    boom(p)
    p.mesh.save(at=Frame(None,*FORT,SEA,BEARING).pt(fairlead,0.,0.),yaw=BEARING)

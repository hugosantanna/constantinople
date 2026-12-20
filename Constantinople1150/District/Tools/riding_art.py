"""The visitor's ash-grey riding donkey. All distances here are centimetres.
The Porters rig is shared. Saddle, cloth, irons, reins and coat are its own.
"""
from math import cos,sin,tau
import numpy as np
from monastery_craft import tube
import shore_pack_art as art
from shore_pack_art import COAT,TACK,BRASS,ink

KEY='FH_RidingDonkey'
BIT=(6.9,89.,107.8)
GRIP=(12.8,31.,148.)
BOOT=(32.,4.,54.)
SEAT=(0.,-6.,125.)


def pad(f):
    # Three thicknesses of woven wool. Warp follows the fall of the
    # blanket. The two stiffened ends of each turn sit proud of the fleece.
    rib=np.array([(-22.6,73),(-24.3,82),(-24.,91),(-21.3,98),(-16,103.7),
                  (-9,107.6),(0,109.),(9,107.6),(16,103.7),(21.3,98),
                  (24.,91),(24.3,82),(22.6,73)])
    for depth,rise,color in [(32.,.44,0x62392a),(31.,1.,0x9c5330),(30.,1.37,0xc09558),
                             (28.4,1.84,0x153943),(27.6,2.22,0x286170)]:
        curve=rib*[1.+rise*.019,1.]+[0.,rise]
        for j in range(len(curve)-1):
            f.face(COAT,[(x,y-5,z-.018*abs(y)*abs(x)/20)
                         for y,u in ((-depth,j),(-depth,j+1),(depth,j+1),(depth,j))
                         for x,z in [curve[u]]],ink(color))
        for s in (-1,1):
            tube(f,COAT,[(x,depth*s-5,z-.018*depth*abs(x)/20) for x,z in curve],.48,7,ink(color))
            tube(f,COAT,[(x*s,y-5,z-.018*abs(y)) for y in (-depth,0,depth)
                         for x,z in curve[-1:]],.53,7,ink(color))
    # Contrasting lozenges at the edges. Lighter piping catches the sun.
    curve=rib*[1.054,1.]+[0.,2.74]
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(curve,axis=0),axis=1))]
    outer=np.column_stack([np.interp(np.linspace(0.,d[-1],45),d,k) for k in curve.T])
    for s in (-1,1):
        for sign in (-1,1):
            tube(f,COAT,[(x,-5+s*(24.48+sign*1.49*(j%2)),z) for j,(x,z) in enumerate(outer)],
                 .227,5,ink(0xd0a466))
        for sign in (-1,1):
            for z,r,col in ((77,.44,0xca914d),(78.,.24,0x461e19),(79,.29,0xe1ba79)):
                tube(f,COAT,[(s*x,sign*y-5,z) for x,y in ((24.6,0.),(24.63,16.),(24.7,28.))],
                     r,6,ink(col))
            for i in range(9):
                x,y=s*24.,sign*(2.8*i+1.8)-5
                tube(f,COAT,[(x,y,75.),(x*.98,y,72.),(x*.97,y-.4,70.+.68*cos(5*i))],
                     .52,6,ink(0x985134 if i%3 else 0xbe985f))


def irons(f):
    # A broad girth under the ribs, two doubled stirrup leathers with
    # sliding buckles, pear shaped irons and a flat tread on each side.
    for dy in (-1.95,-.65,.65,1.95):
        tube(f,TACK,[(25.7*cos(t),8.+dy,83.+27.95*sin(t)) for t in np.arange(48)*tau/48],
             .86,7,ink(0x573124),True,(0,1,0))
    for s in (-1,1):
        strap=[(14.,4.,111.),(22.3,6.,101.),(27.,9.,92.),(28.,10.,80.),(30.8,11.,65.)]
        for dy in (-.74,.74):
            tube(f,TACK,[(s*x,y+dy,z) for x,y,z in strap],1.,7,ink(0x6a3a22))
        tube(f,TACK,[(s*(x+.95),y,z) for x,y,z in strap],.26,6,ink(0xb48656))
        for y,z,x in [(9.5,87.,27.5),(11.,65.,31.)]:
            tube(f,BRASS,[(s*x,y+t,z+u) for t,u in ((-2.6,-1.5),(-2.6,1.5),(2.6,1.5),(2.6,-1.5))],
                 .44,7,ink(0xb68446),True,(1,0,0))
        # Toe projects forward of the tread. The leathers pass inside
        # the calf. An empty pair of irons hangs at the same resting length.
        arc=[(-6.6,0),(-7.1,4.),(-6.3,8.8),(-4.1,13.2),(-1.45,16.6),
             (1.45,16.6),(4.1,13.2),(6.3,8.8),(7.1,4.),(6.6,0)]
        tube(f,BRASS,[(s*(33.6+x-.14*z),12.-.06*z,46.6+z) for x,z in arc],
             .79,9,ink(0x99713d),False,(0,1,0))
        for dy in (-1.,0.,1.):
            tube(f,BRASS,[(s*x,12.+dy,46.64) for x in (26.94,40.24)],.82,8,ink(0x8b632e))


def saddle(a):
    def leather(f):
        pad(f)
        irons(f)
        # Cantle and front bow. Slim walnut edging, punched nails and
        # stitched bands frame the leather rather than a cargo cross-tree.
        for face,y,w,h in [(-1,-25.,14.,122.8),(1,14.,11.,121.3)]:
            arch=[(s*w,y+face*(1.5-abs(s)),h-10.8*s*s)
                  for s in np.linspace(-1.,1.,23)]
            for dd,rad,col in ((-2.,2.14,0x4f2519),(0.,1.8,0x79432a),(1.2,.71,0xa56134)):
                tube(f,TACK,[(x,yy,z+dd) for x,yy,z in arch],rad,10,ink(col))
            tube(f,TACK,[(x,yy+1.33*face,z+.64) for x,yy,z in arch],.28,6,ink(0xc99652))
            for x,yy,z in arch[2:-1:3]:
                f.round(BRASS,x,yy+1.7*face,z-.68,.57,n=10,c=ink(0xd4aa5b))
    a.craft('Saddle',leather)
    # A narrow waist just behind the bow leaves room to turn the thigh.
    a.loft('Saddle',[(0.,y,z,x,r,c) for y,x,z,r,c in [
        (-27.2,8.,113.,2.,0x44281d),(-25.,14.5,114.2,4.6,0x67371e),
        (-21.,16.6,114.,4.5,0x64341f),(-14.,17.,113.6,3.8,0x764326),
        (-7.,15.7,113.,3.7,0x8d5636),(-1.,14.4,113.,3.9,0x935c35),
        (7.,12.8,113.,4.6,0x834726),(13.,13.,114.,4.2,0x663722),
        (16.,8.,113.7,2.3,0x552918)]],q=(0,0,1),n=28,mat=TACK)


def reins(a):
    # Seventeen moving rings form two independent branches. Both leather
    # ends meet a short slack bight so there is no loose lead below the bit.
    for side in (1,-1):
        keys=[]
        for i in range(8):
            k=f'Line{7-i if side==1 else 9+i:02d}'
            t=i/7
            x,y,z=(1-t)*np.array(BIT)+t*np.array(GRIP)
            a.bind[k]=(side*(x+3.4*sin(t*3.14159265)),y,z-7.5*sin(t*3.14159265))
            keys.append(k)
        a.loft(keys,[(*a.bind[k],.5,.87,0x6b3822) for k in keys],q=(0,0,1),n=8,mat=art.LINE)
    # Ring 8 gets its own knot, between the two animated hand ends.
    a.bind['Line08']=(0.,GRIP[1]-2.74,GRIP[2]-7.)
    def loop(f):
        tube(f,art.LINE,[a.bind['Line07'],a.bind['Line08'],a.bind['Line09']],
             .69,8,ink(0x633520))
    # Use a vertical arc for each branch. A lone static bight would stretch
    # across a diverging pair of hands, so skin its ends to the same rings.
    def weights(points):
        w=np.clip(points[:,0]/GRIP[0],-1.,1.)
        return [art.between('Line08','Line07' if x>0 else 'Line09',abs(x)) for x in w]
    a.craft(weights,loop)


def model():
    a=art.model((art.breast_and_breeching,saddle,reins),hook=False)
    # Pale mealy muzzle, smoke-grey pelage and dark limbs. Keep the marks
    # on the shoulders, eye, muzzle and dorsal stripe in the vertex paint.
    for v,w,f in a.groups[art.PELT]:
        col=v['rgba'][:,:3].astype('f')
        grey=(col@[.28,.58,.14])[:,None]
        pale=np.clip((grey-44.)/49.,0.,1.)
        tint=(grey*[1.13,1.09,1.04]+col*.13)*(1.-pale)+col*pale
        v['rgba'][:,:3]=np.rint(tint).clip(0.,255.)
    return a

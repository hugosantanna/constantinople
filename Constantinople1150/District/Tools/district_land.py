"""Continuous peninsula relief west of Slopes and south of Sykai.

Distances are district metres. This is a visible landscape and a shared
placement surface, not a second collision mesh or a survey of 1150 levels.
Use the existing City/Source/relief.py products, never resample a screenshot.
"""
from functools import lru_cache
from pathlib import Path
import numpy as np
from shore_plan import cut, coast, SEA

BUILD=Path(__file__).resolve().parents[2]/'City'/'Build'
# Start exactly where Sykai ends. X and Y values in their own frame.
NORTH=-306.
EAST=72.
BASE=-.738

def smooth(t):
    t=np.clip(t,0.,1.)
    return t*t*(3.-2.*t)

def box_distance(x,y,left,right,top,bottom):
    return np.maximum(np.maximum(left-x,x-right),np.maximum(top-y,y-bottom))

def street_base(x,y):
    # street.simple_floor() in v89. Do not paint the walking surface.
    return box_distance(x,y,-320.,77.24,-187.,303.)

def sample(grid,x,y):
    x=np.clip(x,0.,grid.shape[1]-1.00001)
    y=np.clip(y,0.,grid.shape[0]-1.00001)
    i=x.astype('i');j=y.astype('i')
    u=x-i;v=y-j
    return ((1.-u)*grid[j,i]+u*grid[j,i+1])*(1.-v)+((1.-u)*grid[j+1,i]+u*grid[j+1,i+1])*v

def surface(x,y):
    c,s=np.cos(np.radians(33.5)),np.sin(np.radians(33.5))
    u,v=x*c-y*s,x*s+y*c
    city=np.load(BUILD/'relief.npy')
    far=np.load(BUILD/'horizon.npy')
    z=sample(city,(u+6144.)/8.,(v+4672.)/8.)
    horizon=sample(far,(u+12288.)/32.,(v+11840.)/32.)
    d=box_distance(u,v,-5860.,1741.,-4384.,3151.)
    h=z+smooth(d/280.)*(horizon-z)+SEA
    # Grade the core beneath the existing rectangular substrate. The
    # landscaped fringe hides its exposed vertical edges from above.
    base=street_base(x,y)
    z=h+(BASE-.091-h)*smooth((87.-base)/90.)
    verge=.063*np.sin(.109*x+.013*y)+.044*np.sin(.213*y-.038*x)
    south=smooth((y-148.)/12.)*smooth((28.-x)/14.)
    shoulder=np.maximum(south,smooth((base+7.)/6.))
    z+=(.24+verge)*shoulder*smooth((45.-base)/35.)
    # Allow a platform for the race course with a falling natural grade
    # under the massive masonry at the Sphendone. The regional relief
    # already includes a shorter, idealized version of this terrace.
    hip=box_distance(x+.01339*(y-413.),y,-264.,-103.,191.,562.)
    z+=(-.632-z)*smooth((34.-hip)/34.)*smooth((650.-y)/86.)
    # A low plinth separates the Eirene model from the church precinct.
    irene=box_distance(x,y,-78.,23.,-216.,-145.)
    z+=(-.627-z)*smooth((34.-irene)/34.)
    return z

def triangle(axis,x):
    i=np.clip(np.searchsorted(axis,x,side='right')-1,0,len(axis)-2)
    return i,np.clip((x-axis[i])/(axis[i+1]-axis[i]),0.,1.)

def interpolate(grid,x,y):
    """Evaluate the actual diagonal of both triangles inside a rendered cell."""
    xs,ys,z=grid
    i,u=triangle(xs,x)
    j,v=triangle(ys,y)
    a=z[j,i];b=z[j,i+1];c=z[j+1,i];d=z[j+1,i+1]
    return np.where(u+v<=1.,a+u*(b-a)+v*(c-a),d+(1.-u)*(c-d)+(1.-v)*(b-d))

@lru_cache(None)
def eastern_grid():
    # Same samples and diagonals as panorama.panorama_land, restricted
    # to the city side of the Bosporus. No procedural jitter at x<=524.
    from panorama import altitude_sampler
    xs=np.arange(72.,611.,4.)
    ys=np.r_[-1468:-440:12.,-438:455:6.,462:1473:12.]
    x,y=np.meshgrid(xs,ys)
    from grove_site import level
    z=cut(x,y,altitude_sampler()(x,y))
    level(x,y,z)
    return xs,ys,z


@lru_cache(None)
def northern_grid(elevation=None):
    """Sykai also covers part of the old city along the southern bank."""
    from panorama import altitude_sampler
    from galata_ground import terrain
    ys=np.r_[-5778:-1474:52.,-1468:-440:12.,-438:-301:6.]
    xs=np.r_[-4918:-2470:46.,-2470:-1810:13.,-1810:-1590:5.,-1590:-1230:2.,
             -1230:-1020:2.,-1020:-472:8.,-472:70:14.,72.]
    seam=altitude_sampler()(np.full_like(ys,72.),ys)
    yy=np.unique(np.r_[ys,-1820:-1510:5.,-1510:-1310:2.,-1310:-1020:2.,-1020:-630:6.])
    z=(elevation or terrain())(*np.meshgrid(xs,yy))
    z[:,-1]=np.interp(yy,ys,seam)
    return xs,yy,z

@lru_cache(None)
def peninsula_grid():
    # Keep large areas of open water inexpensive and refine the immediate
    # background of the playable streets and the palace terraces.
    xs=np.r_[-4918:-2570:24.,-2570:-1090:12.,-1090:-426:7.,-426:72:3.,72.]
    ys=np.r_[-306:-230:6.,-230:309:3.,309:723:4.,723:1151:7.,
             1151:2380:12.,2380:3810:22.,3810:6280:42.]
    # Match both neighbouring pieces along their entire polylines. Include
    # their breakpoints in this grid and linearly interpolate extra points.
    sx,_,north=northern_grid()
    sy=np.r_[-438:455:6.,462:1473:12.,1478:6263:53.]
    xs=np.unique(np.r_[xs,sx]);ys=np.unique(np.r_[ys[ys<=sy[-1]],sy[sy>=NORTH]])
    x,y=np.meshgrid(xs,ys)
    z=surface(x,y)
    from panorama import altitude_sampler
    h=north[-1]
    edge=altitude_sampler()(np.full_like(sy,EAST),sy)
    z+=(np.interp(xs,sx,h)-z[0])[None,:]*smooth((NORTH+63.-y)/63.)
    z+=(np.interp(ys,sy,edge)-z[:,-1])[:,None]*smooth((x-21.)/51.)*smooth((y-NORTH)/13.)
    z[:,-1]=np.interp(ys,sy,edge)
    return xs,ys,z

def ground_z(x,y):
    """Surface Z in metres. Outside the mapped domain use dry() first."""
    x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float))
    z=np.empty(x.shape,float)
    for use,factory in (((x<=EAST)&(y>=NORTH),peninsula_grid),
                        ((x<=EAST)&(y<NORTH),northern_grid),(x>EAST,eastern_grid)):
        if np.any(use):z[use]=interpolate(factory(),x[use],y[use])
    return np.where(street_base(x,y)<=0.,np.maximum(BASE,z),z)

def dry(x,y,margin=1.5):
    x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float))
    active=((x>=-4918.)&(x<=EAST)&(y>=-3450.)&(y<=5050.))|(
             (x>=EAST)&(x<=524.)&(y>=-1130.)&(y<=1470.))
    return active&(ground_z(x,y)>SEA+margin)

def ground(x,y):
    return float(ground_z(x,y)) if dry(x,y,0.) else None

def sea():
    """Close the quadrant between GoldenHorn (y=96) and Propontis (x=287)."""
    from stonework import Piece
    from strait import SPAN
    from galata_ground import lattice
    xs=np.r_[-6144:-4480:256.,-4480:-1920:96.,-1920:-832:16.,-832:-64:64.,-64:287:96.,287.]
    ys=np.arange(96.,13633.,96.)
    x,y,f=lattice(xs,ys)
    xy=np.column_stack((x.ravel(),y.ravel()))
    u,v=coast(*xy.T)
    p=Piece('SouthSea',cast=False,df=False,nanite=False)
    rgba=np.full((len(xy),4),255,'u1')
    rgba[:,3]=0
    p.raw('Marmara',np.column_stack((xy,np.full(len(xy),SEA))),
          np.tile([0.,0.,1.],(len(xy),1)),xy/8.,f,rgba,
          np.column_stack((.5+u/SPAN,v/SPAN)))
    p.save()

def build():
    from stonework import Piece, surfaces
    from galata_ground import lattice
    sea()
    xs,ys,z=peninsula_grid()
    x,y,f=lattice(xs,ys)
    dy,dx=np.gradient(z,ys,xs)
    v=np.column_stack((x.ravel(),y.ravel(),z.ravel()))
    n=np.column_stack((-dx.ravel(),-dy.ravel(),np.ones(z.size)))
    n/=np.linalg.norm(n,axis=1)[:,None]
    u,w,h=v.T
    h=h-SEA
    mask=h[f].max(axis=1)>-1.89
    f=f[mask]
    # Green and straw on the slopes, dry exposed buff stone closer to the
    # water. Grain frequencies are metric, shared over the entire peninsula.
    a=np.sin(.034*u+.021*w)*np.cos(.047*w-.02*u)
    a+=.51*np.sin(.12*u-.052*w)+.21*np.sin(.108*w+.39*u)
    a+=.12*np.sin(2.1*u+1.7*w)*np.sin(.84*w)
    grass=np.array([.235,.437,.284])+smooth(a*.62+.453)[:,None]*[.465,.299,.06]
    beach=np.array([.94,.79,.625])+a[:,None]*.052
    turf=beach+(grass-beach)*smooth((h-1.12)/6.)[:,None]
    turf*=smooth((h+.3)/2.)[:,None]*.335+.665
    turf*=np.random.default_rng(1150143).uniform(.801,1.053,len(v))[:,None]
    rgb=np.column_stack((np.clip(turf*255,0,255),np.full(len(v),255))).astype('u1')
    surfaces['PeninsulaTurf']=dict(surfaces['Dust'],color=[.644,1.133,1.323])
    p=Piece('Peninsula',df=False,cast=False)
    near=(u>-1630.)&(w<1270.)
    fine=np.all(near[f],axis=1)
    for indices,material in ((f[~fine],'Upland'),(f[fine],'PeninsulaTurf')):
        # Compact the two sections to avoid keeping a copy of the empty
        # seabed or unused vertices from the other section.
        use=np.zeros(len(v),bool)
        use[indices]=True
        remap=np.cumsum(use,dtype='i')-1
        p.raw(material,v[use],n[use],v[use,:2]/4.533,remap[indices],rgb[use])
    p.save()

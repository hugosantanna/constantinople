"""Three private lookouts, identified by trade clothes and silhouette.

Keep the Gate man's greying crop, the Lane woman's short indigo mantle and
the runner's faded band visible in profile. No heraldry or shared uniform.
"""
from __future__ import annotations

from math import pi, tau

import numpy as np

from kit import LR, between, colour, ease, stonework, tailor, unit
import groom
import occupations
import whiskers


ROLES = ('watch_gate','watch_lane','watch_port')
CUTS = {'watch_gate':'receding','watch_lane':'veiled','watch_port':'short'}
BROWS = {
    'watch_gate':groom.Style(12.1,15.6,10.7,25.6,8.6,284,-1.34,.52,.86),
    'watch_lane':groom.Style(12.8,18.7,11.7,24.8,5.2,193,1.52,.067,1.16),
    'watch_port':groom.Style(13.7,15.3,12.2,26.7,6.5,229,.56,.005,.96),
}
SKIN = {'watch_gate':[.79,.681,.56],'watch_lane':[.744,.615,.512],
        'watch_port':[.668,.514,.389]}


def workday(o):
    """Sun and wind on cheeks, brows and the top of the nose."""
    key = o.pieces['visible'][0]
    m,p,w,uv,f,c,n = o.buffers[key]
    eye = np.mean(o.a.eye,axis=0)
    x,y,z = ((p-eye)*1000./o.k).T
    gate,port = o.name=='watch_gate',o.name=='watch_port'
    sun = ease((y+4.)/32.)
    cheek = np.exp(-((abs(x)-42.)/23.)**2-((z+31.)/17.)**2)
    nose = np.exp(-(x/12.)**2-((z+32.)/20.)**2)
    ridge = np.exp(-((abs(x)-33.)/31.)**2-((z-23.)/13.)**2)
    light = (cheek+.73*nose+.52*ridge)*sun
    warm = [ .169,-.141,-.193] if port else [.136,-.071,-.098] if gate else [.099,-.032,-.066]
    tint = c*(1.+light[:,None]*warm)
    # The left and right upper cheeks catch the light a little differently.
    shape = p.copy()
    if port:
        move = (.9-.91*ease(x/24.))*cheek*sun
        shape[:,1] += o.k*.0011*move
    elif gate:
        move = np.exp(-((z+34.)/12.)**2-(x/12.)**2)*sun
        shape[:,0] -= o.k*.0019*move
        shape[:,1] += o.k*.0015*move
    else:
        move = np.exp(-((z+26.)/11.)**2-((abs(x)-48.)/14.)**2)*sun
        shape[:,1] += o.k*.0019*move
    normal = unit(n+tailor.normals(shape,f)-tailor.normals(p,f))
    o.buffers[key] = m,shape,w,uv,f,tint,normal


def cropped(o):
    """Scatter short grey fans from the actual chin and jaw, tapering at the lip."""
    rng = np.random.default_rng(stonework.seedfor(o.name+' flecked jaw'))
    mm = o.k*.001
    centre = np.mean(o.a.eye,axis=0)
    index = o.pieces['visible'][0]
    m,v,w,uv,f,c,n = o.buffers[index]
    def coverage(points):
        x,y,z = ((points-centre)/mm).T
        border = -83.+45.6*ease((abs(x)-12.)/43.)+2.4*np.cos(.175*x-.42)
        border += 4.42*np.exp(-(x/6.8)**2)
        side = ease((border-z)/7.1)*ease((z+123.)/12.)
        support = ease((y+48.)/48.)*ease((52.-y)/14.)*ease((69.-np.abs(x))/8.)
        sideburn = np.exp(-((abs(x)-67.)/8.)**2-((y+46.)/11.)**2)
        sideburn *= ease((z+57.)/17.)*ease((12.-z)/23.)
        return np.minimum(1.,side*support+.81*sideburn)
    flecks = coverage(v)
    dusk = c*(1.-flecks[:,None]*[.57,.46,.36])
    o.buffers[index] = m,v,w,uv,f,dusk,n
    a,b,d = v[f].transpose(1,0,2)
    size = np.linalg.norm(np.cross(b-a,d-a),axis=1)
    mass = coverage((a+b+d)/3.)*size
    target = f[rng.choice(len(f),3910,p=mass/mass.sum())]
    bary = rng.dirichlet([1.,1.,1.],len(target))
    def sample(field):
        return np.einsum('ij,ijk->ik',bary,field[target])
    keep = coverage(sample(v))>.06
    target,bary = target[keep],bary[keep]
    p,wt,normal = sample(v),sample(w),unit(sample(n))
    groom.shade(o,sample(uv),.34,1.73)
    count = len(p)
    t = np.array([0.,.36,.76,1.])[None,:]
    x,y,z = ((p-centre)/mm).T
    grey = .54+.21*ease((abs(x)-13.)/21.)+.054*np.sin(.53*x+.2*z)
    full = coverage(p)*(.86+.42*ease((-z-76.)/24.))
    length = rng.uniform(3.8,12.3,count)*(.39+.62*full)
    # A little curl keeps a broad ribbon from flashing in profile. The
    # weight at the hair root follows the jaw on spoken syllables.
    down = np.stack([-.28*x/53.,.23*np.cos(x*.054),-np.ones_like(x)],axis=1)
    axis = unit(normal*.71+rng.normal(0.,.161,p.shape)+down)
    across = unit(np.cross(axis,normal))
    curve = np.sin(t*pi)*rng.uniform(-1.11,1.03,(count,1))
    path = p[:,None]+mm*((t*length[:,None])[...,None]*axis[:,None]
                         +.61*np.sin(pi*t)[...,None]*normal[:,None]+curve[...,None]*across[:,None])
    radius = rng.uniform(.227,.516,(count,1))*(1.-.91*t*t)
    salt = rng.random(count)<grey
    tint = between(o.hair*.51,colour(0xbab4a7),salt*rng.uniform(.13,.66,count))
    tint *= rng.uniform(.79,1.23,(count,1))
    groom.strands(o,'beard',path,wt[:,None],normal[:,None],radius,tint[:,None])
    face = groom.Shell(o.buffers[index])
    whiskers.moustache(o,face,rng)
    from exchange import temples
    temples(o,face,rng)


def braid(o):
    """Three turns of worn wool binding over the gate lookout’s belt."""
    from costume import panel
    grid,p,w,_ = panel(o,'girdle')
    center = .5*(p[grid[2]]+p[grid[3]])
    weight = .5*(w[grid[2]]+w[grid[3]])
    k = o.k
    outward = unit((center-[0.,.014*k,0.])*[1.,1.,0.])
    # Densify the winding to keep its silhouette independent of belt facets.
    count = len(center)-1
    u = np.linspace(0.,count,313)
    i = np.minimum(count-1,u.astype(int))
    t = tau*u/count
    axis = unit(between(outward[i],outward[i+1],u-i))
    points = between(center[i],center[i+1],u-i)
    heights = between(weight[i],weight[i+1],u-i)
    for j in range(2):
        turn = points+k*(.009+.0021*np.cos(2.*t+j))[:,None]*axis
        turn[:,2] += k*(.017+.011*j+.009*np.sin(t+.49*j)+.0032*np.cos(4.*t))
        for h,tone in enumerate((o.band*1.61,colour(0xc19054),colour(0xa47341))):
            phase = t*31.+tau*h/3.
            path = turn+.0033*k*axis*np.cos(phase[:,None])
            path[:,2] += .0033*k*np.sin(phase)
            o.tube('Homespun',path,heights,.00324*k,tone,n=4,tag='waist')
    # A square knot at the left hip and two short ends turned back on themselves.
    j = -8
    anchor = center[j]+k*(.015*outward[j]+[0.,0.,.021])
    for side in (-1,1):
        a = np.linspace(-.51*pi,1.92*pi,43)
        dx = side*.018*np.sin(a)
        curve = np.stack([dx,.013*np.cos(a)+.003*side,.011*np.sin(a*2.)-.018*np.sin(a/4.)],-1)
        o.tube('Homespun',anchor+k*curve,weight[j],.00561*k,0xb88854,n=7,tag='waist')


def lane_head(o,blue):
    """A linen undercloth with a slanting indigo wrap, the free end tucked in."""
    from tailoring import kerchief_fit
    k = o.k
    eye = np.mean(o.a.eye,axis=0)
    az = np.linspace(-pi,pi,119)[None,:]
    v = np.linspace(0.,1.,32)[:,None]
    polar = v*(pi/2.-.0004)
    front,side = np.cos(az),np.sin(az)
    rear = (.5-.5*front)**1.42
    fold = .0027*np.sin(14.*az+7.*v)+.00174*np.cos(19.*az-4.*v)
    hem = .037-.144*rear+.009*side-.018*(1.-front**2)
    x = -(.097+fold+.016*rear)*np.cos(polar)*side+.009*np.sin(polar)
    y = -.086+(.122+fold+.009*rear)*np.cos(polar)*front-.023*np.sin(polar)
    z = hem*(1.-np.sin(polar))+(.124+fold*.49*np.cos(polar))*np.sin(polar)
    outer = eye+k*np.stack((x,y,z),axis=2)
    points = kerchief_fit(o,outer)
    base = eye+[0.,-.077*k,.016*k]
    normal = unit(points-base)
    clearance = o.cast(base,normal)+k*(.011+.0032*ease(v/.21)) - np.linalg.norm(points-base,axis=2)
    points += normal*np.maximum(.0032*k,np.minimum(.032*k,clearance))[...,None]
    cream = colour(0xe2c79f)
    shade = cream*(.88+17.*fold)[...,None]
    o.sheet('Homespun',points,'head',shade,cyclic=False,tag='kerchief',scale=.201)
    s = np.linspace(0.,1.,15)[:,None]
    h = .45+1.47*np.sin(az+.4)+1.31*np.cos(2.*az+.03)+s*(6.64+1.51*side)
    h += 4.24*rear
    h = np.clip(h,.025,16.)
    i = np.floor(h).astype(int)
    j = np.arange(az.size)
    strip = between(points[i,j],points[i+1,j],h-i)
    swell = .0071+.00231*np.cos(17.*s+3.*az)+.0015*np.sin(28.*s+4.*az)
    strip += k*swell[...,None]*unit(strip-base)
    tint = blue*(.56+55.*swell)[...,None]
    tint[[1,12,13]] = cream*.83
    o.sheet('Homespun',strip,'head',tint,cyclic=False,tag='kerchief',scale=.236)
    for edge in (0,-1):
        o.tube('Homespun',strip[edge],'head',.00156*k,blue*.62,n=6,tag='kerchief')
    # The end loops behind the left ear. Neither pin nor cloth follows
    # the jaw as she speaks.
    tuck = eye+k*np.array([.067,-.151,-.023])
    a = np.linspace(0.,tau,45)
    for j in range(3):
        loop = np.stack([.023*np.cos(a)+.002*np.sin(9.*a),.031*np.sin(a),
                         .014*np.cos(a-.9)+.009*(j-1)],axis=-1)
        o.tube('Homespun',tuck+k*loop,'head',.011*k,blue*(.73+j*.14),n=8,tag='kerchief')


def lane(o,shade):
    """Shorten a shoulder mantle in back and pick out its lower folded edge."""
    blue = colour(shade)
    lane_head(o,blue)
    occupations.mantle(o,shade)
    first = o.pieces['mantle'][0]
    k = o.k
    collar = o.a.joint('neck_01')[2]/k
    for j in o.pieces['mantle']:
        m,p,w,uv,f,c,n = o.buffers[j]
        x,y,z = (p/k).T
        height = collar-z
        h = ease((height-.17)/.59)
        moved = p.copy()
        moved[:,2] += k*h*(.199+.049*np.sin(9.*x)-.051*np.maximum(0.,-y))
        moved[:,0] -= k*h*(.022+.063*x)
        dye = c.copy()
        if j==first:
            width = int(f[0].max())
            panel = dye.reshape(-1,width,3)
            panel[[-3,-4,-8]] = o.band*.94
            panel[-6] *= .61
            panel[:,-3] = o.band*.82
        o.buffers[j] = m,moved,w,uv,f,dye,unit(n+tailor.normals(moved,f)-tailor.normals(p,f))


def port(o,shade):
    """A bleached band with its loose corner tucked behind the head."""
    mm = o.k*.001
    base = np.mean(o.a.eye,axis=0)+mm*np.array([0.,-77.,11.])
    a = np.linspace(-pi,pi,125)[None,:]
    v = np.linspace(0.,1.,18)[:,None]
    side,front = np.sin(a),np.cos(a)
    # Keep the band below the crown, across the brow and above each ear.
    theta = .096+.138*front+.049*side+.047*np.sin(2.*a-.67)
    theta = theta+v*(.304+.061*side)
    # Compress the flyaways caught beneath the band, leaving the top
    # fringe loose. Moving the whole strip out made it float at the brow.
    for i in o.pieces['cap']+o.pieces['locks']+o.pieces['stray']:
        m,p,w,uv,f,c,n = o.buffers[i]
        direction = unit(p-base)
        az = np.arctan2(-direction[:,0],direction[:,1])
        edge = np.interp(az,a[0],theta[0])
        upper = np.interp(az,a[0],theta[-1])
        height = np.arcsin(np.clip(direction[:,2],-1.,1.))
        pressed = ease((height-edge+.054)/.047)*ease((upper-height+.047)/.04)
        support = o.cast(base,direction)
        gap = np.linalg.norm(p-base,axis=1)-support
        adjusted = p-direction*(pressed*np.maximum(gap-mm*4.7,0.))[:,None]
        o.buffers[i] = m,adjusted,w,uv,f,c,n
    outward = np.stack((-side*np.cos(theta),front*np.cos(theta),np.sin(theta)),-1)
    rise = 7.9+4.6*v+1.32*np.cos(14.*v-3.*a)+1.12*np.cos(29.*v+4.*a)
    radius = o.cast(base,outward)+mm*rise
    p = base+radius[...,None]*outward
    dye = colour(shade)
    tint = dye*(.83+.15*np.sin(17.*v+a)+.08*np.cos(11.*a-7.*v))[...,None]
    tint[[1,3,14]] = o.dye*.82
    o.sheet('Homespun',p,'head',tint,cyclic=False,scale=.216,tag='kerchief')
    for j in (0,-1):
        o.tube('Homespun',p[j],'head',mm*1.58,dye*.74,n=6,tag='kerchief')
    center = p[8,-13]-mm*np.array([3.,6.,3.])
    o.bead('Homespun',center,'head',mm*np.array([21.,17.,16.]),dye,n=18,m=12,tag='kerchief')
    u = np.linspace(-1.,1.,12)[None,:]
    s = np.linspace(0.,1.,19)[:,None]
    for g in (-1.,1.):
        fold = np.sin(5.*u-s*2.)
        xyz = np.stack([8.5*fold+11.*u+6.4*g*s-9.,11.*np.cos(3.41*s+g*.3)-8.*s-7.*u,
                        -s*(51.+9.*g)+3.6*u+3.*fold],-1)
        tint = dye*(.93+.18*fold)[...,None]
        tint[[-2,-4]] = o.dye*.66
        o.sheet('Homespun',center+mm*xyz,'head',tint,cyclic=False,tag='kerchief',scale=.2)
    from costume import sash
    sash(o,shade)


def dress(o,tone):
    if o.name=='watch_gate':
        braid(o)
        cropped(o)
    if o.name=='watch_port':
        port(o,tone['accent'])
    if o.name=='watch_lane':
        lane(o,tone['accent'])

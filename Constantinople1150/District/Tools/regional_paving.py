"""Eleven original paving and earth studies for secondary streets.

An earlier paved street and drains came to light at Sirkeci. For the limits
of the evidence see Altan and Ercan, Discovering and Preserving Byzantine
Constantinople, p. 9:
https://edizionicafoscari.it/media/pdf/books/978-88-6969-590-2/978-88-6969-590-2_XxT8Oub.pdf#page=23
The materials, patterns, wear and their distribution in 1150 are artistic
interpretations (D). No assigned street is an archaeological reconstruction.

QuarterLanes calls Piece.raw with the ground plane divided by 2.61. All maps
share this metric so an adjoining threshold has the same texel density.
The main Mese and the landmark approaches have their own materials.
"""
from hashlib import blake2b
from typing import NamedTuple

import cv2
import numpy as np


METRES = 2.61


class Paving(NamedTuple):
    bed: tuple              # compacted dirt or joints, sRGB
    stones: tuple           # two endpoints of the aggregate mix
    bond: str
    count: tuple            # courses, cells or bricks across the repeat
    height: float           # nominal relief at a joint, in mm
    scatter: int            # number of loose chips and flakes
    rough: int              # worn top, linear byte value
    damp: float             # propensity to retain moisture


FINISHES = {
    'blachernai': Paving((132,124,106), ((158,154,136),(138,146,138)), 'riven', (7,11), 10., 1010, 182, .30),
    'western':    Paving((157,139,110), ((184,173,146),(135,124,106)), 'loess', (44,39), 5., 2420, 215, .10),
    'mese':       Paving((136,124,107), ((162,154,136),(134,140,139)), 'elbow', (16,16), 7., 690, 155, .23),
    'horn':       Paving((111,104,94),  ((142,137,125),(107,119,120)), 'cobbles', (16,21), 11., 1710, 164, .75),
    'lykos':      Paving((117,106,88),  ((128,126,115),(105,109,97)), 'sunk', (9,11), 9., 1620, 184, .86),
    'stoudios':   Paving((123,111,95),  ((150,124,113),(160,153,137)), 'slips', (9,22), 7., 870, 182, .26),
    'marmara':    Paving((144,134,117), ((173,155,143),(135,145,145)), 'shingle', (19,33), 7., 2470, 181, .39),
    'firsthill':  Paving((137,133,119), ((168,165,152),(144,153,152)), 'flags', (5,7), 6., 550, 151, .16),
    'mangana':    Paving((143,132,103), ((172,152,117),(132,130,111)), 'grit', (41,34), 6., 2080, 198, .23),
    'acropolis':  Paving((124,112,99),  ((143,133,130),(158,150,132)), 'spolia', (6,8), 11., 1230, 177, .37),
    'east':       Paving((147,128,112), ((164,124,103),(153,142,124)), 'sherds', (16,28), 6., 1710, 199, .27),
}


def _smooth(x):
    a = np.clip(x, 0., 1.)
    return a*a*(3.-2.*a)


def _mix(a, b, t):
    return a+(b-a)*t[...,None]


def _courses(rng, x, y, count, bond):
    """Individual headers and stretchers with different bed heights."""
    nx,ny = count
    if bond == 'elbow':
        # Interlocking 2:1 units, turned through 45 degrees in plan. With
        # a multiple of four units both diagonals meet across each repeat.
        p,q = (x+y)*nx,(y-x)*ny
        i,j = np.floor(p).astype('i'),np.floor(q).astype('i')
        stripe = (i-j)%4
        i -= (stripe == 1)
        j -= (stripe == 2)
        dx = np.where(stripe<2, 1., .5).astype('f')
        dy = 1.5-dx
        scale = METRES/(2.**.5*nx)
        a = (dx-abs(p-i.astype('f')-dx))*scale
        b = (dy-abs(q-j.astype('f')-dy))*scale
        return a,b,(j%ny)*nx+(i%nx),nx*ny

    # Vary each course, and let the end of each run wrap through the seam.
    if bond == 'slips':
        x,y = y,x
    split = rng.uniform(.82,1.18,ny).astype('f').cumsum()
    split /= split[-1]
    rows = np.r_[np.float32(0.),split]
    v = (y+.5*split[0])%1.
    j = np.searchsorted(split,v,side='right')%ny
    b = np.minimum(v-rows[j],rows[j+1]-v)
    count = nx+rng.integers(-1,2,ny)
    ends = np.zeros((ny,nx+2),'f')
    for k,amount in enumerate(count):
        run = rng.uniform(.55,1.45,amount).astype('f').cumsum()
        ends[k,1:amount+1] = run/run[-1]+k
    u = (x+rng.random(ny,dtype='f')[j])%1.+j.astype('f')
    joins = ends[ends>0.]
    tile = np.searchsorted(joins,u,side='right')%len(joins)
    start,stop = np.r_[np.float32(0.),joins][tile],joins[tile]
    a = np.minimum(u-start,stop-u)
    if bond == 'spolia':
        # Reuse broken courses by dressing another stone to the broken edge.
        cut,slope,phase = rng.random((3,len(joins)),dtype='f')[:,tile]
        split = (stop-start>.132)&(cut>.42)
        line = u-start-(.31+.38*phase)*(stop-start)
        line += (slope-.5)*(v-.5*(rows[j]+rows[j+1]))
        a = np.where(split,np.minimum(a,abs(line)),a)
        return a*METRES,b*METRES,2*tile+(split&(line>0)),2*len(joins)
    return a*METRES,b*METRES,tile,len(joins)


def _fieldstones(rng, x, y, count):
    """A toroidal bed of irregular stones. Return inset and crown distances."""
    nx,ny = count
    u,v = x*nx,y*ny
    i,j = np.floor(u).astype('i'),np.floor(v).astype('i')
    du,dv = u-i.astype('f'),v-j.astype('f')
    sites = .09+.82*rng.random((2,ny*nx),dtype='f')
    nearest = second = np.full_like(x,10.)
    tile = np.zeros_like(i)
    for row in (-1,0,1):
        for col in (-1,0,1):
            idx = ((j+row)%ny)*nx+(i+col)%nx
            d = (du-col-sites[0,idx])**2 + (dv-row-sites[1,idx])**2
            tile = np.where(d<nearest,idx,tile)
            second = np.minimum(second,np.maximum(nearest,d))
            nearest = np.minimum(nearest,d)
    radius = np.sqrt(nearest)
    return (np.sqrt(second)-radius)*(.5*METRES/max(count)),radius,tile,nx*ny


def _scatter(rng, n, number, chaff):
    """Stamp loose shards and plant fibres with identical overlaps at edges."""
    # Work at fixed detail so small stones survive both bake resolutions.
    side = 1024
    pad = 24
    bitmap = np.zeros((side+2*pad,)*2,'f')
    tot = number+chaff
    radius = rng.uniform(.17,1.,tot)**2*5.+1.35
    radius[number:] *= 2.9
    shape = rng.uniform(.43,.95,tot)
    shape[number:] = rng.uniform(.074,.29,chaff)
    angle = rng.uniform(-np.pi,np.pi,(tot,1))
    phi = np.arange(7)*(2.*np.pi/7.)+rng.uniform(-.33,.33,(tot,7))
    amp = rng.uniform(.66,1.12,phi.shape)*radius[:,None]
    a,b = amp*np.cos(phi),amp*np.sin(phi)*shape[:,None]
    c,s = np.cos(angle),np.sin(angle)
    center = rng.uniform(pad,pad+side,(tot,1,2))
    points = np.rint(center+np.stack((a*c-b*s,a*s+b*c),axis=-1)).astype('i')
    tone = rng.uniform(.25,1.,tot)*rng.choice((-1.,1.),tot)
    tone[number:] = -rng.uniform(.35,.95,chaff)
    for pts,t,(cx,cy) in zip(points,tone,center[:,0]):
        # Clip only after copying the part of each polygon over the wrap.
        shift_x = side if cx<2*pad else -side if cx>side else 0
        shift_y = side if cy<2*pad else -side if cy>side else 0
        cv2.fillConvexPoly(bitmap,pts,float(t))
        if shift_x:
            cv2.fillConvexPoly(bitmap,pts+(shift_x,0),float(t))
        if shift_y:
            cv2.fillConvexPoly(bitmap,pts+(0,shift_y),float(t))
        if shift_x and shift_y:
            cv2.fillConvexPoly(bitmap,pts+(shift_x,shift_y),float(t))
    bitmap = cv2.GaussianBlur(bitmap,(5,5),.68)[pad:-pad,pad:-pad]
    return cv2.resize(bitmap,(n,n),interpolation=cv2.INTER_AREA)


def make(key, n):
    """Return uint8 sRGB, tangent normal, packed AO/roughness/metal and metres."""
    spec = FINISHES[key]
    bond = spec.bond
    seed = blake2b(('Lane:'+key).encode(),digest_size=4).digest()
    rng = np.random.default_rng(int.from_bytes(seed,'little'))
    y,x = (np.indices((n,n),dtype='f')+.5)/n

    def noise(nx,ny=None):
        src = rng.standard_normal((ny or nx,nx),dtype='f')
        return cv2.remap(src,x*nx+rng.random(),y*(ny or nx)+rng.random(),
                         cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)

    cloud = .58*noise(6)+.65*noise(13)
    grain = .81*noise(34)+.55*noise(67)
    grit = .78*noise(138)+.66*noise(226)
    sand = .87*noise(487)+.46*noise(912)
    dirt = .58*noise(9)+.57*noise(21)+.28*grain+.31*grit
    wear = _smooth(.53+cloud*.34+noise(8)*.26)
    wet = _smooth(.31+dirt*.37-cloud*.11+.11*grain)*spec.damp
    pores = _smooth((-sand-.53*grit-1.03)*1.7)
    chips = _scatter(rng,n,spec.scatter,
                     {'loess':113, 'sunk':185, 'grit':126, 'sherds':113}.get(bond,0))
    dressed = bond in ('riven','elbow','slips','flags','spolia')
    warp = {'riven':.008,'flags':.003,'sunk':.016,'spolia':.009}.get(bond,.005)
    def bend():
        return warp*(.7*noise(6)+.38*noise(14)+.23*noise(37)+.16*noise(118))/METRES
    u,v = x+bend(),y+bend()

    if dressed:
        a,b,tile,size = _courses(rng,u,v,spec.count,bond)
        # Knock corners off single blocks. Chips are largest on reused faces.
        radius = {'riven':.043,'flags':.024,'elbow':.012,'slips':.019,'spolia':.069}[bond]
        cut = radius*rng.uniform(.22,1.23,size).astype('f')[tile]
        edge = np.minimum(np.minimum(a,b),.707*(a+b-cut))
        crown = _smooth(edge/.051)
        cover = 1.
    else:
        if bond in ('shingle','sherds'):
            u,v = u+v,v-u
        edge,r,tile,size = _fieldstones(rng,u,v,spec.count)
        # Shore stones are water-rounded. Hard quarry chips break into facets.
        if bond in ('cobbles','shingle','grit'):
            radius = {'cobbles':.60,'shingle':.57,'grit':.66}[bond]
            scale = METRES/max(spec.count)
            rim = (radius-r)*scale
            blend = .17*scale
            edge = np.minimum(edge,rim)-np.maximum(0.,blend-abs(edge-rim))**2/(4.*blend)
        crown = _smooth(1.-r*1.6)
        coverage = {'cobbles':1.21,'shingle':.92,'sunk':-.24,'sherds':-.04,
                    'loess':-.89,'grit':.16}[bond]
        exposure = rng.standard_normal(size,dtype='f')[tile]
        cover = _smooth(.49+coverage+.46*exposure-.41*dirt+.17*grain)

    # Granular, silt-filled rim and a crushed bevel. Distances in metres.
    hue,tone,age = rng.random((3,size),dtype='f')[:,tile]
    damage = _smooth(-.34+grain*.43+grit*.32+age*.59)
    width = (.006 if dressed else .003)+(.008 if dressed else .005)*age
    edge += .0017*grit - damage*(.014 if dressed else .005)
    face = _smooth(.5+(edge-.5*width)/.008)*cover
    high = _smooth((edge+.002)/(width+.009))*cover
    chips *= 1.-.79*high
    # Isolated fissures in a few stones and the driest fine earth.
    stress = np.where(tone>.53,3.*u+2.*v,2.*u-3.*v)
    stress += .41*hue+.029*noise(8)+.011*noise(24)+.005*grit
    seam = abs((stress+.5)%1.-.5)
    split = _smooth(1.-seam/.013)*_smooth(.77*cloud+4.*age-2.37)*face
    if bond == 'loess':
        split += _smooth(.75-edge/.005)*_smooth(.68*cloud+.79*grain-.04)*(1.-face)
    if bond == 'slips':
        hue = np.clip(.31*hue+.63*((tile%5)==1)+.29*age,0.,1.)
    if bond == 'elbow':
        hue = _smooth(.42*hue+.32*tone+.15)
    # Fine dust mutes the colour differences between individual stones.
    hue = .5+(hue-.5)*(.83-.32*wear)
    paving = _mix(*np.asarray(spec.stones,dtype='f'),hue)
    paving += (15.*(tone-.5)+2.5*grain)[...,None]
    colour = _mix(np.asarray(spec.bed,dtype='f'),paving,face)
    moss = wet*_smooth(.91*dirt-.37*grain+.23*grit-.19)*(1.-.91*high)
    colour += moss[...,None]*np.array([-14.,-3.,-16.],'f')
    # Worn mineral striations and scattered pale inclusions at walking scale.
    veins = noise(14,4)+.22*grain+.09*grit
    if bond in ('flags','riven','spolia'):
        # Riven bedding, different on each reused slab.
        veins = np.where(tone>.53,noise(4,19)+.11*grain,veins)
        veins += hue*.81
        colour += ((np.sin(5.*veins)*2.7+3.*veins)*high)[...,None]
    vein = _smooth(1.-abs(veins)/.17)*high
    speck = _smooth(1.74*(sand+.68*grit-1.28))
    # Earth and narrow joints retain a deposit. The worn faces polish flat.
    depth = 1.-(.71 if dressed else .46)*high
    dull = _smooth(-.35*wear+.51*dirt+.22*grain+.14)
    colour = _mix(colour,np.asarray(spec.bed,dtype='f'),.46*dull*face)
    if bond in ('loess','sunk','grit','sherds'):
        # Fragments of fallen foliage and straw collect in hollows.
        debris = _scatter(rng,n,0,{'loess':152,'sunk':713,'grit':264,'sherds':214}[bond])
        debris *= (.44+.55*dull)*(1.-.67*high)
        colour += (-debris)[...,None]*np.array([59.,28.,-11.],'f')
        chips += debris*.48
    value = (4.8*cloud + 3.2*grain + depth*(4.1*grit+6.8*sand)
             + 9.*vein+12.*speck+41.*chips-13.*pores-33.*split
             - 9.*wet-6.*damage+4.*wear)
    colour = np.clip(colour+value[...,None],32.,228.).astype('u1')

    # Millimetres to tangent slopes. Same finite differences as finishes.norm.
    height = ((high*(.76+.26*tone-.15*wear-.26*dull)+.17*crown*face)*spec.height
              + .92*grain+1.66*cloud + depth*(.71*grit+.52*sand)
              + 2.74*abs(chips)+.64*speck-(1.+depth*.74)*pores-2.84*split-.74*damage)
    dx = np.roll(height,1,1)-np.roll(height,-1,1)
    dy = np.roll(height,1,0)-np.roll(height,-1,0)
    normal = np.stack((dx,dy,np.full_like(height,2.*METRES*1000./n)),axis=2)
    normal *= (127.5/np.sqrt((normal*normal).sum(axis=2)))[...,None]
    normal = np.clip(normal+127.5,0.,255.).astype('u1')
    cavity = sum(np.roll(height,i,j)-height for i in (-1,1) for j in (0,1))
    ao = 246.-np.clip(cavity*3.6,0.,49.)-16.*pores-14.*split-13.*(1.-high)
    rough = 222.+(spec.rough-222.)*high+7.*sand+8.*grain+12.*damage-19.*wear-55.*wet
    arm = np.stack((ao,np.clip(rough,102.,248.),np.zeros_like(x)),axis=2).astype('u1')
    return colour,normal,arm,(METRES,METRES)

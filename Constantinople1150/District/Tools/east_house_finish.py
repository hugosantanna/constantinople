"""Three original First Hill finishes for the workers' lanes of the East gardens.

The fruit border, plaster colours, masonry course and paint loss are art
direction. Only the conventional material families have documentary support.
Use one repeating set per substrate, with local pigment on the mesh corners.
"""
from math import pi

import numpy as np

import house_craft as common
from house_craft import finish, fract, line, rgb, shade
from regional_plaster import _field, _fade as fade, _mix as mix
from stonework import seedfor


# Keep the combined recipe catalogue available to house_check and house_proof.
WASH = dict(common.WASH, Gardens=('east', (225,215,192), (191,156,131),
                                 (49,105,101), (168,70,53)))
EXTRA = {'Gardens':1024, 'GardenBase':1024, 'GardenTimber':512}
BASE = (3.84,3.08)
WALL = (4.5,3.30)
BEAM = (.48,1.81)
# Pigment batches for rubbed pine, faded olive, smoked brown and blue ash.
PAINT = ((.93,.98,1.),(1.,.85,.61),(1.,.65,.52),(.79,.84,.97))


def field(key, n):
    rng=np.random.default_rng(seedfor('First Hill household '+key))
    return rng, *_field(rng,n)


def border(x,y,g):
    """A snapped line with shallow arches and a crowned red fruit."""
    t=fract(9.*(x+.0013*g(25,4)+.00039*g(154)))-.5
    v=(y-.097)*WALL[1]+.0043*g(10,3)+.0029*g(43,9)+.0013*g(237)
    # One arch spans fifty centimetres. Leave enough negative space for the
    # curves and little crown to read separately in a shaded street.
    a=t*.50
    stem=line(v+.064*np.cos(2*pi*t),.009)
    shoulder=line(abs(a)-.205,.005)*line(v-.077,.024)
    dot=line(np.hypot(abs(a)-.204,v-.092),.014)
    border=line(abs(v)-.121,.009)
    paint=np.maximum.reduce((border,stem,shoulder,dot))
    fruit=line(np.hypot(a*.944,v-.036),.051)
    crown=line(v+.018+abs(a)*.7,.008)*line(a,.027)
    crown=np.maximum(crown,line(a,.007)*line(v+.029,.02))
    glint=line(np.hypot(a+.019,v-.022),.009)
    red=np.maximum.reduce((line(abs(v)-.147,.0045),fruit*(1.-glint),crown))
    return paint,red


def wash(n):
    """Warm shell lime applied across an older pink mineral coat."""
    _,coat,under,teal,red=WASH['Gardens']
    _,x,y,g=field('wash',n)
    cloud=.53*g(4)+.36*g(9)+.27*g(23)+.19*g(53)
    # Broken overlapping sweeps of the float. Both coordinates wrap.
    sweep=g(5,21)+.34*g(12,58)+.15*g(34,118)
    rake=.67*np.sin(2*pi*(8*x-23*y+.089*sweep))+.36*g(9,80)
    grain=.59*g(210)+.62*g(511)+.35*g(817)
    drag=.45*g(111,10)+.27*g(35,4)
    air=fade((-grain+.36*g(191)-1.61)*1.04)
    heel=fade((y-.746+.036*cloud)*6.7)*fade((1.-y)*39.)
    scuff=.69*g(7)+.39*g(18)+.31*g(60)+.21*g(141)+.15*grain+.52*heel
    old=fade((scuff-1.04)*1.87)
    chip=fade((scuff-1.72)*2.05)
    split=line(g(6)+.21*g(21)+.047*grain,.022,.036)*fade(scuff-.52)
    chalk=fade(g(26)+.53*g(89)+.65*drag-.86)*heel
    wet=fade(heel*.68+drag*.27+cloud*.16-.16)
    a,b=border(x,y,g)
    skin=(1.-old)*np.clip(.91+.105*rake+.081*grain,.12,1.)*(1.-.25*air)
    c=mix(rgb(coat),rgb(teal),a*skin)
    c=mix(c,rgb(red),b*skin)
    c=mix(c,rgb(under),old*.87)
    c=mix(c,rgb((140,131,112)),chip)
    c=mix(c,rgb((114,119,95)),wet*.47)
    c=mix(c,rgb((229,224,203)),chalk*.48)
    c=shade(c,6.9*cloud+5.1*rake+4.8*grain+2.8*drag-20.*air-39.*split-
            17.*old*(1.-old)+2.3*sweep)
    h=(.0011*cloud+.00083*rake+.00038*grain+.00055*sweep-.0012*air-
       .0038*old-.0034*chip-.0023*split+.00033*skin*(a+b)+.00065*chalk)
    rough=.821+.043*grain+.031*sweep+.059*old-.061*skin*(a+b)
    return finish(c,h,rough,10.*air+18.*split+14.*chip,WALL)


def base(n):
    """Uneven lengths of local stone, two rows of broken brick, old lime slips."""
    rng,x,y,g=field('base',n)
    cloud=.51*g(4)+.43*g(8)+.34*g(20)
    grit=.57*g(166)+.51*g(371)+.49*g(823)
    chip=.62*g(57)+.54*g(99)+.39*grit
    # All joints, including the two outside the repeat, use one distance
    # field. Bed height and end lengths vary independently in every course.
    u=x*BASE[0]+.008*g(13,7)+.0037*g(58)+.0023*grit
    v=(y*BASE[1]+.009*g(8,6)+.0038*g(28)+.0018*chip)%BASE[1]
    beds=np.array([0.,.25,.53,.72,.99,1.10,1.20,1.47,1.69,1.98,
                   2.19,2.39,2.66,2.91,3.08],dtype='f')
    row=np.searchsorted(beds[1:-1],v)
    seam=np.minimum(v-beds[row],beds[row+1]-v)
    brick=(row==4)|(row==5)
    tone=np.empty((*x.shape,3),dtype='f')
    grain=np.empty_like(x)
    stone=rgb(((185,177,152),(167,167,151),(158,159,147),(179,166,149),
               (157,146,130),(182,173,158),(153,151,128),(195,186,162)))
    tile=rgb(((169,112,89),(177,124,98),(160,107,86),(180,134,107)))
    for j in range(len(beds)-1):
        mask=row==j
        fired=j in (4,5)
        count=11 if fired else int(rng.integers(7,10))
        lengths=rng.uniform(.85 if fired else .50,1.27 if fired else 1.48,count)
        edges=np.r_[0.,lengths.cumsum()]*BASE[0]/sum(lengths)
        edges=edges.astype('f')
        tx=(u[mask]+rng.uniform(.01,2.93))%BASE[0]
        unit=np.searchsorted(edges[1:-1],tx)
        end=np.minimum(tx-edges[unit],edges[unit+1]-tx)
        # Round small spalls off the corners instead of square intersections.
        inset=.016 if fired else .031
        seam[mask]=inset-np.hypot(np.maximum(0.,inset-end),
                                  np.maximum(0.,inset-seam[mask]))+np.maximum(
                                      0.,np.minimum(end,seam[mask])-inset)
        batch=tile if fired else stone
        piece=batch[rng.integers(len(batch),size=count)]
        tone[mask]=piece[unit]
        grain[mask]=rng.uniform(-1.,1.,count).astype('f')[unit]
    scar=fade(chip-1.)*fade((.086-seam)*17.)
    d=seam-np.where(brick,.009,.013).astype('f')-.006*scar-.0032*chip
    block=fade(.58+79.*d)
    proud=fade(.23+33.*d)
    pock=fade(.74*chip+.66*grit-1.23)
    tool=np.sin(2*pi*(94.*x+45.*y+.11*g(37)+grain))*fade(cloud-.03)*block
    # A few submerged joints show through an interrupted re-paint.
    veil=fade((.52*g(4)+.58*g(6)+.59*g(14)+.37*g(43)+.21*chip-.82)*1.72)
    lime=mix(rgb((166,155,136)),rgb((210,204,181)),veil)
    colour=mix(rgb((188,181,161)),tone,block)
    colour=mix(colour,lime,veil*.87)
    colour=shade(colour,8.6*cloud+7.4*grit+5.*chip+6.8*grain*block+6.*tool-
                 25.*scar-29.*pock-17.*block*(1.-proud))
    h=((.0095*proud+.0038*grain*block-.0034*scar)*(1.-.73*veil)+
       .0019*cloud+.0011*chip+.00057*grit+.00066*tool-.0024*pock+.0071*veil)
    rough=.832+.043*chip-.066*block-.041*brick+.054*veil+.024*grit
    return finish(colour,h,rough,22.*(1.-proud)*(1.-veil)+21.*pock,BASE)


def timber(n):
    """A thin blue-green scrub on straight grain with abraded knots."""
    _,x,y,g=field('painted wood',n)
    warp=.48*g(4,2)+.36*g(8,3)+.21*g(19,4)
    streak=g(52,6)
    fine=.70*g(128,8)+.45*g(211,22)+.31*g(411,76)
    swell=np.zeros_like(x)
    knots=np.zeros_like(x)
    for u,v in ((.19,.341),(.705,.132),(.582,.817)):
        a=fract(x-u+.5)-.5
        b=fract(y-v+.5)-.5
        r=np.hypot(a*1.22,b*2.63)
        swell+=a*np.exp(-129.*r*r)
        knots=np.maximum(knots,fade((.051-r)*42.))
    rings=np.sin(2*pi*(38.*(x-.8*swell)+.32*warp+.076*streak))
    cut=fade(.94*fine+.66*streak-1.44)
    loss=fade(.63*g(7,2)+.49*g(18,5)+.51*streak+.34*fine+1.28*knots-.33)
    colour=mix(rgb((110,140,128)),rgb((153,112,77)),loss)
    colour=mix(colour,rgb((80,56,43)),knots)
    colour=shade(colour,9.*warp+7.1*fine+6.6*rings+7.4*streak-19.*cut)
    h=.00026*rings+.00029*fine+.00021*streak-.00052*loss-.0012*knots-.00068*cut
    return finish(colour,h,.656+.047*fine+.094*loss+.052*cut,19.*cut+17.*knots,BEAM)


def make(key,n):
    if key=='Gardens':
        return wash(n)
    if key=='GardenBase':
        return base(n)
    if key=='GardenTimber':
        return timber(n)
    return common.make(key,n)

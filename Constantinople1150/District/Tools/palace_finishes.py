"""Four original finishes for First Hill's upper palace in district metres.

The colours, ornament, layout and localised damage are project choices, grade D.
The red thread is a fictional navigation cue. Nothing is sampled from a church,
a scanned surface or an existing game. U points right, V down. Place the square
medallion once, centred at UV (.5,.5), with its own enclosing stone frame.
"""
from math import pi
import sys

import cv2
import numpy as np

from house_craft import fade, finish, fract, mix, rgb, shade
import stonework as sw


REPEAT = {
    'DaphnePlaster': (4.,3.),
    'DaphnePaving':  (4.,4.),
    'DaphneLaurel':  (1.6,.4),
    'DaphneRosette': (4.,4.),
}
PIXELS = {k:1024 if k=='DaphneLaurel' else 2048 for k in REPEAT}


def register(world):
    """Add only these four materials to the campaign before mapping meshes."""
    from district_surfaces import material
    for key,metres in REPEAT.items():
        material(sys.modules[__name__],key,key,PIXELS[key])
        if sw.matfactors(key)!=metres:
            raise ValueError(f'Incompatible repeat for {key}')
    world['materials'].update({k:sw.surfaces[k] for k in REPEAT})
    return dict(textures=3*len(REPEAT),materials=list(REPEAT))


class _Field:
    """Repeated knot grids. The extra sample at either end supplies the normal."""
    def __init__(self,key,n):
        self.n=n
        self.width,self.height=REPEAT[key]
        self.rng=np.random.default_rng(sw.seedfor('Daphne / '+key))
        self.book=self.rng.standard_normal(16381,dtype='f')
        self.knots={}

    def strip(self,i,j):
        self.u,self.v=np.meshgrid((np.arange(self.n,dtype='f')+.5)/self.n,
                                  ((np.arange(i-1,j+1)%self.n).astype('f')+.5)/self.n)
        self.span=self.width,self.height*(j-i+2)/self.n
        self.number=0

    def noise(self,nu,nv=None):
        nv=nv or nu
        self.number+=1
        if self.number not in self.knots:
            self.knots[self.number]=(self.rng.standard_normal((nv,nu),dtype='f'),
                                     *self.rng.random(2,dtype='f'))
        grid,x,y=self.knots[self.number]
        return 1.15*cv2.remap(grid,self.u*nu+x,self.v*nv+y,cv2.INTER_CUBIC,
                              borderMode=cv2.BORDER_WRAP)

    def tint(self,index):
        return self.book[np.asarray(index,dtype='i')%len(self.book)]


def make(key,n=None,strip=64):
    """Return sRGB colour, DirectX normal, linear AO/roughness/metal and repeat."""
    n=PIXELS[key] if n is None else n
    field=_Field(key,n)
    channels=[np.empty((n,n,3),dtype='u1') for _ in 'CNM']
    threads=cv2.getNumThreads()
    try:
        cv2.setNumThreads(1)
        for i in range(0,n,strip):
            j=min(n,i+strip)
            field.strip(i,j)
            maps=PAINTERS[key](field)
            for output,data in zip(channels,maps[:3]):
                output[i:j]=data[1:-1]
    finally:
        cv2.setNumThreads(threads)
    return *channels,REPEAT[key]


def _line(delta,width,aa=.002):
    return fade(.5+(width-abs(delta))/aa)


def _stroke(col,delta,width,hue,aa=.002):
    return mix(col,rgb(hue),_line(delta,width,aa))


def _scar(u,v,x,y,a,b):
    """Distance to a spot on a wall or slab, wrapping across the plate edge."""
    return np.hypot((fract(u-x+.5)-.5)/a,(fract(v-y+.5)-.5)/b)


def _plaster(f):
    # Thin brick, large beds of lime mortar, buff undercoat, painted surface.
    g=f.noise
    cloud=.68*g(5,4)+.53*g(11,9)+.35*g(23,19)+.17*g(58,41)
    drip=.49*g(35,4)+.38*g(97,10)+.24*g(211,17)
    grit=.53*g(189,144)+.52*g(403,350)+.34*g(701,576)
    dust=g(1198,989)
    pits=fade(.64*grit+.39*dust-.68)
    u=f.u+.0016*g(10,8)+.0007*g(40,33)+.0003*grit
    v=f.v+.0023*g(7,8)+.0009*g(35,31)+.0004*dust
    row=np.floor(v*36)
    course=row%36
    shift=.49*(course%2)+.077*f.tint(course+63)
    tx=u*11.+shift
    key=course*11+np.floor(tx)%11
    gap=np.minimum(.36364*np.minimum(fract(tx),1.-fract(tx))-.011,
                   .020-.08333*abs(fract(v*36)-.5))
    chink=fade(.5*grit+.17*cloud+.49*g(48,56)-.13)
    stone=fade(.5+(gap+.0029*grit+.00109*dust-.006*chink)/.006)
    clay=shade(rgb((157,83,58)),11.*f.tint(key+447)+6.*drip+5.4*dust-20.*chink+8.*grit)
    lime=shade(rgb((177,155,128)),8.*grit+6.*dust-7.*chink)
    wall=mix(lime,clay,stone)
    depth=.0068*stone+.0015*f.tint(key+9)*stone+.00102*grit+.0005*dust-.00091*chink

    # The iron-red field has a worn two-colour cable and painted pearl fillets.
    # Leave the large quiet centre available above the revetment.
    edge=3.*abs(v-.5)
    t=2.*pi*8*u
    field=shade(rgb((141,68,48)),9.*cloud+3.6*drip)
    blue=(49,90,89)
    straw=(200,159,96)
    linen=(223,202,159)
    ash=(101,58,44)
    band=edge-1.12
    field=_stroke(field,band,.195,ash)
    field=_stroke(field,band,.175,blue)
    field=_stroke(field,band,.135,ash)
    field=_stroke(field,band,.128,(93,55,37))
    for dist,thick,tone in [(.108,.006,straw),(.151,.012,linen),
                            (.187,.007,straw),(.217,.0065,straw)]:
        field=_stroke(field,abs(band)-dist,thick,tone)
    # Alternating over and under crossings on the cable.
    wave=.074*np.sin(t)
    over=np.cos(t)>0
    for level in (-1.,1.):
        d=band+np.where(over,level*wave,-level*wave)
        field=_stroke(field,d,.037,(79,48,34))
        field=_stroke(field,d,.031,straw)
        field=_stroke(field,d,.019,blue)
        field=_stroke(field,d,.004,linen)
    p=np.hypot((fract(16.*u)-.5)*.25,band)
    field=_stroke(field,p,.025,linen)
    field=_stroke(field,p,.013,ash)
    field=_stroke(field,np.hypot((fract(48*u)-.5)/12,
                                 abs(band)-.217),.011,linen)
    # Faint transfer marks left where a trellis of lozenges was rubbed away.
    x=fract(4*u)-.5
    y=fract(3*v)-.5
    marked=_line(abs(x)+abs(y)-.5,.009,.006)+_line(np.hypot(x,y)-.089,.008)
    marked*=fade((.87-edge)*48)*fade(.53+.17*drip+.34*grit)
    field=mix(field,rgb(straw),.49*marked)

    # Water and impact have detached the finish in distinct depth layers.
    shape=np.minimum.reduce([_scar(u,v,.838,.705,.116,.191),
                             _scar(u,v,.72,.848,.17,.093),
                             _scar(u,v,.157,.313,.123,.117),
                             _scar(u,v,.438,.129,.053,.081)])
    fracture=.125*g(18,14)+.081*g(48,32)+.05*g(94,77)+.035*grit+.014*dust
    wear=np.minimum(shape-1.,1.37-.67*cloud-.41*drip)+fracture
    decor=fade((wear+.012)/.032)
    coat=fade((wear+.26)/.06)
    stain=fade(.17-.21*drip-.21*cloud+.11*grit)
    pale=fade(.31-.23*cloud-.16*drip+.145*grit+.055*dust)
    worn=mix(field,shade(lime,19.*cloud),.52*pale)
    worn=shade(worn,-29.*stain-17.*pits+4.8*grit+2.4*dust)
    roughcast=shade(lime,-8.+7.*cloud-26.*pits-9.*stain)
    colour=mix(wall,mix(roughcast,worn,decor),coat)
    # The weakest lime has narrow cracks extending out from areas of loss.
    fault=g(8,6)+.14*g(28,19)+.032*g(84,71)+.013*g(219,119)+.006*grit
    split=_line(fault,.021,.028)*fade(.76+.46*drip-.72*wear)*coat
    colour=shade(colour,6.*cloud-17.*_line(wear+.25,.019,.008)-44.*split)
    h=mix_scalar(depth,.018+.00074*cloud+.00049*grit+.00025*dust,coat)
    h+=.0021*decor-.00088*pits+.00021*drip-.00143*split
    rough=.88-.09*decor+.034*grit+.021*drip+.04*pits
    cavity=19.*split+(1.-coat)*(13.+20.*(1.-stone))+9.*pits+18.*_line(wear+.21,.043)
    return finish(colour,h,rough,cavity,f.span)


def mix_scalar(a,b,t):
    return a+(b-a)*t


def _shards(f,x,y,n):
    """Split the bedding into angular pieces with a joint at each bisector."""
    x,y=n*x,n*y
    col,row=np.floor(x),np.floor(y)
    first,last,index=8.,8.,0.
    for i in (-1,0,1):
        for j in (-1,0,1):
            address=(row+j)%n*n+(col+i)%n
            dx=x-col-i-.5-.31*np.tanh(f.tint(address))
            dy=y-row-j-.5-.31*np.tanh(f.tint(address+3019))
            d=dx*dx+dy*dy
            index=np.where(d<first,address,index)
            last=np.minimum(last,np.maximum(first,d))
            first=np.minimum(first,d)
    return f.tint(index+2171),last-first


def _paving(f):
    """Four porphyry diamonds in pale roundels with rotated marble veining."""
    g=f.noise
    cloud=.74*g(6,5)+.45*g(11)+.31*g(23)+.18*g(53)
    powder=.62*g(188)+.48*g(413)+.32*g(734)
    grain=g(1157)
    u=f.u+.00034*g(24)+.00018*powder
    v=f.v+.00035*g(21)+.00016*grain
    x,y=(fract(2.*u)-.5)*2.,(fract(2.*v)-.5)*2.
    ax,ay=abs(x),abs(y)
    edge=np.maximum(ax,ay)
    radius=np.hypot(x,y)
    diamond=(ax+ay)*.707107
    square=np.minimum(1.-ax,1.-ay)
    corner=(2.-ax-ay)*.707107
    # Dark spandrels between light bands. An ochre ear around the disc.
    inner=radius<.703
    green=(radius<.759)&(radius>=.703)
    ochre=(radius<.78)&(radius>=.759)
    tone=np.where(inner,0,1)
    tone=np.where(green,2,tone)
    tone=np.where(ochre,3,tone)
    tone=np.where((square<.147)&(square>=.104),3,tone)
    tone=np.where(square<.104,0,tone)
    tone=np.where(corner<.177,2,tone)
    tone=np.where(corner<.136,4,tone)
    tone=np.where(diamond<.335,1,tone)
    tone=np.where(diamond<.306,4,tone)
    pigment=rgb(((211,192,160),(78,76,72),(46,80,69),(171,132,80),(120,59,54)))
    base=pigment[tone]

    # The calcite seam is narrow and veiled in softer bands on either side.
    cell=np.where((ax>ay)==(x*y>0),1,0)
    edgejoin=(1.-edge)
    outercross=(edge>=.853)&(corner>=.177)
    light=(tone==0)
    red=(tone==4)
    grain_a=2.*pi*(5.*f.u+3.*f.v+.36*g(5)+.19*g(11)+.057*g(28)+.016*g(87))
    grain_b=2.*pi*(3.*f.u-4.*f.v+.17*g(6)+.13*g(17)+.035*g(39)+.006*g(178))
    veins=np.where(cell!=0,grain_a,grain_b)
    veins=np.where(red,grain_b-.51*powder,veins)
    thread=abs(np.sin(veins+.31*g(58)+.099*g(246)))
    ripple=fade(1.-thread*10.)
    calcite=fade(1.-thread*2.8)
    body=shade(base,7.*cloud+4.*powder+3.*grain+5.*np.sin(veins))
    body=shade(body,np.where(light,-1.,1.)*(7.*calcite+25.*ripple))
    speckle=fade(.47*powder+.28*grain-.16)
    body=mix(body,rgb((197,162,132)),red*speckle*.66)

    # Scored joints at changes in stone and between flags. The diamond is
    # one continuous cut piece, and a roundel has four wedge-shaped sides.
    joint=np.minimum.reduce([abs(diamond-.306),abs(diamond-.335),abs(radius-.703),
                             abs(radius-.759),abs(radius-.78),abs(square-.147),
                             abs(square-.104)])
    joint=np.where(corner<.177,abs(corner-.136),joint)
    joint=np.minimum(joint,abs(corner-.177))
    joint=np.minimum(joint,np.where((edge<.853)&(diamond>.335),
                                    np.minimum(ax,ay),1.))
    joint=np.minimum(joint,np.where(outercross,edgejoin,1.))
    breakup=.72*g(8)+.22*g(22)+.09*g(63)+.04*g(191)+.013*powder
    fault=abs(breakup+.12*np.sin(8*pi*(f.u+f.v)))
    cracks=_line(fault,.019,.029)*fade(.6-.52*cloud+.26*powder)
    damage=fade(.38+.51*g(17)+.38*g(38)+.31*powder)
    width=.0014+.0037*damage+.0009*grain
    cut=fade(.48+(width-joint)/.0033)
    bevel=fade(.91+(width-joint)/.010)
    worn=fade(.31+.16*cloud-.16*powder+.33*g(36))
    body=shade(body,-22.*cracks-9.*bevel+4.*worn)
    body=mix(body,shade(rgb((103,87,70)),7.*powder-17.*damage),cut)
    height=.00043*cloud+.00013*powder+.000055*grain+.00013*ripple
    height+=.00025*light-.00175*cracks-.0016*bevel-.0025*cut
    rough=.416+.048*cloud+.043*powder+.176*worn+.235*cut
    cavity=42.*bevel+27.*cut+37.*cracks

    # A group of angular losses exposes rough bedding and aggregate, mostly
    # on the outside of one roundel, retaining its central red lozenge.
    hollow=np.minimum(_scar(u,v,.907,.794,.058,.088),
                      _scar(u,v,.931,.697,.035,.053))
    piece,line=_shards(f,u,v,37)
    scar=hollow+.08*g(34)+.15*piece+.019*powder
    broken=fade(.5+(1.-scar)*24.)
    joint=_line(line,.022,.045)*fade(3.65-2.6*hollow)
    split=fade((1.25-scar)*4.)
    ash=fade(.35*powder+.46*g(142)+.24*grain+.08)
    mineral=fade((.8-scar)*2.+.6*piece-.48)
    bed=shade(rgb((111,93,73)),18.*ash+11.*cloud+9.*powder+5.*grain+10.*piece)
    bed=mix(bed,shade(rgb((153,78,57)),14.*powder+15.*piece),mineral)
    body=mix(body,bed,broken)
    spall=fade(9.-8.*hollow)*fade(1.-line*5.)
    body=shade(body,-39.*joint+12.*spall*(1.-broken))
    cavity+=broken*(23.+26.*(1.-ash))+32.*joint+13.*_line(scar-.949,.044,.042)
    height+=broken*(-.009+.0011*ash+.0012*piece+.00075*powder+.00049*grain)
    height-=.0025*joint+.0017*spall
    rough=mix_scalar(rough,.84+.055*powder,broken)+.058*split
    return finish(body,height,rough,cavity,f.span)


def _laurel(f):
    # Two opposed rows of leaves chase a red cord. Keep the cord legible
    # from an angle by spending a full 27 mm of the repeat on its width.
    g=f.noise
    grit=.48*g(491,132)+.41*g(659,187)
    cloud=.62*g(8,3)+.41*g(28,7)+.27*g(49,12)
    u=f.u+.00064*g(22,5)+.00018*grit
    v=f.v+.00126*g(21,6)+.00049*g(81,22)
    y=.4*(fract(v)-.5)
    d=abs(y)
    # Cool glass, slightly pitched individual pieces and recessed joints.
    rows=np.floor(v*40.)
    px=u*160.+.13*f.tint(rows%40+17)
    id0=(rows%40)*160+np.floor(px)%160
    value=f.tint(id0)
    tx,ty=fract(px)-.5,fract(v*40.)-.5
    joint=fade((np.maximum(abs(tx),abs(ty))-.397)*11.)
    glass=shade(rgb((29,70,76)),8.*value+7.*cloud-12.*joint)
    glass=mix(glass,rgb((51,91,110)),.52*fade(.57*f.tint(id0+935)))
    depth=.00049*value-.0011*joint+.00061*(tx*f.tint(id0+995)+ty*f.tint(id0+125))
    # Curve from a pair of stems. Incise each rib and preserve a finer edge.
    stem=u*8.+.084*(y>0.)+.025*cloud
    t=fract(stem)
    serial=np.floor(stem)%8+67*(y>0.)
    s=np.clip((t-.047)/.89,0.,1.)
    rib=d-(.012+(.102+.005*f.tint(serial))*s+
           (.022+.004*f.tint(serial+93))*np.sin(pi*s))
    w=.029*np.maximum(np.sin(pi*s),0.)**.81*(1.16-.27*s)
    inner=w-abs(rib)
    leaf=fade(.5+inner/.0019)*fade(np.minimum(t-.047,.937-t)*99.)
    veins=(fract(6.*s-abs(rib)*32.)-.5)
    cut=_line(veins,.025,.073)*leaf
    ridge=_line(rib,.00132,.0011)*leaf
    rim=_line(inner-.003,.00107,.0012)*leaf
    dome=fade(inner/.024)
    vein=fade((rib+.001)/.002)*leaf
    stalk=_line(rib,.00175,.0019)*fade((.12-t)*75.)
    wax=leaf+stalk*(1.-leaf)
    # A single berry, suspension stalk and pale pin at the tip of each curl.
    fruit=np.hypot((t-.203)*.20,d-.107)
    bezel=_line(fruit,.0165,.0017)
    garnet=_line(fruit,.0109,.0016)
    pin=_line(fruit,.0032,.0015)
    stalk2=_line(d-.080-(.203-t)*.184,.00164,.0017)*_line(t-.193,.056)
    # Brass rails, tiny star-shaped insets and pearl border.
    outer=abs(d-.164)
    rails=np.maximum.reduce((_line(outer-.027,.004),_line(outer-.034,.0019),
                             _line(outer-.021,.0018),_line(d-.017,.002)))
    bead=np.hypot((fract(32.*u)-.5)*.05,outer)
    chain=_line(bead,.012,.0016)
    pearl=_line(bead,.0083,.0015)
    lozenge=_line(abs(fract(32.*u+.5)-.5)*.05+outer,.0082,.0018)
    moulding=np.maximum.reduce((rails,chain,bezel,lozenge,stalk2))
    red=_line(d,.0135,.0015)
    cord=.5+.5*np.cos(2*pi*(98.*u-y*42.))
    thread=_line(d-.0097,.001,.0008)
    gold=np.maximum(wax,moulding)
    trace=.55*g(30,9)+.48*g(88,26)+.34*g(229,51)
    fleck=fade(.49*trace+.26*cloud+.24*grit-.42)
    bright=shade(rgb((215,164,73)),8.*trace+5.*cloud+9.*grit+6.*value)
    bright=shade(bright,17.*vein+35.*ridge+25.*rim-54.*cut)
    bright=mix(bright,rgb((68,85,68)),fleck*.69)
    redglass=shade(rgb((161,43,36)),8.*cloud+6.*grit+5.*value)
    colour=mix(glass,bright,gold)
    colour=mix(colour,shade(redglass,25.*cord+43.*thread),red)
    colour=mix(colour,redglass,garnet)
    colour=mix(colour,shade(rgb((217,201,161)),8.*trace+9.*value+4.*grit),pearl+pin)
    # A wide polished convexity survives along the leaf, with cut lines on
    # the rougher finish. Only the raised metalwork receives a metal mask.
    h=depth*(1.-.94*gold)*(1.-red)+.000037*grit
    h+=.0025*wax+.0029*dome+.00066*ridge+.00059*rim-.00070*cut
    h+=.0025*moulding+.00085*rails+.0028*fade(1.-bead/.012)
    h+=.0026*fade(1.-fruit/.015)+red*(.0017+.0015*fade(1.-d/.016)+.00023*cord)
    metal=gold*(1.-.98*pearl)*(1.-.98*garnet+.84*pin)*(1.-.68*fleck)*(1.-red)
    rough=.433+.044*cloud+.036*grit+.025*value-.084*metal+.129*fleck
    rough+=.236*joint*(1.-gold)*(1.-red)
    cavity=24.*joint*(1.-gold)*(1.-red)+8.*cut+13.*fleck
    return finish(colour,h,rough,cavity,f.span,np.clip(metal*.92,0.,1.))


def _rosette_pattern(x,y,r,a):
    """A cut stone in each colour. Follow the ring, including the interlace."""
    ink,teal,leaf,sage,cream,straw,ochre,red,wine=range(9)
    def iris(x,y):
        # Alternate leaves and points of red glass inside a circular band.
        phi=np.arctan2(y,x)
        R=np.hypot(x,y)
        wave=.60+.21*np.cos(8.*phi)
        petals=np.where(R<wave,cream,teal)
        petals=np.where(R<wave-.115,ochre,petals)
        petals=np.where(R<wave-.25,straw,petals)
        petals=np.where((R>wave+.037)&(R<.72),red,petals)
        petals=np.where(R<.287,ink,petals)
        petals=np.where(R<.204,red,petals)
        petals=np.where(R<.108,straw,petals)
        petals=np.where((R>.852)&(R<.946),straw,petals)
        return np.where(R>.946,ink,petals)

    # A square containing the wheel and four small corner flowers.
    near,far=np.minimum(abs(x),abs(y)),np.maximum(abs(x),abs(y))
    cx,cy=(abs(x)-1.401)/.264,(abs(y)-1.401)/.264
    col=np.where(np.hypot(cx,cy)<1.,iris(cx,cy),cream)
    edge=2.-far
    border=np.where(edge<.058,ink,straw)
    # Bicolour chain of lozenges with one pale central tessera.
    knot=abs(fract((near+.1075)/.215)-.5)*.215+abs(edge-.141)
    chain=np.where(knot<.073,red,teal)
    chain=np.where(knot<.049,straw,chain)
    chain=np.where(knot<.021,cream,chain)
    border=np.where(abs(edge-.141)<.079,chain,border)
    border=np.where((edge>.248)&(edge<.284),wine,border)
    col=np.where(edge<.284,border,col)

    # The outer cable swaps foreground at each crossing.
    col=np.where(r<1.675,ink,col)
    col=np.where(abs(r-1.591)<.031,straw,col)
    col=np.where(abs(r-1.45)<.134,teal,col)
    wave=.073*np.sin(16.*a)
    for z in (-1.,1.):
        t=np.where(np.cos(16.*a)>0,z,-z)
        distance=abs(r-1.45+t*wave)
        col=np.where(distance<.063,ink,col)
        col=np.where(distance<.048,cream,col)
        col=np.where(distance<.027,np.where(t>0,red,ochre),col)
    col=np.where((abs(r-1.45)<.024)&(abs(wave)>.068),straw,col)
    col=np.where(abs(r-1.295)<.026,straw,col)
    col=np.where(r<1.244,ink,col)
    col=np.where(r<1.209,teal,col)
    # Eight crimson buds set between opposing sprays of acanthus.
    axis=(fract(4.*a/pi)-.5)*(pi/4.)
    u,v=r*np.cos(axis),r*np.sin(axis)
    t=np.clip((u-.431)/.695,0.,1.)
    tip=.113*np.maximum(0.,np.sin(pi*t))**.84
    dist=abs(v)-tip
    bud=(u<1.148)&(u>.41)
    col=np.where(bud&(dist<.031),ink,col)
    col=np.where(bud&(dist<.01),straw,col)
    col=np.where(bud&(dist<-.023),red,col)
    col=np.where(bud&(dist<-.068),wine,col)
    col=np.where(np.hypot(u-1.147,v)<.049,cream,col)

    axis=(fract(4.*a/pi+.5)-.5)*(pi/4.)
    u,v=r*np.cos(axis),r*np.sin(axis)
    t=np.clip((u-.245)/.925,0.,1.)
    width=.241*np.maximum(0.,np.sin(pi*t))**.85*(.56+.79*t)
    rim=abs(v)-width
    blade=(u>.236)&(u<1.198)
    col=np.where(blade&(rim<.05),ink,col)
    col=np.where(blade&(rim<.027),cream,col)
    col=np.where(blade&(rim<-.013),ochre,col)
    col=np.where(blade&(rim<-.046),np.where(v<0,leaf,sage),col)
    # Side veins bend away from a single pale rib.
    ribs=fract(5.*t-abs(v)*5.1)-.5
    col=np.where(blade&(rim<-.054)&(abs(ribs)<.072),straw,col)
    col=np.where(blade&(rim<-.02)&(abs(v)<.014),cream,col)
    col=np.where((abs(r-.332)<.041),ink,col)
    col=np.where((abs(r-.332)<.019),cream,col)
    col=np.where(r<.30,iris(x/.30,y/.30),col)
    palette=rgb(((49,46,45),(42,70,71),(55,90,75),(104,125,90),
                 (221,210,183),(215,177,107),(169,116,60),
                 (155,71,49),(104,52,51)))
    return palette[col]


def _rosette(f):
    # Square tesserae outside the wheel. Inside it each circular row has an
    # integer number of slightly tapered pieces and its own starting point.
    g=f.noise
    cloud=.63*g(6)+.45*g(14)+.29*g(41)
    powder=.6*g(217)+.43*g(426)+.27*g(741)
    grain=g(1194)
    x=4.*(fract(f.u+.00058*g(24)+.00019*g(89)+.00009*powder)-.5)
    y=4.*(fract(f.v+.00058*g(24)+.00019*g(89)+.00009*grain)-.5)
    radius=np.hypot(x,y)
    row=np.floor(radius*60.)
    radial=row<100
    count=np.round((row+.5)*(2.*pi))
    shift=f.tint(row+124)*.389
    rings=np.arctan2(y,x)*count/(2.*pi)+shift
    phi=(np.floor(rings)+.5-shift)*(2.*pi)/count
    cell=(row+.5)/60.
    col=(x+2.)*60.
    band=(y+2.)*60.
    x0=np.where(radial,cell*np.cos(phi),(np.floor(col)+.5)/60.-2.)
    y0=np.where(radial,cell*np.sin(phi),(np.floor(band)+.5)/60.-2.)
    pigment=_rosette_pattern(x0,y0,np.hypot(x0,y0),np.arctan2(y0,x0))
    number=np.where(radial,row*701+np.floor(rings)%count,
                    np.floor(col)+240*np.floor(band)+9162)
    tx=fract(np.where(radial,rings,col))-.5
    ty=fract(np.where(radial,radius*60.,band))-.5
    facet=f.tint(number+866)
    ash=f.tint(number+1267)
    nick=fade(.71*powder+.27*grain+.19*ash-.74)
    edge=np.maximum(abs(tx),abs(ty))
    raised=fade((.479-.065*nick-edge)/.121)
    joint=fade((edge+.045*nick-.396)/.104)
    grainy=shade(pigment,9.*facet+3.4*ash+6.5*cloud+6.*powder+3.5*grain)
    lime=shade(rgb((126,114,93)),8.*cloud+7.*powder+5.*grain)
    missing=fade((facet-2.4)*5.)*fade(.4-.49*cloud+.22*ash)
    colour=mix(grainy,lime,.78*joint)
    colour=mix(colour,shade(lime,-38.*missing),missing)
    height=.00074*cloud+.00012*powder+.000057*grain
    height+=.00044*facet+.00046*(tx*f.tint(number-91)+ty*f.tint(number-197))
    height-=.0016*(1.-raised)+.0026*missing+.00037*nick
    rough=.474+.052*ash+.021*grain+.036*cloud+.21*joint+.19*missing
    cavity=29.*joint+46.*missing+7.*nick
    return finish(colour,height,rough,cavity,f.span)


PAINTERS = {
    'DaphnePlaster': _plaster,
    'DaphnePaving': _paving,
    'DaphneLaurel': _laurel,
    'DaphneRosette': _rosette,
}

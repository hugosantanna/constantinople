"""Procedural floor and carved band for the underground palace entrance.

The layout, ceramic inlay, running wave and amount of wear are original
art direction for this passage (D), not evidence for an excavated finish.
U runs along the wall or across the floor. V runs down from the top rail.
"""
from math import pi, sqrt
from pathlib import Path
import sys

import cv2
import numpy as np

from house_craft import fade, finish, fract, mix, rgb, shade
import palace_finishes as palace
from palace_finishes import _line, _scar
import stonework as sw


# Twelve point-up hexagons across, twelve staggered courses along V.
SIDE=.2
FLATS=SIDE*sqrt(3.)
REPEAT={'DaphneHex': (12.*FLATS,3.6), 'DaphneSpiral': (1.6,.46)}
PIXELS={'DaphneHex':2048, 'DaphneSpiral':1024}


def register(world):
    """Bind through the native cache, including the shared noise recipe."""
    from district_surfaces import material
    source=sw.digest(Path(palace.__file__).read_bytes())
    for key,metres in REPEAT.items():
        material(sys.modules[__name__],(key,source),key,PIXELS[key])
        if sw.matfactors(key)!=metres:
            raise ValueError(f'Incompatible repeat for {key}')
    world['materials'].update({k:sw.surfaces[k] for k in REPEAT})
    return dict(textures=3*len(REPEAT),materials=list(REPEAT))


class _Plate(palace._Field):
    def __init__(self,key,n):
        self.n=n
        self.width,self.height=REPEAT[key]
        self.rng=np.random.default_rng(sw.seedfor('Daphne / '+key))
        self.book=self.rng.standard_normal(16381,dtype='f')
        self.knots={}


def make(key,n=None,strip=64):
    """sRGB colour, DirectX tangent normal, linear AO/roughness/metal, metres."""
    if isinstance(key,tuple):
        key=key[0]
    n=PIXELS[key] if n is None else n
    field=_Plate(key,n)
    channels=[np.empty((n,n,3),dtype='u1') for _ in 'CNM']
    threads=cv2.getNumThreads()
    try:
        cv2.setNumThreads(1)
        if key=='DaphneSpiral':
            field.relief=_scroll()
        for i in range(0,n,strip):
            j=min(n,i+strip)
            field.strip(i,j)
            maps=PAINTERS[key](field)
            for output,data in zip(channels,maps[:3]):
                output[i:j]=data[1:-1]
    finally:
        cv2.setNumThreads(threads)
    return *channels,REPEAT[key]


def _nearest(u,v):
    """Closest of the even and odd courses. Exact hexagon, no axis stretch."""
    x=u*12.
    y=v*6.
    x0=np.floor(x+.5)
    y0=np.floor(y+.5)
    x1=np.floor(x)+.5
    y1=np.floor(y)+.5
    a,b=(x-x0)*FLATS,(y-y0)*.6
    c,d=(x-x1)*FLATS,(y-y1)*.6
    even=a*a+b*b<=c*c+d*d
    col=np.where(even,x0,x1-.5)%12.
    row=np.where(even,2.*y0,2.*y1)%12.
    return np.where(even,a,c),np.where(even,b,d),col,row


def _apothem(x,y):
    return np.maximum(abs(x),.5*abs(x)+sqrt(.75)*abs(y))


def _inlay(x,y,col,row,kiln,replaced):
    # One six-leaf wheel per sixteen pavers. The adjoining six are russet.
    # Smaller leaves and olive pavers fill the gaps between those groups.
    a=(col-np.floor(row*.5))%4.
    b=row%4.
    wheel=(a==0)&(b==0)
    olive=(a%2==0)&(b%2==0)&~wheel
    ring=((a%2==1)&(b==0))|((a==0)&(b%2==1))|(((a+b)%4==0)&(a%2==1))
    cream=rgb((198,173,133))
    green=rgb((110,105,69))
    earth=rgb((155,78,51))
    black=rgb((50,43,37))
    buff=rgb((195,130,76))
    ink=np.where(olive[...,None],green,np.where(ring[...,None],earth,cream))
    ink=ink+kiln[...,None]*rgb((6.,-2.,-4.))
    r=np.hypot(x,y)
    edge=.5*FLATS-_apothem(x,y)
    theta=np.arctan2(y,x)
    # Fold the local drawing into six equal wedges with an almond in each.
    angle=theta%(pi/3.)-pi/6.
    s=r*np.cos(angle)
    t=r*abs(np.sin(angle))
    almond=.081-np.hypot(s-.080,t+.052)
    petal=fade(.5+almond/.003)
    vein=_line(t,.0019,.0028)*fade((.123-s)/.015)
    tooth=fade(.5+(.0155-abs(s-.162)-1.14*t)/.003)
    bead=_line(np.hypot(s-.163,t),.0055,.0027)
    # Slip lines are inlaid in the clay body, not raised metal filaments.
    dark=_line(edge-.019,.003)*(.84*wheel.astype('f')+.66*olive.astype('f'))
    dark=np.maximum(dark,wheel*np.maximum(_line(almond,.003),_line(r-.023,.003)))
    dark=np.maximum(dark,olive*np.maximum(tooth,_line(edge-.034,.003)))
    inter=~(wheel|olive|ring)
    tip=.043-np.hypot(s-.135,t+.026)
    lobes=_line(np.hypot(s-.144,t-.024),.0065,.003)
    alternate=fade(.5+np.sin(3.*theta)*3.)
    dark=np.maximum(dark,inter*alternate*(_line(tip,.0026,.003)+lobes)*.88)
    red=np.maximum(inter*alternate*fade(.5+tip/.003),wheel*petal*alternate)
    red=np.maximum(red,wheel*_line(r,.021))
    ink=mix(ink,earth,red)
    ink=mix(ink,green,wheel*petal*(1.-alternate))
    # Two linked strands follow a compass mark across six tiles. Alternating
    # crossings are separated with a narrow black slip line under each band.
    j=(b+2.)%4.-2.
    cx=x+FLATS*((a+2.)%4.-2.+.5*j)
    cy=y+.3*j
    phase=6.*np.arctan2(cy,cx)
    radius=np.hypot(cx,cy)-.301
    wave=.032*np.sin(phase)
    fore=(np.cos(phase)>0.).astype('f')
    near=abs(radius-wave*(2.*fore-1.))
    far=abs(radius+wave*(2.*fore-1.))
    link=_line(near,.009,.003)
    other=_line(far,.009,.003)*(1.-_line(near,.015,.003))
    stripe=_line(np.minimum(near,far),.014,.003)*ring
    ink=mix(ink,black,stripe)
    ink=mix(ink,cream,(link*fore+other*(1.-fore))*ring)
    ink=mix(ink,buff,(link*(1.-fore)+other*fore)*ring)
    dark=np.maximum(dark,stripe*(1.-link-other))
    ink=mix(ink,black,np.minimum(1.,dark))
    cream_mark=np.maximum(olive*np.maximum(bead,_line(edge-.026,.003)),wheel*vein*petal)
    heart=_line(t,.0024,.003)*fade((.153-s)/.009)*fade((s-.116)/.011)
    cream_mark=np.maximum(cream_mark,inter*alternate*heart)
    cream_mark=np.maximum(cream_mark,wheel*bead)
    cream_mark=np.maximum(cream_mark,wheel*_line(r,.009))
    ink=mix(ink,cream,cream_mark)
    # Several plain stock replacements interrupt the same fired batch.
    ash=np.where((kiln>0.)[...,None],rgb((154,105,77)),rgb((158,137,98)))
    return mix(ink,ash,replaced),dark*(1.-replaced)


def _hex(f):
    g=f.noise
    x,y,col,row=_nearest(f.u,f.v)
    tile=col+row*12.
    kiln=f.tint(tile+871)
    bed=f.tint(tile+1438)
    soot=f.tint(tile+2596)
    replaced=(f.tint(tile+1776)>1.52).astype('f')
    cloud=.75*g(5,4)+.4*g(13,11)+.32*g(28,24)
    fired=.58*g(39,34)+.35*g(78,69)+.29*g(152,126)
    grit=.58*g(275,235)+.44*g(540,473)+.25*g(830,743)
    dust=g(1376,1214)
    scab=fade(.59*fired+.46*grit+.23*dust+.11*bed-.38)
    pits=fade(.67*grit+.49*dust-.96)
    # Small unevenness of the recessed slip drawing inside a regular die.
    u=x+.0015*g(32,28)+.00055*g(117,103)+.00022*grit
    v=y+.0015*g(32,28)+.00055*g(117,103)+.00022*dust
    body,strokes=_inlay(u,v,col,row,kiln,replaced)
    body=shade(body,10.7*soot+8.4*cloud+7.5*fired+5.3*grit+3.7*dust)
    # Edge chips, sandy buff fracture surfaces and the bevel of the arris.
    edge=.5*FLATS-_apothem(x,y)
    nick=fade(.53*g(76,65)+.4*g(243,209)+.17*grit+.18*bed-.33)
    margin=edge-.0034-.0013*grit-.00063*dust-.0007*bed-.014*nick
    tile_mask=fade(.5+margin/.0036)
    corner=fade((np.hypot(x,y)-.168)/.026)
    spall=fade((.002+.022*scab+.014*corner-margin)/.009)
    biscuit=shade(rgb((150,109,74)),8.*bed+13.*grit+5.*dust+7.*cloud)
    # Eroded pigment, pinholes and sparse mineral grit continue across the
    # borders and through the softer parts of the inlaid ribbons.
    scratch=.71*g(52,48)+.37*g(141,128)+.26*grit+.25*dust
    rubbed=fade(.66*scratch+.13*soot-.14)
    shard=fade(.88*dust+.42*grit-.99)
    body=mix(body,shade(biscuit,6.*dust),.49*rubbed+.39*shard)
    body=mix(body,biscuit,.9*spall)
    body=mix(body,shade(biscuit,-22.*pits),.44*pits)
    # A small number of split tiles with rough, tapering hairline faults.
    angle=1.9*f.tint(tile-273)
    along=x*np.cos(angle)+y*np.sin(angle)
    across=x*np.sin(angle)-y*np.cos(angle)+.071*bed
    crack=across+.009*g(46,40)+.0032*g(131,111)+.0017*grit
    branch=_line(crack+.56*(along-.024)+.0011*grit,.0011,.0028)
    branch*=fade((along-.019)/.006)*fade((.136-along)/.061)
    split=np.maximum(_line(crack,.0017,.0032)*fade((along+.108)/.104),.78*branch)
    split*=f.tint(tile+444)>1.19
    lime=shade(rgb((105,93,77)),7.7*cloud+11.*fired+10.*grit+7.*dust)
    colour=mix(lime,shade(body,-56.*split),tile_mask)
    # The walking line polishes exposed clay. Damp tide marks gather to
    # either side, breaking over joints and leaving a chalky outer edge.
    path=abs(fract(f.u-.017*np.sin(4.*pi*f.v)+.006*cloud)-.5)
    polish=fade((.24-path+.038*cloud)/.17)
    wet=np.minimum(_scar(f.u,f.v,.146,.66,.149,.092),
                   _scar(f.u,f.v,.858,.148,.096,.145))
    wet=np.minimum(wet,_scar(f.u,f.v,.255,.605,.079,.085))
    wet+=.152*cloud+.081*fired+.026*grit-.16*(1.-tile_mask)
    water=fade((1.13-wet)/.39)
    trace=_line(wet-1.11,.035,.123)+.45*_line(wet-.83,.026,.147)
    colour*=1.-water[...,None]*rgb((.281,.223,.155))
    grime=fade((.027+.014*scab-margin)/.028)*tile_mask
    colour=shade(colour,16.*trace-6.*scab+4.4*polish-13.*grime+6.*shard)
    high=fade((margin+.0011)/.008)
    height=.00085*cloud+.00039*fired+.00016*grit+.000095*dust
    height+=high*(.0047+.00076*bed+.0022*x*kiln+.0026*y*soot)
    height-=tile_mask*(.00023*rubbed+.00013*shard+.00171*spall+.00126*split+.00066*pits+.00022*strokes)
    cavity=39.*(1.-tile_mask)+15.*spall+32.*split+7.*pits+2.*strokes
    rough=.675+.045*bed+.046*fired+.031*grit+.016*dust-.123*polish
    rough+=.12*spall+.12*(1.-tile_mask)+.04*scab-.261*water
    return finish(colour,height,rough,cavity,f.span)


def _scroll():
    """Metric distance to one carved running scroll and its return sweep.

    The back of one wave joins the tail of the next. Working on a square
    metric grid before sampling the long UV strip avoids elliptical curls.
    """
    pitch=1000
    height=1150
    steps=np.linspace(0.,1.,420)[:,None]

    def bend(a,b,c,d):
        t=steps
        return (1.-t)**3*a+3.*(1.-t)**2*t*b+3.*(1.-t)*t*t*c+t**3*d

    a=bend((-.354,.190),(-.346,.286),(-.297,.354),(-.208,.354))
    b=bend((-.208,.354),(-.048,.354),(.047,.087),(.200,.105))
    angle=np.linspace(0.,2.91*pi,1400)
    radius=.125-.107*angle/angle[-1]
    turn=np.column_stack((.20+np.sin(angle)*radius,.23-np.cos(angle)*radius))
    path=np.vstack((a,b,turn))*(pitch/.4)
    field=np.ones((height,pitch*3),dtype='u1')
    for offset in range(4):
        points=np.rint(path+(offset*pitch,0)).astype('i')
        cv2.polylines(field,[points],False,0,1)
    d=cv2.distanceTransform(field,cv2.DIST_L2,cv2.DIST_MASK_PRECISE)
    d=cv2.GaussianBlur(d,(0,0),1.5)
    return np.ascontiguousarray(d[:,pitch:2*pitch]*(.4/pitch))


def _spiral(f):
    g=f.noise
    bed=.65*g(6,2)+.42*g(12,5)+.24*g(27,11)
    run=.57*g(32,3)+.32*g(111,7)+.22*g(220,14)
    chip=.63*g(87,26)+.46*g(181,47)+.34*g(312,91)
    grit=.61*g(450,147)+.41*g(761,232)+.21*g(940,313)
    sand=g(1048,533)
    pits=fade(.59*grit+.4*sand+.16*chip-.82)
    loss=fade(.48*chip+.22*bed+.18*run+.31*grit-.46)
    x=f.u*1.6+.00175*g(11,4)+.0008*g(51,16)+.00029*grit
    y=f.v*.46+.00134*g(10,3)+.00059*g(42,15)+.00017*sand
    rows,cols=f.relief.shape
    d=cv2.remap(f.relief,x*(cols/.4),np.clip(y*(rows/.46),0.,rows-1.),
                cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
    rim=.23-abs((fract(y/.46)-.5)*.46)
    # Rounded rails and rows of knuckle beads with flat outer margins.
    border=_line(rim-.023,.0135,.012)
    fillet=_line(rim-.041,.003,.005)
    joint=_line(rim-.068,.003,.005)
    dx=abs(fract(20.*x)-.5)*.05
    bead=np.hypot(np.maximum(0.,dx-.005),rim-.054)
    pearl=fade((.0105-bead)/.0105)
    rails=np.maximum(np.maximum(fillet,joint),np.maximum(border,pearl))
    # Gradual rounding at the crown and a narrow chase on either shoulder.
    # Taper the return at each eye so the inner turn reads at low light.
    radius=np.hypot((fract(x/.4)-.5)*.4,y-.23)
    scale=.51+.49*fade((radius-.016)/.099)
    d=d/scale
    base=fade((.041-d)/.034)
    crown=fade((.014-d)/.014)
    throat=_line(d-.017,.0021,.0039)
    undercut=_line(d-.038,.0035,.009)
    cut=_line(fract(d*scale*134.+.028*grit+.04*run)-.5,.125,.24)
    chisel=cut*fade(.28+.45*chip+.17*run)*fade((rim-.067)*103.)
    groove=np.maximum(throat,_line(rim-.045,.0018,.004))
    carved=np.maximum(rails,base)
    height=(.0178*base+.0048*crown-.0028*groove-.0018*undercut)*(.54+.46*scale)
    height+=.0148*border+.0053*(fillet+joint)+.0097*pearl
    height+=.00084*bed+.00038*run+.00032*chip+.000139*grit+.000046*sand
    height-=.00107*chisel+.00062*pits+(.0018+.0028*carved)*loss
    stone=mix(rgb((57,74,77)),rgb((102,126,120)),carved)
    patina=fade(.31-.24*bed+.23*run+.16*chip-.17*carved)
    stone=mix(stone,rgb((60,108,102)),patina*.68)
    # Oblique calcite threads are visible on both the high relief and beds.
    seam=g(5,3)+.18*g(20,10)+.06*chip+.025*grit
    vein=_line(seam,.034,.074)*fade(.28+.34*bed+.18*run)
    stone=shade(stone,9.6*bed+6.*run+6.8*chip+6.2*grit+3.*sand+22.*vein)
    stone=shade(stone,8.*crown-14.*undercut-10.8*groove-5.4*chisel-16.*pits)
    raw=shade(rgb((119,119,103)),12.*chip+9.*grit+4.*sand)
    stone=mix(stone,raw,.71*loss)
    # Only broken traces of leaf remain in the chased channels.
    gold=fade(.31*bed-.22*run+.43*chip+.49*grit+.18*sand-.14)
    gold*=np.maximum(groove,_line(rim-.067,.0015,.0028))
    gold*=1.-.8*loss
    colour=mix(stone,shade(rgb((220,170,81)),9.*chip+8.*grit),gold)
    rough=.721-.134*carved+.052*bed+.042*grit+.033*chip
    rough+=.087*loss+.068*groove-.349*gold
    cavity=23.*(1.-carved)+18.*undercut+10.*loss+13.*pits+22.*groove
    cavity+=10.*chisel+8.*(1.-pearl)*_line(rim-.054,.009,.01)
    return finish(colour,height,rough,cavity,f.span,.92*gold)


PAINTERS={'DaphneHex':_hex,'DaphneSpiral':_spiral}

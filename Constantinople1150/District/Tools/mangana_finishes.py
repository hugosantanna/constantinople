"""First Hill · St George of Mangana, terraces, cistern and nearby housing.

Procedural material plates in metres. U runs right and V runs down. Every
plate wraps, including the full leaf of the bronze gate. No photographs,
scans, reusable landmark textures or changes to the city art library.
Evidence and fitting notes are in Docs/ManganaFinishes.md.
"""
from math import pi
import sys

import cv2
import numpy as np

from house_craft import fade, finish, fract, line, mix, rgb, shade
import stonework as sw


REPEAT = {
    'FG_Cloister': (3.60,3.60),
    'FG_Brick':    (2.88,2.88),
    'FG_Marble':   (1.80,3.60),
    'FG_Sectile':  (2.40,2.40),
    'FG_Cistern':  (3.20,3.20),
    'FG_Paving':   (3.00,3.00),
    'FG_Wash':     (3.60,3.60),
    'FG_Portal':   (1.20,3.00),
}
PIXELS={k:2048 if k in ('FG_Marble','FG_Portal') else 1024 for k in REPEAT}
WATERLINE=.75
PULL=(.85/1.2,.68)


def register(world):
    """Generate and register only the eight Mangana-specific materials."""
    from district_surfaces import material
    recipes={}
    for name,repeat in REPEAT.items():
        flags={'weathered':True} if name in ('FG_Cloister','FG_Brick','FG_Wash') else {}
        material(sys.modules[__name__],name,name,PIXELS[name],**flags)
        rec=sw.surfaces[name]
        if tuple(rec['metres'])!=repeat:
            raise ValueError(f'Incompatible scale for {name}')
        recipes[name]=rec
    world['materials'].update(recipes)
    return dict(textures=3*len(recipes),materials=list(recipes))


class Field:
    """Evaluate seeded periodic fields on a short strip plus its neighbours.

    Each knot grid is independent of strip height. Repeating the extra
    rows gives the same normal derivatives at every strip boundary without
    holding a full stack of floating-point maps in memory.
    """
    def __init__(self,key,n,start,end):
        self.key=key
        # finish() takes the physical extent of the height array supplied
        # to it, including the two guard rows used for central differences.
        mu,mv=REPEAT[key]
        self.size=(mu,mv*(end-start+2)/n)
        self.rng=np.random.default_rng(sw.seedfor('Mangana 1150 / '+key))
        x=(np.arange(n,dtype='f')+.5)/n
        y=((np.arange(start-1,end+1)%n).astype('f')+.5)/n
        self.u,self.v=np.meshgrid(x,y)

    def noise(self,nx,ny=None):
        ny=ny or nx
        knots=self.rng.standard_normal((ny,nx),dtype='f')
        a,b=self.rng.random(2,dtype='f')
        return 1.15*cv2.remap(knots,self.u*nx+a,self.v*ny+b,
                              cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)

    def palette(self,ids,count=1024):
        return self.rng.standard_normal(count,dtype='f')[ids%count]


def make(key,n=None,strip=64):
    """Output sRGB C, DirectX N and linear occlusion/roughness/metal M."""
    n=PIXELS[key] if n is None else n
    channels=[np.empty((n,n,3),dtype='u1') for _ in 'CNM']
    threads=cv2.getNumThreads()
    try:
        cv2.setNumThreads(1)
        for i in range(0,n,strip):
            j=min(n,i+strip)
            f=Field(key,n,i,j)
            maps=PAINTERS[key](f)
            for pixels,source in zip(channels,maps[:3]):
                pixels[i:j]=source[1:-1]
    finally:
        cv2.setNumThreads(threads)
    return *channels,REPEAT[key]


def _beds(f,cloister):
    """Separate brick levelling bands and dressed limestone by physical depth."""
    g=f.noise
    m=f.size[0]
    u=f.u+.0018*g(8,12)+.00063*g(47)+.00029*g(217)
    v=f.v+.0011*g(9,7)+.00061*g(27,44)+.00029*g(178)
    if cloister:
        # Five courses of rose brick above four courses of pale stone.
        panel=fract(v+.0833)*2.
        depth=fract(panel)*1.8
        stone=depth>=.432
        pitch=np.where(stone,.342,.0864).astype('f')
        cell=np.where(stone,(depth-.432)/pitch,depth/pitch)
        row=(9*np.floor(panel)+5*stone+np.floor(cell)).astype('i')
        count=np.where(stone,6,13).astype('f')
        h=np.where(stone,.307,.034).astype('f')
    else:
        cell=fract(v+.056)*36
        pitch=.080
        row=np.floor(cell).astype('i')
        stone=np.zeros_like(u,dtype=bool)
        count=11.
        h=.033
    # Slightly displaced headers and individually tilted clay faces.
    t=fract(u+.16*f.palette(row)+(row%2).astype('f')*.5/count)
    col=t*count
    index=row*17+col.astype('i')
    du=(fract(col)-.5)*(m/count)
    dv=(fract(cell)-.5)*pitch
    sh=stone.astype('f')
    tilt=f.palette(index).clip(-2.,2.)
    slope=f.palette(index).clip(-2.,2.)
    x=.5*(m/count)-abs(du)-.009-.007*sh
    y=.5*h-abs(dv+du*.011*slope+.0016*tilt)
    # Break the arrises before applying the lime lip.
    cut=.006+.021*sh
    d=cut-np.hypot(np.maximum(cut-x,0.),np.maximum(cut-y,0.))
    d=np.where(np.minimum(x,y)>cut,np.minimum(x,y),d)
    return d,index,sh,tilt


def _walls(f):
    g=f.noise
    cloister=f.key=='FG_Cloister'
    d,ids,stone,tilt=_beds(f,cloister)
    scuff=.54*g(71)+.52*g(168)+.35*g(287)
    sand=g(591)
    pin=fade((-1.16-sand-.42*scuff)*1.72)
    chip=fade((scuff-1.19)*1.8)
    weather=.70*g(6)+.58*g(23)+.32*g(53)
    d-=.00115*scuff+.00062*sand+chip*(.008+.006*stone)
    facing=fade(.5+d/.005)
    bevel=fade(.42+d/(.008+.011*stone))
    firing=.67*f.palette(ids)+.21*weather+.23*g(37,151)
    daub=.67*f.palette(ids)+.42*g(12,18)
    clay=rgb((161,99,85) if cloister else (169,101,87))
    red=clay+rgb((19.,12.,7.))*firing[...,None]+rgb((4.,11.,13.))*daub[...,None]
    red=shade(red,4.5*g(58,257)+4.1*scuff)
    groove=fade((g(49,225)+.35*scuff-1.69)*2.22)
    if cloister:
        shell=fade((g(229,331)+.23*sand-1.27)*1.91)
        vein=fade(1.-abs(g(18,31)+.084*g(117))/.21)*fade(.5+g(7))
        cuts=fract(203.*f.u+138.*f.v+.32*g(17)+.061*scuff)
        comb=fade((.18-abs(cuts-.5))*7.)*fade(g(27)-.31)
        grey=shade(rgb((181,171,151)),13.*firing+4.*scuff+16.*shell+19.*vein-6.*comb)
        grey+=rgb((7.,3.,-2.))*daub[...,None]
        red=mix(red,grey,stone)
        groove+=stone*(comb-.31*shell)
    grog=fade((g(273)-.28*scuff-1.26)*2.9)
    crumb=fade((g(149,271)+.55*scuff-1.64)*2.5)
    lime=shade(rgb((191,174,154) if cloister else (183,152,133)),
               8.2*scuff+5.*g(17,99)+8.*sand+21.*crumb)
    lime=mix(lime,rgb((141,83,63)),.69*grog)
    mortar=(.00051*scuff+.00023*sand+.00072*crumb+.00063*grog-
            .0016*fade(1.-abs(d+.004)/.010))
    body=.0058+.0017*stone+.00069*tilt+.00028*scuff-.00126*groove
    height=mortar+(body-mortar)*bevel+.00027*sand-.0014*pin
    colour=mix(lime,red,facing)
    lime_rub=fade((weather+.16*scuff-.93)*1.43)
    colour=mix(colour,rgb((211,198,170)),.34*lime_rub)
    runoff=fade((g(29,6)+.36*g(115,22)+.21*weather-.83)*1.39)
    colour=shade(colour,5.6*weather+5.3*sand-22.*pin-13.*runoff)
    rough=.88-.098*facing-.039*stone+.037*scuff-.041*runoff
    cavity=14.*(1.-bevel)+27.*pin+8.*chip
    return finish(colour,height,rough,cavity,f.size)


def _marble(f):
    """Pale banded marble with folded blue-grey seams and calcite stringers."""
    g=f.noise
    u,v=f.u,f.v
    grains=g(628)
    mist=.73*g(9,14)+.41*g(28,49)+.32*g(101,181)
    small=.63*g(148,244)+.54*g(291,451)+.39*grains
    # Inclined beds run continuously into the next panel. Local shearing
    # bunches fine striae together and leaves broad translucent fields.
    drift=.032*g(4,7)+.0073*g(11,15)+.0021*g(29,51)+.00081*g(124,209)
    warp=.117*g(2,3)+.075*g(3,5)
    bed=u-4.*v+.064*np.sin(2*pi*(v+u))+.073*np.sin(2*pi*u)+drift+warp
    phase=fract(bed)
    smoke=fade(1.-abs(phase-.43)/.27)
    ribbon=fade(1.-abs(phase-.594+.012*mist)/.048)
    folded=fade(1.-abs(fract(3.*bed+.11*g(7,16))-.5)/.131)
    breakage=fade(.62+.56*g(4,11)+.28*mist)
    cloudy=fade((mist+.29*small+.41)*.76)
    trace=fade(1.-abs(fract(13.*bed+.16*mist)-.5)/.13)
    hair=fade(1.-abs(phase-.482-.029*mist-.004*small)/.016)
    veins=smoke*(.49+.21*cloudy)+.53*ribbon
    veins*=.55+.55*fade(.65+.53*g(3,4)-.12*mist)
    veins+=.34*trace*breakage+.39*folded*(1.-cloudy)+.24*hair
    colour=mix(rgb((217,216,208)),rgb((131,148,162)),fade(veins*.82))
    colour=mix(colour,rgb((161,162,161)),folded*.32)
    pale=fade(1.-abs(g(8,19)+.12*g(21,63)+.058*small)/.106)
    pale*=fade(.47+g(4,12))
    colour=mix(colour,rgb((233,234,225)),pale*.74)
    # Dark graphite threads and a broken tea-coloured mineral seam cross
    # the coarser bedding without jagged, uniformly dark painted cracks.
    crack=fade(1.-abs(g(6,13)+.12*g(25,52)+.034*g(93,218)+.012*small)/.071)
    crack*=fade(.26+g(5,11)-.21*mist)
    thread=fade(1.-abs(phase-.379+.061*folded+.009*small)/.014)
    thread*=fade(.25+.63*g(17,37))
    colour=mix(colour,rgb((155,118,84)),.29*crack)
    colour=mix(colour,rgb((67,92,112)),.46*thread)
    facets=g(1122,1534)
    pore=fade((-2.04-small+.34*mist)*3.)
    colour=shade(colour,4.7*mist+3.8*small+2.4*grains-19.*pore+2.9*facets)
    rough=.362+.041*mist+.019*small+.048*veins+.084*pore+.027*facets+.065*crack
    height=.00013*mist-.00012*veins+.000075*small-.00038*pore+.00005*facets
    height-=.00034*crack+.00012*thread
    return finish(colour,height,rough,11.*pore,f.size)


def _fold(r,t,n):
    """Cartesian position inside the nearest radial sector."""
    a=(fract(t*(n/(2.*pi))+.5)-.5)*(2.*pi/n)
    return r*np.cos(a),r*np.sin(a)


def _sectile(f):
    """A green eight-petal wheel set among four smaller stone roundels."""
    g=f.noise
    grain=g(598)
    crystal=.64*g(165)+.51*g(277)+.38*grain
    jet,ivory,green,red,honey,slate=range(6)
    x=(f.u-.5)*2.40+.00095*g(33)+.00039*grain
    y=(f.v-.5)*2.40+.00097*g(37)+.00036*crystal
    r=np.hypot(x,y)
    a=np.arctan2(y,x)
    edge=1.2-np.maximum(abs(x),abs(y))
    stone=np.full(r.shape,jet,dtype='u1')
    joint=abs(edge)

    def lay(d,kind):
        """Insert a cut piece. Joints underneath that piece disappear."""
        nonlocal stone,joint
        stone=np.where(d<0.,kind,stone).astype('u1')
        joint=np.where(d<0.,-d,np.minimum(joint,d))

    # Alternating cut lozenges on a porphyry outer band. Four lengths close
    # neatly around each corner and meet at the adjoining pavement tile.
    lay(.018-edge,ivory)
    lay(.040-edge,red)
    lay(.061-edge,jet)
    q=np.minimum(abs(x),abs(y))
    lozenge=abs(fract(q/.134)-.5)*.134+1.3*abs(edge-.108)
    lay(lozenge-.064,honey)
    lay(lozenge-.038,np.where(np.sin(pi*q/.134)>0,green,red))
    lay(.159-edge,ivory)
    lay(.177-edge,green)
    lay(.195-edge,ivory)
    # Narrow joins between white ground pieces avoid the appearance of a
    # design printed on one continuous background slab.
    joint=np.where(edge>.195,np.minimum(joint,np.minimum(abs(x),abs(y))),joint)

    # Rosettes of porphyry and green stone at the four corners.
    cx,cy=abs(x)-.735,abs(y)-.735
    cr=np.hypot(cx,cy)
    ct=np.arctan2(cy,cx)
    for size,kind in ((.238,jet),(.22,honey),(.208,green),(.172,ivory)):
        lay(cr-size,kind)
    u,v=_fold(cr,ct,8)
    petal=np.hypot(u-.106,abs(v)+.037)-.065
    lay(petal,red)
    lay(cr-.056,jet)
    lay(cr-.047,honey)
    lay(cr-.036,green)

    # A pieced border around the large central wheel.
    for size,kind in ((.789,jet),(.772,green),(.728,honey),(.712,jet)):
        lay(r-size,kind)
    u,v=_fold(r,a,36)
    lay(abs(v)+.83*abs(u-.663)-.048,ivory)
    lay(abs(v)+.83*abs(u-.663)-.028,np.where(np.cos(18.*a)>0,green,red))
    for size,kind in ((.604,honey),(.593,red),(.565,jet),(.553,ivory)):
        lay(r-size,kind)
    # Two curved cuts form each lancet. Pale inserts make the divided
    # green leaves legible when the small yellow fillets drop out at range.
    u,v=_fold(r,a,8)
    leaf=np.hypot(u-.339,abs(v)+.124)-.231
    lay(leaf-.021,jet)
    lay(leaf-.012,honey)
    lay(leaf,np.where(v>0,green,slate))
    lay(np.maximum(leaf+.019,abs(v)-.0052),ivory)
    lay(np.hypot(u-.334,v)-.045,jet)
    lay(np.hypot(u-.334,v)-.034,red)
    u,v=_fold(r,a+pi/8,8)
    berry=np.hypot(u-.458,v)
    for size,kind in ((.066,red),(.049,honey),(.037,green)):
        lay(berry-size,kind)
    for size,kind in ((.16,jet),(.141,honey),(.132,red),(.084,ivory),(.074,green)):
        lay(r-size,kind)

    # Opposing bedding directions, mineral veins and pale phenocrysts in
    # the porphyry. All tessera faces are flush with tiny irregular bevels.
    colours=rgb(((57,54,55),(213,204,178),(55,111,86),
                 (128,57,54),(203,154,83),(48,80,74)))
    cloud=.66*g(9)+.54*g(28)+.31*g(77)
    warp=g(17,42)+.37*g(46)+.11*crystal
    vein=fade(1.-abs(warp)/.19)*fade(.54+cloud)
    spot=fade((crystal-1.04)*2.32)
    lift=np.where(stone==red,51.*spot,np.where((stone==green)|(stone==slate),
                  42.*vein+13.*cloud,8.*vein-5.*cloud))
    colour=shade(colours[stone],lift+5.6*crystal+4.*grain)
    bevel=fade((joint-.0014)/.0049)
    seam=fade(.5+(.0017-joint)/.0025)
    colour=mix(colour,shade(rgb((109,102,89)),11.*crystal),seam)
    worn=fade(.07+g(5)+.17*crystal)
    rough=.369+.042*cloud+.021*crystal+.115*worn+.231*seam
    height=.0023*bevel+.00011*cloud+.000069*grain-.00029*worn
    return finish(colour,height,rough,24.*seam,f.size)


def _render(f):
    """Thick ochre hydraulic render or a much cooler domestic limewash."""
    g=f.noise
    underground=f.key=='FG_Cistern'
    cloud=.65*g(6)+.52*g(15)+.33*g(34)
    sand=g(683)
    grit=.61*g(173)+.66*g(316)+.39*sand
    inclusion=fade((g(234,333)+.27*grit-1.56)*2.39)
    pore=fade((-1.22-grit-.37*g(119))*1.9)
    drag=.48*g(22,4)+.41*g(65,11)+.32*g(187,26)
    # Long, shallow trowel marks overlap on successive passes.
    stroke=fract(21.*f.v+3.*f.u+.31*g(3,10)+.084*g(27))
    float_edge=fade(.58-2.7*abs(stroke-.44))*fade(.39+g(16))
    stroke=(stroke-.5)*float_edge
    loss=.78*g(7)+.42*g(26)+.37*g(63)+.29*grit+.26*cloud
    layer=fade((loss-.82)*1.39)
    bare=fade((loss-1.92)*2.43)
    old=rgb((162,121,89) if underground else (178,171,148))
    new=rgb((188,148,103) if underground else (168,190,186))
    coat=mix(new,old,layer)
    wet=fade(drag+.18*grit-.24)
    crack=fade(1.-abs(g(8)+.36*g(17)+.083*g(61)+.016*grit)/.067)
    crack*=fade(loss+.66*g(11)-.44)
    tone=6.8*cloud+4.4*sand+5.3*grit+9.1*float_edge-22.*pore-38.*crack
    height=.00066*cloud+.00036*grit+.00018*sand+.0042*stroke-.0011*pore
    height-=.00185*layer+.0023*crack
    cavity=23.*pore+25.*crack+4.*layer
    rough=.812+.032*sand+.033*grit-.046*float_edge
    if underground:
        # Dampness rises through the porous coating. Salt accumulates on
        # ledges left by a falling water level. Each band can fade locally.
        z=f.v-WATERLINE+.0028*g(9,3)+.0011*g(44,11)+.00081*grit
        foot=fade((1.-f.v)*14.)
        damp=fade(.61+z*4.+.25*drag+.076*cloud)*foot
        patina=fade((z+.17+drag*.065+.026*g(94)+.046*cloud)*5.)*foot
        level=fade(1.-abs(z)/.013)
        earlier=fade(1.-abs(z+.078+.0034*g(34))/.0083)
        earlier+=.69*fade(1.-abs(z+.148+.003*g(22))/.014)
        crust=np.clip((.93*level+.73*earlier)*fade(.84+g(11)*.51+.36*grit),0.,1.)
        stain=fade(.37+drag+.56*cloud)*patina
        # Crushed clay aggregate exposed at local spalls.
        exposed=shade(rgb((139,98,73)),14.*grit+14.*sand-27.*inclusion)
        coat=mix(coat,exposed,bare)
        coat=mix(coat,rgb((119,76,58)),inclusion*.66)
        coat=mix(coat,rgb((87,83,62)),.55*patina)
        coat=mix(coat,rgb((77,85,70)),.37*stain)
        coat=mix(coat,rgb((216,203,166)),.77*crust)
        tone+=-15.*wet-9.*damp+18.*crust
        height+=.0019*crust-.0036*bare+.00061*inclusion
        rough-=.276*damp+.088*stain-.092*crust
        cavity+=13.*bare
    else:
        # Under the thin domestic wash, separate a previous buff coat from
        # the sparse exposed brick. No sacred emblems on ordinary homes.
        d,ids,_,_=_beds(f,False)
        clay=shade(rgb((157,101,77)),f.palette(ids)*8.+grit*3.)
        bed=fade(.5+d/.009)
        brick=mix(rgb((182,161,141)),clay,bed)
        coat=mix(coat,brick,bare)
        coat=mix(coat,rgb((211,213,192)),inclusion*.61)
        coat=mix(coat,rgb((86,108,104)),wet*.17)
        tone+=2.4*drag-5.*wet
        height-=.0058*bare+.0041*(1.-bed)*(.069+bare)
        rough-=.066*wet
        cavity+=13.*bare*(1.-bed)
    return finish(shade(coat,tone),height,rough,cavity,f.size)


def _paving(f):
    """Weathered octagonal flags, small corner inserts and damp garden joints."""
    g=f.noise
    n=6
    dust=g(673)
    grain=.55*g(104)+.62*g(285)+.48*dust
    fog=.62*g(6)+.48*g(19)+.35*g(46)
    x=n*f.u+.009*g(14)+.0034*g(93)+.0019*grain
    y=n*f.v+.009*g(15)+.0032*g(81)+.0021*grain
    i,j=np.floor(x),np.floor(y)
    ids=(i%n+n*(j%n)).astype('i')
    studs=((np.rint(x)%n)+n*(np.rint(y)%n)).astype('i')
    a,b=(fract(x)-.5)*.5,(fract(y)-.5)*.5
    dx,dy=.25-abs(a),.25-abs(b)
    diag=(dx+dy-.094)*.7071
    dist=np.where(diag<0.,-diag,np.minimum(diag,np.minimum(dx,dy)))
    # A few long splits follow the natural bedding of fractured flags.
    t=f.palette(ids)
    split=abs(a*(.43+t*.32)+b+.024*f.palette(ids)+.006*g(38)+.0017*grain)
    split=np.where((t>1.01)&(diag>0.),split,.20)
    fractured=fade((.0043-split)*356.)
    chip=fade((grain-.99+fog*.28)*1.49)
    dist-=.008*chip
    joint=fade(.52+(.0052-dist)/.0053)
    bevel=fade((dist-.0017)/.011)
    rise=f.palette(ids)
    colour=shade(rgb((174,168,148)),12.*rise+5.*f.palette(ids))
    colour+=rgb((6.,2.,-4.))*t[...,None]
    cut=mix(rgb((98,119,103)),rgb((132,89,73)),fade(f.palette(studs)+.24))
    colour=mix(colour,cut,(diag<0.).astype('f'))
    hair=fade(1.-abs(g(17,43)+.17*g(99)+.039*grain)/.139)*fade(.36+g(8))
    sediment=fade(.8*grain+.54*g(236)-.87)
    colour=shade(colour,12.*hair-28.*fractured+9.*sediment)
    root=fade((.04-dist)*30.)*fade(.62+g(13)+.47*grain)
    soil=shade(rgb((103,93,75)),11.*grain)
    colour=mix(colour,soil,joint)
    colour=mix(colour,shade(rgb((89,106,61)),12.*grain+8.*dust),.81*root)
    wet=fade(.1+.74*fog+.29*grain+.32*joint)
    colour=shade(colour,6.4*grain+5.3*dust+6.*fog-17.*wet)
    rough=.728+.051*grain+.12*joint-.178*wet
    bump=np.where(diag<0.,.002,.0013*rise)
    height=(.008+bump)*bevel+.00072*grain+.00027*dust-.0022*fractured
    height+=.0015*root+.00044*hair+.00028*sediment
    return finish(colour,height,rough,37.*joint+24.*fractured+8.*chip,f.size)


def _portal(f):
    """One bronze-covered leaf. Reflect U for its partner across the opening."""
    g=f.noise
    dust=g(591)
    pits=.67*g(238,382)+.61*dust
    streak=.57*g(49,9)+.42*g(117,24)+.24*g(231,66)
    x=(f.u-.5)*1.20+.00044*g(16,23)+.00017*dust
    y=(f.v-.5)*3.+.00061*g(13,29)+.00019*dust
    col=(x>0).astype('i')
    row=np.floor(y/.54+2.5).clip(0,4).astype('i')
    serial=row*2+col
    a=x-(col.astype('f')-.5)*.5
    b=y-(row.astype('f')-2.)*.54
    edge=np.minimum(.6-abs(x),1.5-abs(y))
    inside=np.minimum(.25-abs(a),.27-abs(b))
    panel=fade((inside-.026)/.009)
    lip=line(inside-.024,.0045)
    chisel=line(inside-.043,.0017)+line(inside-.051,.0014)
    rail=line(edge-.013,.005)+line(edge-.022,.002)
    joint=line(inside-.032,.0027)+line(edge,.004)
    r,t=np.hypot(a,b),np.arctan2(b,a)

    # Chased rosette plates. Silver-coloured wire follows the outer groove.
    u,v=_fold(r,t,8)
    blade=np.hypot(u-.087,abs(v)+.043)-.067
    flower=fade((.003-blade)/.005)
    ridge=fade(-blade/.023)
    flute=line(blade,.0021)+line(v,.0018)*fade(-blade/.011)
    medal=line(r-.181,.0046)+line(r-.168,.0027)
    pearl_a,pearl_b=_fold(r,t,24)
    beads=np.hypot(pearl_a-.153,pearl_b)
    pearl=fade((.0088-beads)/.0055)
    button=fade((.039-r)/.015)
    rounded=np.sqrt(np.maximum(.037**2-r*r,0.))
    rim=line(r-.039,.0036)+line(r-.024,.0019)
    petal_relief=.0039*flower+.0069*ridge+.0044*pearl+.005*medal+.31*rounded-.0024*flute
    petal_gold=.61*flower+.95*pearl+.91*button+.95*rim
    petal_wire=line(r-.168,.0028)+.89*flute

    # The alternate panel has a shallow arched field with a branching
    # palmette. Each pair of leaves tapers to a point on the return stroke.
    arch=np.hypot(a,np.minimum(b+.023,.0))
    surround=(line(arch-.171,.0053)+line(arch-.157,.0024))*fade((.186-b)/.009)
    sill=line(b-.174,.006)*fade((.18-abs(a))/.009)
    stalk=line(a,.005)*fade((.157-abs(b-.009))/.011)
    leaf=stalk.copy()
    ridge=stalk*.37
    cut=np.zeros_like(r)
    for base,length,rise in ((.147,.119,.101),(.067,.133,.120),(-.012,.088,.105)):
        s=abs(a)/length
        u=np.clip(s,0.,1.)
        shape=np.sin(pi*u)
        centre=base-rise*u+.022*shape
        mid=b-centre
        leaf+=fade(.5+(.034*shape-abs(mid))/.004)*fade((1.-s)*24.)
        ridge+=fade((.034*shape-abs(mid))/.032)
        cut+=line(mid,.0017)*fade((shape-.21)*4.)
    bud=fade((.026-np.hypot(a,b+.132))/.006)
    leaf=np.minimum(leaf+bud,1.)
    palm_relief=.0043*leaf+.0056*ridge-.0023*cut+.0047*surround+.0044*sill
    palm_gold=.70*leaf+.78*sill+surround
    palm_wire=.94*cut+line(arch-.157,.0024)*fade((.179-b)/.01)+.72*bud
    even=(row+col)%2==0
    shape=np.where(even,petal_relief,palm_relief)
    brass=np.where(even,petal_gold,palm_gold)
    wire=np.where(even,petal_wire,palm_wire)

    # The lower inner panel carries the mount for the physical pull.
    # Keep the actual ring and its shadow in the geometry.
    boss=serial==7
    p,q=_fold(r,t,12)
    collar=np.hypot(p-.110,q)
    dome=np.sqrt(np.maximum(.073**2-r*r,0.))*.303
    bossing=line(r-.081,.009)+line(r-.136,.005)+line(r-.157,.0022)
    bosses=fade((.013-collar)/.009)
    shape=np.where(boss,dome+.0049*bossing+.006*bosses,shape)
    brass=np.where(boss,.88*bossing+.95*bosses+.71*fade((.072-r)/.006),brass)
    wire=np.where(boss,line(r-.144,.0024),wire)
    # A pair of foliate punches frames the medallions. The palms get a
    # single punch in each arch spandrel and a fine line below the base.
    use=np.where(even|boss,1.,(b<0.).astype('f')).astype('f')
    px,py=abs(a)-.163,abs(b)-.183
    stud_r=np.hypot(px,py)
    needle=line(abs(px)+abs(py)-.029,.0017)*use
    granule=np.sqrt(np.maximum(.012**2-stud_r*stud_r,0.))*use
    fillet=np.minimum(1.,line(inside-.061,.0026)+line(inside-.069,.0015))
    dark=fade(np.minimum(inside-.066,.115-inside)*89.)
    shape+=.59*granule-.0016*needle+.0027*fillet
    wire+=.91*needle
    brass+=.59*fillet+.73*fade(granule/.006)
    # Two sets of cast nail heads on the horizontal and vertical rails.
    sx=np.hypot((fract(x*10.+.5)-.5)*.1,abs(b)-.27)
    sy=np.hypot(abs(a)-.25,(fract(y/.108)-.5)*.108)
    nail=np.minimum(sx,sy)
    heads=fade((.012-nail)/.0037)*fade((edge-.06)/.019)
    studs=.62*np.sqrt(np.maximum(.012**2-nail*nail,0.))*heads
    # Fine silver leaves follow opposing stems on the outer stiles.
    z=2.*pi*y/.27
    bound=fade((1.34-abs(y))/.029)
    vine=line(abs(x)-.551-.017*np.sin(z),.0021)*bound
    braid=line(abs(x)-.551+.017*np.sin(z),.0024)*bound
    acorn=np.hypot(abs(x)-.551,.023*np.cos(z))
    buds=fade((.011-acorn)/.0042)*bound
    bud_edge=line(acorn-.009,.0018)*bound
    rope=line(abs(y)-1.426-.026*np.sin(2.*pi*x/.2),.0031)
    rope*=fade((.548-abs(x))/.032)
    twist=line(abs(y)-1.426+.026*np.sin(2.*pi*x/.2),.0031)
    twist*=fade((.548-abs(x))/.032)
    wire=np.clip(wire+vine+bud_edge+rope,0.,1.)
    brass=np.clip(brass+.74*lip+.76*rail+.71*heads+.28*chisel+.84*braid+.92*buds+.78*twist,0.,1.)
    shape+=.0018*(braid+twist)+.0038*buds

    cast=.52*g(17,39)+.33*g(53,114)+.27*g(101,211)
    # Verdigris favours joints and the underside of projecting trim. Leave
    # the chased faces clean at the peaks worn by touch and polishing.
    micro=g(918,1327)
    underside=fade(.87-abs(inside-.047)*37.)
    recess=np.maximum(underside,.69*chisel)+.27*dark
    tarnish=fade(.18+.34*cast+.24*streak+.22*pits-.34*brass)
    oxide=fade(.41*g(9,22)+.36*streak+.26*cast+.23*pits+.68*recess-.63)
    oxide*=.24+.54*recess+.25*fade(.23+g(33,46))
    oxide=np.clip(oxide,0.,.96)
    burnish=fade(1.-np.hypot((f.u-PULL[0])*5.,(f.v-PULL[1])*9.))
    oxide*=(1.-.91*burnish)*(1.-.68*brass)*(1.-.78*wire)
    body=mix(rgb((157,114,67)),rgb((106,82,53)),panel)
    colour=shade(body,17.*cast+8.*f.palette(serial)*panel-12.*dark)
    colour=mix(colour,rgb((64,59,46)),.64*tarnish)
    colour=mix(colour,rgb((222,175,102)),brass*.84)
    colour=mix(colour,rgb((221,215,196)),wire*.96)
    colour=mix(colour,shade(rgb((69,103,87)),13.*pits),oxide*.96)
    colour=shade(colour,4.8*streak+3.2*dust+3.1*micro-31.*joint+17.*burnish)
    height=.0123*(1.-panel)+shape+.0031*rail+.0033*lip+studs
    height+=.00039*cast+.00014*pits-.0022*chisel-.0048*joint-.00091*wire
    height+=.000073*micro+.00039*oxide
    rough=.497+.061*cast+.032*pits+.097*tarnish+.173*oxide+.023*micro
    rough-=.118*brass+.113*wire+.128*burnish
    metal=.946-.69*oxide-.115*tarnish
    return finish(colour,height,rough,41.*joint+19.*chisel+8.*tarnish+21.*recess,f.size,metal)


PAINTERS={
    'FG_Cloister':_walls, 'FG_Brick':_walls, 'FG_Marble':_marble,
    'FG_Sectile':_sectile, 'FG_Cistern':_render, 'FG_Wash':_render,
    'FG_Paving':_paving, 'FG_Portal':_portal,
}

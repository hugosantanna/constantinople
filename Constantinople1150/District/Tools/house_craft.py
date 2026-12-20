"""Original domestic finishes for First Hill. All maps are generated from geometry
and seeded fields. The decorative motifs, pigments and amounts of wear are
artistic choices for the game. No monument textures or photographs are used.

Rightward U, downward V, height in metres. Output is sRGB albedo, tangent
normals and linear occlusion/roughness/metal, in the order used by Regia.
"""
import cv2
import numpy as np
from math import pi

from regional_plaster import FINISHES, _field, _fade as fade, _mix as mix, _tool, _masonry
from stonework import seedfor


# Undercoats are keyed to the surrounding study. The last two colours are
# mineral bands set out with a cord under the eaves. Each uses a different
# construction so one can recognize the neighbourhood on approach.
WASH = {
    'Porters': ('marmara', (195,208,206), (197,177,155), (53,101,111), (188,120,76)),
    'Dyers': ('mangana', (208,197,179), (177,188,180), (64,79,128), (160,69,58)),
    'Cypress': ('east', (164,177,148), (202,186,164), (62,92,70), (174,152,94)),
    'Market': ('firsthill', (219,206,175), (184,178,160), (151,74,60), (91,115,118)),
    'Mese': ('mese', (203,207,202), (196,165,153), (61,92,117), (161,109,63)),
}


def rgb(a):
    return np.asarray(a, dtype='f')


def shade(a, k):
    return a + k[..., None]


def fract(x):
    return x - np.floor(x)


def line(d, radius, antialias=.003):
    return fade(.5 + (radius - abs(d))/antialias)


def finish(colour, height, rough, cavity, size, metal=None):
    """Differentiate a repeating height field. No sun or sky baked into it."""
    sy, sx = height.shape
    dx = (np.roll(height, 1, 1)-np.roll(height, -1, 1)) * (.5*sx/size[0])
    dy = (np.roll(height, 1, 0)-np.roll(height, -1, 0)) * (.5*sy/size[1])
    k = 127.5/np.sqrt(dx*dx+dy*dy+1.)
    normals = np.dstack((127.5+k*dx, 127.5+k*dy, 127.5+k))
    pit = ((np.roll(height,1,0)+np.roll(height,-1,0)) +
           (np.roll(height,1,1)+np.roll(height,-1,1))-height*4)
    ao = np.clip(251.-np.maximum(pit,0.)*3000.-cavity, 46., 255.)
    mask = np.dstack((ao, np.clip(rough, .29, .983)*255.,
                      np.zeros_like(height) if metal is None else 255.*metal))
    def encode(a):
        return np.clip(a+.5,0.,255.).astype('u1')
    return encode(colour), encode(normals), encode(mask), size


def cord(key, x, y, grain):
    """Paired ruled borders and a repeat drawn between them by hand.

    The top edge is 18 cm below the eave. Broad framing lines keep the
    ornament legible when distant mip levels lose the finer detail.
    """
    u = x+.00165*grain(22,4)+.00042*grain(93)
    v = (y-.090)*3.30 + .005*grain(7,4)+.002*grain(21,5)+.0013*grain(96)
    thin = line(abs(v)-.151,.006)
    border = line(abs(v)-.126,.012)
    if key=='Porters':
        # Long swelling pairs of interlocking waves.
        t = np.sin(16*pi*u)*.069
        a = line(v-t,.015)
        b = line(v+t,.011)*(1.-line(v-t,.022))
        b = np.maximum(b, line(np.hypot((fract(16*u)-.5)*.28,v),.024))
    elif key=='Dyers':
        # A resist pattern of nested rhombi.
        t = abs(fract(12*u)-.5)*.227+abs(v)
        a = line(t-.085,.012)
        b = line(t,.037)+line(abs(v)-.071,.011)*line(fract(12*u),.18)
    elif key=='Cypress':
        # A dark running stem with paired tapering leaves.
        t = fract(18*u)-.5
        mid = v+.017*np.sin(18*pi*u)
        a = line(mid,.008)
        leaf = np.hypot((t-(abs(mid)-.05)*3.)*.097, (abs(mid)-.052)*.59)
        a = np.maximum(a,line(leaf,.023))
        b = line(np.hypot((abs(t)-.499)*.204,v),.021)
    elif key=='Market':
        # Linked circles with a six-petal rosette inside.
        t = (fract(16*u)-.5)*.282
        r = np.hypot(t,v)
        a = line(r-.088,.011)
        a = np.maximum(a, line(v,.009)*fade((abs(t)-.086)*400))
        b = line(r,.049+.017*np.cos(6*np.arctan2(v,t)))
    else:
        # A two-colour stepped braid.
        t = (abs(fract(11*u)-.5)-.25)*.296
        a = line(v-t,.016)
        b = line(v+t,.016)*(1.-line(v-t,.026))
        b = np.maximum(b, line(np.hypot((abs(t)-.077),v),.012))
    return np.maximum(border,a), np.maximum(thin,b)


def plaster(key, n):
    source, coat, older, first, second = WASH[key]
    spec = FINISHES[source]
    rng = np.random.default_rng(seedfor('FH domestic lime '+key))
    x,y,g = _field(rng,n)
    cloud = .69*g(4)+.55*g(8)+.4*g(19)+.29*g(46)
    powder = .55*g(154)+.71*g(413)+.38*g(722)
    drag = .53*g(70,6)+.43*g(24,3)+.36*g(134,15)
    jx = .0021*g(17)+.0007*g(79)+.0005*powder
    jy = .0019*g(14)+.0008*g(83)+.00037*powder
    base, depth, seam = _masonry(rng,x+jx,y+jy,g,spec)
    stroke = _tool(rng,x+jx,y+jy,spec)
    # Water marks below the tile drip and rising damp at the foot. The
    # texture can be cropped at sill level on a well-maintained upper wall.
    drip = fade((.39-y)*3.)*fade(.26-drag-.38*cloud)
    base_wet = fade((y-.707+cloud*.035+drag*.024)*7.5)*fade((.999-y)*32.)
    wear = (.62*g(8)+.55*g(15)+.41*g(39)+.35*g(89)+.21*powder+
            .22*seam+.28*cloud+.36*drip+.69*base_wet)
    old = fade((wear-.95)*1.51)
    bare = fade((wear-1.74)*2.52)
    pores = fade((-powder-.36*g(136)-1.17)*1.1)
    buried = .082+.086*(source=='firsthill')
    # Sparse branching hairline splits are wider in exposed lime.
    crack = line(g(5)+.28*g(15)+19.*jx,.026,.048)*fade(.64*wear+.29*g(4)-.41)
    salt = fade(.67*drag+.43*cloud+.29*g(66)-.32)*base_wet
    a,b = cord(key,x,y,g)
    intact = (1.-old)*(1.-.23*pores)*np.clip(.87+stroke*.13+powder*.092,.38,.98)
    mineral = mix(rgb(coat),rgb(first),a*intact)
    mineral = mix(mineral,rgb(second),b*intact)
    mineral = mix(mineral,rgb(older),old*.85)
    mineral = mix(mineral,base,bare)
    mineral = mix(mineral,rgb((100,106,83) if key=='Cypress' else (127,115,98)),base_wet*.44)
    mineral = mix(mineral,rgb((223,219,205)),salt*.49)
    variation = (8.5*cloud+6.1*powder+8.9*stroke+2.3*drag-21.*pores-
                 38.*crack-11.*drip-26.*seam*buried-16.*old*(1.-old))
    tone = np.clip(shade(mineral,variation),24.,242.)
    height = (.0013*cloud+.0016*stroke+.00046*powder-.0012*pores-
              .0023*crack+.00062*salt-.0033*old-.0052*bare+
              depth*(buried+(1.-buried)*bare)+.00053*intact*(a+b))
    rough = .8+.035*powder+.047*bare-.06*stroke-.108*base_wet-.064*intact*(a+b)
    return finish(tone,height,rough,18.*pores+27.*crack+19.*seam*bare,(4.5,3.3))


def masonry(key,n):
    """Hand bedded limestone courses with sunken lime and brick levelling."""
    rng = np.random.default_rng(seedfor('FH foundations '+key))
    x,y,g = _field(rng,n)
    pattern = {'Bond':'course','Rake':'spolia','Ashlar':'ashlar'}[key]
    spec = FINISHES['mangana']._replace(wall=pattern)
    cloud = .76*g(5)+.43*g(13)+.31*g(34)
    chips = .66*g(76)+.59*g(142)+.46*g(278)
    powder = .67*g(360)+.58*g(729)
    movement = {'Bond':.68,'Rake':.87,'Ashlar':.44}[key]
    shift = .0032*g(12)+.0012*g(41)+.0013*chips+.00052*powder
    wx = x+movement*(shift+.0014*g(21))
    wy = y+movement*(.0021*g(8)+.0015*g(33)-.0012*chips+.00061*powder)
    rock, relief, bed = _masonry(rng,wx,wy,g,spec)
    # Keep a readable distinction between the set stone, fired brick
    # inserts and the pale, deeply raked mortar bed.
    brick = fade((rock[...,0]-rock[...,1]-15.)*.055)
    mortar = mix(rgb((147,138,120)),rgb((179,174,161)),fade(.54+.24*cloud))
    grain = .61*g(137,11)+.43*g(60,8)
    cut = fade(chips-.38*cloud+.37*grain-1.02)
    stone = mix(rgb((150,149,139))+.98*(rock-rgb((164,157,141))),rock,brick)
    stone = mix(stone,rgb((97,101,90)),fade(cloud-.89+.44*chips)*.54)
    tone = mix(stone,mortar,bed)
    detail = 9.*cloud+6.*grain*(1.-bed)+7.5*chips+8.*powder-29.*cut
    deep = 4*bed*(1.-bed)
    tone = shade(tone,detail-19.*deep-12.*bed)
    h = .0018*cloud+.00068*chips+.00053*powder+.00075*grain-.002*cut+relief*1.62
    rough = .74+.081*bed+.063*chips+.062*powder
    cavity = 26.*bed+46.*deep+18.*cut
    if key=='Ashlar':
        # Fine diagonal tooling survives in patches on the dressed stones.
        # Lime putty fills some joints and spreads beyond their margins.
        drag = 108.*x+153.*y+.35*g(9)+.085*g(87)
        comb = fade((.21-abs(fract(drag)-.5))*5.)
        comb *= fade(.83*g(24)+.37*grain-.14)*(1.-bed)
        shell = fade((g(191,258)+.21*powder-1.54)*2.5)*(1.-bed)
        rag = fade((.98*g(8)+.61*g(21)+.29*g(97)+.52*bed-.93)*1.93)
        tone = shade(tone+rgb((22.,16.,10.)),13.*shell-7.*comb)
        tone = mix(tone,shade(rgb((200,191,166)),.63*detail),.74*rag)
        h += .0007*shell-.0016*comb+(.0018-.73*relief)*rag
        cavity *= 1.-.74*rag
        rough += .049*rag-.047*shell
    elif key=='Rake':
        # Weathering interrupted by fragments of old lime. The porous
        # mortar takes up more damp than the fired clay around it.
        streaks = .62*g(19,5)+.47*g(61,11)
        wet = fade(streaks+.29*cloud-.37)*(.7+.3*bed)
        lime = fade(.87*g(6)+.65*g(21)+.23*chips+.12*powder-.87)
        tone = mix(tone,rgb((76,86,71)),wet*.39)
        tone = mix(tone,shade(rgb((190,183,161)),detail*.59),.72*lime)
        h += (.0021-relief*.44)*lime
        cavity *= 1.-.58*lime
        rough -= .106*wet
    return finish(tone,h,rough,cavity,(3.15,3.15))


def clay(n):
    """A channel with a half-round cover every 35 cm on a 4.2 m square.
    Eaves are at V=0, decreasing V runs uphill. Joint lines belong to
    individual overlapping pieces, not a single belt across the whole roof.
    """
    rng = np.random.default_rng(seedfor('FH clipped kiln tiles'))
    x,y,g = _field(rng,n)
    pore = .61*g(373)+.55*g(686)+.38*g(1024)
    dust = .68*g(11)+.51*g(34)+.41*g(85)
    u = x*12.+.0083*g(14,6)+.003*g(99)+.0018*pore
    side = abs(fract(u+.5)-.5)
    cap = fade((.196-side)*120)
    phase = rng.uniform(-.088,.088,(2,12)).astype('f')
    ix = np.floor(u+.5*cap).astype('i')%12
    kind = (cap>.5).astype('i')
    row = y*10. + phase[kind,ix]+.006*g(58,7)+.0023*pore-.024*cap
    iy = np.floor(row).astype('i')%10
    v = fract(row)
    j = np.minimum(v,1.-v)
    # Slight differences in iron content, reduction and firing temperature.
    batches = rng.standard_normal((2,10,12,3),dtype='f')
    a,b,c = (batches[kind,iy,ix,i] for i in range(3))
    pan = .014*np.power(np.maximum(1.-side*2.,0.),2)
    crown = .062*np.sqrt(np.maximum(0.,1.-(side/.203)**2))+.013
    seam = fade((.025-j)*61.)
    edge = line(side-.198,.014,.018)
    running = g(82,6)*.72+g(193,15)*.28
    fault = fade(.62*pore+.43*dust+.41*g(105)-1.12)*(.47+.53*edge)
    dirt = fade(.5*dust+.32*running+.64*g(5)-.66)*(.66+.34*seam)
    # The exposed lip of each upper tile is raised above its lower neighbour.
    height = (pan*(1.-cap)+cap*crown+.011*v-.0038*seam-.0028*edge+
              .00051*pore+.00086*dust-.0018*fault+.00039*running)
    col = rgb((170,112,90))+np.dstack((a*13.+b*7.,a*12.+c*6.,a*11.+c*8.))
    col = shade(col,dust*6.+pore*6.5+running*4.+cap*8.-seam*35.-edge*35.-fault*18.)
    col = mix(col,rgb((100,99,75)),dirt*.64)
    return finish(col,height,.76+.048*pore+.047*dirt+.036*c,
                  64.*seam+47.*edge+36.*fault+11.*dirt,(4.2,4.2))



def boards(key,n):
    """Adzed planks. Wide door leaves have a rubbed grip area, forged nail
    heads and incised rosettes. The repeating pine screen has no hardware.
    """
    rng = np.random.default_rng(seedfor('FH plank '+key))
    x,y,g = _field(rng,n)
    door = key in ('Door','DoorPlain')
    width = 1.36 if door else 1.08
    height = 2.16 if door else 1.95
    count = 8 if door else 6
    u = x+.00095*g(6,3)+.00049*g(34,9)
    v = y+.001*g(17)
    i = np.floor(u*count).astype('i')%count
    a = fract(u*count)-.5
    knots = rng.uniform(.055,.946,(count,2)).astype('f')
    dx = a+.32*(knots[i,0]-.5)
    dy = (fract(v-knots[i,1]+.5)-.5)*9.24
    pitch = rng.uniform(-.46,.49,count).astype('f')[i]
    angle = dx + dy*pitch + .023*g(33,13)
    radius = np.hypot(angle,dy*(.53+.08*g(14,5))+.027*g(84,43))
    active = (knots[i,0]>.33)
    knot = fade((.061-radius)*69.)*active
    curl = active*np.exp(-radius*9.)*np.cos(radius*111.+.83*g(53,21))
    # Fibres curve around knots and meander inside each board. Small
    # deviations to frame width keep exposed weathering discontinuous.
    grain_u = u+.0051*g(10,4)+.0016*g(35,9)+.019*dx*np.exp(-radius*5)*active
    phase = grain_u*count
    years = np.hypot(.53*np.sin(pi*phase),.185+.12*g(5,3))
    rings = (.5+.5*np.sin(2*pi*(years*15.+.18*g(18,4)+.046*g(119,46))))**4
    fibre = .56*g(291,46)+.48*g(573,105)+.29*g(821,264)
    split = fade((g(183,12)+.27*fibre-1.97)*3)
    adze = .81*g(51,12)+.37*g(14,5)
    drift = .53*g(4,3)+.34*g(16,11)+.42*g(69,23)
    dust = g(716)
    gap = fade((abs(a)-.457)*27.)
    chamfer = fade((abs(a)-.403)*12.)
    chip = fade((drift+.38*adze+.23*fibre+.31*rings+.29*chamfer-.41)*2.9)
    foot = fade((y-.744+drift*.05)*5.)*fade((1.-y)*75) if door else 0.
    hand = fade(1.-np.hypot((x-.65)*4.6,(y-.512)*7.1)) if door else 0.
    lift = rng.uniform(-.002,.002,count).astype('f')[i]
    oxidised = lift*7200.+adze*5.2+drift*9.+dust*3.7+curl*32.-28.*knot
    fibre_value = fibre*11.-rings*16.-41.*split
    timber = shade(rgb((163,121,82)),oxidised+fibre_value)
    coating = shade(rgb((142,139,126)),oxidised+fibre_value*.7)
    body = mix(coating,timber,fade(chip+hand*.92+foot*.28))
    if door:
        body = mix(body,rgb((64,62,51)),.21*foot)
    body *= (1.-.26*chamfer-.66*gap)[...,None]
    h = (.00054*fibre+.00055*adze+.0009*drift+.0019*curl-
         .00074*rings-.0034*split-.004*knot-.009*gap-.0043*chamfer+
         lift-.0011*chip)
    ao = 102.*gap+12.*chamfer+27.*split+12.*knot
    rough = .685+.06*fibre+.093*chip+.041*adze-.29*hand-.092*foot
    iron = None
    if door:
        # Planks finish against a rebate. Do not paint the moving knocker.
        margin = np.minimum((.5-abs(x-.5))*width,(.5-abs(y-.5))*height)
        bevel = fade((.023-margin)*55)
        recess = line(margin-.041,.0047,.0028)
        nails = np.hypot(a*width/count,(abs(y-.487)-.387)*height)
        iron = line(nails,.013,.0025)
        head = np.sqrt(np.maximum(.013**2-nails*nails,0.))
        stain = fade((.061-nails)*23.)
        carving = 0.
        if key=='Door':
            # A worn chip-carved rosette cut across the dry joints.
            u = (x-.5)*width+.00054*fibre
            v = (y-.353)*height+.00054*drift
            r = np.hypot(u,v)
            theta = np.arctan2(v,u)
            petals = .14*np.cos(theta*4)
            rim = line(r-.204,.0045)+line(r-.189,.0037)
            carving = np.maximum(line(r-abs(petals),.006),rim)
            carving += line(r-.041,.006)
            carving = np.minimum(carving,1.)*fade(1.3-.67*chip)
        h += .46*head-.006*recess-.0035*carving-.007*bevel
        body = shade(body, -26.*recess-34.*carving+11.*stain-33.*bevel)
        body = mix(body,rgb((81,67,53)),iron)
        ao += 40.*recess+27.*carving+32.*bevel
        rough -= .23*iron
    return finish(body,h,rough,ao,(width,height),iron)


def screen(n):
    """Four light-tight window insets. The near wood lattice is cut in
    relief, the much darker fabric, recess or slats behind catch little sky.
    """
    rng = np.random.default_rng(seedfor('FH screened windows'))
    x,y,g = _field(rng,n)
    sx = (x>.5).astype('i')
    sy = (y>.5).astype('i')
    split = sx+2*sy
    x,y = fract(x*2),fract(y*2)
    rough = g(460,85)*.61+g(820)*.5
    coat = .49*g(93,13)+.39*g(43,11)+.29*g(16)
    u = x+.0017*g(12,9)+.00061*rough
    v = y+.0013*g(18,9)+.00054*rough
    edge = np.minimum(np.minimum(x,1.-x),np.minimum(y,1.-y)*1.22)
    rim = fade((.097-edge)*250.)
    step = line(edge-.055,.006,.003)
    mull = line(u-.5,.023,.004)
    head = line(v-.285,.021,.004)
    rods = np.maximum(mull,head)
    # Keep a fragment of curtain behind some divisions. No emissive
    # material so that a quiet shutter remains dark after curfew.
    ground = shade(rgb((31,28,25)),5.*coat+2.8*rough)
    pleat = np.sin(u*38.+g(8,3)*1.04)+.33*np.sin(u*81.)
    linen = shade(rgb((111,86,61)),pleat*19.+8.*coat+5.*rough)
    open_part = np.where(split==1,fade((.38-u+.134*v)*24.),
                         np.where(split==2,.64,.0))
    back = mix(ground,linen,open_part)
    a = line(fract((u+v*1.22)*5.)-.5,.052,.023)
    b = line(fract((u-v*1.22)*5.)-.5,.052,.023)
    willow = line(fract(v*17.+.14*u+.068*coat)-.5,.19,.112)
    cross = np.maximum(a,b)
    lattice = np.where(split==3,willow,np.where((split==1)&(v>.27),0.,cross))
    # Shadows fall within the rebate, equally on all four sides.
    socket = fade((.223-edge)*8.)
    divider = np.maximum(rim,rods)
    bar = np.maximum(divider,lattice)
    timber = shade(rgb((121,88,59)),12.*coat+9.*rough-23.*step)
    body = mix(back,timber*(.72+.28*divider[...,None]),bar)
    body = shade(body,-10.*socket+rough*3.5)
    h = .006*lattice+.009*divider+.002*rim-.002*step+.00035*rough
    return finish(body,h,.71+.051*rough,69.*socket+65.*(1.-bar)+24.*step,(2.,2.44))


def sail(n):
    """Woven awning with hand-dyed warp stripes and an embroidered
    stepped cross-weave at the loose edge. One repeat spans two folds.
    """
    rng = np.random.default_rng(seedfor('FH woven valance'))
    x,y,g = _field(rng,n)
    u = x+.00184*g(5)+.00071*g(31)
    v = y+.00151*g(7)+.00059*g(22)
    ribs = .49*g(196,8)+.52*g(12,225)+.37*g(87,88)
    fibres = .41*g(389,211)+.56*g(219,487)+.36*g(810)
    grain = .49*g(5)+.31*g(18)+.41*g(39)
    warp = np.cos(u*2*pi*191.)
    weft = np.cos(v*2*pi*276.)
    lift = np.sin(2*pi*(u*95.+v*138.))
    weave = .52*(warp+weft)+.29*lift
    wear = fade(.44*grain+.49*ribs+.27*fibres-.23)
    mid = abs(u-.5)
    stripe = line(mid-.374,.020)+line(mid-.318,.009)+line(mid-.5,.028)
    broad = line(mid,.213,.005)
    hem = line(abs(v-.894)-.079,.011)+line(abs(v-.894)-.058,.006)
    lozenge = abs(fract(u*6)-.5)*.129+abs(v-.894)
    star = line(lozenge-.042,.009)+line(lozenge,.012)
    braid = np.maximum(hem,star)
    fold = fade((v-.793)*150.)
    bed = mix(rgb((239,224,193)),rgb((156,172,171)),broad*.56)
    bed = mix(bed,rgb((104,106,108)),stripe*(1.-fold))
    bed = mix(bed,rgb((205,192,177)),fold)
    bed = mix(bed,rgb((95,78,70)),braid*(1.-wear*.46))
    value = 8.*weave+4.*fibres+6.*ribs+7.*grain+11.*wear
    body = shade(bed,value)
    h = .00039*weave+.00025*fibres+.00023*ribs+.0007*braid+.00047*stripe
    return finish(body,h,.81+.044*wear+.032*ribs-.085*braid,
                  7.*(1.-weave),(1.388,1.12))


def make(key,n):
    if key in WASH:
        return plaster(key,n)
    if key in ('Bond','Rake','Ashlar'):
        return masonry(key,n)
    if key=='Kiln':
        return clay(n)
    if key in ('Door','DoorPlain','Shutters'):
        return boards(key,n)
    if key=='Screen':
        return screen(n)
    if key=='Valance':
        return sail(n)
    raise ValueError(key)

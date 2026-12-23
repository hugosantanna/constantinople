"""The foot of the oven in the Bakery on the Mese, Constantinople about 1150, after
years of work: the stone front under the hearth, the shelf before the mouth with
its edge, the small arch over the firewood and the red brick down to the floor.

The contributor's decision of 22 December 2026: the foot is to look as old as the
chimney above it (mese_soot.py). What ages a foot is not smoke, which rises, but
(observation of old ovens and hearths in general, no source for this building:
grade D):
- ash and embers that are raked out over the shelf: a scorched, sooty band before
  the mouth, single burns, grey dust in every hollow and along the foot of the wall;
- hands, aprons and the pole of the peel on the shelf's edge: dark and greasy, its
  arris rubbed;
- water from the wet swab that seeps through the joints of the shelf and runs down;
- feet, brooms and damp at the floor: a dark, uneven border with a faint tide line;
- the reach for the firewood: the stone beside the opening is rubbed dark.
So the foot is grey and dull where the chimney is black, and dirtiest at the
shelf's edge, under the mouth and near the floor.

As on the oven's front, vertex colour cannot draw this (a stone here is one flat
face of a metre), so front and shelf have a picture of their own that does not
repeat: every stain has its place. Both are laid out in metres of the oven: the
front seen from before, the shelf unrolled over its front edge. The brick of the
sides and of the small arch takes the finishes of the oven's front and of its
arch (mese_soot), so foot and chimney are one brickwork.

Colour and picture only: nothing here moves a vertex or draws from the generator
of a piece. The shelf's top is where the oven hand's peel slides.
"""
from mason import *
from finishes import writeimage
from bread import OVEN
import mese_soot as old
import cv2

TEX=TEXTURES
_save=writeimage
# The bake paints a picture only where no file of its name exists: a changed recipe
# needs a new letter here. (The noise keeps the seed of the first one.)
FRONT,SHELF='MeseOvenFootD','MeseOvenShelfD'
SPAN=(3.84,.96)        # metres to a repeat of both pictures, a little more than the foot is wide and high
SIZE=(1024,4096)       # texels: .94 mm
PIGMENT=.5             # the maps are lighter than the stone by this and by the vertex colour: 8 bits are few in the dark
TONE=.6                # vertex value of the stone (as in box(c=...))
LOW=OVEN[2]            # the floor lies this far below the hearth, from which the smoke field counts
FACE=.2565             # front of the stone below the shelf, oven frame
LEDGE=.5355            # front of the slab under the shelf
EDGE,BACK,TOP=.528,-.094,-.004        # the shelf (mese_bakery.sill)


# ------------------------------------------------------------ pictures
_st=old._st
def _along(a,n,o):
    """Cubic interpolation of a ring of values (first axis) at n places. (cv2.remap
    rounds places to 1/32 of a cell, which draws straight steps into broad clouds; a
    matrix product would depend on the number of processor threads.)"""
    m=len(a);p=(np.arange(n)+.5)/n*m+o;i=np.floor(p).astype(int);f=p-i;r=np.zeros((n,a.shape[1]),'f')
    for d,v in ((-1,-.5*f+f*f-.5*f**3),(0,1.-2.5*f*f+1.5*f**3),(1,.5*f+2.*f*f-1.5*f**3),(2,-.5*f*f+.5*f**3)):r+=v.astype('f')[:,None]*a[(i+d)%m]
    return r
def _grains(key):
    """Tileable noise of unit spread on the foot's pictures: g(size) or g(along,
    across) in metres."""
    rng=np.random.default_rng(seedfor(key));h,w=SIZE;n=[0]
    def g(along,across=None):
        n[0]+=1;c,r=max(2,round(SPAN[0]/along)),max(2,round(SPAN[1]/(across or along)))
        a=_along(_along(rng.standard_normal((r,c),dtype='f'),h,(n[0]*.359)%1).T,w,(n[0]*.613)%1).T
        return (a-a.mean())/max(float(a.std()),.01)
    return rng,g
def _places():
    """x from the oven's axis and height in the picture (0 at its lower edge) of every texel."""
    h,w=SIZE
    return np.broadcast_to(((np.arange(w,dtype='f')+.5)/w-.5)[None,:]*SPAN[0],SIZE),np.broadcast_to((1.-(np.arange(h,dtype='f')+.5)/h)[:,None]*SPAN[1],SIZE)
def _picture(name,x,z,metres,turn=0.):
    """A tiling picture of the project, in linear light, at places x, z of a stone."""
    from PIL import Image
    im=old._lin(np.asarray(Image.open(TEXTURES/(name+'_C.png')).convert('RGB'),'f'));n=im.shape[0];c,s=cos(turn),sin(turn)
    return cv2.remap(im,((x*c+z*s)/metres%1.)*n-.5,((-z*c+x*s)/metres%1.)*n-.5,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
def _over(a,b,k):return a+(np.asarray(b,'f')-a)*np.clip(k,0.,1.)[...,None]
def _any(*v):
    r=1.
    for s in v:r=r*(1.-np.clip(s,0.,1.))
    return 1.-r
def _strokes(rng,n,xs,zs,slope,lengths,widths,z0=0.):
    """Marks of iron, wood and broom: n thin strokes that start in the field xs, zs,
    0 to 1, lost and found along their length."""
    h,w=SIZE;m=np.zeros(SIZE,'f')
    for _ in range(n):
        x,z=rng.uniform(*xs),rng.uniform(*zs)+z0;a=rng.uniform(*slope);l=rng.uniform(*lengths);b=rng.uniform(-.25,.25)*l
        P=np.array([(x+cos(a)*l*q+b*sin(a)*q*(1.-q),z+sin(a)*l*q+b*cos(a)*q*(1.-q)) for q in np.linspace(0.,1.,14)])
        s=np.zeros(SIZE,'u1');v=np.stack([(P[:,0]/SPAN[0]+.5)*w,(1.-P[:,1]/SPAN[1])*h],1)
        cv2.polylines(s,[np.round(v*16).astype('i4')],False,int(rng.uniform(110,255)),max(1,round(rng.uniform(*widths)/SPAN[0]*w)),cv2.LINE_AA,4);m=np.maximum(m,s/255.)
    return cv2.GaussianBlur(m,(0,0),1.1)
def _pack(key,albedo,height,rough,cavity,tone=TONE):
    from house_craft import finish as pack
    im=pack(old._enc(albedo/(PIGMENT*tone**(1./2.2))),height,rough,cavity,SPAN)
    for q,a in zip(('_C.png','_N.png','_M.png'),im):_save(TEX/(key+q),a)
SOOT=(.0165,.0145,.0125);DAMP=(.040,.033,.024);ASH=(.235,.225,.205);GREASE=(.034,.028,.021)
# The stones of the front: x0, x1, z0, z1, tone. Reused blocks in two courses on
# each side, and the slab that carries the shelf in three lengths.
STONES=((-1.95,-1.13,.43,.754,.92),(-1.13,-.70,.43,.754,1.08),(-1.95,-1.42,.0,.43,1.05),(-1.42,-.70,.0,.43,.86),
        (.70,1.34,.446,.754,.96),(1.34,1.95,.446,.754,1.1),(.70,1.02,.0,.446,1.02),(1.02,1.95,.0,.446,.9),(-.70,.70,.0,.754,.9),
        (-1.95,-.47,.754,.97,.97),(-.47,.985,.754,.97,1.04),(.985,1.95,.754,.97,.92))
# Water that has seeped through the shelf: x, top, length, width, strength.
SEEPS=((-1.555,.75,.40,.016,.5),(-1.31,.75,.55,.022,.75),(-1.02,.75,.62,.019,.85),(-.905,.75,.36,.013,.7),(.835,.75,.5,.018,.85),(.99,.75,.30,.014,.6),(1.21,.75,.58,.021,.7),(1.47,.75,.44,.015,.55))
def _runs(list_,x,z,wob,rag):
    r=0.*x
    for k,(a,t,l,w,s) in enumerate(list_):
        d=t-z;c=a+.012*np.sin(11.*z+2.1*k)+.005*np.sin(29.*z+1.3*k)+.004*wob;e=w*(.8+.35*np.sin(15.*z+k)+.25*rag)*(1.-.35*np.clip(d/l,0.,1.))
        r=np.maximum(r,s*np.exp(-((x-c)/np.maximum(.003,e))**2)*_st(d/.03+.35)*(1.-_st((d-.3*l)/(.7*l))))
    return r
def _front_maps(key):
    """The stone front from the floor to the shelf, and the edge of the slab."""
    if (TEX/(key+'_M.png')).exists():return
    rng,g=_grains('MeseOvenFootA');x,z=_places();ax=np.abs(x)
    broad,cloud,mott,fine,grit,sand=g(.6),g(.21),g(.07),g(.022),g(.006),rng.standard_normal(SIZE,dtype='f')
    # The stones, each cut from another place of the porous limestone the oven's
    # base has had since package 2a; joints pressed full and dirty, arrises worn.
    albedo=np.zeros((*SIZE,3),'f');d=np.full(SIZE,-1.,'f');tone=np.ones(SIZE,'f')
    wob=.0017*g(.13)+.0012*g(.034)+.0008*g(.012)+.0004*g(.005)
    for x0,x1,z0,z1,t in STONES:
        here=(x>=x0)&(x<x1)&(z>=z0)&(z<z1);ox,oz=rng.random(2);turn=float(rng.uniform(-.03,.03)) if z1<.9 else 0.
        albedo[here]=_picture('MeseLimestoneA',x+ox,z+oz,1.,turn)[here];tone[here]=t
        e=np.minimum(np.minimum(x-x0,x1-x),np.minimum(z-(z0 if z0>0. else -1.),(z1 if z1<.96 else 9.)-z));d=np.where(here,e,d)
    chip=np.clip(.8*g(.045)+.6*g(.015)+.35*g(.006)-1.2,0.,None);d=d-.0034-.0065*np.minimum(chip,1.3)+wob        # distance from the joint, chipped
    joint=1.-_st(d/.0026);worn=(1.-_st(d/.013))*(1.-joint)
    l=old._lum(albedo)[...,0];pore=np.clip((cv2.GaussianBlur(l,(0,0),5.)-l)/.09,0.,1.5)
    albedo=albedo*np.array([.605,.535,.427],'f')*tone[...,None]
    # Years of dust and hands: duller and greyer everywhere, in clouds.
    ledge=z>.754                          # the edge of the slab, 28 cm before the front
    veil=.54+.10*cloud+.07*mott+.04*fine
    c=_over(albedo,.44*old._lum(albedo)*np.array([1.12,.98,.78],'f'),veil+.10)
    # The floor: damp that rises, splashes and what the broom leaves, up to an uneven tide line.
    tide=.235+.055*g(.9,.96)+.026*g(.27,.96)+.012*g(.08,.96)
    damp=_st((tide-z)/.085+.5);foot=_st((.185+.02*cloud-z)/.09)
    spots=_st((.8*g(.0065)+.6*g(.016)+.3*grit-1.45-2.4*np.clip(z-.15,0.,1.))/.7)
    brush=_st((g(.24,.012)+.4*g(.09,.006)-.75)/1.2)*_st((.30-z)/.12)
    low=_any(.60*damp*(.8+.2*mott),.68*foot,.50*spots*(z<.6),.42*brush)
    mark=_strokes(rng,26,(-1.7,1.7),(.13,.52),(-.5,.5),(.04,.20),(.002,.005))+.7*_strokes(rng,14,(-1.7,1.7),(.12,.26),(-.12,.12),(.10,.34),(.004,.010))
    rim=np.exp(-((z-tide-.012)/.011)**2)*np.clip(.5+.5*cloud,0.,1.)*(1.-ledge)
    # Hands and logs beside the opening; the dusk under the shelf; seeping water.
    reach=np.exp(-(np.clip(ax-.785,0.,None)/(.15+.05*np.clip(cloud,-1.,1.)))**2)*_st((z-.2)/.16)*np.clip(.72+.24*mott+.15*fine,0.,1.)
    under=_st((z-.50-.05*cloud)/.27)*np.clip(.62+.2*g(.34,.1),0.,1.)
    seep=_runs(SEEPS,x,z,g(.09),g(.012))
    lean=np.exp(-((z-.47-.05*np.sin(3.1*x))/.13)**2)*np.clip(.35+.45*g(.33)+.2*mott,0.,1.)
    dirt=np.where(ledge,0.,_any(.62*reach,.42*under,.68*seep,.30*lean,.50*mark*np.clip(.6+.5*g(.012),0.,1.)))
    c=_over(c,DAMP,np.where(ledge,0.,.86*low));c=_over(c,SOOT,.88*dirt)
    c=c*(1.+.20*np.where(ledge,0.,rim)*(1.-dirt))[...,None]
    # The edge of the slab: ash and embers fall over it before the mouth, hands and
    # aprons grease it all along, water has left runs.
    mouth=np.exp(-(np.abs(x+.02)/(.74+.08*g(.5,.96)))**3.2);h=np.clip((z-.754)/.101,0.,1.)
    spill=mouth*np.clip(.60+.30*h+.2*g(.05,.3)+.16*mott,0.,1.)
    hands=np.clip(.44+.26*h+.17*g(.4,.5)+.12*mott+.07*fine,0.,1.);drip=_st((g(.021,.3)+.45*g(.008,.2)-.7)/1.3)
    e=_over(albedo*.70,GREASE,.82*hands);e=_over(e,SOOT,_any(.70*spill,.36*drip*(.5+.5*mouth)))
    c=np.where(ledge[...,None],e,c)
    # Joints and pores hold the most; the rubbed arrises a little less.
    ash=np.clip(.4+.4*g(.05)+.2*fine,0.,1.)
    c=_over(c,(.034,.029,.022),.94*joint);c=_over(c,(.128,.112,.086),.62*joint*_st((g(.09)+.4*g(.02)+.15*grit)/1.1))      # some of its lime is left
    c=_over(c,(.036,.031,.025),.34*(1.-_st((d-.002)/.018))*np.clip(.6+.4*mott,0.,1.))
    c=c*(1.+.22*worn*np.where(ledge,1.,.6)-.0*worn)[...,None];c=_over(c,(.026,.022,.018),.55*pore)
    c=c*(1.+.035*np.clip(grit,-2.,2.)+.025*np.clip(sand,-2.,2.))[...,None]
    height=.0011*cloud+.0006*mott+.00022*fine+.00011*grit+.00006*sand-.0010*pore-.0042*joint-.0016*(1.-_st(d/.012))-.0014*np.minimum(chip,1.5)*(d<.02)-.0005*np.where(ledge,0.,mark)
    rough=.90+.02*grit+.012*sand-.10*np.where(ledge,hands*(.5+.5*h),.8*reach)-.07*np.where(ledge,0.,damp)+.05*joint
    _pack(key,np.clip(c,.004,.9),height,rough,26.*joint+22.*pore)


# The shelf, unrolled: the height in its picture is the way from the front arris
# back over the top, and down the front edge, plus HEM.
HEM=.14
BLOCKS=((-1.95,-.927,.31,.87),(-.927,.643,.0,1.),(.643,1.95,.66,.92))      # x0, x1, place in the marble, tone
# Where single embers lay: x, way from the arris, half length and width, strength.
BURNS=((-.62,.485,.030,.021,.8),(-.27,.515,.042,.024,.9),(-.43,.425,.017,.013,.6),(.09,.47,.022,.030,.75),(.36,.50,.038,.022,.85),(.58,.455,.018,.024,.7),(.22,.405,.011,.012,.5),(-.10,.33,.010,.013,.45),(.70,.36,.012,.010,.5),(-.71,.38,.010,.014,.55))
def _shelf_maps(key):
    """Reused grey marble before the mouth, after years of ash and iron."""
    if (TEX/(key+'_M.png')).exists():return
    rng,g=_grains('MeseOvenShelfA');x,c_=_places();w=c_-HEM;ax=np.abs(x)
    broad,cloud,mott,fine,grit,sand=g(.55),g(.19),g(.06),g(.019),g(.0055),rng.standard_normal(SIZE,dtype='f')
    albedo=np.zeros((*SIZE,3),'f');gap=np.full(SIZE,9.,'f')
    for x0,x1,o,t in BLOCKS:
        here=(x>=x0)&(x<x1);p=_picture('ProconnesianCool',x+o+.02*cloud*.2,w*1.15+o*1.7+.05*x*(o-.4),1.55,.04*(o-.3));albedo[here]=t*p[here]
        gap=np.where(here,np.minimum(x-x0,x1-x),gap)
    l=old._lum(albedo);mean=float(l.mean());albedo=np.maximum(l+(albedo-l)*.35+.22*(l-mean),.3*mean)      # its veins stay, the blue goes
    albedo=.285*albedo*np.array([1.03,.985,.90],'f')
    top=_st((w+.004)/.012);edge=1.-top
    # Dust and grease in the grain of the stone, everywhere a little.
    c=_over(albedo,.36*old._lum(albedo)*np.array([1.08,.985,.86],'f'),.44+.12*cloud+.10*mott+.06*fine)
    # The way of the peel: rubbed, with long fine scratches; hands along the rim.
    track=np.exp(-(np.abs(x+.02)/.46)**3)*top
    xs=x+.016*g(.5,.96)+.10*(w-.3)*np.clip(g(.42,.96),-1.5,1.5)*.5;line=np.clip(cv2.remap(g(.0032,.40)*.6+g(.008,.7)*.5,(xs/SPAN[0]+.5)*SIZE[1]-.5,np.indices(SIZE,dtype='f')[0],cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP),-1.8,1.8)*np.clip(.35+.55*g(.13,.22),0.,1.2)
    score=_strokes(rng,34,(-.55,.52),(.05,.48),(1.35,1.80),(.05,.26),(.001,.0025),HEM)*top       # iron: thin and pale
    nick_=_strokes(rng,90,(-1.75,1.75),(.02,.50),(-.7,2.6),(.02,.13),(.0009,.0012),HEM)*top        # and years of small ones, every way
    c=c*(1.+track*(.08+.085*line)+.38*score+.20*nick_*np.clip(.5+.6*g(.1),0.,1.))[...,None]
    # Water from the swab has dried in dull patches.
    pool=g(.30)+.36*g(.095)+.13*g(.032);wet=(.6*_st((pool-.55)/.22)+.4*_st((pool-1.3)/.2))*top
    c=c*(1.-.15*wet)[...,None]
    # Ash: a thin grey film that thickens towards the mouth, drawn out by the rake,
    # and swept together along the foot of the wall and the jambs.
    lobe=.05*g(.5,.96)+.03*g(.17,.96);reach=.20+.24*(ax/.80)**2+lobe
    fan=_st((w-reach)/.27)*_st((.84-ax)/.09)
    film=np.clip(.40+.30*g(.05,.28)+.22*mott+.16*fine+.10*grit,0.,1.)
    def away(x0,x1,back):                                                      # distance from masonry that stands on the shelf
        return np.hypot(np.maximum(0.,np.maximum(x0-ax,ax-x1)),np.maximum(0.,back-w))
    wall=np.minimum(away(.795,1.0125,.248),away(1.0125,1.75,.396));drift=np.exp(-(wall/(.030+.012*np.clip(mott,-1.,1.)))**1.3)*top
    c=_over(c,ASH,.62*fan*film);c=_over(c,(.150,.143,.130),.30*_st((.13-wall)/.13)*film*top)
    # Scorched and sooty where the embers are drawn over the sill: black at the
    # tiles, brown where it thins out, never a line.
    tongue=.075+.030*g(.34,.96)+.022*g(.11,.96)+.012*g(.04,.96);deep=(w-(.622-tongue))
    burnt=_st((deep+.085+.022*mott+.014*fine)/.17)*_st((.93-ax)/.13);warm=_st((deep+.17+.03*cloud+.02*mott)/.22)*_st((.95-ax)/.16)
    c=_over(c,(.060,.047,.034),.50*warm);c=_over(c,SOOT,.92*burnt)
    dust=np.clip(.30+.22*g(.045,.13)+.20*g(.013,.035)+.14*g(.005)+.10*sand,0.,1.)*fan;c=_over(c,(.165,.156,.140),.42*dust*burnt)
    # Single embers have burnt spots into it.
    spot=np.zeros(SIZE,'f');halo=np.zeros(SIZE,'f')
    n1,n2,n3=g(.03),g(.03),g(.011)
    for a,b,r,q_,s in BURNS:
        q=np.hypot((x-a+.45*q_*n1)/q_,(w-b+.45*r*n2)/r)+.30*n3+.12*grit;spot=np.maximum(spot,s*(1.-_st((q-.15)/1.15)));halo=np.maximum(halo,s*np.exp(-(np.maximum(0.,q-.4)/1.3)**2))
    # Embers that were dragged on their way out left short sooty trails.
    trail=_strokes(rng,16,(-.62,.60),(.24,.46),(1.2,1.95),(.05,.17),(.006,.017),HEM);trail=cv2.GaussianBlur(trail,(0,0),4.)*np.clip(.55+.4*g(.02,.06)+.25*n3,0.,1.)*top
    c=_over(c,(.066,.052,.038),.36*_any(halo,.7*trail)*top);c=_over(c,SOOT,_any(.80*spot,.55*trail)*top)
    c=_over(c,(.022,.019,.016),(.82-.30*_st((ax-1.45)/.2))*drift)            # less at the ends, where the broom reaches
    # Crumbs of charcoal and flecks of ash lie about, most of them before the mouth.
    crumb=g(.0046);many=np.clip(.30+.9*_st((w-.02)/.4)*_st((1.05-ax)/.5)+.25*mott,0.,1.)*top
    c=_over(c,SOOT,.80*many*np.clip((crumb-2.2)*2.2,0.,1.));c=_over(c,(.27,.258,.238),.50*many*np.clip((-crumb-2.35)*2.,0.,1.))
    # A breath of flour where loaves are set down, wiped by the hand.
    meal=0.*x
    for a,b in ((-.66,-.16),(.0,.60),(.78,1.26)):
        u=np.clip((x-a)/(b-a),0.,1.);s=np.clip(np.sin(pi*u),0.,1.);meal=np.maximum(meal,s**.8*(1.-_st((w-.045-.035*s)/.10)))
    meal=meal*top*np.clip(.16+.26*g(.12,.05)+.16*g(.03,.014)+.13*g(.008)+.10*sand,0.,1.);c=_over(c,(.40,.38,.34),.50*meal)
    # The rim and the front edge: grease and soot from hands, aprons and the pole;
    # the arris itself rubbed paler, black below the mouth.
    mouth=np.exp(-(np.abs(x+.02)/.78)**3.2);h=np.clip(-w/.081,0.,1.)
    rimdirt=_any((1.-_st((w-.006)/(.055+.012*np.clip(cloud,-1.,1.))))*.42,edge*(.52+.14*g(.35,.5)+.10*mott+.14*h))
    c=_over(c,GREASE,rimdirt);drip=_st((g(.018,.25)+.45*g(.007,.2)-.55)/1.2)
    c=_over(c,SOOT,edge*_any(.38*mouth*np.clip(.6+.25*mott+.35*h,0.,1.),.20*drip*np.clip(.6+.4*mott,0.,1.)))
    rub=np.exp(-((w-.001)/.0048)**2)*np.clip(.5+.35*g(.12,.96)+.2*fine,0.,1.);c=_over(c,(.155,.145,.125),.50*rub)
    # Dirt in the joints between the three stones.
    seam=np.exp(-(gap/.011)**2);c=_over(c,(.022,.019,.016),.78*seam)
    pit=np.clip(g(.0065)-.35*sand-2.35,0.,1.);nick=np.clip(g(.034,.05)+.4*fine-1.75,0.,1.)*np.exp(-(w/.016)**2)
    c=_over(c,(.022,.019,.016),.6*pit);c=c*(1.+.045*np.clip(grit,-2.,2.)+.04*np.clip(sand,-2.,2.)+.03*np.clip(fine,-2.,2.)*top)[...,None]
    height=.0009*cloud+.00035*mott-.0011*track+.00007*line*track-.00025*score+.00009*fine+.00004*grit-.0006*pit-.0016*spot*top-.0016*nick-.0004*seam+.0004*fan*film-.00012*nick_+.0008*many*np.clip((np.abs(crumb)-2.25)*2.,0.,1.)
    rough=.80+.10*np.clip(fan*film+drift+.8*burnt,0.,1.)+.03*grit-.09*track*(1.-burnt)-.16*rimdirt+.08*meal
    _pack(key,np.clip(c,.004,.9),height,rough,18.*pit+10.*seam)
def materials():
    """Register the finishes before any geometry uses them (after mese_shell has
    made the limestone). The names are new; no existing recipe is redefined."""
    if 'MeseOvenFoot' in surfaces:return
    _front_maps(FRONT);_shelf_maps(SHELF)
    # Lighter or darker as a whole: these three numbers (.5; .6 is a fifth lighter). No
    # picture has to be painted again for it. The shelf is a shade greyer than its
    # picture (seen in the game): brown in the light of the fire it looked like a board.
    for name,key,tint in (('MeseOvenFoot',FRONT,(1.,1.,1.)),('MeseOvenShelf',SHELF,(.92,1.,1.10))):
        finish(name,[round(PIGMENT*v,4) for v in tint],1.,1.,SPAN,colorMap=key+'_C',normalMap=key+'_N',armMap=key+'_M')


# ------------------------------------------------------------ how it lies on the oven
def front_uv(x,y,z,axis,face):
    """Place in the front's picture of a point of a block (oven frame, z from the
    floor): seen from before; its ends (axis 0) are unrolled round the corner, and
    the ledge that the slab leaves beside the oven (axis 2) runs on from there."""
    if axis==2:return (1.742+face-y)/SPAN[0]+.5,-(.869+(1.728-x)*10./9.)/SPAN[1]
    return (x+copysign(face-y,x) if axis==0 else x)/SPAN[0]+.5,-z/SPAN[1]
def shelf_uv(x,y,z,out=(0.,0.)):
    """The same for the shelf (z from the hearth): the top, and its edges folded
    up beside it; out is the direction in which an edge looks."""
    return (x+out[0]*(TOP-z))/SPAN[0]+.5,-(EDGE-y-out[1]*(TOP-z)+HEM)/SPAN[1]
class Placed(old.Smoked):
    """A box of the foot that takes its colour and its place in the front's
    picture from where each corner stands. It shares the piece's generator."""
    def __init__(self,f,tone,face):super().__init__(f,tone);self._face=face
    def face(self,mat,pts,uv=None,n=None,color=None,detail=None,rev=False):
        f=self._f;P=[]
        for p in pts:
            dx,dy=p[0]-f.x,p[1]-f.y;P.append(((dx*f.c+dy*f.s)/f.k**2,(-dx*f.s+dy*f.c)/f.k**2,(p[2]-f.z)/f.k))
        q=[abs(k) for k in cross(minus(P[1],P[0]),minus(P[2],P[0]))]
        axis=0 if q[0]>1.05*q[1] else 2 if q[2]>1.05*q[1] else 1
        self._m.face(mat,pts,[front_uv(*p,axis,self._face) for p in P],n,[self._tone(*p) for p in P],detail,rev)
def placed(f,tone=None,face=FACE):
    """Frame f (oven frame, z from the floor) for a stone of the front."""
    return f.sub(mesh=Placed(f,tone or (lambda x,y,z:old.fired(TONE,0.)),face))


# ------------------------------------------------------------ brick and rubble of the foot
def smoke(x,z):
    """What the foot's brick carries, 0 to 1, z from the floor: the thin film of the
    oven's front (mese_soot.smoke), more under the mouth, and the dirt of the floor."""
    return min(.93,1.-(1.-.50*old.on(x,z-LOW))*(1.-.26*exp(-(abs(x)/.62)**4)*float(_st((z-.30)/.3)))*(1.-.34*float(_st((.36-z)/.26))))
def arch(kind,tone):
    """Colour of a brick of the small arch: the old brick of the arch above it, but
    smoke rises, so it carries less; each took dirt and heat its own way; darker
    inwards, where nobody wipes."""
    c,ks,_=old.brick(tone);c=min(1.,1.42*c)
    return lambda x,y,z:old.fired(c,min(.93,.55*ks*smoke(x,z)+.30*float(_st((.22-y)/.12))),.35)
def arch_bed(x,y,z):
    """Its mortar: dark, no longer white."""
    return old.fired(.62,min(.93,.03+.55*smoke(x,z)+.30*float(_st((.22-y)/.12))))
def side(x,y,z):
    """The brick of the foot's sides, laid in the front's map like the sides above
    the shelf (mese_soot.flank): as dark as those, darker at the floor and under
    the slab; the inner sides, in the store, darken inwards."""
    if abs(x)<1.:return old.fired(1.,min(.93,.03+.52*float(_st((.17-y)/1.3))),.12)
    k=(.80 if x>0. else .92)+.12*float(_st((.08-y)/1.2))
    return old.fired(k**2.2,.30*float(_st((.42-z)/.34))+.14*float(_st((z-.55)/.25)))
class Sides(old.Smoked):
    """The brick of the foot's sides, moved up in the front's picture. The picture
    starts at height 0 of the world and the shop's floor lies .40 below that: the
    lower courses showed its other end, the black top of the chimney, cut off
    along one course (seen in the game, MeseWares/Grain)."""
    def face(self,mat,pts,uv=None,n=None,color=None,detail=None,rev=False):
        T=self._m.T;k=len(T);super().face(mat,pts,uv,n,color,detail,rev)
        for i,p in enumerate(pts,k):
            if abs(T[i][1]*old.TILE+p[2])<1e-4:T[i]=(T[i][0],T[i][1]-LIFT/old.TILE)
LIFT=.4346             # five courses of the picture, so that no joint comes to lie elsewhere than above the shelf
def sides(f):
    """Frame f (oven frame, z from the floor) for the brick of the foot's sides."""
    return f.sub(mesh=Sides(f,side,old.FLANK))
def rubble(x,y,z):
    """The low plinth and the filling round the small arch: trodden and swept
    against, darkest at the floor and in the mouth of the store."""
    return old.fired(.30,min(.93,.10+.42*float(_st((.10-z)/.12))+.45*float(_st((.18-y)/.4))),.1)

"""Small things close up in the Bakery on the Mese, Constantinople about 1150
(final round): the crumb of the broken loaf, the dough scraper, the scoop in the
open flour sacks, a slipped bowl and a crock tied with cloth on the wall shelf.

We know of no medieval dough scraper or flour scoop; both forms are ours, simple
ones that need no later technique (D): a short, broad iron blade on a tang in a
wooden grip, in line with it, and a scoop hollowed from one piece of wood. The
bowl takes its red clay and grey-cream slip from a bowl of the 11th to 13th
century (Met 466278: B for such a bowl, C for a shop's shelf); its plain form and
the bare clay outside are ours (D).

Every mesh here is new, every finish and picture has a new name. Nothing draws
from another part's random generator. No collision.
"""
from mason import *
from finishes import clone,norm
from mese_bakery import quad,quad_poly,rgba,_s
import mese_bread as mb
from mese_bread import lay,dye,cloud,smooth,_sm,_turn
from mese_shell import _field

CRUMB='MeseCrumbWarm'


# ---------------------------------------------------- the broken loaf's crumb
def _crumb_maps(key):
    """Crumb of fine wheat bread, .16 m tile: warm cream, with the round holes of
    a leavened dough, each a little browner inside, not dark; relief carries them.
    The loaf lies in the blue light of the street, which takes the warmth out of it,
    so the pigment is warmer than it looks."""
    if mb._have(key):return
    n=1024;rng=np.random.default_rng(seedfor(key))
    hole=sum(k*np.clip(_field(n,rng,r)-c,0.,1.2) for r,c,k in ((5.,1.50,1.),(10.,1.60,1.),(19.,1.80,1.15)))
    mid=_field(n,rng,60.);fine=_field(n,rng,2.4);thread=_field(n,rng,3.,14.,.6)
    v=1.+.022*mid+.020*fine+.014*thread;h=np.clip(hole,0.,1.5)
    c=np.array([250.,194.,128.])*v[...,None]*np.dstack([1.-.075*h,1.-.115*h,1.-.170*h])
    mb._save(mb.TEX/(key+'_C.png'),np.clip(c,0,255));mb._save(mb.TEX/(key+'_N.png'),norm(.7*mid+.30*fine+.22*thread-3.4*hole,.85))
    mb._save(mb.TEX/(key+'_M.png'),np.dstack([np.clip(1.-.22*h,.4,1),.95+0*v,0*v])*255.)
def crumb():
    """Registers the finish before mese_bread.broken_mesh uses it."""
    if CRUMB in surfaces:return
    _crumb_maps('MeseCrumbC');finish(CRUMB,[1.,1.,1.],1.,0.,(.16,.16),colorMap='MeseCrumbC_C',normalMap='MeseCrumbC_N',armMap='MeseCrumbC_M')


# ------------------------------------------------------ bands of the shop's linen
def _band_maps(key,dye_,bands):
    """The plain linen of package 3a with a broad and a narrow band woven in by
    hand: their edges wander from weft to weft, the colour took unevenly. (The
    three even stripes it had before were those of a kitchen towel of today.)"""
    if mb._have(key,'C'):return
    import cv2
    c=cv2.cvtColor(cv2.imread(str(mb.TEX/'MeseLinenPlainA_C.png')),cv2.COLOR_BGR2RGB).astype('f4');n=c.shape[0];rng=np.random.default_rng(seedfor(key))
    v=(np.arange(n)[:,None]+.5)/n;wob=_field(n,rng,240.,3.);sag=_field(n,rng,320.,10.);fade=_field(n,rng,3.,70.);yarn=_field(n,rng,420.,2.2);lum=c.mean(2)/c.mean()
    on=np.zeros((n,n),'f4')
    for at,w in bands:on=np.maximum(on,.5*(1.+np.tanh((w*(1.+.022*wob)+.00022*fade-np.abs(v-at-.0008*sag))/.0007)))
    on=(on*np.clip(.90+.045*yarn+.03*fade,0.,1.))[...,None];col=np.array(dye_)*(lum*(1.+.075*fade+.085*yarn))[...,None]
    mb._save(mb.TEX/(key+'_C.png'),c*(1.-on)+col*on)
def linen():
    """The two banded cloths' pictures (their relief is the shared one)."""
    _band_maps('MeseLinenRedB',mb.MADDER,((.080,.0145),(.1165,.0030)));_band_maps('MeseLinenBlueB',mb.WOAD,((.072,.0105),(.1010,.0026)))


# ---------------------------------------------------------- the dough scraper
def scraper(f):
    """A baker's scraper lying on the board of frame f: blade towards +x, a broad,
    short piece of iron with rounded corners and a worn, uneven edge, hammered out
    into a tang that is driven into a plain whittled grip. It rests on the blade's
    edge and on the butt of the grip. (The first version, a slim flared blade with
    a ferrule and a turned handle, looked like a painter's filling knife of today.
    No find is known; the form is ours, D.)"""
    from mese_wares import tube
    rng=random.Random(seedfor('MeseScraper'));T=.0016
    # Half width of the blade from the tang (0) to the edge (1), and its height.
    half=lambda s:.0058+.0345*_s(s/.42)+.0035*s;lift=lambda s:.0009+.0126*(1.-s)**1.5
    ss=np.linspace(0,1,15);qq=np.sin(.5*pi*np.linspace(-1,1,17));X0,L=.012,.076
    edge=lambda q,s:(.0035*(1.-q*q)-.0135*abs(q)**7+.0009*sin(9.*q+1.))*s-.0021*exp(-((q-.42)/.13)**2)*s**4-.0012*exp(-((q+.30)/.09)**2)*s**4      # rounded corners, a worn and nicked edge
    G=np.array([[(X0+L*s+edge(q,s),q*half(s),lift(s)+T+.0010*q*q*s) for q in qq] for s in ss])
    tone=np.array([[(.50+.12*cloud(3.*s,3.*q+2.,.5,3)+.28*_s((s-.86)/.12)-.12*(1.-s)) for q in qq] for s in ss])
    # Dried dough and meal cling to the flat.
    meal=np.array([[.55*_s((cloud(5.*s+1.,2.2*q+4.,.62,5)-.50)/.25)*(1.-_s((s-.80)/.12))*_s(s/.25) for q in qq] for s in ss])[...,None]
    C=np.stack([tone,.98*tone,.96*tone],-1)*(1.-meal)+np.array([.95,.90,.82])*meal
    U=np.stack([G[...,0]/.45,G[...,1]/.45],-1);lay(f,'Iron',G,U,dye(np.clip(C,0,1)),toward=(0.,0.,1.))
    B=G-[0.,0.,T];lay(f,'Iron',B,U,dye(.35+0*C),toward=(0.,0.,-1.))
    for row,low in ((G[:,0],B[:,0]),(G[:,-1],B[:,-1]),(G[-1],B[-1]),(G[0],B[0])):
        for i in range(len(row)-1):
            m=.5*(row[i]+row[i+1]);quad(f,'Iron',[tuple(row[i]),tuple(row[i+1]),tuple(low[i+1]),tuple(low[i])],rgba(.62,.61,.60),(m[0]-X0-.5*L,2.*m[1],0.))
    # The tang, then the grip: a whittled stick, eight-sided, thicker to the butt, worn dark by the hand.
    f.rod('Iron',(.016,0.,lift(0.)+.0008),(-.010,0.,.0136),.0048,c=.42,n=8)
    k=np.linspace(0,1,12);x=-.0045-.096*k;r=np.interp(k,(0.,.06,.40,.85,.97,1.),(.0088,.0112,.0122,.0139,.0134,.0112))
    tube(f,'MeseOak',np.stack([x,.0022*np.sin(2.6*k+.3)-.0006,.0137+.0002*k],-1),r,np.array([.58+.14*cloud(9.*v,1.,.9,2)-.12*exp(-((v-.5)/.3)**2) for v in k]),8)


# ------------------------------------------------- the scoop in the flour sack
def shell(p,mat,prof,ax,ay,colour,n=44,fine=4):
    """A thin oval vessel from a profile (height, share of the half widths ax and
    ay) that runs from the foot's middle up outside, over the rim and down inside."""
    from scipy.interpolate import PchipInterpolator
    q=PchipInterpolator(np.arange(len(prof)),prof,axis=0)(np.linspace(0,len(prof)-1,(len(prof)-1)*fine+1));z,r=q[:,0],np.maximum(0.,q[:,1]);k=int(np.argmax(z));a=tau*np.arange(n)/n
    G=np.stack([ax*r[:,None]*np.cos(a),ay*r[:,None]*np.sin(a),np.repeat(z[:,None],n,1)],-1);N=smooth(G,True);out=(np.arange(len(z))<=k)[:,None]
    want=np.stack([np.cos(a),np.sin(a),0*a],-1)[None]*np.where(out,1.,-1.)[...,None]+np.array([0.,0.,1.])*np.where(out,-.3,1.)[...,None]
    if np.sum(N[2:-2]*want[2:-2])<0:N=-N
    N[0]=(0,0,-1.);N[-1]=(0,0,1.)
    C=np.array([[colour(*G[i,j],i<=k) for j in range(n)] for i in range(len(z))]);mu,mv=matfactors(mat);W=np.stack([G[...,1]/mu+.3,(G[...,0]+.6*G[...,2])/mv+.1],-1)
    lay(p,mat,G,np.concatenate([W,W[:,:1]],1),dye(np.clip(C,0,1)),wrap=True,toward=want,N=N)
def scoop(p):
    """A hand scoop hollowed from one piece of wood, left in the open sack's
    flour: the bowl sunk to a third of its height, a little flour in it, the short
    handle towards the rim. p is the sack's own frame; the flour is
    mese_wares.sack_meal (its top about .60 high there). Seen in the game: steeper,
    deeper and full to the brim only a wooden C was left of it."""
    from mese_wares import tube,_Turned
    at=(.040,-.032,.5985);turn=radians(-57.);lean=radians(8.);o=np.array(at)
    # The handle rises towards the sack's rim: the bowl leans the other way.
    f=p.sub(mesh=_Turned(p.mesh,_turn(turn,lean,turn+pi),o)).sub(*at)
    A,B,H=.060,.047,.040
    def wood(x,y,z,outer):
        k=.80+.22*(cloud(2.*x+3.,2.*y,.05,3)-.5)-(0. if outer else .16*_s((H-z)/H))
        dust=.45*_s((.022-z)/.012) if outer else .75*_s((.034-z)/.016);c=np.array([k,.95*k,.87*k]);return c*(1.-dust)+np.array([.97,.93,.85])*dust
    shell(f,'MeseOak',[(-.0005,0.),(-.0005,.34),(.0035,.56),(.012,.80),(.026,.96),(H-.0012,1.),(H,.965),(H-.0012,.925),(.026,.87),(.014,.70),(.0085,.42),(.0075,0.)],A,B,wood)
    # Flour lying in it, level with the world, not with the scoop.
    n=36;a=tau*np.arange(n)/n;t=np.linspace(0,1,8)[:,None];X,Y=t*A*.86*np.cos(a),t*B*.86*np.sin(a)
    Z=.0135-tan(lean)*.80*X+.0065*(1.-t**2)+np.array([[.006*(cloud(4.*u+2.,4.*v,.09,4)-.5) for u,v in zip(*q)] for q in zip(X,Y)])
    G=np.stack([X,Y,Z],-1);N=smooth(G,True);N=N if N[1:,:,2].sum()>0 else -N;N[0]=(0,0,1.);v=.95-.14*t**6+0*X;lay(f,'MeseMeal',G,np.concatenate([G,G[:,:1]],1)[...,:2]/.2+.4,dye(np.stack([v,.99*v,.97*v],-1)),wrap=True,N=N)
    # Handle, one piece with the bowl: from its wall outwards, thickest at the end.
    k=np.linspace(0,1,10);x=A*.93+.105*k;r=np.interp(k,(0.,.12,.5,.88,1.),(.0125,.0100,.0098,.0122,.0085))
    tube(f,'MeseOak',np.stack([x,.0015*np.sin(4.*k),.0285+.010*k**1.4],-1),r,np.array([.74-.12*exp(-((v-.6)/.3)**2) for v in k]),12,squash=.86)


# ------------------------------------------------------------ the wall shelf
BOWL=[(0,0.),(0,.042),(.006,.047),(.008,.043),(.010,.046),(.026,.082),(.044,.103),(.056,.110),(.0605,.1115),(.0635,.109),(.0620,.1055),(.050,.0975),(.030,.076),(.016,.045),(.012,0.)]
def materials():
    """Finishes of the shelf's two new things, on clay and linen the shop has."""
    if 'MeseSlip' in surfaces:return
    clone('MeseSlip','MeseClayRed',[.93,.86,.70],rough=.70)      # grey-cream slip under a thin clear glaze, worn
    clone('MeseClayBrick','MeseClayRed',[.62,.29,.19])            # the bare clay outside, a dull brick red
def meshes():
    """MeseSlipBowl in place of the shared DishWhorl; MeseCrockTied, the smaller
    crock with a cloth over its mouth in place of the second wooden lid."""
    materials()
    from scipy.interpolate import PchipInterpolator
    from mese_wares import pot,tube
    p=Frame(Piece('MeseSlipBowl',df=False));n=60;a=tau*np.arange(n)/n
    q=PchipInterpolator(np.arange(len(BOWL)),BOWL,axis=0)(np.linspace(0,len(BOWL)-1,(len(BOWL)-1)*4+1));k=int(np.argmax(q[:,0]))
    G=np.stack([q[:,1][:,None]*(1.+.006*np.sin(2*a+.4))*np.cos(a),q[:,1][:,None]*(1.+.006*np.sin(2*a+.4))*np.sin(a),np.repeat(q[:,0][:,None],n,1)],-1);N=smooth(G,True)
    out=np.arange(len(q))<=k;want=np.stack([np.cos(a),np.sin(a),0*a],-1)[None]*np.where(out,1.,-1.)[:,None,None]+np.array([0,0,1.])*np.where(out,-.3,1.)[:,None,None]
    if np.sum(N[2:-2]*want[2:-2])<0:N=-N
    N[0]=(0,0,-1.);N[-1]=(0,0,1.);L=np.r_[0.,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]
    # The slip runs over the rim and ends outside in an uneven edge.
    lap=k-3;spot=np.array([[cloud(.11*cos(t)+2.,.11*sin(t)+z,.05,3)-.5 for t in a] for z in q[:,0]])
    for i0,i1,mat,c in ((0,lap,'MeseClayBrick',.90),(lap,len(q)-1,'MeseSlip',.96)):
        i=slice(i0,i1+1);v=c*(1.+.16*spot[i])*np.where(out[i],1.-.30*np.exp(-q[i,0]/.012),.62+.38*_sm(q[i,0]/.05))[:,None]
        W=np.stack(np.broadcast_arrays(np.arange(n+1)[None,:]/n*1.4,-L[i][:,None]/.5),-1);lay(p,mat,G[i],W,dye(np.clip(np.stack([v,.99*v,.96*v],-1),0,1)),wrap=True,toward=want[i],N=N[i])
    p.mesh.save(False)
    p=Frame(Piece('MeseCrockTied',df=False));pick=random.Random(seedfor('MeseCrockTied'))
    pot(p,'MeseClayBuff',[(0,0.),(0,.060),(.006,.068),(.05,.084),(.11,.086),(.15,.072),(.166,.068),(.172,.072),(.176,.068),(.172,.060),(.14,.066)],'CrockTied',44,ribs=((.04,.14,.012,.0008),),c=(.88,.86,.84))
    # A square of old linen over the mouth: taut on top, tied under the rim, its
    # edge standing out in folds, the four corners lowest.
    n=112;a=tau*np.arange(n)/n;ph=[pick.uniform(0,tau) for _ in range(4)];fold=np.sin(13*a+ph[0])+.6*np.sin(19*a+ph[1]);corner=np.abs(np.cos(2.*a+ph[2]))**1.6
    rows=[(0.,.1752,0.),(.030,.1755,0.),(.058,.1768,.05),(.0705,.1772,.15),(.0742,.1745,.25),(.0745,.1690,.45),(.0722,.1628,.8),(.0716,.1592,1.)]
    G=[np.stack([(r+.0012*k_*fold)*np.cos(a),(r+.0012*k_*fold)*np.sin(a),z+.0010*np.sin(3*a+ph[3])*(r<.05)+0*a],-1) for r,z,k_ in rows]
    for j in range(1,8):
        e=j/7.;d=(.020+.026*corner)*e;r=.0722+.012*_s(e/.6)+.0055*e*fold+.004*e*corner;G.append(np.stack([r*np.cos(a),r*np.sin(a),.1592-d*(1.-.10*fold*e)],-1))
    G=np.array(G);N=smooth(G,True);want=np.zeros_like(G);want[:4,:,2]=1.;want[4:,:,:2]=G[4:,:,:2]
    if np.sum(N*want)<0:N=-N
    N[0]=(0,0,1.);L=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(G,axis=0),axis=2).mean(1))]
    v=np.where(np.arange(len(G))[:,None]<4,.90,.86+.06*fold[None,:])-.10*np.exp(-((np.arange(len(G))-7.)/1.1)**2)[:,None]
    lay(p,'MeseLinenPlain',G,np.concatenate([G,G[:,:1]],1)[...,:2]*[1/.8,1.]+np.stack(np.broadcast_arrays(0.*np.arange(n+1)[None,:],L[:,None]),-1),dye(np.clip(np.stack([v,.975*v,.925*v],-1),0,1)),wrap=True,toward=want,N=N)
    for j in range(3):tube(p,'Rope',np.stack([(.0738+.0006*np.sin(5*a[::3]+j))*np.cos(a[::3]),(.0738+.0006*np.sin(5*a[::3]+j))*np.sin(a[::3]),.1580+.0030*j+.0008*np.sin(2*a[::3]+j)],-1),.0018,.66,5,True)
    for s in (-1,1):tube(p,'Rope',[(.0750,.004*s,.1605),(.0800,.012*s,.1560),(.0835,.017*s,.1440),(.0850,.021*s,.1290)],.0017,.66,5)
    p.mesh.save(False)

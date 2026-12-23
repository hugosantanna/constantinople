"""Small things beside the oven of the Bakery on the Mese, last polish round of 22
December 2026 (final audit, points P8 and P10): the water in the pail, the jar for
the raked-out ash, the swabs, and the joint between the springer stones of the
street arches.

- A swab is a pole with rags tied to it: the strips are limp, of uneven length and
  width, and hang (form after bakers' swabs in general, D). Before, they were rods
  spread like a paper fan.
- The water in which it is dipped carries ash: grey, with a dull scum.
- Before an oven at Pompeii an amphora, cut off below the shoulder and set into
  the floor, took the ash (Monteix and others 2013, par. 8: C for the idea). Here
  it is the lower half of a broken jar of the shop's own brown clay (D). Before,
  a dish like the saucer of a flowerpot.

No collision, no change of place. Everything draws from generators of its own
(mese_shell.own); where an old piece made draws, they are still made.
"""
from mason import *
from finishes import clone
from mese_bakery import rgba,quad,_s
from mese_shell import own


def materials():
    """New names; no existing recipe or picture is changed."""
    if 'MeseAshWater' in surfaces:return
    clone('MeseAshWater','Liquid',[.228,.216,.190],rough=1.9,metal=0.,colorMap='ChalkRender_C')      # a shared picture of the project
    clone('MeseRag','Linen',[.66,.60,.50],rough=1.1)


def rag(f,p,out,length,width,rng,tone,stiff=.03,steps=9,floor=None,pull=(0.,0.),wave=1.):
    """One strip of torn cloth from the point p: it starts towards `out`, falls under
    its own weight, wavers, turns about itself and is folded along its middle. pull
    draws it sideways (x, y). tone(k) gives its colour from the root (0) to the end
    (1). The finish is two-sided."""
    x,y,z=p;d=unit(out);h=length/steps;P=[];turn=rng.uniform(-1.1,1.1);fold=rng.uniform(.18,.55);ph=[rng.uniform(0.,tau) for _ in range(3)];amp=wave*rng.uniform(.10,.28)
    for k in range(steps+1):
        q=k/steps;P.append((x,y,z));g=1.-exp(-(k+.5)*h/stiff)
        w=unit((d[0]*(1.-g)+pull[0]*g+amp*g*sin(9.*q+ph[0]),d[1]*(1.-g)+pull[1]*g+amp*g*sin(7.5*q+ph[1]),d[2]*(1.-g)-g))
        x,y,z=x+w[0]*h,y+w[1]*h,z+w[2]*h
        if floor is not None and z<floor:z=floor-.0025*k                       # on the water, then under it
    side=unit(cross(d,(0.,0.,1.)) if abs(d[2])<.98 else (1.,0.,0.));mx,my=matfactors('MeseRag');ou,ov=rng.random(),rng.random();R=[]
    for k,c in enumerate(P):
        q=k/steps;t=unit(minus(P[min(steps,k+1)],P[max(0,k-1)]));s=minus(side,times(t,dot(side,t)));s=unit(s) if dot(s,s)>1e-6 else (1.,0.,0.);n=unit(cross(t,s));a=turn*q+.35*wave*sin(6.*q+ph[2])
        s,n=plus(times(s,cos(a)),times(n,sin(a))),plus(times(n,cos(a)),times(s,-sin(a)))
        w=.5*width*(1.+.16*sin(8.*q+ph[1]))*(.42+.58*_s(q/.30))*(1. if k<steps else .72)
        R.append([(plus(plus(c,times(s,e*w)),times(n,fold*w*(1.-abs(e)))),unit(plus(n,times(s,(-.9 if e<0. else .9 if e>0. else 0.)*fold)))) for e in (-1.,0.,1.)])
    for k in range(steps):
        for i in range(2):
            q=[R[k][i],R[k][i+1],R[k+1][i+1],R[k+1][i]];uv=[((e*width+ou)/mx,(m*h+ov)/my) for e,m in ((.5*i,k),(.5*i+.5,k),(.5*i+.5,k+1),(.5*i,k+1))]
            quad(f,'MeseRag',[v for v,_ in q],[tone(m/steps) for m in (k,k,k+1,k+1)],q[0][1],uv,[v for _,v in q])
def cord(f,p,axis,r,h,turns=3,c=.5):
    """The cord that ties the rags to the pole."""
    for k in range(turns):
        q=plus(p,times(axis,h*(k-.5*(turns-1))));f.rod('Rope',plus(q,times(axis,-.42*h)),plus(q,times(axis,.42*h)),r,c=c,n=9)
def wet_swab(a,hub,axis):
    """The swab in the pail: rags tied to the foot of the pole, wet and grey, a heavy
    clump that falls straight down round the pole; the long ones lie on the water and
    go under (surface at .217)."""
    f=own(a,'MeseWetSwab');rng=f.rng;n=34
    for k in range(n):
        t=tau*(k*.381966+rng.uniform(-.09,.09));g=rng.uniform(.15,.34);o=rng.uniform(.05,.55);long=rng.random()<.45
        tone=lambda q,g=g:rgba(*(v*g*(1.-.34*_s((q-.35)/.5)) for v in (1.,.985,.96)))
        s=rng.uniform(.05,.34);u=t+rng.uniform(-.8,.8)
        rag(f,(hub[0]+.013*cos(t),hub[1]+.013*sin(t),hub[2]+rng.uniform(-.018,.012)),(o*cos(t),o*sin(t),rng.uniform(-1.3,-.35)),rng.uniform(.16,.23) if long else rng.uniform(.085,.15),rng.uniform(.018,.040),rng,tone,rng.uniform(.010,.030),9,.2185,(s*cos(u),s*sin(u)),1.5)
    cord(f,plus(hub,times(axis,.014)),axis,.0235,.009,4,.34)
def spare_swab(a,x):
    """The spare one on its hook at the back wall, head up and dry: the rags hang
    down round the pole (tied at z 2.572), linen that has gone grey, sooty at the
    ends. Seen in the game: dark and smooth the strips looked like leather."""
    f=own(a,'MeseSpareSwab');rng=f.rng;n=30
    for k in range(n):
        t=tau*(k*.381966+rng.uniform(-.05,.05));g=rng.uniform(.70,1.);o=rng.uniform(.5,1.)
        tone=lambda q,g=g:rgba(*(v*g*(1.-.62*_s((q-.45)/.60)) for v in (1.,.94,.82)))
        rag(f,(x+.019*cos(t),-7.857+.019*sin(t),2.572+rng.uniform(-.012,.012)),(o*cos(t),o*sin(t),rng.uniform(-.3,.55)),rng.uniform(.26,.52)*(1. if k%7 else 1.12),rng.uniform(.020,.040),rng,tone,rng.uniform(.012,.034),10,None,(.05*cos(t),.05*sin(t)),.8)
    cord(f,(x,-7.857,2.562),(0.,0.,1.),.0285,.010,4,.5)


JAR=((0.,.062),(.006,.069),(.03,.096),(.06,.121),(.09,.139),(.12,.1505),(.15,.1550),(.20,.1530))      # height, outer radius
def broken_jar(f):
    """The lower half of a jar, broken off round its widest place: old brown clay,
    its edge a line of straight breaks, grey with ash inside and along the edge."""
    f=own(f,'MeseAshJar');rng=f.rng;n=52;m=8;wall=.0105
    out=lambda z:float(np.interp(z,[p[0] for p in JAR],[p[1] for p in JAR]))
    K=[];t=rng.uniform(0.,.3)
    while t<tau-.12:K.append((t,rng.uniform(.150,.194) if len(K)%2 else rng.uniform(.132,.168)));t+=rng.uniform(.13,.62)
    k=len(K)//2;K[k]=(K[k][0],.124)                                              # one piece is missing deeper down
    ts=[p[0] for p in K];hs=[p[1] for p in K];edge=lambda t:float(np.interp(t%tau,ts+[ts[0]+tau],hs+[hs[0]],period=tau))
    ph=rng.uniform(0.,tau);mx,my=matfactors('MeseClayBrown')
    def tone(t,z,h,inside):
        s=.5+.5*sin(3.*t+ph)*sin(2.*t+31.*z);k=(.50+.26*s)*(1.-.45*_s((.05-z)/.05));ash=_s((z-h+.045)/.04)*(.35+.4*s)
        c=(.40,.385,.36) if inside else (k,k,k);return rgba(*(v+((.95,1.35,1.75)[i]*.62-v)*(.5*ash) for i,v in enumerate(c)))
    A=sorted({round(v,5) for v in [tau*j/n for j in range(n+1)] if all(abs(v-t_)>.03 for t_ in ts) or v in (0.,tau)}|{round(t_,5) for t_ in ts})       # a column at every corner of the break
    for t0,t1 in zip(A,A[1:]):
        h0,h1=edge(t0),edge(t1);mid=.5*(t0+t1)
        for k in range(m):
            q=[(t0,h0*k/m),(t1,h1*k/m),(t1,h1*(k+1)/m),(t0,h0*(k+1)/m)]
            quad(f,'MeseClayBrown',[(out(z)*cos(t),out(z)*sin(t),z) for t,z in q],[tone(t,z,edge(t),False) for t,z in q],(cos(mid),sin(mid),0.),[(t*.15/mx,-z/my) for t,z in q],
                 [unit((cos(t),sin(t),-(out(z+.004)-out(z-.004 if z>.004 else 0.))/.008)) for t,z in q])
        for z0,z1 in ((.10,None),):
            q=[(t0,z0),(t1,z0),(t1,h1),(t0,h0)];quad(f,'MeseClayBrown',[((out(z)-wall)*cos(t),(out(z)-wall)*sin(t),z) for t,z in q],[tone(t,z,edge(t),True) for t,z in q],(-cos(mid),-sin(mid),0.),[(t*.14/mx,-z/my) for t,z in q])
        P=[(out(h0)*cos(t0),out(h0)*sin(t0),h0),(out(h1)*cos(t1),out(h1)*sin(t1),h1),((out(h1)-wall)*cos(t1),(out(h1)-wall)*sin(t1),h1),((out(h0)-wall)*cos(t0),(out(h0)-wall)*sin(t0),h0)]
        quad(f,'MeseClayBrown',P,rgba(.62,.66,.74),(0.,0.,1.),[(t*.15/mx,v/my) for t,v in ((t0,0.),(t1,0.),(t1,wall),(t0,wall))])


def springer_joint(a,x,colour,recess=.0032,half=.0125,z0=2.281,z1=2.441):
    """Mortar in the open slot between the two springer stones that meet over an
    inner pier, on both faces of the front: a strip that stands a few millimetres
    behind the stones and runs into their chamfers. colour(side, x, y, z)."""
    mx,my=matfactors('MeseStreetMortar')
    for face,side in ((.148,1.),(-.559,-1.)):
        y=face-side*recess;n=3
        for k in range(n):
            p,q=z0+(z1-z0)*k/n,z0+(z1-z0)*(k+1)/n;P=[(x-half,y,p),(x+half,y,p),(x+half,y,q),(x-half,y,q)]
            quad(a,'MeseStreetMortar',P,[colour(side,*v) for v in P],(0.,side,0.),[(v[0]/mx,-v[2]/my) for v in P])

"""The foot of the walls in the Bakery on the Mese (final round): the red
dado without its rail.

The red-ochre band of bakehouse.return_wall ended in a dark, dead straight
strip with a shadow line above it, which read as a wooden chair rail; we found
no evidence for one in a shop (audit 1, S2). The band keeps its place and its
thickness (4.5 cm before the wall), because the millstone, the rack and the
boards lean on it. A skin over it closes the strip in: the thicker plaster of
the wall's foot runs out in a soft shoulder, the red wash ends on it as the
brush left it, and the wall's own finish (the old plaster, or the lime wash:
mese_room_plaster.WALLS) comes down to meet it.

The old band has corners only at the ends of each wall, where the baked shade
(wearing.fit_floor) is deep, so it came out at .43 of its colour everywhere.
This skin is cut finely and gets hardly any shade; its own tone makes up for it.
Drawn from a generator of its own; no box, no collision, no other draw changes.
"""
from mason import *
from mese_bakery import rgba,quad,mixc,_s
FACE=.0487                 # out from the wall: 4.2 mm before the old band (.0445)
LIP=.0562                  # 5.2 mm before its strip (.0510, z .953 to .989)
SHOULDER=((LIP,.982),(.0532,.9985),(.0425,1.0135),(.0225,1.0235),(-.004,1.029))
RED=.655;OVEN=(-.97,2.37)  # tone of the wash; the oven hides this part of the back wall
def _out(z):return FACE+(LIP-FACE)*_s((z-.885)/.065)
def dado(a):
    from mese_shell import WALL_X,WALL_Y,FRONT,LEFT_WINDOWS,BACK_WINDOWS,LEFT_SILLS,BACK_SILLS,wall_colour,wall_flour,_wob
    from mese_masonry import under_sill
    import mese_room_plaster as wear
    WHITE='MeseLimewash' if wear.WALLS=='wash' else wear.FINISH
    rnd=random.Random(seedfor('MeseRoomDado'));mr=matfactors('Reddle');ml=matfactors(WHITE)
    def red(x,y,z,top):
        n=_wob(2.3*x,2.3*y,3.1*z);m=_wob(6.1*x+2.,6.1*y,7.*z);low=exp(-max(0.,z-.476)/.09)
        f=RED*(1.+.10*n+.05*m)*(1.-.24*low*(.75+.25*m))*(1.+.12*exp(-max(0.,top-z)/.022)*(.6+.4*m))    # splashed at the foot, thin where the brush ran out
        return rgba(*mixc((f,f,f),(.80,.93,.95),min(.6,.42*wall_flour(x,y,max(z,1.))+.05*low)))
    def dust(c,up):                                                  # what settles on the shoulder: it must not shine
        q=(.95-.20*max(0.,up))**2.2;return tuple(int(v*q+.5) for v in c[:3])+(c[3],)
    walls=((-WALL_X,WALL_X,lambda t,d:(t,WALL_Y+d),(0.,1.),lambda x,y,z:under_sill(wall_colour(x,WALL_Y,z),x,z,BACK_WINDOWS,BACK_SILLS)),
           (WALL_Y,FRONT+.02,lambda t,d:(-WALL_X+d,t),(1.,0.),lambda x,y,z:under_sill(wall_colour(-WALL_X,y,z),y,z,LEFT_WINDOWS,LEFT_SILLS)),
           (WALL_Y,FRONT+.02,lambda t,d:(WALL_X-d,t),(-1.,0.),lambda x,y,z:wall_colour(WALL_X,y,z)))
    if WHITE!='MeseLimewash':walls=wear.over_band(walls)
    for k,(t0,t1,at,(nx,ny),white) in enumerate(walls):
        T=[t0]
        while T[-1]<t1-.05:T.append(min(t1,T[-1]+rnd.uniform(.05,.105)))
        T[-1]=t1
        # The line where the red ends: laid on by eye, a stroke higher here, lower there.
        E=[.950+.008*sin(1.9*t+2.*k)+.005*sin(5.3*t+k)+max(-.012,min(.012,rnd.gauss(0.,.0055))) for t in T]
        for (p,ep),(q,eq) in zip(zip(T,E),zip(T[1:],E[1:])):
            if k==0 and p>OVEN[0] and q<OVEN[1]:continue
            def cols(t,e):
                low=[(_out(z),z) for z in (.474,.62,.78,.885)]+[(_out(e),e)]
                return low,[(_out(e),e)]+list(SHOULDER)
            (rp,wp),(rq,wq)=cols(p,ep),cols(q,eq)
            for P,Q,mat,mm in ((rp,rq,'Reddle',mr),(wp,wq,WHITE,ml)):
                def slope(L,i):                                       # outward normal at a point of the profile
                    u,v=L[max(0,i-1)],L[min(len(L)-1,i+1)];dd,dz=v[0]-u[0],v[1]-u[1];l=hypot(dd,dz) or 1.;return (dz/l,-dd/l)
                def run(L):
                    s=[0.]
                    for u,v in zip(L,L[1:]):s.append(s[-1]+hypot(v[0]-u[0],v[1]-u[1]))
                    return s
                sp,sq=run(P),run(Q)
                for i in range(len(P)-1):
                    pts=[(p,*P[i]),(q,*Q[i]),(q,*Q[i+1]),(p,*P[i+1])];X=[(*at(t,d),z) for t,d,z in pts]
                    N=[(nx*o,ny*o,u) for o,u in (slope(P,i),slope(Q,i),slope(Q,i+1),slope(P,i+1))]
                    c=[red(*x_,e) for x_,e in zip(X,(ep,eq,eq,ep))] if mat=='Reddle' else [dust(white(*x_),n_[2]) for x_,n_ in zip(X,N)]
                    o,u=slope(P,i)
                    if i==len(P)-2 and mat!='Reddle':o,u=.35,.94
                    base=P[0][1];along=(lambda t:t/mm[0]) if mat!=wear.FINISH else (lambda t:a.pt(*at(t,0.),0.)[0 if k==0 else 1]/mm[0])
                    if mat==wear.FINISH:base=1.0275+a.z-sp[-1]
                    quad(a,mat,X,c,(nx*max(o,.05),ny*max(o,.05),max(u,0.)+.01),[(along(p),-(base+sp[i])/mm[1]),(along(q),-(base+sq[i])/mm[1]),(along(q),-(base+sq[i+1])/mm[1]),(along(p),-(base+sp[i+1])/mm[1])],N)


# ------------------------------------------------------------ marks of use
# Only with the lime wash; the old plaster has none (mese_room_plaster).
# On the right wall, behind the kneading table: y, z, half width, half height,
# strength. The tools hang where mese_wares hung them (row 3.10).
RUBS=((-4.74,1.50,.075,.17,.17),(-4.32,1.49,.14,.23,.15),(-4.06,1.43,.075,.22,.18),      # behind the hand broom, the cloth, the paddle
      (-4.55,1.78,.05,.08,.20),(-3.83,1.80,.05,.09,.20),(-3.60,1.93,.07,.05,.15),        # at the pegs, where hands reach
      (-2.94,1.37,.07,.13,.22),(-3.34,1.40,.06,.11,.14),(-3.17,1.22,.055,.13,.24),       # beside the lamp niche, oil under its sill
      (-1.36,1.36,.12,.22,.15),(-2.62,1.13,.32,.09,.12),(-3.75,1.12,.55,.08,.12),(-4.45,1.10,.25,.07,.10))   # by the door leaf; hips and shoulders over the dado
RUNS=((-2.83,.030,.42,.15),(-2.55,.040,.24,.10),(-2.14,.030,.50,.14),(-1.83,.045,.30,.10),(-1.50,.030,.38,.13))   # under the shelf (z 1.75)
FLOURY=((-3.95,1.21,.07,.05,.34),(-3.70,1.30,.05,.07,.30),(-3.42,1.17,.08,.05,.34),(-4.18,1.15,.06,.05,.26),(-3.02,1.62,.05,.06,.18))
MUCH=1.8                   # how strong the marks are
def used(c,y,z):
    """The wall's vertex colour c with faint marks of the years: rubbed and
    greasy places, runs under the shelf, floury hands, and one field where the
    wash was laid on again later."""
    from mese_shell import _wob,FLOUR
    n=_wob(5.3*y,3.1,4.7*z);m=_wob(11.*y,1.7*z,9.*z);g=lambda d,r:exp(-(d/r)**2)
    dark=.045*(.5+.5*n)
    for u,v,a,b,k in RUBS:dark+=k*g(y-u+.012*m,a)*g(z-v+.02*n,b)*(.82+.30*m)
    r=hypot(y+3.61,(z-1.68)*1.05);dark+=.13*g(r-.205,.045)*(.7+.4*m)                          # the rim of the sieve
    for u,a,l,k in RUNS:
        d=1.75-z
        if d>0.:dark+=k*g(y-u-.012*sin(9.*z+7.*u),a+.03*d)*_s(d/.04)*max(0.,1.-d/l)
    pale=0.
    for u,v,a,b,k in FLOURY:pale+=k*g(y-u,a)*g(z-v,b)*(.8+.4*m)
    e=min(y+2.47+.03*n,-1.70-y+.02*m,z-1.20+.03*m,1.60-z+.035*n);pale+=.17*_s(e/.07+.5)*(1.+.25*m)   # laid on again
    dark=max(0.,min(.5,MUCH*dark));pale=max(0.,min(.55,1.35*pale));white=rgba(*FLOUR)
    q=[(1.-t*dark)**2.2 for t in (.82,.95,1.12)]
    return tuple(int(v*k*(1.-pale)+w*pale+.5) for v,k,w in zip(c[:3],q,white))+(c[3],)

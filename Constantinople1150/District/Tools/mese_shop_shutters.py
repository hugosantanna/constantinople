"""Shutters of the Bakery on the Mese, Constantinople about 1150 (final round).

The four ground-floor windows had a lattice and nothing to close them. At
Kherson iron pins "on which the shutters were held" still sat in blocks of such
openings, in the port district (Golofast and Ryzhov 2003, pp. 184-185, without a
date), and Koukoules (1936, p. 111) gives Byzantine windows shutters and panes of
glass. That is better evidence than any for the lattice (final audit, 5.2: B for
the thing; planks, ledges, straps and the way they hang are D).

Plain ledged planks on iron pins, no paint, a pair to a window, standing open.
- Front left window: the bracket of a ceiling beam stands 10 cm beside it on the
  counter's side, so only the street side of its inner wall is free. The two
  leaves are hinged to each other and lie folded together there.
- Back left-hand window in the left wall: the cooling rack stands before it. Its
  two leaves hang outside and are folded right back on the wall of the lane.
- The two back windows have racks, peels and the oven beside them. Each half has
  two narrow leaves hinged to each other, on pins in the jambs outside the
  lattice; they stand folded together in the reveal and show through the laths.
Nothing stands out into the lane or the yard further than a passer-by's shoulder
(39 cm from the wall): these places can be walked, and shutters are not solid.

The shop front is shown as one that boards close at night, set upright in a
groove of the threshold (mese_shop_stone.groove). Shops at Pompeii were closed
that way (Mau 1902, p. 278), and taverns had to close at the second hour of the
night (Book of the Eparch 19.3); no source says it of a bakery, so this is D.
Five of the boards lean by the left pier.

Shop-local metres, +Y towards the Mese, floor top z = 0. Drawn on the Bakehouse
piece from mese_shell.own frames: no draw of another part moves. No collision.
"""
from mason import *
from mese_bakery import quad_poly,hexa,rgba,_s
from mese_bread import lay,dye,cloud
from mese_shell import own
from bread import WIDTH as W,DEPTH as D

# Which windows get shutters: left front, left back, back right, back left (as
# seen from the street). apply_front.py --without switches single ones off.
SHOWN=dict(left_front=True,left_back=True,back_right=True,back_left=True)
T=.034                 # thickness of the planks
# The pair on the lane: wall frame (mese_front.WINDOWS), middle of the window along
# it, clear width, sill, head, then for the leaf on the local -x and on the +x
# side how far it stands open (degrees from shut).
OUTSIDE=dict(left_back=((-W*.5,-D*.5,0.,90.),-.791,1.947,1.183,2.576,175.,171.))
# The pairs in the reveals of the back wall: the same first five, then for the
# halves on the local -x and +x side how far the first leaf stands open and how
# far the second one gapes from it.
REVEALS=dict(back_right=((0.,-D,0.,180.),-3.698,1.793,1.183,2.54,(91.5,3.),(94.,4.5)),
             back_left=((0.,-D,0.,180.),3.441,2.013,1.29,2.672,(94.5,3.5),(91.,5.)))
INSIDE=((-W*.5,-D*.5,0.,90.),2.006,1.243,1.607,2.63)


class Leaf:
    """One leaf in frame f. Its hinge line is the frame's z axis; it runs to
    x = s*w. Its planks lie from y = b*GAP to b*(GAP+T); on their near face are
    the straps, on the far face the ledges. The whole leaf is a little in wind
    and every plank a little hollow, as old boards are."""
    GAP=.007
    def __init__(self,f,w,h,s,b,rng,tone=.47):
        self.f,self.w,self.h,self.s,self.b,self.rng,self.tone=f,w,h,s,b,rng,tone
        self.wind=rng.uniform(.006,.011)*rng.choice((-1.,1.));self.bow=rng.uniform(.002,.005);self.salt=rng.uniform(0.,9.)
    def off(self,x,z):
        """How far the leaf's plane is out of true at the place (x, z)."""
        u,v=abs(x)/self.w,z/self.h
        return self.wind*u*(v-.5)+self.bow*4.*u*(1.-u)*(v-.5)
    def pt(self,x,y,z):return (self.s*x,self.b*(self.GAP+y)+self.off(x,z),z)
    def grey(self,x,z,k):
        """Old dry timber: cloudy, darker at the foot where rain stands and at
        the handled edge, paler where sun and wind have worn it."""
        c=k*(.80+.34*cloud(x+self.salt,.35*z,.09,3)+.10*(cloud(x+self.salt,z,.03,5)-.5))
        c*=1.-.22*exp(-(z/.09)**2)-.10*exp(-((self.w-x)/.05)**2)*exp(-((z-.52*self.h)/.18)**2)
        return (c,.985*c,.955*c)
    def board(self,a0,a1,q0,q1,y0,y1,k,upright=True,cup=0.,r=.0035,rough=.004):
        """A plank along z (upright) or x, from a0 to a1, across from q0 to q1,
        between the depths y0 and y1: worn arrises, sawn ends, hollow by cup."""
        rng=self.rng;n=max(3,int(ceil((a1-a0)/.30)));mu,mv=matfactors('Wood');ou,ov=rng.random(),rng.random()
        ends=(rng.uniform(-rough,rough),rng.uniform(-rough,rough));lean=rng.uniform(-.0015,.0015);mid,half=.5*(q0+q1),.5*(q1-q0)
        # Section, anticlockwise in (q, y): four flat sides with points inside the
        # broad ones, and a rounded arris at each corner.
        e=r*.2929;S=[];qs=(q0+r,mix(q0,q1,.35),mix(q0,q1,.65),q1-r)
        S+=[(q,y0,0.,-1.) for q in qs]+[(q1-e,y0+e,.7071,-.7071),(q1,y0+r,1.,0.),(q1,y1-r,1.,0.),(q1-e,y1-e,.7071,.7071)]
        S+=[(q,y1,0.,1.) for q in qs[::-1]]+[(q0+e,y1-e,-.7071,.7071),(q0,y1-r,-1.,0.),(q0,y0+r,-1.,0.),(q0+e,y0+e,-.7071,-.7071)]
        G=[];N=[];C=[];U=[0.]
        for i in range(1,len(S)+1):U.append(U[-1]+hypot(S[i%len(S)][0]-S[i-1][0],S[i%len(S)][1]-S[i-1][1]))
        for i in range(n+1):
            t=i/n;a=a0+(a1-a0)*t+ends[0]*(1.-t)+ends[1]*t;row=[];nor=[];col=[]
            for q,y,nq,ny in S:
                v=(q-mid)/half;y=y+cup*(1.-v*v);q=q+lean*(2.*t-1.)
                x,z=(q,a) if upright else (a,q);m=(nq+2.*cup*v/half*ny,ny)
                row.append(self.pt(x,y,z));l=hypot(*m);nq_,ny_=m[0]/l,m[1]/l
                nor.append((self.s*nq_,self.b*ny_,0.) if upright else (0.,self.b*ny_,nq_));g=self.grey(x,z,k)
                col.append(g if abs(ny)>.5 else tuple(.80*c for c in g))
            G.append(row);N.append(nor);C.append(col)
        L=np.linspace(a0,a1,n+1)/mv+ov;N=np.array(N)
        lay(self.f,'Wood',G,np.stack(np.broadcast_arrays(np.array(U)[None,:]/mu+ou,L[:,None]),-1),dye(np.array(C)),wrap=True,toward=N,N=N)
        for i,sg in ((0,-1.),(-1,1.)):
            c=dye(.58*np.mean(C[i],0));quad_poly(self.f,'Wood',G[i],[(p[0]/mu+ou,p[1]/mu+ov) for p in S],(0.,0.,sg) if upright else (sg*self.s,0.,0.),tuple(int(v) for v in c))
    def planks(self,x0,n):
        """n planks of unequal width from x0 to the free edge."""
        rng=self.rng;cut=[1.+rng.uniform(-.24,.24) for _ in range(n)];x=x0
        for c in cut:
            w=(self.w-x0)*c/sum(cut);g=rng.uniform(.0008,.0026)
            self.board(.004,self.h-.004,x+g,x+w-g,0.,T,self.tone*rng.uniform(.86,1.14),cup=rng.uniform(-.0022,.0022),rough=.0045);x+=w
        self.x0=x0
    def ledges(self,heights,inset=.022,wide=.074,thick=.021):
        """Two cross battens on the far face, nailed through every plank."""
        rng=self.rng
        for z in heights:
            z0=z-.5*wide+rng.uniform(-.006,.006);k=self.tone*rng.uniform(.82,.98)
            self.board(self.x0+inset,self.w-inset*rng.uniform(.8,1.5),z0,z0+wide*rng.uniform(.93,1.05),T-.0005,T+thick,k,upright=False,r=.004)
            m=max(4,int((self.w-self.x0)/.115))
            for i in range(m):
                x=mix(self.x0+.055,self.w-.055,i/(m-1))+rng.uniform(-.012,.012);v=z0+wide*rng.uniform(.28,.72);p=self.pt(x,T+thick-.002,v);q=self.pt(x,T+thick+.0035,v)
                self.f.rod('Iron',p,q,.0062,c=rng.uniform(.30,.44),n=5,end=.55)
    def straps(self,heights,reach=.74,out=True):
        """Iron straps on the near face, each with an eye on its pin; the pins'
        spikes go into the wall. They taper to a blunt end."""
        rng=self.rng;f=self.f
        for z in heights:
            x1=self.x0+reach*(self.w-self.x0);t=.0042;P=[]
            for y in (-t,.0006):P+=[self.pt(.004,y,z-.019),self.pt(x1,y,z-.0105),self.pt(x1,y,z+.0105),self.pt(.004,y,z+.019)]
            hexa(f,'Iron',P,rgba(.42,.41,.40))
            f.rod('Iron',(0.,0.,z-.021),(0.,0.,z+.021),.0125,c=.40,n=10)
            for i in range(4):
                x=mix(self.x0+.05,x1-.035,i/3.);f.rod('Iron',self.pt(x,-t+.001,z),self.pt(x,-t-.0042,z),.0070,c=rng.uniform(.30,.42),n=6,end=.5)
def pin(p,x,y,z,wall):
    """An iron pin for a hinge: upright, on a spike driven into the wall at the
    depth `wall` (wall frame)."""
    p.rod('Iron',(x,y,z-.038),(x,y,z+.036),.0070,c=.36,n=8)
    p.beam('Iron',(x,y+(.012 if y>wall else -.012),z-.034),(x,wall+(-.05 if y>wall else .05),z-.034),.013,.013,c=.36)
def outside(a,key):
    """A pair on the outer face of the wall, folded back. The straps are on the
    street side of the shut leaf, so behind it now; its ledges look into the lane."""
    (x,y,z,turn),u,d,sill,head,left,right=OUTSIDE[key];f=own(a,'MeseShutter_'+key);p=f.sub(x,y,z,turn);rng=f.rng
    ya=.080;z0=sill+.018+.012;h=head-.023-.010-z0;hinges=(.17*h,.83*h)
    for s,open_ in ((1.,left),(-1.,right)):                       # s: which way the shut leaf runs from its pins
        xa=u-s*(d*.5+.045);w=d*.5+.045-.003;q=p.sub(xa,ya,z0,s*open_)
        l=Leaf(q,w,h,s,-1.,rng);l.planks(.020,5 if w>.95 else 4);l.ledges(hinges);l.straps(hinges)
        for v in hinges:pin(p,xa,ya,z0+v,.0025)
def reveal(a,key):
    """Two halves of two leaves each in the outer reveal of a back window. The
    first leaf turns on pins in the wooden jamb and stands square to the wall;
    the second is hinged to its free edge and folded back against it, their
    ledges between them (set at different heights), so that the plain street
    side of the second one looks into the opening."""
    (x,y,z,turn),u,d,sill,head,left,right=REVEALS[key];f=own(a,'MeseShutter_'+key);p=f.sub(x,y,z,turn);rng=f.rng
    c=d*.5-.0695;ya=-.066;z0=sill+.018+.012;h=head-.023-.010-z0;hinges=(.17*h,.83*h);w1=.475*(c-.013);w2=c-.013-w1-.008
    for s,(open_,gape) in ((1.,left),(-1.,right)):
        xa=u-s*(c-.013);q=p.sub(xa,ya,z0,s*open_);tone=rng.uniform(.44,.52)
        l=Leaf(q,w1,h,s,-1.,rng,tone);l.planks(.006,2);l.ledges(hinges);l.straps(hinges,.86)
        for v in hinges:                                          # pins on spikes in the jamb
            p.rod('Iron',(xa,ya,z0+v-.038),(xa,ya,z0+v+.036),.0070,c=.36,n=8);p.beam('Iron',(xa,ya,z0+v-.034),(xa-s*.055,ya,z0+v-.034),.013,.013,c=.36)
        # The second leaf: its near face with two ledges turned to the first.
        r=q.sub(s*(w1+.004),-(Leaf.GAP+T+.0125),0.,s*gape);m=Leaf(r,w2,h,-s,-1.,rng,tone*rng.uniform(.94,1.08));m.GAP=.0125;m.planks(.004,2)
        for v in (.30*h,.70*h):
            a0=v-.035+rng.uniform(-.006,.006);k=m.tone*rng.uniform(.82,.98);m.board(.03,w2-.03*rng.uniform(.8,1.4),a0,a0+.070,-.0195,.0005,k,upright=False,r=.004)
            for i in range(4):                                    # their nails, driven through and clenched
                b,e=mix(.055,w2-.055,i/3.)+rng.uniform(-.010,.010),a0+rng.uniform(.018,.052);m.f.rod('Iron',m.pt(b,T-.002,e),m.pt(b,T+.0032,e),.0058,c=rng.uniform(.30,.44),n=5,end=.55)
        for v in hinges:                                          # knuckle, and a plate on either leaf's outer side
            r.rod('Iron',(0.,0.,v-.030),(0.,0.,v+.030),.0080,c=.38,n=9);o=m.off(0.,v)
            for P in ([m.pt(x_,y_-(.0002 if y_<0 else 0.),v+e_) for x_ in (.0002,.0042) for y_,e_ in ((-.0125,-.019),(T+.0036,-.019),(T+.0036,.019),(-.0125,.019))],
                      [m.pt(x_,y_,v+e_) for y_ in (T-.0004,T+.0036) for x_,e_ in ((.0002,-.019),(.115,-.012),(.115,.012),(.0002,.019))]):hexa(r,'Iron',P,rgba(.40,.39,.38))
def inside(a):
    """The front left window: two leaves hinged to each other, folded together on
    the inner wall towards the street."""
    (x,y,z,turn),u,d,sill,head=INSIDE;f=own(a,'MeseShutter_left_front');p=f.sub(x,y,z,turn);rng=f.rng
    wall=-.4265;off=.022;xa=u+.5*d+off;ya=wall-off;z0=sill+.018+.010;h=head-.023-.009-z0;w=off+.5*d-.004;hinges=(.17*h,.83*h)
    # First leaf: flat on the wall, its straps behind it. It turns on the pins.
    q=p.sub(xa,ya,z0,177.2);l=Leaf(q,w,h,-1.,1.,rng);l.planks(off+.006,4);l.straps(hinges)
    for v in hinges:pin(p,xa,ya,z0+v,wall)
    # Second leaf: hinged to the free edge of the first, folded over it, and not
    # quite closed upon it. Its ledges look into the room.
    e=Leaf.GAP+T+.0055;r=q.sub(-w-.004,e,0.,5.6);m=Leaf(r,.5*d-.010,h,1.,1.,rng,tone=.50);m.GAP=.0045;m.planks(.004,4);m.ledges(hinges)
    for v in hinges:                                              # a hinge: knuckle, band round the edge, plate on the face
        r.rod('Iron',(-.003,-.001,v-.030),(-.003,-.001,v+.030),.0080,c=.38,n=9);o=m.off(0.,v)
        for P in ([(x_,y_+o,z_) for x_ in (.0002,.0042) for y_,z_ in ((-.001,v-.019),(m.GAP+T+.0036,v-.019),(m.GAP+T+.0036,v+.019),(-.001,v+.019))],
                  [m.pt(x_,y_,v+e_) for y_ in (T-.0004,T+.0036) for x_,e_ in ((.0002,-.019),(.105,-.012),(.105,.012),(.0002,.019))]):hexa(r,'Iron',P,rgba(.40,.39,.38))
    # A ring to pull it by, on an eye near the free edge.
    c=m.pt(m.w-.085,T+.0065,.52*h);r.ring('Iron',c[0],c[1],c[2]+.0035,.0056,.0022,10,5,c=.38)
    n=16;R=.027;P=[(c[0]+R*sin(tau*i/n),c[1]+.0050-.0036*(1.-cos(tau*i/n)),c[2]-R+R*cos(tau*i/n)) for i in range(n)]
    for i in range(n):r.rod('Iron',P[i],P[(i+1)%n],.0030,c=.42,n=5)
def shutters(a):
    """All pairs that are switched on, on the Bakehouse piece."""
    if SHOWN['left_front']:inside(a)
    for key in OUTSIDE:
        if SHOWN[key]:outside(a,key)
    for key in REVEALS:
        if SHOWN[key]:reveal(a,key)
    a.mesh.flush()


# ---------------------------------------------------- boards of the shop front
class Leaning(Leaf):
    """A loose board that leans back by `lean` metres for each metre of height."""
    GAP=0.;lean=0.
    def pt(self,x,y,z):
        q=Leaf.pt(self,x,y,z);return (q[0],q[1]-self.lean*z,q[2])
def boards(a):
    """Five closing boards on edge against the inner side of the left edge pier,
    between the threshold and the folded shop leaf. The first touches the pier's
    base moulding and its shaft, each of the others the one behind it, a little
    farther out at the foot. They stand closer to the pier than a visitor can."""
    f=own(a,'MeseShopBoards');rng=f.rng
    foot,head=-4.7805,-4.8685                                     # back of the first board: at the floor, and at 2.09 m (the shaft)
    for i in range(5):
        w,h,t=rng.uniform(.265,.300),rng.uniform(2.05,2.12),rng.uniform(.030,.035)
        q=f.sub(foot,-.030+rng.uniform(-.012,.008),-.001,-90.+rng.uniform(-1.2,1.2));l=Leaning(q,w,h,1.,1.,rng,rng.uniform(.60,.76))
        l.lean=(foot-head)/2.09;l.wind*=.35;l.bow*=.4
        l.board(0.,h,0.,w,0.,t,l.tone,cup=rng.uniform(-.0012,.0012),r=.0045,rough=.003)
        foot+=t+rng.uniform(.006,.016);head+=t+.0045
    a.mesh.flush()

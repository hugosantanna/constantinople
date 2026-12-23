"""Original household, stable, spring and garden objects. Repeated items share mesh data."""
import math, random
from kit import *
TIM='M_Chestnut_Sawn';PLK='M_Plank_Weathered';POT='M_Clay_Pottery';WIC='M_Wicker_Hazel';LIN='M_Linen_Wool';IRON='M_Iron_Forged';STR='M_Straw_Dry'
F0,F1=.26,3.32
_lib={}
def lib(name,fn):
    if name not in _lib: m=MB(sum(map(ord,name))); fn(m); _lib[name]=mesh('SM_'+name,m)
    return _lib[name]
def pebble(m,c,r):
    n=7; q=[m.r.uniform(.75,1.2) for _ in range(n)]; a=m.r.random()*6; f=lambda k,s:(c[0]+math.cos(a+k*6.283/n)*r*s*q[k],c[1]+math.sin(a+k*6.283/n)*r*s*q[k])
    v=[(*f(k,1),c[2]-r*.2) for k in range(n)]+[(*f(k,.62),c[2]+r*.42) for k in range(n)]+[(c[0],c[1],c[2]+r*.52)]
    m.add(v,[[k,(k+1)%n,n+(k+1)%n,n+k] for k in range(n)]+[[n+k,n+(k+1)%n,2*n] for k in range(n)],np.array(v)[:,:2]+np.array(v)[:,2:]*.7,'M_Limestone_Rubble',m.shade(.2,.05,.86),True)
# --- library shapes, origin at base centre
def barrel(m):
    n=14; H=.84; R=lambda z:.245+.065*math.sin(math.pi*z/H)
    for k in range(n):
        a,b=2*math.pi*(k+.02)/n,2*math.pi*(k+.98)/n; zs=np.linspace(0,H,6); v=[];uv=[]
        for z in zs:
            for t in (a,(a+b)/2,b): v.append((R(z)*math.cos(t),R(z)*math.sin(t),z)); uv.append((z+k*.37,t*.28))
        m.add(v,[[3*i+j,3*i+j+1,3*i+j+4,3*i+j+3] for i in range(5) for j in range(2)],np.array(uv),TIM,m.shade(.12,.03,.88),True)
    m.lathe((0,0,0),[(.225,H),(.225,H-.035),(0,H-.035)],PLK,(.72,.7,.66),n*2,smooth=False); m.lathe((0,0,0),[(0,.02),(.24,.02),(.245,0)],PLK,(.5,.5,.5),n*2,smooth=False)
    for z in (.09,.26,.58,.75): m.lathe((0,0,0),[(R(z-.018)+.002,z-.018),(R(z-.018)+.008,z-.018),(R(z+.018)+.008,z+.018),(R(z+.018)+.002,z+.018)],WIC,(.62,.55,.48),n*2,smooth=False)
def pot(prof,handles=0,hz=(0,0),hr=0,tint=(.95,.93,.9),seg=20):
    def f(m):
        m.lathe((0,0,0),prof,POT,tint,seg,colf=lambda t,a:.92+.08*math.sin(3*a+t*7)*(1-t)-(.14 if t<.12 else 0))
        for k in range(handles):
            a=math.pi*k; c,s=math.cos(a),math.sin(a); r0,r1=hr; p=[(r0-.012,hz[0]),(r0+.055,hz[0]+.0),(r0+.085,hz[0]*.45+hz[1]*.55),(r1+.05,hz[1]-.01),(r1-.012,hz[1]-.015)][::1]
            m.tube([(r*c,r*s,z) for r,z in p],.0135,POT,tint,7,ruv=.02)
    return f
AMPH=pot([(0,0),(.05,.0),(.075,.03),(.135,.15),(.172,.30),(.165,.42),(.11,.51),(.062,.545),(.052,.62),(.07,.655),(.066,.665),(.045,.655),(.04,.56),(0,.52)],2,(.45,.615),(.14,.055))
PITH=pot([(0,0),(.17,0),(.21,.05),(.32,.30),(.375,.56),(.345,.80),(.255,.93),(.215,.965),(.25,1.0),(.262,1.03),(.24,1.045),(.20,1.03),(.19,.95),(.29,.80),(0,.62)],2,(.70,.86),(.36,.30),(.93,.87,.80),26)
JUG=pot([(0,0),(.055,0),(.09,.06),(.105,.13),(.09,.20),(.05,.245),(.043,.285),(.056,.315),(.05,.32),(.036,.29),(0,.24)],1,(.15,.30),(.10,.048),(.98,.93,.86),16)
BOWL=pot([(0,0),(.05,0),(.055,.012),(.10,.045),(.12,.075),(.115,.078),(.09,.05),(0,.022)],seg=16)
COOK=pot([(0,0),(.09,.012),(.14,.07),(.15,.13),(.125,.19),(.115,.205),(.13,.225),(.122,.23),(.10,.205),(0,.12)],2,(.13,.205),(.145,.115),(.42,.36,.33),18)
def basket(m,R=.2,H=.24):
    rows=9; seg=36
    for k in range(rows): z=.012+k*(H-.03)/(rows-1); r=R*(.8+.2*z/H); m.tube([((r+.007*(-1)**(j+k))*math.cos(2*math.pi*j/seg),(r+.007*(-1)**(j+k))*math.sin(2*math.pi*j/seg),z) for j in range(seg+1)],.0125,WIC,m.shade(.14,.04,.92),5,False)
    for j in range(18): a=2*math.pi*(j+.25)/18; m.tube([(R*.8*math.cos(a),R*.8*math.sin(a),0),(R*1.0*math.cos(a),R*1.0*math.sin(a),H)],.006,WIC,(.8,.76,.7),5)
    m.lathe((0,0,0),[(0,.01),(R*.8,.01)],WIC,(.55,.5,.42),18,smooth=False)
    for s in (-1,1): m.tube([(R*math.cos(t)*s*1.0,R*.38*math.sin(t*2-math.pi/2)*0+(-.07+.14*k/6),H+.06*math.sin(math.pi*k/6)) for k,t in enumerate([0]*7)],.009,WIC,(.8,.75,.65),6)
def sack(m):
    m.lathe((0,0,0),[(0,0),(.17,.0),(.225,.06),(.235,.22),(.21,.40),(.12,.50),(.055,.535),(.05,.55),(.085,.60),(.07,.605),(0,.56)],LIN,(.70,.60,.42),18,colf=lambda t,a:.88+.12*math.sin(5*a+8*t)); m.lathe((0,0,0),[(.058,.532),(.066,.54),(.058,.55)],WIC,(.6,.5,.4),10)
    m.v=[a*[1+.0,.82,1]+np.c_[.012*np.sin(9*a[:,2]+7*a[:,1]),0*a[:,0],0*a[:,0]] for a in m.v]
def bucket(m):
    n=12
    for k in range(n):
        a,b=2*math.pi*(k+.03)/n,2*math.pi*(k+.97)/n; v=[(r*math.cos(t),r*math.sin(t),z) for r,z in((.13,0),(.165,.28)) for t in(a,b)]; m.add(v,[[0,1,3,2]],np.array([(0,a*.15),(0,b*.15),(.28,a*.15),(.28,b*.15)]),TIM,m.shade(.12)); m.add([V(*p)*[.9,.9,1] for p in v],[[2,3,1,0]],np.array([(0,a*.15),(0,b*.15),(.28,a*.15),(.28,b*.15)]),TIM,(.5,.48,.45))
        m.add([v[2],v[3],V(*v[3])*[.9,.9,1],V(*v[2])*[.9,.9,1]],[[0,1,2,3]],np.array([(0,0),(.08,0),(.08,.02),(0,.02)]),TIM,(.9,.88,.85))
    m.lathe((0,0,0),[(0,.02),(.12,.02)],PLK,(.5,.5,.5),12,smooth=False)
    for z,r in ((.05,.139),(.22,.16)): m.lathe((0,0,0),[(r,z-.012),(r+.006,z-.012),(r+.008,z+.012),(r,z+.012)],IRON,(.8,.8,.8),24,smooth=False)
    m.tube([(.168*math.cos(t),.02*math.sin(t),.25+.17*math.sin(t)) for t in np.linspace(0,math.pi,11)],.006,IRON,seg=6)
def stool(m):
    m.lathe((0,0,.40),[(0,0),(.16,0),(.17,.015),(.165,.04),(0,.045)],PLK,(.9,.88,.84),14,smooth=False)
    for k in range(3): a=2.1*k; m.beam((.09*math.cos(a),.09*math.sin(a),.41),(.17*math.cos(a),.17*math.sin(a),0),.035,.035,TIM)
def benchf(L=1.1):
    def f(m):
        m.beam((-L/2,0,.43),(L/2,0,.43),.29,.05,PLK,cham=.012,seg=5,wob=.003)
        for s in (-1,1):
            for t in (-1,1): m.beam((s*(L/2-.17),t*.07,.42),(s*(L/2-.10),t*.12,0),.05,.05,TIM)
    return f
def tablef(L=1.5,Wd=.76):
    def f(m):
        for k in range(4): y=-Wd/2+(k+.5)*Wd/4; m.beam((-L/2,y,.735),(L/2+m.r.uniform(-.01,.01),y,.735),Wd/4-.004,.042,PLK,m.shade(.1,.03,.92),cham=.008)
        for s in (-1,1):
            m.beam((s*(L/2-.2),-Wd/2+.05,.69),(s*(L/2-.2),Wd/2-.05,.69),.07,.05,TIM); m.beam((s*(L/2-.2),0,.10),(s*(L/2-.2),0,.67),.09,.14,TIM,up=Y_); m.beam((s*(L/2-.2),-Wd/2+.06,.06),(s*(L/2-.2),Wd/2-.06,.06),.09,.10,TIM,cham=.02)
        m.beam((-L/2+.2,0,.30),(L/2-.2,0,.30),.05,.10,TIM)
    return f
X_,Y_,Z_=V(1,0,0),V(0,1,0),V(0,0,1)
def chest(m):
    for z in (.13,.29,.43):
        for y in (-.24,.24): m.beam((-.72,y,z),(.72,y,z),.03,.148,PLK,cham=.005)
        for x in (-.71,.71): m.beam((x,-.24,z),(x,.24,z),.03,.148,PLK,cham=.005)
    for x in (-.71,.71):
        for y in (-.24,.24): m.beam((x,y,0),(x,y,.52),.07,.07,TIM,up=Y_)
    m.beam((-.76,0,.545),(.76,0,.545),.54,.045,PLK,cham=.012); m.box((-.05,-.266,.36),(.05,-.254,.5),IRON)
    for x in (-.45,.45): m.box((x-.02,-.264,.06),(x+.02,-.256,.52),IRON); m.box((x-.02,-.275,.566),(x+.02,.27,.573),IRON)
def bed(m):
    for x in (-.44,.44):
        m.beam((x,-.95,.30),(x,.95,.30),.06,.12,TIM)
        for y in (-.95,.95): m.beam((x,y,0),(x,y,.72 if y>0 else .5),.07,.07,TIM,up=Y_)
    for y in (-.95,.95): m.beam((-.44,y,.34),(.44,y,.34),.05,.16,PLK)
    m.beam((-.44,.95,.58),(.44,.95,.58),.04,.18,PLK)
    def soft(x0,x1,y0,y1,z,h,mat,col,amp=.012,nx=10,ny=18):
        v=[];uv=[]
        for i in range(nx+1):
            for j in range(ny+1): u,w=i/nx,j/ny; e=min(1,8*u*(1-u))**.5*min(1,10*w*(1-w))**.5; v.append((x0+(x1-x0)*u,y0+(y1-y0)*w,z+h*e+amp*math.sin(9*u+5*w)*math.sin(11*w+2*u)*e)); uv.append((v[-1][0],v[-1][1]))
        m.add(v,[[i*(ny+1)+j,(i+1)*(ny+1)+j,(i+1)*(ny+1)+j+1,i*(ny+1)+j+1] for i in range(nx) for j in range(ny)],np.array(uv),mat,col,True)
    soft(-.42,.42,-.93,.93,.33,.16,LIN,(.88,.83,.7)); soft(-.32,.32,.55,.88,.45,.12,LIN,(.95,.92,.85)); soft(-.47,.47,-.94,.30,.36,.165,LIN,(.52,.23,.17),.016)
    for y in (-.55,-.42,-.1,.03): soft(-.465,.465,y,y+.05,.365,.165,LIN,(.80,.62,.30),.016,10,2)
def onion(m):
    m.tube([(0,0,0),(.01,0,-.25),(0,0,-.62)],.008,STR,(.8,.7,.5),5)
    for k in range(15): a=k*2.4; z=-.12-.036*k; c=V(.045*math.cos(a),.045*math.sin(a),z); m.lathe(c,[(0,-.034),(.026,-.024),(.034,0),(.022,.024),(.005,.045),(0,.05)],POT,(.98,.80,.62) if k%4 else (.75,.45,.45),8)
def loaf(m): m.lathe((0,0,0),[(0,0),(.09,.0),(.115,.025),(.09,.055),(.03,.07),(0,.07)],POT,(1,.95,.72),14,colf=lambda t,a:.85+.15*math.cos(4*a)*t)
def logpile(m,L=1.1,rows=5):
    for r in range(rows):
        for k in range(9-r%2):
            y=-.5+.115*k+(.057 if r%2 else 0); z=.055+r*.098; R=m.r.uniform(.043,.056); a=m.r.random()*6; o=m.r.uniform(-.03,.03); n=7; q=[m.r.uniform(.8,1.12) for _ in range(n)]
            m.tube([(-.21+o,y,z),(.21+o,y,z)],R,'M_Bark_Grey',m.shade(.12,.04,.85),8,False);
            for s in (-1,1): f=list(range(8)); m.add([(s*.211+o,y+R*math.cos(2*math.pi*j/8),z+R*math.sin(2*math.pi*j/8)) for j in range(8)],[f if s>0 else f[::-1]],np.array([(j*.01,R*math.sin(j*.785)) for j in range(8)]),PLK,m.shade(.08,.02,.98))
def mound(m,rx,ry,h,seed=0,n=170,flat=2.):
    N=24;K=8;v=[(0,0,h)];uv=[(0,0)]
    for i in range(1,K+1):
        t=i/K
        for j in range(N): a=2*math.pi*j/N; q=1+.09*math.sin(3*a+seed)+.06*math.sin(7*a+2*seed); z=h*(1-t**flat)+.035*math.sin(5*a+9*t+seed)*(t<1)*min(1,h*3); v.append((rx*t*q*math.cos(a),ry*t*q*math.sin(a),z)); uv.append((v[-1][0]*1.2,v[-1][1]*1.2+z))
    F=[[0,1+j,1+(j+1)%N] for j in range(N)]+[[1+(i-1)*N+j,1+i*N+j,1+i*N+(j+1)%N,1+(i-1)*N+(j+1)%N] for i in range(1,K) for j in range(N)]; m.add(v,F,np.array(uv),STR,(.92,.88,.78),True)
    for k in range(n):
        a=m.r.random()*6.283; t=math.sqrt(m.r.random())*1.04; p=V(rx*t*math.cos(a),ry*t*math.sin(a),max(0,h*(1-t**flat))+.012); L=m.r.uniform(.12,.3); b=m.r.random()*6.283; d=V(math.cos(b),math.sin(b),m.r.uniform(-.25,.45)*min(1,h*3)); m.beam(p-d*L/2,p+d*L/2,.005,.003,STR,m.shade(.15,.04,.95),cham=.0004)
def shelfunit(m,L=2.2,levels=(.55,1.05,1.5),d=.32):
    for z in levels: m.beam((-L/2,0,z),(L/2,0,z),d,.035,PLK,cham=.006,seg=3,wob=.002)
    for x in (-L/2+.12,0,L/2-.12):
        for y in (-d/2+.03,d/2-.03): m.beam((x,y,0),(x,y,levels[-1]+.12),.05,.05,TIM,up=Y_)
def linen(m,F1):
    for (y0,w,dr,c) in ((22.05,.62,.62,(.95,.93,.88)),(22.76,.18,.40,(.60,.30,.24)),(24.72,.80,.70,(.86,.83,.74))):
        n=14; ys=np.linspace(y0,y0+w,n); pr=[(-.055,-dr),(-.054,-dr*.6),(-.052,-.2),(-.05,.0),(0,.036),(.05,.0),(.052,-.2),(.054,-dr*.55),(.056,-dr*.8)]; v=[];uv=[]
        for i,(a,b) in enumerate(pr):
            for j,yy in enumerate(ys): am=.022*max(0,-b); v.append((18.1+a+(math.copysign(am,a) if a else 0)*(1+math.sin(j*1.7+b*2)),yy+.01*math.sin(5*b+j),F1+.98+b)); uv.append((yy,i*.12))
        m.add(v,[[i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j] for i in range(len(pr)-1) for j in range(n-1)],np.array(uv),LIN,c,True)
CNT={}
def place(P,name,fn,p,rz=0.,sc=1.):
    d=lib(name,fn); CNT[name]=CNT.get(name,0)+1; return put(f'PROP_{name}_{CNT[name]:02d}',d,P,p,rz,sc)
def cottage_room(n,R,z,P,CO):
    x0,y0,x1,y1=[R[0]+.36,R[1]+.36,R[2]-.36,R[3]-.36]; ym=(y0+y1)/2
    place(P,'Bed',bed,(x0+.52,y1-1.02,z)); ucx(f'PROP_CottageBed{n}',bx((x0+.05,y1-2.0,z),(x0+1.,y1-.05,z+.5)),CO)
    place(P,'TableSmall',tablef(1.05,.62),(x0+2.1,y1-.42,z)); place(P,'Stool',stool,(x0+2.1,y1-1.05,z)); place(P,'Bowl',BOWL,(x0+2.0,y1-.40,z+.757)); place(P,'Jug',JUG,(x0+2.4,y1-.34,z+.757),n); place(P,'Loaf',loaf,(x0+1.75,y1-.45,z+.757),n)
    h=MB(200+n); hx,hy=x0+.55,y0+.42
    for k in range(10): a=k*.628; h.cbox((hx+.36*math.cos(a)-.09,hy+.30*math.sin(a)-.08,z-.02),(hx+.36*math.cos(a)+.09,hy+.30*math.sin(a)+.08,z+h.r.uniform(.12,.17)),'M_Limestone_Rubble',h.shade(.15,.04,.7),.025)
    h.lathe((hx,hy,z),[(.30,.05),(0,.075)],'M_Charcoal_Soot',(.9,.9,.9),14)
    for k in range(5): a=k*1.26+.3; h.tube([(hx+.2*math.cos(a),hy+.2*math.sin(a),z+.07),(hx,hy,z+.13)],.025,'M_Charcoal_Soot',(.8,.7,.6),7)
    h.beam((x0+1.4,y0+.06,z+1.35),(x0+2.6,y0+.06,z+1.35),.24,.03,PLK)
    for x in (x0+1.5,x0+2.5): h.beam((x,y0+.02,z+1.12),(x,y0+.2,z+1.33),.035,.035,TIM)
    put(f'SM_CottageHearth_C{n+1}',h,P); place(P,'CookPot',COOK,(hx,hy,z+.13),n); place(P,'Bowl',BOWL,(x0+1.7,y0+.10,z+1.366)); place(P,'Jug',JUG,(x0+2.1,y0+.11,z+1.366),2); place(P,'Basket',basket,(x0+1.45,y0+.3,z))
def fence(P,CO,DR,gz,R,h):
    x0,y0,x1,y1=R; m=MB(77); GX=(25.45,26.25)
    runs=[((x0,y0),(x1,y0)),((x1,y0),(x1,y1)),((x1,y1),(GX[1],y1)),((GX[0],y1),(x0,y1)),((x0,y1),(x0,y0))]
    def panel(m,p,q,zf,h,seed,posts=True):
        p,q=V(*p),V(*q); L=np.linalg.norm(q-p); d=(q-p)/L; s=V(-d[1],d[0]); n=max(2,round(L/.42)); step=L/n
        for k in range(n+1):
            a=p+d*step*k; big=k%3==0 or k==n; m.tube([(*a,zf(*a)-.18*posts),(*(a+s*m.r.uniform(-.008,.008)),zf(*a)+h*.5),(*(a+s*m.r.uniform(-.014,.014)),zf(*a)+h+(m.r.uniform(.05,.12) if big else m.r.uniform(-.05,.02)))],[.03,.028,.022] if big else [.017,.016,.013],'M_Bark_Grey' if big else WIC,m.shade(.12,.04,.85),7)
        rows=int((h-.14)/.043)
        for r in range(rows):
            N=n*4; z=.05+r*.043; m.tube([(*(p+d*L*t/N+s*(.026*math.cos(math.pi*t/4+math.pi*(r%2)))),zf(*(p+d*L*t/N))+z+.006*math.sin(t*.9+r*2.3)) for t in range(N+1)],m.r.uniform(.0125,.0185),WIC,m.shade(.2,.06,.86),5,False)
    for i,(p,q) in enumerate(runs):
        panel(m,p,q,gz,h,i); d=nrm(V(*q)-V(*p)); s=V(-d[1],d[0])*.04; zz=min(gz(*p),gz(*q)); ucx('SM_Garden_Fence',[(*(V(*a)+w*s),z) for a in(p,q) for w in(-1,1) for z in(zz-.1,zz+h+.05)],CO)
    put('SM_Garden_Fence',m,P); g=MB(78); zb=gz(GX[0],y1); panel(g,(.03,0),(GX[1]-GX[0]-.03,0),lambda x,y:.05,h-.1,9,False); put('SM_Garden_Hurdle_Leaf',g,DR,(GX[0],y1,zb),0,hinge_axis='local Z',closed_rot_z_deg=0.,open_delta_deg=-95.,kind='garden hurdle',schedule_index=-1,saved_state='closed')
def dress(P,CO,gz):
    r=random.Random(5); T=F0
    # store
    for i,(x,y) in enumerate(((20.83,21.35),(20.84,22.05),(20.82,22.76))): place(P,'Barrel',barrel,(x,y,T),i*1.3)
    for i,(x,y) in enumerate(((20.93,25.08),(21.76,25.1))): place(P,'Pithos',PITH,(x,y,T),.6*i)
    for i,(x,y) in enumerate(((22.42,25.32),(22.78,25.30),(23.16,25.33),(23.52,25.30))): place(P,'Amphora',AMPH,(x,y,T),.4+i)
    s=lib('ShelfUnit',shelfunit); put('PROP_StoreShelf',s,P,(25.74,22.7,T),math.pi/2)
    for i,(y,z,fn,nm) in enumerate(((21.9,.57,JUG,'Jug'),(22.2,.57,JUG,'Jug'),(23.3,.57,basket,'Basket'),(22.05,1.07,BOWL,'Bowl'),(22.35,1.07,BOWL,'Bowl'),(22.95,1.07,COOK,'CookPot'),(23.45,1.07,JUG,'Jug'),(22.2,1.52,basket,'Basket'),(23.2,1.52,JUG,'Jug'))): place(P,nm,fn,(25.74,y,T+z-.0),i,.72 if nm=='Basket' else 1)
    for i,(x,y) in enumerate(((25.55,24.35),(25.15,24.75),(25.6,24.95))): place(P,'Sack',sack,(x,y,T),i*1.1)
    for i,x in enumerate((21.75,22.0,24.75)): place(P,'OnionString',onion,(x,21.2+.2*i,3.10),i)
    place(P,'Stool',stool,(24.35,23.3,T)); place(P,'Basket',basket,(24.55,25.1,T),1)
    for (a,b,h,n) in (((20.5,21.05),(21.15,23.05),.84,'Barrels'),((20.55,24.7),(23.7,25.5),.9,'Jars'),((25.55,21.55),(25.92,23.85),1.65,'Shelf'),((24.95,24.1),(25.85,25.2),.6,'Sacks')): ucx('PROP_Store'+n,bx((*a,T),(*b,T+h)),CO)
    # cool store
    place(P,'Pithos',PITH,(18.92,22.42,T)); place(P,'Pithos',PITH,(19.62,22.42,T),1.,.86); put('PROP_CoolShelf',lib('ShelfUnitShort',lambda m:shelfunit(m,1.4)),P,(19.2,25.36,T))
    for i,(x,z) in enumerate(((18.75,.57),(19.1,.57),(19.5,1.07),(18.8,1.07),(19.2,1.52))): place(P,('Bowl','Jug')[i%2],(BOWL,JUG)[i%2],(x,25.36,T+z),i)
    ucx('PROP_CoolJars',bx((18.5,22.0,T),(19.98,22.8,T+1)),CO); ucx('PROP_CoolShelf',bx((18.5,25.2,T),(19.9,25.52,T+1.65)),CO)
    # living room
    U=F1; place(P,'Table',tablef(),(24.35,20.55,U)); place(P,'Bench',benchf(1.25),(24.35,19.85,U)); place(P,'Stool',stool,(23.95,21.25,U)); place(P,'Stool',stool,(24.75,21.22,U),1)
    for i,(fn,nm,x,y) in enumerate(((BOWL,'Bowl',24.0,20.45),(BOWL,'Bowl',24.62,20.7),(JUG,'Jug',24.95,20.48),(loaf,'Loaf',24.32,20.62))): place(P,nm,fn,(x,y,U+.757),i)
    place(P,'Bed',bed,(25.58,22.65,U)); put('PROP_Chest',lib('Chest',chest),P,(25.02,25.38,U)); place(P,'CookPot',COOK,(22.7,23.46,U+.19)); place(P,'Basket',basket,(21.95,23.75,U)); place(P,'Jug',JUG,(24.65,25.38,U+.57),2); place(P,'Bowl',BOWL,(25.3,25.36,U+.57))
    m=MB(301)   # upright loom, pegs and shelf, all by hand
    for x in (20.72,21.92): m.beam((x,25.02,U),(x,25.50,U+1.92),.07,.07,TIM,up=Y_); m.beam((x,25.55,U),(x,25.48,U+1.5),.05,.05,TIM,up=Y_)
    f=lambda z:25.02+.25*z; m.beam((20.62,f(1.8),U+1.8),(22.02,f(1.8),U+1.8),.07,.07,TIM); m.beam((20.72,f(.75)-.05,U+.75),(21.92,f(.75)-.05,U+.75),.035,.035,TIM)
    v=[(20.86+.92*i/8,f(1.76-.1*j)-.045,U+1.76-.1*j) for j in range(9) for i in range(9)]; col=np.array([(.74,.34,.24) if j%4==1 else (.88,.80,.62) for j in range(9) for i in range(9)]); m.add(v,[[j*9+i+9,j*9+i+10,j*9+i+1,j*9+i] for j in range(8) for i in range(8)],np.array(v)[:,[0,2]],LIN,col)
    for i in range(24): x=20.88+.038*i; m.tube([(x,f(.96)-.045,U+.96),(x,f(.75)-.075,U+.72),(x,f(.75)-.06,U+.30)],.0022,LIN,(.85,.8,.7),4,False); m.lathe((x,f(.75)-.06,U+.25),[(0,0),(.016,.012),(.018,.03),(.01,.048),(0,.05)],POT,(.9,.85,.8),6) if i%2 else None
    m.beam((23.3,18.86,U+1.86),(24.5,18.86,U+1.86),.09,.03,TIM)
    for k in range(4): m.beam((23.45+.3*k,18.86,U+1.86),(23.45+.3*k,19.0,U+1.90),.022,.022,TIM)
    v=[(23.75+.05*math.sin(i*1.3)+.075*(i-4)*(.35+.65*j/7),18.98+.03*math.sin(i*1.9+j*.3),U+1.90-.13*j) for j in range(8) for i in range(9)]; m.add(v,[[j*9+i,j*9+i+1,j*9+i+10,j*9+i+9] for j in range(7) for i in range(8)],np.array(v)[:,[0,2]],LIN,(.36,.40,.46),True)
    n=16; v=[(21.5+1.5*i/n,20.0+1.0*j/8,U+.006+.004*math.sin(i*1.1+j)) for j in range(9) for i in range(n+1)]; col=np.array([(.55,.25,.19) if (i in(0,1,n-1,n) or j in(0,8)) else (.82,.72,.52) if (i+j)%4 else (.42,.42,.40) for j in range(9) for i in range(n+1)]); m.add(v,[[j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i] for j in range(8) for i in range(n)],np.array(v)[:,:2],LIN,col)
    put('SM_LivingRoom_LoomAndCloth',m,P)
    for a,b,h,n in (((23.6,20.15),(25.12,20.95),.76,'Table'),((23.72,19.7),(24.98,20.0),.45,'Bench'),((25.1,21.7),(26.1,23.65),.5,'Bed'),((24.25,25.1),(25.8,25.66),.57,'Chest'),((20.62,25.0),(22.02,25.6),1.9,'Loom')): ucx('PROP_Living'+n,bx((*a,U),(*b,U+h)),CO)
    # gallery
    place(P,'Stool',stool,(18.55,25.35,U)); place(P,'Basket',basket,(19.55,25.5,U),2); place(P,'OnionString',onion,(19.80,24.0+.0,5.55),1)
    # yard edge, under the stair
    place(P,'Amphora',AMPH,(22.62,18.22,T),.3); place(P,'Amphora',AMPH,(26.17,18.20,T),1.3); place(P,'Barrel',barrel,(20.18,18.12,T),.4); place(P,'Bench',benchf(1.05),(23.72,18.25,T)); place(P,'Basket',basket,(24.42,18.22,T),.7)
    put('PROP_Firewood',lib('Firewood',logpile),P,(19.05,21.22,T),math.pi/2); ucx('PROP_Firewood',bx((18.5,21.0,T),(19.6,21.45,T+.5)),CO); ucx('PROP_YardBench',bx((23.18,18.1,T),(24.26,18.4,T+.46)),CO); ucx('PROP_YardBarrel',bx((19.9,17.82,T),(20.46,18.42,T+.84)),CO)
    # stable
    m=MB(302); q=MB(303); mound(q,1.08,2.05,.05,1,420,6.); q.v=[a+V(27.72,21.6,T) for a in q.v]; m.merge(q)
    for (cx,w) in ((27.8,.76),(30.22,.76)): q=MB(304); mound(q,w,.24,.20,cx,70,3.); q.v=[a+V(cx,23.83,T+.50) for a in q.v]; m.merge(q)
    q=MB(305); mound(q,.92,1.05,1.15,2,420,1.7); q.v=[a+V(30.12,22.15,T) for a in q.v]; m.merge(q); put('SM_Byre_StrawAndHay',m,P); ucx('SM_Byre_StrawAndHay',[(30.12+.85*math.cos(a),22.15+.95*math.sin(a),T) for a in np.linspace(0,6.28,9)]+[(30.12,22.15,T+1.1)],CO)
    m=MB(306)
    for y in (20.3,20.62): m.beam((26.38,y,1.94),(26.56,y,1.98),.035,.035,TIM)
    m.tube([(26.52+.012*math.sin(t*3),20.3+.10*math.sin(t),1.72+.22*math.cos(t)) for t in np.linspace(0,12.5,50)],.010,WIC,(.75,.62,.45),6); m.tube([(26.53,20.62+.07*math.sin(t),1.80+.17*math.cos(t)) for t in np.linspace(0,6.28,20)],.012,TIM,(.55,.38,.28),6); m.tube([(26.53,20.55,1.8),(26.54,20.56,1.45),(26.53,20.6,1.1)],.009,TIM,(.55,.38,.28),6)
    a,b=V(31.05,20.9,T),V(31.15,21.2,T+1.75); m.tube([a+(b-a)*.28,b],.015,TIM,(1,.92,.82),8)
    for s in (-1,0,1): m.tube([a+(b-a)*.28,a+(b-a)*.24+V(0,.09*s,0),a+V(-.05,.10*s,0)],[.011,.009,.005],TIM,(.9,.82,.7),6)
    m.tube([(29,21.2,T+1.2),(28.93,21.2,T+1.17),(28.92,21.2,T+1.08),(29.0,21.2,T+1.03)],.008,IRON,seg=6)
    # broom by the service door
    m.tube([(26.02,18.42,T+.42),(26.06,18.47,T+1.45)],.013,TIM,seg=8)
    for k in range(40): an=k*2.4; w=.012*math.sqrt(k); m.beam((26.02+w*.3*math.cos(an),18.42+w*.2*math.sin(an),T+.46),(26.0+w*math.cos(an),18.38+w*.6*math.sin(an),T+.01),.004,.004,STR,(.8,.7,.52),cham=.0005)
    # drinking cup on its cord, clear of the basin
    cu=V(11.68,8.6,1.55); m.lathe(cu,[(0,-.045),(.032,-.045),(.043,-.02),(.046,.03),(.041,.03),(.037,-.015),(0,-.035)],TIM,(1,.9,.78),14); m.tube([cu+V(-.042,0,.02),cu+V(-.02,0,.07),(11.655,8.6,1.672),(11.66,8.6,1.66),cu+V(.012,0,.075),cu+V(.043,0,.02)],.0035,WIC,(.7,.6,.45),5)
    put('SM_ToolsAndTack',m,P)
    place(P,'Bucket',bucket,(26.78,19.25,T),.6); place(P,'Barrel',barrel,(30.85,19.55,T),2.); place(P,'Basket',basket,(30.9,20.25,T)); ucx('PROP_ByreBarrel',bx((30.55,19.25,T),(31.15,19.85,T+.84)),CO)
    # spring and cottage fronts: foreground schedule, issue 2
    import ground as S
    f=S.D['foreground']; hw=lambda x,y: gz(x,y)+(.020 if float(S.ddrain(x,y))<.13 else 0)
    for (x,y),(nm,fn,sc,rz) in zip(f['basin_accessories_XY'],(('Amphora',AMPH,1,.5),('Jug',JUG,1,1.2),('Basket',basket,.9,.3),('Bucket',bucket,1,1.))): place(P,nm,fn,(x,y,gz(x,y)),rz,sc)
    for (x,y),(nm,fn,sc,rz) in zip(f['pot_positions_XY'],(('Amphora',AMPH,1,.2),('Basket',basket,.88,0),('Amphora',AMPH,1,1.),('Jug',JUG,1,.3),('Amphora',AMPH,1,.6),('Basket',basket,.88,1))): place(P,nm,fn,(x,y,hw(x,y)),rz,sc)
    for i,(p,q) in enumerate(f['bench_axis_XY']):
        c=((p[0]+q[0])/2,(p[1]+q[1])/2); L=math.dist(p,q); z=max(gz(*p),gz(*q),gz(*c)); place(P,'Bench',benchf(1.05),(*c,z-.01),math.atan2(q[1]-p[1],q[0]-p[0]),(L/1.09,1,1))
        if i==0: place(P,'Bowl',BOWL,(c[0]+.18,c[1]-.05,z+.446))

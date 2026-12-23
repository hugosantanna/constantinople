"""Original trade goods, tools, furniture, boats and cloth. Each builder returns one MB in its own local metres."""
import math,numpy as np
from kit import *
from arch import *
pi=math.pi
def amphora(v=0,seal=True):
    m=MB('amph%d'%v);H=[.92,.84,.98][v];w=[.205,.225,.185][v]
    p=[(0,0),(.045,0),(.06,.04),(w*.62,H*.16),(w*.93,H*.34),(w,H*.50),(w*.94,H*.62),(w*.62,H*.75),(.062,H*.83),(.055,H*.93),(.078,H*.95),(.078,H),(.052,H),(.048,H*.90),(0,H*.88)]
    t=[.6,.65,.7,.86,.95,1,1,.98,.94,.9,.95,1,.7,.3,.2];mt=('Clay','ClayPale','Clay')[v];tn=np.array(t)[:,None]*np.array([[.98,.90,.82],[1,.95,.86],[.72,.62,.55]])[v];tn[5:8]*=[.86,.84,.80];m.lathe(p,mt,14,tints=tn)
    if seal:
        m.lathe([(.082,H-.035),(.086,H-.005),(.070,H+.022),(.03,H+.034),(0,H+.034)],'Weave' if v==1 else 'ClayPale',12,tint=(.80,.68,.50)if v==1 else(.95,.92,.86));m.tube([(.084*math.cos(q),.084*math.sin(q),H-.028+.004*math.sin(3*q))for q in np.linspace(0,2*pi,13)],.007,'Rope',5,.9,False)
    if v!=0:
        for k in range(3):m.tube([((w*.62+.03*k+.012)*math.cos(q),(w*.62+.03*k+.012)*math.sin(q),H*.155+.05*k+.006*math.sin(q*2))for q in np.linspace(0,2*pi,17)],.014,'Rope',5,.85-.08*k,False)
    for s in(1,-1):m.tube([(s*.055,0,H*.92),(s*.135,0,H*.915),(s*.165,0,H*.84),(s*(w*.62+.03),0,H*.735),(s*w*.60,0,H*.71)],.017,mt,6,.85)
    return m
def jug():
    m=MB('jug');m.lathe([(0,0),(.07,0),(.105,.08),(.11,.15),(.05,.24),(.04,.29),(.055,.31),(.04,.31),(.035,.27),(0,.26)],'Clay',12,tint=(.9,.72,.6));m.tube([(.045,0,.29),(.12,0,.27),(.13,0,.20),(.10,0,.16)],.010,'Clay',5,.85);return m
def lamp():
    m=MB('lamp');m.lathe([(0,0),(.04,0),(.065,.02),(.05,.045),(.02,.05),(0,.045)],'Clay',10,tint=(.85,.66,.55));m.tube([(.05,0,.028),(.09,0,.034),(.10,0,.045)],[.018,.014,.010],'Clay',6,.7);return m
def barrel():
    m=MB('barrel');z=np.linspace(0,.78,9);r=.215+.055*np.sin(z/.78*pi)
    m.lathe(list(zip(r,z)),'TimberFresh',18,vert=True,tint=(.9,.82,.72));m.lathe([(.2,.775),(.2,.745),(0,.745)],'TimberFresh',18,tint=.72);m.lathe([(r[-1],.78),(.2,.78),(.2,.745)],'TimberFresh',18)
    m.lathe([(0,.0),(.2,.0)],'TimberFresh',18,tint=.4)
    for q in(.09,.20,.58,.69):
        rr=.215+.055*math.sin(q/.78*pi)+.004;m.lathe([(rr-.003,q-.018),(rr+.007,q-.017),(rr+.007,q+.017),(rr-.003,q+.018)],'TimberAged',18,tint=(.8,.66,.52),smooth=False)
    return m
def staves():
    """Raised barrel in progress: splayed staves inside a single truss hoop."""
    m=MB('staves');n=17
    for i in range(n):
        a=2*pi*i/n+.02*math.sin(i*3);ri=.23;ro=.30+.012*math.sin(i*2.3);c,s=math.cos(a),math.sin(a)
        m.beam((c*ri,s*ri,.0),(c*ro,s*ro,.80+.02*math.sin(i*5)),.079,.016,'TimberFresh',m.r.uniform(.78,1),up=(c,s,0))
    for q,rr in((.13,.257),(.30,.273)):m.lathe([(rr,q-.02),(rr+.011,q-.018),(rr+.011,q+.018),(rr,q+.02)],'TimberAged',18,tint=.8,smooth=False)
    return m
def hoops():
    m=MB('hoops')
    for i in range(7):
        r=.24+.045*(i%3);g=np.linspace(0,2*pi,21);x=.02+.035*i;m.tube([(x+.02*math.sin(t+i),r*math.cos(t),r+r*math.sin(t))for t in g],.011,'TimberFresh',5,.75+.03*i,False)
    return m
def basket(fill=0):
    m=MB('basket%d'%fill);m.lathe([(0,.01),(.19,0),(.215,.08),(.25,.25),(.265,.42),(.285,.46),(.27,.49),(.245,.46),(.235,.30),(.2,.05)],'Wicker',16,tints=[.5,.6,.8,.95,1,1,.95,.7,.45,.35])
    m.tube([(.265*math.cos(t),.265*math.sin(t),.475+.008*math.sin(9*t))for t in np.linspace(0,2*pi,25)],.019,'Rope',6,.9,False)
    for s in(1,-1):m.tube([(s*.26,-.09,.46),(s*.28,-.07,.56),(s*.285,0,.60),(s*.28,.07,.56),(s*.26,.09,.46)],.015,'Rope',6,.85)
    if fill:
        r=seed('fill',fill);col=[None,(.78,.86,.42),(1,.92,.70),(.92,.62,.42)][fill];mat=['','Leaf','Weave','Clay'][fill];m.lathe([(.24,.38),(.15,.43),(0,.45)],mat,12,tint=np.array(col)*.6)
        for i in range(46):
            a=r.random()*2*pi;q=.215*math.sqrt(r.random());z=.445-.06*(q/.22)**2+r.random()*.016;s=.027;o=np.array([[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]])*s*r.uniform(.8,1.15)*[1.2,1,1]
            m.add(o+[q*math.cos(a),q*math.sin(a),z],[(0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)],mat,tint=np.array(col)*r.uniform(.6,1),smooth=True)
    return m
def pannier():
    """Lidded wicker trunk with a cloth head and rope lashings."""
    m=MB('pannier');m.box((-.46,-.30,.0),(.46,.30,.50),'Wicker',bev=.05)
    P=[[(-.485+.97*i/8,-.325+.65*j/5,.515+.045*math.sin(pi*i/8)*math.sin(pi*j/5)+.006*math.sin(i*3+j*2))for j in range(6)]for i in range(9)]
    m.grid(P,'Weave',tint=(.90,.82,.66),up=True)
    for i in(0,8):m.grid([[(*P[i][j][:2],P[i][j][2])for j in range(6)],[(P[i][j][0],P[i][j][1],.41+.014*math.sin(j*2.1))for j in range(6)]],'Weave',tint=(.8,.72,.58),flip=i==0)
    for j in(0,5):m.grid([[P[i][j]for i in range(9)],[(P[i][j][0],P[i][j][1],.41+.014*math.sin(i*1.9))for i in range(9)]],'Weave',tint=(.8,.72,.58),flip=j==5)
    for x in(-.24,.24):m.tube([(x,-.33,.02),(x,-.345,.45),(x,-.31,.535),(x,0,.575),(x,.31,.535),(x,.345,.45),(x,.33,.02)],.015,'Rope',6,.85)
    m.tube([(-.51,0,.02),(-.51,0,.50),(-.2,0,.58),(.2,0,.58),(.51,0,.50),(.51,0,.02)],.015,'Rope',6,.8);return m
def sack(v=0):
    m=MB('sack%d'%v);P=[];H=.62
    for i in range(9):
        t=i/8;z=H*t;r=.235*(1-.55*max(0,t-.72)/.28)*(.86+.17*math.sin(pi*min(1,t*1.15)));P.append([(r*1.12*math.cos(a)*(1+.05*math.sin(3*a+v)),r*.84*math.sin(a)*(1+.05*math.sin(2*a+t*4)),z+.012*math.sin(4*a+t*7))for a in np.linspace(0,2*pi,17)])
    m.grid(P,'Weave',tint=(.80,.68,.50),flip=True);m.lathe([(.11,H*.985),(.04,H+.02),(.075,H+.08),(.05,H+.11),(0,H+.09)],'Weave',10,tint=(.74,.62,.45));m.lathe([(.0,.002),(.2,.0)],'Weave',10,tint=.4)
    m.tube([(.05*math.cos(t),.05*math.sin(t),H+.022)for t in np.linspace(0,2*pi,9)],.012,'Rope',5,.8,False);return m
def ropecoil(tone=(1,1,1)):
    m=MB('ropecoil');tone=np.array(tone);P=[];N=150
    for i in range(N):
        t=i/N;a=t*2*pi*7.2;l=t*3;k=l%1;r=.21+.23*(k if int(l)%2==0 else 1-k);P.append((r*math.cos(a)*(1+.03*math.sin(a*2.1)),r*math.sin(a),.03+.047*int(l)+.012*math.sin(a*1.7)))
    m.tube(P,.027,'Rope',6,.95*tone);e=A(*P[-1]);m.tube([e,e+A(.1,.06,-.03),e+A(.28,.05,-.115),e+A(.50,.14,-.10)],.027,'Rope',6,.9*tone);return m
def ropehang():
    m=MB('ropehang');
    for j in range(4):m.tube([((.10+.012*j)*math.sin(t),-.02-.014*j,-.24+(.24+.015*j)*math.cos(t))for t in np.linspace(0,2*pi,17)],.012,'Rope',5,.95-.05*j,False)
    m.cyl((0,.05,0),(0,-.10,.01),.013,n=6);return m
def reel():
    m=MB('reel')
    for z in(0,.30):m.lathe([(0,z),(.15,z),(.15,z+.03),(0,z+.03)],'TimberFresh',14,tint=.85,smooth=False)
    z=np.linspace(.03,.30,8);m.lathe([(.105+.012*(i%2),q)for i,q in enumerate(z)],'Rope',14,tint=(1,.94,.8));return m
def stool():
    m=MB('stool');m.lathe([(0,.40),(.17,.40),(.175,.42),(.17,.445),(0,.45)],'TimberAged',12)
    for a in(.5,2.6,4.7):m.beam((.09*math.cos(a),.09*math.sin(a),.41),(.17*math.cos(a),.17*math.sin(a),0),.035,.035,tint=.85)
    return m
def table(L=1.7,W=.66,H=.80,shelf=True,tag='t'):
    m=MB('table'+tag);n=max(2,round(W/.2))
    for i in range(n):m.box((-L/2-.02*(i%2),-W/2+W*i/n+.003,H-.055),(L/2+.015*(i%2),-W/2+W*(i+1)/n-.003,H),'TimberAged',tint=m.r.uniform(.80,1),bev=.007)
    for sx in(1,-1):
        for sy in(1,-1):m.beam((sx*(L/2-.14),sy*(W/2-.09),H-.05),(sx*(L/2-.08),sy*(W/2-.05),0),.075,.075,tint=.8)
        m.beam((sx*(L/2-.12),-W/2+.07,H-.13),(sx*(L/2-.12),W/2-.07,H-.13),.05,.10,tint=.8)
    if shelf:m.box((-L/2+.10,-W/2+.09,.20),(L/2-.10,W/2-.09,.235),'TimberAged',tint=.72)
    return m
def bench():
    m=MB('bench');m.box((-.75,-.15,.41),(.75,.15,.46),'TimberAged',bev=.01)
    for s in(1,-1):m.box((s*.56-.03,-.13,0),(s*.56+.03,.13,.41),'TimberAged',tint=.8)
    m.beam((-.56,0,.2),(.56,0,.2),.03,.07,tint=.8);return m
def shelf():
    """Open store shelf, 1.6 wide, filled with small jars and folded goods."""
    m=MB('shelf')
    for x in(-.8,.8):
        for y in(-.17,.17):m.box((x-.03,y-.03,0),(x+.03,y+.03,1.8),'TimberAged',tint=.8)
    r=seed('shelf')
    for k,z in enumerate((.25,.78,1.28,1.76)):
        m.box((-.82,-.20,z),(.82,.20,z+.035),'TimberAged',tint=.88)
        if k<3:
            x=-.68
            while x<.65:
                g=r.uniform(.055,.10);h=r.uniform(.16,.33);x+=g+.02;q=r.random()
                if q<.75:m.lathe([(0,0),(g*.6,0),(g,h*.4),(g*.9,h*.65),(g*.4,h*.85),(g*.5,h),(g*.35,h),(0,h*.88)],'Clay',10,tint=CLAYS[r.integers(0,7)]*r.uniform(.65,1),M=T(x,r.uniform(-.05,.05),z+.035))
                else:m.box((x-g,-.13,z+.035),(x+g,.13,z+.035+h*.5),'Weave',tint=(.85,.72,.5),bev=.02)
                x+=g+r.uniform(.01,.05)
    return m
def toolrack(v=0):
    m=MB('tools%d'%v);m.box((-.95,0,.42),(.95,.035,.50),'TimberAged',tint=.8);m.box((-.95,0,0),(.95,.03,.06),'TimberAged',tint=.8)
    for i in range(9):
        x=-.82+.205*i;k=(i+v)%5;m.cyl((x,.0,.46),(x,-.055,.47),.009,'TimberAged',n=5)
        if k==0:m.cyl((x,-.04,.48),(x,-.04,.04),.014,n=6,tint=.95);m.box((x-.075,-.062,.38),(x+.075,-.018,.445),'Iron')
        elif k==1:
            m.cyl((x,-.035,.49),(x,-.035,.36),.018,n=6);m.box((x-.028,-.041,.0),(x+.028,-.03,.37),'Iron')
        elif k==2:
            m.box((x-.05,-.036,.03),(x+.05,-.030,.40),'Iron');m.box((x-.03,-.048,.39),(x+.03,-.018,.50),'TimberFresh')
        elif k==3:m.cyl((x,-.04,.49),(x,-.04,.05),.013,n=6);m.add([(x-.10,-.05,.42),(x+.03,-.05,.44),(x+.03,-.05,.38),(x-.12,-.05,.33),(x-.10,-.03,.42),(x+.03,-.03,.44),(x+.03,-.03,.38),(x-.12,-.03,.33)],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'Iron')
        else:m.tube([(x-.06,-.035,.48),(x-.07,-.035,.25),(x,-.035,.10),(x+.07,-.035,.25),(x+.06,-.035,.48)],.010,'Iron',5)
    return m
def horse():
    m=MB('sawhorse');m.beam((-.6,0,.62),(.6,0,.62),.10,.12)
    for x in(-.45,.45):
        for s in(1,-1):m.beam((x,s*.02,.62),(x*1.1,s*.27,0),.06,.06,tint=.8)
    return m
def shavings():
    m=MB('shavings');r=seed('sh')
    for i in range(70):
        a=r.random()*2*pi;q=.75*math.sqrt(r.random());x,y=q*math.cos(a)*1.3,q*math.sin(a);b=r.random()*pi;R=r.uniform(.012,.028);L=r.uniform(.03,.05)
        P=[[(x+R*math.cos(t)*math.cos(b)-w*math.sin(b),y+R*math.cos(t)*math.sin(b)+w*math.cos(b),R*1.02+R*math.sin(t)+.004)for w in(-L/2,L/2)]for t in np.linspace(-1.6,2.9,6)];m.grid(P,'TimberFresh',tint=r.uniform(.85,1))
    return m
def bollard():
    m=MB('bollard');m.lathe([(.205,-.15),(.205,.0),(.185,.10),(.17,.30),(.18,.46),(.20,.52),(.195,.58),(.15,.61),(0,.615)],'Limestone',14,tints=[.6,.65,.8,.86,.9,1,1,.96,.92])
    for k in range(3):m.tube([((.195-.006*k)*math.cos(t),(.195-.006*k)*math.sin(t),.10+.055*k+.028*t/(2*pi))for t in np.linspace(0,2*pi,17)],.026,'Rope',6,.9,False)
    return m
def mpost():
    m=MB('mooringpost');m.tube([(0,0,-.55),(.008,0,.10),(0,0,.50)],[.125,.12,.105],'TimberAged',10,tint=np.array([[.6]*3,[.75]*3,[.9]*3]));m.lathe([(.122,.12),(.127,.13),(.127,.19),(.122,.20)],'Iron',10)
    for k in range(3):m.tube([(.135*math.cos(t),.135*math.sin(t),.235+.045*k+.03*t/(2*pi))for t in np.linspace(0,2*pi,15)],.022,'Rope',6,.9,False)
    return m
def ring():
    m=MB('ring');m.box((-.05,-.02,.02),(.05,.03,.12),'Iron');m.tube([(.085*math.sin(t),-.035-.02*(1-math.cos(t)),-.055+.085*math.cos(t)+.04)for t in np.linspace(0,2*pi,15)],.011,'Iron',6,1,False);return m
def cart():
    m=MB('cart')
    for y in(-.28,.28):m.beam((-1.25,y*.9,.60),(.75,y,.50),.055,.07)
    for i in range(6):m.box((-.45+.19*i,-.33,.54),(-.45+.19*i+.18,.33,.565),'TimberAged',tint=m.r.uniform(.75,1))
    for y in(-.33,.33):m.beam((-.45,y,.70),(.68,y,.70),.03,.12,tint=.85);
    for s in(1,-1):
        y=s*.46;m.tube([(.12+.36*math.cos(t),y,.375+.36*math.sin(t))for t in np.linspace(0,2*pi,21)],.03,'TimberAged',6,.8,False)
        for k in range(8):a=k*pi/4;m.cyl((.12,y,.375),(.12+.35*math.cos(a),y,.375+.35*math.sin(a)),.016,n=5)
        m.cyl((.12,y-.07,.375),(.12,y+.07,.375),.06,n=8)
    m.cyl((.12,-.5,.375),(.12,.5,.375),.03,n=6)
    for y in(-.25,.25):m.beam((-.65,y,.52),(-.70,y,0.),.045,.045,tint=.8)
    return m
def packsaddle():
    m=MB('packsaddle')
    m.grid([[(-.34+.68*i/8+.0,.30*math.sin(a)*1.05,.30*math.cos(a)+.01*math.sin(i*2+a*3))for a in np.linspace(-1.9,1.9,11)]for i in range(9)],'Weave',tint=(.78,.40,.28),flip=True)
    for x in(-.22,.22):
        for s in(1,-1):m.beam((x,s*.03,.46),(x,s*.27,.12),.05,.05,tint=.9)
    for s in(1,-1):m.beam((-.34,s*.19,.25),(.34,s*.19,.25),.04,.09)
    return m
def pot():
    m=MB('pot');m.lathe([(0,0),(.12,0),(.17,.20),(.19,.31),(.205,.33),(.20,.355),(.175,.35),(.16,.30),(0,.29)],'Clay',14,tint=(.95,.80,.68));m.lathe([(.17,.30),(.0,.31)],'Earth',10,tint=.5);foliage(m,(0,0,.33),(.22,.22,.22),110,.055,'pot');return m
def foliage(m,c,s,n,size,tag,green=(.74,.86,.6)):
    r=seed('fol',tag);V=[];tt=[]
    for i in range(n):
        d=r.normal(size=3);d/=np.linalg.norm(d);p=A(*c)+d*np.array(s)*r.uniform(.55,1)+A(0,0,s[2]*.6)
        u=r.normal(size=3)+[0,0,-.3];u/=np.linalg.norm(u);w=np.cross(u,d+r.normal(size=3)*.4);w/=np.linalg.norm(w)+1e-9;e=size*r.uniform(.7,1.25);nn=np.cross(u,w)
        V+=[p,p+u*e*.5+w*e*.42+nn*e*.08,p+u*e*1.1,p+u*e*.5-w*e*.42+nn*e*.08];tt+=[np.array(green)*r.uniform(.55,1.15)*(.65+.35*r.random())]*4
    m.add(V,np.arange(4*n).reshape(-1,4),'Leaf',tint=np.clip(tt,0,1),uv=np.tile([[0,0],[1,.5],[0,1],[0,.5]],(n,1)))
def tuft():
    m=MB('tuft');r=seed('tuft')
    V=[]
    for i in range(16):
        a=r.random()*2*pi;q=.03*r.random();L=r.uniform(.05,.13);d=A(math.cos(a),math.sin(a));b=A(q*d[0],q*d[1],-.01);w=A(-d[1],d[0],0)*.005;V+=[b-w,b+w,b+A(d[0]*L*.35,d[1]*L*.35,L)]
    m.add(V,np.arange(48).reshape(-1,3),'Leaf',tint=(.72,.78,.46));return m
def cloth_on_pole(m,x0,x1,n,z,drop,col,tag,back=.75,amp=.045):
    r=seed('cloth',tag);ph=r.random(4)*6;I=15;J=10;P=[];tt=[]
    for j in range(2*J+1):
        t=(j-J)/J;row=[];h=abs(t)*(drop if t<0 else drop*back)
        for i in range(I):
            u=i/(I-1);rip=(math.sin(u*13+ph[0])+.6*math.sin(u*23+ph[1]))*amp*min(1,abs(t)*1.5);side=(-1 if t<0 else 1)
            row.append((x0+(x1-x0)*(u+.012*math.sin(t*4+ph[2])*abs(t)),n+side*(.034*min(1,abs(t)*9)+.02*abs(t))+rip*.8,z+.03*(1-min(1,abs(t)*9))-h*(1+.03*math.sin(u*5+ph[3]))));tt.append(np.array(col)*(.80+.20*(.5+.5*math.sin(u*13+ph[0]+1.2)))*(.94+.06*math.sin(j)))
        P.append(row)
    m.grid(P,'Weave',tint=np.clip(tt,0,1),flip=True)
def bolts(v=0):
    m=MB('bolts%d'%v);r=seed('bolts',v);cols=[(.70,.13,.09),(.93,.74,.34),(.88,.50,.14),(.94,.88,.72),(.55,.10,.12)]
    k=0
    for lay,n in((0,5),(1,4),(2,2)):
        for i in range(n):
            y=-.26+.13*i+.065*lay;m.cyl((-.42+r.uniform(-.03,.03),y,.062+lay*.112),(.42+r.uniform(-.03,.03),y,.062+lay*.112),.062,'Weave',n=10,tint=cols[int(r.integers(0,5))]);k+=1
    return m
def hides():
    m=MB('hides');r=seed('hides')
    for i in range(9):
        a=r.uniform(-.1,.1);w,d=r.uniform(.40,.5),r.uniform(.30,.37);P=[[((-w+2*w*p/6)*(1+.05*math.sin(q*2+i)),(-d+2*d*q/5)*(1+.05*math.sin(p*2+i)),.03+.036*i+.012*math.sin(p*1.7+q+i)-.03*max(0,abs(p-3)-2))for q in range(6)]for p in range(7)]
        m.grid(P,'Hide',tint=r.uniform(.65,1),up=True);
        for e in(P[0],P[-1],[row[0]for row in P],[row[-1]for row in P]):m.grid([e,[(x,y,z-.034)for x,y,z in e]],'Hide',tint=.62)
    m.tube([(.0,-.40,.0),(0,-.38,.33),(0,0,.385),(0,.38,.33),(0,.40,0)],.012,'Rope',5);return m
def drum():
    m=MB('grindstone');m.lathe([(0,-.05),(.29,-.05),(.30,-.04),(.30,.04),(.29,.05),(0,.05)],'Limestone',20,M=T(0,0,.62,rx=pi/2),tint=.8,smooth=False)
    m.cyl((0,-.32,.62),(0,.32,.62),.02,'Iron',n=6);m.tube([(0,.32,.62),(0,.34,.62),(.0,.34,.44),(0,.44,.44)],.014,'Iron',5)
    for y in(-.2,.2):
        for x in(-.32,.32):m.beam((x,y,0),(x*.12,y,.62),.06,.06,tint=.85)
        m.beam((-.3,y,.12),(.3,y,.12),.05,.05,tint=.8)
    return m
def scales():
    m=MB('scales');m.cyl((0,0,0),(0,0,.52),.014,'Iron',n=6);m.lathe([(0,0),(.10,0),(.09,.02),(0,.03)],'Iron',12);m.cyl((-.26,0,.50),(.26,0,.52),.008,'Iron',n=5)
    for s in(1,-1):
        z=.51+.01*s;m.lathe([(0,.14),(.07,.15),(.095,.18),(.088,.18),(.065,.156),(0,.147)],'Iron',12,tint=(1,.85,.6),M=T(s*.26,0,0))
        for a in(0,2.1,4.2):m.cyl((s*.26,0,z),(s*.26+.09*math.cos(a),.09*math.sin(a),.18),.003,'Iron',n=3)
    return m
def oar():
    m=MB('oar');m.tube([(-1.75,0,0),(-1.4,0,0),(.9,0,0),(1.05,0,0)],[.022,.028,.026,.02],'TimberFresh',7,.85);m.box((1.0,-.085,-.011),(1.75,.085,.011),'TimberFresh',tint=.9,bev=.008);return m
def firepot():
    m=MB('pitchpot');m.lathe([(0,.18),(.10,.18),(.19,.26),(.21,.38),(.19,.47),(.21,.49),(.185,.49),(.17,.44),(0,.43)],'Iron',14,tints=[.4,.4,.5,.6,.6,.8,.7,.4,.12])
    for a in(.4,2.5,4.6):m.cyl((.13*math.cos(a),.13*math.sin(a),.24),(.2*math.cos(a),.2*math.sin(a),0),.014,'Iron',n=5)
    return m
def planks():
    m=MB('planks');r=seed('planks')
    for z in range(4):
        for i in range(4-(z==3)):m.box((-1.5+r.uniform(-.12,.12),-.42+.21*i,.09+.05*z),(1.5+r.uniform(-.15,.15),-.42+.21*i+.195,.135+.05*z),'TimberFresh',tint=r.uniform(.74,1),bev=.005)
    for x in(-1.,0,1.):m.box((x-.05,-.45,0),(x+.05,.45,.09),'TimberAged',tint=.75)
    return m
def block():
    m=MB('pulley');m.box((-.05,-.035,-.13),(.05,-.018,.0),'TimberAged',bev=.012);m.box((-.05,.018,-.13),(.05,.035,.0),'TimberAged',bev=.012);m.lathe([(0,-.014),(.045,-.014),(.036,0),(.045,.014),(0,.014)],'TimberFresh',10,M=T(0,0,-.065,rx=pi/2));m.tube([(0,0,0),(0,0,.06)],.012,'Rope',5);return m
# ------------------------------------------------------------------ boats
def hull(tag,Lh,Bm,D,strakes=9,plank_to=1.,ribs=15,mat='TimberAged',tone=.9,sheer=.35,inner=True,thwarts=3,ribs_full=False,keelz=0.):
    """Bow toward -Y. Origin at keel amidships."""
    m=MB('hull'+tag);r=m.r
    b=lambda t:Bm/2*max(0,1-abs(t)**(2.5 if t>0 else 2.2))**.72+.03;kz=lambda t:keelz+.55*D*abs(t)**4.2+(.10*D*abs(t)**2)
    sh=lambda t:D+sheer*abs(t)**2.1*(1.12 if t<0 else .85)
    def S(t,s,off=0):
        a=s*pi/2;w=b(t)*math.sin(a)**.86;z=kz(t)+(sh(t)-kz(t))*(1-math.cos(a))**(.92);nx=math.sin(a*.9+.12);nz=-math.cos(a*.9+.12)
        return A(w+off*nx,t*Lh/2*(.90+.10*s),z+off*nz)
    ts=np.sin(np.linspace(-1,1,25)*pi/2*.94)/math.sin(pi/2*.94)*.985;ns=int(round(strakes*plank_to));ed=np.linspace(0.02,1,strakes+1)
    for side in(1,-1):
        mir=lambda P:[[(side*q[0],q[1],q[2])for q in row]for row in P]
        for k in range(ns):
            c=tone*r.uniform(.78,1.);a0,a1=ed[k],ed[k+1];wet=(.62,.66,.60)if k<ns*.34 and mat=='TimberAged' else(1,.97,.93)
            P=[[S(t,a0,.030)for t in ts],[S(t,(a0+a1)/2,.026)for t in ts],[S(t,a1+.004,.018)for t in ts]]
            Ln=np.r_[0,np.cumsum([np.linalg.norm(P[0][i+1]-P[0][i])for i in range(24)])]/MATS[mat];uv=[[(Ln[i],q)for i in range(25)]for q in(k*.13,k*.13+.06,k*.13+.12)]
            m.grid(mir(P),mat,uv=uv,tint=np.array(wet)*c,flip=side>0)
            m.grid(mir([[S(t,a0,.004)for t in ts],P[0]]),mat,tint=np.array(wet)*c*.45,flip=side>0)
            if inner:m.grid(mir([[S(t,a0,0)for t in ts],[S(t,a1,0)for t in ts]]),mat,uv=[uv[0],uv[2]],tint=c*.74,flip=side<0)
        for i in range(ribs):
            t=-.90+1.80*i/(ribs-1);P=[S(t,s,-.028)for s in np.linspace(.03,1.0 if not ribs_full else 1.05,9)]
            for p,q in zip(P,P[1:]):m.beam((side*p[0],p[1],p[2]),(side*q[0],q[1],q[2]),.055,.055,mat,tone*.86,up=(0,1,0),ext=.012)
        if plank_to>=1 or ribs_full:
            P=[S(t,1,.02)+A(0,0,.012)for t in ts];m.tube([(side*q[0],q[1],q[2])for q in P],.034,mat,6,tone*.92)
            if plank_to>=1:P=[S(t,.86,.035)for t in ts];m.tube([(side*q[0],q[1],q[2])for q in P],.022,mat,5,tone*.72)
        elif 1:
            P=[S(t,.99,.03)for t in ts];m.tube([(side*q[0],q[1],q[2])for q in P],.02,'TimberFresh',5,.85)
    K=[(0,t*Lh/2*.9,kz(t)-.045)for t in np.linspace(-.97,.97,17)]
    for p,q in zip(K,K[1:]):m.beam(p,q,.10,.13,mat,tone*.75,ext=.01)
    for s in(-1,1):
        z1=sh(s)+(.32 if s<0 else .18);p=[A(0,s*Lh/2*.87,kz(.97)-.04),A(0,s*Lh/2*.945,(kz(1)+z1)/2-.05),A(0,s*Lh/2*(1.02 if s<0 else .995),z1)]
        for q,w in zip(p,p[1:]):m.beam(q,w,.12,.15,mat,tone*.82,up=(1,0,0),ext=.02,bev=.015)
    for i in range(thwarts):
        t=-.55+1.1*i/max(1,thwarts-1) if thwarts>1 else 0;p=S(t,.80,-.03);m.box((-p[0],p[1]-.13,p[2]-.02),(p[0],p[1]+.13,p[2]+.025),mat,tint=tone*.95,bev=.008)
    if inner:
        for i in range(9):
            y=-.62*Lh/2+1.24*Lh/2*i/9;t=abs(y)/(Lh/2);zz=kz(t)+.17*D+.03;w=.52*b(t);m.box((-w,y,zz),(w,y+1.24*Lh/2/9-.012,zz+.025),mat,tint=tone*r.uniform(.70,.95))
    m.S=S;return m
def coaster():
    m=hull('coaster',9.4,2.70,1.25,11,1,19,thwarts=3,sheer=.55)
    top=6.7;m.tube([(0,-.9,.10),(0,-1.0,3.4),(0,-1.1,top)],[.10,.092,.06],'TimberAged',10,tint=.95);m.box((-1.1,-1.1,.92),(1.1,-.78,1.02),'TimberAged',tint=.85)
    a=A(.08,-4.7,3.05);b=A(.08,3.5,8.15);n=28;P=[a+(b-a)*t+A(0,0,-.16*math.sin(pi*t))for t in np.linspace(0,1,n)];m.tube(P,.05+.028*np.sin(np.linspace(0,pi,n)),'TimberAged',8,.9)
    # Furled unbleached sail with lashings.
    Q=[P[i]+A(.0,.03,-.13-.02*math.sin(i*1.9))for i in range(1,n-1)];m.tube(Q,[.03+.095*math.sin(pi*(i+.5)/(n-2))**.6*(1+.13*math.sin(i*2.7))for i in range(n-2)],'Weave',9,tint=(.95,.88,.72))
    for i in range(2,n-2,2):c=(P[i]+Q[i-1])/2;m.tube([c+A(.14*math.sin(t),0,.20*math.cos(t))for t in np.linspace(0,2*pi,11)],.011,'Rope',5,.75,False)
    ms=A(0,-1.1,top-.15)
    for s in(1,-1):
        for y in(.3,-2.2):m.tube([ms,A(s*1.22,y,1.36)],.013,'Rope',5,.7)
    m.tube([ms,A(0,-4.6,1.95)],.013,'Rope',5,.7);m.tube([b,A(.3,2.4,3.6),A(.7,2.9,1.42)],.012,'Rope',5,.75)
    # Steering oar on the quarter.
    m.tube([(1.02,3.3,1.75),(1.30,3.7,.6),(1.45,4.0,-.25)],.035,'TimberAged',7);m.beam((1.38,3.86,.15),(1.53,4.17,-.62),.03,.27,tint=.7,up=(1,0,0))
    for s in(0,1):M=T(.32*s-.2,1.05+.35*s,.36,rz=s);
    return m
def newhull():return hull('new',9.2,2.75,1.42,12,.60,21,'TimberFresh',.95,.5,True,0,True)
def skiff():return hull('skiff',3.9,1.28,.52,6,1,11,'TimberAged',.95,.22,True,3)
def skiff_repair():
    """Three fresh replacement lengths, caulked seams, clamps and one open plank."""
    m=hull('skiffrepair',3.9,1.28,.52,6,1,11,'TimberAged',.80,.22,True,2);S=m.S
    for side,t0,t1,s0,s1 in((-1,-.62,.10,.50,.665),(1,-.2,.55,.33,.50),(-1,.18,.66,.67,.83)):
        ts=np.linspace(t0,t1,9);P=[[S(t,s,.042)*[side,1,1]for t in ts]for s in(s0,(s0+s1)/2,s1)];m.grid(P,'TimberFresh',uv=[[(t*1.6,.13*k)for t in ts]for k in range(3)],tint=(1,.95,.86),flip=side>0)
        for e in(P[0],P[-1]):m.tube([q+A(side*.004,0,0)for q in e],.007,'Rope',4,(.34,.31,.28))
    for side,t in((-1,-.35),(-1,.0),(1,.2)):
        q=S(t,1,.05)*[side,1,1];m.beam(q+A(side*.02,0,.09),q+A(side*.05,0,-.26),.045,.05,'TimberFresh');m.beam(q+A(-side*.12,0,.09),q+A(-side*.10,0,-.2),.045,.05,'TimberFresh',.85);m.cyl(q+A(side*.14,0,-.02),q+A(-side*.18,0,-.01),.013,'Iron',n=6)
    return m
def canvas(v=0):
    """Loosely folded sailcloth with a slumped top fold."""
    m=MB('canvas%d'%v);r=seed('canvas',v);col=np.array([(.96,.93,.86),(.80,.50,.17)][v]);ph=r.random((6,4))*6
    for k in range(5):
        w,d=.62-.035*k+r.uniform(-.05,.05),.40-.02*k+r.uniform(-.04,.04);ox,oy=r.uniform(-.05,.05,2);z=.055*(k+1);G=[];tt=[]
        for i in range(17):
            u=2*i/16-1;row=[]
            for j in range(13):
                q=2*j/12-1;e=max(abs(u)**6,abs(q)**6);h=z+(.030 if k==4 else .013)*(math.sin(u*5+ph[k,0]+q*2)+math.sin(q*7+ph[k,1]-u*3))-.05*e-(.20*max(0,u-.55) if k==4 else 0)
                row.append((ox+w*u*(1+.05*math.sin(q*4+ph[k,2])),oy+d*q*(1+.06*math.sin(u*4+ph[k,3])),max(.012,h)));tt.append(col*(.74+.13*(1+math.sin(u*5+ph[k,0]+q*2)))*(1-.35*e))
            G.append(row)
        m.grid(G,'Weave',tint=np.clip(tt,0,1),up=True)
        for e in(G[0],G[-1],[a[0]for a in G],[a[-1]for a in G]):
            b=[(x*1.015,y*1.02,max(.0,h-.050))for x,y,h in e];m.grid([e,b],'Weave',tint=col*.62);m.grid([b,e],'Weave',tint=col*.62)
    m.tube([(.30,-.47,.02),(.29,-.44,.20),(.27,0,.33),(.29,.44,.20),(.30,.47,.02)],.011,'Rope',5,(.72,.72,.70));return m
def reedpannier(v=0):
    """Tall tapered carrying baskets, singly or paired by a yoke."""
    m=MB('reed%d'%v)
    for s in((0,)if v==0 else(-1,1)):
        M=T(s*.36,0,0,rz=.3*s)@Matrix.Diagonal((1.,.78,1,1));H=.74-.07*v
        m.lathe([(0,.01),(.16,0),(.19,.05),(.235,H*.45),(.285,H),(.295,H+.03),(.262,H+.03),(.25,H-.02),(.20,.30),(0,.26)],'Wicker',16,tints=[[.45]*3,[.5]*3,[.7,.68,.64],[.92,.86,.76],[1,.95,.86],[1,.95,.86],[.8]*3,[.55]*3,[.3]*3,[.25]*3],M=M)
        for z in(.12,H*.55,H*.82):
            R=.16+.125*z/H+.018;m.tube([(R*math.cos(t),R*math.sin(t),z)for t in np.linspace(0,2*pi,17)],.012,'Wicker',5,.62,False,M=M)
        if v==0:m.lathe([(.25,H-.05),(.17,H+.03),(.06,H+.055),(0,H+.05)],'Weave',12,tint=(.78,.70,.55),M=M)
    if v:m.beam((-.62,0,H+.06),(.62,0,H+.06),.05,.05)
    return m
def hoopflat():
    m=MB('hoopflat')
    for i in range(6):
        r=.27+.02*math.sin(i*2.2);ox,oy=.05*math.sin(i*1.9),.05*math.cos(i*2.7);m.tube([(ox+r*math.cos(t),oy+r*math.sin(t),.014+.024*i+.012*math.sin(t+i))for t in np.linspace(0,2*pi,23)],.012,'TimberFresh',5,(.92-.07*(i%3))*A(1,.93,.82),False)
    return m
def stavepile():
    m=MB('stavepile');r=seed('sp')
    for i in range(26):
        k=i//9;j=i%9;m.box((-.42+r.uniform(-.05,.05),-.40+.09*j+r.uniform(-.01,.01),.022*k*1.3),(.42+r.uniform(-.05,.05),-.40+.09*j+.075,.022*k*1.3+.02),'TimberFresh',tint=A(1,.95,.86)*r.uniform(.70,1),M=T(rz=.05*math.sin(i*5)),bev=.004)
    return m
def netrack():
    """Ash grey net airing on a light pole."""
    m=MB('net')
    for x in(-1.5,1.5):
        for s in(-1,1):m.beam((x,s*.42,0),(x*.98,0,1.42),.06,.06)
    m.tube([(-1.7,0,1.40),(0,0,1.37),(1.7,0,1.40)],.035,'TimberAged',7)
    def P(u,v):s=-1 if v<0 else 1;return A(-1.35+2.7*u+.04*math.sin(v*5),s*(.04+.20*abs(v)+.05*math.sin(u*11+s)*abs(v)),1.42-abs(v)*(1.02+.16*math.sin(u*7+s)))
    g=(.62,.63,.62)
    for i in range(30):
        for d in(1,-1):
            q=[P(min(1,max(0,i/29+d*.16*v)),v)for v in np.linspace(-1,1,17)];m.tube(q,.0042,'Rope',3,g,False)
    for s in(-1,1):m.tube([P(u,s)for u in np.linspace(0,1,24)],.012,'Rope',5,(.78,.78,.74));
    for i in range(9):q=P(i/8,-1);m.lathe([(0,-.03),(.035,-.02),(.035,.02),(0,.03)],'ClayPale',7,M=T(*q),tint=.8)
    return m
REG=dict(Amphora_A=lambda:amphora(0),Amphora_B=lambda:amphora(1),Amphora_C=lambda:amphora(2),OilJug=jug,ClayLamp=lamp,Barrel=barrel,RaisedStaves=staves,HoopBundle=hoops,Basket_Empty=lambda:basket(0),Basket_Olives=lambda:basket(1),Basket_Wool=lambda:basket(2),Basket_Onions=lambda:basket(3),Pannier=pannier,Sack_A=lambda:sack(0),Sack_B=lambda:sack(2),RopeCoil=ropecoil,RopeHank=ropehang,CordReel=reel,Stool=stool,WorkTable=table,Counter=lambda:table(2.2,.62,.92,True,'c'),Bench=bench,StoreShelf=shelf,ToolRack_Cooper=lambda:toolrack(0),ToolRack_Wright=lambda:toolrack(2),SawHorse=horse,Shavings=shavings,Bollard=bollard,MooringPost=mpost,MooringRing=ring,HandCart=cart,PackSaddle=packsaddle,HerbPot=pot,WeedTuft=tuft,SilkBolts_A=lambda:bolts(0),SilkBolts_B=lambda:bolts(4),HideStack=hides,Grindstone=drum,Scales=scales,Oar=oar,PitchPot=firepot,PlankStack=planks,PulleyBlock=block,Boat_Coaster=coaster,Boat_NewHull=newhull,Boat_Skiff=skiff,Boat_SkiffRepair=skiff_repair,Amphora_Open=lambda:amphora(0,False),RopeCoil_Ash=lambda:ropecoil((.62,.66,.70)),RopeCoil_Pale=lambda:ropecoil((1,1,.98)),Canvas_White=lambda:canvas(0),Canvas_Ochre=lambda:canvas(1),ReedPannier=lambda:reedpannier(0),ReedPannier_Pair=lambda:reedpannier(1),HoopFlat=hoopflat,StavePile=stavepile,NetRack=netrack)

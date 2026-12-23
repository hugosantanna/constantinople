"""Trees, vines, crops, verge and labelled render-only staging. Repeats use face instancing; transforms are exported to JSON."""
import math, random
from kit import *
import kit
LEAF='M_Leaf_Atlas'
OUT={'palm':[(.10,-.02),(.38,.06),(.29,.28),(.5,.56),(.25,.57),(.15,.76),(0,1.)],'fig':[(.16,-.06),(.36,.12),(.24,.30),(.44,.62),(.22,.58),(.17,.86),(0,1.)],'lance':[(.16,.22),(.20,.5),(.11,.8),(0,1.)],'broad':[(.2,.03),(.42,.3),(.46,.6),(.28,.9),(0,1.)],'petal':[(.3,.35),(.42,.75),(0,1.)]}
CELL={'palm':(0,0),'fig':(0,0),'lance':(.5,0),'broad':(.5,0),'petal':(.5,.5),'blade':(0,.5)}
def leaf(m,p,axis,up,size,kind,col,fold=.22,droop=.25,width=1.):
    a=nrm(axis); s=np.cross(a,up); s=nrm(s) if np.linalg.norm(s)>1e-3 else V(1,0,0); n=np.cross(s,a); R=OUT[kind]; pts=[(0,0)]+R+[(-x,y) for x,y in R[-2::-1]]; c=(0,.42); u0,v0=CELL[kind]; k=len(pts)
    f=lambda x,y: p+size*(s*x*width+a*y+n*(fold*abs(x)-droop*y*y)); v=[f(*q) for q in pts]+[f(*c)]; uv=[(u0+.25+.46*x,v0+.02+.46*max(y,-.03)) for x,y in pts+[c]]
    m.add(v,[[i,(i+1)%k,k] for i in range(k)],np.array(uv),LEAF,col,True)
def blade(m,p,d,L,w,col,bend=.5,n=3):
    """Narrow arching blade, tapering."""
    d=nrm(d); h=V(d[0],d[1],0); h=nrm(h) if np.linalg.norm(h)>1e-4 else V(1,0,0); s=V(-h[1],h[0],0); v=[];uv=[]
    for i in range(n+1):
        t=i/n; c=p+d*L*t+h*L*bend*t*t*.6-V(0,0,1)*L*bend*t*t*.45; ww=w*(1-t**1.6)/2
        if i<n: v+= [c-s*ww,c+s*ww]; uv+=[(.05+.0,.52+.44*t),(.05+.12,.52+.44*t)]
        else: v.append(c); uv.append((.11,.96))
    m.add(v,[[2*i,2*i+1,2*i+3,2*i+2] for i in range(n-1)]+[[2*n-2,2*n-1,2*n]],np.array(uv),LEAF,col,True)
def rnd(r):
    while 1:
        v=V(r.uniform(-1,1),r.uniform(-1,1),r.uniform(-1,1)); l=np.linalg.norm(v)
        if .1<l<1: return v/l
def tint(r,cols,k=.14): c=V(*r.choice(cols)); g=1+r.uniform(-k,k); return c*g
GOLD=[(.40,.50,.20),(.48,.54,.21),(.62,.58,.22),(.70,.60,.22),(.86,.66,.24)]; GREEN=[(.24,.36,.15),(.30,.42,.17),(.36,.46,.18)]; OLIVE=[(.34,.40,.24),(.40,.45,.27),(.46,.48,.27)]
INST={}
def scatter(name,coll,data,T):
    """T: list of (pos, normal, yaw, scale). A quad per item; the child mesh is instanced on every face."""
    v=[];f=[]
    for i,(p,n,yaw,s) in enumerate(T):
        n=nrm(n); a=V(math.cos(yaw),math.sin(yaw),0); a=nrm(a-n*(a@n)); b=np.cross(n,a); h=s/2; v+=[p-a*h-b*h,p+a*h-b*h,p+a*h+b*h,p-a*h+b*h]; f.append([4*i,4*i+1,4*i+2,4*i+3])
    me=bpy.data.meshes.new('PTS_'+name); me.from_pydata([tuple(map(float,q)) for q in v],[],f); o=bpy.data.objects.new('INST_'+name,me); coll.objects.link(o); o.instance_type='FACES'; o.use_instance_faces_scale=True; o.instance_faces_scale=1.; o.show_instancer_for_render=False; o.show_instancer_for_viewport=False
    c=bpy.data.objects.new('SRC_'+name,data); coll.objects.link(c); c.parent=o; o['instances']=len(T); o['note']='Transforms in Export/Instances.json'; return o
def curve(p0,p1,p2,n,r=None,w=0.):
    t=np.linspace(0,1,n)[:,None]; P=(1-t)**2*V(*p0)+2*t*(1-t)*V(*p1)+t*t*V(*p2)
    if r and w: P[1:-1]+=np.array([[r.uniform(-w,w) for _ in range(3)] for _ in range(n-2)])
    return P

def plane_tree(S,gz,W,LV,CO):
    r=random.Random(1150); x,y=S.D['planting']['plane_tree_XY']; z0=gz(x,y); m=MB(400); m.r=r; BK='M_Bark_Plane'
    zs=np.array([-.45,-.12,.03,.16,.34,.6,.95,1.4,1.9,2.4,2.9,3.35,3.75,4.15]); rad=np.array([1.42,1.30,1.17,1.02,.88,.77,.685,.635,.62,.62,.64,.68,.66,.50]); C=np.c_[x+.05*np.sin(zs*.9),y+.04*np.sin(zs*1.3+1),z0+zs]
    lob=lambda i,th: 1+(.17*math.cos(5*th+.6)+.09*math.cos(8*th+2)+.05*math.cos(13*th))*math.exp(-max(zs[i],0)/.55)+.035*math.cos(3*th+zs[i]*.8)+.022*math.cos(7*th+zs[i]*1.7)
    # the flare stops short of the 1.60 m footpath and the C2 link: old roots worn back by feet
    path=lambda px,py: min(float(S.dline(np.array(px),np.array(py),S.FOOT))-.80,*[float(S.dline(np.array(px),np.array(py),P[:,:2]))-.62 for _,P in S.CLINK])
    cap=[]
    for j in range(45):
        th=6.28318*j/44; q=.60
        while q<1.7 and path(x+q*math.sin(th),y-q*math.cos(th))>.05: q+=.02
        cap.append(q)
    def lob2(i,th):
        R=rad[i]*lob(i,th); c=cap[int(round(th/6.28318*44))%44]; return (R if (zs[i]<-.2 or R<c*.92) else c*(.92+.08*math.tanh((R/c-.92)/.08)))/rad[i]
    m.tube(C,rad,BK,(.94,.94,.92),44,True,ruv=.62,lobes=lob2)
    for a,L in ((.35,1.55),(1.55,1.2),(2.55,1.7),(3.6,1.35),(4.7,1.3),(5.5,1.45)):  # surface roots
        P=[V(x+math.cos(a+.16*math.sin(3*t))*(.72+L*t),y+math.sin(a+.16*math.sin(3*t))*(.72+L*t),0) for t in np.linspace(0,1,7)]
        for t,p in zip(np.linspace(0,1,7),P): p[2]=gz(p[0],p[1])+.17*(1-t)**1.5-.05*t-.03-.34*(1-float(S.ss(.10,.42,path(p[0],p[1]))))
        m.tube(P,np.linspace(.21,.05,7),BK,(.88,.88,.84),10,True,ruv=.2)
    subs=[]; limbs=[]
    def limb(az,R,h,r0,n=11):
        d=V(math.cos(az),math.sin(az),0); p0=V(x,y,z0+3.35)+d*.12; p2=V(x,y,z0+h)+d*R; p1=V(x,y,z0+3.9+.38*(h-3.9))+d*R*.42; P=curve(p0,p1,p2,n,r,.09); rr=r0*(1-np.linspace(0,1,n))**.8+.045; m.tube(P,rr,BK,(.95,.95,.93),16,True,ruv=.3,lobes=lambda i,t:1+.05*math.cos(3*t+i)); limbs.append((P,rr)); return P,rr,d
    for az,R,h,r0 in ((.30,3.95,6.1,.36),(1.35,3.7,6.7,.31),(2.45,3.9,5.9,.35),(3.45,3.7,6.6,.31),(4.35,3.95,5.8,.36),(5.35,3.8,6.5,.33),(.9,1.9,8.3,.30),(3.9,1.7,8.0,.27)):
        P,rr,d=limb(az,R,h,r0)
        for k,i in enumerate((3,4,5,6,7,8,9,10)):
            for s in (-1,1):
                t=nrm(P[i]-P[i-1]); side=nrm(np.cross(t,V(0,0,1)))*s; dd=nrm(t*.55+side*r.uniform(.5,1.)+V(0,0,r.uniform(-.05,.65))); L=r.uniform(1.0,1.75)*(1-.04*i); p=P[i]; q=p+dd*L; Q=curve(p,p+dd*L*.5+V(0,0,.10),q,6,r,.04); m.tube(Q,np.linspace(min(rr[i]*.55,.10),.016,6),BK,(.92,.92,.88),7,True,ruv=.08); subs.append(Q)
    pts=[]
    for Q in subs:
        for k in range(9):
            t=r.uniform(.25,1.05)*5; i=min(int(t),4); p=Q[i]+(Q[i+1]-Q[i])*(t-i)+rnd(r)*V(.42,.42,.30); pts.append(p)
    n=0
    while n<300:       # sparse outer shell for a readable edge
        a=r.random()*6.283; e=math.asin(r.uniform(-.15,1)); p=V(x+4.35*math.cos(e)*math.cos(a),y+4.35*math.cos(e)*math.sin(a),z0+5.9+2.9*math.sin(e))*1.; p+=rnd(r)*.35; pts.append(p); n+=1
    T=[[],[],[]]
    for p in pts:
        d=math.hypot(p[0]-x,p[1]-y)
        th=math.atan2(p[1]-y,p[0]-x); lim=4.38*(.90+.055*math.sin(3*th+1)+.045*math.sin(7*th+.4));
        if d>lim: p[:2]=V(x,y)+(p[:2]-V(x,y))*lim/d
        if p[2]<z0+4.42: p[2]=z0+4.42+r.uniform(0,.5)
        rz=float(S.roof_z(p[0],p[1],.5))+.85
        if p[2]<rz: p[2]=rz+r.uniform(0,.45)       # lifted over the turned roofs
        T[r.choices((0,1,2),(5,4,2))[0]].append((p,nrm(V(0,0,1)+rnd(r)*.7),r.random()*6.283,r.uniform(.85,1.12)))
    put('SM_PlaneTree_Wood',m,W); ucx('SM_PlaneTree_Wood',[(x+q*math.cos(a),y+q*math.sin(a),z0+z) for a in np.linspace(0,6.283,11)[:-1] for q,z in((.95,-.2),(.72,.6),(.66,3.4))],CO)
    for k in range(3):
        c=MB(410+k); rr=random.Random(410+k); pal=[GOLD[:3],GOLD[1:4],GOLD[2:]][k]
        for j in range(4): e=nrm(rnd(rr)+V(0,0,.1))*.33; c.tube([V(0,0,0),e*.6+V(0,0,.03),e],[.008,.006,.003],'M_Bark_Grey',(.8,.8,.7),4,False)
        for j in range(17): p=rnd(rr)*rr.uniform(.08,.34)*V(1,1,.7); ax=nrm(p+rnd(rr)*.12+V(0,0,-.10)); leaf(c,p,ax,nrm(V(0,0,1)+rnd(rr)*.55),rr.uniform(.17,.27),'palm',tint(rr,pal))
        scatter(f'PlaneTree_Leaves_{"ABC"[k]}',LV,mesh(f'SM_PlaneLeafCluster_{"ABC"[k]}',c),T[k])

def small_tree(name,seed,h,R,stems,base,kind,n,size,cols,bark='M_Bark_Grey',r0=.075,berry=None):
    """Returns (wood mesh, leaf mesh) around the origin."""
    r=random.Random(seed); m=MB(seed); m.r=r; q=MB(seed+1); q.r=r; tips=[]
    for s in range(stems):
        a=6.283*s/stems+r.uniform(-.4,.4); d=V(math.cos(a),math.sin(a),0); top=d*R*r.uniform(.35,.6)+V(0,0,h*r.uniform(.72,.9)); P=curve(d*.05*(stems>1)-V(0,0,.12),d*R*.22+V(0,0,h*.42),top,9,r,.03); m.tube(P,np.linspace(r0,r0*.28,9),bark,(.95,.95,.92),9,True,ruv=.12)
        for k in range(12):
            i=r.randint(3,8);
            if P[i][2]<base*.85: i=8
            dd=nrm(V(math.cos(k*2.4+s),math.sin(k*2.4+s),r.uniform(.0,.8))); L=R*r.uniform(.35,.62); e=P[i]+dd*L; Q=curve(P[i],P[i]+dd*L*.5+V(0,0,.07),e,5,r,.02); m.tube(Q,np.linspace(r0*.35,.008,5),bark,(.9,.9,.86),5,True,ruv=.05); tips.append(Q)
    for k in range(n):
        Q=r.choice(tips); i=r.randint(1,4); p=Q[i]+rnd(r)*r.uniform(.05,.3)*V(1,1,.8); d=math.hypot(p[0],p[1])
        if d>R*.92: p[:2]*=R*.92/d
        p[2]=max(p[2],base+r.uniform(0,.35)); p[2]=min(p[2],h); ax=nrm(V(p[0],p[1],0)*.8+rnd(r)*.7+V(0,0,-.15)); leaf(q,p,ax,nrm(V(0,0,1)+rnd(r)*.5),size*r.uniform(.7,1.2),kind,tint(r,cols))
        if berry and k%berry[0]==0: q.lathe(p-V(0,0,.05),[(0,-.03),(.02,-.022),(.026,0),(.012,.026),(0,.034)],'M_Clay_Pottery',berry[1],7)
    return mesh(f'SM_{name}_Wood',m),mesh(f'SM_{name}_Leaves',q)
def vine(gz,W,LV):
    r=random.Random(9); m=MB(430); m.r=r; q=MB(431); q.r=r; z=.26; B='M_Bark_Grey'
    P=[(22.60+.06*math.cos(t*2.2),16.78+.07*math.sin(t*2.2),z-.05+t*.86) for t in np.linspace(0,3,16)]; m.tube(P,np.linspace(.045,.026,16),B,(.82,.76,.68),8)
    for k in range(5): y=16.85+.38*k; m.tube([(22.62,16.8,2.72),(22.75,(16.8+y)/2,2.86)]+[(22.9+.45*j,y+.05*math.sin(j*1.9+k),2.93+.02*math.sin(j+k)) for j in range(6)],np.linspace(.022,.008,8),B,(.82,.74,.62),6)
    for k in range(430):
        e=k<110; x=r.uniform(22.35,25.15); y=r.uniform(16.55,16.78) if e else r.uniform(16.65,18.42); zz=r.uniform(2.70,3.02) if e else r.uniform(2.9,3.09); a=r.random()*6.283; leaf(q,V(x,y,zz),V(math.cos(a),math.sin(a)-(.6 if e else 0),-.35),nrm(V(0,-.6 if e else 0,1)+rnd(r)*.35),r.uniform(.13,.21),'palm',tint(r,[(.30,.42,.15),(.38,.50,.18),(.52,.55,.20)]))
    for k in range(9):
        c=V(22.6+.28*k,r.choice((16.72,17.05,18.2)),2.86)
        for j in range(20): t=j/20; a=j*2.4; q.lathe(c+V(.038*(1-t*.75)*math.cos(a),.038*(1-t*.75)*math.sin(a),-.15*t),[(0,-.012),(.011,-.006),(.0125,.003),(.007,.011),(0,.0125)],'M_Clay_Pottery',(.30,.20,.34) if k%3 else (.62,.72,.40),6)
    put('SM_YardVine_Wood',m,W); put('SM_YardVine_Leaves',q,LV)
def rose(g,W,LV):
    """Climbing rose on the first cottage corner, built in the C1 source frame and turned with the house. g = ground height in that frame."""
    r=random.Random(9); B='M_Bark_Grey'; m=MB(432); m.r=r; q=MB(433); q.r=r
    for k in range(6): m.tube([(5.30-.07*k,8.33+.03*(k%2),g-.14),(5.29-.07*k,8.35,g+.02),(5.22-.10*k,8.40-.02*(k%2),g+.8),(5.18-.12*k,8.43,g+1.4+.07*k),(5.17-.13*k,8.42,g+1.75+.05*k)],[.019,.016,.013,.010,.006],B,(.7,.66,.5),6)
    for k in range(420): t=r.random()**.7; e=abs(r.gauss(0,.085)); w=r.uniform(-.66,.13)*(.55+.45*t); p=V(5.14+e,8.5+w,g+.15+1.95*t) if w>0 else V(5.14+w,8.44-e,g+.15+1.95*t); leaf(q,p,rnd(r)+(V(.5,0,-.2) if w>0 else V(0,-.5,-.2)),nrm((V(.5,0,1) if w>0 else V(0,-.5,1))+rnd(r)*.5),r.uniform(.055,.09),'broad',tint(r,GREEN),width=1.1)
    for k in range(46):
        t=r.uniform(.25,1); e=.05+abs(r.gauss(0,.08)); w=r.uniform(-.62,.12)*(.55+.45*t); E_=w>0; p=V(5.15+e,8.5+w,g+.15+1.95*t) if E_ else V(5.14+w,8.43-e,g+.15+1.95*t); fl=(lambda a,b,c:V(a,b,c)) if E_ else (lambda a,b,c:V(b,-a,c)); c=tint(r,[(.90,.48,.50),(.95,.62,.60),(.85,.40,.44)],.06)
        for j in range(9): a=j*2.4; leaf(q,p,fl(.55+.1*j*.3,math.cos(a)*(.5+.06*j),math.sin(a)*(.5+.06*j)),fl(.2,-math.sin(a),math.cos(a)),.038+.0015*j,'petal',c,-.3,-.25)
    put('SM_CottageRose_Wood',m,W); put('SM_CottageRose_Leaves',q,LV)
def crop_meshes():
    r=random.Random(12); out={}
    m=MB(440); m.r=r     # cabbage
    for k in range(17): a=k*2.4; t=k/17; leaf(m,V(.03*math.cos(a),.03*math.sin(a),.03+.05*t),V(math.cos(a),math.sin(a),.15+1.5*t),V(-math.cos(a)*t,-math.sin(a)*t,1),.30-.15*t,'broad',tint(r,[(.36,.50,.32),(.42,.56,.36)] if t<.6 else [(.60,.72,.38)]),-.12,-.18 if t>.4 else .15,1.15)
    out['Cabbage']=mesh('SM_Crop_Cabbage',m); m=MB(441); m.r=r
    for k in range(9): a=(0 if k%2 else math.pi)+r.uniform(-.35,.35); blade(m,V(0,0,.05),V(math.cos(a)*.35,math.sin(a)*.35,1),r.uniform(.34,.48),.038,tint(r,[(.30,.44,.30),(.36,.50,.32)]),.55)
    m.tube([(0,0,-.02),(0,0,.12)],.014,LEAF,(.95,.98,.8),7); out['Leek']=mesh('SM_Crop_Leek',m); m=MB(442); m.r=r
    for k in range(3): a=k*2.094; m.tube([(.20*math.cos(a),.20*math.sin(a),-.05),(.0,.0,1.35),(-.03*math.cos(a),-.03*math.sin(a),1.48)],.011,'M_Wicker_Hazel',(.9,.85,.75),6)
    for k in range(120): t=r.random(); a=r.randint(0,2)*2.094; rr=.20*(1-t); p=V(rr*math.cos(a),rr*math.sin(a),1.35*t)+rnd(r)*.09; leaf(m,p,rnd(r)+V(0,0,-.4),nrm(V(0,0,1)+rnd(r)*.6),r.uniform(.07,.12),'broad',tint(r,GREEN+[(.44,.54,.2)]),width=1.1)
    out['Bean']=mesh('SM_Crop_BeanPoles',m); m=MB(443); m.r=r
    for k in range(13): a=k*2.4; t=k/13; leaf(m,V(0,0,.02),V(math.cos(a)*(1-.5*t),math.sin(a)*(1-.5*t),.6+.9*t),V(-math.cos(a),-math.sin(a),.8),r.uniform(.20,.30),'broad',tint(r,[(.34,.50,.18),(.44,.58,.20)]),-.1,.2,.72);
    out['Chard']=mesh('SM_Crop_Chard',m); return out
def verge_meshes():
    r=random.Random(21); o={}
    for nm,cols,n,h in (('GrassA',[(.36,.42,.18),(.48,.50,.23),(.62,.56,.28)],24,.20),('GrassB',[(.46,.48,.22),(.74,.64,.34),(.80,.70,.42)],20,.33)):
        m=MB(450); m.r=r
        for k in range(n): a=r.random()*6.283; q=r.uniform(0,.09); blade(m,V(q*math.cos(a),q*math.sin(a),-.02),V(math.cos(a)*.35,math.sin(a)*.35,1),h*r.uniform(.6,1.25),.0085,tint(r,cols),r.uniform(.3,.8),2)
        o[nm]=mesh('SM_Verge_'+nm,m)
    for nm,fc,n,h in (('Lavender',[(.44,.34,.66),(.52,.42,.74)],34,.42),('YellowDaisy',[(.98,.76,.16)],16,.30),('Mint',[(.8,.78,.85)],20,.28)):
        m=MB(460); m.r=r
        for k in range(n):
            a=r.random()*6.283; q=r.uniform(0,.10); d=V(math.cos(a)*.45,math.sin(a)*.45,1); L=h*r.uniform(.7,1.15); p=V(q*math.cos(a),q*math.sin(a),-.02); blade(m,p,d,L*.72,.010,tint(r,[(.40,.46,.32),(.46,.52,.34)]),.15,2); e=p+nrm(d)*L*.70; m.tube([p+nrm(d)*L*.45,e],.0018,LEAF,(.45,.5,.3),3,False)
            if nm=='Lavender':
                for j in range(5): b=j*2.4; leaf(m,e+nrm(d)*.018*j,V(math.cos(b),math.sin(b),1.3),d,.026,'petal',tint(r,fc))
            elif nm=='YellowDaisy':
                for j in range(6): b=j*1.047; leaf(m,e,V(math.cos(b),math.sin(b),.25),V(0,0,1),.024,'petal',tint(r,fc,.06))
            else:
                for j in range(4): b=j*1.57+k; leaf(m,p+nrm(d)*L*(.2+.18*j),V(math.cos(b),math.sin(b),.3),V(0,0,1),.055,'broad',tint(r,[(.30,.46,.18),(.38,.54,.22)]))
        o[nm]=mesh('SM_Verge_'+nm,m)
    # worn verge set: flattened tufts, seedheads, rosettes, clods and litter
    m=MB(480); m.r=r
    for k in range(15): a=r.random()*6.283; q=r.uniform(0,.13); blade(m,V(q*math.cos(a),q*math.sin(a),-.012),V(math.cos(a)*r.uniform(.7,2.),math.sin(a)*r.uniform(.7,2.),1),r.uniform(.05,.12),.0085,tint(r,[(.44,.45,.21),(.62,.55,.30),(.78,.66,.40),(.40,.44,.19)]),r.uniform(.5,1.1),2)
    o['Trampled']=mesh('SM_Verge_Trampled',m); m=MB(481); m.r=r
    for k in range(11): a=r.random()*6.283; q=r.uniform(0,.05); blade(m,V(q*math.cos(a),q*math.sin(a),-.012),V(math.cos(a)*.7,math.sin(a)*.7,1),r.uniform(.05,.13),.007,tint(r,[(.42,.46,.2),(.55,.52,.26)]),r.uniform(.4,1.),2)
    o['ShortTuft']=mesh('SM_Verge_ShortTuft',m); m=MB(482); m.r=r
    for k in range(9): a=r.random()*6.283; blade(m,V(0,0,-.02),V(math.cos(a)*.4,math.sin(a)*.4,1),r.uniform(.2,.38),.008,tint(r,[(.52,.52,.25),(.74,.64,.36)]),.7,2)
    for k in range(7):
        a=r.random()*6.283; L=r.uniform(.42,.68); d=nrm(V(math.cos(a)*.22,math.sin(a)*.22,1)); e=d*L+V(math.cos(a),math.sin(a),-.4)*.05; m.tube([V(0,0,-.02),d*L*.6,e],[.0016,.0013,.001],LEAF,(.82,.72,.42),3,False); c=tint(r,[(.92,.78,.48),(.84,.68,.40)])
        for j in range(7): b=j*2.4; leaf(m,d*L*(.80+.03*j)+V(math.cos(a),math.sin(a),-.3)*.006*j,nrm(d+.45*V(math.cos(b),math.sin(b),0)),V(math.cos(b),math.sin(b),.2),.034,'lance',c)
    o['SeedGrass']=mesh('SM_Verge_SeedGrass',m); m=MB(483); m.r=r
    for k in range(9): a=k*2.4; leaf(m,V(0,0,.004),V(math.cos(a),math.sin(a),.16+.05*(k%3)),V(0,0,1),r.uniform(.06,.115),'lance',tint(r,[(.34,.46,.19),(.42,.50,.22)]),.12,.15,1.35)
    o['Plantain']=mesh('SM_Verge_Plantain',m); m=MB(484); m.r=r
    from props import pebble
    for k in range(6): a=r.random()*6.283; q=r.uniform(0,.15); pebble(m,(q*math.cos(a),q*math.sin(a),.0),r.uniform(.008,.024))
    m.m=[0]*len(m.m); m.mats=['M_Soil_Tilled']; m.c=[np.clip(c*1.25,0,1) for c in m.c]; o['Clods']=mesh('SM_Verge_Clods',m); m=MB(485); m.r=r
    for k in range(6): a=r.random()*6.283; q=r.uniform(0,.16); pebble(m,(q*math.cos(a),q*math.sin(a),-.003),r.uniform(.007,.020))
    o['Grit']=mesh('SM_Verge_Grit',m); m=MB(486); m.r=r
    for k in range(5): a=r.random()*6.283; b=r.random()*6.283; q=r.uniform(0,.18); p=V(q*math.cos(a),q*math.sin(a),.008); leaf(m,p,V(math.cos(b),math.sin(b),r.uniform(-.05,.2)),nrm(V(0,0,1)+rnd(r)*.25),r.uniform(.05,.085),'lance' if k%2 else 'broad',tint(r,[(.62,.44,.24),(.50,.36,.20),(.76,.58,.28)]),.2,-.1)
    m.tube([(-.10,.02,.006),(.02,.0,.012),(.13,-.05,.006)],.0035,'M_Bark_Grey',(.8,.75,.68),4,False); o['Litter']=mesh('SM_Verge_Litter',m)
    m=MB(470); leaf(m,V(0,-.5,.03),V(0,1,0),V(0,0,1),1.,'palm',(.86,.62,.30),.10,-.05); o['FallenLeaf']=mesh('SM_FallenPlaneLeaf',m); return o
def rock(seed):
    m=MB(seed); r=m.r; N=20;K=11; v=[];h=lambda a,e:1+.16*math.sin(2*a+seed)+.10*math.sin(5*a+3*e+seed*2)+.07*math.sin(9*e+4*a)
    for i in range(K+1):
        e=-.5+2.0*i/K
        for j in range(N): a=6.283*j/N; q=h(a,e); c=max(math.cos(min(e,1.5707)),.0); v.append((.62*q*c*math.cos(a),.45*q*c*math.sin(a),.36*math.sin(min(e,1.57))*q))
    v=np.array(v); g=.86+.1*np.sin(9*v[:,0]+seed)*np.sin(8*v[:,1]); gr=np.clip(v[:,2]/.36,0,1); C=np.c_[g*(.80+.12*gr),g*(.80+.12*gr),g*(.72+.14*gr)]
    m.add(v,[[i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j] for i in range(K) for j in range(N)]+[[K*N+j for j in range(N)]],np.c_[v[:,0]+v[:,2]*.6,v[:,1]+v[:,2]*.6],'M_Limestone_Rubble',C,True); return mesh(f'SM_VergeRock_{seed%10}',m)

def verge_points(S,r,zf,box,free,T,scale=1.):
    """Wear-led plant clumps. Everything keys off S.edge / S.crown so plants, paint and relief break together."""
    x0,x1,y0,y1=box; area=(x1-x0)*(y1-y0); g=np.random.default_rng(int(900+x0*7+y0*3)); N=int(area*170*scale); X=g.uniform(x0+.04,x1-.04,N);Y=g.uniform(y0+.04,y1-.04,N); sd=S.edge(X,Y); cr=S.crown(X,Y); cl=S.wav(X,Y,331,1.6,7.); big=S.wav(X,Y,351,.5,1.7); u=g.random(N); q=g.random(N); wall=np.minimum(S.dwalls(X,Y),np.min([S.drect(X,Y,b) for b in [S.GARDEN,(8.1,8.,11.6,9.2)]],axis=0)); PT=np.hypot(X-9.7,Y-15); SH=np.exp(-(np.hypot(X-S.SHADE[0],Y-S.SHADE[1])/S.SHADE[2])**4)
    ss=S.ss; pc=1/(1+np.exp(-(cl-.05)*3.2)); far=ss(.55,1.5,sd)
    for i in range(N):
        s=sd[i]; k=None; sc=r.uniform(.75,1.2)
        if s<.02 and cr[i]>.22:                                    # broken centre growth
            if u[i]<.78*cr[i]*(.40+.60*pc[i]): k='Trampled' if q[i]<.55 else 'ShortTuft' if q[i]<.95 else 'Plantain'; sc*=.80+.38*cr[i]
        elif s<-.34:
            if u[i]<.060*(1.3-pc[i]): k='Grit'
            elif u[i]>.994 and s>-.8: k='ShortTuft'; sc*=.55
        elif s<.16:                                               # crumbling edge
            e=(s+.34)/.5
            if u[i]<.14+.30*e*pc[i]: k='Trampled' if q[i]<.50 else 'ShortTuft' if q[i]<.74 else 'Clods' if q[i]<.90 else 'Grit'; sc*=.55+.4*e
        elif s<.75:                                               # low trampled band
            e=(s-.16)/.59
            if u[i]<.24+.34*pc[i]: k='Trampled' if q[i]<.58-.34*e else 'ShortTuft' if q[i]<.80-.22*e else 'Plantain' if q[i]<.88-.2*e else 'GrassA'; sc*=(.70+.35*e) if k!='GrassA' else .55+.25*e
        else:
            if u[i]<.050+.33*pc[i]+.06*math.exp(-wall[i]/.3): k='GrassA' if q[i]<.60 else 'GrassB' if q[i]<.60+.18*pc[i] else 'ShortTuft' if q[i]<.90 else 'Plantain'; sc*=.62+.46*far[i]*pc[i]
            if u[i]>.9945-.030*ss(.55,.95,pc[i])*ss(.7,1.6,s)*(big[i]>-.1): k='SeedGrass'; sc=r.uniform(.72,1.12)
            elif .960<u[i]<.960+.012*(big[i]>.55): k='YellowDaisy'
        if SH[i]>.4 and .5>q[i]>.5-.05*SH[i] and s>-.9: k='Litter'
        if k and SH[i]>.45 and k in('GrassB','SeedGrass') : k='GrassA'
        if k is None or PT[i]<1.2 or not free(X[i],Y[i],.16 if k in('GrassB','SeedGrass') else .05 if k=='ShortTuft' else .12): continue
        T[k].append((V(X[i],Y[i],zf(X[i],Y[i])),nrm(V(0,0,1)+rnd(r)*.12),r.random()*6.283,sc))
    return T
def shrub(seed,h,R,cols,kind,size,n,flower=None):
    r=random.Random(seed); m=MB(seed); m.r=r; q=MB(seed+1); q.r=r; tips=[]
    for k in range(13): a=k*2.4; d=V(math.cos(a),math.sin(a),0); P=curve(d*.05-V(0,0,.06),d*R*.4+V(0,0,h*.5),d*R*r.uniform(.4,.9)+V(0,0,h*r.uniform(.55,.95)),6,r,.02); m.tube(P,np.linspace(.013,.004,6),'M_Bark_Grey',(.8,.76,.68),5); tips.append(P)
    for k in range(n): P=r.choice(tips); i=r.randint(1,5); p=P[i]+rnd(r)*r.uniform(.03,.20)*V(1,1,.8); p[2]=max(p[2],.05); leaf(q,p,nrm(V(p[0],p[1],.15)+rnd(r)*.7),nrm(V(0,0,1)+rnd(r)*.5),size*r.uniform(.7,1.2),kind,tint(r,cols))
    if flower:
        for k in range(flower[1]):
            P=r.choice(tips); p=P[-1]+rnd(r)*.14+V(0,0,.05)
            for j in range(5): b=j*1.257; leaf(q,p,V(math.cos(b),math.sin(b),.35),V(0,0,1),.028,'petal',tint(r,flower[0],.06),-.1,0)
    return mesh(f'SM_Shrub{seed}_Wood',m),mesh(f'SM_Shrub{seed}_Leaves',q)
SHRUBS=[(.62,11.7,.72,0),(.62,21.1,.62,1),(10.9,17.3,.95,1),(11.2,19.6,.85,0),(10.6,22.2,1.,1),(.95,24.3,.72,0),(3.5,3.9,.9,0),(.8,3.7,1.,1),(10.9,1.1,.95,1),(12.6,.55,.7,0),(19.4,.7,.85,0),(21.2,2.6,.8,1),(17.05,24.9,.62,1),(18.1,28.1,.95,0),(20.9,27.7,1.,1),(24.6,27.9,.9,0),(31.3,14.9,.9,0),(31.4,8.6,1.,1),(30.7,7.2,.8,0)]
def planting(S,gz,GR,W,LV,CO):
    D=S.D; plane_tree(S,gz,W,LV,CO); vine(gz,W,LV)
    fw,fl=small_tree('Fig',500,3.05,1.42,4,.95,'fig',620,.23,[(.26,.40,.15),(.32,.46,.17),(.42,.50,.19)],r0=.085,berry=(14,(.42,.26,.40)))
    for i,((x,y),s) in enumerate(zip(D['planting']['figs_XY'],(1.,.95,.74,.9))):
        for data,c,n in ((fw,W,'Wood'),(fl,LV,'Leaves')): put(f'SM_Fig_{n}_{i+1}',data,c,(x,y,gz(x,y)),i*1.7,s)
        ucx(f'SM_Fig_Wood_{i+1}',[(x+.2*math.cos(a),y+.2*math.sin(a),gz(x,y)+z) for a in range(6) for z in(-.1,1.1)],CO)
    tw,tl=small_tree('OrchardTree',520,4.7,1.45,1,2.42,'lance',1500,.125,OLIVE+GREEN[1:],r0=.12)
    aw,al=small_tree('TrainedFruit',540,2.35,.80,1,1.05,'lance',640,.115,OLIVE+GREEN[1:],r0=.065)     # fourth tree, trained below the eaves inside radius 0.90
    for i,((x,y),s) in enumerate(zip(D['planting']['secondary_trees_XY'],(1.,.92,.95,1.))):
        for data,c,n in ((aw if i==3 else tw,W,'Wood'),(al if i==3 else tl,LV,'Leaves')): put(f'SM_OrchardTree_{n}_{i+1}',data,c,(x,y,gz(x,y)),i*2.1,s)
        ucx(f'SM_OrchardTree_Wood_{i+1}',[(x+.15*math.cos(a),y+.15*math.sin(a),gz(x,y)+z) for a in range(6) for z in(-.1,1. if i==3 else 2.2*s)],CO)
    cr=crop_meshes(); bd=D['planting']['beds']; r=random.Random(31); w,h=bd['size']; up=V(0,0,1)
    def bedpts(k,nx,ny,j=.03): a=bd['first_front_left'][0]+k*bd['pitch_X']; b=bd['first_front_left'][1]; return [(V(x:=a+w*(i+.5)/nx+r.uniform(-j,j),y:=b+h*(q+.5)/ny+r.uniform(-j,j),gz(x,y)+.13),up,r.random()*6.283,r.uniform(.8,1.12)) for i in range(nx) for q in range(ny)]
    scatter('Crop_Cabbage',LV,cr['Cabbage'],bedpts(0,3,11)); scatter('Crop_Leek',LV,cr['Leek'],bedpts(1,5,24,.02)); scatter('Crop_Bean',LV,cr['Bean'],bedpts(2,2,8)); scatter('Crop_Chard',LV,cr['Chard'],bedpts(3,4,15))
    vm=verge_meshes(); T={k:[] for k in vm}; n=0
    solid=S.BUILD+[S.GARDEN,(8.1,8.0,11.65,9.2),(18.1,12.2,19.9,16.4)]
    def inh(x,y,m):
        for q in S.COT.values():
            dx,dy=x-q['p2'][0],y-q['p2'][1]; u=q['p1'][0]+q['c']*dx+q['s']*dy; v=q['p1'][1]-q['s']*dx+q['c']*dy; a,b,c,d=q['rect']
            if a-m<u<c+m and b-m<v<d+m: return True
        return False
    def nearseg(x,y,P,m):
        for (a,b),(c,d) in zip(P,P[1:]):
            e,f=c-a,d-b; t=max(0,min(1,((x-a)*e+(y-b)*f)/(e*e+f*f)))
            if math.hypot(x-a-t*e,y-b-t*f)<m: return True
        return False
    DP=[[tuple(map(float,p)) for p in d] for d in S.DRAINS]; HB=S.HERBS; hb=[(min(p[0] for p in h),max(p[0] for p in h),min(p[1] for p in h),max(p[1] for p in h)) for h in HB]
    def free(x,y,m=.07,herb=False):
        if any(a-m<x<c+m and b-m<y<d+m for a,b,c,d in solid) or inh(x,y,m): return False
        if x<8.6 and 12<y<23:
            if any(nearseg(x,y,d,.12+m) for d in DP): return False
            if not herb and any(a<=x<=b and c<=y<=d and float(S.dpoly(np.array(x),np.array(y),h))==0 for h,(a,b,c,d) in zip(HB,hb)): return False
        return True
    for h,(a,b,c,d),num in zip(HB,hb,(26,64)):      # two soft beds, below 0.45 tall
        j=0
        while j<num:
            x,y=r.uniform(a,b),r.uniform(c,d); j+=1
            if float(S.dpoly(np.array(x),np.array(y),h))>0 or not free(x,y,.05,True): continue
            k=r.choices(('Mint','Lavender','Plantain','YellowDaisy'),(6,2,2,1))[0]; T[k].append((V(x,y,gz(x,y)),nrm(up+rnd(r)*.1),r.random()*6.283,r.uniform(.72,.86) if k=='Lavender' else r.uniform(.85,1.2)))
    T=verge_points(S,r,lambda x,y:float(S.meshed(x,y)),(0,32,0,29),free,T)
    for (cx,cy,sx,sy,num,k) in ((3.2,7.35,.55,.10,8,'Lavender'),(8.05,24.55,.07,.10,4,'Lavender'),(7.28,27.95,.08,.12,5,'Lavender'),(4.0,14.72,.12,.08,4,'Mint'),(.62,22.6,.18,.2,6,'Mint'),(.55,14.75,.15,.15,6,'Mint'),(.40,19.9,.12,.2,6,'Mint'),(17.35,17.6,.18,1.0,15,'Lavender'),(17.4,20.6,.15,.9,12,'Lavender'),(20.6,15.95,.5,.12,6,'YellowDaisy'),(10.5,5.95,.3,.12,9,'Mint'),(10.95,6.5,.10,.25,6,'Mint'),(8.9,9.75,.5,.08,9,'Mint'),(22.4,6.2,.9,.25,8,'Lavender'),(18.9,4.0,.35,.9,14,'YellowDaisy'),(12.1,3.0,.7,.3,9,'YellowDaisy'),(23.4,2.8,.2,1.4,12,'Lavender')):
        for _ in range(num):
            x,y=cx+r.gauss(0,sx),cy+r.gauss(0,sy)
            if free(x,y,.05) and float(S.lane_sd(np.array(x),np.array(y)))>.08: T[k].append((V(x,y,gz(x,y)),nrm(up+rnd(r)*.1),r.random()*6.283,r.uniform(.75,1.2)))
    for _ in range(900):
        a=r.random()*6.283; d=abs(r.gauss(0,3.6)); x,y=9.7+d*math.cos(a),15+d*math.sin(a)
        if d>1.2 and .1<x<17.5 and .1<y<28.9 and free(x,y,.03): T['FallenLeaf'].append((V(x,y,gz(x,y)+.006),nrm(up+rnd(r)*.18),r.random()*6.283,r.uniform(.10,.2)))
    for k in T: scatter('Verge_'+k,LV,vm[k],T[k])
    rk=[rock(601),rock(602),rock(603)]
    for i,(x,y,s) in enumerate(((19.3,2.4,.95),(20.2,1.5,.7),(18.7,1.1,.5),(21.7,3.6,.55),(12.9,1.2,.75),(12.2,2.1,.45),(16.95,17.0,.42),(16.98,19.4,.36),(20.3,15.1,.4),(23.2,5.2,.45),(22.9,.8,.7),(9.0,10.35,.36),(9.35,10.75,.30),(16.95,27.2,.6),(18.6,27.6,.45),(1.,7.1,.5),(3.2,6.9,.42))): put(f'SM_VergeRock_{i+1:02d}',rk[i%3],GR,(x,y,gz(x,y)-.03),i*1.9,s);
    for i,(x,y,s) in enumerate(((19.3,2.4,.95),(20.2,1.5,.7),(12.9,1.2,.75),(22.9,.8,.7),(16.95,27.2,.6))): ucx(f'SM_VergeRock_Large{i}',[(x+.55*s*math.cos(a),y+.45*s*math.sin(a),gz(x,y)+z*s) for a in range(6) for z in(-.1,.3)],CO)
    A=shrub(490,.80,.52,[(.28,.38,.18),(.34,.43,.20),(.42,.48,.24)],'lance',.085,620); B=shrub(492,.68,.50,[(.36,.42,.28),(.44,.48,.32)],'broad',.062,520,([(.95,.86,.90),(.90,.62,.74)],22))
    for i,(x,y,s,k) in enumerate(SHRUBS):
        w,l=(A,B)[k]
        for dta,cc,n in ((w,W,'Wood'),(l,LV,'Leaves')): put(f'SM_Shrub_{n}_{i+1:02d}',dta,cc,(x,y,gz(x,y)),i*1.9,s*r.uniform(.95,1.05))
    m=MB(610)     # loose pebbles along lane margins
    for _ in range(1500):
        x,y=m.r.uniform(.3,31.7),m.r.uniform(.2,28.8); sd=float(S.edge(np.array(x),np.array(y)))
        if -.45<sd<.25 and free(x,y): q=m.r.uniform(.010,.026)*(1.5 if m.r.random()<.08 else 1); z=gz(x,y); from_props(m,(x,y,z-.3*q),q)
    put('SM_LanePebbles',m,GR)
def from_props(m,p,q):
    from props import pebble; pebble(m,p,q)

def staging(S,PV,LV):
    """RENDER ONLY. Outer ground, wood edge and field so the views read. The forest artist owns the real woods."""
    r=random.Random(77); c=np.r_[np.arange(-90,-14,6.),np.arange(-14,46.01,.5),np.arange(50,120,6.)]; ya=np.r_[np.arange(-60,-13,5.),np.arange(-13,41.01,.5),np.arange(45,150,6.)]
    c=np.r_[np.arange(-90,0,6.),np.arange(0,32.01,.25),np.arange(38,120,6.)]; ya=np.r_[np.arange(-62,-32,6.),np.arange(-32,0.01,.25),np.arange(1,29,1.),np.arange(29,61.01,.25),np.arange(67,150,6.)]
    X,Y=np.meshgrid(c,ya); d=S.drect(X,Y,(0,0,32,29)); Z=S.raw(X,Y)+np.where(d>0,.075*np.maximum(Y-29,0)+.0016*np.maximum(Y-29,0)**1.8-.02*np.maximum(-Y,0)+.03*np.sin(.35*X)*np.sin(.3*Y)*np.minimum(d/6,1),0)
    f=lambda x,y: float(np.interp(0,[0],[0]))+float(S.raw(x,y))+(.075*max(y-29,0)+.0016*max(y-29,0)**1.8-.02*max(-y,0) if (x<0 or x>32 or y<0 or y>29) else 0)
    lane=[(15.6,-30),(15.9,-7),(16,0)]; up=[(15,29),(17.5,38),(14,50),(20,75)]; ft=[(8.86,29),(10.5,36),(15.,42)]; L=np.minimum(np.minimum(S.dline(X,Y,lane)-2.,S.dline(X,Y,up)-1.9),S.dline(X,Y,ft)-.8); nx=len(c); g=MB(700); F=[[],[],[],[],[]]
    for j in range(len(ya)-1):
        for i in range(nx-1):
            if c[i]>=-1e-6 and c[i+1]<=32+1e-6 and ya[j]>=-1e-6 and ya[j+1]<=29+1e-6: continue
            q=[j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i]; k=3 if (0<=c[i] and c[i+1]<=32 and -32<=ya[j] and ya[j+1]<=0) else 4 if (0<=c[i] and c[i+1]<=32 and 29<=ya[j] and ya[j+1]<=61) else 2 if (24<X.ravel()[q[0]]<70 and 40<Y.ravel()[q[0]]<75) else 0; F[k].append(q)
    v=np.stack([X,Y,Z],-1).reshape(-1,3)
    kit.material('M_Preview_Turf'); mt_=np.array(bpy.data.materials['M_Preview_Turf'].diffuse_color[:3]); woods=tuple(np.clip(np.array((.15,.125,.040))/mt_,0,1))     # wood floor tone from the border samples
    for k,mt,cc in ((0,'M_Preview_Turf',woods),(1,'M_Preview_Earth',(.95,.95,.95)),(2,'M_Straw_Dry',(1,.93,.75)),(3,'M_Preview_South',(1,1,1)),(4,'M_Preview_North',(1,1,1))): g.add(v,F[k],v[:,:2]-np.array([0,{3:-32,4:29}.get(k,0)]),mt,cc,True)
    put('PREVIEW_OuterGround',g,PV); tw,tl=small_tree('PREVIEW_WoodTree',710,6.6,2.7,2,2.5,'broad',7000,.21,[(.40,.52,.20),(.48,.58,.24),(.56,.62,.25),(.66,.64,.26)],r0=.21)
    tw.name='PREVIEW_WoodTree_Wood';tl.name='PREVIEW_WoodTree_Leaves'; near=[(1.5,-1.4,.8),(5,-3,.85),(8.9,-1.9,.85),(10.9,-4.7,.95),(20.6,-4.,.8),(23.2,-1.9,.95),(26.2,-3.4,.8),(30,-2.2,.95),(4.2,-5.8,.7),(8,-6.5,.75),(29.2,-5.3,.8),(33.2,5.2,.9),(33.4,10,.85),(33.6,14,.95),(33.4,19.6,.8),(33.6,25.6,.9),(31,30.4,1.),(27.8,30.2,.8),(25.6,30.9,1.),(21.4,31,.95),(18.8,30.6,.6),(-1.6,3.5,.95),(-2,8.4,.9),(-1.8,15.5,.95),(-1.6,23,1.),(2.6,31,1.),(5.2,30.8,.8),(-2,28.6,1.)]
    P=list(near)
    while len(P)<330:
        a=r.random()*6.283; q=r.uniform(24,75); x,y=16+q*math.cos(a),15+q*math.sin(a)
        if abs(x-16)<6 and y<0 or (22<x<72 and 34<y<78) or float(S.dline(np.array(x),np.array(y),up))<5 or -3<x<35 and -4<y<32: continue
        P.append((x,y,r.uniform(1.1,1.85)))
    P+=[(r.uniform(-45,95),r.uniform(80,108),r.uniform(1.6,2.4)) for _ in range(150)]
    names=dict(GrassA='GrassA',GrassB='GrassB',Trampled='Trampled',ShortTuft='ShortTuft',SeedGrass='SeedGrass',Plantain='Plantain',Clods='Clods',Grit='Grit',Litter='Litter',YellowDaisy='YellowDaisy'); T={k:[] for k in names}; T=verge_points(S,r,f,(5,28,-10,0),lambda x,y,m=0:True,T); T=verge_points(S,r,f,(5,26,29,41),lambda x,y,m=0:True,T,.6)
    for k in names: scatter('PREVIEW_'+k,PV,bpy.data.meshes['SM_Verge_'+k],T[k])
    for i,(x,y,s) in enumerate(P):
        for dta,n in ((tw,'Wood'),(tl,'Leaves')): put(f'PREVIEW_WoodTree_{n}_{i:03d}',dta,PV,(x,y,f(x,y)-.05),i*2.4,s)

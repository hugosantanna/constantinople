"""Spring Lane farm master. Run through run.ps1 after textures.py and ground.py. Writes SpringLane_Farm_v2.blend."""
import bpy, sys, os, math, random, json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
import ground as S
from props import *
from growth import *
D=S.D; gz=lambda x,y: float(S.surface(x,y)); X_,Y_,Z_=V(1,0,0),V(0,1,0),V(0,0,1)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
for c in list(bpy.data.collections): bpy.data.collections.remove(c)
sc=bpy.context.scene; sc.name='SpringLane'; sc.unit_settings.system='METRIC'
M=collection('FARM_MASTER'); A=collection('01_Architecture',M); GR=collection('02_Grounds',M); W=collection('03_Growth_Wood',M); LV=collection('04_Leaves_Dynamic',M)
P=collection('05_Props',M); DR=collection('06_Doors_Shutters',M); CO=collection('07_Collision_UCX',M)
RT=collection('REVIEW_Terrain_Raw'); RG=collection('REVIEW_Guides'); PV=collection('PREVIEW_Staging')
FACE={'S':X_,'N':-X_,'E':Y_,'W':-Y_}
LIME='M_Limewash_Patched';TIM='M_Chestnut_Sawn';PLK='M_Plank_Weathered';IRON='M_Iron_Forged'
def vnoise(x,y,s=0): return math.sin(1.7*x+s)*math.sin(2.1*y+1.3*s)+.6*math.sin(3.9*x-1.1*y+2*s)*math.sin(3.3*y+s)+.35*math.sin(8.3*x+s)*math.sin(7.7*y)

# ---------------------------------------------------------------- openings and shared joinery
SCHED=[]
def ops_for(b,f,floor,rect,base):
    """Drawing schedule -> frame coordinates on one wall. rect = external xyxy."""
    x0,y0,x1,y1=rect; out=[]
    for i,o in enumerate(D['openings']):
        if (o['building'],o.get('source_face',o['face']),o['floor'])!=(b,f,floor): continue
        x,y=o.get('source_XY',o['XY']); u={'S':x-x0,'N':x1-x,'E':y-y0,'W':y1-y}[f]; w=o['width']/2; q=dict(u0=u-w,u1=u+w,z0=o['sill'],z1=o['sill']+o['height'],i=i)
        if 'spring' in o: q['arch']=o['sill']+o['spring']
        out.append(q); SCHED.append(i)
    return out
def frame(f,rect,base): x0,y0,x1,y1=rect; return Fr({'S':(x0,y0,base),'N':(x1,y1,base),'E':(x1,y0,base),'W':(x0,y1,base)}[f],FACE[f],Z_)
def leaf_mesh(w,h,sgn,t=.045,top=None,seed=0,ring=True,brace=True,tint=1.,batten=(.2,.8),yo=0.):
    """Hinged leaf in local space: pin at the origin, leaf runs sgn*x, outside is -y when closed. yo sets body inward of the pin."""
    m=MB(seed); n=max(2,round(w/.17)); edges=[0]+[w*(k+m.r.uniform(-.12,.12))/n for k in range(1,n)]+[w]; top=top or (lambda q:h)
    for a,b in zip(edges,edges[1:]):
        a+=.0025;b-=.0025; g=m.r.uniform(.74,.98)*tint; col=np.array((g,g*.985,g*.96)); o=m.r.random()*3; f0=-t-m.r.uniform(0,.004)
        pr=[(a,.008),(b,.008)]+[(x,top(x)) for x in np.linspace(b,a,5)]
        for y,fl in ((f0,False),(0.,True)):
            F=list(range(len(pr))); F=F[::-1] if fl^(sgn<0) else F; m.add([(sgn*x,y,z) for x,z in pr],[F],np.array([(z+o,x+o) for x,z in pr]),PLK,col*(.9 if fl else 1))
        for i in range(len(pr)):
            (xa,za),(xb,zb)=pr[i],pr[(i+1)%len(pr)]; F=[3,2,1,0]; F=F if sgn>0 else F[::-1]
            m.add([(sgn*xa,f0,za),(sgn*xb,f0,zb),(sgn*xb,0,zb),(sgn*xa,0,za)],[F],np.array([(za+o,0),(zb+o,0),(zb+o,t),(za+o,t)]),PLK,col*.6)
    for k in batten:
        z=h*k; m.beam((sgn*.03,.014,z),(sgn*(w-.03),.014,z),.10,.028,TIM,up=Y_); m.beam((sgn*-.004,-t-.006,z),(sgn*w*.82,-t-.006,z),.042,.008,IRON,(.8,.8,.8),up=Y_,cham=.003)
        for j in range(4): q=sorted((sgn*w*(.12+.2*j)-.008,sgn*w*(.12+.2*j)+.008)); m.box((q[0],-t-.016,z-.008),(q[1],-t-.008,z+.008),IRON,(.7,.7,.7))
    if brace: m.beam((sgn*.06,.014,h*batten[0]+.05),(sgn*(w-.07),.014,h*batten[1]-.05),.085,.026,TIM,up=Y_)
    if ring:
        for y in (-t-.018,.04): m.tube([(sgn*(w-.12)+.042*math.cos(a),y,1.02+.042*math.sin(a)) for a in np.linspace(0,2*math.pi,13)],.006,IRON,(.9,.9,.9),6,False)
        m.box((sgn*(w-.12)-.02,-t-.012,1.04),(sgn*(w-.12)+.02,-t-.004,1.085),IRON)
    if yo: m.v=[a+V(0,yo,0) for a in m.v]
    return m
SHUT={}
def hinged(name,fr,u,z,depth,data,opend,kind,idx):
    p=fr(u,z,depth); a=math.atan2(fr.u[1],fr.u[0]); return put(name,data,DR,p,a,hinge_axis='local Z',closed_rot_z_deg=math.degrees(a),open_delta_deg=opend,kind=kind,schedule_index=idx)
def window(m,nm,fr,q,t,shut=False,stone=True,lh=.12):
    a,b,c,d=q['u0'],q['u1'],q['z0'],q['z1']
    m.beam(fr(a-.15,d+lh/2,-t*.42),fr(b+.15,d+lh/2,-t*.42),t*.84+.05,lh,TIM,seg=3,wob=.004)
    m.beam(fr(a-.07,c-.035,-.09),fr(b+.07,c-.035,-.09),.26,.07,'M_Limestone_Dressed' if stone else TIM)
    s=.045; dp=-.17 if t>.3 else -.12
    for u in (a+s/2,b-s/2): m.beam(fr(u,c,dp),fr(u,d,dp),s,s,TIM,up=fr.n,cham=.006)
    for z in (c+s/2,d-s/2): m.beam(fr(a,z,dp),fr(b,z,dp),s,s,TIM,up=fr.n,cham=.006)
    nv=2 if b-a>.55 else 1; nh=2 if d-c>.7 else 1
    for k in range(1,nv+1): u=a+(b-a)*k/(nv+1); m.beam(fr(u,c,dp),fr(u,d,dp),.022,.022,TIM,up=fr.n,cham=.004)
    for k in range(1,nh+1): z=c+(d-c)*k/(nh+1); m.beam(fr(a,z,dp+.016),fr(b,z,dp+.016),.02,.02,TIM,up=fr.n,cham=.004)
    if shut:
        w=(b-a)/2-.004;h=d-c-.012
        for sgn,u in ((1,a),(-1,b)):
            k=(round(w,3),round(h,3),sgn); lr='L' if sgn>0 else 'R'
            if k not in SHUT: SHUT[k]=mesh(f'SM_Shutter_{int(round(w*100))}x{int(h*100)}_{lr}',leaf_mesh(w,h,sgn,.028,seed=len(SHUT)+60,ring=False,tint=.93,batten=(.16,.84),yo=.048))
            o=hinged(f'{nm}_Shutter_{lr}',fr,u,c+.006,.010,SHUT[k],-sgn*172,'shutter',q['i']); o.rotation_euler[2]+=math.radians(-sgn*172); o['saved_state']='open'
def doorway(m,nm,fr,q,t,col=1.,hinge='u0'):
    a,b,d=q['u0'],q['u1'],q['z1']
    m.beam(fr(a-.2,d+.075,-t/2),fr(b+.2,d+.075,-t/2),t+.05,.15,TIM,seg=3,wob=.004)
    for u,s in ((a,-1),(b,1)): m.beam(fr(u+s*.045,0,0),fr(u+s*.045,d,0),.09,.05,TIM,up=fr.n,seg=3,wob=.003)
    m.beam(fr(a-.02,-.045,-t/2),fr(b+.02,-.045,-t/2),t+.16,.10,'M_Flagstone_Worn',(.86,.84,.8),cham=.02)
    sgn=1 if hinge=='u0' else -1; w=b-a-.012; hinged(f'{nm}_Leaf',fr,a+.006 if sgn>0 else b-.006,0,-t,leaf_mesh(w,d-.012,sgn,seed=q['i']+3,tint=col),sgn*88,'door',q['i'])['saved_state']='closed'
def wall_ucx(owner,fr,L,z0,z1,t,ops,top=None):
    us=sorted({0.,L}|{o[k] for o in ops for k in('u0','u1')})
    for a,b in zip(us,us[1:]):
        if b-a<1e-4: continue
        cur=z0; mid=(a+b)/2; cells=[]
        for o in sorted([o for o in ops if o['u0']<mid<o['u1']],key=lambda o:o['z0']):
            if o['z0']>cur+1e-4: cells.append((cur,o['z0']))
            cur=o['z1']
        if cur<z1-1e-4: cells.append((cur,z1))
        for c,d in cells:
            if top and top(mid)<=c: continue
            ucx(owner,[fr(u,max(min(d,top(u)) if (top and z==d) else z,c),n) for u in ((a,b)+((L/2,) if top and a<L/2<b else ())) for z in (c,d) for n in (0,-t)],CO)
def lime_col(L,ops,base,seed,dark=.0):
    def f(u,z):
        n=vnoise(u,z,seed); damp=max(0,1-(z-base)/.55); g=.955+.03*n-.13*min(damp,1.2)-dark; w=.02+.035*damp+.02*max(n,0)
        for o in ops:
            if o['u0']-.12<u<o['u1']+.12 and 0<o['z0']-z<.7: g-=.075*(1-(o['z0']-z)/.7)*(.6+.4*math.sin(23*u))
        return (g*(1+w),g*.985,g*(1-w*1.6))
    return f
def exposed(seed,thr): return lambda u,z: vnoise(u*1.15,z*1.3,seed)>thr
def brick_band(m,fr,u0,u1,z0,rows=2,h=.062,out=.018,ho=()):
    R=np.array([fr.u,fr.v,fr.n])
    for k in range(rows):
        u=u0-(k%2)*.13; z=z0+k*(h+.012)
        while u<u1-.01:
            a,b=max(u,u0),min(u+.26*m.r.uniform(.9,1.06),u1); u=b+.012
            for p,q_,c,d in ho:
                if c<z+h/2<d and p<b and q_>a: a,b=(q_,b) if (a+b)/2>(p+q_)/2 else (a,p)
            if b-a<.03: continue
            m.obox(fr((a+b)/2,z+h/2,out/2-.02),R,((b-a)/2,h/2,out/2+.02+m.r.uniform(0,.003)),'M_Brick_Rose',m.shade(.16,.05),0)
def holes(ops,pu=.09,pt=.16,pb=.07): return [(o['u0']-(.19 if o['z0']<.02 else pu),o['u1']+(.19 if o['z0']<.02 else pu),o['z0']-pb,o['z1']+pt) for o in ops if 'arch' not in o]
def corner_bricks(m,x,y,sx,sy,z,a,b): m.cbox((min(x-sx*.012,x+sx*a),min(y-sy*.012,y+sy*b),z),(max(x-sx*.012,x+sx*a),max(y-sy*.012,y+sy*b),z+.06),'M_Brick_Rose',m.shade(.14,.05),.006)

# ================================================================ villa
H=(20.,18.5,26.4,26.); F0,F1=D['villa']['finished_floor_Z']; T0,T1=D['villa']['wall_thickness']
lo,up,fl,rf,tr,tr1=MB(1),MB(2),MB(3),MB(4),MB(5),MB(7)
for f,L in (('S',6.4),('E',7.5),('N',6.4),('W',7.5)):
    fr=frame(f,H,F0); ops=ops_for('villa',f,0,H,F0); arch=None; ho=holes(ops)
    lo.wall(fr,L,-.58,F1-F0,T0,ops,'M_Lime_Mortar',LIME,rec=.012,colin=lime_col(L,ops,0,ord(f)),cell=.3,reveal='M_Limestone_Dressed'); wall_ucx('SM_Villa_LowerWalls',fr,L,-.58,F1-F0,T0,ops)
    for q in ops:
        if 'arch' in q:
            uc=(q['u0']+q['u1'])/2; zs=q['arch']; arch=(uc,zs,.9+.18); R=np.array([fr.u,fr.v,fr.n])
            for k in range(15): # voussoirs, every third one rose brick
                a,b=math.pi*(k+.03)/15,math.pi*(k+.97)/15; R1=1.08+lo.r.uniform(-.006,.012); p=[(uc+r*math.cos(t),zs+r*math.sin(t)) for r,t in ((.906,a),(R1,a),(R1,b),(.906,b))]; pr=.02+lo.r.uniform(0,.008)
                lo.add([fr(*x,pr) for x in p]+[fr(*x,-.12) for x in p],[[0,1,2,3],[1,0,4,5],[2,1,5,6],[3,2,6,7],[0,3,7,4]],[np.array(p)]+[np.array([(0,0),(.18,0),(.18,.14),(0,.14)])]*4,'M_Limestone_Dressed' if k%3 else 'M_Brick_Rose',lo.shade(.12,.05))
            for u,s in ((q['u0'],-1),(q['u1'],1)):
                for z in np.arange(0,1.5,.25): lo.obox(fr(u+s*.093,z+.125,-.05),R,(.09,.119,.075),'M_Limestone_Dressed',lo.shade(.12,.04))
            rad=lambda x:1.5+math.sqrt(max(.81-(.9-x)**2,0))-.012
            for sgn,u,s in ((1,q['u0']+.004,'L'),(-1,q['u1']-.004,'R')):
                hinged(f'SM_Villa_StoreArch_Leaf_{s}',fr,u,0,-T0,leaf_mesh(.893,2.38,sgn,.05,top=lambda x:max(1.485,rad(min(x+.004,.9))),seed=40+sgn,batten=(.17,.58)),sgn*88,'door',q['i'])['saved_state']='closed'
            lo.beam(fr(q['u0'],-.045,-T0/2),fr(q['u1'],-.045,-T0/2),T0+.12,.10,'M_Flagstone_Worn',(.82,.8,.76),cham=.02)
        elif q['z0']<.01: doorway(lo,'SM_Villa_ServiceDoor',fr,q,T0)
        else: window(lo,f'SM_Villa_{f}0_{q["i"]:02d}',fr,q,T0)
    lo.stones(fr,.24,L-.24,-.36,2.62,ho,arch=arch)
    lo.beam(fr(-.012,2.69,-.01),fr(L+.012,2.69,-.01),.09,.11,'M_Lime_Mortar',(.95,.80,.55)); brick_band(lo,fr,0,L,2.755,5,.05)   # ochre strip, rose band
    fr1=frame(f,H,F1); o1=ops_for('villa',f,1,H,F1)
    up.wall(fr1,L,0,2.88,T1,o1,LIME,LIME,colf=lime_col(L,o1,-.4,ord(f)+9),colin=lime_col(L,o1,0,ord(f)+3,.02),cell=.2,wav=.008); wall_ucx('SM_Villa_UpperWalls',fr1,L,0,2.88,T1,o1)
    up.stones(fr1,.3,L-.3,.06,2.6,holes(o1),prot=(-.004,.007),mask=exposed(ord(f)*1.7,.83),embed=.02,shade=lambda: up.shade(.09,.05,.93),cell=.085)
    for q in o1:
        if q['z0']<.01: doorway(up,'SM_Villa_FamilyDoor',fr1,q,T1,hinge='u1')
        else: window(up,f'SM_Villa_{f}1_{q["i"]:02d}',fr1,q,T1,shut=q['u1']-q['u0']>.7,stone=False)
for (x,y,sx,sy) in ((20,18.5,1,1),(26.4,18.5,-1,1),(26.4,26,-1,-1),(20,26,1,-1)):
    lo.quoins(x,y,sx,sy,F0-.36,F0+2.62)
    for z in (.12,.82,1.52,2.2):
        for k in range(2): a=.30 if k else .2; corner_bricks(up,x,y,sx,sy,F1+z+k*.072,a,.5-a)
# floors, carrying frame, hearth
fl.stones(Fr((20.45,18.95,F0),X_,Y_),0,5.5,0,6.6,[(2.55,2.95,3.1,3.5),(1.85,2.65,4.28,5.22)],'M_Flagstone_Worn',cell=.13,prot=(-.012,-.004),joint=.008,embed=.05,crisp=.8); fl.box((20.3,18.8,F0-.10),(26.1,25.7,F0-.02),'M_Lime_Mortar',(.72,.68,.62))
cx,cy=D['villa']['support']['centre_XY']; tr.cbox((cx-.2,cy-.2,F0-.2),(cx+.2,cy+.2,F0+.36),'M_Limestone_Dressed',None,.03)
tr.beam((cx,cy,F0+.36),(cx,cy,3.03),.24,.24,TIM,up=Y_,cham=.03,seg=4,wob=.004); tr.beam((20.2,cy,3.155),(26.2,cy,3.155),.24,.25,TIM,cham=.02,seg=6,wob=.004)
for s in (-1,1): tr.beam((cx+s*.08,cy,2.42),(cx+s*.62,cy,3.05),.13,.13,TIM)
for k in range(11):
    x=20.7+k*.5
    for a,b in ([(18.75,25.75)] if not 22.2<x<23.2 else [(18.75,23.2),(24.2,25.75)]): tr.beam((x,a,3.19),(x,b,3.19),.11,.17,TIM,seg=4,wob=.005)
def boards(m,x0,x1,y0,y1,z,along='x',w=.21,t=.038):
    a,b=(y0,y1) if along=='x' else (x0,x1); q=a
    while q<b-.01:
        e=min(q+w*m.r.uniform(.8,1.2),b); c,d=(x0,x1) if along=='x' else (y0,y1); j=[c]+([c+(d-c)*m.r.uniform(.3,.7)] if d-c>3 else [])+[d]
        for g,h in zip(j,j[1:]):
            A0,A1=(g+.001,q+.002),(h-.001,e-.002)
            if along!='x': A0,A1=A0[::-1],A1[::-1]
            m.cbox((*A0,z-t),(*A1,z-m.r.uniform(0,.003)),PLK,m.shade(.13,.03,.86),.004)
        q=e
boards(fl,20.25,26.15,18.75,23.23,F1); boards(fl,20.25,22.3,23.23,24.17,F1); boards(fl,23.1,26.15,23.23,24.17,F1); boards(fl,20.25,26.15,24.17,25.75,F1)
hp=D['villa']['hearth']; px0,py0,px1,py1=hp['solid_pier_xyxy']; hz=F1+.10; he=MB(6); LM='M_Lime_Mortar'; SOOT='M_Charcoal_Soot'
he.box((px0,py0,F0-.2),(px1,py1,hz),LM); he.box((px0,py0,hz),(px0+.17,py1,4.55),LM); he.box((px1-.17,py0,hz),(px1,py1,4.55),LM); he.box((px0+.17,py1-.26,hz),(px1-.17,py1,4.55),SOOT); he.box((px0+.17,py0,4.12),(px1-.17,py1-.26,4.55),LM)
for (o,u,L,hh) in (((px0,py0),X_,px1-px0,((.15,px1-px0-.15,hz-F0-.02,4.13-F0),)),((px1,py0),Y_,py1-py0,()),((px1,py1),-X_,px1-px0,()),((px0,py1),-Y_,py1-py0,())):
    he.stones(Fr((*o,F0),u,Z_),0,L,0,3.03-F0,(),cell=.09,prot=(.006,.02)); he.stones(Fr((*o,F0),u,Z_),0,L,F1-F0+.02,4.55-F0,hh,cell=.085,prot=(.006,.018))
he.beam((px0+.02,py0-.012,4.18),(px1-.02,py0-.012,4.18),.06,.13,TIM); he.box((22.4,22.93,F1-.01),(23.0,py0+.02,F1+.035),'M_Brick_Rose'); fx0,fy0,fx1,fy1=hp['flue_xyxy']
he.slab([(px0-.02,py0-.02),(px1+.02,py0-.02),(px1+.02,py1+.02),(px0-.02,py1+.02)],4.55,4.60,'M_Limestone_Dressed'); he.box((fx0,fy0,4.6),(fx1,fy1,8.29),LIME,(.86,.84,.8))
for (o,u) in (((fx0,fy0),X_),((fx1,fy0),Y_),((fx1,fy1),-X_),((fx0,fy1),-Y_)): he.stones(Fr((*o,7.),u,Z_),0,.46,.1,1.05,(),cell=.085,prot=(.002,.014)); brick_band(he,Fr((*o,7.),u,Z_),0,.46,1.1,2,.055,.014)
c_=hp['cap_width']/2; xm,ym=(fx0+fx1)/2,(fy0+fy1)/2
for a,b in (((xm-c_,ym-c_),(xm+c_,ym-c_+.13)),((xm-c_,ym+c_-.13),(xm+c_,ym+c_)),((xm-c_,ym-c_+.13),(xm-c_+.13,ym+c_-.13)),((xm+c_-.13,ym-c_+.13),(xm+c_,ym+c_-.13))): he.cbox((*a,8.27),(*b,8.36),'M_Limestone_Dressed',(.86,.82,.74),.012)
he.box((xm-.17,ym-.17,8.285),(xm+.17,ym+.17,8.3),SOOT)
for k in range(5): he.tube([(22.55+k*.09,23.42+.03*(k%2),hz+.05+.03*(k%3)),(22.62+k*.05,23.78,hz+.07)],.028,SOOT,(.6,.6,.6),7)
put('SM_Villa_Hearth',he,A); ucx('SM_Villa_Hearth',bx((px0,py0,F0-.2),(px1,py1,4.55)),CO); ucx('SM_Villa_Hearth',bx((fx0,fy0,4.5),(fx1,fy1,8.36)),CO)
ucx('SM_Villa_Frame',bx((cx-.2,cy-.2,F0),(cx+.2,cy+.2,F0+.36)),CO); ucx('SM_Villa_Frame',bx((cx-.12,cy-.12,F0+.36),(cx+.12,cy+.12,3.03)),CO); ucx('SM_Villa_Floors',bx((20.4,18.9,F1-.13),(26,25.6,F1)),CO); ucx('SM_Villa_Floors',bx((20.4,18.9,F0-.15),(26,25.6,F0)),CO)
# hipped roof: controlling plane = crown of cover tiles
dx0,dy0,dx1,dy1=D['villa']['hip']['drip_xyxy']; ZD=D['villa']['hip']['drip_Z']; RA,RB=[V(*p) for p in D['villa']['hip']['ridge_endpoints_XYZ']]; c4=[V(dx0,dy0,ZD),V(dx1,dy0,ZD),V(dx1,dy1,ZD),V(dx0,dy1,ZD)]; ends=[RA,RA,RB,RB]
for y in (18.64,22.25,25.86): tr1.beam((20.02,y,5.93),(26.38,y,5.93),.2,.24,TIM,seg=5,wob=.006)
for y in (18.64,25.86): tr1.beam((20.02,y,6.11),(26.38,y,6.11),.2,.12,TIM,seg=5,wob=.004)
for x in (20.14,26.26): tr1.beam((x,18.52,6.11),(x,25.98,6.11),.2,.12,TIM,seg=5,wob=.004); tr1.beam((x,18.7,5.93),(x,25.8,5.93),.2,.24,TIM)
tr1.beam((23.2,22.25,5.75),(23.2,22.25,7.62),.18,.18,TIM,up=Y_); tr1.beam((23.2,21.62,7.60),(23.2,22.88,7.60),.14,.18,TIM)
for s in (-1,1): tr1.beam((23.2+s*.08,22.25,6.0),(23.2+s*1.75,22.25,6.86),.12,.12,TIM)
ang=math.radians(D['villa']['hip']['pitch_deg']); ca,ta=math.cos(ang),math.tan(ang)
for i,(e,inn,Wd) in enumerate(((X_,Y_,7.4),(Y_,-X_,8.5),(-X_,-Y_,7.4),(-Y_,X_,8.5))):
    o=c4[i]; us=nrm(inn+Z_*ta); n=np.cross(e,us); d0=.107; rf.tiles(o,e,us,Wd,3.7/ca,clips=[(o,nrm(e-inn)),(o+e*Wd,nrm(-e-inn))])
    a,b=ends[i],ends[(i+1)%4]; q=[o,o+e*Wd,b]+([a] if not np.allclose(a,b) else []); top=[p-Z_*d0/ca for p in q]; bot=[p-Z_*.026 for p in top]; m_=len(q); uvq=np.array([((p-o)@e,(p-o)@us) for p in q])
    rf.add(np.array(top+bot),[list(range(m_)),list(range(2*m_-1,m_-1,-1))],[uvq,uvq[::-1]],PLK,(.72,.7,.66)); rf.add(np.array([bot[0],bot[1],top[1],top[0]]),[[0,1,2,3]],np.array([(0,0),(Wd,0),(Wd,.026),(0,.026)]),PLK)
    for k in range(40):     # rafters with visible tails
        x=.22+k*.44; run=min(x,Wd-x,3.7)-.06
        if x>Wd-.1 or run<.2: continue
        p=o+e*x+inn*.05+Z_*(.05*ta-(d0+.026+.055)/ca); tr1.beam(p,p+(inn+Z_*ta)*run,.085,.11,TIM,seg=2,wob=.003,up=n)
for i in range(4): p=c4[i]-Z_*.21; tr1.beam(p+(ends[i]-c4[i])*.03,ends[i]-Z_*.22,.1,.15,TIM); rf.ridge(c4[i]+(ends[i]-c4[i])*.022,ends[i])
rf.ridge(RA,RB)
for n,m in (('LowerWalls',lo),('UpperWalls',up),('Floors',fl),('Frame',tr),('RoofFrame',tr1),('RoofTiles',rf)): put('SM_Villa_'+n,m,A)
ucx('SM_Villa_RoofTiles',[*c4,RA,RB],CO)

# ================================================================ cool store, gallery, stair
CS=(18.,21.5,20.,26.); cs=MB(8); g=MB(9)
for f,L in (('S',2.),('W',4.5),('N',2.)):
    fr=frame(f,CS,F0); ops=ops_for('cool store',f,0,CS,F0); cs.wall(fr,L,-.58,2.77,.45,ops,LM,LIME,rec=.012,colin=lime_col(L,ops,0,3,.04),reveal='M_Limestone_Dressed',cell=.3); wall_ucx('SM_CoolStore_Walls',fr,L,-.58,2.77,.45,ops)
    a,b={'S':(.24,2.),'W':(.24,4.26),'N':(0,1.76)}[f]; cs.stones(fr,a,b,-.36,2.77,holes(ops))
    for q in ops: doorway(cs,'SM_CoolStore_Door',fr,q,.45,hinge='u1')
cs.quoins(18,21.5,1,1,F0-.36,3.03); cs.quoins(18,26,1,-1,F0-.36,3.03)
cs.box((18.3,21.8,F0-.1),(20.1,25.7,F0-.02),'M_Soil_Tilled'); cs.stones(Fr((18.45,21.95,F0),X_,Y_),0,1.55,0,3.6,(),'M_Flagstone_Worn',cell=.13,prot=(-.012,-.004),joint=.01,embed=.05); put('SM_CoolStore_Walls',cs,A); ucx('SM_CoolStore_Walls',bx((18.4,21.9,F0-.15),(20,25.6,F0)),CO)
for k in range(1,9): g.beam((18.02,21.72+k*.47,3.18),(20.02,21.72+k*.47,3.18),.11,.2,TIM)
for y in (21.60,25.9): g.beam((17.96,y,3.155),(20.0,y,3.155),.18,.25,TIM,seg=3,wob=.004)
g.beam((18.04,21.5,3.155),(18.04,26,3.155),.12,.25,TIM,seg=4,wob=.004); boards(g,17.97,20.0,21.5,26.0,F1,'y',.19)
POST=[(18.1,y) for y in D['porch']['outer_post_Y']]; bu=D['porch']['beam_underside_Z']; pz=lambda x: 5.62+(x-17.7)*.36/2.3
for (x,y) in POST+[tuple(D['porch']['corner_post_XY'])]: g.beam((x,y,F1),(x,y,bu),.16,.16,TIM,up=Y_,cham=.018,seg=3,wob=.003); ucx('SM_Gallery',bx((x-.08,y-.08,F1),(x+.08,y+.08,bu)),CO)
g.beam((18.1,21.2,bu+.055),(18.1,26.3,bu+.055),.16,.11,TIM,seg=5,wob=.003); g.beam((19.93,21.2,5.70),(19.93,26.3,5.70),.12,.13,TIM)
for y in (21.6,25.9): g.beam((18.02,y,bu+.06),(20,y,bu+.06),.14,.12,TIM); g.beam((18.14,y,5.10),(18.5,y,bu+.03),.08,.09,TIM)
for i,(x,y) in enumerate(POST):
    for s in (-1,1):
        if not((i==0 and s<0) or (i==3 and s>0)): g.beam((x,y+s*.05,5.06),(x,y+s*.42,bu+.03),.08,.09,TIM)
for k in range(12): y=21.27+k*.45; g.beam((17.78,y,pz(17.78)-.185),(20.02,y,pz(20.02)-.185),.075,.085,TIM)
def lean(m,x0,x1,y0,y1,zf,west):
    """Board deck and tiles on a plane falling along X. zf(x) = cover-tile crown height."""
    x=x0; sl=zf(1)-zf(0); R=np.array([nrm((1,0,sl)),(0,1,0),nrm((-sl,0,1))])
    while x<x1-.02:
        b=min(x+.19*m.r.uniform(.85,1.15),x1); c=(x+b)/2; m.obox((c,(y0+y1)/2,zf(c)-.122),R,(math.hypot(b-x,sl*(b-x))/2-.001,(y1-y0)/2-.01,.013),PLK,m.shade(.14,.03,.72),1); x=b
    L=math.dist((x0,zf(x0)),(x1,zf(x1)))
    if west: m.tiles((x0,y1,zf(x0)),-Y_,(x1-x0,0,zf(x1)-zf(x0)),y1-y0,L)
    else: m.tiles((x1,y0,zf(x1)),Y_,(x0-x1,0,zf(x0)-zf(x1)),y1-y0,L)
gr=MB(11); lean(gr,17.7,20.,21.15,26.35,pz,True); gr.beam((19.985,21.17,5.985),(19.985,26.33,5.985),.09,.07,LM,(.82,.76,.66),up=(.5,0,1),cham=.03); put('SM_Gallery_RoofTiles',gr,A)
ucx('SM_Gallery_RoofTiles',[(x,y,pz(x)-d) for x in(17.7,20) for y in(21.15,26.35) for d in (0,.13)],CO)
def rail(m,a,b,own,h=1.0,sp=.145):
    a=V(*a);b=V(*b); m.beam(a+Z_*(h-.03),b+Z_*(h-.03),.085,.06,TIM,(.98,.94,.88),cham=.015,seg=3,wob=.002); m.beam(a+Z_*.13,b+Z_*.13,.055,.055,TIM); n=max(1,round(np.linalg.norm(b-a)/sp)); s=nrm(np.cross(b-a,Z_))
    for k in range(1,n): p=a+(b-a)*k/n; m.beam(p+Z_*.14,p+Z_*(h-.04),.034,.034,TIM,up=s,cham=.006)
    ucx(own,[q+w*.04*s+Z_*z for q in(a,b) for w in(-1,1) for z in(0,h)],CO)
for a,b in zip(POST,POST[1:]): rail(g,(*a,F1),(*b,F1),'SM_Gallery')
rail(g,(18.1,25.9,F1),(19.98,25.9,F1),'SM_Gallery'); rail(g,(18.1,21.6,F1),(18.27,21.6,F1),'SM_Gallery'); ucx('SM_Gallery',bx((17.96,21.5,F1-.29),(20,26,F1)),CO)
st=MB(12)   # 18 rises of .17, 17 treads of .30
for k in range(1,18): y=16.4+.3*(k-1); z=F0+.17*k; w=st.r.uniform(.8,.95); st.cbox((18.34,y-.028,z-.048),(19.66,y+.298,z),PLK,(w,w*.975,w*.94),.008)
for x in (18.31,19.69):
    st.beam((x,16.43,F0+.0),(x,21.50,F0+.0+.17*5.07/.3),.08,.27,TIM,seg=5,wob=.003,cham=.014); b0,b1=V(x,16.46,F0+.12),V(x,21.50,F0+.12+.17*5.04/.3); h=.98
    st.beam((x,16.46,F0-.02),(x,16.46,F0+1.16),.08,.09,TIM,up=Y_); st.beam((x,21.44,2.95),(x,21.44,F1+1.06),.08,.09,TIM,up=Y_)
    st.beam(b0+Z_*h,b1+Z_*h,.075,.06,TIM,(1,.95,.88),cham=.015,seg=4,wob=.002); st.beam(b0+Z_*.5,b1+Z_*.5,.05,.045,TIM)
    for k in range(1,17): p=b0+(b1-b0)*k/17; st.beam(p-Z_*.02,p+Z_*h,.032,.032,TIM,up=Y_,cham=.006)
    ucx('SM_Stair',[(x+d,yy,zz) for d in(-.04,.04) for yy,zz in((16.42,F0),(16.42,F0+1.13),(21.5,F1+1.1),(21.5,F1-.2))],CO)
st.cbox((18.2,16.36,F0-.3),(19.8,16.74,F0+.012),'M_Limestone_Dressed',(.85,.83,.78),.02); put('SM_Stair',st,A)
ucx('SM_Stair',[(x,y,z) for x in(18.35,19.65) for y,z in((16.25,F0),(21.5,F1),(21.5,F1-.35),(16.7,F0))],CO)
linen(g_:=MB(13),F1); put('SM_Gallery_Linen',g_,P); put('SM_Gallery',g,A)

# ================================================================ byre
by=MB(14); bz=lambda x:4.31-(x-26.4)*1.05/5.6; wt=.4; ER=(26.4,18.9,31.6,24.5); ze=bz(31.6)-.25-F0
fr=frame('E',ER,F0); ops=ops_for('byre','E',0,ER,F0); by.wall(fr,5.6,-.58,ze,wt,ops,LM,LM,rec=.012,reveal='M_Limestone_Dressed',cell=.3); by.stones(fr,0,5.36,-.36,ze,holes(ops)); wall_ucx('SM_Byre',fr,5.6,-.58,ze,wt,ops)
by.stones(Fr((31.2,24.1,F0),-Y_,Z_),0,5.2,0,ze,[(5.2-o['u1'],5.2-o['u0'],o['z0'],o['z1']) for o in ops],prot=(.0005,.004))
for q in ops: window(by,'SM_Byre_vent',fr,q,wt)
fr=Fr((31.6,24.5,F0),-X_,Z_); top=lambda u:bz(31.6-u)-.225-F0; L=5.2; U=np.linspace(0,L,14)
for t_,flip in ((-.012,False),(-wt,True)):
    uv=np.array([(u,z) for u in U for z in(-.58,1.2,top(u))]); F=[[3*i+k,3*i+3+k,3*i+4+k,3*i+1+k] for i in range(13) for k in range(2)]; by.add([fr(u,z,t_) for u,z in uv],[q[::-1] if flip else q for q in F],uv,LM,(.85,.82,.76))
by.stones(fr,.24,L,-.36,3.9,top=top); by.stones(Fr((26.4,24.1,F0),X_,Z_),0,4.8,0,3.9,top=lambda u:bz(26.4+u)-.225-F0,prot=(.004,.016)); by.quoins(31.6,24.5,-1,-1,F0-.36,F0+ze)
by.add([fr(0,top(0),0),fr(L,top(L),0),fr(L,top(L),-wt),fr(0,top(0),-wt)],[[0,1,2,3]],np.array([(0,0),(L,0),(L,wt),(0,wt)]),LM); by.box((31.2,18.9,F0+ze-.01),(31.6,24.4,F0+ze),LM); by.box((31.21,18.89,F0-.3),(31.59,18.92,F0+ze),LM)
ucx('SM_Byre',[fr(u,z,n) for n in(0,-wt) for u,z in((0,-.58),(L,-.58),(0,top(0)),(L,top(L)))],CO)
bb=D['byre']['beam_underside_Z']
for x in D['byre']['front_post_X']:
    by.cbox((x-.2,18.5,F0-.35),(x+.2,18.9,F0+.34),'M_Limestone_Dressed',None,.035); by.beam((x,18.7,F0+.34),(x,18.7,bb),.22,.22,TIM,up=Y_,cham=.025,seg=4,wob=.005); ucx('SM_Byre',bx((x-.2,18.5,F0),(x+.2,18.9,F0+.34)),CO); ucx('SM_Byre',bx((x-.11,18.59,F0+.34),(x+.11,18.81,bb)),CO)
    for s in (-1,1):
        if 26.5<x+s*.6<31.5: by.beam((x+s*.09,18.7,2.40),(x+s*.60,18.7,2.95),.10,.11,TIM)
by.beam((26.42,18.7,bb+.09),(31.6,18.7,bb+.09),.2,.18,TIM,cham=.02,seg=6,wob=.006)
by.beam((31.42,18.5,F0+ze+.05),(31.42,24.45,F0+ze+.05),.2,.1,TIM); by.beam((26.49,18.3,3.98),(26.49,24.7,3.98),.13,.2,TIM); by.beam((29,18.5,3.49),(29,24.4,3.49),.16,.18,TIM,seg=4,wob=.005); by.beam((29,21.9,1.4),(29,21.9,3.41),.15,.15,TIM,up=Y_)
for k in range(13): y=18.24+k*.54; by.beam((26.42,y,bz(26.42)-.195),(31.94,y,bz(31.94)-.195),.09,.11,TIM,seg=3,wob=.004)
for x in np.arange(26.85,31.3,.42): by.beam((x,18.66,bb+.17),(x,18.66,bz(x)-.24),.07,.08,TIM,up=Y_)
br=MB(15); lean(br,26.4,32.,18.15,24.85,bz,False); br.beam((26.43,18.17,4.325),(26.43,24.83,4.325),.11,.08,LM,(.8,.74,.64),up=(-.5,0,1),cham=.03); put('SM_Byre_RoofTiles',br,A); ucx('SM_Byre_RoofTiles',[(x,y,bz(x)-d) for x in(26.4,32) for y in(18.15,24.85) for d in(0,.13)],CO)
for y in (19.90,21.9,24.02): by.beam((29,y,F0-.1),(29,y,F0+1.22),.14,.14,TIM,up=Y_,cham=.02)
for z in (.42,.80,1.15): by.beam((29,19.87,F0+z),(29,24.1,F0+z),.115,.12,TIM,(1,.95,.88) if z>1 else None,cham=.03,seg=4,wob=.006)
ucx('SM_Byre',bx((28.93,19.83,F0),(29.07,24.1,F0+1.22)),CO)
for a,b,c,d in D['byre']['crib_xyxy']:
    for z in (.42,.60): by.beam((a,b+.02,F0+z),(c,b+.02,F0+z),.04,.17,PLK)
    for x in (a+.02,c-.02): by.box((x-.02,b,F0+.33),(x+.02,d,F0+.70),PLK); by.beam((x,b+.05,F0),(x,b+.05,F0+.72),.08,.08,TIM,up=Y_)
    by.box((a,b,F0+.33),(c,d,F0+.36),PLK); ucx('SM_Byre',bx((a,b,F0),(c,d,F0+.7)),CO)
by.slab([(26.4,18.53),(31.3,18.53),(31.3,24.2),(26.4,24.2)],F0-.12,F0-.004,'M_Soil_Tilled',(1,1,1)); ucx('SM_Byre',bx((26.4,18.5,F0-.15),(31.3,24.2,F0)),CO); put('SM_Byre',by,A)

# ================================================================ terrace, landing, vine frame
te=MB(16); FLG='M_Flagstone_Worn'
for (a,b,c,d) in [(17.7,16.2,20,21.5),(17.7,24.43,18,26.35),(17.7,21.5,18,22.93),(20,16.2,27,18.5),(30.8,16.2,31.6,18.5),(18,26,26.4,26.35),(26.4,24.5,31.6,26.35)]:
    te.slab([(a,b),(c,b),(c,d),(a,d)],F0-.1,F0-.022,'M_Soil_Tilled',(1,1,.95)); te.stones(Fr((a,b,F0),X_,Y_),0,c-a,0,d-b,(),FLG,cell=.125,prot=(-.014,-.002),joint=.012,embed=.05,crisp=.8)
for (p,u,L) in (((17.7,16.2),X_,9.3),((30.8,16.2),X_,.8),((31.6,16.2),Y_,2.3),((31.6,24.5),Y_,1.85),((31.6,26.35),-X_,13.9),((17.7,26.35),-Y_,1.92),((17.7,22.93),-Y_,6.73),((27,16.2),Y_,2.3),((30.8,18.5),-Y_,2.3)):
    fr=Fr((*p,F0),u,Z_); te.add([fr(0,-.56,-.015),fr(L,-.56,-.015),fr(L,-.02,-.015),fr(0,-.02,-.015)],[[0,1,2,3]],np.array([(0,0),(L,0),(L,.5),(0,.5)]),LM,(.8,.76,.7)); te.stones(fr,0,L,-.52,0,(),cell=.115,prot=(.0,.03),wmax=5,embed=.12)
te.stones(Fr((18.1,15.2,F0),X_,Y_),0,1.8,0,1.0,(),FLG,cell=.2,prot=(-.008,-.001),joint=.008,embed=.06,crisp=.85); te.slab([(18.1,15.2),(19.9,15.2),(19.9,16.2),(18.1,16.2)],-.25,F0-.02,'M_Limestone_Rubble'); put('SM_Terrace',te,A)
for a,b in (((17.7,16.2),(27,18.5)),((30.8,16.2),(31.6,18.5)),((18.,18.5),(31.6,26.35)),((17.7,18.5),(18.,22.93)),((17.7,24.43),(18.,26.35)),((18.1,15.2),(19.9,16.2))): ucx('SM_Terrace',bx((*a,-.2),(*b,F0)),CO)
vf=MB(17)
for x,y in D['vine_shade']['post_XY']: vf.beam((x,y,F0-.05),(x,y,2.64),.12,.12,TIM,up=Y_,cham=.018,seg=4,wob=.007); ucx('SM_VineShade',bx((x-.06,y-.06,F0),(x+.06,y+.06,2.64)),CO)
vf.beam((22.45,16.87,2.69),(25.05,16.87,2.69),.1,.1,TIM,seg=4,wob=.004); vf.beam((22.45,18.44,2.80),(25.05,18.44,2.80),.09,.1,TIM)
for x in np.arange(22.55,25.02,.4): vf.beam((x,16.72,2.775),(x+vf.r.uniform(-.03,.03),18.48,2.88),.06,.06,TIM,seg=3,wob=.008)
for y in (17.25,17.7,18.1): vf.tube([(22.4+k*.45,y+vf.r.uniform(-.02,.02),2.83+.06*(y-16.8)) for k in range(7)],.016,'M_Wicker_Hazel',seg=6)
put('SM_VineShade',vf,A)

# ================================================================ cottages
def turn(key,before):
    """Apply the approved rigid transform once to everything built since `before`: walls, roof, shade, leaves, pivots, contents, UCX."""
    q=S.COT[key]; p1,p2=Vector(q['p1']),Vector(q['p2']); Rz=Matrix.Rotation(q['yaw'],4,'Z'); n=0
    for o in list(bpy.data.objects):
        if o.name in before: continue
        n+=1
        if o.location.length<1e-9 and abs(o.rotation_euler[2])<1e-9: assert o.data.users==1,o.name; o.data.transform(Matrix.Translation(-p1)); o.location=p2; o.rotation_euler[2]=q['yaw']   # house frame mesh, pivot at the floor centre
        else: o.location=p2+(Rz@(o.location-p1)); o.rotation_euler[2]+=q['yaw']
        if 'closed_rot_z_deg' in o: o['closed_rot_z_deg']=o['closed_rot_z_deg']+math.degrees(q['yaw'])
        o['cottage']=key
    print('TURNED',key,n)
def cottage(n,key,ridge,seed):
    R=S.COT[key]['rect']; z=S.COT[key]['z0']; x0,y0,x1,y1=R; Wd=y1-y0; Ln=x1-x0; m=MB(seed); r=MB(seed+1); t=.36; ov=.36; sl=(ridge-2.74)/(Wd/2+ov); plane=lambda y: 2.74+sl*(min(y-y0,y1-y)+ov); cut=.225; wn=f'SM_Cottage_{key}_Walls'
    for f,L in (('S',Ln),('E',Wd),('N',Ln),('W',Wd)):
        fr=frame(f,R,z); ops=ops_for(key,f,0,R,z); gab=f in 'EW'; top=(lambda u:plane(y0+u)-cut) if gab else None; zt=ridge-cut if gab else plane(y0)-cut; ho=holes(ops)
        m.wall(fr,L,-.52,zt,t,ops,LIME,LIME,top=top,colf=lime_col(L,ops,.9,seed+ord(f)),colin=lime_col(L,ops,0,seed+ord(f)+5,.04),cell=.24); wall_ucx(wn,fr,L,-.52,zt,t,ops,top)
        m.stones(fr,.22,L-.22,-.40,1.0,ho,prot=(.004,.026)); brick_band(m,fr,0,L,1.02,2,.055,.02,ho); m.stones(fr,.25,L-.25,1.2,zt-.1,ho,prot=(-.004,.008),mask=exposed(seed+ord(f),.72),top=top,embed=.02,shade=lambda:m.shade(.1,.05,.92))
        for q in ops:
            if q['z0']<.01: doorway(m,f'SM_Cottage_{key}_Door',fr,q,t,col=(.95,.82,.9)[n])
            else: window(m,f'SM_Cottage_{key}_{q["i"]:02d}',fr,q,t,shut=q['u1']-q['u0']>.6,stone=False)
    for (x,y,sx,sy) in ((x0,y0,1,1),(x1,y0,-1,1),(x1,y1,-1,-1),(x0,y1,1,-1)):
        m.quoins(x,y,sx,sy,z-.4,z+1.0)
        for h in (1.5,1.572,2.1,2.172): corner_bricks(m,x,y,sx,sy,z+h,.3,.2)
    m.box((x0+.2,y0+.2,z-.12),(x1-.2,y1-.2,z-.004),'M_Soil_Tilled',(1,.98,.93)); ucx(wn,bx((x0+.2,y0+.2,z-.15),(x1-.2,y1-.2,z)),CO)
    ym=(y0+y1)/2; Ls=(Wd/2+ov)/math.cos(math.atan(sl)); Lr=Ln+2*ov
    for s in (0,1):
        o,e,inn,yw=(V(x0-ov,y0-ov,z+2.74),X_,Y_,y0+.18) if s==0 else (V(x1+ov,y1+ov,z+2.74),-X_,-Y_,y1-.18); us=nrm(inn+Z_*sl); nn=np.cross(e,us); r.tiles(o,e,us,Lr,Ls); q=0.
        while q<Ls-.02: b=min(q+.2*r.r.uniform(.85,1.15),Ls); r.obox(o+e*Lr/2+us*(q+b)/2-nn*.12,np.array([e,us,nn]),(Lr/2-.02,(b-q)/2-.001,.013),PLK,r.shade(.13,.03,.72),0); q=b
        for k in range(int(Lr/.55)+1): p=o+e*min(.06+k*.55,Lr-.06)+us*.04-nn*.185; r.beam(p,p+us*(Ls-.08),.08,.10,TIM,up=nn)
        m.beam((x0-.3,yw,z+plane(y0)-.27),(x1+.3,yw,z+plane(y0)-.27),.2,.13,TIM)
    r.ridge((x0-ov,ym,z+ridge+.01),(x1+ov,ym,z+ridge+.01)); m.beam((x0-.3,ym,z+ridge-.33),(x1+.3,ym,z+ridge-.33),.14,.16,TIM)
    for x in (x0+Ln*.33,x0+Ln*.68): m.beam((x,y0+.1,z+2.56),(x,y1-.1,z+2.56),.17,.19,TIM,seg=4,wob=.006); m.beam((x,ym,z+2.6),(x,ym,z+ridge-.36),.12,.12,TIM,up=X_)
    m.beam((x1+.02,y0-.02,z+2.64),(x1+.02,y1+.02,z+2.64),.05,.14,TIM,seg=5,wob=.004)
    # cantilevered straw shade
    s=MB(seed+2); hw=D['cottages']['shade_width']/2; pr=D['cottages']['shade_projection']; zz=lambda d:z+D['cottages']['shade_headroom']+.09+(pr-d)*.13
    for y in (ym-hw+.05,ym+hw-.05): s.beam((x1-.05,y,zz(0)-.045),(x1+pr-.02,y,zz(pr)-.045),.055,.06,TIM); s.beam((x1+.02,y,z+(2.25 if key=='C1' else 2.05)),(x1+.58,y,zz(.58)-.06),.05,.055,TIM)
    for d in (.12,.45,pr-.05): s.tube([(x1+d,ym-hw,zz(d)),(x1+d,ym+hw,zz(d))],.018,'M_Wicker_Hazel',seg=6)
    n_,m_=26,6; v=[];uv=[]
    for i in range(m_):
        for j in range(n_): d=pr*i/(m_-1); v.append((x1+d+(s.r.uniform(-.03,.02) if i==m_-1 else 0),ym-hw+2*hw*j/(n_-1),zz(d)+.055+s.r.uniform(-.01,.012))); uv.append((d,2*hw*j/(n_-1)))
    F=[[i*n_+j,(i+1)*n_+j,(i+1)*n_+j+1,i*n_+j+1] for i in range(m_-1) for j in range(n_-1)]; s.add(v,F,np.array(uv),'M_Straw_Dry',(.88,.84,.76)); s.add(np.array(v)-V(0,0,.04),[q[::-1] for q in F],np.array(uv),'M_Straw_Dry',(.5,.46,.4))
    for j in range(560):
        y=ym+s.r.uniform(-hw,hw); d=pr if j<330 else s.r.uniform(.05,pr); l=s.r.uniform(.08,.22); a=V(x1+d-.09,y,zz(d-.09)+.045+s.r.uniform(0,.03)); s.beam(a,a+V(l+.02,s.r.uniform(-.03,.03),-.02-l*.25 if j<330 else -l*.1),.011,.004,'M_Straw_Dry',(.95,.88,.74),cham=.0005)
    put(f'SM_Cottage_{key}_StrawShade',s,A); put(wn,m,A); put(f'SM_Cottage_{key}_RoofTiles',r,A); ucx(f'SM_Cottage_{key}_RoofTiles',[(x,y,h) for x in(x0-ov,x1+ov) for y,h in((y0-ov,z+2.62),(y1+ov,z+2.62),(ym,z+ridge))],CO)
    cottage_room(n,R,z,P,CO)
for i,k in enumerate(('C1','C2','C3')):
    was={o.name for o in bpy.data.objects}; cottage(i,k,D['cottages']['ridge_above_floor'][i],100+10*i)
    if k=='C1': wx,wy=S.toworld('C1',5.35,8.75); rose(float(S.grade(wx,wy))-S.COT['C1']['z']+S.COT['C1']['z0'],W,LV)
    turn(k,was)

# ================================================================ eaves drains, flush with the finished ground
base=lambda x,y: float(S.grade(x,y)); dr=MB(24); LOOSE=[*D['foreground']['pot_positions_XY'],*[tuple(np.array(a)*(1-t)+np.array(b)*t) for a,b in D['foreground']['bench_axis_XY'] for t in (.1,.5,.9)]]; INV=[]
for P0 in S.DRAINS:
    seg=np.linalg.norm(np.diff(P0,axis=0),axis=1); cum=np.r_[0,np.cumsum(seg)]; n=int(cum[-1]/.17); inv=9.; log=[]
    pt=lambda s:V(np.interp(s,cum,P0[:,0]),np.interp(s,cum,P0[:,1]))
    for k in range(n):
        a,b=pt(cum[-1]*k/n),pt(cum[-1]*(k+1)/n); c=(a+b)/2; g=base(*c); inv=min(g-.03,inv-.0009); d=nrm(b-a); R=np.array([(*d,0),(-d[1],d[0],0),(0,0,1.)]); hl=np.linalg.norm(b-a)/2; log.append((*c,g,inv))
        dr.obox((*c,inv-.035),R,(hl+.002,.072,.035),'M_Limestone_Rubble',(.60,.59,.50))
        for s in (-1,1):
            e=c+R[1][:2]*s*.108; top=base(*e)+dr.r.uniform(-.003,.007); lo_=inv-.05; dr.obox((*e,(top+lo_)/2),R,(hl-dr.r.uniform(.003,.010),.047+dr.r.uniform(-.004,.006),(top-lo_)/2),'M_Limestone_Rubble',dr.shade(.16,.05,.82))
        if min(math.dist(c,q) for q in LOOSE)<.30: dr.obox((*c,g+.004),R,(hl-.004,.125,.016),'M_Flagstone_Worn',dr.shade(.1,.04,.88))    # flush cover beside benches and pots
    e=pt(cum[-1])
    for _ in range(22): an=dr.r.random()*6.28; ra=.22*math.sqrt(dr.r.random()); x,y=e[0]+ra*math.cos(an),e[1]+ra*math.sin(an); pebble(dr,(x,y,base(x,y)-.005),dr.r.uniform(.02,.05))
    INV.append([[round(float(q),4) for q in l] for l in log])
put('SM_EavesDrains',dr,GR); json.dump(dict(columns='X,Y,finished grade Z,invert Z',channels=INV),open(os.path.join(ROOT,'Logs','DrainInverts.json'),'w'))

# ================================================================ spring
sp=MB(18); a,b,c,d=D['features']['trough']['xyxy']; p,q,r_,s_=D['spring']['bowl_xyxy']; rim=D['spring']['trough_rim_Z']; DS='M_Limestone_Dressed'
for (o,u,L) in (((a,b),X_,c-a),((c,b),Y_,d-b),((c,d),-X_,c-a),((a,d),-Y_,d-b)): fr=Fr((*o,0),u,Z_); sp.add([fr(0,-.12,-.018),fr(L,-.12,-.018),fr(L,rim-.13,-.018),fr(0,rim-.13,-.018)],[[0,1,2,3]],np.array([(0,0),(L,0),(L,.8),(0,.8)]),LM,(.66,.64,.55)); sp.stones(fr,0,L,-.1,rim-.14,(),DS,cell=.13,prot=(-.004,.008),joint=.006,wmax=5,embed=.08)
def ring(m,o,i,z0,z1,col):
    """Hollow rectangular curb with a worn, slightly dipped lip."""
    A_=[(o[0],o[1]),(o[2],o[1]),(o[2],o[3]),(o[0],o[3])];B_=[(i[0],i[1]),(i[2],i[1]),(i[2],i[3]),(i[0],i[3])]; N_=10; e=.02
    for k in range(4):
        P2=[V(*x) for x in (A_[k],A_[(k+1)%4],B_[k],B_[(k+1)%4])]
        for j in range(N_):
            w=[]
            for t in (j/N_,(j+1)/N_):
                O=P2[0]+(P2[1]-P2[0])*t; I=P2[2]+(P2[3]-P2[2])*t; dip=-.012*math.sin(math.pi*t)**2-.004*math.sin(math.pi*t)*abs(math.sin(9*t+k)); di=nrm(I-O); w+=[(*O,z0),(*O,z1-e+dip),(*(O+di*e),z1+dip),(*(I-di*e),z1+dip),(*I,z1-e+dip),(*I,z0)]
            m.add(w,[[g_,6+g_,7+g_,1+g_] for g_ in range(5)],np.array([(jj/N_*3,h) for jj in (j,j+1) for h in (0,.1,.13,.25,.28,.38)]),DS,col)
ring(sp,(a-.015,b-.015,c,d+.015),(p,q,r_,s_),rim-.14,rim,(.88,.85,.78)); ring(sp,(p-.07,q-.07,r_+.07,s_+.07),(p-.001,q-.001,r_+.001,s_+.001),.24,rim-.12,(.62,.62,.52))
sp.box((r_,q-.01,.2),(c-.01,s_+.01,rim-.006),DS); sp.box((p-.02,q-.02,.2),(r_+.02,s_+.02,.28),DS,(.5,.52,.42))
x0,y0,x1,y1=D['spring']['pier_xyxy']; cap=D['spring']['pier_cap_Z']; sp.box((x0,y0,rim-.05),(x1,y1,cap-.09),LM,(.8,.76,.68))
for (o,u,L) in (((x0,y0),X_,.4),((x1,y0),Y_,.6),((x1,y1),-X_,.4),((x0,y1),-Y_,.6)): sp.stones(Fr((*o,0),u,Z_),0,L,rim,cap-.1,(),cell=.1,prot=(.0,.014),wmax=4)
sp.cbox((x0-.05,y0-.05,cap-.1),(x1+.05,y1+.05,cap),DS,(.9,.87,.8),.022)
SP=[(11.15,8.6,1.40),(10.85,8.6,1.40),(10.74,8.6,1.385),(10.68,8.6,1.34),(10.665,8.6,1.28)]; sp.tube(SP,[.026,.026,.026,.025,.027],IRON,(.9,.8,.62),10,False); sp.tube([V(*x)+V(0,0,.0015) for x in SP],.017,SOOT,seg=8)
hk=D['spring']['cup_hook_XYZ']; sp.tube([(11.5,8.6,1.70),(11.58,8.6,1.705),(11.625,8.6,1.695),(11.64,8.6,1.665),(11.655,8.6,1.67),(11.66,8.6,1.69)],.006,IRON,seg=6)
rn=[(10.60,8.02),(10.58,7.6),(10.52,7.0),(10.5,6.55)]     # overflow runnel to a pebbled soakaway
for k in range(16):
    t=k/15*2.999; i=int(t); f=t-i; x=rn[i][0]*(1-f)+rn[i+1][0]*f; y=rn[i][1]*(1-f)+rn[i+1][1]*f; z=gz(x,y)
    for s in (-1,1): sp.cbox((x+s*.12-.045,y-.05,z-.07),(x+s*.12+.045,y+.045,z+.012+sp.r.uniform(-.006,.006)),'M_Limestone_Rubble',sp.shade(.15),.015)
    sp.cbox((x-.075,y-.052,z-.09),(x+.075,y+.05,z+.002),'M_Limestone_Rubble',(.5,.52,.42),.01)
for k in range(46): an=sp.r.random()*6.28;ra=.36*math.sqrt(sp.r.random()); x,y=10.5+ra*math.cos(an),6.3+ra*.8*math.sin(an); pebble(sp,(x,y,gz(x,y)+.005),sp.r.uniform(.03,.065))
sp.tube([(10.62,8.12,rim-.14),(10.61,8.05,rim-.15),(10.605,7.99,rim-.18)],.022,'M_Clay_Pottery',seg=8,cap=False)
sp.stones(Fr((11.55,7.9,.066),X_,Y_),0,.42,0,1.5,(),FLG,cell=.14,prot=(-.008,0),embed=.06,joint=.012); put('SM_Spring_Tank',sp,A)
for lo_,hi_ in (((a,b,-.1),(p,d,rim)),((r_,b,-.1),(c,d,rim)),((p,b,-.1),(r_,q,rim)),((p,s_,-.1),(r_,d,rim)),((p,q,-.1),(r_,s_,.28)),((x0,y0,rim),(x1,y1,cap))): ucx('SM_Spring_Tank',bx(lo_,hi_),CO)
wa=MB(19); n1,n2=40,14; v=[]
for i in range(n1+1):
    for j in range(n2+1): x,y=p+(r_-p)*i/n1,q+(s_-q)*j/n2; dd=math.hypot(x-10.64,y-8.6); v.append((x,y,.655+.0035*math.sin(26*dd)*math.exp(-1.6*dd)))
wa.add(v,[[i*(n2+1)+j,(i+1)*(n2+1)+j,(i+1)*(n2+1)+j+1,i*(n2+1)+j+1] for i in range(n1) for j in range(n2)],np.array(v)[:,:2],'M_Water_Spring',(1,1,1),True); put('SM_Spring_WaterSurface',wa,GR)
wj=MB(20); wj.tube([(10.665,8.6,1.285),(10.655,8.6,1.2),(10.648,8.603,1.0),(10.642,8.598,.8),(10.638,8.6,.655)],[.016,.013,.011,.012,.016],'M_Water_Falling',(1,1,1),9); wj.tube([(10.605,7.995,rim-.18),(10.602,7.96,rim-.35),(10.6,7.95,.12)],[.008,.006,.007],'M_Water_Falling',(1,1,1),7); put('SM_Spring_WaterJets',wj,GR)
dress(P,CO,gz)                     # props.py: hand placed signs of use

# ================================================================ garden
gd=MB(30); gx0,gy0,gx1,gy1=S.GARDEN; bd=D['planting']['beds']; fence(P,CO,DR,gz,S.GARDEN,.85)
for k in range(4):
    a=bd['first_front_left'][0]+k*bd['pitch_X']; b=bd['first_front_left'][1]; w,h=bd['size']; nx,ny=9,20; v=[]
    for i in range(nx+1):
        for j in range(ny+1): x=a+w*i/nx;y=b+h*j/ny; e=min(i,nx-i)/2.; f=min(j,ny-j)/2.; v.append((x,y,gz(x,y)+.015+.12*min(1,e,f)+(.022*math.sin(i*2.1) if 0<i<nx else 0)*min(1,f)+gd.r.uniform(-.01,.01)))
    gd.add(v,[[i*(ny+1)+j,(i+1)*(ny+1)+j,(i+1)*(ny+1)+j+1,i*(ny+1)+j+1] for i in range(nx) for j in range(ny)],np.array(v)[:,:2],'M_Soil_Tilled',gd.shade(.08,.03,.9),True)
    cn=[(a,b),(a+w,b),(a+w,b+h),(a,b+h)]
    for s in range(4):
        p,q=V(*cn[s]),V(*cn[(s+1)%4]); L=np.linalg.norm(q-p); nn=V(-(q-p)[1],(q-p)[0])/L; n=max(4,int(L/.12))
        for r in range(3): gd.tube([(*(xy:=p+(q-p)*t/n+nn*.012*(-1)**(t+r)),gz(*xy)+.02+r*.033) for t in range(n+1)],.014,'M_Wicker_Hazel',seg=5,cap=False)
put('SM_Garden_Beds',gd,GR)

# ================================================================ ground meshes
def grid(xs,ys,zf,skip):
    X,Y=np.meshgrid(xs,ys); nx=len(xs); return np.stack([X,Y,zf(X,Y)],-1).reshape(-1,3),[[j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i] for j in range(len(ys)-1) for i in range(nx-1) if not skip((xs[i],ys[j],xs[i+1],ys[j+1]))]
SKIP=[(18.,18.6,31.6,26.35),(18.,16.2,27,26.35),(30.8,16.2,31.6,26.35),(18.1,15.2,19.9,16.4)];
def inb(c,m=.17):
    if any(c[0]>=b[0]+m and c[1]>=b[1]+m and c[2]<=b[2]-m and c[3]<=b[3]-m for b in SKIP): return True
    if c[0]>8.5: return False
    for k,q in S.COT.items():
        x0,y0,x1,y1=q['rect']; w=[S.tolocal(k,x,y) for x in(c[0],c[2]) for y in(c[1],c[3])]
        if all(x0+m<=u<=x1-m and y0+m<=v<=y1-m for u,v in w): return True
    return False
XS=np.unique(np.round(np.r_[np.linspace(0,8.4,103),np.linspace(8.4,11.2,18),np.arange(11.2,18.41,.08),np.linspace(18.4,32,86)],4)); v,F=grid(XS,np.unique(np.round(np.r_[np.linspace(0,12,97),np.linspace(12,22.8,133),np.linspace(22.8,29,51)],4)),S.meshed,inb)
used=sorted({i for f in F for i in f}); mp={a:b for b,a in enumerate(used)}; g0=MB(31); g0.add(v[used],[[mp[i] for i in f] for f in F],v[used][:,:2],'M_Ground_Composite',(1,1,1),True); put('SM_Ground_Finished',g0,GR,uv='U=X/32, V=Y/32')
v,F=grid(np.arange(65)*.5,np.arange(59)*.5,S.raw,lambda c:False); g1=MB(32); g1.add(v,F,v[:,:2],'M_Preview_Turf',(1,.8,.8)); o=put('REVIEW_RawTerrain_GroundCSV',g1,RT); o.hide_render=True; o.display_type='WIRE'; RT.hide_render=True; CO.hide_render=True
planting(S,gz,GR,W,LV,CO); staging(S,PV,LV)

# ================================================================ guides, cameras, preview light
def empty(n,p,**k):
    o=bpy.data.objects.new(n,None); o.location=p; o.empty_display_size=.3; RG.objects.link(o); o.hide_render=True
    for a,b in k.items(): o[a]=b
for n,p,k in (('ANCHOR_FrontLeft_Local000',(0,0,0),dict(bank_uv='201,-688.5',model_height=57.47)),('ANCHOR_PlotCentre',(16,14.5,0),dict(bank_uv='217,-703')),('SOCKET_CupHook',hk,{}),('SOCKET_SaddleStop',D['spring']['saddle_stop_XYZ'],dict(rider_eye_above_ground=2.30)),('SOCKET_Dismount',(24.9,11.4,gz(24.9,11.4)),{}),('SOCKET_HorseBay',(27.8,21.4,F0),{}),('SOCKET_R',D['sightlines']['origin_XYZ'],{}),('SOCKET_HearthSmoke',(xm,ym,8.36),{})): empty(n,p,**k)
def cam(n,p,t,fov=None,ortho=None,clip=.05,res=(1600,1000)):
    c=bpy.data.cameras.new(n); o=bpy.data.objects.new(n,c); RG.objects.link(o); o.location=p; o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); c.sensor_fit='HORIZONTAL'; c.clip_start=clip; c.clip_end=400; o['res_x'],o['res_y']=res
    if ortho: c.type='ORTHO'; c.ortho_scale=ortho
    else: c.angle=math.radians(fov)
eye=lambda x,y,h:(x,y,gz(x,y)+h)
R=(15.8867,-7.0092,1.8669); cam('CAM_01_Ride_R',R,(R[0],R[1]+10,R[2]),76)
cam('CAM_02_Front_Matched02A',(24.8,-20,4.2),(24.8,0,4.2),ortho=17.,clip=.1); cam('CAM_03_Lane_Matched02B',(-20,20.6,4.2),(0,20.6,4.2),ortho=14.,clip=.1); cam('CAM_04_Plan_Matched01A',(16,14.5,60),(16,14.5,0),ortho=49.,clip=1); bpy.data.objects['CAM_04_Plan_Matched01A'].rotation_euler=(0,0,0)
cam('CAM_05_SectionS_Matched03S',(24.8,2.25,4.2),(24.8,22.25,4.2),ortho=17.,clip=20.); cam('CAM_06_Oblique_FromSpring',(9.2,5.2,9.6),(24.2,20.2,2.4),44); cam('CAM_07_Overview',(9.5,-13,13.5),(17.5,13.5,.2),58)
cam('CAM_08_Saddle_SpringStop',eye(13.0,4.9,2.30),(11.0,9.6,1.45),68); cam('CAM_09_Walk_Yard',eye(20.9,10.2,1.62),(23.9,18.5,2.35),72); cam('CAM_10_Walk_FootLane',eye(8.9,5.0,1.62),(6.9,11.2,1.45),70)
cam('CAM_11_Detail_StoreArch',(19.9,15.4,1.75),(22.2,18.5,1.45),58); cam('CAM_12_Store_Interior',(25.3,19.4,F0+1.62),(21.6,24.6,1.35),82); cam('CAM_13_Living_Interior',(20.75,19.2,F1+1.62),(24.6,24.4,4.35),82)
cam('CAM_14_Byre',eye(27.6,15.2,1.62),(28.7,22.5,1.35),70); cam('CAM_15_Gallery',(18.75,21.9,F1+1.62),(19.2,26.,4.5),76); cam('CAM_16_FromFields',eye(14.2,28.4,1.62),(21.0,20.0,2.6),70); cam('CAM_18_Walk_Garden',eye(22.7,7.0,1.62),(27.6,2.9,.1),66); cam('CAM_19_Detail_Cup',(13.3,7.35,2.2),(11.25,8.7,1.42),42); cam('CAM_20_Low_LaneShoulder',(14.15,-1.9,gz(14.15,0)+.42),(16.2,4.6,-.25),62); cam('CAM_21_Walk_SouthLane',(16.5,-4.6,-.36+1.62),(15.3,6.5,.25),66); cam('CAM_22_Low_Forecourt',(17.55,4.0,gz(17.55,4.)+.50),(21.8,10.6,.0),62); cam('CAM_23_Rider_NorthLane',(14.3,14.8,gz(14.3,14.8)+2.30),(14.2,25.5,.55),70); cam('CAM_24_Low_NorthCrown',(14.0,18.6,gz(14.,18.6)+.38),(13.9,24.5,.05),58); a=math.radians(-36.5); q=D['sightlines']['walking_view']['from_XYZ']; cam('CAM_25_Walk_ThreeGables_Matched05C',q,(q[0]+10*math.sin(a),q[1]+10*math.cos(a),q[2]),64,res=(1600,900))
q=D['sightlines']['inspection_cameras']['saddle522']['eye_XYZ']; cam('CAM_26_Saddle522',q,(q[0]-1.6,q[1]+10,q[2]),62); cam('CAM_27_Walk_C2_WorkPatch',eye(9.0,12.2,1.62),(5.0,16.0,1.15),72); cam('CAM_28_Walk_C1_Pinch',eye(7.75,6.1,1.62),(7.15,12.5,1.35),66)
cam('CAM_29_Walk_OrchardBend',eye(10.3,22.9,1.62),(6.9,26.3,1.55),70); cam('CAM_30_Walk_TerraceStep',(28.5,16.55,gz(28.5,16.55)+1.62),(22.2,17.9,1.0),68); wx=[S.toworld('C2',*q) for q in((4.75,18.0),(1.5,20.9))]; cam('CAM_32_C2_Interior',(*wx[0],.10+1.62),(*wx[1],.75),84); cam('CAM_31_Detail_Drain',(7.55,13.95,1.05),(4.6,13.35,.05),58); cam('CAM_17_Garden_Elevation',(52,21.3,4.2),(32,21.3,4.2),ortho=14.,clip=.1)
sun=bpy.data.lights.new('PREVIEW_Sun','SUN'); sun.energy=5.2; sun.angle=.012; sun.color=(1,.90,.74); so=bpy.data.objects.new('PREVIEW_Sun',sun); so.rotation_euler=(math.radians(47),0,math.radians(-38)); PV.objects.link(so)
w=bpy.data.worlds.new('PREVIEW_Sky'); sc.world=w; w.use_nodes=True; N=w.node_tree.nodes; K=w.node_tree.links; bg=next(n for n in N if n.type=='BACKGROUND'); tc=N.new('ShaderNodeTexCoord'); sx=N.new('ShaderNodeSeparateXYZ'); cr=N.new('ShaderNodeValToRGB'); K.new(tc.outputs['Generated'],sx.inputs[0]); K.new(sx.outputs[2],cr.inputs[0]); K.new(cr.outputs[0],bg.inputs[0])
cr.color_ramp.elements[0].color=(.62,.70,.78,1); cr.color_ramp.elements[1].color=(.13,.28,.62,1); cr.color_ramp.elements[1].position=.6; bg.inputs[1].default_value=.85
sc['coordinate_note']='X right, Y uphill, Z up. Bank U=201+X, V=-688.5-Y, model height=57.47+Z'; sc['colour_note']="Point attribute Col is linear and multiplies base colour"
sc.camera=bpy.data.objects['CAM_01_Ride_R']; sc.render.engine='CYCLES'; sc.cycles.device='CPU'
assert sorted(SCHED)==list(range(len(D['openings']))),'every scheduled opening must be built once'
bpy.ops.outliner.orphans_purge(do_recursive=True); out=os.path.join(ROOT,'SpringLane_Farm_v2.blend'); bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=out,compress=True); bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile(compress=True)
tri=lambda me:sum(len(p.vertices)-2 for p in me.polygons)
print('SAVED objects',len(bpy.data.objects),'unique mesh tris',sum(tri(m) for m in bpy.data.meshes))
for c in M.children: print(c.name,len(c.objects),sum(tri(o.data) for o in c.objects if o.type=='MESH'))

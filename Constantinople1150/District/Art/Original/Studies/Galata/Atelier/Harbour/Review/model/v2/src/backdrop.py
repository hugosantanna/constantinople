"""Joining ground (owned) and switchable review backdrop (not for export). Cameras and light live in STAGING."""
import csv
ACT={r[0].split(' / ')[0]for r in csv.reader(open(os.path.join(st.IN,'SceneryActions.csv'),encoding='utf8'))}
gx=np.r_[np.arange(-202,-114,4.),np.arange(-114,-110,.5),np.arange(-110,-13,.25),np.arange(-13,8.01,.5),np.arange(12,84,4.)];gn=np.r_[np.arange(-62,-14,3.),np.arange(-14,10,.5),np.arange(10,60,.25),np.arange(60,150.01,.5),np.arange(154,234,4.)]
GX,GN=np.meshgrid(gx,gn,indexing='ij');H=st.ground(GX,GN);inz=np.full(GX.shape,np.inf);wall_=np.zeros(GX.shape,bool)
for k,p,f in ZONES:
    m=inside(p,GX,GN)
    if m.any():inz[m]=np.minimum(inz[m],np.asarray(f(GX[m],GN[m])))
for k,w in st.WALL.items():m=inside(w,GX,GN);inz[m]=np.minimum(inz[m],st.B[k]['ffl']);wall_|=m
IN_=np.isfinite(inz);LIM_=inlim(GX,GN);HG=H.copy();DS=np.full(GX.shape,99.)
for i,j in zip(*np.nonzero(IN_|LIM_)):
    x,n=GX[i,j],GN[i,j];q=KZ.find((x,n,0));DS[i,j]=-q[2]if IN_[i,j]else q[2]
    if IN_[i,j]:
        z=inz[i,j]-.30
        if q[2]<.40 and not wall_[i,j]:z=min([inz[i,j]-.10]+[SZ[g[1],2]-.09 for g in KZ.find_range((x,n,0),.45)])
        HG[i,j]=z if n>11.7 else min(inz[i,j]-.30,H[i,j])
    else:
        HG[i,j]=soil(x,n,H[i,j],True)
        if KR and KR.find((x,n,0))[2]<.36:HG[i,j]=min(HG[i,j],SZ[q[1],2]-.05)
        kd=KL.find((x,n,0))[2] # the return over a drop shows its face
        if kd<1.2:g=float(np.clip((kd-.7)/.5,0,1));HG[i,j]=min(HG[i,j],H[i,j]+.04+g*max(0,HG[i,j]-H[i,j]))
P=np.stack([GX,GN,HG],2);I,J=len(gx),len(gn);idx=np.arange(I*J).reshape(I,J);F=np.stack([idx[:-1,:-1],idx[1:,:-1],idx[1:,1:],idx[:-1,1:]],2).reshape(-1,4);d=DS.ravel()[F]
lm=LIM_.ravel()[F];hid=IN_.ravel()[F].all(1)&(d<-.55).all(1);own=lm.any(1)&~hid;back=~lm.any(1)&~hid;zf_=HG.ravel()[F].mean(1);V=P.reshape(-1,3)
a_,b_=[A(*[float(v)for v in st.unbank(u,w)])for u,w in((-128,-149),(-4,-77))];ab=b_-a_;c=V[F].mean(1);tr=np.clip(((c[:,:2]-a_)@ab)/(ab@ab),-1.2,2.5);old=np.linalg.norm(c[:,:2]-(a_+tr[:,None]*ab),axis=1)<1.5
w=.80+.20*wob(V[:,0]*.13,V[:,1]*.13,0*V[:,0]);tn=w[:,None]*A(1,.98,.93)
# trodden earth beside the paving, turf beyond it. The edge between them is a contour of one smooth field, cut through the triangles
cw=wob(V[:,0]*.45,V[:,1]*.45,0*V[:,0]);dz_=np.abs(DS.ravel())+.30*(wob(V[:,0]*1.6,V[:,1]*1.6,0*V[:,0]+4)-.5);dz_[DS.ravel()>90]=9.;qu=(V[:,0]>-77.5)&(V[:,0]<-47)&(V[:,1]>14)&(V[:,1]<58)
tv=np.clip(((V[:,:2]-a_)@ab)/(ab@ab),-1.2,2.5);dt=np.linalg.norm(V[:,:2]-(a_+tv[:,None]*ab),axis=1)
SF=np.maximum.reduce([.44-dz_,np.where(qu,.8+1.3*(cw-.5)-dz_,-9),np.where(LIM_.ravel(),(cw-.74)*1.5,-9),(.75-V[:,2])*.8,np.where((np.abs(V[:,0]+80.7)<4.6)&(V[:,1]<11.7),.6,-9),1.5-dt+.3*(cw-.5)]);SF=np.where(np.abs(SF)<.004,.004,SF)
dry=np.clip(1+SF/.55,0,1)[:,None];tn=tn*(1-dry)+tn*A(1.0,.86,.62)*dry
def sub(name,c,sel):
    m=MB(name);Q=F[sel];tr=np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]]);s=SF[tr]>0;full=s.all(1);none=~s.any(1);mix=tr[~full&~none];VV=[];cut={}
    def mid(a,b):
        k=(min(a,b),max(a,b))
        if k not in cut:
            u=np.clip(SF[k[0]]/(SF[k[0]]-SF[k[1]]),.04,.96);cut[k]=len(V)+len(VV);VV.append(np.r_[V[k[0]]*(1-u)+V[k[1]]*u,tn[k[0]]*(1-u)+tn[k[1]]*u])
        return cut[k]
    E_=[];G_=[]
    for t_ in mix:
        p=[SF[i]>0 for i in t_];o=next(i for i in range(3)if p.count(p[i])==1);a,b,d_=t_[o],t_[(o+1)%3],t_[(o+2)%3];u,v=mid(a,b),mid(a,d_);one=[(a,u,v)];two=[(u,b,d_),(u,d_,v)]
        (E_ if p[o]else G_).extend(one);(G_ if p[o]else E_).extend(two)
    W=np.array(VV)if VV else np.zeros((0,6));AV=np.concatenate([V,W[:,:3]]);AT=np.concatenate([tn,W[:,3:]])
    ea=np.array([1,1.,1.])/A(1.0,.86,.62)
    for mat,q in(('Turf',np.concatenate([tr[none],np.array(G_,int).reshape(-1,3)])),('Earth',np.concatenate([tr[full],np.array(E_,int).reshape(-1,3)]))):
        if len(q):u,inv=np.unique(q,return_inverse=True);m.add(AV[u],inv.reshape(-1,3),mat,tint=np.clip(AT[u]*(ea if mat=='Earth'else 1),0,1),smooth=True,off=False,up=True)
    return put(m,name,c)
sub('HB_Ground_JoiningBank',CG,own)['note']='owned soil inside WorkLimits.json. Vertices beyond the limit keep the sampled game level';sub('BACKDROP_ExistingGround',BD,back)
nU=0 # walkable soil between houses inside the quarter: whole cells in the open, small ones against the paving
def clear_(x,n):return not zone_at(x,n)and not any(inside(w,x,n)for w in WP)
def cell(a,b,w):
    global nU
    q=[];mid=soil(a+w/2,b+w/2)
    for x,n in rect(a,b,a+w,b+w):y=zone_at(x,n);q.append((x,n,min(y[1],mid)-.06 if y else soil(x,n)))
    hull_proxy('HB_Ground_JoiningBank',[(x,n,z-.5)for x,n,z in q]+q);nU+=1
for a in np.arange(-77.,-47.7,1.5):
    for b in np.arange(16.,58.,1.5):
        s_=[clear_(a+u,b+v)for u in(0,.375,.75,1.125,1.5)for v in(0,.375,.75,1.125,1.5)]
        if all(s_):cell(a,b,1.5)
        elif any(s_):
            for u in(0,.75):
                for v in(0,.75):
                    if clear_(a+u+.375,b+v+.375)and not(KR and KR.find((a+u+.375,b+v+.375,0))[2]<.42):cell(a+u,b+v,.75)
print('soil proxies',nU)
def onsoil(x,n):
    ok,h,_,_=OBJ['HB_Ground_JoiningBank'].ray_cast((x,n,40),(0,0,-1));return h.z if ok else soil(x,n)
bpy.context.view_layer.update()
# grass keeps to the joints of the edging and to soil nobody crosses
r=seed('tufts')
for q in range(300):
    c,o=EDGE[int(r.integers(0,len(EDGE)))];x,n=c+o*r.uniform(.0,.32)+A(-o[1],o[0])*r.uniform(-.4,.4)
    if zone_at(x,n)or any(inside(w,x,n)for w in WP)or(KR and KR.find((x,n,0))[2]<.45):continue
    place('WeedTuft',x,n,onsoil(x,n)-.012,r.random()*6,r.uniform(.6,1.4))
k=0
while k<240:
    x,n=r.uniform(-90,-15),r.uniform(17.5,59)
    if float(wob(np.array([x*.35]),np.array([n*.35]),np.array([7.]))[0])<.5 or not inlim(np.array([x]),np.array([n]))[0]or zone_at(x,n)or any(inside(w,x,n)for w in WP)or KZ.find((x,n,0))[2]<.25 or(KR and KR.find((x,n,0))[2]<.45):k+=.05;continue
    place('WeedTuft',x,n,onsoil(x,n)-.012,r.random()*6,r.uniform(.7,1.5));k+=1
# water
wm=bpy.data.materials.new('BD_Water');wm.use_nodes=True;N=wm.node_tree.nodes;L=wm.node_tree.links;p=next(q for q in N if q.type=='BSDF_PRINCIPLED');p.inputs['Base Color'].default_value=(.012,.085,.085,1);p.inputs['Roughness'].default_value=.07;wm.diffuse_color=(.012,.085,.085,1)
t=N.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=1.1;t.inputs['Detail'].default_value=5;co=N.new('ShaderNodeTexCoord');mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(.55,1.5,1);bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.45;bp.inputs['Distance'].default_value=.16
L.new(co.outputs['Object'],mp.inputs[0]);L.new(mp.outputs[0],t.inputs['Vector']);L.new(next(o for o in t.outputs if o.name in('Fac','Factor')),bp.inputs['Height']);L.new(bp.outputs[0],p.inputs['Normal'])
me=bpy.data.meshes.new('BACKDROP_Water');me.from_pydata([(-900,-900,0),(900,-900,0),(900,60,0),(-900,60,0)],[],[(0,1,2,3)]);me.materials.append(wm);o=bpy.data.objects.new('BACKDROP_Water',me);BD.objects.link(o)
def extr(m,poly,z0,z1,mat,tint,ins=1.):
    poly=[tuple(p)for p in poly]
    if area(poly)<0:poly=poly[::-1]
    c=np.mean(poly,0);top=[tuple(c+(A(*p)-c)*ins)for p in poly];k=len(poly);i=np.arange(k);j=(i+1)%k;m.add([(*p,z0)for p in poly]+[(*p,z1)for p in top],np.stack([i,j,j+k,i+k],1),mat,tint=tint*.85);m.poly([(*p,z1)for p in top],mat,tint=tint,up=True)
r=seed('bd')
for nm,mat,ins,lim in(('SykaiStones','Limestone',.62,1),('SykaiGardens','Rubble',1.,1),('SykaiPlots','Rubble',1.,1),('SykaiStages','TimberAged',1.,0)):
    m=MB(nm)
    for a in json.load(open(os.path.join(st.IN,nm+'.json'))):
        if a['id']in ACT:continue
        q=np.stack(st.unbank(*np.array(a['uv']).T),1);c=q.mean(0)
        if not(-190<c[0]<75 and -45<c[1]<215) or len(q)<3:continue
        extr(m,q,a['z'][0]-(.15 if lim else 0),a['z'][1],mat,r.uniform(.6,.95)*A(1,.98,.94),ins)
    put(m,'BACKDROP_'+nm,BD)
def treeproto(j):
    m=MB('tree%d'%j);r=seed('tree',j);R_=[1.25,1.35,2.9,2.5,2.45][j];Hh=[3.6,4.2,6.6,5.8,6.2][j]
    m.tube([(0,0,-.5),(.06,.03,Hh*.2),(-.05,.05,Hh*.42),(.05,0,Hh*.7)],[.16*R_**.5,.13*R_**.5,.1*R_**.5,.03],'TimberAged',8,.75)
    for i in range(9 if j>1 else 6):
        a=i*2.4;q=R_*.56*(.3+.7*r.random());z=Hh*(.48+.42*r.random());c=(q*math.cos(a),q*math.sin(a),z);m.tube([(0,0,Hh*.36),(c[0]*.5,c[1]*.5,(Hh*.40+z)/2),c],[.07,.045,.02],'TimberAged',5,.7);s=R_*r.uniform(.36,.50);props.foliage(m,c,(s,s,s*.72),420 if j>1 else 260,.19,f't{j}{i}',[(.80,.86,.62),(.62,.72,.52),(.74,.88,.50),(.86,.92,.60),(.66,.78,.46)][j])
    return m.mesh('BACKDROP_TreeProxy%d'%j)
TP=[treeproto(j)for j in range(5)];BP=[]
for j in range(3):m=MB('bush%d'%j);s=[1.3,.9,1.05][j];props.foliage(m,(0,0,s*.35),(s,s,s*.6),420,.16,f'b{j}',(.72,.80,.52));BP.append(m.mesh('BACKDROP_ShrubProxy%d'%j))
HP={};fort=[]
for i,q in enumerate(csv.DictReader(open(os.path.join(st.IN,'PortPreserve.csv')))):
    k=q['key'];u,v,yaw,s=[float(q[c])for c in('u','v','yaw_deg_relative_to_bank','scale')];x,n=[float(c)for c in st.unbank(u,v)];o=None
    if k=='fortCorner':fort.append((x,n))
    if not(-190<x<78 and -40<n<228):continue
    if k.startswith('DistantTree'):o=bpy.data.objects.new(f'BACKDROP_Tree_{i+2}',TP[int(k[-1])])
    elif k.startswith('SykaiBush')and f'PortPreserve.csv:{i+2}'not in ACT:o=bpy.data.objects.new(f'BACKDROP_Shrub_{i+2}',BP[int(k[-1])])
    elif k.startswith('Prospect'):
        j=int(k[8:])
        if j not in HP:
            w=9.611+math.sin(5*j)*2.;d=7.181+(j%4)*.627;m=MB('prospect%d'%j);m.box((-w/2,-d/2,-1.5),(w/2,d/2,4.7),'LimeWorn',tint=(1,.95,.86));b=dict(x0=-w/2,x1=w/2,n0=-d/2,n1=d/2,overhang=.55,ffl=0,eaves=4.5,pitch=.4,form='gable',ridge_z=4.5+(d/2+.55)*.4);roof(m,m,b,seed('p',j))
            for sd in(-1,1):m.add([(sd*w/2,-d/2,4.7),(sd*w/2,d/2,4.7),(sd*w/2,0,4.5+d/2*.4)],(0,1,2),'LimeWorn',flip=sd<0,tint=(1,.95,.86))
            for z in(1.1,):
                for x_ in(-w*.28,w*.1,w*.33):m.box((x_-.45,-d/2-.03,z),(x_+.45,-d/2+.1,z+1.3),'TimberAged',tint=.4)
            HP[j]=m.mesh('BACKDROP_RetainedHouse%d'%j)
        o=bpy.data.objects.new(f'BACKDROP_House_{i+2}',HP[j]);o.rotation_euler=(0,0,-math.radians(yaw-28))
    if o:BD.objects.link(o);o.location=(x,n,float(st.ground(x,n)));o.scale=(s,)*3;o.rotation_euler=o.rotation_euler if k.startswith('Pro')else(0,0,i*1.7)
m=MB('fortmass');extr(m,fort,-1.5,7.2,'Rubble',A(1,.97,.9));o=put(m,'BACKDROP_KastellionMassStandIn',BD);o['note']='plain outline block only. The existing game fort is unchanged.'
# ---------------------------------------------------------------- light and cameras
wd=bpy.data.worlds.new('STAGE_Sky');sc.world=wd;wd.use_nodes=True;N=wd.node_tree.nodes;L=wd.node_tree.links;bg=next(q for q in N if q.type=='BACKGROUND');tc=N.new('ShaderNodeTexCoord');sp_=N.new('ShaderNodeSeparateXYZ');rp=N.new('ShaderNodeValToRGB');L.new(tc.outputs['Generated'],sp_.inputs[0]);L.new(sp_.outputs[2],rp.inputs[0]);L.new(rp.outputs[0],bg.inputs[0]);e=rp.color_ramp.elements;e[0].position=0;e[0].color=(.72,.80,.86,1);e[1].position=.65;e[1].color=(.13,.30,.62,1);q=e.new(.12);q.color=(.52,.68,.84,1);bg.inputs[1].default_value=.72
sl_=bpy.data.lights.new('STAGE_Sun','SUN');sl_.energy=5.6;sl_.angle=.012;sl_.color=(1,.86,.66);so_=bpy.data.objects.new('STAGE_Sun',sl_);SG.objects.link(so_);so_.rotation_euler=Vector((-.66,-.55,.62)).to_track_quat('Z','Y').to_euler()
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.25
def cam(name,eye,tgt=None,lens=28,ortho=None,res=(1600,1000),R_=None,**kw):
    c=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,c);SG.objects.link(o);o.location=eye;c.clip_start=.05;c.clip_end=1500
    if ortho:c.type='ORTHO';c.ortho_scale=ortho
    else:c.lens=lens
    o.rotation_euler=(R_ if R_ is not None else (Vector(tgt)-Vector(eye)).to_track_quat('-Z','Y').to_matrix()).to_euler();o['res_x'],o['res_y']=res
    for k,v in kw.items():o[k]=v
ca,sa,cb,sb=math.cos(math.radians(23)),math.sin(math.radians(23)),math.cos(math.radians(34)),math.sin(math.radians(34));rt=A(ca,-sa,0);up=A(sb*sa,sb*ca,cb);bk=np.cross(rt,up);t_=A(-61.5,20,0)+2.05*rt+5.8*up
cam('CAM_01_Sheet06_Ortho',t_+bk*150,ortho=113.6,res=(1817,1083),R_=Matrix(np.stack([rt,up,bk],1).tolist()))
cam('CAM_02_Sheet04_Front_Ortho',(-58.8,-60,4.43),(-58.8,0,4.43),ortho=56.8,res=(1800,390),first_row=1)
cam('CAM_03_Sheet04_M1Return_Ortho',(-47.9,19.35,5.9),(-53,19.35,5.9),ortho=13.7,res=(1300,1000),only='M1')
cam('CAM_04_Painting_Quay',(-28,-80,46),(-59,19,2.5),lens=43,res=(1536,1024))
cam('CAM_05_Berth_Approach_165',(-61.35,-14.3,1.32+1.65),(-60.6,20,4.35),lens=25)
# the two matched stations of sheet 10: level camera, picture plane square to Y, horizon set by lens shift
FW=Matrix(((1,0,0),(0,0,-1),(0,1,0)))
for nm,eye,foc,hor in(('CAM_06_Sheet10_Quay_165',(-61.5,-.8,3.49),748,.651),('CAM_07_Sheet10_Landing_165',(-61.5,21.4,4.33),520,.637)):
    cam(nm,eye,lens=36*foc/1110,res=(1665,831),R_=FW);bpy.data.cameras[nm].shift_y=(hor-.5)*554/1110
lb=st.LANE[np.argmin(np.abs(st.LANE[:,1]-68))];cam('CAM_08_UphillRider_230',(lb[0],lb[1],lb[2]+2.30),(-46.9,40,5.0),lens=25)
cam('CAM_09_MarketStair_162',(-62.3,5.6,1.84+1.62),(-60.75,24,4.55),lens=23,res=(1536,1024))
cam('CAM_10_Detail_FactorFront',(-58.9,8.4,3.5),(-54.6,17,4.9),lens=33)
cam('CAM_11_Detail_Cooper',(-65.6,9.6,3.35),(-69.8,17.6,2.9),lens=28)
cam('CAM_12_HullBay',(-75.3,3.6,3.5),(-81.6,18.5,3.1),lens=26)
cam('CAM_13_SilkCourt_230',(-44.6,46.0,float(st.lanez(46))+2.3),(-28,45.2,5.5),lens=24)
cam('CAM_14_StairFromAbove_162',(-61.9,55.4,5.2+1.62),(-60.9,20,2.6),lens=25)
cam('CAM_15_FactorShop_162',(-51.4,17.75,1.84+1.62),(-54.6,22.6,3.0),lens=19,exposure=3.9)
cam('CAM_16_SeaWallDetail',(-70.6,-9.2,1.25),(-63.2,-2.5,1.0),lens=30)
cam('CAM_17_TwineCourt_162',(-57.3,35.9,3.52+1.62),(-54.2,43.2,4.6),lens=22)
cam('CAM_18_DrainLane_162',(-75.8,30.6,3.05+1.62),(-73.5,45,4.6),lens=22)
sc.camera=bpy.data.objects['CAM_09_MarketStair_162']
print('backdrop',round(time.time()-t0,1))

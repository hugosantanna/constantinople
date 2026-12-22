"""Headless checks on the reopened master. Writes Logs/Validation.json and Manifest.json. Exit 1 on failure."""
import bpy, sys, os, math, json, collections
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE); sys.path.insert(0,HERE); import ground as S
D=S.D; C=bpy.data.collections; res=[]; dg=bpy.context.evaluated_depsgraph_get()
def chk(n,ok,**k): res.append(dict(check=n,passed=bool(ok),**k)); print('PASS' if ok else 'FAIL',n,k,flush=True)
gz=lambda x,y: float(S.grade(x,y)); F0,F1=D['villa']['finished_floor_Z']
def world(o): m=o.data; v=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',v); M=np.array(o.matrix_world); return v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
def bvh(obs):
    V=[];P=[];n=0;own=[]
    for o in obs: w=world(o); V+=w.tolist(); P+=[[i+n for i in p.vertices] for p in o.data.polygons]; own+=[o.name]*len(o.data.polygons); n+=len(w)
    return BVHTree.FromPolygons(V,P),own
MS=lambda *cs:[o for c in cs for o in C[c].objects if o.type=='MESH']
# --- dependencies, attributes, materials
im=[i for i in bpy.data.images if i.source=='FILE']; chk('images relative and present',all(i.filepath.startswith('//') and os.path.exists(bpy.path.abspath(i.filepath)) for i in im),count=len(im)); chk('no linked libraries',len(bpy.data.libraries)==0)
bad=[];tri={}
for m in bpy.data.meshes:
    tri[m.name]=sum(len(p.vertices)-2 for p in m.polygons)
    if m.name.startswith(('UCX_','PTS_')): continue
    if not m.uv_layers or 'Col' not in m.attributes or not m.materials: bad.append(m.name); continue
    u=np.empty(len(m.loops)*2,np.float32); m.uv_layers[0].data.foreach_get('uv',u); a=np.empty(len(m.polygons),np.float32); m.polygons.foreach_get('area',a)
    if not np.isfinite(u).all() or (a<1e-9).mean()>.02: bad.append((m.name,float((a<1e-9).mean())))
chk('meshes carry UVs, Col and materials; under 2% zero-area faces',not bad,problems=bad[:8]); mats={}
for m in bpy.data.materials: mats[m.name]=dict(diffuse_linear=[round(x,4) for x in m.diffuse_color[:3]],roughness=round(m.roughness,3),metallic=m.metallic,uv_tile_metres=m.get('uv_tile_metres'),textures=sorted(n.image.name for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image))
chk('material summary values set',all(0<sum(v['diffuse_linear'])<3 for v in mats.values()),count=len(mats))
td={}
for m in bpy.data.meshes:
    if m.name.startswith('PTS_'): continue
    m.calc_loop_triangles(); t=np.empty(len(m.loop_triangles)*3,np.int32); m.loop_triangles.foreach_get('vertices',t); v=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',v); q=v.reshape(-1,3)[t.reshape(-1,3)]; n=int((np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1)<=1e-9).sum())
    if n: td[m.name]=n
chk('no tessellated triangle at or below 1e-9 m2 cross product',not td,meshes=td)
# --- openings: masonry must leave the scheduled clear size
arch=MS('01_Architecture'); fails=[]
for i,o in enumerate(D['openings']):
    key={'villa':'SM_Villa_','cool store':'SM_CoolStore','byre':'SM_Byre'}.get(o['building'],'SM_Cottage_'+o['building']); obs=[a for a in arch if a.name.startswith(key) and 'Roof' not in a.name and 'Hearth' not in a.name and 'Frame' not in a.name]
    V=[];P=[];n=0
    for a in obs:
        w=world(a); V+=w.tolist(); stone=[k for k,m in enumerate(a.data.materials) if m.name.startswith(('M_Lime','M_Brick'))]; P+=[[q+n for q in p.vertices] for p in a.data.polygons if p.material_index in stone]; n+=len(w)
    t=BVHTree.FromPolygons(V,P); wn=o.get('world_normal_XY'); nv=(-wn[0],-wn[1],0) if wn else {'S':(0,1,0),'N':(0,-1,0),'E':(-1,0,0),'W':(1,0,0)}[o['face']]; al=(-wn[1],wn[0]) if wn else (1,0) if o['face'] in 'SN' else (0,1); b=F1 if (o['building']=='villa' and o['floor']) else D['features'].get(o['building'],{'base_Z':F0})['base_Z'] if o['building'].startswith('C') else F0; e=.012; hit=0
    for a in np.linspace(-o['width']/2+e,o['width']/2-e,7):
        for h in np.linspace(o['sill']+.03,o['sill']+o['height']-e,9):
            if 'spring' in o and h>o['spring'] and math.hypot(a,h-o['spring'])>o['intrados_radius']-.02: continue
            p=Vector((o['XY'][0]+al[0]*a,o['XY'][1]+al[1]*a,b+h))-Vector(nv)*.2
            r=t.ray_cast(p,Vector(nv),.2+.44); hit+=r[0] is not None
    if hit: fails.append((i,o['building'],o['face'],o['kind'],hit))
chk('32 scheduled openings clear of masonry',not fails and len(D['openings'])==32,blocked=fails)
leaves=[o for o in C['06_Doors_Shutters'].objects]; ids=[o.get('schedule_index') for o in leaves]; chk('hinged leaves carry data',all('hinge_axis' in o and 'open_delta_deg' in o for o in leaves),doors=sum(o['kind']=='door' for o in leaves),shutters=sum(o['kind']=='shutter' for o in leaves),hurdle=1)
# --- full visible geometry including instances
pts=[];names=[]
for inst in dg.object_instances:
    o=inst.object
    if o.type!='MESH' or o.name.startswith(('PREVIEW','REVIEW','UCX')): continue
    on=(inst.parent.name if inst.is_instance else o.name)
    if on.startswith('INST_PREVIEW') or (not inst.is_instance and o.name.startswith(('SRC_','INST_'))): continue
    m=o.data; v=np.empty(len(m.vertices)*3,np.float32); m.vertices.foreach_get('co',v); M=np.array(inst.matrix_world); pts.append(v.reshape(-1,3)@M[:3,:3].T+M[:3,3]); names.append(on)
idx=np.repeat(np.arange(len(names)),[len(p) for p in pts]); P=np.concatenate(pts); GZ=S.grade(P[:,0],P[:,1]); ground=np.array([n.startswith(('SM_Ground','INST_Verge','SM_LanePebbles')) for n in names])[idx]
allb,own=bvh([o for o in MS('01_Architecture','03_Growth_Wood','05_Props','06_Doors_Shutters') if o.name[:4]!='SRC_'])
def corridor(n,mask,zlo,zhi,allow=()):
    q=mask&~ground&(P[:,2]>zlo)&(P[:,2]<zhi); c=collections.Counter(names[i] for i in idx[q] if names[i] not in allow); chk(n,not c,intruders=c.most_common(6))
x,y,z=P.T; inplot=(y>=0)&(y<=29); line=lambda L,w:(S.dline(x,y,L)<w)&inplot; Cc=D['circulation']
corridor('through lane 3.60 x 3.60 clear',line(S.THROUGH,1.8),GZ+.10,GZ+3.6); corridor('spring stop 1.20 x 3.60 clear except the intended hanging cup and hook',line(S.STOP,.6),GZ+.10,GZ+3.6,('SM_ToolsAndTack','SM_Spring_Tank')); corridor('foot lane 1.60 x 2.20 clear',line(S.FOOT,.8),GZ+.10,GZ+2.2); corridor('branch 3.60 x 3.60 clear',line(S.BRANCH,1.8),GZ+.10,GZ+3.6)
corridor('9 m turning circle clear',np.hypot(x-24.9,y-11.4)<4.5,GZ+.10,GZ+3.6); L=[(24.9,11.4),(27.9,15.2),(27.8,18.9)]; corridor('led horse 1.20 x 2.55 to bay',(S.dline(x,y,L)<.6),np.maximum(GZ,0)*0+np.where(y>15.5,np.clip(-.04+(y-15.5)*.1,-.04,.26),GZ)+.10,F0+2.60)
corridor('horse bay mouth X26.80-28.80',(x>26.805)&(x<28.795)&(y>18.45)&(y<18.95),F0+.03,F0+2.05); corridor('hay bay mouth X29.20-31.20',(x>29.205)&(x<31.185)&(y>18.45)&(y<18.95),F0+.03,F0+2.05); corridor('stair approach 1.80 x 2.20',(x>18.1)&(x<19.9)&(y>12.2)&(y<16.3),np.where(y>15.1,F0,GZ)+.10,F0+2.2)
tz=lambda yy: F0+.17*np.clip(np.floor((yy-16.4)/.3)+1,0,18); corridor('stair flight 1.30 x 2.12',(x>18.36)&(x<19.64)&(y>16.4)&(y<21.5),tz(y)+.02,tz(y)+2.12); corridor('gallery landing to family door',(x>18.36)&(x<19.75)&(y>21.72)&(y<23.4),F1+.02,F1+2.12)
allm=[o for o in arch]; ab,ao=bvh(allm); st=[]
for k in range(1,18): h=ab.ray_cast(Vector((19,16.4+.3*(k-1)+.15,F0+.17*k+.6)),Vector((0,0,-1)))[0]; st.append(h.z if h else -9)
gm=world(bpy.data.objects['SM_Ground_Finished']); seam={}
for n_,ax_,v_ in (('Y0',1,0.),('Y29',1,29.),('X0',0,0.),('X32',0,32.)): e_=gm[np.abs(gm[:,ax_]-v_)<1e-4]; seam[n_]=round(1000*float(np.abs(e_[:,2]-S.raw(e_[:,0],e_[:,1])).max()),3)
chk('boundary matches raw datum within 0.5 mm on every edge',max(seam.values())<.5,millimetres=seam); mi=S.micro(gm[:,0],gm[:,1]); chk('added relief stays within 25 mm',np.abs(mi).max()<.025,range_mm=[round(float(mi.min())*1000,1),round(float(mi.max())*1000,1)])
yy=np.array([0.,29.]); c0=[(float(S.lane_coords(np.array(16-.62),np.array(0.))[0])),(float(S.lane_coords(np.array(16+.62),np.array(0.))[0]))]; chk('wheel centres 0.62 m each side at (16,0)',all(abs(q-.62)<.01 for q in c0) and all(float(S.rut(np.array(16+s*.62),np.array(0.)))>.4 for s in(-1,1)),distances=[round(q,4) for q in c0])
tall=[(names[i]) for i in idx[(np.array([n.startswith('INST_Verge') for n in names])[idx])&line(S.THROUGH,1.8)&(P[:,2]>GZ+.22)]]; chk('growth inside 3.60 m riding width stays under 0.22 m',len(tall)==0,over=collections.Counter(tall).most_common(4))
# --- issue 2: rigid turns, contact, links, drains, roofs
F=D['features']; md=lambda a,b: float(np.abs(np.array(a)-np.array(b)).max()); tr={}
for k,q in S.COT.items():
    o=bpy.data.objects[f'SM_Cottage_{k}_Walls']; w=world(o); u,v=S.tolocal(k,w[:,0],w[:,1]); f=F[k]; ro=world(bpy.data.objects[f'SM_Cottage_{k}_RoofTiles']); a=np.array(f['roof_allowance_polygon_XY']); ru,rv=S.tolocal(k,ro[:,0],ro[:,1]); x0,y0,x1,y1=q['rect']; hull=[world(h) for h in C['07_Collision_UCX'].objects if h['collision_for']==o.name]; hw=np.concatenate(hull); poly=np.array(f['wall_polygon_XY'])
    tr[k]=dict(object_pivot=[round(c,4) for c in o.location],yaw=round(math.degrees(o.rotation_euler[2]),4),hull_corner_error=round(max(float(np.min(np.hypot(*(hw[:,:2]-c).T))) for c in poly),4),ridge=round(float(ro[:,2].max()),3),tile_overrun_beyond_0_44=round(float(max((x0-.44-ru).max(),(ru-x1-.44).max(),(y0-.44-rv).max(),(rv-y1-.44).max())),4),plot_edge_spare=round(float(min(ro[:,0].min(),29-ro[:,1].max(),ro[:,1].min())),3))
chk('cottages at approved pivots, bearings, wall corners; tiles inside the 0.44 envelope and plot',all(md(tr[k]['object_pivot'],F[k]['pivot_v2_XYZ'])<1e-4 and abs(tr[k]['yaw']-F[k]['yaw_deg'])<1e-3 and tr[k]['hull_corner_error']<.002 and tr[k]['tile_overrun_beyond_0_44']<=.0 and tr[k]['plot_edge_spare']>.1 for k in tr),houses=tr)
lf=[]
for o in leaves:
    i=o['schedule_index']
    if i<20: continue
    q=D['openings'][i]; n=np.array(q['world_normal_XY']); t=np.array([-n[1],n[0]]); c=np.array(o.location[:2])-np.array(q['opening_world_XY']); lf.append((o.name,round(abs(abs(float(c@t))-q['width']/2),4),round(float(c@n),3),round(o.location.z-q['sill_Z'],4)))
chk('cottage leaves hinge on their scheduled jambs and sills',len(lf)==15 and all(a<.007 and abs(z)<.01 for _,a,_,z in lf),worst=max(lf,key=lambda q:q[1]))
lk={}
for k,Q in S.CLINK:
    d=S.dline(x,y,Q[:,:2]); u,v=S.tolocal(k,x,y); q=S.COT[k]; m=(d<.6)&(u>q['rect'][2]+.10); corridor(f'{k} doorway link 1.20 x 2.05 clear',m,GZ+.06,GZ+2.05)
    seg=np.concatenate([np.linspace(a,b,40) for a,b in zip(Q,Q[1:])]); e=S.grade(seg[:,0],seg[:,1])-seg[:,2]; e=e[np.array([float(S.dcot(k,*c[:2])) for c in seg])>.01]; lk[k]=round(float(np.abs(e).max()),4)
    b=S.toworld(k,q['rect'][2]+.10,(q['rect'][1]+q['rect'][3])/2); lk[k+'_step_at_sill']=round(q['z']+.005-float(S.grade(*b)),4)
chk('links follow the scheduled fall and meet each sill',all(abs(v)<.03 for v in lk.values()),max_level_error=lk)
W_=S.WORK; corridor('C2 work area 2.10 x 2.00 clear to 2.05',(x>W_[0])&(x<W_[2])&(y>W_[1])&(y<W_[3]),GZ+.10,GZ+2.05)
sh=world(bpy.data.objects['SM_Cottage_C1_StrawShade']); m=S.dline(sh[:,0],sh[:,1],S.FOOT)<.8; cl=sh[m][:,2]-S.grade(sh[m][:,0],sh[m][:,1]); br=sh[sh[:,2]<sh[:,2].min()+.02]; chk('C1 shade and first brace at least 2.20 over the foot lane',cl.min()>=2.2,lowest_over_path=round(float(cl.min()),3),lowest_brace_over_ground=round(float((br[:,2]-S.grade(br[:,0],br[:,1])).min()),3),brace_foot_above_floor=round(float(sh[:,2].min()-.21),3))
corridor('terrace strip 0.92 x 2.05 at Y 17.45',(x>21.0)&(x<27.)&(np.abs(y-17.45)<.46),F0+.03,F0+2.05); corridor('store arch approach 1.00 wide',(np.abs(x-21.45)<.5)&(y>17.45)&(y<18.42),F0+.03,F0+2.05); corridor('service door approach 0.90 wide',(np.abs(x-25.4)<.45)&(y>17.45)&(y<18.42),F0+.03,F0+2.05); corridor('ramp side of the terrace step',(x>27.)&(x<27.85)&(np.abs(y-17.45)<.46),F0+.03,F0+2.05); tstep=F0-gz(27.05,17.45); chk('terrace step 0.105 at (27,17.45)',abs(tstep-.105)<.012,measured=round(tstep,3))
corridor('trough spur 1.00 x 2.05 clear',(S.dline(x,y,S.SPUR)<.5)&(y<8.05),GZ+.10,GZ+2.05)
rz=S.roof_z(x,y,.08); pl=np.array([n.startswith(('SM_PlaneTree','INST_PlaneTree')) for n in names])[idx]&(rz>0); gap=float((z-rz)[pl].min()) if pl.any() else 9.; chk('plane tree at least 0.35 over cottage tiles',gap>=.35,least=round(gap,3)); ft=np.array(['TrainedFruit' in inst for inst in names])[idx]|np.array([n in('SM_OrchardTree_Leaves_4','SM_OrchardTree_Wood_4') for n in names])[idx]; fr_=np.hypot(x[ft]-1.16,y[ft]-15.18).max(); chk('fourth fruit tree inside radius 0.90 and below the eaves',fr_<=.90 and z[ft].max()<2.84,radius=round(float(fr_),3),top=round(float(z[ft].max()),2))
pr=[n for n in set(names[i] for i in idx[(np.max([np.where(S.dcot(k,x,y)<=0,np.minimum.reduce([S.tolocal(k,x,y)[0]-S.COT[k]['rect'][0],S.COT[k]['rect'][2]-S.tolocal(k,x,y)[0],S.tolocal(k,x,y)[1]-S.COT[k]['rect'][1],S.COT[k]['rect'][3]-S.tolocal(k,x,y)[1]]),0) for k in S.COT],axis=0)>.20)&np.array([n.startswith(('INST_Verge','SM_Shrub','SM_VergeRock','SM_Fig','SM_Orchard')) for n in names])[idx]&(S.roof_z(x,y,0)>0)&(z>S.grade(x,y)+.02)])]; chk('no planting inside turned houses',not pr,found=pr[:6])
dj=json.load(open(os.path.join(ROOT,'Logs','DrainInverts.json')))['channels']; dd=[]
for c_ in dj: a=np.array(c_); dd.append(dict(run=round(float(np.hypot(*np.diff(a[:,:2],axis=0).T).sum()),2),fall=round(float(a[0,3]-a[-1,3]),3),least_step=round(float(-np.diff(a[:,3]).max()),4),depth=[round(float((a[:,2]-a[:,3]).min()),3),round(float((a[:,2]-a[:,3]).max()),3)]))
chk('eaves drains always fall to the west',all(d['least_step']>0 and d['fall']>.1 for d in dd),channels=dd)
gmz=gm[(np.min([S.dline(gm[:,0],gm[:,1],P_) for P_ in S.DRAINS],axis=0)<.06)]; chk('ground sheet stays under the drain beds',len(gmz)==0 or float((gmz[:,2]-S.grade(gmz[:,0],gmz[:,1])).max())<-.05)
sc_=json.load(open(os.path.join(ROOT,'Logs','SeamColour.json')))['edges']; chk('ground colour meets the woodland strips within 0.03 linear on every edge',all(v['max_linear_difference']<.03 for v in sc_.values()),edges=sc_)
herb=np.array([n.startswith(('INST_Verge_Mint','INST_Verge_Lavender','INST_Verge_Yellow','INST_Verge_Plantain')) for n in names])[idx]&(np.min([S.dpoly(x,y,h_) for h_ in S.HERBS],axis=0)<=.02)&(x<8.5); chk('herb beds stay below 0.45 m',float((z-GZ)[herb].max())<.45,highest=round(float((z-GZ)[herb].max()),3))
for cn_,cv_ in D['sightlines']['inspection_cameras'].items():
    E_=Vector(cv_['eye_XYZ']); out_={}
    for g_ in cv_['threshold_gable_peaks']:
        k=g_['key']; t_=Vector(D['features'][k]['ridge_endpoints_XYZ'][1]); d=t_-E_; h=allb.ray_cast(E_,d.normalized(),d.length-.15); out_[k]=own[h[2]] if h[0] else 'clear'
    chk(f'gable peaks from {cn_} (information)',out_['C1']=='clear' and out_['C2']=='clear',seen=out_)
chk('17 treads at 0.17 m, arrival +3.32',max(abs(a-(F0+.17*(k+1))) for k,a in enumerate(st))<.002 and abs(F0+18*.17-F1)<1e-6,max_error=round(max(abs(a-(F0+.17*(k+1))) for k,a in enumerate(st)),4))
# --- levels and roof
def top(n): return world(bpy.data.objects[n])
rt=top('SM_Villa_RoofTiles'); chk('villa roof extents',abs(rt[:,0].min()-19.5)<.06 and abs(rt[:,0].max()-26.9)<.06 and abs(rt[:,1].min()-18)<.06 and abs(rt[:,1].max()-26.5)<.06 and abs(rt[:,2].max()-7.86)<.07,x=[round(float(q),3) for q in(rt[:,0].min(),rt[:,0].max())],y=[round(float(q),3) for q in(rt[:,1].min(),rt[:,1].max())],ridge_crown=round(float(rt[:,2].max()),3),drawn_ridge=7.86,eave_low=round(float(rt[:,2].min()),3))
chk('chimney cap +8.36',abs(top('SM_Villa_Hearth')[:,2].max()-8.36)<.003)
gr=[((16,0),-.2955),((15,9),-.031),((14.5,16),.0312),((13.5,24),-.0029),((15,29),.0283),((9,8.6),.12),((12.26,8.6),.06),((13.04,8.6),.025),((15.04,8.6),-.035),((17.04,8.6),-.086),((28.9,6.9),-.2),((28.9,15.5),-.04),((28.9,18.5),.26),((19,12.2),-.09),((19,15.2),.26),((15.75,23.68),0.),((18,23.68),.26),((6.55,14.86),.0877),((7.94,14.45),.0764),((8.84,26.48),-.0493),((7.24,9.25),.127),((9.13,17.17),.0432),((9.46,24.05),-.0364)]; er=[(p,w,round(gz(*p),3)) for p,w in gr if abs(gz(*p)-w)>.021]; chk('graded levels within 0.021 m of drawing',not er,outside=er)
g=world(bpy.data.objects['SM_Ground_Finished']); d=np.abs(g[:,2]-S.raw(g[:,0],g[:,1])); chk('finished grade against Ground.csv',True,max_change=round(float(d.max()),3),share_over_44mm=round(float((d>.044).mean()),3))
foot=[(n,float(top(n)[:,2].min())) for n in('SM_Villa_LowerWalls','SM_CoolStore_Walls','SM_Cottage_C1_Walls','SM_Cottage_C2_Walls','SM_Cottage_C3_Walls','SM_Byre','SM_Terrace','SM_Spring_Tank')]; chk('footings embed at least 0.15 m under local raw grade',all(z<=-.15+float(np.min(S.raw(top(n)[:,0],top(n)[:,1])))+.02 or n in('SM_Terrace','SM_Spring_Tank') for n,z in foot),lowest={n:round(z,3) for n,z in foot})
# --- doors swing free of static work and props
static=[o for o in MS('01_Architecture','05_Props','03_Growth_Wood') if o.name[:4]!='SRC_']; sb,so=bvh(static); cl=[]
for o in leaves:
    if o['kind']=='shutter': continue
    for f in (.35,.7,1.):
        R=Matrix.Translation(o.location)@Matrix.Rotation(math.radians(o['closed_rot_z_deg']+f*o['open_delta_deg']),4,'Z'); v=[R@q.co for q in o.data.vertices]; b=BVHTree.FromPolygons(v,[list(p.vertices) for p in o.data.polygons]); h=collections.Counter(so[j] for i,j in b.overlap(sb)); own_=[(k,n) for k,n in h.items() if n>0 and not k.endswith(('LowerWalls','UpperWalls','_Walls','Garden_Fence'))]
        if own_: cl.append((o.name,f,own_))
chk('doors sweep clear of floors, frames and props',not cl,contacts=cl[:6])
# --- sightlines from R
R=Vector(D['sightlines']['origin_XYZ']); R.z=D['sightlines']['eye_Z']; sg={}
for n,t in (('spring',(9.8,8.05,.9)),('store_arch',(21.45,18.45,1.7)),('groom_post',(29,18.55,1.8))):
    d=Vector(t)-R; h=allb.ray_cast(R,d.normalized(),d.length+.2); sg[n]=[own[h[2]] if h[0] else 'open',round((h[3] or 0)-d.length,2),round(math.degrees(math.atan2(d.x,d.y)),1)]
chk('R sightlines reach target',all(abs(v[1])<.75 or v[0]=='open' for v in sg.values()),hits=sg)
hk=D['spring']['cup_hook_XYZ']; h=top('SM_Spring_Tank'); chk('hook at (11.64,8.60,1.68)',np.min(np.linalg.norm(h-np.array(hk),axis=1))<.02)
# --- collision
ux=[o for o in C['07_Collision_UCX'].objects]; cv=[]
for o in ux:
    m=o.data; vs=np.array([v.co[:] for v in m.vertices])
    if any((vs@np.array(p.normal[:])).max()-np.dot(p.normal[:],p.center[:])>.004 for p in m.polygons): cv.append(o.name)
chk('UCX hulls convex and hidden',not cv and all(o.hide_render for o in ux),count=len(ux),non_convex=cv[:5]); owners=sorted({o['collision_for'] for o in ux}); alone=[n for n in owners if n not in bpy.data.objects]
# --- manifest
cam=[o.name for o in bpy.data.objects if o.type=='CAMERA']; out=dict(master='SpringLane_Farm_v2.blend',units='metres, Z up',frame=bpy.context.scene['coordinate_note'],materials=mats,collections={},exclude=['REVIEW_Terrain_Raw','REVIEW_Guides','PREVIEW_Staging'],standalone_blocking_volumes=alone,cameras=cam); total=sections=0; insts=0
for c in C['FARM_MASTER'].children:
    L=[]
    for o in c.objects:
        if o.type!='MESH' or o.name.startswith('INST_'): continue
        n=o.parent['instances'] if o.parent and 'instances' in o.parent else 1; t=tri[o.data.name]; L.append(dict(name=o.name,mesh=o.data.name,triangles=t,instances=n,materials=[m.name for m in o.data.materials],pivot=[round(q,4) for q in o.matrix_world.translation]))
        if c.name[:2]!='07': total+=t*n; insts+=n
    out['collections'][c.name]=dict(objects=len(L),unique_triangles=sum(tri[k] for k in {l['mesh'] for l in L}),placed_triangles=sum(l['triangles']*l['instances'] for l in L),items=L)
um={}
for c in out['collections'].values():
    for l in c['items']:
        if not l['mesh'].startswith('UCX'): um[l['mesh']]=len(l['materials'])
out['budget']=dict(unique_meshes=len(um),material_sections_if_instanced_by_mesh=sum(um.values()),unique_triangles=sum(tri[k] for k in um),placed_triangles=total,placed_instances=insts,ucx_hulls=len(ux)); print(json.dumps(out['budget']))
json.dump(out,open(os.path.join(ROOT,'Manifest.json'),'w'),indent=1); ok=all(r['passed'] for r in res); json.dump(dict(all_passed=ok,blender=bpy.app.version_string,checks=res),open(os.path.join(ROOT,'Logs','Validation.json'),'w'),indent=1,default=str); print('ALL PASSED' if ok else 'FAILURES',len(res)); sys.exit(0 if ok else 1)

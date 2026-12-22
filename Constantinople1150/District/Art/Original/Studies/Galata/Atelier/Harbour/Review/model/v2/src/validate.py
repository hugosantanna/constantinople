"""Reopened-file checks. Reads the saved .blend, changes nothing in it, writes Validation.json, Manifest.csv and Manifest.json.
Expected values come from the approved schedules through setout.py, measured values from ray casts on the saved meshes."""
import sys,os,math,json,csv,bisect,collections
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE);sys.dont_write_bytecode=True
import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import setout as st
from kit import inside
OUT=os.path.dirname(HERE);R=collections.OrderedDict();FAIL=[]
def rec(k,ok,**d):
    R[k]=dict(result='PASS' if ok else 'FAIL',**d);print(('PASS ' if ok else 'FAIL ')+k,json.dumps(d,default=str)[:900],flush=True)
    if not ok:FAIL.append(k)
C=bpy.data.collections;deep=lambda n:[o for o in C[n].all_objects]
col=set(deep('HB_COLLISION'));mst=[o for o in deep('HB_MASTER')if o.type=='MESH' and o not in col]
leaves=set(deep('HB_MovingLeaves'));props=set(deep('HB_Props'))|set(deep('HB_Boats'))
class Tree:
    """All polygons of a set of objects, in world space, with owner lookup."""
    def __init__(s,obs):
        V=[];F=[];s.start=[];s.ob=[];b=0
        for o in obs:
            me=o.data;v=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',v);M=np.array(o.matrix_world);v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
            s.start.append(len(F));s.ob.append(o);V+=v.tolist();F+=[[i+b for i in p.vertices]for p in me.polygons];b+=len(v)
        s.t=BVHTree.FromPolygons(V,F,epsilon=0.)
    def owner(s,i):return s.ob[bisect.bisect_right(s.start,i)-1]
    def cast(s,o,d,L=100.,skip=None):
        o=Vector(o);d=Vector(d).normalized();g=0.
        while True:
            h,n,i,dist=s.t.ray_cast(o,d,L-g)
            if h is None:return None
            w=s.owner(i)
            if skip and skip(w):o=h+d*1e-3;g+=dist+1e-3;continue
            return h,n,w,g+dist
    def down(s,x,n,z,L=100.,skip=None):return s.cast((x,n,z),(0,0,-1),L,skip)
fixed=[o for o in mst if o not in props and o not in leaves]
ST=Tree(fixed);AL=Tree(mst);UX=Tree([o for o in col if o.name.startswith('UCX_') and not o.name.startswith('UCX_HB_Prop_')])
# ---------------------------------------------------------------- file, dependencies, mesh data
im=[i for i in bpy.data.images if i.source=='FILE'];bad=[i.name for i in im if not i.filepath.replace('\\','/').startswith('//textures/') or not os.path.exists(bpy.path.abspath(i.filepath))]
rec('dependencies',not bad and not bpy.data.libraries and not bpy.data.sounds and not bpy.data.texts,images=len(im),bad=bad,libraries=len(bpy.data.libraries))
bm=[]
for m in bpy.data.materials:
    if m.name.startswith('HB_') and not(m.node_tree and sum(n.type=='TEX_IMAGE'for n in m.node_tree.nodes)==3 and 'uv_metres_per_repeat'in m):bm.append(m.name)
rec('materials',not bm,count=sum(m.name.startswith('HB_')for m in bpy.data.materials),bad=bm)
E=collections.defaultdict(list);seen=set();deg=0;nuv=0
for o in mst:
    me=o.data
    if me.name in seen:continue
    seen.add(me.name);v=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',v)
    if not np.isfinite(v).all():E['nan'].append(o.name)
    a=np.empty(len(me.polygons));me.polygons.foreach_get('area',a);k=int((a<1e-9).sum());deg+=k
    if k:E['degenerate'].append((o.name,k))
    ev=np.empty(len(me.loops),int);me.loops.foreach_get('vertex_index',ev);l=len(me.vertices)-len(np.unique(ev))
    if l:E['loose'].append((o.name,l))
    if 'UVMap'not in me.uv_layers:E['no_uv'].append(o.name)
    else:
        u=np.empty(len(me.loops)*2);me.uv_layers['UVMap'].data.foreach_get('uv',u)
        if not np.isfinite(u).all() or np.ptp(u)<1e-6:E['bad_uv'].append(o.name)
    if 'Tint'not in me.color_attributes:E['no_tint'].append(o.name)
    mi=np.empty(len(me.polygons),int);me.polygons.foreach_get('material_index',mi)
    if not me.materials or None in list(me.materials) or mi.max()>=len(me.materials) or any(not m.name.startswith('HB_')for m in me.materials):E['material_slot'].append(o.name)
    if min(o.matrix_world.to_scale())<=0 or o.matrix_world.determinant()<=0:E['negative_scale'].append(o.name)
hard=[k for k in E if k not in('degenerate','loose')]
# triangles exactly as an exporter would write them, every visual, moving, prop source and collision mesh
tz=collections.Counter();tt_=0;bl=collections.Counter()
for me in {o.data.name:o.data for o in mst+[o for o in col if o.type=='MESH']}.values():
    me.calc_loop_triangles();k=len(me.loop_triangles);I_=np.empty(k*3,np.int32);me.loop_triangles.foreach_get('vertices',I_);v=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',v);q=v.reshape(-1,3)[I_.reshape(-1,3)];tt_+=k
    z=int((np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1)<1e-9).sum())
    if z:tz[me.name]=z
rec('zero_area_triangles',not tz,scope='all export and UCX meshes, cross length below 1e-9 m2 (same measure as PortQuality02)',meshes_triangles=tt_,before=dict(PortQuality02_total=2893,of_which_backdrop=188),put_right_in_source_build=json.load(open(os.path.join(OUT,'logs','FaceCleaning.json')))['total'],after=sum(tz.values()),where=dict(tz))
rec('mesh_data',not hard and deg<200,unique_meshes=len(seen),issues={k:v[:12]for k,v in E.items()},degenerate_faces=deg)
# ---------------------------------------------------------------- normals seen from the review cameras
sc=bpy.context.scene;bk=collections.Counter();tot=0;VW=Tree(mst+[o for o in deep('BACKDROP_NotForExport')if o.type=='MESH'])
for o in bpy.data.objects:
    if o.type!='CAMERA' or o.data.type!='PERSP':continue
    sc.render.resolution_x=int(o['res_x']);sc.render.resolution_y=int(o['res_y']);fr=o.data.view_frame(scene=sc);x=[p.x for p in fr];y=[p.y for p in fr];M=o.matrix_world
    for i in range(150):
        for j in range(94):
            p=Vector((min(x)+np.ptp(x)*(i+.5)/150,min(y)+np.ptp(y)*(j+.5)/94,fr[0].z));d=(M.to_3x3()@p).normalized();h=VW.cast(M.translation,d,120)
            if h:
                tot+=1
                if h[1].dot(d)>1e-4 and not any(s in h[2].name for s in('Vines','Linen','Silk','Shavings','Tuft','Canvas','Tree','Shrub','HerbPot')):
                    if '--debug'in sys.argv and bk[h[2].name.rstrip('0123456789').rstrip('_')]%25==0:print('BACK',o.name,h[2].name,[round(v,2)for v in h[0]],[round(v,2)for v in h[1]])
                    bk[h[2].name.rstrip('0123456789').rstrip('_')]+=1
rec('front_faces_in_views',sum(bk.values())/tot<.004,rays=tot,backface_hits=sum(bk.values()),by_object=dict(bk.most_common(12)),note='Leaves, cloth and shavings are two sided sheets by design and are left out')
# ---------------------------------------------------------------- set-out
csvr=lambda n:list(csv.DictReader(open(os.path.join(OUT,'inputs',n),encoding='utf8')))
inv={k:np.linalg.inv(M)for k,M in st.D.items()}
def verts(o):v=np.empty(len(o.data.vertices)*3);o.data.vertices.foreach_get('co',v);M=np.array(o.matrix_world);return v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
def pdist(poly,x,n):
    """Signed distance of points to an outline, negative inside."""
    x=np.asarray(x,float);n=np.asarray(n,float);d=np.full(x.shape,1e9)
    for a,b in zip(poly,list(poly[1:])+[poly[0]]):
        ex,en=b[0]-a[0],b[1]-a[1];t_=np.clip(((x-a[0])*ex+(n-a[1])*en)/max(ex*ex+en*en,1e-12),0,1);d=np.minimum(d,np.hypot(x-a[0]-ex*t_,n-a[1]-en*t_))
    return np.where(inside(poly,x,n),-d,d)
rows=[];TR={r['id']:r for r in csvr('Transforms.csv')};RL={r['id']:r for r in csvr('RidgeLines.csv')};PL={b['id']:b for b in st.S['buildings']}
for k,b in st.B.items():
    r=TR[k];e=bpy.data.objects[f'HB_{k}_Anchor'];w=e.matrix_world;yaw=math.degrees(w.to_euler().z);r1=dict(id=k,anchor_error_m=round((w.translation-Vector((float(r['X2']),-float(r['Y2']),float(r['Z2'])))).length,5),yaw_error_deg=round(yaw-float(r['Rz_Blender_deg']),4))
    P=[verts(o)for o in fixed if o.name==f'HB_{k}_Walls'][0];P=P[(P[:,2]>b['ffl']+.5)&(P[:,2]<b['ffl']+2.2)]
    t=[o for o in fixed if o.name==f'HB_{k}_RoofTiles'][0];z=verts(t)[:,2].max();r1.update(ridge_scheduled=b['ridge_z'],ridge_error=round(float(z-b['ridge_z']),3))
    # plan corners straight from the placed schedule, wall vertices as saved
    r1['corner_error']='open frame'if k in('B1','S2')else round(max(float(np.hypot(P[:,0]-c[0],P[:,1]+c[1]).min())for c in PL[k]['wall_xy']),3)
    r1['wall_beyond_plan']='open frame'if k in('B1','S2')else round(float(pdist([(c[0],-c[1])for c in PL[k]['wall_xy'][:4]],P[:,0],P[:,1]).max()),3)
    q=RL[k];a,c=[np.array([float(q[f'x_{s}']),-float(q[f'y_{s}'])])for s in('start','end')];T1=Tree([t]);zz=[]
    for f in(.08,.3,.5,.7,.92):
        g=a+(c-a)*f;h=T1.down(g[0],g[1],20);zz.append(round(h[0].z-float(q['ridge_z']),3)if h else 9)
    r1['ridge_line_error']=max(zz,key=abs);rows.append(r1)
rec('placement_against_schedules',len(rows)==14 and all(r['anchor_error_m']<.001 and abs(r['yaw_error_deg'])<.01 and abs(r['ridge_error'])<.06 and abs(r['ridge_line_error'])<.09 and(isinstance(r['corner_error'],str)or(r['corner_error']<.03 and r['wall_beyond_plan']<.06))for r in rows),buildings=len(rows),turned=sum(st.RZ[k]!=0 for k in st.B),rows=rows)
# every root that belongs to a turned house sits where one application of the matrix puts it. Leaves are tested against placed jambs below
bad=[];n=0;OP=csvr('OpeningPositions.csv');JB=collections.defaultdict(list)
for q in OP:
    for s in('left','right'):JB[q['id']].append((float(q[s+'_X']),-float(q[s+'_Y']),float(q['sill_Z'])-.02,float(q['head_Z'])))
for o in leaves:
    l=o.matrix_world.translation;d=min(math.hypot(l.x-x,l.y-y)for x,y,a,c in JB[o['building']]if a-.1<l.z<c);n+=1
    y=(math.degrees(o.matrix_world.to_euler().z)-o['closed_yaw_deg']-o['open_sign']*o['modelled_open_deg']+180)%360-180
    if d>.60 or abs(y)>.05:bad.append((o.name,round(d,3),round(y,2)))
gy=[g.name for g in deep('HB_Guides')if g.name.endswith('_Hinge')and abs((g['closed_yaw_deg']-bpy.data.objects['HB_'+g.name[6:-6]]['closed_yaw_deg']))>1e-3]
rec('leaf_sockets_at_placed_jambs',n==94 and not bad and not gy,leaves=n,openings=len(OP),bad=bad[:12],guide_yaw_mismatch=gy,limit='hinge within 0.60 m of a jamb in OpeningPositions.csv. Folding pairs hang one panel inside the jamb, depth in the wall is included')
# collision against visible faces: rays at every wall, 0.6 m apart
bad=[];n=0
for k,b in st.B.items():
    if k in('B1','S2'):continue
    W=PL[k]['wall_xy'][:4];cx=np.mean([w[0]for w in W]);cn=-np.mean([w[1]for w in W])
    for i in range(4):
        a=np.array([W[i][0],-W[i][1]]);c=np.array([W[(i+1)%4][0],-W[(i+1)%4][1]]);d=(c-a)/np.linalg.norm(c-a);o=np.array([d[1],-d[0]]);o=o if o@(a-[cx,cn])>0 else -o
        for s in np.arange(.3,np.linalg.norm(c-a)-.2,.6):
            for z in(.6,1.8,2.45):
                p=a+d*s+o*.10;v=Tree.cast(ST,(*p,b['ffl']+z),(*-o,0),.6,lambda w:not w.name.startswith(f'HB_{k}_'));u=UX.cast((*p,b['ffl']+z),(*-o,0),.6);n+=1
                if (v is None)!=(u is None) or v and abs(v[3]-u[3])>.09:bad.append((k,i,round(float(s),1),z,v and round(v[3],2),u and round(u[3],2)))
rec('collision_follows_walls',len(bad)<.03*n,rays=n,mismatch=len(bad),examples=bad[:14],note='Trim, jamb and shutter hardware may differ by a few centimetres')
# ---------------------------------------------------------------- market stair
zs=[];ue=[];bh=[];ob=collections.Counter()
for f in st.S['market_stair']:
    n0=-f['first_y']
    for i in range(6):
        n=n0+.38*i+.19
        for x in(-63.8,-62.6,-61.5,-60.4,-59.2):
            h=ST.down(x,n,f['upper']+2);want=f['lower']+.14*(i+1);zs.append((h[0].z-want,x,round(n,2),h[2].name));u=UX.down(x,n,f['upper']+2);ue.append(abs(u[0].z-want) if u else 9)
F0=sorted({round(-f['first_y']+.38*i,3)for f in st.S['market_stair']for i in range(6)})
for n in F0:
    h=ST.cast((-61.5,n-.3,float(st.stairz(n-.02))+.075),(0,1,0),.5) if False else None
for x in np.arange(-63.95,-59,.3):
    for n in np.arange(17.1,57.4,.25):
        z=float(st.stairz(n));h=AL.down(x,n,z+2.7)
        if h[0].z>z+.20:ob[h[2].name]+=1
        c=AL.cast((x,n,z+.3),(0,0,1),4)
        if c:bh.append((c[3]+.3,c[2].name))
m=max(abs(z[0])for z in zs)
rec('market_stair_24_risers',len(F0)==24 and m<.02 and max(ue)<.02,risers=len(F0),max_tread_error_m=round(m,4),off=[z for z in zs if abs(z[0])>.02][:6],max_collision_error_m=round(max(ue),4))
rec('market_stair_5m_clear',not ob,obstructions=dict(ob),lowest_overhead=min(bh)if bh else 'open')
# ---------------------------------------------------------------- pack lane and court
L=st.LANE;t=np.gradient(L[:,:2],axis=0);t/=np.linalg.norm(t,axis=1)[:,None];er=[];ce=[];ob=collections.Counter();ov=[];sl=0;prev=None
for i in range(0,len(L),2):
    x,n,z=L[i];nx,nn=-t[i][1],t[i][0]
    for q in(-1.92,-1.2,0,1.2,1.92):
        h=AL.down(x+nx*q,n+nn*q,z+4.0)
        if h is None:er.append((9,q,round(float(n),2),None));continue
        e=h[0].z-z
        if e>.15:ob[h[2].name+' n=%.1f'%n]+=1
        else:er.append((e,q,round(float(n),2),h[2].name))
        u=UX.down(x+nx*q,n+nn*q,z+4);ce.append((abs(u[0].z-z) if u else 9,q,round(float(n),2)))
        c=AL.cast((x+nx*q,n+nn*q,z+.3),(0,0,1),8)
        if c:ov.append((round(c[3]+.3,2),c[2].name))
er=[e for e in er if e[2]<144.3];ce=[c for c in ce if c[2]<144.3];w=max(er,key=lambda e:abs(e[0]));wc=max(ce)
rec('pack_lane_4x4_clear',not ob and (not ov or min(ov)[0]>=4),samples=len(er),obstructions=dict(ob),lowest_overhead=min(ov)if ov else 'open')
rec('pack_lane_profile',abs(w[0])<.05,scope='Final 0.2 m row at the ridge tie is left out, the ray grid there runs past the square end',worst=w,over_30mm=sum(abs(e[0])>.03 for e in er))
rec('pack_lane_collision',wc[0]<.06,worst=wc,over_60mm=sum(c[0]>.06 for c in ce))
tx,ty=st.S['pack_lane']['turn'][:2];ob=collections.Counter();mz=0;k=0
for x in np.arange(tx-5.5,tx+5.51,.2):
    for n in np.arange(-ty-5.5,-ty+5.51,.2):
        if math.hypot(x-tx,n+ty)<=5.5:
            h=AL.down(x,n,1.84+4);k+=1
            if h is None or abs(h[0].z-1.84)>.05:ob[h[2].name if h else 'hole']+=1
            else:mz=max(mz,abs(h[0].z-1.84))
rec('court_11m_empty',not ob,samples=k,obstructions=dict(ob),max_level_error=round(float(mz),3))
ob=collections.Counter();N=0
for r in csv.DictReader(open(os.path.join(OUT,'inputs','HorseTurn.csv'))):
    N+=1;x,n,a,z=float(r['x']),-float(r['y']),-math.radians(float(r['yaw_from_x_deg'])),float(r['ffl'])
    for p in np.linspace(-1.3,1.3,8):
        for q in np.linspace(-.75,.75,5):
            X,Y=x+p*math.cos(a)-q*math.sin(a),n+p*math.sin(a)+q*math.cos(a);h=AL.down(X,Y,z+3.2)
            if h is None or h[0].z>z+.12 or h[0].z<z-.25:ob[(h[2].name if h else 'hole')]+=1
rec('horse_turn_541',N==541 and not ob,poses=N,envelope='2.60 x 1.50 m, 3.2 m high',obstructions=dict(ob))
# ---------------------------------------------------------------- berth, quay, slip, streets
er=[];up=[];ce=[]
for y in np.arange(4.2,15.1,.17):
    for x in(-62.7,-61.5,-60.3):
        w=1.84-.52*min(1,(y-4)/5.2);h=ST.down(x,-y,w+2)or(0,);h=h if len(h)>1 and h[0].z>w-.1 else ST.down(x,-y+.025,w+2);u=UX.down(x,-y,w+2)
        er.append((abs(h[0].z-w),round(float(y),2),h[2].name));ce.append(abs(u[0].z-w)if u else 9)
rec('berth_ramp_to_level_head',max(er)[0]<.03 and max(ce)<.04,worst=max(er),collision_worst=round(max(ce),3),grade_pct=10.0)
er=[];ob=collections.Counter();mis=0;k=0
for x in np.arange(-76.5,-18.3,.4):
    for n in np.arange(-4.6,16.6,.4):
        if not inside(st.QUAY,x,n):continue
        h=ST.down(x,n,2.3);k+=1
        w=float(st.HF['Q'](x,n))
        if h is None or abs(h[0].z-w)>.06:
            if h is None or h[0].z<w-.06:er.append((round(float(x),2),round(float(n),2),h and round(h[0].z,2),h and h[2].name))
        u=UX.down(x,n,2.25)
        if u is None or abs(u[0].z-w)>.03:mis+=1
rec('quay_floor',len(er)<4 and mis<.01*k,samples=k,low_or_missing=er[:8],count=len(er),collision_misses=mis)
PO=np.array([(x,-y)for x,y in st.S['canopy']['posts']+st.S['canopy']['porch']['posts']+st.S['canopy']['cooper']['posts']+[p for v in st.S['projecting_elements'].values()for p in v['posts']]+[p for v in st.S['frame_post_centres'].values()for p in v]])
LP=[(k,i,p)for k,v in st.LOOP.items()if k in st.HF for i,p in enumerate(v)];res={};bad=[];cb=[]
def zat(x,n):
    for k,i,p in LP:
        if inside(p,x,n):return k,float(st.HF[k](x,n))
for k,i,p in LP:
    q=np.array(p);w=[];m=0;uw=0;post_=rim=0
    for x in np.arange(q[:,0].min()+.03,q[:,0].max(),.25):
        for n in np.arange(q[:,1].min()+.03,q[:,1].max(),.25):
            if pdist(p,x,n)>-.03:continue
            z=float(st.HF[k](x,n));h=ST.down(x,n,z+1.0,3);m+=1
            e=h[0].z-z if h else 9.
            if e>.05 and np.hypot(PO[:,0]-x,PO[:,1]-n).min()<.32:post_+=1
            elif k=='D'and 0<e<.14 and x<-76.55 and 16.3<n<27.1:rim+=1
            elif k in('B1 floor','S2 floor')and h and h[2].name.endswith(('B1_Walls','S2_Walls')):post_+=1
            elif abs(e)>.05:w.append((round(e,3),round(float(x),2),round(float(n),2),h and h[2].name))
            u=UX.down(x,n,z+.5,3);
            if u is None or abs(u[0].z-z)>.05:uw+=1;(cb.append((k,round(float(x),2),round(float(n),2),u and round(u[0].z-z,2),u and u[2].name))if len(cb)<40 else 0)
    res[f'{k}/{i}']=dict(samples=m,scheduled_posts_and_screens=post_,low_edge=rim,off=len(w),worst=max(w,key=lambda e:abs(e[0]))if w else None,collision_off=uw)
rec('surface_loops_level',all(r['off']<=.004*r['samples']+1 for r in res.values()),tolerance_m=.05,low_edge='0.12 m kerb kept inside the west rim of the drain lane above the open hull floor',loops=res)
rec('surface_loops_collision',sum(r['collision_off']for r in res.values())<.004*sum(r['samples']for r in res.values()),off=sum(r['collision_off']for r in res.values()),examples=cb[:14])
# both sides of every shared paving joint, on the saved mesh
ZF=[(k,p,st.HF[k])for k,i,p in LP]+[('Stair',p,st.flat(1.84+.84*i))for i,p in enumerate(st.LAND)]+[('Road',st.R(-47.6,5.7,-43.6,60),lambda x,n:st.lanez(n)+0*np.asarray(x,float))];jo=collections.defaultdict(list)
def zz_(x,n,no):
    for k,p,f in ZF:
        if k!=no and inside(p,x,n):return k,float(f(x,n))
for k,p,f in ZF:
    for a,b in zip(p,list(p[1:])+[p[0]]):
        a,b=np.array(a),np.array(b);L=np.linalg.norm(b-a)
        if L<.06:continue
        o=np.array([b[1]-a[1],a[0]-b[0]])/L
        for s in np.arange(.05,L,.2):
            c=a+(b-a)*s/L;g=zz_(*(c+o*.06),k)
            if not g or abs(g[1]-float(f(*c)))>.10 or pdist(p,*(c-o*.05))>-.04 or np.hypot(PO[:,0]-c[0],PO[:,1]-c[1]).min()<.36 or({k,g[0]}=={'D','B1 floor'}and c[1]>16.35):continue
            h=[ST.down(*(c+o*e),g[1]+.35,2)for e in(.05,-.05)];jo[tuple(sorted((k,g[0])))].append((abs(h[0][0].z-h[1][0].z)if all(h)else 9,round(float(c[0]),2),round(float(c[1]),2),[q and q[2].name for q in h]))
SC={tuple(sorted((r['A'],r['B'])))for r in csvr('SeamChecks.csv')};W={'|'.join(k):max(v,key=lambda q:q[0])for k,v in jo.items()};mi=[k for k in SC if k not in jo and not{'Shore','Berth'}&set(k)]
q=[(k,round(v[0],3),*v[1:])for k,v in W.items()if v[0]>.06]
rec('paving_seams',not q and not mi,joints=len(jo),worst=max((round(v[0],3),k)for k,v in W.items()),over_60mm=q,scheduled_joints_not_sampled=mi,factor_seam=W.get('Q|Road'))
# drain sections: kerb present along each scheduled length, flush paving across each mouth
bad=[];n=0
for row,a,b in st.CHEEKS:
    x=-64.2 if row=='W'else-58.8
    for v in np.arange(a+.08,b-.05,.2):
        n+=1;h=max((ST.down(x,v+q,float(st.stairz(v))+1.)for q in(-.03,.03)),key=lambda h:h[0].z);e=h[0].z-float(st.stairz(v)) # not into a joint
        if not .04<e<.20:bad.append((row,round(float(v),2),round(e,3),h[2].name))
for i,(row,a,b)in enumerate(st.CHEEKS):
    x=-64.2 if row=='W'else-58.8;nx=[c[1]for c in st.CHEEKS if c[0]==row and c[1]>b]
    for v in np.arange(b+.2,(min(nx)if nx else 57.4)-.2,.2):
        n+=1;q=zat(x,v)
        if q:
            h=ST.down(x,v,q[1]+1.)
            if abs(h[0].z-q[1])>.05:bad.append(('mouth',row,round(float(v),2),round(h[0].z-q[1],3),h[2].name))
rec('eight_drain_sections',len(st.CHEEKS)==8 and not bad,sections=len(st.CHEEKS),samples=n,bad=bad[:12])
# ---------------------------------------------------------------- openings
FA={'+Y':(0,-1),'-Y':(0,1),'+X':(1,0),'-X':(-1,0)};op=[];bad=[]
for k,b in st.B.items():
    for o in st.OPEN:
        if o['kit']!=b['kit'] or not('door'in o['kind'] or 'bay'in o['kind'] or 'entry'in o['kind']):continue
        d=np.array(FA[o['face']],float);half=(b['n1']-b['n0'])/2 if d[1] else (b['x1']-b['x0'])/2;c=np.array([b['cx'],b['cn']])
        s=np.array([o['offset'],0])if d[1] else np.array([0,-o['offset']]);p=np.array(st.turn(k,*(c+s+d*half)));tn=np.array([abs(d[1]),abs(d[0])]);d=st.D[k][:2,:2]@d;tn=st.D[k][:2,:2]@tn;hit=collections.Counter();lv=0
        for q in np.linspace(-o['clear_width']/2+.05,o['clear_width']/2-.05,7):
            for z in np.linspace(.12,o['head_or_spring']-.06,8):
                a=p+tn*q+d*.12;h=ST.cast((*a,b['ffl']+z),(*-d,0),.12+b['wall']+.05)
                if h:hit[h[2].name]+=1
        lev=[]
        for v in(.35,.0,-.35,-.8):
            a=p+d*v;h=ST.down(a[0],a[1],b['ffl']+1);lev.append(round(h[0].z-b['ffl'],3) if h else None)
        r=dict(building=k,opening=o['kind'],width=o['clear_width'],head=o['head_or_spring'],blocked=dict(hit),levels_out_to_in=lev);op.append(r)
        if hit or any(v is None or abs(v)>.04 for v in lev):bad.append(r)
rec('openings_19_clear_and_flush',len(op)==19 and not bad,count=len(op),problems=bad)
# landing rectangles in front of the 19 entries, and a 0.40 m walker who must reach every one of them
bad=[];n=0
for r in csvr('DoorLandings.csv'):
    k=r['tag'];s=np.array([float(r['sill_X']),-float(r['sill_Y'])]);dep=float(r['approach_depth']);c=np.array(PL[k]['centre_xy'])*[1,-1];M=st.D[k][:2,:2];a=max((M@np.array(v,float)for v in((1,0),(-1,0),(0,1),(0,-1))),key=lambda v:v@(s-c)/(b_['width']/2 if abs(v@M[:,0])>.5 else b_['depth']/2)if(b_:=st.B[k])else 0);l=np.array([-a[1],a[0]]);w=float(r['clear_width'])/2;hit=collections.Counter()
    for u in np.arange(-w+.05,w,.1):
        for v in np.arange(.08,dep,.1):
            p=s+a*v+l*u;z=float(r['FFL']);h=AL.down(p[0],p[1],z+2.0,4,lambda o:o in leaves);n+=1
            if h is None or abs(h[0].z-z)>.07:hit[(h[2].name if h else 'hole')]+=1
    if hit and not(r['type']=='porters bay'and all('Timber'in q for q in hit)):bad.append((k,r['type'],dict(hit)))
rec('door_landings_19',n>0 and not bad,entries=len(csvr('DoorLandings.csv')),samples=n,blocked=bad,note='The factor porch post stands in the scheduled porter apron and is passed at X -50.95')
g=.1;X0,N0=-108.,-15.4;I,J=int(94/g),int(76/g);free=np.zeros((I,J),bool);LV=np.full((I,J),np.nan)
PZ=[(p,f)for k,p,f in ZF]+[(st.R(-64,18.8+10*i,-59,20.7+10*i),lambda x,n:st.stairz(n)+.14*(1-0)+0*np.asarray(x,float))for i in range(4)]+[(st.R(-63.1,-15.2,-59.9,-4),lambda x,n:1.84-.1*np.clip(-n-4,0,5.2))]
for poly in(st.LOOP['A-link'][0],):PZ.append((poly,None))
gx,gn=np.meshgrid(X0+g*np.arange(I),N0+g*np.arange(J),indexing='ij')
TL=np.array([(p[0],p[1],p[2])for p in st.TRAIL])
for p,f in PZ:
    m=inside(p,gx,gn)&np.isnan(LV)
    if f is None:
        for i,j in zip(*np.nonzero(m)):LV[i,j]=TL[np.argmin(np.hypot(TL[:,0]-gx[i,j],TL[:,1]-gn[i,j])),2]
    elif m.any():LV[m]=np.broadcast_to(np.asarray(f(gx[m],gn[m]),float),m.sum())
low=[o for o in leaves];blk=collections.Counter()
for i,j in zip(*np.nonzero(~np.isnan(LV))):
    h=AL.down(gx[i,j],gn[i,j],LV[i,j]+1.95,3)
    if h is None or h[0].z<LV[i,j]-.2:h=AL.down(gx[i,j],gn[i,j]+.03,LV[i,j]+1.95,3) # past a 12 mm plank joint
    if h and h[0].z<LV[i,j]+.24:free[i,j]=True
    elif h:blk[h[2].name]+=1
# keep the walker's centre 0.40 m from every obstacle and every edge
r_=int(.4/g);ok=free.copy()
for a in range(-r_,r_+1):
    for b in range(-r_,r_+1):
        if math.hypot(a,b)<=r_+.01:ok&=np.roll(np.roll(free,a,0),b,1)
sd=(int(round((-61.5-X0)/g)),int(round((8-N0)/g)));seen_=np.zeros_like(ok);stack=[sd];seen_[sd]=ok[sd]
while stack:
    i,j=stack.pop()
    for a,b in((1,0),(-1,0),(0,1),(0,-1)):
        u,v=i+a,j+b
        if 0<=u<I and 0<=v<J and ok[u,v]and not seen_[u,v]and abs(LV[u,v]-LV[i,j])<.3:seen_[u,v]=True;stack.append((u,v))
miss=[]
def reach(nm,x,n,tol=.25):
    m=(np.hypot(gx-x,gn-n)<tol)&seen_
    if not m.any():miss.append((nm,round(x,2),round(n,2)))
for r in csvr('DoorLandings.csv'):reach(r['tag']+' '+r['type'],float(r['aim_X']),-float(r['aim_Y']))
for nm,x,n in(('berth head',-61.5,-14.2),('rear track',float(TL[-1][0]),float(TL[-1][1])),('carrier lane',-45.6,50),('hull frame',-78.9,24.),('silk gallery',*st.turn('S2',-20.2,42.)),('hide yard',*st.turn('T1',-102.1,17.8)),('fishing spur',-18.5,6.4)):
    if n<60.2 or nm!='rear track':reach(nm,x,n,.6)
rec('walker_040_reaches_all',not miss,cell_m=g,unreached=miss,free_area_m2=round(float(seen_.sum()*g*g),1),obstacles=dict(blk.most_common(12)))
# each leaf swings from ajar to its limit without touching anything but its own frame
FT=Tree(fixed+[o for o in props if o.type=='MESH']);bad=[];enc=[];n=0;SP=st.R(-64,16,-59,57.5);LN=st.R(-47.6,5.7,-43.6,60)
for o in leaves:
    V=np.array([v.co for v in o.data.vertices]);w=V[:,0].max();h0,h1=V[:,2].min(),V[:,2].max();th=V[:,1].mean();p0=np.array(o.matrix_world.translation);hit=collections.Counter()
    def pt(a,r,z):q=math.radians(o['closed_yaw_deg']+o['open_sign']*a);return Vector((p0[0]+r*math.cos(q)-th*math.sin(q),p0[1]+r*math.sin(q)+th*math.cos(q),p0[2]+z))
    lim=float(o['limit_open_deg']);A_=np.arange(8,lim-3,3.)
    for a in A_:
        for r in(w*.35,w*.7,w*.97):
            for z in(h0+.06,(h0+h1)/2,h1-.06):
                p,q=pt(a,r,z),pt(a+3,r,z);n+=1;d=q-p;h=FT.cast(p,d,d.length)
                if h:hit[h[2].name]+=1
            if r>w*.9 and h0+p0[2]<float(st.stairz(p0[1]))+2.2 and(inside(SP,p.x,p.y)or inside(LN,p.x,p.y)):enc.append(o.name)
    if hit:bad.append((o.name,dict(hit)))
rec('leaf_sweeps_94',len(leaves)==94 and not bad and not enc,segments=n,touching=bad[:16],count=len(bad),into_stair_or_lane=sorted(set(enc)))
# loads inside the approved reserves and pockets
RV={k:[(x,-y)for x,y in v]for k,v in st.S['fixed_reserves'].items()};PK={k:[(x,-y)for x,y in v['xy']]for k,v in st.S['work_pockets'].items()};sp=[]
for tag,poly in(('M1 loading',RV['loading']),('W1 stock',RV['hoops']),('carrier',RV['hitch']),('hull repair',RV['repair'])):
    for o in props:
        if o.get('vignette')==tag and o.type=='MESH'and not(tag=='carrier'and 'PackSaddle'not in o.name):
            v=verts(o);v=v[v[:,2]<v[:,2].min()+1.9];e=float(pdist(poly,v[:,0],v[:,1]).max())
            if e>.16:sp.append((tag,o.name,round(e,2)))
for nm,k in(('HB_TwineReelingTable','twine'),('HB_AdzeBlocks','blocks')):
    v=verts(bpy.data.objects[nm]);e=float(pdist(PK[k],v[:,0],v[:,1]).max())
    if e>.10:sp.append((k,nm,round(e,2)))
rec('loads_within_reserves',not sp,tolerance_m=.16,spill=sp)
# ---------------------------------------------------------------- overhead
def over(poly,step,z,tn_=None):
    v=[];x=[p[0]for p in poly];n=[p[1]for p in poly]
    for X in np.arange(min(x)+.12,max(x)-.1,step):
        for Y in np.arange(min(n)+.12,max(n)-.1,step):
            q=st.turn(tn_,X,Y)if tn_ else(X,Y);h=AL.cast((*q,z+1.7),(0,0,1),6,lambda w:w in props)
            if h:v.append((round(h[3]+1.7,3),h[2].name,round(float(X),2),round(float(Y),2)))
    return min(v)if v else None
ov={k:over([(e['x0'],e['n0']),(e['x1'],e['n1'])],.2,st.B[k[:2]]['ffl'],k[:2])for k,e in st.EX.items()};ov['linen shade']=over([(-57.7,13.),(-52.1,17.)],.15,1.84)
rec('overhead_2.34',all(v is None or v[0]>=2.34 for v in ov.values()),lowest=ov)
# the two street stations project exactly like the sheet 10 constructions
from bpy_extras.object_utils import world_to_camera_view as wcv
wst={}
for nm,(X0,Y0,Z0),foc,hor in(('CAM_06_Sheet10_Quay_165',(-61.5,.8,3.49),748,.651),('CAM_07_Sheet10_Landing_165',(-61.5,-21.4,4.33),520,.637)):
    o=bpy.data.objects[nm];sc.render.resolution_x,sc.render.resolution_y=int(o['res_x']),int(o['res_y']);sc.render.resolution_percentage=100;e=[]
    for k,b in PL.items():
        for x,y in b['wall_xy'][:4]:
            for z in(b['ffl'],b['ffl']+b['eaves']):
                if Y0-y<1.5:continue
                s=foc/(Y0-y);u,w_=.5+(x-X0)*s/1110,hor-(z-Z0)*s/554;p=wcv(sc,o,Vector((x,-y,z)))
                if -.2<u<1.2 and -.2<w_<1.2:e.append(max(abs(p.x-u)*1110,abs(1-p.y-w_)*554))
    wst[nm]=dict(points=len(e),worst_error_page_units=round(max(e),3))
rec('sheet10_projection',all(v['worst_error_page_units']<.6 for v in wst.values()),view='1110 x 554 page units',stations=wst)
# ---------------------------------------------------------------- props
boats=[];fl=[];AP=Tree(fixed+[o for o in props if o.type=='MESH']);n=0;ex=[]
for o in props:
    if o.type!='MESH' or not o.data.name.startswith('HB_Prop_'):continue
    n+=1;P=np.array([o.matrix_world@v.co for v in o.data.vertices]);lo=P[P[:,2]<P[:,2].min()+.03];g=[]
    for p in lo[::max(1,len(lo)//12)]:
        h=AP.cast((p[0],p[1],p[2]+.12),(0,0,-1),3,lambda w:w is o)
        g.append(P[:,2].min()-h[0].z if h else 9)
    q=min(g,key=abs)
    if 'Boat_Coaster'in o.name or 'Boat_Skiff_'in o.name: # afloat: keel under the water plane, gunwale over it, clear of the bed
        z0,z1=float(P[:,2].min()),float(P[:,2].max());bd=float(np.max(st.ground(P[:,0],P[:,1])));boats.append((o.name,round(z0,2),round(z1,2)));
        if z0<-.02<.2<z1 and z0>-1.2:continue
        fl.append((o.name,'waterline',z0,z1));continue
    if 'Boat_SkiffRepair'in o.name: # carried by the two trestles, measured hull to trestle
        gp=[]
        for h_ in props:
            if h_.name.startswith('HB_SawHorse')and(h_.location-o.location).length<2.6:
                hv=verts(h_);top=hv[:,2].max();Bt=Tree([o]);w=h_.matrix_world;c=[Bt.cast(tuple(w@Vector((t_,0,0))),(0,0,1),2)for t_ in np.linspace(-.6,.6,41)];c=[k_[0].z for k_ in c if k_];gp.append(round(min(c)-top,3)if c else 9)
        boats.append((o.name,'gap to trestles',gp))
        if len(gp)==2 and all(-.03<v<.02 for v in gp):continue
        fl.append((o.name,'trestle gaps',gp));continue
    if abs(q)>.05:(ex if any(s in o.name for s in('MooringPost','Bollard','ToolRack','PackSaddle','WeedTuft','MooringRing','ClayLamp','RopeHank','PulleyBlock'))else fl).append((o.name,[round(float(v),2)for v in o.location],round(float(q),3)))
# driven, hung and leaning things have no floor under them. They must touch a neighbour instead
loose_=[]
for nm,_,_g in ex:
    o=bpy.data.objects[nm];P=verts(o);P=P[::max(1,len(P)//400)]
    if 'MooringPost'in nm or 'Bollard'in nm: # driven through the paving
        if P[:,2].min()<1.84-.2 and P[:,2].max()>1.84+.3 and inside(st.QUAY,*o.location[:2]):continue
    if not any(AP.owner(i)is not o for p in P for _c,_n,i,_d in AP.t.find_nearest_range(Vector(p),.07)):loose_.append((nm,[round(float(q),2)for q in o.location]))
rec('prop_contact',not fl and not loose_,boats=boats,touching_a_neighbour_not_the_floor=len(ex),loose=loose_,props=n,floating_or_sunk=fl[:40],count=len(fl))
# ---------------------------------------------------------------- collision meshes
bad=[];uc=[o for o in col if o.type=='MESH'];own=collections.Counter()
for o in uc:
    me=o.data;V=np.array([v.co for v in me.vertices]);own[o.name[4:].rsplit('_',1)[0]]+=1
    if not o.name.startswith('UCX_') or len(V)<4:bad.append(o.name);continue
    for p in me.polygons:
        if ((V-np.array(p.center))@np.array(p.normal)).max()>.004:bad.append(o.name);break
op_=[]
for o in uc:
    e_=collections.Counter(k for p in o.data.polygons for k in p.edge_keys)
    if any(n!=2 for n in e_.values()):op_.append(o.name)
vis=[o.name for o in uc if not o.hide_render];names={o.name for o in mst}|{m.name for m in bpy.data.meshes};orphan=[k for k in own if k not in names]
rec('collision_convex_named_hidden',not op_ and not bad and not vis and not orphan,proxies=len(uc),open_shells=op_[:10],bad=bad[:10],visible=vis[:5],owner_missing=orphan)
# ---------------------------------------------------------------- leaves
g={o.name for o in deep('HB_Guides')};ms=[o.name for o in leaves if 'GUIDE_'+o.name[3:]+'_Hinge'not in g or 'limit_open_deg'not in o];of=[o.name for o in leaves if not ms and (bpy.data.objects['GUIDE_'+o.name[3:]+'_Hinge'].location-o.location).length>1e-4]
rec('moving_leaves_and_guides',not ms and not of,leaves=len(leaves),missing_guide=ms,offset_guide=of)
# ---------------------------------------------------------------- manifest
def tri(me):
    a=np.empty(len(me.polygons),int);me.polygons.foreach_get('loop_total',a);return int((a-2).sum())
T={me.name:tri(me)for me in bpy.data.meshes};man=[]
def walk(c,p):
    q=p+'/'+c.name
    for o in c.objects:
        if o.type not in('MESH','EMPTY'):continue
        cl='collision'if o in col else 'moving leaf'if o in leaves else 'guide'if o.type=='EMPTY'else 'stand-in, not for export'if 'NotForExport'in q else 'master and export'
        man.append(dict(object=o.name,type=o.type,cls=cl,hierarchy=q,mesh=o.data.name if o.data else '',instances=o.data.users if o.data else 0,triangles=T.get(o.data.name,0)if o.data else 0,materials=';'.join(m.name for m in o.data.materials if m)if o.type=='MESH'else '',parent=o.parent.name if o.parent else '',world_x=round(o.matrix_world.translation.x,3),world_y=round(o.matrix_world.translation.y,3),world_z=round(o.matrix_world.translation.z,3)))
    for k in c.children:walk(k,q)
for c in sc.collection.children:walk(c,'')
with open(os.path.join(OUT,'Manifest.csv'),'w',newline='',encoding='utf8')as f:w=csv.DictWriter(f,man[0].keys());w.writeheader();w.writerows(man)
B=collections.OrderedDict()
def bud(name,obs):
    obs=[o for o in obs if o.type=='MESH' and o not in col];B[name]=dict(objects=len(obs),placed_triangles=sum(T[o.data.name]for o in obs),unique_triangles=sum(T[m]for m in{o.data.name for o in obs}),material_sections=sum(len(o.data.materials)for o in obs))
bud('export_total',mst)
for c in C['HB_MASTER'].children:
    if c.name!='HB_COLLISION':bud(c.name,c.all_objects)
for c in C['HB_Buildings'].children:bud(c.name,c.all_objects)
bud('backdrop_stand_in',deep('BACKDROP_NotForExport'))
import hashlib
dg=hashlib.sha256()
for o in sorted(mst,key=lambda o:o.name):
    v=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',v);dg.update(o.name.encode());dg.update(np.round(v,3).astype(np.float32).tobytes());dg.update(np.round(np.array(o.matrix_world),3).astype(np.float32).tobytes())
print('GEOMETRY',dg.hexdigest())
json.dump(dict(geometry_sha256=dg.hexdigest(),blender=bpy.app.version_string,classes=dict(collections.Counter(m['cls']for m in man)),budgets=B,top_meshes=sorted(((T[m],m,bpy.data.meshes[m].users)for m in T if not m.startswith('UCX')),reverse=True)[:25]),open(os.path.join(OUT,'Manifest.json'),'w'),indent=1)
print('BUDGET',json.dumps(B['export_total']),json.dumps({k:B[k]['placed_triangles']for k in B}))
json.dump(dict(file='Galata_Harbour_v1.blend',summary=dict(checks=len(R),failed=FAIL),checks=R),open(os.path.join(OUT,'Validation.json'),'w'),indent=1,default=str)
print('VALIDATION',len(R)-len(FAIL),'of',len(R),'passed',FAIL)

"""Reopens GoldenHorn_v2.blend and measures the ties against drawings/v2, the unchanged study and the real baked fort. Writes Checks.json.
blender -b GoldenHorn_v2.blend -t 2 --python-exit-code 1 --python Source/check.py -- SCENE_FOLDER"""
import bpy, bmesh, sys, os, hashlib
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
import context
from mathutils import Vector
from mathutils.bvhtree import BVHTree
SC=sys.argv[sys.argv.index('--')+1]; D=bpy.data; R={}; bad=[]
def test(k,ok,v): R[k]={'pass':bool(ok),'value':v}; bad.append(k) if not ok else None; print('PASS' if ok else 'FAIL',k,v,flush=True)
def digest(o):
    m=o.data; h=hashlib.sha256(); v=np.empty(3*len(m.vertices),'f'); m.vertices.foreach_get('co',v); h.update(v.tobytes()); v=np.empty(len(m.loops),'i'); m.loops.foreach_get('vertex_index',v); h.update(v.tobytes()); c=m.color_attributes['Tint'].data; v=np.empty(4*len(c),'f'); c.foreach_get('color',v); h.update(v.tobytes()); return h.hexdigest()
A=D.collections[ASSET]; T=D.collections[TIES]; mine={o.name:digest(o) for o in A.objects}; cnt=lambda o:sum(len(p.vertices)-2 for p in o.data.polygons)
R['triangles']={'ties':{o.name:cnt(o) for o in T.objects},'unchanged study':sum(cnt(o) for o in A.objects)}; R['materials']=sorted({m.name for c in (A,T) for o in c.objects for m in o.data.materials}); print(R['triangles'],R['materials'])
with D.libraries.load(BASE) as (src,dst): dst.objects=[n for n in src.objects if n in mine]
old={o.name.rsplit('.',1)[0] if o.name[-4:-3]=='.' else o.name:digest(o) for o in dst.objects}; test('every issue 1 mesh is identical to GoldenHorn_v1_wider.blend',old==mine,len(old)); [D.objects.remove(o) for o in dst.objects]
test('ties are separate, with identity transforms and shared surface',{o.name for o in T.objects}=={'GH_TieWest','GH_TieEast'} and all(o.matrix_world.is_identity and [m.name for m in o.data.materials]==['GH_Surface'] for o in T.objects),T.name); test('no linked library, atlas packed',not [l for l in D.libraries if any(o.library==l for o in D.objects)] and all(i.packed_file for i in D.images if i.source=='FILE'),[i.name for i in D.images if i.source=='FILE'])
doc=json.load(open(os.path.join(SC,'world.json'))); act=next(a for a in doc['actors'] if a[0]=='Kentenarion'); v,f=context.raw(SC,doc,'Kentenarion'); KV=context.place(act,v['pos'].astype(float)); KF=f[:,:3]; KB=BVHTree.FromPolygons(KV.tolist(),KF.tolist()); test('real Kentenarion mesh and pose',len(KF)==19054 and np.allclose(act[1:5],[-463.00614,-813.86064,-34.2,27.40025]),{'triangles':len(KF),'pose':act[1:5]})
tree=lambda o:BVHTree.FromPolygons([p.co[:] for p in o.data.vertices],[p.vertices[:] for p in o.data.polygons]); CB=tree(D.objects['GH_Curtain']); LB=tree(D.objects['GH_Land']); rec=load(DRAW2,'Overlay.json'); E=ends(); TB={}
for run,S in E.items():
    o=D.objects['GH_Tie'+run]; TB[run]=tree(o); bm=bmesh.new(); bm.from_mesh(o.data); vol=bm.calc_volume(signed=True); V=np.array([p.co[:] for p in o.data.vertices]); area=lambda p:abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(p,p[1:]+p[:1])))/2
    want=sum(area([(a[s+'X'],a[s+'Y']) for a,s in ((p,'plus'),(q,'plus'),(q,'minus'),(p,'minus'))])*(p['forward_H']-p['forward_toe']) for p,q in zip(S,S[1:])); test(run+' closed manifold, outward, volume of the schedule',all(e.is_manifold for e in bm.edges) and abs(vol-want)<.02,[round(vol,3),round(want,3)]); bm.free()
    cuts=np.array([(r[s+'X'],-r[s+'Y']) for r in S for s in('plus','minus')]); d=np.array([np.min(np.hypot(*(V[:,:2]-c).T)) for c in cuts]); off=np.array([np.min(np.hypot(*(cuts-c).T)) for c in V[:,:2]]); test(run+' vertices lie on the Ends.csv cuts',off.max()<.0002 and max(d[[0,1,2,3,-1,-2,-3,-4]])<.0002,round(float(off.max()),6))
    # laps: the buried prism must sit inside both hosts
    ret=next(q for q in rec['retained']['old_returns'] if q['id']==('RW3' if run=='West' else 'RE3')); host=[[(x,-y) for x,y in ret['rubble']],None]; cu=[r for r in rows('Curtain') if r['run']==run]; cu=cu[-1] if run=='West' else cu[0]; n2=[r for r in rows('Curtain') if r['run']==run][-2 if run=='West' else 1]; h=np.array([cu['x'],-cu['y']]); q=np.array([n2['x'],-n2['y']]); u=(q-h)/np.linalg.norm(q-h); w=np.array([-u[1],u[0]])*cu['width']/2; host[1]=[tuple(h+w),tuple(h-w),tuple(h+u*3-w),tuple(h+u*3+w)]
    def inside(p,poly):
        s=1 if sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(poly,poly[1:]+poly[:1]))>0 else -1; return min(s*((b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0]))/math.hypot(b[0]-a[0],b[1]-a[1]) for a,b in zip(poly,poly[1:]+poly[:1]))
    m0=[inside((S[0][s+'X'],-S[0][s+'Y']),host[0]) for s in('plus','minus')]; m1=[inside((S[-1][s+'X'],-S[-1][s+'Y']),host[1]) for s in('plus','minus')]; lap=[math.hypot(S[a]['x']-S[b]['x'],S[a]['y']-S[b]['y']) for a,b in((0,1),(-2,-1))]
    test(run+' laps of 0.24 m buried in the return and the curtain',all(abs(l-.24)<.001 for l in lap) and min(m0)>.10 and min(m1)>.07,{'laps':[round(l,4) for l in lap],'side cover in return':[round(x,4) for x in m0],'side cover in curtain':[round(x,4) for x in m1],'cap below rubble':round(ret['h_body']-S[0]['forward_H'],3),'cap below curtain':round(cu['crown']-S[-2]['forward_H'],3)})
    # coplanar neighbours, sampled over every tie triangle
    clash=0; near=9.
    for p in o.data.polygons:
        a,b,c=[Vector(V[i]) for i in p.vertices]; k=max(2,int(max((b-a).length,(c-a).length)/.25)); k=min(k,40)
        for i in range(k):
            for j in range(k-i):
                s,t=(i+.33)/k,(j+.33)/k
                if s+t>=1: continue
                x=a+(b-a)*s+(c-a)*t
                for B_ in (KB,CB):
                    g=B_.find_nearest(x,.6)
                    if g[0] is not None and abs(g[1].dot(p.normal))>.999: near=min(near,g[3]); clash+=g[3]<.008
    test(run+' no coincident parallel faces with either host',clash==0,{'nearest parallel surface m':round(near,4)})
    em=[]
    for a in S:
        for s in('plus','minus'): x,y=a[s+'X'],-a[s+'Y']; g=min(float(ground(x,y)),(LB.ray_cast(Vector((x,y,500)),Vector((0,0,-1)))[0] or Vector((0,0,0))).z); i=min(S.index(a),len(S)-2); toe=max(S[i]['forward_toe'],S[max(0,i-1)]['forward_toe']); em.append(g-toe)
    test(run+' footing below the measured bank',min(em)>0,{'least cover m':round(min(em),3)})
env=[[(x,-y) for x,y in a['envelope']] for a in load(SITE,'Barrier.json')['Actors'] if a['model']!='Kentenarion']; best=9e9
def seg(p,a,b): a,b,p=map(np.array,(a,b,p)); t=np.clip((p-a)@(b-a)/max(1e-9,(b-a)@(b-a)),0,1); return np.linalg.norm(p-a-t*(b-a))
for S in E.values():
    for r in S:
        p=(r['x'],-r['y'])
        for q in env:
            d=min(seg(p,a,b) for a,b in zip(q,q[1:]+q[:1])); best=min(best,d)
test('chain works stay clear',best>50 and len(env)==233,{'other envelopes':len(env),'nearest centreline distance m':round(best,3)})
# closure: at mid height of the wall, sweep each eye across the complete anchorage
allp=[(r['x'],-r['y']) for S in E.values() for r in S]; res={}
for n in ('SurveyReveal','Jetty','Ridge389','Saddle','SurveyGlimpse'):
    e=Vector(EYES[n]); ya=[yaw(e,p) for p in allp]; miss={}
    for tie in (0,1):
        m=0; tot=0
        for y in np.arange(min(ya)-.3,max(ya)+.3,.004):
            for zz in (6.2,7.4):
                a=math.radians(y); d2=Vector((math.cos(a),-math.sin(a),0)); r=math.hypot(-445-e.x,810-e.y); d=(d2*r+Vector((0,0,zz-e.z))).normalized(); tot+=1; hit=[B_.ray_cast(e,d,r+170) for B_ in [KB,CB]+(list(TB.values()) if tie else [])]; m+=not any(h[0] is not None and h[0].z>2.2 for h in hit)
        miss['with ties' if tie else 'before']=m
    res[n]={**miss,'rays':tot}
test('wall line closed from five eyes',all(v['with ties']==0 and v['before']>0 for v in res.values()),res)
g=[load(DRAW,'schedules','Landings.json')]; R['placement']={'Unreal actor origin cm':[0,0,0],'rotation':[0,0,0],'scale':1,'vertex map':'Unreal cm = (100x, -100y, 100z - 3420) from Blender metres','bounds game m':{o.name:[[round(float(q),4) for q in (min(p.co.x for p in o.data.vertices),-max(p.co.y for p in o.data.vertices),min(p.co.z for p in o.data.vertices)-34.2)],[round(float(q),4) for q in (max(p.co.x for p in o.data.vertices),-min(p.co.y for p in o.data.vertices),max(p.co.z for p in o.data.vertices)-34.2)]] for o in T.objects}}
R['sha256']={os.path.basename(p):hashlib.sha256(open(p,'rb').read()).hexdigest() for p in (MASTER,BASE)}; R['failed']=bad; json.dump(R,open(os.path.join(ROOT,'Checks.json'),'w'),indent=1,default=float); print('FAILED',bad)

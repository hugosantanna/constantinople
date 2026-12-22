"""Reloads runtime/ from disk and compares it with the frozen master, the drawings and the real world. Reads only, writes runtime/Checks.json and runtime/Overlaps.json.
blender -b GoldenHorn_v2.blend -t 2 --python-exit-code 1 --python Source/runtime_check.py -- SCENE_FOLDER"""
import bpy, sys, os, re, collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
import context, atlas, runtime
from runtime import SCENE, TEX, OUT, SEA, FROZEN, sha, read, take
from mathutils.bvhtree import BVHTree
SC=sys.argv[sys.argv.index('--')+1]; R={}; bad=[]
def test(k,ok,v): R[k]={'pass':bool(ok),'value':v}; bad.append(k) if not ok else None; print('PASS' if ok else 'FAIL',k,v,flush=True)
W=json.load(open(os.path.join(SCENE,'world.json'))); M={k:context.raw(SCENE,W,k) for k in W['meshes']}; D=bpy.data.objects; game=json.load(open(os.path.join(SC,'world.json')))
test('master hash unchanged',sha(MASTER)==FROZEN==W['master'],FROZEN)
test('names',all(re.fullmatch(r'GT_S_[A-Za-z0-9_]{1,49}',k) for k in [*M,*W['materials'],'GT_S_Atlas']) and not (set(M)&set(game['meshes']) or set(W['materials'])&set(game['materials'])),len(M))
test('files match the listing, no strays',{f[:-6] for f in os.listdir(SCENE) if f!='world.json'}==set(M) and os.listdir(TEX)==['GT_S_Atlas.png'],len(M))
test('materials resolve',all(set(m['materials'])<=set(W['materials']) for m in W['meshes'].values()) and {q for m in W['meshes'].values() for q in m['materials']}==set(W['materials']),list(W['materials']))
test('one actor per mesh at 0,0,0, yaw 0, scale 1, no cull',[a[:10] for a in W['actors']]==[[k,0.,0.,0.,0.,1.,1.,1.,0.,True] for k in W['meshes']] and {a[0] for a in W['actors'] if a[10]}=={f'GT_S_Lamp{i:02d}' for i in range(1,14)},len(W['actors']))
f=collections.defaultdict(list)
for k,(v,t) in M.items():
    m=W['meshes'][k]; P=v['pos'].astype(float); a,b,c=P[t[:,0]],P[t[:,1]],P[t[:,2]]; x=np.cross(b-a,c-a); l=np.linalg.norm(x,axis=1); n=v['normal'].astype(float)[t[:,:3]]
    d=np.einsum('ij,ij->i',x,n.sum(1)); d=np.maximum(d,np.einsum('ij,ikj->ik',x,n).max(1)); f['size'].append(os.path.getsize(os.path.join(SCENE,k+'.regia'))==16+44*len(v)+16*len(t)); f['tri'].append(len(t)==m['triangles'] and m['nanite']==(len(t)>=64)); f['box'].append(np.allclose([P.min(0),P.max(0)],m['bbox'],atol=6e-5)); f['idx'].append(t[:,:3].min()==0 and t[:,:3].max()==len(v)-1 and len(np.unique(t[:,:3]))==len(v) and set(t[:,3])==set(range(len(m['materials']))))
    f['fin'].append(all(np.isfinite(v[q]).all() for q in('pos','normal','uv','detail'))); f['unit'].append(float(np.abs(np.linalg.norm(v['normal'],axis=1)-1).max())); f['wind'].append((int((d>=0).sum()),len(d),k)); f['deg'].append(int((l**2<=1e-16).sum())); f['uv'].append((float(v['uv'].min()),float(v['uv'].max())))
test('byte counts',all(f['size']),sum(os.path.getsize(os.path.join(SCENE,k+'.regia')) for k in M)); test('triangle counts and nanite flags',all(f['tri']),sum(m['triangles'] for m in W['meshes'].values())); test('bounds',all(f['box']),'rounded to 4 places'); test('indices and sections all used',all(f['idx']),''); test('finite',all(f['fin']),''); test('unit normals',max(f['unit'])<1e-5,max(f['unit'])); test('no degenerate faces',sum(f['deg'])==0,0); test('uv in 0 to 1',min(u[0] for u in f['uv'])>=0 and max(u[1] for u in f['uv'])<=1,[min(u[0] for u in f['uv']),max(u[1] for u in f['uv'])])
w=[q for q in f['wind'] if q[0]]; test('winding, face cross . normal negative',not w,w)
# Atlas: every cell holds the master's texels, and every triangle samples what it sampled before.
im=bpy.data.images['GH_Atlas']; a=np.empty(1024*1024*4,'f'); im.pixels.foreach_get(a); a=a.reshape(1024,1024,4)[:,:,:3]; i2=bpy.data.images.load(os.path.join(TEX,'GT_S_Atlas.png')); b=np.empty(2048*2048*4,'f'); i2.pixels.foreach_get(b); b=b.reshape(2048,2048,4)[:,:,:3]
test('atlas is 2048 x 2048 sRGB, cells equal the packed master',tuple(i2.size)==(2048,2048) and i2.colorspace_settings.name=='sRGB' and all(np.abs(a[y0:y1,x0:x1]-b[runtime.SPOT[c][1]:runtime.SPOT[c][1]+y1-y0,runtime.SPOT[c][0]:runtime.SPOT[c][0]+x1-x0]).max()<1e-6 for c,(x0,y0,x1,y1) in atlas.CELL.items()),len(atlas.CELL))
def look(img,uv): n=len(img); return img[np.clip((uv[...,1]*n).astype(int),0,n-1),np.clip((uv[...,0]*n).astype(int),0,n-1)]
tot=0; worst=dict(position_m=0.,normal=0.,tint=0.,texel=0.); used=collections.Counter(); lost={}
GROUP={'GH_Roofs':'GT_S_Roofs','GH_Groves':'GT_S_Groves_','GH_Gardens':'GT_S_Gardens_','GH_Lamps':'GT_S_Lamp'}
for o in sorted(x.name for x in D if x.name.startswith('GH_') and x.type=='MESH' and x.name!='GH_LampsReserve'):
    t=read(D[o]); names=[k for k in M if (k.startswith(GROUP[o]) if o in GROUP else k=='GT_S_'+o[3:])]; assert names,o; [used.update([k]) for k in names]
    p=t['p'].astype('f'); ar=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]); t=take(t,(ar*ar).sum(1)>1e-16); lost[o]=len(p)-len(t['p'])
    A=np.concatenate([M[k][0]['pos'][M[k][1][:,:3]] for k in names]); Nn=np.concatenate([M[k][0]['normal'][M[k][1][:,:3]] for k in names]); U=np.concatenate([M[k][0]['uv'][M[k][1][:,:3]] for k in names]).astype(float); C=np.concatenate([M[k][0]['rgba'][M[k][1][:,:3]][...,:3]/255.*np.array([W['materials'][q]['color'][0] if 'Flame' not in q else 1 for q in W['meshes'][k]['materials']])[M[k][1][:,3]][:,None,None] for k in names]); assert len(A)==len(t['p']),o
    key=lambda q:np.lexsort(np.round(q.reshape(len(q),-1),3).T[::-1]);
    if len(names)>1:                                  # same split as the exporter, matched by corner bytes
        idx=collections.defaultdict(list); [idx[r.tobytes()].append(i) for i,r in enumerate(t['p'].astype('<f4'))]; order=[idx[r.tobytes()].pop(0) for r in A.astype('<f4')]; t=take(t,np.array(order))
    worst['position_m']=max(worst['position_m'],float(np.abs(A-t['p']).max())); worst['normal']=max(worst['normal'],float(np.abs(Nn-t['n']).max())); tot+=len(A)
    if o!='GH_Lamps': worst['tint']=max(worst['tint'],float(np.abs(C-t['c']).max())); U[...,1]=1-U[...,1]; c=lambda u:u*.98+.02*u.mean(1,keepdims=True); worst['texel']=max(worst['texel'],float(np.quantile(np.abs(look(a,c(t['uv']))-look(b,c(U))),.999)))
test('every master triangle is present once, in place',tot==sum(m['triangles'] for m in W['meshes'].values()) and set(used)==set(M) and max(used.values())==1 and worst['position_m']<3e-4,{'triangles':tot,'dropped as degenerate':sum(lost.values()),**worst}); test('tint within 8 bit rounding, texels as before',worst['tint']<=.5/255+1e-6 and worst['texel']<.02 and worst['normal']<1e-5,worst)
cor=lambda k:(M[k][0]['pos'].astype(float))
c=cor('GT_S_Mark03_HagiaSophia'); top=c[c[:,2].argmax()]; test('Hagia Sophia cross at game z 62.16015',abs(top[2]-62.16015)<2e-3,top.round(4).tolist())
q=[]
for r in rows('Lamps')[:13]: p=cor('GT_S_Lamp'+r['id'][1:]); q.append(float(np.linalg.norm((p.min(0)+p.max(0))/2-[r['x'],r['y'],r['h']+SEA])))
test('lamps on Lamps.csv',max(q)<.6,{'largest centre offset m':max(q)})
q=[]
for n,e in ends().items():
    p=cor('GT_S_Tie'+n)
    for r in (e[0],e[-1]): q+=[float(np.linalg.norm(p[:,:2]-[r[s+'X'],r[s+'Y']],axis=1).min()) for s in('plus','minus')]
test('tie ends on Ends.csv',max(q)<.002,max(q))
own={r['key']:r for r in load(DRAW,'schedules','Roofs.json')}; o=read(D['GH_Roofs']); L=np.concatenate([cor(k) for k in M if k.startswith('GT_S_Roofs_')]); xy=np.array([r['xy'] for r in own.values()],float); from mathutils.kdtree import KDTree; kd=KDTree(len(L)); [kd.insert((*p[:2],0),i) for i,p in enumerate(L)]; kd.balance(); far=max(kd.find((*p,0))[2] for p in xy); test('2,038 approved houses stand at their Roofs.json positions',len(own)==2038==len(np.unique(o['src'][o['src']<2038])) and far<15,{'houses':len(own),'study houses':len(np.unique(o['src'][o['src']>=2038])),'farthest wall corner from its plot centre m':far})
text=open(os.path.join(SCENE,'world.json')).read()+open(os.path.join(ROOT,'Source','runtime.py'),encoding='utf8').read(); m=re.findall(r'[A-Za-z]:[\\/]\w{2,}|/Users/|/home/',text); test('no absolute paths in world.json or the exporter',not m,m)
# Real terrain and existing actors on the ground this asset covers.
lv,lt=M['GT_S_Land']; LP=lv['pos'].astype(float); BV=BVHTree.FromPolygons(LP.tolist(),lt[:,:3].tolist())
def drop(x,y,z=500.):
    h=BV.ray_cast((x,y,z),(0,0,-1)); return None if h[0] is None else h[0][2]
q=[(x,y) for x in np.arange(-4900,560,20.) for y in np.arange(-1500,-300,20.) if y<context.near(x) and (z:=drop(x,y)) is not None and z>SEA]; test('no dry land on the Galata side',not q,len(q))
for k in('Sykai','Peninsula','Slopes'):
    v,t=context.raw(SC,game,k); p=v['pos'].astype(float); keep=(p[:,1]>context.near(p[:,0]))&(p[:,2]>SEA+.5); p=p[keep]; p=p[np.random.default_rng(1).permutation(len(p))[:20000]]; h=[(z,drop(x,y)) for x,y,z in p]; d=np.array([b-a for a,b in h if b is not None]);
    R['terrain '+k]={'sampled dry vertices past the water':len(h),'under GT_S_Land':len(d),**({'new minus old m, 5/50/95 %':np.percentile(d,[5,50,95]).round(2).tolist()} if len(d) else {})}; print(k,R['terrain '+k])
box={k:np.array(m['bbox'],float) for k,m in game['meshes'].items()}; big={}; gal=collections.Counter(); fam=collections.defaultdict(lambda:[0,0,0]);
for a in game['actors']:
    k=a[0]; b=box[k]; t=math.radians(a[4]); s=b.mean(0)*a[5:8]; x=a[1]+s[0]*math.cos(t)-s[1]*math.sin(t); y=a[2]+s[0]*math.sin(t)+s[1]*math.cos(t); size=(b[1]-b[0])[:2].max()
    if size>250:
        if k not in big:
            v,_=context.raw(SC,game,k); p=v['pos'].astype(float)[::max(1,len(v)//4000)]; big[k]=[round(float(np.mean([drop(*(q[:2]+a[1:3])) is not None for q in p])),3),size]
        continue
    e=fam[k]; e[0]+=1; e[1]+=drop(x,y) is not None; e[2]+=game['meshes'][k]['proxy']; gal[k]+=bool(y<context.near(x))
inside={k:{'covered':e[1],'of':e[0]} for k,e in fam.items() if e[1]}; json.dump({'method':'An actor counts as covered when its bounds centre lies above or below GT_S_Land in plan. Meshes wider than 250 m are given as the share of their vertices.','wide meshes':{k:v for k,v in sorted(big.items()) if v[0]>0},'actors':{k:{**v,'y less than the Galata shore line':gal[k]} for k,v in sorted(inside.items())}},open(os.path.join(OUT,'Overlaps.json'),'w'),indent=1)
g=collections.Counter(); names=collections.defaultdict(set)
for k,e in inside.items(): r=re.sub(r'\d.*|(_Body|_Wall|Collision|_Join.*)$','',k); g[r]+=e['covered']; names[r].add(k)
print('WIDE',{k:v for k,v in big.items() if v[0]>0}); print('COVER',sum(e['covered'] for e in inside.values()),'of',len(game['actors'])); print(sorted(g.items(),key=lambda q:-q[1]))
print('LISTED',{k:(v['covered'],v['of'],gal[k]) for k,v in inside.items() if re.match('Kent|Kast|Chain|Lateen|Prospect|DistantTree|Sykai|Far|Land|Shore|East|Boat|Ship|Hull|Sea|Barrier|Harbour|Quay',k)}); print('GALATA SIDE BY NAME',[(k,n) for k,n in gal.most_common(60)]); print('LAND',LP.min(0),LP.max(0)); json.dump(R,open(os.path.join(OUT,'Checks.json'),'w'),indent=1); print('FAILED',bad); assert not bad

"""Editable two-dimensional woodland design. Metres in campaign bank coordinates."""
from pathlib import Path
import math, csv, json, random
import numpy as np
from scipy.interpolate import CubicSpline, LinearNDInterpolator
from scipy.spatial import cKDTree
BASE = Path(__file__).resolve().parent
def read_json(n): return json.loads((BASE / n).read_text(encoding='utf-8-sig'))
cfg = read_json('Spec.json')
crv = read_json('Coppice.json')
def table(n): return np.loadtxt(BASE / n,delimiter=',',skiprows=1)
track = table('Coppice.csv')
cross = table('CrossSlopes.csv')
with (BASE/'GroveTrees.csv').open(encoding='utf-8-sig') as f: existing = list(csv.reader(f))[1:]
s = track[:,0]
end = s[-1]
ds = np.unique(cross[:,1])
assert np.allclose(cross[:,0].reshape(len(ds),-1),s)
heights = cross[:,4].reshape(len(ds),-1)
# Use the actual sampled right-hand offsets, which also give the frame at each station.
frames = (cross[cross[:,1]==1,2:4]-cross[cross[:,1]==-1,2:4])/2
frames /= np.linalg.norm(frames,axis=1)[:,None]
uvs = CubicSpline(s,track[:,1:3],bc_type='natural')
rs = CubicSpline(s,frames,bc_type='natural')
def right(st):
    a=rs(st)
    return a / np.linalg.norm(a,axis=-1,keepdims=True)
def xy(st,d=0):return uvs(st)+right(st)*np.asarray(d)[...,None]
def z(st,d=0):return np.interp(d,ds,[np.interp(st,s,h) for h in heights])
def xyz(st,d=0): return np.r_[xy(st,d),z(st,d)]
def along(u,v=0):
    st=np.linspace(u[0],u[1],max(2,round((u[1]-u[0])*2)+1))
    return xy(st,v)
ridge_data=read_json('RidgeRoad.json')
ridge_ctrl=np.array(ridge_data['control'])
ridge_t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(ridge_ctrl,axis=0),axis=1))]
ridge=CubicSpline(ridge_t,ridge_ctrl,bc_type='natural')
def pack(t):
    return ridge(np.asarray(t)*ridge_t[5])
def packright(t):
    f=ridge(t*ridge_t[5],1);r=np.array([-f[1],f[0]]);return r/np.linalg.norm(r)
pax=pack(np.linspace(0,1,300))
axis = np.linspace(*np.array(cfg['straight']),501)
dense_s = np.linspace(0,end,6201)
axis_uv = xy(dense_s)
full_axis = np.vstack((axis_uv,axis,pax))
protected = cKDTree(full_axis)
route = cKDTree(axis_uv)
def dist(q):return float(protected.query(q)[0])
def sd(q):
    a,idx=route.query(q);st=dense_s[idx];return st,float(np.dot(q-xy(st),right(st)))
ground = LinearNDInterpolator(cross[:,2:4],cross[:,4])
roof=np.array(cfg['village']['ridge'])
cut = cfg['station_section']
seed=cfg['seed']
rng = random.Random(seed)
mature=[];bush=[]
for row in existing:
    k,u,v,scale,st,d,h=row; p=np.array([float(u),float(v)])
    group=bush if k.startswith('SykaiBush') else mature
    group.append(dict(id=('B' if group is bush else 'T')+str(len(group)+1).zfill(2),type=k,p=p,scale=float(scale),st=float(st),d=float(d),z=float(h),margin=dist(p)))
moves=[w for w in bush if w['margin']<cfg['existing_bush_hold_offset']]
trees=[]
def nearest(a):
    return min(math.hypot(a[0]-q['p'][0],a[1]-q['p'][1]) for q in (mature+trees))
def add(kind,p,h,r,db,under,co=None,station=None,off=None,exact=False):
    if station is None:station,off=sd(p)
    if co is None:co=p-right(station)*np.sign(off)*rng.uniform(.24,.72)
    g = z(station,off) if exact else float(ground(*p))
    if math.isnan(g):raise ValueError((kind,p,station,off))
    if abs(off)>11.8:g=float(ground(*p))
    idx={'oak':'O','hornbeam':'H','stool':'C'}[kind] + str(1+sum(w['kind']==kind for w in trees)).zfill(3)
    trees.append(dict(id=idx,kind=kind,p=p,co=co,z=g,r=r,h=h,db=db,under=under,st=station,d=off,margin=dist(p)))
def place(k,t,d,h,r,db,under,co=None):
    p=xy(t,d);add(k,p,h,r,db,under,co,t,d,True)
for k,t,d,h,r,db,under in cfg['armature']:
    place(k,t,d,h,r,db,under,xy(t,d))
# Two staggered groups over the lateral bridleway. The inner branches clear the junction.
for t,side in [(.34,-1),(.46,1),(.81,-1),(.88,1)]:
    p=pack(t)+side*4.2*packright(t)
    add('oak' if side==-1 else 'hornbeam',p,13.8,7.0,.69 if side==-1 else .43,5.15,p-side*.4*packright(t))
# Canopy groups are distributed with unequal station and cross-lane spacing.
for sign,st in [(-1,1.2),(1,3.85)]:
    while st<475.4:
        for attempt in range(10):
            t=st+rng.uniform(-1.15,1.15)
            d=sign*rng.uniform(4.1,5.75)
            p=xy(t,d)
            if dist(p)<3.85 or nearest(p)<4.05:continue
            kind='oak' if rng.random()<.58 else 'hornbeam'
            R=rng.uniform(6.3,7.65) if kind=='oak' else rng.uniform(5.55,6.55)
            H=rng.uniform(12.0,15.2) if kind=='oak' else rng.uniform(10.2,13.4)
            place(kind,t,d,H,R,rng.uniform(.56,.94) if kind=='oak' else rng.uniform(.29,.53),rng.uniform(4.95,5.9))
            break
        st+=rng.uniform(7.1,12.4)
def shade(a):
    c=[w for w in trees if w['kind']!='stool']
    gap=np.linalg.norm(a[:,None,:]-np.array([w['co'] for w in c])[None,:,:],axis=-1)-np.array([w['r'] for w in c])
    return gap.min(axis=1)
# Close isolated light wells using one new stem on the less occupied verge.
for it in range(60):
    g=shade(full_axis);idx=np.argmax(g)
    if g[idx]<-.07:break
    q=full_axis[idx];t,d=sd(q)
    candidates=[]
    for sign in [-1,1]:
        for dt in [0,-2,2,-4,4]:
            st=max(.05,min(t+dt,534.65));off=sign*4.3;p=xy(st,off)
            if dist(p)>3.8 and nearest(p)>3.3:
                candidates.append((np.linalg.norm(p-q)-.16*nearest(p),st,off))
    if not candidates:break
    _,st,off=min(candidates);place('oak',st,off,13.7,7.4,.76,5.1)
# Back layer with irregular pockets of open litter and clustered stools.
for sign in [-1,1]:
    t=6.4+rng.uniform(-2.6,2.6)
    while t<534:
        d=rng.uniform(11.0,15.7)*sign
        p=xy(t,d)
        if dist(p)>9 and nearest(p)>5.25 and (t<435 or p[1]>-688.5):
            k='hornbeam' if rng.random()<.62 else 'oak'
            place(k,t,d,rng.uniform(10.4,15.6),rng.uniform(4.6,6.7),rng.uniform(.3,.55) if k=='hornbeam' else rng.uniform(.55,.94),rng.uniform(3.25,4.75))
        t+=rng.uniform(9.4,19.5)
# A short screen on the inside of the turn, with staggered clumps behind.
screens=[(446,-6.7),(450,-7.25),(454.5,-8.55),(458.5,-9.2),(462.3,-8.3),(466.3,-9.1),(470.6,-8.55),(474.2,-7.75),(477,-9.2),(484.85,-8.8),(490.2,-10.65),(494.2,-8.3),(497.25,-6.3),(501.2,-6.35),(505.45,-6.3)]
for t,d in screens:
    p=xy(t,d)
    if nearest(p)>1.0 and dist(p)>4.75:place('stool',t,d,rng.uniform(4.8,5.75),2.65,.19,.6,p)
for sign in [-1,1]:
    t=rng.uniform(1,4.5)
    while t<535:
        t+=rng.uniform(2.7,7.7)
        if t>=535 or (sign==-1 and 444<t<507) or (sign==1 and 508<t<534):continue
        d=rng.uniform(5.0,11.5)*sign
        p=xy(t,d)
        if nearest(p)>1.7 and dist(p)>5.05 and (t<439 or p[1]>-688.5):
            place('stool',t,d,rng.uniform(2.9,5.2),rng.uniform(1.42,2.42),rng.uniform(.12,.22),.65,p)
# A staggered visual stop behind the curve of the pack road.
for p in ([225.6,-647.3],[229.3,-646.5],[231.9,-644.7],[233.4,-661.4],[235.5,-659.2]):
    p=np.array(p)
    if nearest(p)>1.65 and dist(p)>5.05:add('stool',p,4.6,2.5,.18,.65,p)
# Side views through the first wood. Fill only the sight holes with low coppice.
targets = np.array([roof,[220.5,-706.5,63.73],[227.9,-706.5,63.73],
                  [220.5,-715,63.73],[227.9,-715,63.73],[223.7,-712.2,65.83]])
def sight(st,target=roof,eye=2.30,pad=0):
    st=np.atleast_1d(st)
    p=xy(st); g=np.interp(st,s,track[:,3])+eye
    seg=target[:2]-p; length=np.linalg.norm(seg,axis=1); f=(seg/length[:,None])
    rise=(target[2]-g)/length
    co=np.array([t['co'] for t in trees]);stem=np.array([t['p'] for t in trees])
    bot=np.array([w['under']+w['z'] for w in trees]); top=np.array([w['h']+w['z'] for w in trees])
    r=np.maximum(0,np.array([w['r'] for w in trees])-pad)
    db=np.maximum(0,np.array([w['db']*.5 for w in trees])-pad)
    def hit(pt,rad,b):
        u=pt[:,0]-p[:,0,None];v=pt[:,1]-p[:,1,None]
        d=u*f[:,0,None]+v*f[:,1,None];perp=u*f[:,1,None]-v*f[:,0,None]
        w=rad*rad-perp*perp
        w0=np.sqrt(np.maximum(0,w))
        a=np.maximum(0,d-w0);z1=np.minimum(length[:,None],d+w0)
        return np.any((w>0)&(z1>a)&(g[:,None]+z1*rise[:,None]>b)&(g[:,None]+a*rise[:,None]<top),axis=1)
    return ~(hit(co,r,bot)|hit(stem,db,bot-20))
for _ in range(3):
    test=np.arange(0,465,.5)
    openings=np.any([sight(test,tgt,eye,.28) for tgt in targets for eye in [1.65,2.3]],axis=0)
    gaps=np.where(openings)[0]
    if not len(gaps):break
    for group in np.split(gaps,np.where(np.diff(gaps)>2)[0]+1):
        for step in np.array_split(group,max(1,math.ceil(len(group)/4.5))):
            st=np.mean(test[step]);p=xy(st);dir0=roof[:2]-p;dir0/=np.linalg.norm(dir0)
            options=[]
            for offset in np.arange(7.5,30,1.35):
                q=p+offset*dir0
                hold=dist(q)
                if hold>6.4 and hold<16.5:
                    gap=nearest(q)
                    if gap>1.25:options.append((min(4,gap)+rng.uniform(-.6,.6)-abs(hold-10)*.12,q))
            if options:
                _,pt=max(options,key=lambda x:x[0])
                add('stool',pt,rng.uniform(4.85,5.95),rng.uniform(2.15,2.85),.2,.55,pt)
# Sight rays intersect cylindrical crown envelopes, upright boles and coppice masses.
def trace(st,target=roof,eye=cfg['eye'],details=False):
    a=xyz(st)+[0,0,eye]; w=target-a; length=np.linalg.norm(w[:2]); f=w[:2]/length
    centres=np.array([k['co'] for k in trees]); radii=np.array([k['r'] for k in trees])
    pt=np.array([k['p'] for k in trees]); trunk=np.array([k['db']*.5 for k in trees])
    bot=np.array([k['z']+k['under'] for k in trees]); top=np.array([k['z']+k['h'] for k in trees])
    def crossing(c,r,lo,hi):
        rel=c-a[:2]; l=rel@f; normal=np.abs(rel@np.array([-f[1],f[0]]))
        reach=np.sqrt(np.maximum(0,r*r-normal*normal)); first=np.maximum(0,l-reach); last=np.minimum(length,l+reach)
        ht1=a[2]+w[2]*(first/length);ht2=a[2]+w[2]*(last/length)
        return (normal<r)&(last>first)&(ht2>lo)&(ht1<hi),first,last
    leaf,k0,k1=crossing(centres,radii,bot,top)
    stem,m0,m1=crossing(pt,trunk,bot-18,top)
    hits=np.where(leaf|stem)[0]
    if details:
        return [trees[j]['id'] for j in hits]
    return not len(hits)
def save_csv(name,header,rows):
    with (BASE / name).open('w',encoding='utf-8',newline='') as f:
        wr=csv.writer(f);wr.writerow(header)
        for row in rows:wr.writerow([f'{a:.4f}' if isinstance(a,(float,np.floating)) else a for a in row])
if __name__=='__main__':
    print('Trees',len(trees),'overhead gap',max(shade(full_axis)),full_axis[np.argmax(shade(full_axis))])
    print('Protected trunk nearest',min(t['margin'] for t in mature))
    print('Ground projections',len(moves),[(t['id'],round(t['st'],2),round(t['margin'],2)) for t in moves])
    print('Nearest new plant',min(t['margin'] for t in trees))
    print('Pairs',sorted((min(np.linalg.norm(w['p']-t['p']) for w in trees if w is not t),t['id']) for t in trees)[:16])
    print('First visible ranges')
    state=None
    for tgt in targets:
        st=np.arange(0,539.32,.25)
        y=sight(st,tgt)
        print(tgt,st[y][0],st[1:][np.diff(y)])
    print('walking',st[1:][np.diff(sight(st,roof,1.65))])
    print('clear low crowns',min((dist(t['co'])-t['r'],t['id']) for t in trees if t['kind']=='stool'))
    print('overstory spacing',min((np.linalg.norm(w['p']-t['p']),t['id'],w['id']) for t in trees if t['kind']!='stool' for w in trees if t is not w and w['kind']!='stool'))
    print('low crowns near downstream extension',[(w['id'],w['p']) for w in trees if np.linalg.norm(w['p']-[237,-651])<6])

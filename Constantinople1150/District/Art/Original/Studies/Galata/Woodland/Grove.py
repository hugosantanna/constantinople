"""Portable proposal for the woodland beyond the close roadside planting."""
from Layout import *
from scipy.interpolate import RegularGridInterpolator
grove=read_json('Grove.json')
wide=table('WoodsGround.csv');wr=table('RidgeRoad.csv')
uu,vv=np.unique(wide[:,0]),np.unique(wide[:,1])
grids=wide.reshape(len(vv),len(uu),4)
assert np.allclose(grids[:,:,0],uu[None,:]) and np.allclose(grids[:,:,1],vv[:,None])
interp=RegularGridInterpolator((uu,vv),np.transpose(grids[:,:,2:4],(1,0,2)))
def project(q):
    q=np.asarray(q)
    if q.ndim==1:return interp(q)[0,0]
    return interp(q)[:,0]
def curve(ctrl,step=.12):
    ctrl=np.asarray(ctrl)
    s0=np.r_[0,np.cumsum(np.linalg.norm(np.diff(ctrl,axis=0),axis=1))]
    return CubicSpline(s0,ctrl,bc_type='natural')(np.linspace(0,s0[-1],math.ceil(s0[-1]/step)+1))
trails={k:curve(v) for k,v in grove['paths'].items()}
pack_ext=ridge(np.linspace(0,155,1500))
horse_axis=cKDTree(np.vstack([full_axis,trails['Summit'],pack_ext]))
walk_axis=cKDTree(np.vstack([v for k,v in trails.items() if k!='Summit']))
with (BASE/'WoodsPreserve.csv').open(encoding='utf-8-sig') as f:pres=list(csv.reader(f))[1:]
older=[np.array([float(r[1]),float(r[2])]) for r in pres if r[0].startswith('DistantTree')]
shrubs=[np.array([float(r[1]),float(r[2])]) for r in pres if r[0].startswith('SykaiBush')]
def clear_box(q):
    x,y=q;return math.hypot(max(200-x,0,x-233.25),max(-717.5-y,0,y+688.5))
def bbox(q,p):
    a,b=p;x,y=q;return math.hypot(max(a[0]-x,0,x-b[0]),max(a[1]-y,0,y-b[1]))
boxes=[(np.min(poly,axis=0),np.max(poly,axis=0)) for poly in grove['plots']]
def plotd(q):return min(bbox(q,w) for w in boxes)
field_rng=random.Random(grove["seed"])
fr=field_rng
outer=[];fruits=[]
def plant(k,p,h,r,db,under,level):
    info=dict(id='G'+str(len(outer)+1).zfill(4),kind=k,p=p,co=p,z=float(level),r=r,h=h,db=db,under=under,
              st=None,d=None,margin=horse_axis.query(p)[0])
    if k=='fig':fruits.append(info)
    outer.append(info)
for q in grove['figs']:
    p=np.asarray(q)
    plant('fig',p,fr.uniform(3.5,4.8),min(fr.uniform(2.0,2.5),walk_axis.query(p)[0]-.97),fr.uniform(.19,.32),1.05,project(p))
parked=[w['p'] for w in trees]+older+[w['p'] for w in fruits]
spatial={}
def cell(q):return tuple(int(a//8) for a in q)
def note(q):spatial.setdefault(cell(q),[]).append(q)
def near(q):
    x,y=cell(q)
    return min([math.hypot(q[0]-v[0],q[1]-v[1]) for i in range(x-1,x+2) for j in range(y-1,y+2) for v in spatial.get((i,j),[])]+[99.])
for v in parked:note(v)
# Natural lobes, not offsets from an imaginary edge. The bounds are proposal limits.
samples=[]
for x,y,dx,dy in grove['groves']:
    for _ in range(round(dx*dy*.117)):
        a=fr.random()*math.tau;r=fr.random()**.53
        r*=.89+.12*math.sin(a*4+x*.56)+fr.uniform(-.07,.17)
        q=np.array([x+r*dx*math.cos(a),y+r*dy*math.sin(a)])
        if uu[0]<=q[0]<=uu[-1] and vv[0]<=q[1]<=vv[-1]:samples.append(q)
fr.shuffle(samples)
wt=np.array(samples);proj=interp(wt);on=horse_axis.query(wt)[0];foot=walk_axis.query(wt)[0];d0=protected.query(wt)[0]
for j,p in enumerate(samples):
    level,paint=proj[j];x,y=p;gap=near(p)
    if gap<4.7 or paint<3.8 or on[j]<4.5 or foot[j]<2.45 or d0[j]<13.4:continue
    r=fr.uniform(4.05,7.25)
    if clear_box(p)<r+.65 or plotd(p)<r*.9:continue
    local=.5+.24*math.sin(.092*x-.13*y)+.18*math.cos(.26*y+.045*x)
    if gap<4.7+3.0*local+fr.uniform(-.35,1.4):continue
    if fr.random()<.41*local:continue
    k='oak' if fr.random()<.51 else 'hornbeam'
    crown_base=fr.uniform(4.85,5.90) if on[j]<(r+2.4) else fr.uniform(3.3,5.7)
    h=fr.uniform(11.0,15.4) if k=='oak' else fr.uniform(9.7,13.3)
    plant(k,p,h,r,fr.uniform(.52,.94) if k=='oak' else fr.uniform(.29,.52),crown_base,level)
    note(p)
for j,p in enumerate(samples[::2]):
    j*=2
    if fr.random()>.32 or d0[j]<16 or on[j]<5.2 or foot[j]<3.6 or proj[j,1]<3.6 or near(p)<3.15:continue
    if clear_box(p)<4.5 or plotd(p)<2.7:continue
    plant('stool',p,fr.uniform(2.55,4.55),fr.uniform(1.45,2.38),fr.uniform(.11,.19),.6,proj[j,0])
    note(p)
# Extend a few stands into deep, lower-detail groups, with unsown rocky hollows.
far_start=len(outer)
fr.seed(grove['seed']+49)
gaps=[]
for x,y,rx,ry in grove['rocky_gaps']:
    poly=[]
    for phi in np.linspace(0,math.tau,18,endpoint=False):
        r=fr.uniform(.82,1.1)
        poly.append([round(x+rx*r*math.cos(phi),4),round(y+ry*r*math.sin(phi),4)])
    gaps.append(poly)
for x0,y0,dx,dy in grove['outer_lobes']:
    for _ in range(round(.087*dx*dy)):
        a=fr.random()*math.tau;r=fr.random()**.55*(.91+.18*math.cos(a*3-y0*.07)+.07*math.sin(a*5))
        q=np.array([x0+dx*r*math.cos(a),y0+dy*r*math.sin(a)])
        x,y=q
        if x<-60 or x>185 or y<-1041 or y>-752 or dist(q)<22 or near(q)<fr.uniform(6.35,10.1):continue
        if any(((x-u)/(rx+4.4))**2+((y-v)/(ry+4.4))**2<=1 for u,v,rx,ry in grove['rocky_gaps']):continue
        base,paint=interp(q)[0]
        if paint<3.8:continue
        k='oak' if fr.random()<.49 else 'hornbeam'
        plant(k,q,fr.uniform(10.3,15.2),fr.uniform(4.7,7.8),fr.uniform(.34,.55) if k=='hornbeam' else fr.uniform(.56,.87),fr.uniform(3.25,5.3),base)
        note(q)
far_ids={t['id'] for t in outer[far_start:]}
if __name__=='__main__':
    print('roadside and outer counts',len(trees),len(outer))
    print('old and rose',min(horse_axis.query(older)[0]),min(walk_axis.query(older)[0]))
    print('another shrub',[(p,x,y) for p,x,y in zip(shrubs,horse_axis.query(shrubs)[0],walk_axis.query(shrubs)[0]) if (y<3.1 or x<4.25) and dist(p)>4.25])
    print('tree and trail',min((horse_axis.query(t['p'])[0]-(t['r'] if t['kind'] in ['fig','stool'] else .5*t['db']),t['id']) for t in outer+trees))
    print('walk',min((walk_axis.query(t['p'])[0]-(t['r'] if t['kind'] in ['fig','stool'] else .5*t['db']),t['id']) for t in outer+trees))
    print('figs', [(f['id'],round(f['r'],2)) for f in fruits])
    print('local count',len([q for q in outer if 126<q['p'][0]<297 and -786<q['p'][1]<-626]))
    for k,v in trails.items():
        l=np.linalg.norm(np.diff(v,axis=0),axis=1)
        print(k,sum(l),max(np.abs(np.diff(project(v))/l))*100)

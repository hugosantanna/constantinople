"""Issue 2. Seeded, continuous two-dimensional planting plan and limits."""
from context import *
import shapely as sh
from scipy.spatial import cKDTree
from scipy.spatial.distance import cdist
from scipy.ndimage import gaussian_filter
import random
AUDIT=S/'FieldAudit02'
source=read(AUDIT/'Meadow.json')
newpath=LineString(EYE[155:562,:2])
def source_homes():
    group=[]
    for key,kit,t,pix,th in [('H1','C1',85,2072,171),('H2','C3',76,2390,152)]:
        c=np.round(T.o[:2]+T.ray(pix)*t,2)
        q=CT['features'][kit]
        width,depth=q['size']
        # Re-use only the approved type dimensions. Ground contact changes.
        wall=rect(c,width,depth,th)
        ze=H(wall)
        floor=round(max(ze)+.038,3)
        height=CT['cottages']['ridge_above_floor'][int(kit[-1])-1]
        u=vec(th);v=turn(u);roof=rect(c,width+.72,depth+.72,th)
        group.append(dict(id=key,kit=kit,x=c[0],y=c[1],yaw=th,ground_H=round(H(c),4),floor_H=floor,
            eave_H=floor+2.74,ridge_H=round(floor+height,3),wall=fmt(wall),roof=fmt(roof),width=width,depth=depth,
            ridge=fmt([c-u*(width*.5+.36),c+u*(width*.5+.36)]),door=fmt(c+u*width*.5),
            wall_grade=fmt(ze),foot_H=round(min(ze)-.22,3),road_edge_m=round(TRACK.distance(Polygon(roof))-2,3)))
    return group
cottages=source_homes()
def links():
    d1,d2=[np.array(a['door'])for a in cottages]
    # Keep an open turn between both frontages. Branch leaves the existing route.
    cross=np.array([-1290.72,-1355.66])
    a=[layout(455,-2),[-1317,-1362.3],[-1310,-1362.7],[-1303.2,-1360.6],[-1300.95,-1359.1],[-1299.05,-1357.33],d2]
    b=[a[-2],[-1297,-1354.85],[-1295.21,-1353.88],cross,d1]
    paths=[]
    for i,q in enumerate([a,b]):
        line=LineString(q);t=np.linspace(0,line.length,int(line.length*4)+1)
        p=np.asarray([line.interpolate(s).coords[0]for s in t]);z=H(p)
        paths.append(dict(name=['orchard track','upper door'][i],walk_m=1.2,
              length_m=round(line.length,3),max_grade=round(float(max(abs(np.diff(z)/np.diff(t)))),4),xyz=fmt(np.c_[p,z],4)))
    return paths
paths=links()
def orchard():
    # Isolated orchard companions kept below the protected skyline.
    candidates=[(-1302.78,-1366.6,3.28,1.63),(-1292.35,-1367.25,3.27,1.84),
        (-1288.71,-1348.36,4.10,2.35),(-1280.13,-1348.8,3.72,1.84),(-1277.84,-1353.7,4.0,2.15)]
    return [dict(id=f'O{i+4}',x=x,y=y,ground_H=round(H([x,y]),4),height=h,radius=w,top_H=round(H([x,y])+h,4),type='fruit canopy') for i,(x,y,h,w) in enumerate(candidates)]
orch=orchard()
def bezpoly(a):
    return [p for p in sh.get_parts(a)if p.area>.0001 and p.geom_type=='Polygon']
def polygondata(q):return [dict(shell=fmt(g.exterior.coords,4),holes=[fmt(r.coords,4)for r in g.interiors])for g in bezpoly(q)]
def fan(e,d=102):
    return Polygon([e.o[:2]]+[e.o[:2]+vec(a)*d for a in np.linspace(e.yaw-36,e.yaw+36,47)])
def sample_limits():
    # Union the complete forward sector from every metre, including entering and leaving.
    a=unary_union([fan(Lens(s))for s in range(180,236)])
    b=unary_union([fan(Lens(s))for s in range(337,431)])
    # Additional ground for the near margins, turn and re-approach. No hard planting edge in view.
    return a,b
A,B=sample_limits()
sector=A.union(B)
band=sector.union(LineString(EYE[169:243,:2]).buffer(12)).union(LineString(EYE[324:469,:2]).buffer(14))
lane=TRACK.buffer(2,quad_segs=8)
wall=unary_union([Polygon(v['roof']).buffer(.62)for v in cottages])
fork=unary_union([LineString(np.array(q['xyz'])[:,:2]).buffer(.6)for q in paths])
zone=band.buffer(4).buffer(-.35).difference(lane.union(wall).union(fork))
base=verges.intersection(zone)
def feature_constraints():
    shrubs=unary_union([Point(xy(a)).buffer(.5*max(float(a['width']),float(a['depth'])))for a in trees if norm(xy(a)-T.o[:2])<150])
    garden=unary_union([Polygon(world(g['uv'])).buffer(0)for g in read(ROOT/'Site/SykaiGardens.json')])
    proposed=[Polygon(h['roof'])for h in cottages]+[Point(xy(t)).buffer(t['radius'])for t in orch]
    objects=[]
    for i,p in enumerate(proposed):
        objects.append(dict(key=(cottages+orch)[i]['id'],existing=round(p.distance(shrubs),3),
           old_garden=round(p.distance(garden),3),harbour=round(p.distance(preserve),3),track_edge=round(p.distance(lane),3),
           other_proposed=round(min(p.distance(q)for q in proposed if q!=p),3),
           path=round(p.distance(fork),3),old_verge=round(p.distance(verges),3)))
    print('housing',cottages[0]['wall_grade'],cottages[1]['wall_grade'])
    print('paths',[(p['length_m'],p['max_grade'])for p in paths],fork.distance(shrubs))
    spur=LineString(np.array(paths[1]['xyz'])[:,:2]).buffer(.60)
    wall_clear=spur.distance(Polygon(cottages[1]['wall']))
    roof_clear=spur.distance(Polygon(cottages[1]['roof']))
    assert wall_clear>.58 and roof_clear>.075
    print('spur wall and roof clear',wall_clear,roof_clear)
    save('Orchard.json',dict(spur_wall_clear=round(wall_clear,4),spur_roof_clear=round(roof_clear,4),houses=cottages,paths=paths,trees=orch,plan_checks=objects,old_vegetation_to_trail=round(fork.distance(shrubs),3)))
    print(objects)
def point_read(x):
    return np.array([[float(v[n])for n in ('x','y','H','range_m','track_offset_m','nearest_plant_m')]for v in data(AUDIT/f'{x}.csv')])
def heightcheck(q):
    p=xy(q);top=q.get('top_H',q.get('ridge_H'));r=q.get('radius') or max(norm(np.array(q['roof'])-p))
    targets=np.array([M[k]for k in ['03','02','K','Fort',*[f'L{j:02}'for j in range(1,16)]]]+[list(v)for v in np.linspace(bar['Start'][:2]+[1],bar['Far'][:2]+[1],41)])
    delta=targets[None]-EYE[:,None];d=norm(delta[:,:,:2]);w=delta[:,:,:2]/d[:,:,None]
    v=p-EYE[:,:2];s=(w*v[:,None]).sum(axis=2);b=np.sum(v**2,axis=1)[:,None]-s*s
    t=np.sqrt(np.maximum(r*r-b,0))
    lo=EYE[:,None,2]+delta[:,:,2]*np.clip((s-t)/d,0,1);hi=EYE[:,None,2]+delta[:,:,2]*np.clip((s+t)/d,0,1)
    mask=(s+t>0)&(s-t<d)&(b<r*r)&(np.minimum(lo,hi)<=top)
    # Check potential screen intersections against the actual slope, ignoring additional old foliage.
    threshold=[];clear=[]
    for n,j in zip(*np.where(mask)):
        if not 19<=j:continue
        if abs((degrees(atan2(*delta[n,j,:2][::-1]))-YAW[n]+180)%360-180)>36:continue
        threshold.append(n)
        scale=np.linspace(.01,.998,260)
        g=EYE[n]+scale[:,None]*delta[n,j]
        if np.nanmin(g[:,2]-H(g[:,:2]))>.01:clear.append(n)
    return dict(id=q['id'],possible_chain_forward_s=sorted({int(v)for v in threshold}),chain_after_ground_s=sorted({int(v)for v in clear}),cap_all_s=np.where(mask[:,0])[0].tolist(),fort_s=np.where(mask[:,3])[0].tolist(),
        chain_s=np.where(mask[:,19:].any(axis=1))[0].tolist(),shots={s:int(mask[s].sum())for s in [192,346,380,386,389,392,398,405,414,420,430]})
def clusters():
    # Patch records drive density, height and palette. They are not actor transforms.
    rng=np.random.default_rng(115039)
    x1,y1,x2,y2=zone.bounds;xx,yy=np.meshgrid(np.arange(x1-1,x2+1,.686),np.arange(y1-1,y2+1,.60))
    xx[::2]+=.343
    p=np.stack([xx.ravel(),yy.ravel()],axis=1)
    p+=rng.uniform(-.104,.104,p.shape)
    sh.prepare(zone);sh.prepare(base)
    p=p[sh.contains_xy(zone,p[:,0],p[:,1])]
    # Close single exposed edge cells with low herb pockets, independent of a camera.
    probes=[]
    for outline in [lane.buffer(.088),wall.buffer(.065),fork.buffer(.081)]:
        for g in bezpoly(outline):
            edge0=g.exterior
            arr=np.asarray([edge0.interpolate(t).coords[0] for t in np.arange(0,edge0.length,.34)])
            probes.extend(arr[sh.contains_xy(zone,arr[:,0],arr[:,1])])
    arr=np.array(probes); gaps=cKDTree(p).query(arr)[0]>.30
    p=np.vstack([p,arr[gaps]])
    sampled=shapepoints=sh.points(p)
    d=sh.distance(shapepoints,newpath)
    old=sh.contains_xy(base,p[:,0],p[:,1])
    trees2=[a for a in trees if a['name'].startswith('DistantTree')]
    tree_pos=np.array([xy(t)for t in trees2]+[xy(q)for q in orch+read(V/'Oaks.json')])
    shade=cKDTree(tree_pos).query(p)[0]
    x,y=p.T
    pitch=H(p+[.5,0])-H(p-[.5,0]);slope=norm(np.stack([pitch,H(p+[0,.5])-H(p-[0,.5])],axis=1))
    rngf=rng.uniform(-1,1,len(p))
    # Exposure, cover, tussock and moisture normals create different groupings at each scale.
    dry=.55*np.sin(.48*x+.16*y)+.44*np.cos(.07*x-.71*y)+.29*np.sin(.29*x+.55*y)+.21*rngf
    flow=.64*np.sin(.30*x-.33*y+.7*np.cos(.11*y))+.71*np.cos(.18*x+.47*y)+.31*np.cos(.88*x+1.12*y)+.32*rngf
    little=rng.uniform(0,1,len(p));variation=rng.uniform(0,1,len(p))
    kind=np.where((dry>.16)&(flow>-.73),'straw',np.where(flow<-.7,'thyme','grass'))
    kind=np.where((flow>.82)&(dry<-.15),'clover',kind)
    kind=np.where((dry>.99)&(flow<.2),'worn',kind)
    kind=np.where((flow>1.09)&(dry>.33)&(little<.21),'scrub',kind)
    kind=np.where(shade<3.9+.8*rngf,np.where(flow<.18,'fern','leaf'),kind)
    kind=np.where(d<2.3,np.where(flow>.68,'thyme','edge'),kind)
    ranges={'straw':(.67,.97),'thyme':(.10,.27),'grass':(.32,.64),'clover':(.13,.35),'worn':(.09,.24),'scrub':(.73,1.35),'fern':(.25,.62),'leaf':(.10,.31),'edge':(.055,.175)}
    ht=np.array([ranges[k][0]+(ranges[k][1]-ranges[k][0])*variation[j]for j,k in enumerate(kind)])
    ht[(kind=='straw')&(little<.09)]=1.08
    ht=np.minimum(ht,np.clip(.13+np.maximum(d-2.11,0)*.72,.13,1.35))
    # Collision-free plant height and lean are restricted close to the path and public edge.
    ft=sh.distance(sampled,fork)
    ht=np.minimum(ht,.11+np.maximum(ft-.04,0)*.88)
    z=H(p)
    assert np.all(np.isfinite(z))
    return p,z,d,ht,kind,old,flow,dry
def analyse():
    p,z,d,h,k,old,flow,dry=clusters()
    np.savez_compressed(HERE/'Cover.npz',XYH=np.round(np.c_[p,z],4).astype('f8'),top_agl=np.round(h,3).astype('f4'),type=k,old_verge=old,exposure=np.round(dry,3).astype('f4'),flow=np.round(flow,3).astype('f4'))
    kd=cKDTree(p)
    rows=[]
    for name,f in source['views'].items():
        r=point_read(name)
        ds=kd.query(r[:,:2])[0]
        for a in f['bands']:
            lo,hi=a['range_m'];active=(r[:,3]>=lo)&(r[:,3]<hi)&(r[:,4]>2)
            old_count=a['within_60cm']
            samples=int(active.sum());n0=int(((r[:,5]<=.60)&active).sum())
            good=active&(np.minimum(r[:,5],ds)<=.60)
            near_home=active&sh.contains_xy(wall.union(fork),r[:,0],r[:,1])
            rows.append(dict(view=name,min_m=lo,max_m=hi,off_track=samples,provided=a['outside_lane'],v1_60cm=old_count,recount=n0,
                v1_polygon=int((active&sh.contains_xy(verges,r[:,0],r[:,1])).sum()),v2_tufts=int(good.sum()),path_roof=int((near_home&~good).sum()),
                combined_percent=round((good|near_home).sum()*100/max(1,samples),2)))
    table('ProbeCoverage.csv',rows)
    areas=dict(v1_all_m2=round(verges.area,2),v2_zone_m2=round(zone.area,2),overlap_m2=round(base.area,2),new_m2=round(zone.area-base.area,2),
        seeded_points=len(p),old_and_new=int(old.sum()),counts=Counter(k),shots={})
    for e in [*views,Lens(405),Lens(430)]:
        poly=fan(e,100) if e.name!='Tight' else Polygon([e.o[:2]]+[e.o[:2]+vec(a)*100 for a in np.linspace(30,67,44)])
        no=poly.difference(lane)
        areas['shots'][e.name]=dict(full_0_100_m2=round(no.area,2),old_m2=round(no.intersection(verges).area,2),all_grass_m2=round(no.intersection(zone).area,2),displaced_m2=round(no.intersection(wall.union(fork)).area,2))
    print(areas);print([q for q in rows if q['view']in ['Tight','Road389']])
    save('Areas.json',areas)
    fixed=unary_union([Polygon(q['roof']).buffer(.20)for q in homes if zone.intersects(Polygon(q['roof']))]+[Polygon(world(q['uv'])).buffer(.12) for t in ['SykaiGardens','SykaiPlots','SykaiStones']for q in read(ROOT/f'Site/{t}.json')if zone.intersects(Polygon(world(q['uv'])))])
    actual=zone.difference(fixed)
    install=~sh.contains_xy(fixed,p[:,0],p[:,1])
    np.save(HERE/'UseMask.npy',install)
    print('masks',int(sum(~install)),actual.area,zone.area)
    save('FieldLimits.json',dict(active_polygons=polygondata(actual),retained_exclusions=polygondata(fixed),retained_area_m2=round(zone.area-actual.area,2),net_m2=round(actual.area,2),former=polygondata(base),A=polygondata(A),B=polygondata(B),tracks=[dict(s0=159,s1=548,width=4,start_fade=11,end_fade=25)]))
    checks=[heightcheck(q)for q in cottages+orch];save('SightChecks.json',checks)
    print([(q['id'],len(q['cap_all_s']),q['fort_s'][:4],q['chain_s'][:3],max(q['shots'].values()))for q in checks])
if __name__=='__main__':feature_constraints();analyse()

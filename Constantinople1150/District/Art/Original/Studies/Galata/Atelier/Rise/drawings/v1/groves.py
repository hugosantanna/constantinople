"""Screen-space planning envelopes and planting reserves in 2D. No model authoring."""
from siteplan import *
import shapely
from collections import defaultdict
from random import Random
from scipy.ndimage import minimum_filter1d
def roofs():
    approved={r['key']:r for r in read(Z/'Roofs.json')};source=read(P/'Site/Parcels.json')
    pts=[];eaves=[];h=[]
    for k in [a['key']for a in data(Z/'Trial.csv')]+read(OUT/'ObservedKeys.json'):
        if k in approved:
            q=approved[k];pts.append(q['xy']);eaves.append(q['eaves']);h.append(q['h_ridge'])
        else:
            q=source[int(k[1:])];p=np.asarray(q['eaves'])[:,:2];pts.append(p.mean(axis=0));eaves.append(p);h.append(q['bbox_top']-SEA)
    return np.array(pts),np.array(eaves),np.array(h)
def findspots(work):
    sys.path.insert(0,str(work/'District/Tools'))
    import district_land as land
    old=data(Z/'Groves.csv')
    fixed={int(g['OpenLand_index'])for g in old}
    p=[xy(g) for g in old];ht=[float(g['height_limit'])for g in old]
    ids=[int(g['OpenLand_index']) for g in old];family=['keep']*len(old)
    r=Random(2403)
    line=np.array([[float(a[k])for k in ('x','y','inland_x','inland_y','station_m')]for a in data(Z/'Shore.csv')])
    def push(v,oid):
        c=r.random()<.32
        p.append(v);ids.append(oid);ht.append(r.uniform(9.75,14.9)if c else r.uniform(7.3,10.4));family.append('cypress'if c else 'broad')
    for i,q in enumerate(read(P/'Site/OpenLand.json')):
        if i in fixed:continue
        x,y=q['pose'][:2]
        if -2080<x<245 and -1040<y<210:push([x,y],i)
    for s in np.arange(3200,5521,7):
        j=int(np.argmin(abs(line[:,4]-s)))
        for deep in [31,49,77,116,159,213,276,336]:
            a=line[j,:2]+line[j,2:4]*(deep+r.uniform(-9,9))+turn(line[j,2:4])*r.uniform(-6,6)
            push(a,-1)
    p=np.asarray(p)
    alt=land.ground_z(*p.T)-SEA
    alt[:187]=[float(t['h_ground'])for t in old]
    near=cKDTree(line[:,:2]);dist,j=near.query(p);n=line[j,2:4]
    inland=np.sum((p-line[j,:2])*n,axis=1)
    blocks=[Polygon(np.array(q['eaves'])[:,:2])for q in read(P/'Site/Parcels.json')]
    blocks+=[Polygon(q['roof'])for q in read(P/'Site/Domus.json')]
    blocks+=[Polygon(q['bbox'])for q in read(P/'Site/Scenery.json')]
    blocks+=[Polygon(q['envelope']) for q in read(P/'Site/Barrier.json')['Actors']]
    for k in ['West','East']:blocks.append(LineString([xy(g)for g in data(Z/'Curtain.csv') if g['run']==k]).buffer(11))
    for q in data(Z/'Towers.csv'):blocks.append(Point(xy(q)).buffer(14))
    for q in read(Z/'Landings.json').values():blocks.append(Point(q['origin'][:2]).buffer(32))
    for q in data(Z/'Markers.csv'):
        if q['code']=='08':continue
        blocks.append(Point(float(q['box_x']),float(q['box_y'])).buffer(max(32,max(float(q['box_x_m']),float(q['box_y_m']))*.67)))
    tree=shapely.STRtree(blocks)
    geom=shapely.points(p)
    clear=shapely.distance(tree.geometries.take(tree.nearest(geom)),geom)
    result=[]
    for i,v in enumerate(p):
        k=family[i]
        rad=3.4 if k=='keep' else (1.45 if k=='cypress'else r.uniform(2.7,4.7))
        if k!='keep' and (inland[i]<27 or not 2.4<alt[i]<55 or clear[i]<rad+1.2):continue
        result.append(dict(x=round(v[0],4),y=round(v[1],4),H=round(float(alt[i]),3),h=round(ht[i],3),type=k,
            id=ids[i],radius=round(rad,3),station=round(line[j[i],4],2),inland=round(inland[i],2),plan_clear=round(clear[i],3)))
    print('eligible',len(result));write('Pockets.json',result)
def score():
    src=read(OUT/'Pockets.json')
    for t in data(S/'CrownLockB.csv'):
        src.append(dict(x=float(t['x']),y=float(t['y']),H=float(t['H_ground']),h=round(float(t['H_top'])-float(t['H_ground']),5),type='live-'+t['type'],id=t['id'],radius=float(t['radius_m'])))
    a=np.array([xy(z)for z in src]);u=np.array([z['H']for z in src]);h=np.array([z['h']for z in src]);R=np.array([z['radius']for z in src])
    roofs0,w,b=roofs();assert len(b)==5038
    shot=[192,389,386,346,602,180,185,193];mask=np.zeros((len(a),len(shot)))
    jet=data(Z/'Eyes.csv')[0];jetxy=xy(jet);jh=float(jet['h']);profile=data(Z/'Profile.csv')
    ang=np.array([float(z['angle_deg'])for z in profile]);elev=np.array([float(z['top_deg'])for z in profile])
    v=a-jetxy;dist=norm(v);theta=np.degrees(np.arctan2(v[:,1],v[:,0]))
    limit=np.min([np.interp(theta+i*np.degrees(R/dist),ang,elev)for i in [-1,-.5,0,.5,1]],axis=0)
    safe=(np.degrees(np.arctan2(h+u+1.1-jh,dist))<limit)
    assert read(OUT/'ObservedKeys.json')==read(S/'LockB/Prospect/model/v1/WiderPlots.json')
    backs=read(OUT/'Banks.json')
    def ray_limits(e):
        t=e.reach(a);pt=e.xy(a,h+u);x=pt[:,0];y=pt[:,1];rad=F*R/np.maximum(1,t)
        crops=[]
        for c in data(S/f'Route{e.n}.csv'):
            if float(c['metres'])<720 or c['model'].startswith(('Lateen','Distant','Sykai','Prospect')):continue
            X=float(c['column'])+.5;A=float(c['angle_deg'])-e.yaw
            Y=288-F*tan(radians(float(c['top_deg'])))/cos(radians(A))
            if math.isfinite(Y):crops.append(e.strip(X,Y))
        limit=np.max([np.interp(x+rad*i,*np.array(crops).T)for i in [-1,-.5,0,.5,1]],axis=0)
        avail=(x>2+rad)&(x<1438-rad)&(t>500)
        ok=(y>limit+.92)|~avail
        for k in ('01','02','03','04','06','07','K','Fort',*[f'L{j:02}'for j in range(1,16)]):
            d=e.reach(M[k][:2])
            if d<10:continue
            X,Y=e.point(M[k]);z=e.xy(a,u)[:,1]
            hit=(abs(x-X)<rad+3)&(Y>y-2)&(Y<z+2)&(d>t)
            ok&=~(hit&avail)
        return ok,avail,t,x,y,rad
    for col,n in enumerate(shot):
        e=Eye(n);ok,avail,t,x,y,rad=ray_limits(e);safe &= ok
        bank=np.array(backs[str(n)])
        xgrid=np.arange(2880)*.5
        line=np.interp(xgrid,bank[:,0],bank[:,1]-F*10.5/bank[:,5])
        depth=e.reach(roofs0);X=e.xy(w,b[:,None])[:,:,0]
        A=np.maximum(0,np.floor(X.min(axis=1)*2).astype(int));B=np.minimum(2880,np.ceil(X.max(axis=1)*2).astype(int))
        cap=e.xy(roofs0,b)[:,1];at=0;order=np.argsort(depth)
        for i in np.argsort(t):
            if not avail[i]:continue
            while at<len(order) and depth[order[at]]<t[i]:
                j=order[at];at+=1
                if depth[j]>100 and B[j]>A[j]:
                    line[A[j]:B[j]]=np.minimum(line[A[j]:B[j]],cap[j])
            sample=np.interp(x[i]+np.array([-.6,0,.6])*rad[i],xgrid,line)
            visible=max(0,min(float(np.median(sample)-y[i]),h[i]*F/t[i]))
            mask[i,col]=round(visible,2)
    current=[];baseline=[];choice=[];rng=Random(6691)
    ranked=[]
    for i,q in enumerate(src):
        views='/'.join(str(s)for s,v in zip(shot,mask[i]) if v>=.85)
        record={**q,'top_H':round(h[i]+u[i],3),'A_px':mask[i,0],'B_px':mask[i,1],'views':views,**{f'eye_{s}':mask[i,j] for j,s in enumerate(shot)}}
        if q['type'].startswith('live-'):current.append(record);continue
        if q['type']=='keep':baseline.append(record);continue
        if not safe[i] or max(mask[i,:4])<1.48:continue
        priority=(mask[i,:4].mean()+.2*min(mask[i,:2])+.42*(q['id']>=0)+1.6*(q['inland']<125)+rng.uniform(0,1.8))
        ranked.append((-priority,i,record))
    print('backed and visible',len(ranked))
    locks={}
    for key in 'BC':
        trees=data(S/f'CrownLock{key}.csv')
        locks[key]=np.array([xy(q)for q in trees]),np.array([float(q['radius_m'])for q in trees])
    def separation(i,k):
        pos,rm=locks[k]
        return min(norm(pos-a[i])-rm)-R[i]
    overlap={i:{k:round(separation(i,k),3)for k in 'BC'}for _,i,q in ranked}
    existing=cKDTree(a[:187]);done=[];cells=Counter()
    count=Counter()
    for _,i,q in sorted(ranked):
        if existing.query(a[i])[0]<17 or min(overlap[i].values())<.78:continue
        if q['type']=='cypress' and count['cypress']>=52:continue
        if done and min(norm(a[done]-a[i])-R[done]-R[i])<1.7:continue
        c=f"{int(q['station']//64)}.{int(q['inland']//91)}"
        if cells[c]>=6 or (q['type']=='cypress'and cells[c+'c']>=2):continue
        if q['type']=='cypress':cells[c+'c']+=1
        count[q['type']]+=1
        cells[c]+=1;done.append(i)
        choice.append(dict(key=f'V{len(choice)+1:03}',cell=c,free_B=overlap[i]['B'],free_C=overlap[i]['C'],**q))
        if len(choice)>=188:break
    table('LockedSight.csv',current)
    table('GroveSight.csv',baseline);table('FarTrees.csv',choice)
    write('FarSources.json',{p.relative_to(ROOT).as_posix():sha(p)for p in [S/'LockB/Prospect/model/v1/WiderPlots.json',S/'CrownLockB.csv',S/'CrownLockC.csv',Z/'Profile.csv',Z/'Shore.csv',Z/'Eyes.csv',P/'Site/OpenLand.json',P/'Site/Scenery.json',P/'Site/Domus.json',Z/'Landings.json']})
    print(len(baseline),len(choice),Counter(z['type']for z in choice),sum(z['id']>=0 for z in choice))
    for seq in [baseline,choice]:
        print([sum(v['A_px']>.85 for v in seq),sum(v['B_px']>.85 for v in seq),sum(len(v['views'])>0 for v in seq)])
if __name__=='__main__':
    if len(sys.argv)>1:findspots(Path(sys.argv[1]))
    score()

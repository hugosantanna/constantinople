from siteplan import *
import itertools
def closer():
    trees=read(OUT/'Oaks.json')
    P0=np.array([M[k]for k in ['03','02','K','Fort',*[f'L{x:02}'for x in range(1,16)]]])
    cap=np.vstack([[0.,0.,h]+np.array([-.70,.714,0])*np.linspace(-w,w,11)[:,None] for h,w in ((90,4),(88,8),(85,12),(81,15))])
    a=np.array([float(o['bearing'])for o in C])[:,None]+np.linspace(-33,33,133)
    d=np.radians(a)
    m=np.stack([880*np.cos(d)+EYE[:,None,0],880*np.sin(d)+EYE[:,None,1],np.full(d.shape,2.)],axis=-1)
    g=np.concatenate([np.broadcast_to(np.vstack([cap,P0]),(700,44+len(P0),3)),m],axis=1)
    v=g-EYE[:,None];r=norm(v[:,:,:2]);u=v[:,:,:2]/r[:,:,None]
    results=[]
    for q in trees:
        dp=xy(q)-EYE[:,:2]
        s=np.sum(dp[:,None]*u,axis=2)
        h2=np.maximum(0,np.sum(dp**2,axis=1)[:,None]-s*s)
        def hit(radius,base,hi):
            half=np.sqrt(np.maximum(0,radius**2-h2))
            start=np.maximum(s-half,0);end=np.minimum(s+half,r)
            a=EYE[:,None,2]+start/r*v[:,:,2]
            b=EYE[:,None,2]+end/r*v[:,:,2]
            return (h2<=radius**2)&(end>=start)&(np.maximum(a,b)>=base)&(np.minimum(a,b)<=hi)
        t=q['ground_H']
        L=hit(q['trunk_radius'],t,t+q['top_agl'])|hit(q['crown_radius'],t+q['low_agl'],t+q['top_agl'])
        section=np.arange(int(q['s'])-7,int(q['s'])+8)
        close=np.where(norm(dp)<=q['crown_radius']+2)[0]
        clear=t+q['low_agl']-max(EYE[close,2]-2.3)-.13 if len(close)else None
        i=np.where(L[:,:45].any(axis=1))[0]
        vals=dict(id=q['id'],over_lane_s=close.tolist(),low_clear_m=None if clear is None else round(clear,3),
             dome_any_s=i.tolist(),other_targets_any_s=np.where(L[:,45:63].any(axis=1))[0].tolist(),
             by_eye={k:dict(cap=int(L[k,:45].sum()),Eirene=int(L[k,45]),K=int(L[k,46]),fort=int(L[k,47]),lamps=int(L[k,48:63].sum()),water=int(L[k,63:].sum()))for k in FRAMES})
        results.append(vals)
    write('Clearance.json',results)
    for q in results:print(q['id'],q['low_clear_m'],q['dome_any_s'][:15],q['other_targets_any_s'][:10],q['by_eye'][192])
def groups():
    wider=OUT/'ObservedKeys.json'
    if not wider.exists():write('ObservedKeys.json',read(P/'model/v1/WiderPlots.json'))
    on=set(read(wider));trial={q['key']for q in data(Z/'Trial.csv')}
    q={r['key']:r for r in read(Z/'Roofs.json') if r['key']in trial|on}
    for a in read(P/'Site/Parcels.json'):
        k='Q'+str(a['index'])
        if k in q or k not in on:continue
        v=np.asarray(a['eaves']);r=np.array(a['ridge'])
        q[k]=dict(key=k,xy=fmt(v.mean(axis=0)[:2]),eaves=fmt(v[:,:2]),ridge_xy=fmt(r[:,:2]),h_foot=a['pose'][2]-SEA,h_eaves=v[0,2]-SEA,h_ridge=a['bbox_top']-SEA,family=a['roof'])
    print(len(on),len(trial),len(q),len(set(on)-set(q)))
    room=list(q.values())
    for z in room:
        x,y=z['xy'];i=math.floor((x+.28*y)/49);j=math.floor((y-.28*x)/49)
        z.update(cell=f'{i:+d}/{j:+d}',layer='trial' if z['key']in trial else 'wider',family_code=(11*i+3*j+i*j)%5,views=[])
    p=np.array([z['xy']for z in room]);w=np.array([z['eaves']for z in room]);h=np.array([z['h_ridge']for z in room])
    bags=read(OUT/'Banks.json')
    for s in FRAMES:
        e=Eye(s);d=e.reach(p);X=e.xy(w,h[:,None])[:,:,0]
        minima=X.min(axis=1);maxima=X.max(axis=1);ys=e.xy(p,h)[:,1]
        b=np.array(bags[str(s)])
        line=np.interp(np.arange(2880)*.5,b[:,0],b[:,1]-F*10/b[:,5])
        for i in np.argsort(d):
            if d[i]<360 or maxima[i]<0 or minima[i]>1440:continue
            a=max(0,int(2*minima[i]));u=min(2880,int(2*maxima[i])+1)
            gap=line[a:u]-ys[i]
            if (gap>.29).sum()>max(.9,.18*len(gap)):room[i]['views'].append(s)
            line[a:u]=np.minimum(line[a:u],ys[i]+.52)
    room=[r for r in room if r['views']]
    h=[r for r in room if r['layer']=='wider' and 192 in r['views']and 389 in r['views']]
    taken=Counter(r['cell']for r in h);print('joint',len(h),taken.most_common(4))
    chosen={j for j,v in taken.most_common(10)}
    def select(r):return r['layer']=='wider'and r['cell']in chosen and 192 in r['views'] and 389 in r['views']
    for z in room:z['detail']=select(z)
    write('RoofSight.json',room)
    table('Accents.csv',[dict(key=r['key'],cell=r['cell'],family_code=r['family_code'],x=r['xy'][0],y=r['xy'][1],eave_H=round(r['h_eaves'],3),ridge_H=round(r['h_ridge'],3),views='/'.join(map(str,r['views'])))for r in room if r['detail']])
    print('any',len(room),Counter(v for r in room for v in r['views']))
    inp=[S/'RiderSight.csv',S/'check_ride.py',P/'Site/Parcels.json',P/'Site/Barrier.json',V2/'Overlay.json',ROOT/'Site/RidgeRoad.csv']+[Z/p for p in ['Trial.csv','Roofs.json','Lamps.csv','Markers.csv','Groves.csv','Curtain.csv','Towers.csv']]+[S/f'Route{n}.{ext}' for n in FRAMES for ext in ['png','json','csv']]
    write('Witnesses.json',{p.relative_to(ROOT).as_posix():sha(p)for p in inp})
if __name__=='__main__':closer();groups()

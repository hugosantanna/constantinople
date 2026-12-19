"""Verify openings in the market row with metric ray surveys.
The first pass isolates the building shell. A second pass adds all stock
and street furniture so a blocked view is possible even after a good cut.
"""
from sight import *
from street import streetFrame,market_blocks
from openings import back_window,upper_bays
from functools import lru_cache
@lru_cache(None)
def materials(name):
    _,faces=read_mesh(name)
    return faces[:,3].copy()
def ray(scene,f,pts,origin,material):
    direction=f.dir(0.,-1.,0.)
    if not material:
        ds,idx=scene.cast(pts,direction)
        return ds-origin,scene.names[idx]
    p=np.ascontiguousarray(pts.reshape(-1,3),'f')
    hit=scene.engine.run(p,np.tile(direction,(len(p),1)).astype('f'),output=True)
    mat=np.full(len(p),'',dtype='U32')
    for mesh in np.unique(hit['geomID']):
        if mesh<0:continue
        sel=hit['geomID']==mesh
        name=scene.names[mesh]
        slots=materials(name)[hit['primID'][sel]]
        mat[sel]=np.array(scene.world['meshes'][name]['materials'])[slots]
    return hit['tfar'].reshape(pts.shape[:2])-origin,mat.reshape(pts.shape[:2])
def survey():
    route=streetFrame(None)
    world=json.loads((DATA/'world.json').read_text('utf8'))
    houses={f'Weather_House_{i:02d}' for *_,i,kind in market_blocks()}
    if not houses<=world['meshes'].keys():
        raise ValueError(f'Missing weathered shop shells {sorted(houses-world["meshes"].keys())}')
    structure=Probe(filter=lambda k,m:k in houses,manifest=world)
    if set(structure.names[:-1])!=houses or len(structure.keep)!=len(houses):
        raise ValueError('Expected one visible instance per shop shell')
    # Select the Mese within 1.8 m of the perimeter and the furnished bays.
    def nearby(row):
        name,x,y,z,angle,k,u,t,*_=row
        L,H=np.array(world['meshes'][name]['bbox'])
        mid=.5*(L+H)
        a,b=rot(mid[0]*k,mid[1]*u,angle)
        X,Y=rot(x+a-route.x,y+b-route.y,-route.a)
        radius=.5*np.linalg.norm((H-L)*[k,u,t])+.75
        return -90.-radius<X<-20.+radius and 9.-radius<abs(Y)<19.7+radius and z+L[2]*t<4. and z+H[2]*t>0.7
    decorated=Probe(manifest=dict(world,actors=[r for r in world['actors'] if nearby(r)]))
    holes=[];issues=[]
    v,u=np.mgrid[.087:.915:43j,-.439:.442:61j]
    for x,y,yaw,w,d,i,kind in market_blocks():
        f=route.sub(x,y,0.,yaw).sub(0.,-d,0.,180.)
        def cast(scene,window,origin=.31,return_names=False):
            at,z,width,h=window[:4]
            pts=np.stack(np.broadcast_arrays(*f.pt(at+u*width,origin,z+v*h)),axis=-1)
            return ray(scene,f,pts,origin,return_names)
        if i%3!=2:
            window=back_window(i,w)
            dst,_=cast(structure,window)
            fraction=(dst>.5).mean()
            holes.append(('shop',i,fraction))
            d1,names=cast(decorated,window)
            intrusion=np.isin(names,['Eaves%02d'%i,'VineSprig0','VineSprig1','VineSprig2','VineSprig3']) & (d1<.5)
            if intrusion.any():issues.append((kind,i,'vines or braces in grille',int(intrusion.sum())))
            if kind=='cashier':
                # The money changer has an enclosed counting room. Its
                # planks close the view before the five metre test plane.
                from trades import partition_depth
                _,finish=cast(decorated,window,return_names=True)
                at_screen=(abs(d1-partition_depth())<.09)&(names==f'Weather_Trades{i:02d}')
                clear=at_screen&np.isin(finish,['Bark','Cedar','Pine'])
                if clear.mean()<.65:issues.append((kind,i,'counting room screen obscured',clear.mean()))
                print('Rear window to timber partition',int(clear.sum()),'rays')
            elif (d1>5.).mean()<.35:issues.append((kind,i,'stock blocks view'))
            print(f'{kind:12s} {i:2} shell {fraction:.1%} | furnished to 0.5m {(d1>.5).mean():.1%}   2m {(d1>2.).mean():.1%}   5m {(d1>5.).mean():.1%}   8m {(d1>8.).mean():.1%}   '+str(Counter(names[d1<=2.]).most_common(4)),flush=True)
        for level in range(1+int(i%5 in (0,3))):
            for window in upper_bays(i,w,level):
                dist,_=cast(structure,window)
                holes.append(('upper',i,(dist>.348).mean()))
            if level==0 and i in (6,10):
                dist,m=cast(structure,(0.,3.865,1.16,2.054),return_names=True)
                hardware=(dist>.29)&np.isin(m,['Iron','Bronze','Shutter','OldDoor','Wood'])
                print('Back door',i,'leaf and fasteners at edge',int(((dist<=.34)&hardware).sum()))
                holes.append(('balcony',i,((dist>.34)|hardware).mean()))
    for kind,i,v0 in holes:
        if v0<.97:print('Check',kind,i,'only',round(v0*100,2),'%')
    print('Checked',len(holes),'rear openings,',len(holes)*u.size,'shell rays,',8*u.size,'furnished rays.')
    for item in issues:print('Check',*item)
    return not issues and all(fraction>=.97 for _,_,fraction in holes)
if __name__=='__main__':raise SystemExit(0 if survey() else 1)

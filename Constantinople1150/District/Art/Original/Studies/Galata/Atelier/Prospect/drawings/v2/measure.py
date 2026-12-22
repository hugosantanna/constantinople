"""Read-only observations of the original city bake, measured in plan and section."""
from join import *
from scipy.spatial import cKDTree
def baked(path,j,k):
    b=(path/(k+'.regia')).read_bytes()
    tag,nv,nf,nm=map(int,np.frombuffer(b,'<i4',4))
    assert tag==115023 and nf==j['meshes'][k]['triangles']
    a=np.frombuffer(b,'<f4',11*nv,16).reshape(-1,11)[:,:3].astype(float)
    f=np.frombuffer(b,'<i4',4*nf,16+44*nv).reshape(-1,4)
    return a,f
def mesh_check(v,f,mats):
    # Match all eight sharply cut rubble vertices of each return numerically.
    xyz=np.c_[wxy(v[:,:2]),v[:,2]]
    tree=cKDTree(xyz)
    result=[]
    for q in returns():
        expected=np.array([[x,y,h] for x,y in q['rubble'] for h in [q['h_base'],q['h_body']]])
        err,_=tree.query(expected)
        s,j=q['side'],q['j']
        offsets=(xyz[:,:2]-q['centre'])@matrix(q['yaw']).T
        m=(abs(offsets[:,0])<1.349)&(abs(offsets[:,1])<7.40)&(xyz[:,2]>q['h_body']+1)
        peak=float(max(xyz[m,2]))
        records={}
        for material in ['TideRubble','TideOldBrick','TideLimestone','TideRedBrick']:
            idx=np.unique(f[f[:,3]==mats.index(material),:3])
            r=offsets[idx];z=v[idx,2]
            ok=(abs(r[:,0])<1.45)&(abs(r[:,1])<8.13)
            if material=='TideRubble':ok&=z<q['h_body']+.005
            if material!='TideOldBrick':ok&=(abs(r[:,1])<8.10 if material=='TideRedBrick'else True)
            if j==2:
                records[material]=dict(max_axial=round(float((s*r[ok,1]).max()),6),max_h=round(float(z[ok].max()),6))
        assert err.max()<.00001 and abs(peak-q['h_merlon'])<.00001
        result.append(dict(id=q['id'],x=q['centre'][0],y=q['centre'][1],yaw=q['yaw'],outer_x=q['outer'][0],outer_y=q['outer'][1],
                           h_body=q['h_body'],h_sill=q['h_sill'],h_crenel=q['h_merlon'],max_baked_corner_error_m=round(float(err.max()),8)))
    table('Returns.csv',result)
    clearance={}
    for s,name in [(1,'West'),(-1,'East')]:
        root=rect(rowxy(END[s][0]),rowxy(END[s][1]),2.58)
        clearance[name]={}
        for slot,material in enumerate(mats):
            if material not in ['TideOldBrick','TideRubble','TideLimestone']:continue
            projected=sh.polygons(xyz[f[f[:,3]==slot,:3],:2])
            closest=float(np.min(sh.distance(projected,root)))
            clearance[name][material]=round(closest,6)
    return dict(actual_bbox_local=neat([v.min(0),v.max(0)]),actual_bbox_xyh=neat([xyz.min(0),xyz.max(0)]),
                matches=result,baked_finish_clearances=clearance,terminal_materials=records,triangle_count=len(f),baked_materials=mats)
class Ground:
    def __init__(self,vertices,faces):
        # The source is the full-resolution baked Sykai triangulation.
        # Only the visible frontage is retained for 2D measurements.
        raw=vertices[faces[:,:3]].copy();raw[:,:,2]-=LEVEL
        q=raw[(raw[:,:,1].min(1)<-300)&(raw[:,:,1].max(1)>-1510)&(raw[:,:,0].max(1)>-4900)]
        tri=sh.polygons(q[:,:,:2])
        ok=(sh.area(tri)>.000001)
        self.raw=q[ok];self.shapes=tri[ok];self.tree=sh.STRtree(self.shapes)
        self.m=np.linalg.solve(np.concatenate((self.raw[:,:,:2],np.ones((len(self.raw),3,1))),axis=2),self.raw[:,:,2])
    def support(self,g):
        ids=self.tree.query(g,predicate='intersects')
        slices=sh.intersection(self.shapes[ids],g)
        pts,i=sh.get_coordinates(slices,return_index=True)
        planes=self.m[ids[i]]
        z=(planes[:,:2]*pts).sum(axis=1)+planes[:,2]
        cover=sh.area(slices).sum()/g.area
        if abs(cover-1)>.00010:raise ValueError(('Incomplete patch',g.bounds,cover))
        return min(z),max(z),pts[np.argmin(z)],pts[np.argmax(z)],cover
    def line(self,p):
        ix,ids=self.tree.query(sh.points(p),predicate='intersects')
        assert len(np.unique(ix))==len(p)
        vals=np.full(len(p),-999.)
        m=self.m[ids]
        np.maximum.at(vals,ix,(m[:,:2]*p[ix]).sum(axis=1)+m[:,2])
        return vals
def ground_checks(g,baked_ground):
    banks=np.loadtxt(SITE/'Bank.csv',skiprows=1,delimiter=',')
    out=[];lines=[]
    for arm0 in arms():
        path=arm0['sections']
        for j,c in enumerate(path[:-1]):
            r=section(arm0,j)
            h,H,p,q,cov=g.support(r)
            ids=baked_ground.tree.query(r,predicate='intersects')
            observed=sh.area(sh.intersection(baked_ground.shapes[ids],r)).sum()/r.area
            toe=c['forward_toe'];crown=c['forward_H']
            out.append(dict(run=c['run'],section=c['mark']+path[j+1]['mark'],floor_H=toe,crest_H=crown,
                    ground_min_H=round(h,5),ground_max_H=round(H,5),least_embed=round(h-toe,5),min_exposed=round(crown-H,5),
                    min_x=round(p[0],6),min_y=round(p[1],6),grid_coverage=round(cov,7),baked_area_ratio=round(observed,7)))
            t=np.linspace(0,1,1+int(math.ceil((path[j+1]['along']-c['along'])/.22)))
            p=rowxy(c)+np.outer(t,rowxy(path[j+1])-rowxy(c))
            a=c['along']+t*(path[j+1]['along']-c['along'])
            for z,x,d in zip(g.line(p),p,a):
                lines.append(dict(run=c['run'],along=round(d,6),x=round(x[0],6),y=round(x[1],6),h=round(z,6)))
    table('Supports.csv',out);table('Profile.csv',lines)
    plan=LineString(banks[(banks[:,0]>4700)&(banks[:,0]<5100),1:3])
    water=[]
    for arm0 in arms():
        axis=LineString([rowxy(c)for c in arm0['sections']])
        q=axis.intersection(plan)
        section0=[s for s in lines if s['run']==arm0['host']]
        crossings=[]
        for a,b in zip(section0,section0[1:]):
            if a['h']*b['h']<0:crossings.append(round(a['along']-a['h']*(b['along']-a['along'])/(b['h']-a['h']),5))
        water.append(dict(run=arm0['host'],closest_bank_m=round(plan.distance(axis),5),
               bank_csv_cut_xy=neat(sh.get_coordinates(q)),bank_csv_along=round(axis.project(q)-LAP,5) if not q.is_empty else None,
               baked_water_cut_along=crossings))
    old=[]
    for q in returns():
        h,H,p,_v,cover=g.support(Polygon(q['rubble']))
        old.append(dict(id=q['id'],low=round(h,6),high=round(H,6),least_embed=round(h+3.814,6),where=neat(p)))
    return dict(sections=out,old_returns=old,waterline=water)
def visibility(v,f):
    # An upper edge traced in the supplied observation plane. This creates no model.
    xyz=np.c_[wxy(v[:,:2]),v[:,2]]
    result={}
    for name in ('Jetty','SurveyReveal','Saddle','West','East'):
        e=EYES[name];d=xyz-e
        u=np.degrees(np.arctan2(d[:,1],d[:,0]));ph=np.degrees(np.arctan2(d[:,2],norm(d[:,:2])))
        # Exact projected triangle edges sampled across the width of the silhouette.
        n=1280
        a=np.linspace(u.min(),u.max(),n+1)
        z=np.full(n+1,-90.)
        L,R=np.concatenate([f[:,[0,1]],f[:,[0,2]],f[:,[1,2]]]).T
        mask=abs(u[R]-u[L])>.000005
        l=np.where(u[L]<u[R],L,R)[mask];r=np.where(u[L]<u[R],R,L)[mask]
        start=np.searchsorted(a,u[l]);end=np.searchsorted(a,u[r],side='right')
        for i in range(n+1):
            reach=(start<=i)&(end>i)
            if not np.any(reach):continue
            left,right=l[reach],r[reach]
            z[i]=np.max(ph[left]+(a[i]-u[left])*(ph[right]-ph[left])/(u[right]-u[left]))
        assert z.min()>-8.
        ori=LineString(np.c_[a,z]).simplify(.0015)
        result[name]=dict(upper=neat(ori.coords),anchor=neat([yaw(O,e),math.degrees(math.atan2(-e[2],norm(O-e[:2])))]))
    emit('KentenarionTrace.json',result)
def extract(work):
    scene=work/'District/Art/Scene';src=work/'District/Tools'
    j=read(scene/'world.json')
    inputs=[src/'galata_barrier.py',src/'galata_ground.py',src/'district_land.py',src/'galata_fort.py',src/'mason.py',scene/'Kentenarion.regia',scene/'Sykai.regia',scene/'world.json']
    keys={str(path.relative_to(work)).replace('\\','/'):sha(path)for path in inputs}
    original=read(PRIOR/'measurements/Controls.json')
    for p,h in keys.items():
        if p in original['sha256']:assert h==original['sha256'][p]
    k=next(a for a in j['actors']if a[0]=='Kentenarion')
    assert np.allclose(K['pose'],k[1:8],atol=1e-7,rtol=0)
    v,f=baked(scene,j,'Kentenarion')
    raw=mesh_check(v,f,j['meshes']['Kentenarion']['materials'])
    visibility(v,f)
    # Production omits invisible seabed faces with all vertices H <= -1.70.
    # Retain the same scalar grid and cell diagonals for this depth section.
    sys.path.insert(0,str(src))
    import district_land as land
    import galata_ground as shore
    b,n=baked(scene,j,'Sykai')
    observed=Ground(b,n)
    xs,ys,z=land.northern_grid()
    x,y,f=shore.lattice(xs,ys)
    g=Ground(np.c_[x.ravel(),y.ravel(),z.ravel()],f)
    supports=ground_checks(g,observed)
    m=(b[:,0]>-540)&(b[:,0]<-370)&(b[:,1]>-910)&(b[:,1]<-705)
    error=np.abs(land.ground_z(*b[m,:2].T)-b[m,2])
    supports['compared_n']=int(sum(m));supports['height_delta_max_m']=round(float(error.max()),8)
    assert max(error)<.00001
    emit('Bake.json',dict(hashes=keys,mesh=raw,substrate=supports))
    return g
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('work',type=Path)
    g=extract(ap.parse_args().work)
    b=read(OUT/'Bake.json')
    print('Mesh, supports, bank',b['mesh']['terminal_materials'],b['substrate']['waterline'])
    print('Returns',[(r['id'],r['least_embed'])for r in b['substrate']['old_returns']])
    print('Minimum tie embed',min(s['least_embed']for s in b['substrate']['sections']))

"""Remove coplanar overlap from opaque art before export.

Two small C++17 programs work on the actual placed triangles. joincheck
returns intersections and cutjoins clips hidden portions of a triangle
in its barycentric plane. Order uses front-facing depth first for fixed
pieces. Preserve permanent faces behind distance-limited fittings. Keep
the uncut geometry of each generation stage for subsequent layout edits.
"""
from stonework import *
import shutil,subprocess
DIR=OUT/'Joins'
INPUT=DIR/'Raw'
MATCH=np.dtype([('a','i4'),('u','i4'),('b','i4'),('v','i4'),('area','f8')])
CUT=np.dtype([('id','i4'),('pad','i4'),('xy','f8',(3,2))])
def source_mesh(name):
    """Return the original key for a numbered per-placement cut."""
    root, _, number = name.rpartition('_Join')
    return root if root and number.isdecimal() else name

def tools():
    DIR.mkdir(parents=True,exist_ok=True)
    INPUT.mkdir(exist_ok=True)
    def command(name):
        src=Path(__file__).parent/(name+'.cpp')
        dest=DIR/(name+'-'+digest(src.read_bytes())[:12]+('.exe' if sys.platform=='win32' else ''))
        if not dest.exists():
            cc=shutil.which('g++') or shutil.which('clang++')
            if cc:
                args=[cc,'-O3','-std=c++17',str(src),'-o',str(dest)]
                if sys.platform=='win32' and 'g++' in cc:args.append('-static')
            elif shutil.which('cl'):
                args=['cl','/nologo','/O2','/EHsc','/std:c++17',str(src),'/Fe:'+str(dest)]
            else:
                raise RuntimeError('Compile the two join tools using g++, clang++ or an x64 Visual Studio Developer Prompt.')
            subprocess.run(args,cwd=DIR,check=True)
        return str(dest)
    return command('joincheck'),command('cutjoins')
def scan(world,label='Before',area=.03,depth=.004,minimum=.0008):
    exe,_=tools()
    records=world['meshes']
    with (DIR/'placed.txt').open('w',encoding='ascii') as stream:
        for index,row in sorted(enumerate(world['actors']),key=lambda q:q[1][0]):
            meta=records[row[0]]
            if meta['proxy'] or max(np.ptp(meta['bbox'],axis=0))<1.1:continue
            print(index,*row[:8],file=stream)
    data=DIR/(label+'.bin')
    subprocess.run([exe,str(DIR/'placed.txt'),str(data),str(area),str(depth),str(minimum),'1'],cwd=ROOT,check=True)
    return np.fromfile(data,MATCH)

def raw_bytes(name):
    return (DATA/(name+'.regia')).read_bytes()
def record(data):
    magic,nv,nf,_=struct.unpack_from('<4i',data)
    assert magic==115023 and len(data)==16+nv*44+nf*16
    return np.frombuffer(data,VERTEX,nv,16),np.frombuffer(data,'<i4',nf*4,16+nv*44).reshape(-1,4)
def restore_raw(name,sig,info):
    # Never overwrite a manual edit. The verified original belongs to a
    # generator stage, and the cleaned bytes belong to the last publication.
    audit=INPUT/(name+'.json')
    path=INPUT/(name+'.regia')
    if not audit.exists() or not path.exists():return False
    stamps=json.loads(audit.read_text('utf8'))
    if stamps['raw']!=sig or digest(raw_bytes(name))!=stamps['output']:return False
    data=path.read_bytes()
    if not matches_piece(name,info,data,sig):return False
    writebytes(DATA/(name+'.regia'),data)
    return True

def totals(h):
    same=h['a']==h['b']
    return dict(within=int(same.sum()),between=int((~same).sum()),
                within_m2=round(float(h['area'][same].sum()),4),between_m2=round(float(h['area'][~same].sum()),4))

def posed(row,x):
    _,cx,cy,cz,yaw,sx,sy,sz,*_=row
    c,s=angled(yaw)
    return x@np.array([[c*sx,s*sx,0.],[-s*sy,c*sy,0.],[0.,0.,sz]])+[cx,cy,cz]
def tri_table(world,h):
    """Gather the indexed corners only. No copies of the assembled city."""
    rows=world['actors']
    rec=world['meshes']
    groups=defaultdict(list)
    for k in np.unique(np.r_[h['a'],h['b']]):groups[rows[k][0]].append(k)
    tables=[]
    for first,second in [('a','u'),('b','v')]:
        inds=h[first].argsort()
        ids,pos,count=np.unique(h[first][inds],return_index=True,return_counts=True)
        tables.append({k:inds[i:i+n] for k,i,n in zip(ids,pos,count)})
    count=len(h)
    loc=np.empty((2,count,3,3),'f8')
    ids=np.empty((2,count),'i4')
    names=sorted(world['materials'])
    lookup={n:i for i,n in enumerate(names)}
    for name,actors in groups.items():
        mat=np.array([lookup[x] for x in rec[name]['materials']])
        data=raw_bytes(name);v,f=record(data)
        for k in actors:
            for j,side in enumerate(['u','v']):
                if k not in tables[j]:continue
                mask=tables[j][k]
                f0=f[h[side][mask]]
                loc[j,mask]=posed(rows[k],v['pos'][f0[:,:3]])
                ids[j,mask]=mat[f0[:,3]]
    return loc,ids,names

def cutters(world,h):
    rows=world['actors']
    cnt=Counter(r[0] for r in rows)
    P,ix,names=tri_table(world,h)
    # Never cut a hole for a masked, transparent or moving surface.
    def static(mat):
        r=world['materials'][mat]
        return r.get('opacity',1.)==1. and not any(r.get(k) for k in
            ('mosaic','fire','waves','cutout','foliage','dust','wind','drawing','thin','sunGlass','glow'))
    solid=np.array(list(map(static,names)))[ix]
    aa,bb=h['a'],h['b']
    sel=solid.all(axis=0)&np.array([not world['meshes'][r[0]]['collision'] for r in rows])[aa]
    sel&=np.array([not world['meshes'][r[0]]['collision'] for r in rows])[bb]
    same=aa==bb
    def score(material):
        if material.startswith(('Bay_','Naos_','End_','Tess_')):return 3
        if material in ('Bedrock','OldBrick','PaleBrick','Mortar','RedBrick','Rubble','Shady'):return -1
        return 0
    rank=np.array([score(n)for n in names])[ix]
    # Source triangle indices are in the clockwise Unreal convention.
    ab=P[:,:,1]-P[:,:,0];ac=P[:,:,2]-P[:,:,0]
    normals=np.cross(ac,ab)
    size=np.linalg.norm(normals,axis=-1)
    normals/=size[:,:,None]
    delta=np.einsum('ij,ij->i',P[0].mean(1)-P[1].mean(1),normals[0])
    # On the same plane keep ornament and localized work over bulk fabric.
    # Prefer a later-created triangle when two attributes tie exactly.
    win=np.where(rank[0]!=rank[1],rank[0]>rank[1],
                 np.where(same,h['u']>h['v'],np.where(abs(size[0]-size[1])>1.e-5,size[0]<size[1],aa>bb)))
    win=np.where(abs(delta)>.00009,delta>0,win)
    # A permanent wall cannot depend on a fitting that disappears at distance.
    lim=np.array([r[8] or 100000. for r in rows])
    win=np.where(lim[aa]==lim[bb],win,lim[aa]>lim[bb])
    a0=np.where(win,bb,aa)
    f0=np.where(win,h['v'],h['u'])
    # The clipping polygon is expressed in the buried triangle's local
    # coordinates, so it also works with rotated or mirrored instances.
    idx=np.arange(len(h))
    side=win.astype(np.intp)
    e0=ab[side,idx];e1=ac[side,idx]
    n=np.cross(e0,e1)
    d=P[1-side,idx]-P[side,idx,0,None,:]
    basis=np.stack((np.cross(e1,n),np.cross(n,e0)),axis=2)
    uv=(d@basis)/(size[side,idx,None,None]**2)
    assert np.isfinite(uv).all()
    result=defaultdict(list)
    # Shared cuts apply to every copy of a mesh, inter-piece cuts to
    # the placement at this exact join. Do not punch all copies at once.
    for j in np.flatnonzero(sel):
        k=a0[j]
        result[rows[k][0],-1 if same[j] or cnt[rows[k][0]]==1 else int(k)].append(j)
    records=np.zeros(len(h),CUT)
    records['id']=f0
    records['xy']=uv
    return {k:records[np.asarray(indices)] for k,indices in result.items()},totals(h[~sel])


def trim(meta,v,f,removals,exe):
    # A deterministic trim order prevents different mesh hashes when the
    # C++ standard library picks a different partition for its search tree.
    r=removals
    order=np.lexsort(tuple(r['xy'].reshape(len(r),6)[:,::-1].T)+(r['id'],))
    r=r[order]
    r.tofile(DIR/'clippers.bin')
    subprocess.run([exe,str(DIR/'clippers.bin'),str(DIR/'pieces.bin')],cwd=ROOT,check=True)
    out=np.fromfile(DIR/'pieces.bin',CUT)
    keep=np.ones(len(f),bool);keep[r['id']]=False
    corners=f[out['id']]
    sample=v[corners[:,:3]]
    vertex=np.empty((len(out),3),VERTEX)
    u=out['xy']
    mix=np.concatenate((1.-u.sum(axis=2,keepdims=True),u),axis=2)
    assert mix.min(initial=0)>=-1.e-5 and mix.max(initial=0)<=1.00001
    for attr in ('pos','normal','uv','detail','rgba'):
        q=mix@sample[attr]
        if attr=='normal':q/=np.maximum(1.e-8,np.linalg.norm(q,axis=2,keepdims=True))
        if attr=='rgba':q=np.clip(np.rint(q),0,255)
        vertex[attr]=q
    # Extremely thin splinters can collapse to zero area after conversion
    # to Unreal's single precision vertex positions. Omit only those.
    pts=vertex['pos'].astype('f8')
    n=np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0])
    ok=np.linalg.norm(n,axis=1)>1.e-8
    original=sample['pos'].astype('f8')
    normal=np.cross(original[:,1]-original[:,0],original[:,2]-original[:,0])
    ok&=(np.einsum('ij,ij->i',n,normal)>0)
    new=np.empty((np.sum(ok),4),'<i4')
    new[:,:3]=len(v)+np.arange(np.sum(ok)*3).reshape(-1,3)
    new[:,3]=corners[ok,3]
    faces=np.concatenate([f[keep],new])
    points=np.concatenate([v,vertex[ok].ravel()])
    assert len(faces) and np.isfinite(points['pos']).all() and np.isfinite(points['normal']).all()
    # Re-use bit-identical copies at shared edges. Keep UV and normal seams.
    ids,reverse=np.unique(faces[:,:3].ravel(),return_inverse=True)
    points=points[ids]
    faces[:,:3]=reverse.reshape(-1,3)
    if len(new):
        local=np.flatnonzero(ids>=len(v))
        unique,inv=np.unique(points[local].view('V44'),return_index=False,return_inverse=True)
        offset=len(points)-len(local)
        points=np.concatenate([points[:offset],unique.view(VERTEX)])
        faces[-len(new):,:3]=offset+inv.reshape(-1,3)
    assert faces[:,:3].min()>=0 and faces[:,:3].max()<len(points)
    blob=struct.pack('<4i',115023,len(points),len(faces),len(meta['materials']))+points.tobytes()+faces.tobytes()
    # Each variant can be assigned a separate finish after the join pass.
    # Sharing this list silently invalidated the other placements' hashes.
    key=dict(meta,materials=list(meta['materials']),triangles=len(faces))
    del key['hash']
    key['hash']=digest(json.dumps(key,sort_keys=True).encode()+blob)
    return blob,key

def update(scene,edits,publish=True):
    # Derive optional variants only for unique seams between repeated pieces.
    _,exe=tools()
    table=scene['meshes'];rows=scene['actors']
    count=Counter(row[0] for row in rows)
    affected=sorted({name for name,i in edits})
    added=0;count_tri=0;original_tri=0
    materials={}
    for name in affected:
        old=table[name];data=raw_bytes(name);v,f=record(data)
        assert not old['collision'] and not old['proxy']
        common=edits.get((name,-1))
        instances=sorted(i for k,i in edits if k==name and i!=-1)
        groups=defaultdict(list)
        for i in instances:
            q=edits[name,i]
            # Share identical seam layouts. Snap in local coordinates only
            # for grouping, and preserve the actual first polygon for cutting.
            stamp=hashlib.sha256()
            local=np.column_stack([q['id'],np.rint(q['xy'].reshape(-1,6)*1.e6).astype('i8')])
            stamp.update(local[np.lexsort(local.T[::-1])].tobytes())
            groups[stamp.digest()].append(i)
        variants=[]
        for group in groups.values():
            cuts=edits[name,group[0]]
            if common is not None:cuts=np.concatenate([common,cuts])
            variants.append((cuts,group))
        if count[name]>len(instances):
            if common is not None:variants.insert(0,(common,[]))
            else:variants.insert(0,(None,[]))
        for version,(cuts,actors) in enumerate(variants):
            if cuts is None:continue
            blob,info=trim(old,v,f,cuts,exe)
            final=name if version==0 else name+'_Join'+str(version)
            if version:
                assert final not in table
                added+=1
            else:
                original_tri+=old['triangles']
            count_tri+=info['triangles']
            for actor in actors:
                assert rows[actor][0]==name
                rows[actor][0]=final
            table[final]=info
            if publish:
                if not version:
                    writebytes(INPUT/(name+'.regia'),data)
                    emit(INPUT/(name+'.json'),dict(raw=old['hash'],output=digest(blob)))
                writebytes(DATA/(final+'.regia'),blob)
            materials[final]=[len(f),len(np.unique(cuts['id'])),info['triangles']]
    print('Join cuts',len(affected),'meshes',added,'variants',count_tri-original_tri,'net unique triangles',flush=True)
    return materials
def apply(scene,publish=True,track='District'):
    # The QA comparison uses exactly the same thresholds as the first scan.
    before=scan(scene,track+'Before')
    edits,exception=cutters(scene,before)
    print('Overlaps before',totals(before),'excluded effects',exception,flush=True)
    report=dict(before=totals(before),excluded=exception,meshes=update(scene,edits,publish))
    if publish:
        after=scan(scene,track+'After')
        report['after']=totals(after)
        print('After',report['after'],flush=True)
    emit(DIR/(track+'.json'),report)
    return report
if __name__=='__main__':
    import argparse
    opts=argparse.ArgumentParser()
    opts.add_argument('--dry',action='store_true')
    opt=opts.parse_args()
    scene=json.loads((DATA/'world.json').read_text('utf8'))
    if opt.dry:apply(scene,False,'Trial')
    else:
        h=scan(scene,'Audit')
        print(totals(h))

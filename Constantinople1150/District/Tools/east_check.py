"""Read-only joint check of the baked East Gardens surface and visit stream.

Run after campaign.py. The collision pass includes the walking routes,
active posts and all the delivery bends. --visual adds the visible stone,
props and foliage on each side of every walk, in bands to bound memory.
The separate native trials check movement, doors and the sluice.
"""
import argparse
from collections import Counter
import hashlib
import json
import struct

import numpy as np
import east_paths
import east_work
from palace_check import sample,TRAVEL
import sight
import stonework as sw


def roster(world,raw,rows):
    """Require one matching cooked worker with the same work and return path."""
    tag,total=struct.unpack_from('<2i',raw)
    assert tag==115081 and total==world['population']
    entries={}
    start=8
    for i in range(total):
        model,activity,flags,n,*_=struct.unpack_from('<4i7f',raw,start)
        p=np.frombuffer(raw,'<f4',5*n,start+44).reshape(n,5)
        start+=44+20*n
        key=(model,n,*np.rint(p[0,:3]*10.).astype(int))
        entries.setdefault(key,[]).append((i,activity,flags,p))
    employed=set()
    seats={}
    for slot,row in enumerate(rows):
        plan=np.asarray(row['points'],float)
        key=(row['model'],len(plan),*np.rint(plan[0,:3]*1000.).astype(int))
        # Search by model and all XYZ coordinates. A point near a rounding
        # boundary can belong to either neighbouring millimetre.
        matches=entries.get(key,())
        if not matches:
            matches=[e for k,m in entries.items() if k[:2]==key[:2] for e in m]
        found=[e for e in matches if np.allclose(e[3][:,:3]*.01,plan[:,:3],atol=.00012,rtol=0.)]
        assert len(found)==1,(row['task'],key,'matches',len(found))
        i,_,flags,p=found[0]
        assert i not in employed,(i,row['task'])
        employed.add(i)
        if flags&2:
            assert len(p)==1 and row['ward']=='Boukoleon landing'
            seats[slot]=True
        assert row['day']==bool(flags&1) and row['torch']==(i in world['watch']),row['task']
        if len(p)>1 and plan.shape[1]==4:
            assert np.allclose(p[:,3],plan[:,3]),(row['task'],'stops')
    assert len(seats)==2
    return seats,dict(assigned=len(employed),moving=sum(len(r['points'])>1 for r in rows),
                dusk=sum(not r['day'] for r in rows),lights=sum(r['torch'] for r in rows),
                byPlace=dict(Counter(r['ward'] for r in rows)))


def raycast(probe,where,visual,worker,seated):
    z=.48
    down,floor=probe.cast(where+[0.,0.,z],(0.,0.,-1.))
    up,ceiling=probe.cast(where+[0.,0.,z],(0.,0.,1.))
    error=np.abs(down-z)
    if seated:
        # These two figures rest on the front lip of the bench. The
        # slightly recessed collision rail leaves the ground under the
        # legs at quay level. Check both the seat and the actual feet.
        from squarefolk import DECK
        from marmara_site import C,S
        along=np.array([-S,C,0.])
        cushion,surface=probe.cast(where-.11*along+[0.,0.,.81],(0.,0.,-1.))
        assert np.all(np.abs(.81-cushion-DECK)<.004),probe.names[surface]
        feet,_=probe.cast(where+.43*along+[0.,0.,.81],(0.,0.,-1.))
        assert np.all(np.abs(.81-feet)<.04)
        if visual:error=np.abs(down-z+DECK)
    # The art includes step treads over the sloped collision ramps.
    tol=.205 if visual else .116
    bad=(error>tol)|(up+z<1.77)
    if bad.any():
        i=np.argmax(bad)
        raise ValueError(('support',where[i].round(3).tolist(),round(float(error[i]),3),
                          str(probe.names[floor[i]]),str(probe.names[ceiling[i]])))
    levels=(.64,1.47) if worker else (.368,.964,1.445)
    angles=np.linspace(0.,2.*np.pi,20,endpoint=False)
    rays=np.c_[np.cos(angles),np.sin(angles),np.zeros_like(angles)]
    limit=.52 if worker and not visual else .313
    margin=1.e6
    for level in levels:
        d,k=probe.cast((where+[0.,0.,level])[:,None,:],rays[None,:,:])
        i,j=np.unravel_index(d.argmin(),d.shape)
        if d[i,j]<=limit:
            raise ValueError(('width',where[i].round(3).tolist(),str(probe.names[k[i,j]]),
                              level,round(float(d[i,j]),4)))
        margin=min(margin,float(d[i,j]))
    return float(error.max()),margin,float(up.min())+z


def surface(scene,folder,tests,visual):
    # Keep only the portion of a long walk in this band. Every sample
    # belongs to exactly one band, with a two-metre apron in the query.
    edges=(-100.,205.,318.,424.,532.,638.,1000.) if visual else (-100.,1000.)
    details={k:dict(count=0,grade=0.,clearance=1.e6,head=1.e6) for k in tests}
    errors=[]
    for a,b in zip(edges,edges[1:]):
        batch={}
        for name,pts in tests.items():
            band=pts[(pts[:,1]>=a)&(pts[:,1]<b)]
            if len(band):batch[name]=band
        if not batch:continue
        bounds=np.vstack(list(batch.values()))
        box=bounds.min(0)-[2.,2.,1.],bounds.max(0)+[2.,2.,2.]
        probe=sight.Probe(visual,bounds=box,manifest=scene,folder=folder)
        for name,pts in batch.items():
            try:
                err,d,h=raycast(probe,pts,visual,name.startswith('Job/'),name.endswith('/seated'))
            except ValueError as ex:
                errors.append((name,str(ex)))
                print('Review',name,str(ex),flush=True)
                continue
            r=details[name]
            r['count']+=len(pts)
            r['grade']=round(max(r['grade'],err),5)
            r['clearance']=round(min(r['clearance'],d),5)
            r['head']=round(min(r['head'],h),5)
        del probe
    if errors:raise ValueError(str(len(errors))+' failed joins or posts')
    assert all(details[k]['count']==len(p) for k,p in tests.items())
    return details


def check(visual):
    campaign=sw.OUT/'Campaign'
    folder=campaign/'Scene'
    paths=[folder/'world.json',folder/'Visits.regiapath',campaign/'Activity.json',
           campaign/'UpperPalace.json']
    manifest,raw,activity,guide=[p.read_bytes() for p in paths]
    world=json.loads(manifest)
    report=json.loads(guide)
    table=json.loads(activity)['residents']
    begin=next(j for j,r in enumerate(table) if r['ward']=='Tribunal')
    rows=table[begin:]
    seated,jobs=roster(world,raw,rows)
    tasks={(r['ward'],r['task']) for r in rows}
    assert all((r['key'],r['kind']) in tasks for r in east_work.orders())
    # These are copies of the baked actors. Use the raised heights for
    # the descent only, as in palace_check. No change to any saved level.
    opened=dict(world,actors=[list(a) for a in world['actors']])
    for a in opened['actors']:a[3]+=TRAVEL.get(a[-1],0.)
    chart=east_paths.walks()
    assert set(report['eastRoutes'])==set(chart)
    tests={}
    for name,points in chart.items():
        stops=json.loads((sw.TESTS/(name+'.json')).read_bytes())['stops']
        assert [bool(w[7]) for w in stops]==[True]+[False]*(len(points)-1),name
        assert np.allclose([w[1:4] for w in stops],points,atol=.0001,rtol=0.),name
        tests[name]=sample(points,False)
    for index,r in enumerate(rows):
        name='Job/%03d/%s/%s'%(index,r['ward'],r['task'])
        if index in seated:name+='/seated'
        tests[name]=sample([v[:3] for v in r['points']],False)
    tag='Art' if visual else 'Collision'
    audit=dict(digests={path.name:hashlib.sha256(blob).hexdigest() for path,blob in
                        zip(paths,(manifest,raw,activity,guide))})
    audit['jobs']=jobs
    audit['walks']=len(chart)
    audit['samples']=sum(map(len,tests.values()))
    print(tag,len(chart),'walks',len(rows),'residents',audit['samples'],'samples',flush=True)
    audit['results']=surface(opened,folder,tests,visual)
    assert all(audit['digests'][p.name]==hashlib.sha256(p.read_bytes()).hexdigest() for p in paths)
    sw.emit(campaign/('East'+tag+'.json'),audit)
    print(tag,'all clear',audit['jobs']['moving'],'rounds',audit['jobs']['dusk'],'on duty at dusk')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--visual',action='store_true',help='test the visible meshes instead of the collision scene')
    check(parser.parse_args().visual)

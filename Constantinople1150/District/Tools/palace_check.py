"""Check the First Hill palace after campaign.py and before the Unreal import.

Read-only scene inputs. These checks exercise the raised grilles geometrically.
Only RegiaTest can confirm the moving collision, player actions and timing.
"""
import hashlib
import json
import math

import numpy as np

import palace_life as cast
import palace_routes as routes
import palace_views
import sight
import stonework as sw

CAMPAIGN=sw.OUT/'Campaign'
BOUNDS=([-103.,193.,-22.],[43.,375.,22.])
TRAVEL={'DaphneGrille':3.01,'ApolloGrille':3.16}
BOWLS=('ApolloLow','ApolloMid','ApolloHigh')
FIRES=('HekateOne','HekateTwo','HekateThree')


def read(path):
    return json.loads(path.read_bytes())


def terrain(source,folder):
    """Recreate the shore and both shaft cuts before mesh cleanup."""
    from marmara_site import cutback
    from campaign_mesh import load,cut,opening
    from mason import Frame
    from palace_ground import WELLS
    wells=((-20.4,351.3,-4.,354.5),(-53.6,325.6,-50.4,342.))
    assert WELLS==wells
    v,f=cut(*load(source/'Peninsula.regia'))
    cutback(v)
    for x0,y0,x1,y1 in wells:
        centre=Frame(None,.5*(x0+x1),.5*(y0+y1),0.)
        depth=.5*(y1-y0)
        v,f=opening(v,f,centre,.5*(x1-x0),depth,depth,6.,1.)
    # Compare every vertex attribute and index. Piece.save strips zero-area
    # triangles after clipping, and rebuild compacts the material slots.
    _,indices=np.unique(f[:,3],return_inverse=True)
    f[:,3]=indices.ravel()
    a,b,c=(v['pos'][f[:,i]] for i in range(3))
    normals=np.cross(b-a,c-a)
    faces=f[np.einsum('ij,ij->i',normals,normals)>1e-16]
    actual,triangles=load(folder/'FH_Peninsula.regia')
    assert np.array_equal(v,actual) and np.array_equal(faces,triangles),'Unexpected terrain edit'
    return dict(shafts=len(wells),vertices=len(v),triangles=len(faces))


def hardware(scene):
    from palace_daphne import GRILLE, PLATE
    from palace_depths import DEEP, GATE
    from palace_hekate import FLAMES
    from palace_instruments import BOWLS as VOICES, LYRE

    anchors=dict(DaphneGrille=GRILLE,DaphneSeal=PLATE,ApolloGrille=GATE,ApolloLyre=LYRE)
    anchors.update(zip(FIRES,FLAMES))
    anchors.update({tag:(x,y,DEEP) for tag,x,y,*_ in VOICES})
    assert set(anchors)=={*TRAVEL,*BOWLS,*FIRES,'DaphneSeal','ApolloLyre'}
    parts={}
    for key,xyz in anchors.items():
        obj,=[a for a in scene['actors'] if a[-1]==key]
        assert np.allclose(obj[1:4],xyz,atol=.0001,rtol=0.),key
        if key in (*TRAVEL,*FIRES,'DaphneSeal'):
            assert not obj[-2] and not scene['meshes'][obj[0]]['collision'],key
        if key in TRAVEL:
            assert obj[4:8]==[0,1,1,1],key
        parts[key]=obj
    return parts


def crossings(row,gate,half,release):
    """Reach the far side, come back, then leave along the original path."""
    x,y,z=gate[1:4]
    released=next(j for j,r in enumerate(row) if r[0]==release)
    passes=[]
    for j,(a,b) in enumerate(zip(row,row[1:])):
        if (a[1]-x)*(b[1]-x)>=0:
            continue
        t=(x-a[1])/(b[1]-a[1])
        side=abs(a[2]+t*(b[2]-a[2])-y)
        if side>half+.31 or abs(a[3]+t*(b[3]-a[3])-z)>1.76:
            continue
        assert j>=released and side+.31<half,(release,j,side)
        passes.append(a[1]<b[1])
    assert len(passes)==3 and passes[0]==passes[2]!=passes[1],(release,passes)


def check_reply(view,fire):
    """Keep the responding flame inside an 82-degree horizontal view at 21:9."""
    pitch,yaw=map(math.radians,view[4:6])
    assert view[6]>=1.5 and view[0].startswith('Step')
    for delta in ((0.,0.),(.28,0.),(-.28,0.),(0.,.28),(0.,-.28)):
        x,y,z=np.subtract(fire,view[1:4])-[*delta,1.68]
        across=math.cos(yaw)*y-math.sin(yaw)*x
        along=math.cos(yaw)*x+math.sin(yaw)*y
        for height in (z-.15,z+.15):
            depth=math.cos(pitch)*along+math.sin(pitch)*height
            above=math.cos(pitch)*height-math.sin(pitch)*along
            half=depth*math.tan(math.radians(41.))
            assert max(abs(across),abs(above)*21./9.)<half,view


def stops(parts):
    walks={}
    for key,waypoints in routes.charts().items():
        path=routes.expand(waypoints)
        row=read(sw.TESTS/(key+'.json'))['stops']
        assert len(path)==len(row) and row[0][7] and not any(r[7] for r in row[1:]),key
        assert len(set(r[0] for r in row))==len(row),key
        assert all(bool(r[8])==key.endswith('Dusk') for r in row),key
        assert np.allclose([r[1:4] for r in row],path,atol=.0001,rtol=0.),key
        if key in ('DaphneCircuit','DaphneDusk'):
            assert row[0][0]=='GatesClosed'
            crossings(row,parts['DaphneGrille'],1.08,'SealRaised')
            seal,=[r for r in row if r[0]=='SealRaised']
            assert np.allclose(seal[1:4],parts['DaphneSeal'][1:4]) and seal[6]>2.31
        elif key=='ApolloAnswer':
            crossings(row,parts['ApolloGrille'],1.48,'GateRaised')
            labels=[r[0] for r in row if not r[0].startswith('Step')]
            assert labels==['GatesClosed','Overlook','StrikeLow','StrikeMid','StrikeHigh',
                            'GateRaised','WestLanding']
            for r in row:
                if not r[0].startswith('Strike'):
                    continue
                tag='Apollo'+r[0][6:]
                dx,dy,dz=np.subtract(parts[tag][1:4],r[1:4])
                ang=math.radians(r[5])
                d=math.hypot(dx,dy)
                # Allow for the native walk stopping up to 28 cm short.
                assert d+.28<2.01 and abs(dz)<.40 and d>.28,tag
                assert (dx*math.cos(ang)+dy*math.sin(ang)-.28)/(d+.28)>.41,tag
            labels=[r[0] for r in row]
            released=row[labels.index('StrikeHigh')+1:labels.index('GateRaised')+1]
            assert sum(r[6] for r in released)>.43+1.24+2.45
        if not key.endswith('Dusk'):
            walks[key]=path
    return walks


def sample(stations,deep):
    lines=[]
    for a,b in zip(stations,stations[1:]):
        delta=np.subtract(b,a)
        length=np.linalg.norm(delta[:2])
        assert length>0.,(a,b)
        n=int(length/.047)+2 if deep else int(np.linalg.norm(delta)/.062)+2
        leg=np.linspace(a,b,n)
        if deep:
            side=.31*np.array([delta[1],-delta[0],0.])/length
            leg=np.stack((leg,leg+side,leg-side),axis=1)
        lines.append(leg)
    return np.concatenate(lines) if lines else np.asarray(stations)


def walk(probe,name,points,visual,worker=False):
    deep=name=='ApolloAnswer'
    samples=sample(points,deep)
    centre=samples[:,0,:] if deep else samples
    z=.389 if deep else .48
    down,floor=probe.cast(samples+[0.,0.,z],(0.,0.,-1.))
    up,ceiling=probe.cast(samples+[0.,0.,z],(0.,0.,1.))
    # Visible stair treads straddle a continuous walking ramp.
    tol=(.146 if visual else .03) if deep else (.205 if visual else .116)
    if worker:
        tol=.095
    error=np.abs(down-z)
    bad=(error>tol)|(up+z<1.77)
    if bad.any():
        raise AssertionError((name,'support',int(bad.sum()),samples[bad][0],
                              probe.names[floor[bad][0]],probe.names[ceiling[bad][0]]))
    levels=(.64,1.47) if worker else ((.355,.95,1.499) if deep else (.368,.964,1.445))
    angles=np.linspace(0.,2.*math.pi,18,endpoint=False)
    rays=np.c_[np.cos(angles),np.sin(angles),np.zeros_like(angles)]
    minimum=.52 if worker and not visual else .313
    margin=1.e6
    for level in levels:
        d,k=probe.cast((centre+[0.,0.,level])[:,None,:],rays[None,:,:])
        i,j=np.unravel_index(d.argmin(),d.shape)
        assert d[i,j]>minimum,(name,centre[i],probe.names[k[i,j]],level,d[i,j])
        margin=min(margin,float(d[i,j]))
    head=float(up.min()+z)
    return dict(floorSamples=down.size,gradeError=round(float(error.max()),4),
                minSide=round(margin,4),headroom=round(head,4) if head<1000. else None)


def roof(scene,folder,parts):
    # Isolate the buried masonry. The outdoor terrain could otherwise
    # conceal an accidental hole in a vault.
    shells=('FH_Apollo','FH_Hekate','FH_Reservoir','FH_SanctuaryFlights','FH_VaultedCourt',
            'FH_DaphnePassages','FH_SacredCourt','FH_Lower','FH_DaphneGuardians',
            'FH_VaultFinds','PalaceLamp')
    p=sight.Probe(True,manifest=scene,folder=folder,filter=lambda k,_:k.startswith(shells) and k!='FH_HekateFire')
    az,el=np.meshgrid(np.arange(180)*math.pi/90.,np.linspace(.077,math.pi/2,42))
    rays=np.stack([np.cos(az)*np.cos(el),np.sin(az)*np.cos(el),np.sin(el)],axis=-1)
    tested=0
    for eye in ((10,332,-7.8),(29.7,321,-11.6),(29.6,310,-16.26),(23,308,-16.26),
                (19,314,-16.26),(8.54,314,-16.26),(2.3,314,-16.26),(-12,314,-13.06)):
        _,idx=p.cast(eye,rays)
        escaped=idx<0
        if escaped.any():
            raise AssertionError(('open roof',eye,int(escaped.sum()),rays[escaped][0]))
        tested+=idx.size
    return tested,signals(p,parts)

def signals(probe,parts):
    """The parapet must not hide the clue. Test each note from its own bowl."""
    rows=read(sw.TESTS/'ApolloAnswer.json')['stops']
    lights=np.array([parts[k][1:4] for k in FIRES])+[0.,0.,.26]
    cues={'Overlook':[0,1,2],'StrikeLow':[0],'StrikeMid':[1],'StrikeHigh':[2]}
    count=0
    for i,r in enumerate(rows):
        if r[0].startswith('Strike'):
            check_reply(rows[i+1],lights[cues[r[0]][0]])
        if r[0] not in cues:
            continue
        centre=np.array(r[1:4])+[0.,0.,1.68]
        for dx,dy in ((0.,0.),(-.28,0.),(.28,0.),(0.,-.28),(0.,.28)):
            eye=centre+[dx,dy,0.]
            v=lights[cues[r[0]]]-eye
            distance=np.linalg.norm(v,axis=1)
            hit,idx=probe.cast(eye,v/distance[:,None])
            hidden=hit<distance
            assert not hidden.any(),(r[0],eye,probe.names[idx[hidden]])
            count+=distance.size
    assert count==30
    return count


def lighting(scene,charts):
    """Coverage of local attenuation spheres only. No exposure or occlusion model."""
    rows=[q for q in scene['lights'] if -84.<q[0]<42. and 298.<q[1]<371. and q[2]<-2.2]
    assert rows and all(q[5]>0 for q in rows)
    xyz=np.array([q[:3] for q in rows])
    radius=np.array([.01*q[5] for q in rows])
    result={}
    for name in ('DaphneStores','DaphneVaults','ApolloAnswer'):
        p=sample(charts[name],False)
        p=p[p[:,2]<-5.3]
        checks={}
        for level,height in (('feet',.16),('eye',1.65)):
            offsets=p[:,None,:]+[0.,0.,height]-xyz
            ratio=(np.linalg.norm(offsets,axis=2)/radius).min(axis=1)
            misses=int((ratio>=1.).sum())
            checks[level]=dict(samples=len(p),uncovered=misses,worstFraction=round(float(ratio.max()),4))
            assert not misses,(name,level,misses,p[ratio.argmax()])
        result[name]=checks
    return result


def daphne_openings(scene,folder):
    """Cast the lintel and both jambs onto the plane of each wall cut."""
    from palace_daphne import LEVEL
    from shapely.geometry import Polygon, box
    from shapely.ops import unary_union
    layouts={
        'FH_DaphneThreshold':[(6.,342.,2.553,3.072,1),(0.,342.,2.553,3.072,1),
            (-24.,337.,2.336,2.89,1),(-24.,342.,2.52,3.18,1),(-24.,347.,2.2,2.88,1)],
        'FH_DaphneOratories':[(-4.,339.,2.514,2.879,0),(-8.,335.,2.211,2.789,1),
            (-20.,331.,2.263,2.697,0),(-11.,331.,2.279,2.675,0)]}
    checked=0
    for key,openings in layouts.items():
        v,f=sight.read_mesh(key,folder)
        vertices=v['pos'][f[:,:3]].astype(float)
        materials=np.array(scene['meshes'][key]['materials'])[f[:,3]]
        for x,y,w,h,axis in openings:
            local=vertices-(x,y,LEVEL)
            backing='OldBrick' if x==-24. else 'DaphnePlaster'
            # Restrict the comparison to the reveal. Trim beyond it may
            # legitimately touch masonry on other sides of the wall.
            for a,t,uv,bounds in [(axis,s*w*.5,(1-axis,2),(-.4,0.,.4,h)) for s in (-1,1)]+[
                    (2,h,(axis,1-axis),(-w*.5,-.4,w*.5,.4))]:
                def face(material,plane):
                    use=(materials==material)&(np.abs(local[:,:,a]-plane)<.00004).all(axis=1)
                    triangles=local[use][:,:,uv]
                    return unary_union([Polygon(q) for q in triangles]).intersection(box(*bounds))
                wall=face(backing,t)
                marble=face('MarbleCut',t-math.copysign(.010,t))
                assert wall.area>.5 and marble.area>.5,(key,x,y,a,t,'missing reveal')
                overlap=wall.intersection(face('MarbleCut',t)).area
                assert overlap<.00001,(key,x,y,a,t,'shared marble and masonry',overlap)
                checked+=1
    return checked


def inspect(scene,activity,folder):
    parts=hardware(scene)
    charts=stops(parts)
    workers={r['task']:[v[:3] for v in r['points']] for r in activity['residents']
             if r['ward'] in cast.PAVING}
    assert len(workers)==27 and sum(len(path)>1 for path in workers.values())==12
    # Move copies, never the imported transforms. Dynamic gate collision is
    # created in C++ and is tested separately by the packaged walking checks.
    opened=dict(scene,actors=[list(a) for a in scene['actors']])
    for a in opened['actors']:
        a[3]+=TRAVEL.get(a[-1],0.)
    result=dict(actors=len(parts),routes=len(charts),workers=len(workers))
    result['daphneReveals']=daphne_openings(scene,folder)
    result['lightRanges']=lighting(scene,charts)
    for visible in (False,True):
        key='visual' if visible else 'collision'
        p=sight.Probe(visible,bounds=BOUNDS,manifest=opened,folder=folder)
        detail={name:walk(p,name,path,visible) for name,path in charts.items()}
        for task,points in workers.items():
            detail[task]=walk(p,task,points,visible,True)
        del p
        result[key]=detail
        print(key,len(detail),'paths and posts,',sum(d['floorSamples'] for d in detail.values()),'supports')
    result['sealedRays'],result['torchViews']=roof(opened,folder,parts)
    print('Sealed vault samples',result['sealedRays'])
    return result


def cameras(folder):
    base=read(folder/'PalaceFlight.json')['stops']
    east=read(folder/'UpperPalaceViews.json')['stops']
    assert base==palace_views.registered() and len(base)==8
    assert base[0][1:6]==base[-1][1:6] and not base[0][8] and base[-1][8]
    assert east==palace_views.shots()['stops'] and len(east)==40
    assert all(len(row)==10 and row[7] and 45<=row[9]<=100 for row in base+east)
    assert len({row[0] for row in base+east})==48 and sum(row[8] for row in east)==4
    return dict(court=len(base),palace=len(east))


def check():
    path=CAMPAIGN/'Scene'/'world.json'
    activity=CAMPAIGN/'Activity.json'
    inputs=(path,activity,CAMPAIGN/'UpperPalace.json',
            sw.TESTS/'PalaceFlight.json',sw.TESTS/'UpperPalaceViews.json')
    before={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in inputs}
    result=inspect(read(path),read(activity),path.parent)
    result['cameras']=cameras(sw.TESTS)
    result['terrain']=terrain(sw.ART/'Scene',path.parent)
    assert before=={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in inputs}
    sw.emit(CAMPAIGN/'PalaceChecks.json',dict(inputs=before,checks=result))


if __name__=='__main__':
    check()

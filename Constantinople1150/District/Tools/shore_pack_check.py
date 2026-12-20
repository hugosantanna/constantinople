"""Read-only check of the First Hill donkey export and actual native motion."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from hashlib import sha256
import json
import shutil
import struct
import subprocess
import numpy as np

TOOLS=Path(__file__).resolve().parent

HARNESS=r"""
#include "FishPackMotion.h"
#include <cstdio>
using namespace RegiaPack;
int main()
{
    Motion M;
    for(auto& R:M.Bind)
        if(std::scanf("%lf %lf %lf",&R.X,&R.Y,&R.Z)!=3)return 1;
    Frame F;
    V Hand;
    double Dt,Pitch,Roll,Load;
    while(std::scanf("%lf%lf%lf%lf%lf%lf%lf%lf%lf%lf%lf",&F.Feet.X,&F.Feet.Y,&F.Feet.Z,&F.Yaw,
                     &Hand.X,&Hand.Y,&Hand.Z,&Dt,&Pitch,&Roll,&Load)==11)
    {
        auto Ground=[&](V At)
        {
            At.Z=At.Y*Pitch+At.X*Roll;
            return Contact{At,V{-Roll,-Pitch,1.}.Normal()};
        };
        M.Solve(F,Hand,Load>0.,Dt,Ground);
        for(auto& J:M.Pose)
        {
            V P=J.P;
            Q A=J.Rotation;
            std::printf("%.11g %.11g %.11g %.11g %.11g %.11g %.11g %.11g\n",
                        P.X,P.Y,P.Z,A.Axis.X,A.Axis.Y,A.Axis.Z,A.W,J.Scale);
        }
    }
}
"""


def solve(ref,samples):
    """Compile the same pure C++ solver APassers uses. No engine required."""
    with TemporaryDirectory() as tmp:
        tmp=Path(tmp)
        source=tmp/'exercise.cpp'
        exe=tmp/'exercise.exe'
        source.write_text(HARNESS,encoding='ascii')
        inc=TOOLS.parent/'Source'/'Regia'
        cmd=shutil.which('g++') or shutil.which('clang++')
        if cmd:
            args=[cmd,'-std=c++17','-Wall','-Wextra','-Werror','-pedantic','-O2','-I',str(inc),str(source),'-o',str(exe)]
        elif shutil.which('cl'):
            args=['cl','/nologo','/std:c++17','/O2','/W4','/WX','/I'+str(inc),str(source),'/Fe:'+str(exe)]
        else:
            raise RuntimeError('Use a C++17 compiler to run this check')
        subprocess.run(args,check=True,cwd=tmp,timeout=60)
        data=np.concatenate([ref.ravel(),samples.ravel()])
        text=' '.join(map(str,data.tolist()))
        result=subprocess.run([str(exe)],input=text,text=True,capture_output=True,cwd=tmp,timeout=30,check=True)
    return np.fromstring(result.stdout,sep=' ').reshape(len(samples),len(ref),8)


def loop(count=300,dt=1/60,bend=0.,rise=.091,bank=-.061,loaded=True):
    t=np.arange(count)*dt
    dist=t*104.
    def track(s):
        a=s*bend
        x=(np.cos(a)-1)/bend if bend else np.zeros_like(a)
        y=np.sin(a)/bend if bend else s
        z=y*rise+x*bank
        return x,y,z,a
    x,y,z,a=track(dist)
    # A driver 2.2 metres ahead and an independently turning animal.
    u,v,w,h=track(dist+220)
    grip=np.column_stack((u+29.3*np.cos(h)-4.5*np.sin(h),
                          v+29.3*np.sin(h)+4.5*np.cos(h),w+102.1))
    return np.column_stack((x,y,z,a,grip,np.tile([dt,rise,bank,int(loaded)],(count,1))))


def world(samples,p):
    c=np.cos(samples[:,3])[:,None]
    s=np.sin(samples[:,3])[:,None]
    x,y,z=p.transpose(2,0,1)
    return np.stack((x*c-y*s,x*s+y*c,z),axis=2)+samples[:,None,:3]


def check_levels(path,record,names,ref):
    """Read each actual shipping LOD, including the protected ends of the lead."""
    import ensemble
    with path.open('rb') as file:
        file.seek(16+48*len(names))
        for level,counts in enumerate(record['lods']):
            nv,nf=struct.unpack('<ii',file.read(8))
            assert [nv,nf]==counts
            vertices=np.fromfile(file,ensemble.PERSON,nv)
            faces=np.fromfile(file,'<i4',4*nf).reshape(nf,4)
            assert set(faces[:,3])==set(range(len(record['materials'])))
            assert np.isfinite(vertices['corner']['normal']).all()
            primary=vertices['bones'][:,0]
            for j in range(names.index('Line00'),len(names)):
                ring=vertices[primary==j]['corner']['pos']
                assert len(ring)==8 and np.allclose(ring.mean(axis=0)*100,ref[j],atol=.0001)
            assert all(np.count_nonzero(primary==names.index(k))>=3 for k in ('Saddle','PackCatch','Poll'))
            if level:
                continue
            catch=vertices[primary==names.index('PackCatch')]
            assert (catch['weights'][:,0]==255).all() and len(catch)>1000
            x,y,z=(catch['corner']['pos']*100).T
            # The wicker tapers and the visible fish clear the inside of
            # both rims. Check the flanks as well as the forked tail tips.
            rx=np.interp(z,[73,101,103],[11,13.5,13.8])
            ry=np.interp(z,[73,101,103],[16.4,19.8,20])
            envelope=np.hypot((np.abs(x)-41)/rx,(y+5)/ry)
            assert np.all(envelope[z<104]<1.),envelope[z<104].max()
            for side in (-1,1):
                height=z[x*side>0.]
                assert 73<=height.min()<74 and 105<height.max()<111
            body=vertices[primary<names.index('Line00')]['corner']['pos']
            assert np.max(np.abs(body[:,0]))<.6 and body[:,2].max()<1.68
            assert np.ptp(body[:,1])<2.25 and body[:,2].min()>=-.00001
        assert not file.read(1)


def gait(names,ref,v,samples):
    """Exercise heel plants, the skinned lead, gait order and the unloading."""
    from scipy.spatial.transform import Rotation
    import squarecheck as sq
    pose=solve(ref,samples)
    centres=world(samples,pose[:,:,:3])
    assert np.isfinite(pose).all()
    assert np.max(np.abs(np.linalg.norm(pose[:,:,3:7],axis=-1)-1))<1.e-7
    rotations=Rotation.from_quat(pose[:,:,3:7].reshape(-1,4)).as_matrix().reshape(*pose.shape[:2],3,3)
    r=rotations*pose[:,:,7,None,None]
    def vertices(ids):
        local=sq.skin(v[ids],ref*.01,r,pose[:,:,:3]*.01)*100.
        return world(samples,local)
    def ground(points):
        return points[:,:,2]-points[:,:,1]*samples[:,8,None]-points[:,:,0]*samples[:,9,None]
    end=names.index('Line16')
    tip=vertices(v['bones'][:,0]==end).mean(axis=1)
    error=np.linalg.norm(tip-samples[:,4:7],axis=-1)
    assert error.max()<.001,error.max()
    assert ground(centres[:,end-16:end+1]).min()>65.
    poll=names.index('Poll')
    start=pose[:,poll,:3]+rotations[:,poll]@(ref[end-16]-ref[poll])
    assert np.max(abs(start-pose[:,end-16,:3]))<.00001
    saddle=names.index('Saddle')
    cargo=names.index('PackCatch')
    assert np.array_equal(pose[:,saddle,:7],pose[:,cargo,:7])
    assert np.all(pose[:,saddle,7]==1.)
    assert np.all(pose[:,cargo,7]==np.where(samples[:,-1]>0,1.,.0001))
    soles=[names.index(k+'4') for k in ('LH','LF','RH','RF')]
    for first,last in [soles[:2],soles[2:]]:
        distance=np.linalg.norm(centres[:,first]-centres[:,last],axis=-1)
        assert distance.min()>11.5,distance.min()
    clear=ground(centres[:,soles])
    assert np.min(clear)>-.00001 and np.max(clear)<11.1
    contacts=np.abs(clear)<1.e-6
    assert contacts.sum(1).min()>=2
    # Allow the acceleration into the first stride. On a continuous turn
    # a grounded hoof must still stay put in world coordinates.
    start=round(1/samples[0,7])
    order=np.nonzero((~contacts[start:-1])&contacts[start+1:])[1]
    assert set(order)=={0,1,2,3} and np.all(np.diff(order)%4==1),order
    worst=0.
    for k,j in enumerate(soles):
        neutral=np.linalg.norm(np.diff(ref[j-4:j+1],axis=0),axis=-1)
        lengths=np.linalg.norm(np.diff(centres[:,j-4:j+1],axis=1),axis=-1)
        assert np.max(np.abs(lengths-neutral))<.0001
        fixed=contacts[start:-1,k]&contacts[start+1:,k]
        slip=np.linalg.norm(np.diff(centres[start:,j],axis=0),axis=-1)[fixed]
        worst=max(worst,float(slip.max()))
        # Test the bottom of the actual shoe on the oblique plane. It
        # should lie flat, with the hoof centre alone insufficient evidence.
        sole=(v['bones'][:,0]==j)&(v['corner']['xyz'][:,2]<.0001)
        bottom=ground(vertices(sole))
        assert np.min(bottom)>-.001 and np.abs(bottom[contacts[:,k]]).max()<.001
    assert worst<.001,worst
    return dict(frames=len(samples),supports=int(contacts.sum(1).min()),
                slipMm=round(10*worst,6),gripMm=round(10*float(error.max()),6))


def departure(names,ref):
    """Brake mid-step, wait for the delivery, unload and walk on again."""
    path=loop(238,bend=1/180)
    samples=np.vstack((np.repeat(path[:1],40,axis=0),path[:100],
                       np.repeat(path[99:100],91,axis=0),path[100:],
                       np.repeat(path[-1:],75,axis=0)))
    samples[204:,-1]=0
    pose=solve(ref,samples)
    feet=[names.index(k+'4') for k in ('LH','LF','RH','RF')]
    centres=world(samples,pose[:,feet,:3])
    clear=centres[:,:,2]-centres[:,:,1]*samples[:,8,None]-centres[:,:,0]*samples[:,9,None]
    support=np.abs(clear)<1.e-6
    assert support.sum(1).min()>=2
    fixed=support[1:]&support[:-1]
    displacement=np.linalg.norm(np.diff(centres,axis=0),axis=-1)[fixed]
    assert displacement.max()<.001,displacement.max()
    assert np.allclose(pose[203,feet,:2],ref[feet,:2])
    assert np.allclose(pose[-1,feet,:2],ref[feet,:2])
    # During the stop the carrier releases his fish and the animal breathes.
    assert pose[203,names.index('PackCatch'),7]==1. and pose[204,names.index('PackCatch'),7]<.001
    for key in ('Poll','EarL','EarR','TailEnd'):
        assert np.ptp(pose[180:230,names.index(key),3:7],axis=0).max()>.001
    return dict(frames=len(samples),slipMm=round(float(displacement.max())*10,6))


def campaign(folder,regenerate=False):
    import laneaudit
    import shore_pack as pack
    import shore_pack_art as art
    import shore_fishing_check
    import squarecheck as sq
    import stonework as sw
    shore_fishing_check.importer_paths()
    assert pack.install({})==dict(enabled=False)
    no_trip={'fishing':{'models':{'FH_FishCarrier':12}}}
    assert pack.install(no_trip)==dict(enabled=False) and len(no_trip)==1
    scene=json.loads((folder/'world.json').read_bytes())
    if 'FH_FishDriver' not in scene.get('fishing',{}).get('models',{}):
        before=json.dumps(scene)
        assert pack.install(scene)==dict(enabled=False)
        assert before==json.dumps(scene)
        assert all(m['key']!=pack.KEY for m in scene.get('people',[]))
        return dict(enabled=False)
    info=scene['pack']
    assert info['enabled'] and info['driver']==scene['fishing']['models']['FH_FishDriver']
    assert info['model']+1==scene['fishing']['firstHousehold']
    rec=scene['people'][info['model']]
    assert rec['key']==pack.KEY and info['hash']==rec['hash']
    assert all(scene['materials'][m]['person'] for m in rec['materials'])
    if regenerate:
        with TemporaryDirectory() as tmp,patch.dict(sw.surfaces,scene['materials']):
            copy,track=pack.library(Path(tmp))
            assert copy==rec and track in (folder/scene['motions']).read_bytes()
            for key in rec['materials']:
                assert scene['materials'][key]==json.loads(json.dumps(sw.surfaces[key])),key
    visit_bytes=(folder/'Visits.regiapath').read_bytes()
    assert sha256(visit_bytes).hexdigest()==scene['fishing']['visitsSha256']
    residents=laneaudit.decode(visit_bytes)
    assert all(r['model']!=info['model'] for r in residents)
    assert any(r['model']==info['driver'] for r in residents)
    households=sorted(r['model'] for r in residents if 'marks' in r)
    assert households==list(range(info['model']+1,len(scene['people'])))
    with patch.multiple(sq,SCENE=folder,SEATED=(),PLAYERS=(pack.KEY,'FH_FishDriver')):
        names,parents,ref,v=sq.model_data(rec)
        clips=sq.motion(scene)
        driver=scene['people'][info['driver']]
        grip=shore_fishing_check.contact(driver,clips[driver['key']])
    assert names==list(art.anchors()) and parents==[-1]+[0]*(len(names)-1)
    ref*=100
    assert np.allclose(ref,list(art.anchors().values()),atol=.0001)
    for clip in clips[pack.KEY]:
        assert np.allclose(clip[:,:,4:],ref) and (clip[:,:,3]==1).all()
    check_levels(folder/(pack.KEY+'.person'),rec,names,ref)
    report={}
    for hz,turn in ((60,0),(60,1/180),(60,-1/180),(30,1/180),(18,-1/180),(10,1/180)):
        samples=loop(5*hz,1/hz,turn)
        samples[3*hz:,-1]=0.
        info_key=f'{hz}Hz {turn:.5f}/cm'
        report[info_key]=gait(names,ref,v,samples)
    return dict(enabled=True,model=rec['key'],detail=rec['lods'],households=len(households),
                driver=grip,gait=report,stops=departure(names,ref))


if __name__=='__main__':
    import argparse
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('--folder',type=Path,default=TOOLS.parent/'Checks'/'Campaign'/'Scene')
    args.add_argument('--regenerate',action='store_true',help='Compare a fresh temporary export to the imported source')
    cli=args.parse_args()
    print(json.dumps(campaign(cli.folder,cli.regenerate),indent=2))

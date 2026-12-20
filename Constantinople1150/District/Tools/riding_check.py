"""Check the actual rider, reins and moving hoof contacts in the First Hill bake."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import json
import numpy as np
from scipy.spatial.transform import Rotation

import riding
import riding_art as art
import rider_pose as rider
import shore_pack
import shore_pack_check as solver
import squarecheck as sq
import stonework as sw


def check_pose(source):
    from bakers import axis
    rig=rider.Traveller(source/'Wayfarer.person')
    worst=0.
    for side in (1,-1):
        for time in np.linspace(0,1,61):
            p=rider.pose(rig,side,time)
            assert np.isfinite(p.J).all()
            if time<1:
                continue
            for s,g in rider.LR:
                hand='hand'+s
                across=g*(rig.joint('pinky_01'+s)-rig.joint('index_01'+s))
                met=rig.joint('middle_01'+s)-rig.joint(hand)
                rest=axis(met,np.cross(across,met))
                palm=p.pos(hand)+p.R[rig.b[hand]]@rest@np.array([0.,.063,-.019])*rig.k
                for actual,goal in [(palm,art.GRIP),(p.pos('foot'+s),art.BOOT)]:
                    worst=max(worst,float(np.linalg.norm(actual*100.-np.array(goal)*[g,1,1])))
    assert worst<.01,worst
    return round(worst*10,5)


def exercise(names,ref,v):
    # Use the native contact solver and both branches of the bridle. Move in
    # centimetres per second. Match the actual blend from a walk to a trot.
    harness=solver.HARNESS.replace('FishPackMotion.h','RidingMotion.h').replace(
        'M.Solve(F,Hand,Load>0.,Dt,Ground);',
        'M.Trot=Load;M.Solve(F,Hand,false,Dt,Ground);Riding R;R.Hands=1.;R.Reins(M);')
    stats=[]
    for speed,bend,hz in [(165.,0.,60),(324.,-.00135,30),(519.,.00057,60),(519.,0.,30)]:
        samples=solver.loop(hz*5,speed/104./hz,bend,rise=.119,bank=-.037)
        samples[:,7]=1./hz
        samples[:,-1]=np.clip((speed-188.)/130.,0.,1.)
        with patch.object(solver,'HARNESS',harness):
            pose=solver.solve(ref,samples)
        assert np.isfinite(pose).all()
        assert np.max(np.abs(np.linalg.norm(pose[:,:,3:7],axis=-1)-1.))<1.e-7
        rot=Rotation.from_quat(pose[:,:,3:7].reshape(-1,4)).as_matrix().reshape(*pose.shape[:2],3,3)
        for line,joint in [(0,'Poll'),(16,'Poll'),(7,'Saddle'),(9,'Saddle')]:
            i=names.index('Line%02d'%line)
            j=names.index(joint)
            tip=pose[:,j,:3]+rot[:,j]@(ref[i]-ref[j])
            assert np.max(np.abs(tip-pose[:,i,:3]))<.00001
        centres=solver.world(samples,pose[:,:,:3])
        def ground(p):
            return p[:,:,2]-p[:,:,1]*samples[:,8,None]-p[:,:,0]*samples[:,9,None]
        slip=0.
        contacts=[]
        for code in ('LH','LF','RH','RF'):
            j=names.index(code+'4')
            neutral=np.linalg.norm(np.diff(ref[j-4:j+1],axis=0),axis=-1)
            lengths=np.linalg.norm(np.diff(centres[:,j-4:j+1],axis=1),axis=-1)
            assert np.max(np.abs(lengths-neutral))<.0001
            # Check the skin at the underside of the shoe, not just its pivot.
            sole=(v['bones'][:,0]==j)&(v['corner']['xyz'][:,2]<.0001)
            vertices=sq.skin(v[sole],ref*.01,rot,pose[:,:,:3]*.01)*100.
            bottom=ground(solver.world(samples,vertices))
            contact=np.abs(ground(centres[:,j:j+1])[:,0])<1.e-6
            assert np.min(bottom)>-.001 and np.abs(bottom[contact]).max()<.001,(code,np.min(bottom))
            contacts.append(contact)
            plant=contact[hz:-1]&contact[hz+1:]
            delta=np.linalg.norm(np.diff(centres[hz:,j],axis=0),axis=-1)
            slip=max(slip,float(delta[plant].max()))
        hits=np.array(contacts).T[hz:]
        assert np.all(hits.any(0)) and not np.any(hits.all(0))
        if speed>=324.:
            assert np.array_equal(hits[:,0],hits[:,3]) and np.array_equal(hits[:,1],hits[:,2])
        assert slip<.001,(speed,bend,slip)
        stats.append(dict(speed=speed,hz=hz,frames=len(samples),slipMm=round(10.*slip,6)))
    return stats


def check_model(folder,rec):
    with patch.object(sq,'SCENE',folder):
        names,parents,ref,v=sq.model_data(rec)
    ref*=100.
    assert len(names)==49 and parents==[-1]+[0]*48
    assert names==list(art.model().bind) and rec['key']==art.KEY
    assert not np.any(v['bones'][:,0]==names.index('PackCatch'))
    return exercise(names,ref,v)


def check(folder,source):
    scene=json.loads((folder/'world.json').read_bytes())
    info=scene['riding']
    assert info['enabled'] and info['key']==art.KEY
    assert info['model']+1==scene['pack']['model']
    rec=scene['people'][info['model']]
    assert rec['key']==art.KEY and info['hash']==rec['hash']
    assert info['file']==riding.FILE and 230.<info['approach']<280. and 850.<info['trial']<940.
    raw=(folder/info['file']).read_bytes()
    data,meta=riding.bake(scene,source)
    assert raw==data and sw.digest(raw)==info['sha256']
    with TemporaryDirectory() as tmp,patch.dict(sw.surfaces,scene['materials']):
        copy,track=shore_pack.library(Path(tmp),compose=art.model,name=art.KEY)
        assert copy==rec and track in (folder/scene['motions']).read_bytes()
    return dict(**meta,seatedMm=check_pose(source),motion=check_model(folder,rec))


if __name__=='__main__':
    import argparse
    root=Path(__file__).resolve().parents[1]
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--scene',type=Path,default=root/'Checks'/'Campaign'/'Scene')
    args=p.parse_args()
    print(json.dumps(check(args.scene,root/'Art'/'Scene'),indent=2))

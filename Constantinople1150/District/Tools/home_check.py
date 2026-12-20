"""Check the generated household, actor jobs, stairs, door and round trip."""
import json
import struct

import numpy as np

from campaign import DEST
from campaign_life import sample
from mangana_home import CENTRE, FOOT, LANDING, UP, STAIR_Y
from mason import Frame
from sight import Probe
import stonework as sw


def work(scene,home):
    # Check the bytes Unreal reads. A handoff with a different phase or
    # scale still looks plausible in a still, but the two hands miss in play.
    blob=(DEST/'Visits.regiapath').read_bytes()
    tag,total=struct.unpack_from('<2i',blob)
    assert tag==115081 and total==scene['population']
    i=8
    people={}
    for j in range(total):
        model,task,day,count,yaw,pace,phase,stride,scale,delay,width=struct.unpack_from('<4i7f',blob,i)
        for rec in home['friends']:
            if model!=rec['model']:
                continue
            point=np.array(struct.unpack_from('<3f',blob,i+44))*.01
            if np.linalg.norm(point-rec['at'])>.001:
                continue
            key=scene['people'][model]['key']
            assert key==rec['key'] and key not in people
            assert (task,day,count,pace,stride,scale,delay,width)==(2,0,1,1.,0.,1.,0.,0.)
            assert abs(yaw-rec['heading'])<.001 and abs(phase-rec['phase'])<.00001
            people[key]=point
        i+=44+20*count
    assert set(people)=={'BreadSeller','BreadBuyer','Kneader'}
    assert abs(np.linalg.norm(people['BreadBuyer']-people['BreadSeller'])-1.178)<.001
    return people


def check():
    world=json.loads((DEST/'world.json').read_bytes())
    home=json.loads((DEST.parent/'ManganaHome.json').read_bytes())
    assert home['id']=='ManganaHome'
    assert np.linalg.norm(np.subtract(home['floor'][:2],CENTRE))<.001
    people=work(world,home)
    names=('FH_ManganaHome','FH_ManganaHomeBody','FH_ManganaFittings')
    for name in names:
        assert sum(a[0]==name for a in world['actors'])==1
        assert world['meshes'][name]['collision']==name.endswith('Body')
    assert not any(a[0].startswith(('FH_House','FH_Joinery')) and
                   np.linalg.norm(np.subtract(a[1:3],CENTRE))<.1 for a in world['actors'])
    view=Probe(False,manifest=world,folder=DEST)
    for test in ('HomeWalk','HomeDusk'):
        steps=json.loads((sw.TESTS/(test+'.json')).read_bytes())['stops']
        assert all(row[7]==(i==0) and row[8]==(test=='HomeDusk') for i,row in enumerate(steps))
        path=np.array([row[1:4] for row in steps])
        assert np.allclose(path[0],home['spawn']) and np.allclose(path,path[::-1])
        assert np.allclose(path[len(path)//2],(224.,-123.76,-12.42))
    pts=sample(path,.067)
    down,idx=view.cast(pts+[0.,0.,.611],[0.,0.,-1.])
    err=np.abs(down-.611)
    k=err.argmax()
    assert err[k]<.124,(pts[k],view.names[idx[k]],err[k])
    room=np.array(home['floor'])
    f=Frame(None,*room,home['yaw'])
    # Sweep the central 80 cm of the stair, including both ends.
    stairs=np.array([f.pt(FOOT+(LANDING-FOOT)*u,STAIR_Y+v,UP*u)
                     for u in np.linspace(.005,.995,91) for v in (-.4,0.,.4)])
    down,idx=view.cast(stairs+[0.,0.,.33],[0.,0.,-1.])
    assert abs(down-.33).max()<.003 and (view.names[idx]==names[1]).all()
    up,idx=view.cast(np.vstack((pts,stairs))+[0,0,.201],[0.,0.,1.])
    assert up.min()>1.77,(up.min(),view.names[idx[up.argmin()]])
    angles=np.arange(28)*np.pi/14
    dirs=np.c_[np.cos(angles),np.sin(angles),np.zeros_like(angles)]
    gaps=[]
    for h in (.431,1.1,1.616):
        rays,idx=view.cast((pts+[0.,0.,h])[:,None,:],dirs[None,:,:])
        k,s=np.unravel_index(rays.argmin(),rays.shape)
        assert rays.min()>.345,(pts[k],view.names[idx[k,s]],h,rays.min())
        gaps.append(round(float(rays.min()),3))
    feet=np.array(list(people.values()))
    down,idx=view.cast(feet+[0,0,.2],[0.,0.,-1.])
    assert abs(down-.196).max()<.002 and (view.names[idx]==names[1]).all()
    for x,y,h in [(.187,.669,.872),(-1.56,.723,.828)]:
        d,idx=view.cast(f.pt(x,y,1.5),(0.,0.,-1.))
        assert abs(float(d)+h-1.5)<.002
    report=dict(stops=len(path),samples=len(pts),stairs=len(stairs),clearance=gaps,
                minOverhead=round(float(up.min()+.201),3),maxGradeError=round(float(err.max()),3),
                distance=round(float(np.linalg.norm(np.diff(path,axis=0),axis=1).sum()),2),
                friends=list(people))
    print('Vines Lane',report)
    sw.emit(DEST.parent/'HomeCheck.json',report)


if __name__=='__main__':
    check()

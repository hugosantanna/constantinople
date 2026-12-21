"""Check the sightline over the south-west bronze doors in the baked district.

Cast against all visible architectural instances along the visitor's ray,
including hinges, hanging lamps and trim. Test the painted field separately
from the blue letters, which are cut directly into the same sheet.
"""
import json
import numpy as np
from stonework import DATA,TESTS
from inlaycheck import mesh
from sight import Probe

def run():
    world=json.loads((DATA/'world.json').read_text('utf8'))
    _,field=mesh('SouthPorch','Panel_Vestibule',world['meshes']['SouthPorch'])
    _,heads=mesh('SouthPorch','Panel_Emperors',world['meshes']['SouthPorch'])
    tri=np.concatenate((field,heads))
    xyz=tri['pos'].astype('f8')
    target=xyz.mean(axis=1)
    weight=np.linalg.norm(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]),axis=1)
    ink=tri['detail'][:,0,1]==-1.
    art=(tri['rgba'][:,:,3].mean(1)>185)&(tri['detail'][:,0,1]>=0.)
    shoes=art&(target[:,2]<6.69)
    groups={'figures':art,'feet':shoes,'titles':ink,
            'donors':np.arange(len(tri))>=len(field)}
    for name,group in groups.items():
        assert weight[group].sum()>0,name
    stops=json.loads((TESTS/'Offerings.json').read_text('utf8'))['stops']
    cameras={s[0]:np.array(s[1:4])+[0.,0.,1.70] for s in stops}
    assert len(cameras)==len(stops) and {'Donors','FromTheDoor','OffCentre','Threshold','Lamp'}<=cameras.keys()
    eyes=np.array(list(cameras.values()))
    assert np.allclose(eyes[:,2],1.70)
    bounds=np.vstack((eyes,xyz.reshape(-1,3)))
    probe=Probe(bounds=(bounds.min(0)-.1,bounds.max(0)+.1),manifest=world)
    for stop in ('Donors','FromTheDoor','Threshold','OffCentre'):
        eye=cameras[stop]
        dist,hit=probe.cast(eye,target-eye)
        seen=abs(dist-1.)<1.e-4
        report=[]
        for name,group in groups.items():
            fraction=weight[group&seen].sum()/weight[group].sum()
            # The outer edge of the open bronze leaf masks a few letters
            # only at the oblique view. No obstruction is expected ahead.
            limit=.96 if stop=='OffCentre' and name=='titles' else .9999
            blockers=set(probe.names[hit[group&~seen]])
            assert fraction>=limit and not blockers-{'MetalworkBeautifulDoor'},(stop,name,fraction,blockers)
            report.append(f'{name} {fraction:.2%}')
        print(stop,' '.join(report),len(target),'triangle centres')

if __name__=='__main__':run()

"""Check the Waterfront turn into Regia space against the exported rest rig and samples."""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation


def driver(name):
    if name.endswith(('_l','_r')):
        return name[:-1]+('l' if name[-1]=='r' else 'r')
    if name.startswith('fold_'):
        return 'fold_'+str(-int(name[5:])%8)
    return name


def check(handoff):
    # Handoff centres already include the FBX Y conversion. Regia's pose
    # looks down +Y so the child needs a half turn in component space.
    meta=json.loads(handoff.read_text('utf8'))
    work=handoff.parents[1]/'Inputs'
    if not work.exists():  # Historical studies saved these at the work root.
        work=handoff.parents[2]
    names=json.loads((work/'body.json').read_text('utf8'))['bones']
    index=np.array([names.index(driver(name)) for name in names])
    if len(names)!=65 or set(names)!=set(meta['joints_cm']):
        raise ValueError('The imported and fitted joint sets differ')
    np.testing.assert_array_equal(index[index],np.arange(len(names)))
    turn=np.diag([-1.,-1.,1.])
    bind=np.array([meta['joints_cm'][name] for name in names])@turn
    driven=[i for i,name in enumerate(names) if not name.startswith(('globe_','lid_'))]
    with np.load(work/'body.npz') as data:
        # Orbital bones follow the new face. Body joints must still coincide.
        np.testing.assert_allclose(bind[driven],data['heads'][index[driven]]*100.,atol=.001)
        cloth=data['Homespun_v']
        sections=data['Homespun_bones']
        weights=data['Homespun_weights']
        for k in range(8):
            influence=(weights*(sections==names.index('fold_'+str(k)))).sum(1)
            x,y,_=np.average(cloth,axis=0,weights=influence)
            angle=int(driver('fold_'+str(k))[5:])*np.pi/4.
            if -x*np.sin(angle)+y*np.cos(angle)<.12:
                raise ValueError(f'Hem control {k} changed sector')
        boots=data['Cobbler_v'][:,2]<.242
        vertices=data['Cobbler_v'][boots]*[100.,-100.,100.]
        joints=data['Cobbler_bones'][boots]
        weight=data['Cobbler_weights'][boots]/255.
        np.testing.assert_allclose(weight.sum(1),1.)
        parents=data['parents']
        if np.any(parents>=np.arange(len(names))):
            raise ValueError('Expected the driver parent before each child')
        floor=[]
        for sample in data['poses']:
            rotation=Rotation.from_quat(sample[:,:4]).as_matrix()
            position=sample[:,4:].astype(float)
            for i,parent in enumerate(parents):
                if parent>=0:
                    position[i]=rotation[parent]@position[i]+position[parent]
                    rotation[i]=rotation[parent]@rotation[i]
            # Conjugate the pose like UWaterfrontSkin. Check the resulting
            # world axes and weighted soles rather than using ankle height.
            quats=Rotation.from_matrix(rotation[index]).as_quat()*[-1.,-1.,1.,1.]
            target=Rotation.from_quat(quats).as_matrix()
            np.testing.assert_allclose(turn@target@turn,rotation[index],atol=1.e-5)
            offset=vertices[:,None,:]-bind[joints]@turn
            points=position[index[joints]]@turn+np.einsum('nikl,nil->nik',target[joints],offset)
            floor.append((points[:,:,2]*weight).sum(1).min())
    if not floor or not np.isfinite(floor).all() or max(map(abs,floor))>.25:
        raise ValueError('The lowest weighted sole is over 2.5 mm from the ground plane')
    print(f'PASS {len(names)} joints, 8 hem controls, {len(floor)} samples, '
          f'sole contact {min(floor):.3f} to {max(floor):.3f} cm')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('handoff',type=Path,help='Checks/Waterfront/<scene>/Unreal/handoff.json')
    check(parser.parse_args().handoff.resolve())

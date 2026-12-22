"""Read checked pose batches for both the Blender and district Python tests."""
import numpy as np


def samples(info,data,extra=None):
    motion=[(t['name'],i) for t in info['tracks'] for i in range(t['count'])]
    poses=data['poses']
    label='source'
    if extra:
        with np.load(extra) as file:
            batches={k:file[k] for k in file.files}
        if not batches or any(len(q)==0 for q in batches.values()):
            raise ValueError('Empty motion file')
        motion=[(k,i) for k,q in batches.items() for i in range(len(q))]
        poses=np.concatenate(list(batches.values()))
        label=extra.stem
    if poses.shape!=(len(motion),len(info['bones']),7) or not len(poses) or not np.isfinite(poses).all():
        raise ValueError('Pose or bone counts do not match')
    np.testing.assert_allclose(np.linalg.norm(poses[:,:,:4],axis=2),1,atol=1e-4)
    return motion,poses,label

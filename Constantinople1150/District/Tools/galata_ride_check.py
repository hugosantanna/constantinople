"""Check the rider, reins, leg lengths, contacts and the actual Galata export."""
import argparse
from pathlib import Path
from unittest.mock import patch
import json
import numpy as np
from scipy.spatial.transform import Rotation

from bakers import axis
import galata_ride as ride
from galata_walk import sha
import riding_check
import shore_pack_check as solver
import squarecheck as sq


def check_fit(source):
    # All four contacts are keyed in the horse's local frame before
    # applying the saddle motion. Verify by forward kinematics.
    rig = ride.pose.Traveller(source / 'Wayfarer.person')
    worst = 0.
    for side in (1, -1):
        p = ride.pose.pose(rig, side, 1., ride.FIT)
        for suffix, sign in ride.pose.LR:
            hand = 'hand' + suffix
            across = sign*(rig.joint('pinky_01'+suffix) - rig.joint('index_01'+suffix))
            met = rig.joint('middle_01'+suffix) - rig.joint(hand)
            rest = axis(met, np.cross(across, met))
            palm = p.pos(hand) + p.R[rig.b[hand]] @ rest @ np.array([0., .063, -.019])*rig.k
            for actual, goal in ((palm, ride.PALM), (p.pos('foot'+suffix), ride.IRON),
                                 (p.pos('pelvis'), ride.SEAT)):
                worst = max(worst, float(np.linalg.norm(actual - np.array(goal)*[sign, 1., 1.])))
        # At the crossover the boot must be above the croup.
        far = '_r' if side > 0 else '_l'
        peak = ride.pose.pose(rig, side, .70, ride.FIT).pos('foot'+far)
        assert peak[2] > 1.63, peak
    assert worst < .0001, worst
    print('Seat, palms and boot targets, max error in mm', round(worst*1000., 4))
    print('First Hill original fit, max error in mm', riding_check.check_pose(source))


def motion(folder, horse):
    with patch.object(sq, 'SCENE', folder):
        names, parent, rest, vertices = sq.model_data(horse)
    rest *= 100.
    assert len(names) == 49 and parent == [-1]+[0]*48 and horse['key'] == ride.KEY
    assert len(horse['lods']) == 4 and len(vertices) == horse['lods'][0][0]
    assert all(0 < n[0] and 0 < n[1] for n in horse['lods'])
    assert rest[names.index('Poll'), 2] > 162.
    assert abs(rest[names.index('Line07'), 2] - 188.) < .1
    code = solver.HARNESS.replace('FishPackMotion.h', 'RidingMotion.h').replace(
        'M.Solve(F,Hand,Load>0.,Dt,Ground);',
        'M.bHorse=true; M.Trot=Unit((Load-208.)/148.); M.Canter=Unit((Load-475.)/188.); '
        'M.Solve(F,Hand,false,Dt,Ground); Riding R; R.Hands=1.; R.Reins(M);')
    for speed, bend, freq in ((164., .001, 30), (367., -.00045, 60), (718., .0001, 30)):
        samples = solver.loop(freq*5, speed/104./freq, bend, rise=.109, bank=-.036)
        samples[:, 7] = 1./freq
        samples[:, -1] = speed
        with patch.object(solver, 'HARNESS', code):
            pose = solver.solve(rest, samples)
        assert np.isfinite(pose).all()
        assert np.max(abs(np.linalg.norm(pose[:, :, 3:7], axis=-1)-1)) < 1.e-6
        rot = Rotation.from_quat(pose[:, :, 3:7].reshape(-1, 4)).as_matrix().reshape(*pose.shape[:2], 3, 3)
        for line, joint in ((0, 'Poll'), (16, 'Poll'), (7, 'Saddle'), (9, 'Saddle')):
            i = names.index('Line%02d' % line)
            j = names.index(joint)
            tip = pose[:, j, :3] + rot[:, j] @ (rest[i]-rest[j])
            assert np.max(abs(tip - pose[:, i, :3])) < .001
        centres = solver.world(samples, pose[:, :, :3])
        longest = 0.
        counts = []
        for prefix in ('LH', 'LF', 'RH', 'RF'):
            j = names.index(prefix+'4')
            lengths = np.linalg.norm(np.diff(centres[:, j-4:j+1], axis=1), axis=-1)
            assert np.max(abs(lengths - np.linalg.norm(np.diff(rest[j-4:j+1], axis=0), axis=-1))) < .001
            foot = centres[:, j, :]
            lift = foot[:, 2] - foot[:, 1]*samples[:, 8] - foot[:, 0]*samples[:, 9]
            touch = abs(lift) < .0001
            held = touch[:-1] & touch[1:]
            held[:freq] = False
            assert lift.min() > -.001 and lift.max() > 6. and held.any()
            longest = max(longest, np.max(np.linalg.norm(np.diff(foot, axis=0)[held], axis=1)))
            count = np.count_nonzero(touch[1:] & ~touch[:-1])
            assert count >= 4
            counts.append(count)
        print('cm/s', speed, 'hoof strikes', counts, 'worst planted slip cm', round(longest, 4))
        assert longest < .2, (speed, longest)


def check(root):
    folder = root / 'Checks/GalataWalk/Scene'
    world = json.loads((folder / 'world.json').read_bytes())
    riding = world['riding']
    check_fit(root / 'Art/Scene')
    binary, fit = ride.bake(root, world['start'])
    assert binary == (folder / ride.FILE).read_bytes()
    assert sha(folder / ride.FILE) == riding['sha256']
    assert sha(folder / (ride.KEY + '.person')) == riding['model_sha256']
    assert 1350 < fit['length'] < 1380 and 670 < fit['station'] < 695
    assert all(r['key'] != ride.KEY for r in world['people'])
    motion(folder, riding['horse'])
    print('PASS Galata horse', fit)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    check(parser.parse_args().root.resolve())

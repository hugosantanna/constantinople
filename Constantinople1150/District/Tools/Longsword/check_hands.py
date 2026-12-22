"""Bound closed-finger clearance on both player cages, in millimetres.

Run from District after changing either body, YardPose or the Regia grip.
This checks source weights and the leather envelope, before subdivision,
dynamic wrist motion and rendering. Inspect those in the game too.
"""
from pathlib import Path
import re
import sys

import numpy as np
from scipy.spatial.transform import Rotation

from shape import grip, guard, sockets, wheel

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS / 'Waterfront'))
sys.path.insert(0, str(TOOLS))
import motion
import visitor
from form import anatomy
from check_driver import driver as driver_joint
from tailoring import influences


def rotations():
    """Read first-player contact and curl constants from the live solver."""
    text = (TOOLS.parent / 'Source/Regia/YardPose.cpp').read_text('utf-8')
    hand = text.split('static const double HandPose[2][15][4]={', 1)[1].split('};', 1)[0]
    contact = text.split('FTransform Contact(bool Left)const', 1)[1]
    small = contact.split('return FTransform(FQuat(')[2].split('}')[0]

    def numbers(block):
        return np.array(list(map(float, re.findall(r'-?\d*\.\d+', block))))

    curl = numbers(hand).reshape(2, 15, 4)[0]
    palm = numbers(small)
    assert palm.shape == (7,)
    return curl, palm


def closed_hand(driver, target, side, curl, palm, *, turned=False):
    # Solve in the palm frame. In the new skin the posed joint centres
    # come from the driver, but the bind offsets come from the target.
    sign = 1 if side == '_l' else -1
    wrist = driver.b['hand' + side]
    chain = np.arange(wrist, wrist + 16)
    names = [driver.names[i] for i in chain]
    assert all(n.endswith(side) for n in names)
    # FBX reflects Y, then the Waterfront skin turns around Z and maps
    # the opposite hand to this wrist. Together these reflect X.
    target_chain = [target.b[driver_joint(n) if turned else n] for n in names]
    rot = np.tile(np.eye(3), (len(driver.P), 1, 1))
    joints = np.zeros((len(driver.P), 3))
    rot[wrist] = Rotation.from_quat(palm[:4] * [1, sign, sign, 1]).as_matrix().T
    joints[wrist] = -rot[wrist] @ (palm[4:] * [sign, 1, 1] * 10.)
    bends = Rotation.from_quat(curl * [1, -sign, -sign, 1]).as_matrix()
    for i, bone in enumerate(chain[1:]):
        parent = driver.P[bone]
        rot[bone] = rot[parent] @ bends[i]
        joints[bone] = joints[parent] + rot[parent] @ (1000. * driver.offsets[bone])

    bones, weights = influences(target.W)
    # Exclude vertices whose position also depends on the forearm.
    keep = (np.isin(bones, target_chain) | (weights == 0)).all(axis=1)
    bones, weights = bones[keep], weights[keep] / 255.
    remap = np.array([driver.b[driver_joint(n) if turned else n] for n in target.names])
    assert np.array_equal(remap[target_chain], chain)
    offset = (target.a.V[keep, None, :] - target.H[bones]) * 1000.
    if turned:
        offset[..., 0] *= -1.
    posed = joints[remap[bones]] + np.einsum('njki,nji->njk', rot[remap[bones]], offset)
    vertices = np.einsum('nj,njk->nk', weights, posed)
    socket = 'Grip_L' if side == '_l' else 'Grip_R'
    vertices += 1000. * np.asarray(sockets('Regia')[socket])
    regions = np.array([target.names[i].split('_')[0] for i in bones[:, 0]])
    return vertices, regions


def check(body, side, vertices, regions):
    part = grip('Regia', 0)
    rings = np.array(part.vertices) * 1000.
    rings = rings[np.linalg.norm(rings[:, :2], axis=1) > 0]
    rows = np.unique(rings[:, 2])
    sections = np.array([rings[rings[:, 2] == z, :2] for z in rows])
    x, y, z = vertices.T
    assert rows.min() < z.min() <= z.max() < rows.max()
    # A complete wrist roll lies between the inscribed and circumscribed
    # circles of each convex section. The outer bound uses the vertices.
    # For the inner bound use the distance to the nearest supporting edge.
    # Only interpolate between homothetic rings. A taper through the hand
    # would instead need the true sections through the triangles.
    span = slice(np.searchsorted(rows, z.min()) - 1, np.searchsorted(rows, z.max()) + 1)
    profile = sections[span]
    scaled = profile / np.linalg.norm(profile[:, :1], axis=2, keepdims=True)
    assert np.allclose(scaled, scaled[0])
    edge = np.roll(sections, 1, axis=1) - sections
    normal = np.stack([edge[:, :, 1], -edge[:, :, 0]], axis=2)
    normal /= np.linalg.norm(normal, axis=2, keepdims=True)
    radius = np.hypot(x, y)
    outer = np.linalg.norm(sections, axis=2).max(axis=1)
    inner = np.abs((normal * sections).sum(axis=2)).min(axis=1)
    lower = radius - np.interp(z, rows, outer)
    upper = radius - np.interp(z, rows, inner)
    digits = ('index', 'middle', 'ring', 'pinky', 'thumb')
    approach = max(upper[regions == key].min() for key in digits)
    guard_z = 1000. * min(v[2] for v in guard(0).vertices)
    wheel_z = 1000. * max(v[2] for v in wheel('Regia', 0).vertices)
    margin = min(guard_z - z.max(), z.min() - wheel_z)
    print(f'{body} {side[-1]}  lower bound {lower.min():+.2f} mm  '
          f'upper bound at fingers {approach:+.2f} mm  fitting clearance {margin:.2f} mm')
    # Engineering tolerances on the cage. Keep the fingers seated without
    # hard overlap or a loose finger when the cutting edge rolls.
    assert lower.min() > -1. and approach < 1. and margin > 5., (body, side)


if __name__ == '__main__':
    source = visitor.TRAVELLER().rig
    fitted = motion.Rig(anatomy()[0])
    pose = rotations()
    for name, rig in [('Wayfarer', source), ('Waterfront', fitted)]:
        for hand in ('_r', '_l'):
            check(name, hand, *closed_hand(source, rig, hand, *pose, turned=rig is fitted))

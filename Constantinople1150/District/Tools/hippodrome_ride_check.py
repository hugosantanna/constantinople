"""First Hill Hippodrome clearance and walking gait study. No player input or save changes.

Run after campaign.py. Test the existing pack animal, a provisional mounted
clearance envelope and candidate camera segments independently of a rider.
"""
import json
from unittest.mock import patch

import numpy as np

from campaign import DEST
from campaign_walk import LAP
from landmark_arena import LEVEL
from shore_pack import KEY
from shore_pack_check import solve, world
from sight import Probe
import squarecheck


def course():
    # Start braking at FacingGate. Stop on GateLane, before the arch.
    labels = [row[0] for row in LAP]
    stop = labels.index('GateLane')
    assert labels[0] == 'WestTrack' and labels[stop-1:stop+2] == ['FacingGate', 'GateLane', 'ThroughArch']
    xy = np.array([r[1:] for r in LAP[:stop+1]])
    assert np.isfinite(xy).all() and np.all(np.linalg.norm(np.diff(xy, axis=0), axis=1) > 0.)
    # Round each turn with a tangent quadratic. Leave the walk itself intact.
    path = [xy[:1]]
    t = np.linspace(0., 1., 97)[:, None]
    for a, b, c in zip(xy, xy[1:], xy[2:]):
        left, right = np.linalg.norm(b-a), np.linalg.norm(c-b)
        cut = min(8., .44*left, .44*right)
        start = b+(a-b)*(cut/left)
        end = b+(c-b)*(cut/right)
        path.append((1.-t)**2*start + 2.*t*(1.-t)*b + t**2*end)
    return np.vstack([*path, xy[-1:]])


def sample(path, step):
    arc = np.r_[0., np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    assert np.all(np.diff(arc) > 0.)
    metres = np.linspace(0., arc[-1], int(np.ceil(arc[-1]/step))+1)
    xy = np.column_stack([np.interp(metres, arc, col) for col in path.T])
    tangent = np.gradient(xy, axis=0)
    tangent /= np.linalg.norm(tangent, axis=1)[:, None]
    zero = np.zeros(len(xy))
    return np.c_[xy, zero+LEVEL], np.c_[tangent, zero], metres


def clearance(scene, path, art):
    p, forward, arc = sample(path, .1)
    side = np.cross(forward, (0., 0., 1.))
    edge = np.array((6., 6., 4.))
    probe = Probe(visual=art, manifest=scene, folder=DEST, bounds=(p.min(0)-edge, p.max(0)+edge))
    # Allow 0.8 m on either side, 1.4 m in front and behind and 2.5 m above.
    # Include both dismount areas, 1.4 m off the centre with room for a person.
    feet = np.vstack((p, p+.8*side, p-.8*side))
    ends = np.vstack([p[[0,-1]]+s*1.4*side[[0,-1]] for s in (-1., 1.)])
    places = np.vstack((feet, ends))
    down, _ = probe.cast(places+[0., 0., .5], [0., 0., -1.])
    up, _ = probe.cast(places+[0., 0., .12], [0., 0., 1.])
    assert np.max(np.abs(down-.5)) < .03, 'Uneven footing'
    assert up.min() > 2.38, 'Headroom'
    phi = np.arange(32)*(np.pi/16)
    rays = np.c_[np.cos(phi), np.sin(phi), phi*0]
    margin = np.inf
    for z in (.14, .52, 1.05, 1.63, 2.12, 2.50):
        d, hit = probe.cast((p+[0., 0., z])[:, None, :], rays)
        i, j = np.unravel_index(d.argmin(), d.shape)
        assert d[i,j] > np.hypot(1.4, .8), (arc[i], z, probe.names[hit[i,j]])
        margin = min(margin, float(d[i,j]))
        dismount, _ = probe.cast((ends+[0., 0., z])[:, None, :], rays)
        assert dismount.min() > .48, 'Dismount space'
    # Sweep the view in both travel directions and at both shoulders.
    for sign in (-1., 1.):
        for shift in (-.55, .55):
            delta = -3.2*sign*forward + shift*side + [0., 0., .76]
            reach = np.linalg.norm(delta, axis=1)
            d, _ = probe.cast(p+[0., 0., 1.70], delta/reach[:, None])
            assert np.all(d > reach+.10), 'Blocked camera line'
    print('Visible' if art else 'Collision', round(arc[-1], 2), 'm,', len(p),
          'stations, nearest side hit', round(margin, 3), 'm,', 4*len(p), 'camera lines')


def walk(names, ref, path, hz=24):
    # The existing four-beat carried-load walk, at 1.04 m/s. This is not a trot.
    p, forward, metres = sample(path, 1.04/hz)
    yaw = np.unwrap(np.arctan2(-forward[:,0], forward[:,1]))
    radii = np.diff(metres)/np.maximum(np.abs(np.diff(yaw)), 1.e-10)
    assert radii.min() > 2., 'Too tight for this trial'
    # The native solver takes centimetres and a flat contact plane at zero.
    p[:,2] -= LEVEL
    hand = p + 2.2*forward + [0., 0., 1.02]
    data = np.column_stack((100*p, yaw, 100*hand, np.tile([1./hz, 0., 0., 0.], (len(p), 1))))
    # Start at rest, halt and restart on the straight, then settle for dismount.
    pause = np.searchsorted(metres, 72.)
    data = np.vstack((np.repeat(data[:1], hz, 0), data[:pause],
                      np.repeat(data[pause:pause+1], 2*hz, 0), data[pause:], np.repeat(data[-1:], 2*hz, 0)))
    pose = solve(ref, data)
    assert np.isfinite(pose).all()
    soles = [names.index(foot+'4') for foot in ('LH', 'LF', 'RH', 'RF')]
    hoof = world(data, pose[:, soles, :3])
    grounded = abs(hoof[:,:,2]) < 1.e-5
    supports = grounded.sum(1)
    assert supports.min() >= 2 and supports[-1] == 4 and supports[pause+3*hz-1] == 4
    assert hoof[:,:,2].min() > -.001
    planted = grounded[1:] & grounded[:-1]
    slip = np.linalg.norm(np.diff(hoof, axis=0), axis=2)[planted]
    assert slip.max() < .001, 'Planted hoof moved'
    print(len(data), 'poses, smallest turn radius', round(radii.min(), 2),
          'm, planted hoof movement', round(float(slip.max())*10, 6), 'mm')


def check():
    scene = json.loads((DEST/'world.json').read_bytes())
    spec = scene['people'][scene['pack']['model']]
    assert scene['pack']['enabled'] and spec['key'] == KEY
    with patch.multiple(squarecheck, SCENE=DEST, SEATED=(), PLAYERS=(KEY, 'FH_FishDriver')):
        names, _, ref, vertices = squarecheck.model_data(spec)
    # Include the panniers for a conservative standing width. Exclude the lead.
    animal = vertices['corner']['xyz'][vertices['bones'][:,0] < names.index('Line00')]
    extent = abs(animal).max(0)
    assert np.all(extent < [.80, 1.40, 2.50]), extent
    print('Pack rig half width, reach and height in metres', extent.round(3))
    path = course()
    for art in (False, True):
        clearance(scene, path, art)
    for direction in (path, path[::-1]):
        walk(names, 100*ref, direction)
    print('Track and pack walk passed. Rider, tack changes and mounted controls remain untested.')


if __name__ == '__main__':
    check()

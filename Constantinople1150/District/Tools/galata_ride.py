"""Galata bay horse. Distances in metres, converted to the resident codec in cm."""
import math
from pathlib import Path
import struct

import numpy as np

from galata_walk import sha
from galata_stage import SITE, require
import rider_pose as pose


VERSION = 115085
KEY = 'GT_RidingHorse'
FILE = 'GT_Riding.regia'
SEAT = (0., -.06, 1.65)
IRON = (.36, .04, .94)
PALM = (.128, .31, 1.88)
# Push off with the outside foot, then pivot above the saddle. Key the
# high cantle independently of the hand and boot targets. Both hands take
# the reins only after the second boot has passed the horse's back.
FIT = (
    pose.path([
        (0., pose.BOARD_OFFSET, -.038, .922, 52., 2., 0.),
        (.16, .703, -.051, .947, 58., 13., -4.),
        (.31, .618, -.028, .983, 57., 16., -8.),
        (.39, .55, -.022, .972, 50., 21., -9.),
        (.46, .485, -.04, 1.29, 33., 24., -10.),
        (.55, .375, -.067, 1.653, 22., 29., -12.),
        (.63, .243, -.086, 1.757, 9., 31., -9.),
        (.715, .102, -.093, 1.764, -9., 34., -6.),
        (.83, .024, -.084, 1.708, -10., 24., -1.),
        (.917, 0., -.064, 1.642, -3., 15., 0.),
        (1., *SEAT, 0., 7., 0.)]),
    pose.path([
        (0., .88, .104, .071, 48., 0.), (.112, .79, .10, .163, 44., -6.),
        (.214, .632, .072, .635, 27., -15.), (.30, .45, -.014, .967, 16., -14.),
        (.365, *IRON, -11., 3.), (1., *IRON, -11., 3.)]),
    pose.path([
        (0., .688, -.168, .071, 53., 0.), (.375, .676, -.164, .09, 53., -12.),
        (.46, .668, -.21, .53, 51., -36.), (.54, .605, -.34, .946, 26., -59.),
        (.619, .511, -.658, 1.383, -12., -68.), (.693, .107, -.761, 1.724, -64., -74.),
        (.745, -.38, -.639, 1.596, -81., -63.), (.819, -.526, -.375, 1.219, -57., -38.),
        (.901, -.465, -.012, .997, -26., -13.), (.943, -.389, -.017, .963, -17., -12.),
        (1., -IRON[0], *IRON[1:], 11., 3.)]),
    pose.path([
        (0., .703, .232, .86), (.208, .396, .237, 1.43), (.346, .15, .131, 1.621),
        (.65, .137, .131, 1.627), (.815, .094, .249, 1.809), (1., *PALM)]),
    pose.path([
        (0., .559, -.086, .882), (.164, .394, -.201, 1.36), (.331, .122, -.239, 1.618),
        (.45, .133, -.239, 1.631), (.626, .202, -.071, 1.869),
        (.805, -.091, .181, 1.764), (1., -PALM[0], *PALM[1:])])
)


def course(studies, start):
    """Take the pack road at the fork. Spring Lane itself is a free riding spur."""
    from galata_route import route
    zone, _, points, _ = route(studies)
    grove = points[zone == 'Coppice']
    down = points[np.isin(zone, ('Ridge', 'Quay'))]
    gap = np.linalg.norm(grove - down[0], axis=1)
    junction = gap.argmin()
    require(gap[junction] < .08 and junction > 12, 'The farm fork has moved')
    # Soften the turn inside the 4 m clear zone. Never mount the market stair.
    a, b, c = grove[junction-10], down[0], down[10]
    f = np.linspace(0., 1., 21)[:, None]
    bend = (1-f)**2*a + 2*f*(1-f)*b + f**2*c
    track = np.vstack((grove[:junction-10], bend, down[11:]))
    lengths = np.linalg.norm(np.diff(track[:, :2], axis=0), axis=1)
    require(.02 < lengths.min() and lengths.max() < .6 and len(track) < 10000
            and np.max(np.abs(np.diff(track[:, 2]))) < .32, 'Discontinuous horse course')
    station = np.linalg.norm(track - start, axis=1).argmin()
    require(np.linalg.norm(track[station] - start) < .2, 'Horse and player start differ')
    return track, station, np.r_[0., lengths.cumsum()]


def bake(root, start):
    track, i, arc = course(root / SITE, start)
    rider = pose.Traveller(root / 'Art/Scene/Wayfarer.person')
    count = 73
    delta = track[i+1] - track[i-1]
    yaw = math.degrees(math.atan2(delta[1], delta[0]))
    data = bytearray(struct.pack('<4i3f', VERSION, len(rider.names), len(rider.indices), count,
                                 2.04, pose.BOARD_OFFSET*100., arc[i]*100.))
    data.extend(struct.pack('<7fi', *(track[i]*100), yaw, *(track[-1]*100), len(track)))
    data.extend((track*100).astype('<f4').tobytes())
    for j in rider.indices:
        data.extend(struct.pack('<i32s', j, rider.names[j].encode('ascii')))
    left, right = [pose.frames(rider, side, count, FIT) for side in (1, -1)]
    require(np.allclose(left[-1], right[-1], atol=.0001), 'The two mounting sides disagree')
    for keys in (left, right):
        require(np.isfinite(keys).all() and np.max(abs(np.linalg.norm(keys[:, :, :4], axis=-1)-1)) < .0001,
                'Invalid horse pose')
        data.extend(keys.astype('<f4').tobytes())
    return data, dict(length=float(arc[-1]), station=float(arc[i]), joints=len(rider.indices), frames=count)


def install(root, folder, world):
    from galata_horse import library
    import stonework as sw
    track, facts = bake(root, world['start'])
    horse, _ = library(folder, name=KEY)
    require(horse['key'] == KEY and horse['bones'] == 49 and len(horse['lods']) == 4,
            'Expected the skinned bay and riding tack')
    for key in horse['materials']:
        if key not in world['materials']:
            world['materials'][key] = sw.surfaces[key]
    (folder / FILE).write_bytes(track)
    world['riding'] = dict(enabled=True, file=FILE, sha256=sha(folder / FILE), horse=horse,
                           model_sha256=sha(folder / (KEY+'.person')), **facts)
    return horse['materials']

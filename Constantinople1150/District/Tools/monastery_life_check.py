"""Read-only tests of life at St George in the exported First Hill scene."""
from argparse import ArgumentParser
import json
from pathlib import Path
from unittest.mock import patch

import numpy as np

import laneaudit
import monastery_brothers as cast
from monastery_check import walk
import monastery_rooms as plan
from monastery_site import point
from sight import Probe
import squarecheck as sq


def canopies(probe, visual):
    hits = 0
    # The ridge, hipped ends, eaves over the arcade and two sides of the flue.
    for f, w, d, h, eave, slope in (
            (plan.CELLS.sub(y=-1.752), 26.6, 7.136, 3.39, .336, .363),
            (plan.TABLE, 19.6, 7.1, 5.16, .461, .478)):
        w, d = w*.5+eave, d*.5+eave
        x, y = np.mgrid[-w+.12:w-.12:49j, -d+.12:d-.12:27j]
        z = h+.14+slope*np.minimum((w-abs(x))/.92, d-abs(y))
        if f is plan.TABLE:
            flue = (abs(x+8.625) < .484) & (abs(y+.386) < .479)
            assert flue.any()
            z = np.where(flue, 7.710, z)
        pts = np.stack(point(*f.pt(x, y, z)), axis=-1)
        drop, hit = probe.cast(pts+[0., 0., .447], [0., 0., -1.])
        err = abs(drop-.447)
        j = np.unravel_index(err.argmax(), err.shape)
        if err[j] > (.16 if visual else .007):
            raise ValueError(('roof', pts[j], err[j], probe.names[hit[j]]))
        hits += x.size
    return hits


def sweeps(probe):
    # Cast across both faces of each board at 2.5 degree intervals. Start
    # past the hinge barrel and include the high ironwork and the skirting.
    n = 0
    a, z, y = np.mgrid[0.:110.:45j, .035:2.255:20j, -.029:.026:3j]
    ca, sa = np.cos(np.deg2rad(a)), np.sin(np.deg2rad(a))
    for i in plan.SLEEP:
        hinge = plan.cell(i).sub(*plan.PIN)
        at = np.stack(point(*hinge.pt(.084*ca-y*sa, .084*sa+y*ca, z)), axis=-1)
        to = np.stack(point(*hinge.pt(1.24*ca-y*sa, 1.24*sa+y*ca, z)), axis=-1)
        ray = to-at
        dist, hit = probe.cast(at, ray/np.linalg.norm(ray, axis=-1, keepdims=True))
        j = np.unravel_index(dist.argmin(), dist.shape)
        if dist[j] < 1.155:
            raise ValueError(('swing', i, a[j], z[j], dist[j], probe.names[hit[j]]))
        n += z.size
    return n


def precinct(world, folder):
    # Open only the six operable cell leaves. Keep the saved manifest intact.
    rows = [row.copy() for row in world['actors']]
    leaves = [row for row in rows if row[-1] == 'CellLatch']
    assert len(leaves) == len(plan.SLEEP) == 6
    for i in plan.SLEEP:
        pos = point(*plan.cell(i).pt(*plan.PIN))
        door, = [row for row in leaves if np.linalg.norm(pos-np.array(row[1:4])) < .001]
        assert not door[9]
        door[4] += 110.
    bounds = np.array([point(x,y,z) for x in (-86.,-17.)
                       for y in (-26.,51.) for z in (-1.,10.)])
    region = (bounds.min(0), bounds.max(0))
    closed = dict(world, actors=[row for row in rows if row[-1] != 'CellLatch'])
    proof = {'sweeps': sweeps(Probe(True, bounds=region, manifest=closed, folder=folder))}
    for visible in (True, False):
        probe = Probe(visible, bounds=region, manifest=dict(world, actors=rows), folder=folder)
        paths = {'CellWalk': plan.cell_walk(), 'MealWalk': plan.TABLE_WALK}
        for name in cast.MODELS:
            path = np.asarray([p[:3] for p in cast.path(name)])
            if len(path) == 1:
                path = np.vstack((path, path+[.01,0.,0.]))
            paths[name] = path
        group = {k:walk(probe,k,v,visible) for k,v in paths.items()}
        group['roofRays'] = canopies(probe,visible)
        proof['visible' if visible else 'walkable'] = group
    return proof


def hand_gap(name, left, skin, local):
    """Signed distances to simple tool envelopes in metres, not triangle intersections."""
    if name in (cast.BOOK,cast.SERVER):
        if name == cast.BOOK:
            t = local('Volume')
            lo,hi = [-.143,-.157,-.04], [.141,.157,.042]
        else:
            t = local('ServiceBoard')
            lo,hi = [-.271,-.1635,-.023], [.271,.1635,.016]
        return np.maximum(lo-t,t-hi).max(axis=-1)
    if name == cast.VOICE:
        if not left:
            return None  # The reader's right hand gestures towards the table.
        t = skin-[0.,plan.LECTERN[0]-plan.READER[0],1.045]
        return np.maximum(abs(t[:,:,:2])-[.444,.245],t[:,:,2,None]).max(axis=2)
    assert name == cast.COOKING
    if not left:
        t = local('Pestle')
        z = t[:,:,2]
        radius = np.interp(z,[0.,.019,.044,.076,.097,.245,.28,.304,.316],
                           [.013,.028,.032,.021,.016,.019,.026,.022,.007])
        return np.maximum.reduce([-z,z-.316,np.linalg.norm(t[:,:,:2],axis=-1)-radius])
    t = skin-[0.,cast.COOK[1]-cast.MORTAR[1],.856]
    z = t[:,:,2]
    d = np.linalg.norm(t[:,:,:2],axis=2)
    wall = np.interp(z,[.031,.056,.128,.159,.17],[.127,.114,.166,.183,.17])
    inner = np.interp(z,[.059,.063,.115,.162,.17],[.0,.082,.125,.146,.17])
    rim = np.maximum.reduce([d-wall,inner-d,z-.17,.113-z])
    grip = np.maximum.reduce([abs(t[:,:,0]-.168)-.0385,abs(t[:,:,1])-.0335,abs(z-.1385)-.0275])
    return np.minimum(rim,grip)


def contact(model, clips):
    name = model['key']
    bones,parents,ref,v = sq.model_data(model)
    out = {}
    for slot in ([0,2] if name in (cast.BOOK,cast.SERVER) else [0]):
        r,p = sq.pose(clips[slot],parents)
        soles = []
        grips = []
        for side in ('_l','_r'):
            group = [bones.index(b+side) for b in ('foot','ball')]
            feet = v[(v['corner']['xyz'][:,2]<.019) & np.isin(v['bones'][:,0],group)]
            soles.append(sq.skin(feet,ref,r,p)[:,:,2].min(axis=1))
            first = bones.index('hand'+side)
            assert all(b.endswith(side) for b in bones[first:first+16])
            hands = v[np.isin(v['bones'][:,0],range(first,first+16))]
            skin = sq.skin(hands,ref,r,p)
            def local(tool):
                j = bones.index(tool)
                return np.einsum('nji,nvj->nvi',r[:,j],skin-p[:,None,j])
            gap = hand_gap(name,side=='_l',skin,local)
            if gap is None:
                continue
            hits = gap.min(axis=1)
            if np.max(abs(hits))>.0025:
                raise ValueError(('palm',name,slot,side,hits.min(),hits.max()))
            grips.append(round(float(abs(hits).max())*1000,3))
        error = float(abs(np.min(soles,axis=0)).max())
        assert error < .003, (name,slot,error)
        out['idle' if slot==0 else 'walk'] = dict(keys=len(r),supportMm=round(1000*error,3),
                                                  handMm=grips)
    return out


def brothers(world, folder):
    ids = world['monastery']['brothers']['models']
    assert set(ids)==set(cast.MODELS)
    visits = laneaudit.decode((folder/'Visits.regiapath').read_bytes())
    people = world['people']
    for name, i in ids.items():
        assert people[i]['key']==name
        v, = [row for row in visits if row['model']==i]
        assert v['day'] & 1 and v['scale']==1.
        positions = [point(*a[:3]) for a in cast.path(name)]
        positions += positions[-2:0:-1]
        assert v['N']==len(positions)
        assert np.max(np.abs(v['route'][:,:3]-positions))<.001
    with patch.multiple(sq, SCENE=folder, SEATED=(), PLAYERS=cast.MODELS):
        clips = sq.motion(world)
        return {k:contact(people[i],clips[k]) for k,i in ids.items()}


def main():
    from campaign import DEST
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--scene', type=Path, default=DEST)
    folder = parser.parse_args().scene
    world = json.loads((folder/'world.json').read_bytes())
    assert world['monastery']['table']['seats']==18
    assert len(world['monastery']['cells'])==6
    report = precinct(world,folder)
    report['brothers'] = brothers(world,folder)
    print(json.dumps(report,indent=2))


if __name__ == '__main__':
    main()

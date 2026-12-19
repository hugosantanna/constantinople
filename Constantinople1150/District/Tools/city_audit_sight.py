"""Independent point and line-of-sight probes for city_audit_life.py.

Trace the actual opaque, fixed triangles. Acceleration structures are per
prototype to keep memory use bounded even with many thousands of instances.
"""
import numpy as np
import shapely as geo

from city_audit import require


def framed(delta, yaw, pitch, hfov, aspect):
    """Rectangular frustum at zero roll. Unreal +X forward, +Y right, +Z up."""
    a, b = np.radians(yaw), np.radians(pitch)
    x, y, z = delta.T
    forward = x*np.cos(a) + y*np.sin(a)
    side = y*np.cos(a) - x*np.sin(a)
    up = z*np.cos(b) - forward*np.sin(b)
    depth = forward*np.cos(b) + z*np.sin(b)
    half = depth*np.tan(np.radians(.5*hfov))
    return (depth > .05) & (abs(side) <= half) & (abs(up)*aspect <= half)


def intervals(origin, delta, lo, hi):
    """Clip finite segments against boxes, keeping rays parallel to a slab."""
    flat = delta == 0
    divisor = np.where(flat, 1., delta)
    a, b = (lo-origin)/divisor, (hi-origin)/divisor
    enter = np.where(flat, -np.inf, np.minimum(a, b)).max(1)
    leave = np.where(flat, np.inf, np.maximum(a, b)).min(1)
    outside = np.any(flat & ((origin < lo) | (origin > hi)), axis=1)
    return ~outside & (np.maximum(enter, 0.) <= np.minimum(leave, 1.))


def transforms(actors, bounds):
    """World AABBs and row-vector transforms from world into instance space."""
    a = np.array([r[1:8] for r in actors], float)
    pos, scale = a[:, :3], a[:, 4:]
    require((scale != 0.).all() and np.isfinite(a).all(), 'Invalid instance transform')
    angle = np.radians(a[:, 3])
    rotate = np.zeros((len(a), 3, 3))
    rotate[:, 0, 0] = rotate[:, 1, 1] = np.cos(angle)
    rotate[:, 0, 1] = np.sin(angle)
    rotate[:, 1, 0] = -np.sin(angle)
    rotate[:, 2, 2] = 1.
    transform = scale[:, :, None] * rotate
    inverse = rotate.transpose(0, 2, 1) / scale[:, None, :]
    lo, hi = np.array(bounds)
    centre = pos + .5*((lo+hi) @ transform)
    radius = .5*((hi-lo) @ abs(transform)) + .001
    return pos, inverse, centre-radius, centre+radius


def intersections(vertices, indices, origin, delta):
    from embreex import rtcore_scene
    from embreex.mesh_construction import TriangleMesh
    engine = rtcore_scene.EmbreeScene()
    mesh = TriangleMesh(engine, np.ascontiguousarray(vertices, dtype='f'),
                        np.ascontiguousarray(indices, dtype='i'))
    hits = engine.run(np.ascontiguousarray(origin, dtype='f'), np.ascontiguousarray(delta, dtype='f'),
                      output=True)
    del mesh
    return (hits['geomID'] >= 0) & (hits['tfar'] < 1.)


def unobstructed(scene, eyes, targets):
    """Two-sided segment tests. Omit cutouts, glass flagged thin and dynamic tags.

    Horizontal query against projected segment bounds, then 3D slab rejection,
    then exact triangle hits. Do not count any clearance past the endpoint.
    """
    delta = targets - eyes
    remain = np.linalg.norm(delta, axis=1) > .05
    if not remain.any():
        return remain
    tree = geo.STRtree(geo.linestrings(np.stack((eyes[:, :2], targets[:, :2]), axis=1)))
    materials = scene.world['materials']
    for name, actors in scene.actors.items():
        record = scene.world['meshes'][name]
        if record['proxy']:
            continue
        fixed = [a for a in actors if a[9] and not a[10]]
        if not fixed:
            continue
        slots = [i for i, key in enumerate(record['materials'])
                 if not any(materials[key].get(k) for k in ('thin', 'cutout', 'foliage', 'fire', 'waves'))]
        if not slots:
            continue
        xyz, inv, lo, hi = transforms(fixed, record['bbox'])
        boxes = geo.box(lo[:, 0], lo[:, 1], hi[:, 0], hi[:, 1])
        a, i = tree.query(boxes)
        if not len(i):
            continue
        active = remain[i]
        a, i = a[active], i[active]
        if not len(i):
            continue
        hit = intervals(eyes[i], delta[i], lo[a], hi[a])
        a, i = a[hit], i[hit]
        if not len(i):
            continue
        vertices, faces = scene.mesh(name)
        require(np.allclose(np.stack((vertices.min(0), vertices.max(0))), record['bbox'],
                            rtol=0., atol=.001), f'Bounds disagree for {name}')
        origin = np.einsum('ij,ijk->ik', eyes[i]-xyz[a], inv[a])
        vec = np.einsum('ij,ijk->ik', delta[i], inv[a])
        indices = faces[np.isin(faces[:, 3], slots), :3]
        if len(indices):
            remain[i[intersections(vertices, indices, origin, vec)]] = False
    require(not scene.mismatches, f'Outdated geometry {sorted(scene.mismatches)}')
    return remain

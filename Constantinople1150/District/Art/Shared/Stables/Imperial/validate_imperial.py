"""Checks on Imperial.blend.  blender --background Imperial.blend --threads 3 --python validate_imperial.py"""
import hashlib
import math
import struct
import bpy
from mathutils import Matrix, Vector as V
from mathutils.bvhtree import BVHTree

fail = []


def check(name, ok, info=''):
    print(('PASS ' if ok else 'FAIL ') + name, info)
    if not ok:
        fail.append(name)


root = bpy.data.collections['Imperial_Stable']
vis = [o for c in root.children if not c.name.startswith('Collision') for o in c.objects]
ucx = [o for c in root.children if c.name.startswith('Collision') for o in c.objects]


def bounds(obs):
    p = [o.matrix_world @ v.co for o in obs for v in o.data.vertices]
    return [min(q[i] for q in p) for i in range(3)], [max(q[i] for q in p) for i in range(3)]


def bvh(o, mat=None):
    mat = mat or o.matrix_world
    return BVHTree.FromPolygons([mat @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons], epsilon=0)


def r3(q):
    return [round(x, 3) for x in q]


lo, hi = bounds([o for o in vis if o.name.startswith('Masonry') and 'Vent' not in o.name and 'Door' not in o.name])
check('wall envelope 18 x 7, plinth -0.30', max(abs(a - b) for a, b in zip(lo + hi[:2], [0, 0, -.3, 18, 7])) < .006, (r3(lo), r3(hi)))
lo, hi = bounds([o for o in vis if o.name.startswith('Tiles')])
check('roof 19.4 x 8.4, ridge 5.80', max(abs(lo[0] + .7), abs(lo[1] + .7), abs(hi[0] - 18.7), abs(hi[1] - 7.7)) < .05 and abs(hi[2] - 5.8) < .01, (r3(lo), r3(hi)))
cov = [v.co for v in bpy.data.objects['Tiles_Cover_Front'].data.vertices if v.co.y < -.66]
check('eave crest 3.80', abs(max(v.z for v in cov) - 3.80) < .02, round(max(v.z for v in cov), 3))
check('all proxies named UCX_', all(o.name.startswith('UCX_') for o in ucx), len(ucx))
check('no proxy in visible collections', not [o for o in vis if o.name.startswith('UCX_')])
check('all visible objects are meshes with UVMap, Albedo and materials', all(o.type == 'MESH' and o.data.uv_layers.get('UVMap') and o.data.color_attributes.get('Albedo') and len(o.data.materials) for o in vis), len(vis))
check('no modifiers, external images or libraries', not any(o.modifiers for o in vis) and not [i for i in bpy.data.images if i.filepath] and not bpy.data.libraries)
bad = [o.name for o in vis if any(p.area < 1e-11 for p in o.data.polygons)]
check('no zero area faces', not bad, bad)

# proxies convex and closed
bad = []
for o in ucx:
    c = sum((v.co for v in o.data.vertices), V()) / len(o.data.vertices)
    for p in o.data.polygons:
        if (p.center - c).dot(p.normal) <= 0 or any((v.co - p.center).dot(p.normal) > 2e-4 for v in o.data.vertices):
            bad.append(o.name)
            break
check('proxies convex, outward', not bad, bad)

# door sweep against every visible static mesh and every static proxy (hinge pins excepted)
leaf, dcol = bpy.data.objects['Door_Leaf'], [o for o in ucx if o.name.startswith('UCX_Door_Leaf')][0]
check('door pivot', (leaf.location - V((15.317, .425, 0))).length < 1e-5 and (dcol.location - leaf.location).length < 1e-6, tuple(leaf.location))
near = [o for o in vis if o is not leaf and o.name != 'Door_Pintles_Static' and bounds([o])[0][1] < 2.2 and bounds([o])[1][0] > 14.3]
stat = [(o.name, bvh(o)) for o in near]
scol = [(o.name, bvh(o)) for o in ucx if o is not dcol and 'Floor_0' not in o.name]
hits = {}
for a in range(0, 111, 5):
    T = Matrix.Translation(leaf.location) @ Matrix.Rotation(math.radians(a), 4, 'Z')
    b, bc = bvh(leaf, T), bvh(dcol, T)
    for n, t in stat:
        if b.overlap(t):
            hits.setdefault(n, []).append(a)
    for n, t in scol:
        if bc.overlap(t):
            hits.setdefault(n, []).append(a)
check('door leaf and proxy sweep 0-110 degrees clear', not hits, hits)


# player capsule (r 0.34, h 1.80) along the important routes, against static proxies, floor excluded
def inside(o, p, r):
    """Separation test of a vertical capsule axis to a convex proxy, sampled along its height."""
    pl = [(o.matrix_world @ q.center, q.normal) for q in o.data.polygons]
    for k in range(19):
        z = V((p[0], p[1], .02 + r + (1.78 - 2 * r) * k / 18))
        if max((z - c).dot(n) for c, n in pl) < r - 1e-6:
            return True
    return False


routes = {
    'stall 2 left of trough to manger': [(4.75, -1), (4.75, 1.6), (5.45, 5.5)],
    'stall 4 beside hitch rail to manger': [(11.7, -1), (11.7, 1.6), (12.45, 5.5)],
    'court to tack room, door open': [(16.0, -1), (16.0, 1.9), (15.75, 5.4)],
    'tack corridor to harness wall': [(15.75, 2.6), (15.35, 3.5), (15.6, 4.6)],
    'apron full width': [(.3, -1), (17.7, -1)]}
door100 = dcol.copy()
door100.data = dcol.data.copy()
door100.matrix_world = Matrix.Translation(leaf.location) @ Matrix.Rotation(math.radians(100), 4, 'Z')
door100.data.transform(door100.matrix_world)
door100.matrix_world = Matrix()
for n, pts in routes.items():
    hit = set()
    for a, b in zip(pts, pts[1:]):
        for k in range(41):
            p = [a[i] + (b[i] - a[i]) * k / 40 for i in (0, 1)]
            hit |= {o.name for o in ucx if o is not dcol and not o.name.startswith('UCX_Floor') and inside(o, p, .34)}
            if inside(door100, p, .34):
                hit.add('open door')
    check('route: ' + n, not hit, sorted(hit))

tri = {c.name: sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in c.objects) for c in root.children}
print('TRIANGLES', tri, 'visible total', sum(v for k, v in tri.items() if not k.startswith('Collision')))
digest = hashlib.sha256()
for o in sorted(vis + ucx, key=lambda q: q.name):
    digest.update(o.name.encode())
    digest.update(b''.join(struct.pack('<3f', *v.co) for v in o.data.vertices))
print('GEOMETRY SHA256', digest.hexdigest())
print('OBJECTS visible', len(vis), 'proxies', len(ucx))
print('MATERIALS', ', '.join(sorted({m.name for o in vis for m in o.data.materials})))
print('RESULT', 'FAILED ' + str(fail) if fail else 'ALL PASS')

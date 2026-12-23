"""Tie the Galata wood, hill road, old bank and new quay into one worn hillside.

Called by galata_stage.assemble after walking_proxies, before pruning.
Buildings, paving, obstacles, existing colliders and approved source files
are left as they were. One hidden floor is added beside the pack lane.

GT_Blend_Sykai      the visual bank, less the triangles replaced below
GT_Blend_Bank_*     those triangles, refined, tied to the quay and the rise
GT_Blend_Rise_*     rise ground with its outer colour fades opened to the bank
GT_Blend_Approach_* the same refined bank between the wood and the rise
GT_Blend_Wood_*     wood ground with its square limit and the lane cut away
GT_Blend_Walk_*     hidden floor on the visible pack lane shoulders only
Reflectance is carried in vertex colour so soil, turf and old bank meet
without a hard line. All units are metres. The result is deterministic.
"""
import math
from collections import Counter

import numpy as np

SEED = 115043
REACH, CORE = 84., 50.             # old bank colour returns between these
ROAD_START = 536.                  # ridge chainage just inside the rise ground
RISE = np.array([-1420., -1460.])  # origin of the rise UV
SEA = -34.2
MEADOW, TRACK = 'GT_R_Ground_Meadow', 'GT_R_Ground_Track'
# Mean linear colour of each map. Times pigment and vertex colour it gives reflectance.
MAPS = {MEADOW: (.1225, .0968, .0284), TRACK: (.3523, .1995, .0830),
        'SykaiMeadow': (.4722, .2624, .1281), 'Upland': (1., 1., 1.)}
UV = {MEADOW: 1 / 3.6, TRACK: 1 / 3.2}
SOIL = np.array([.355, .232, .110])
TURF = np.array([.222, .193, .063])
# Wood ground is one map per mix of road, bare soil and litter.
WOOD = {'R0B0G0': (.1457, .0845, .0377), 'R0B0G1': (.1854, .1290, .0767), 'R0B0G2': (.1880, .1451, .0993),
        'R0B1G0': (.1498, .1007, .0379), 'R0B2G0': (.1282, .1077, .0312), 'R0B3G0': (.1160, .1018, .0279),
        'R1B0G0': (.1684, .0985, .0446), 'R1B1G0': (.1692, .1093, .0442), 'R1B2G0': (.1465, .1131, .0372),
        'R2B0G0': (.2045, .1206, .0562), 'R2B1G0': (.2038, .1249, .0557), 'R2B2G0': (.1858, .1243, .0504),
        'R3B0G0': (.2301, .1359, .0649), 'R3B1G0': (.2292, .1360, .0647), 'R4B0G0': (.2322, .1367, .0663),
        'R4B1G0': (.2322, .1367, .0663), 'R5B0G0': (.2296, .1349, .0656)}
WOOD_SOIL = np.array([.082, .049, .024])
LANE_EDGE = 2.05                   # nearer the lane centre the added floor stays buried
GROWING = (MEADOW, TRACK, 'SykaiMeadow', 'Upland', 'GT_P_Turf', 'GT_W_Ground_')
# family: cull distance and crown radius at scale 1
KINDS = {'MID': (320., .95), 'FAR': (0., 1.7), 'TALL': (190., .55), 'CLUMP': (130., .45),
         'TUFTSET': (65., .45), 'TURF': (60., .4), 'HERB': (75., .28),
         'ROSETTE': (60., .12), 'WORNSET': (60., .3), 'FernB': (58., .38), 'BrambleAFar': (85., 1.),
         'GrassGreenB': (50., .26), 'GrassDryC': (50., .4), 'GrassClump5': (50., .55), 'TurfClump5': (50., .42)}
MIDS = [('MID_Green_A', 2.4), ('MID_Green_B', 2.6), ('MID_Herb_B', .7), ('MID_Green_C', 1.6),
        ('MID_Low_A', 1.), ('MID_Mixed_A', 1.7), ('MID_Low_B', 1.), ('MID_Mixed_B', 1.),
        ('MID_Straw_A', 1.1), ('MID_Straw_C', .8)]
FARS = [('FAR_Green_A', 2.), ('FAR_Green_B', 2.), ('FAR_Mixed_A', 1.), ('FAR_Low_A', .8), ('FAR_Straw_A', .7)]
TALLS = [('CLUMP_Lush_B', 1.8), ('TALL_Grass_D', 2.), ('TALL_Grass_E', 1.4), ('HERB_Leafy_D', .8),
         ('CLUMP_Broad_E', 1.4), ('CLUMP_Lush_A', 1.2), ('TALL_Grass_A', 1.5), ('CLUMP_Mixed_C', 1.6),
         ('TALL_Seed_B', .8), ('CLUMP_Bleached_D', .9), ('TALL_Straw_G', .8), ('TALL_Straw_F', .6)]
LOWS = [('TURF_Green_A', 2.), ('HERB_Clover_A', .9), ('TUFTSET_Green_A', 2.), ('TURF_Green_D', 1.6),
        ('ROSETTE_Plantain_A', .5), ('TURF_Mixed_B', 1.6), ('TUFTSET_Fine_C', 1.),
        ('TUFTSET_Dry_B', 1.3), ('TURF_Dry_C', 1.)]
FRINGE = [('FernB', 1.1), ('TurfClump5_3', 1.6), ('GrassGreenB', 2.4), ('GrassClump5_6', 1.6),
          ('BrambleAFar', .45), ('GrassDryC', 1.2)]
SEAMS = [('TURF_Green_A', 2.), ('TURF_Green_D', 1.6), ('TURF_Mixed_B', 2.), ('ROSETTE_Plantain_A', .7),
         ('WORNSET_B', .8), ('TURF_Dry_C', 1.2)]


def smooth(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0., 1.)
    return t * t * (3. - 2. * t)


def noise(xy, scale, seed):
    """Two octaves of lattice noise, 0 to 1. The same on every machine."""
    total = 0.
    for octave, weight in ((1., .67), (2.07, .33)):
        p = np.asarray(xy, float) * octave / scale + seed * 7.31
        i = np.floor(p).astype(np.int64)
        f = p - i
        f = f * f * (3. - 2. * f)

        def h(a, b):
            k = ((a * 73856093) ^ (b * 19349663) ^ (seed * 83492791 + int(octave * 10))) & 0xffffffff
            k = ((k ^ (k >> 15)) * 2246822519) & 0xffffffff
            k = ((k ^ (k >> 13)) * 1103515245) & 0xffffffff
            return ((k ^ (k >> 16)) & 0xffffff) / 0xffffff

        x, y = i[..., 0], i[..., 1]
        lo = h(x, y) * (1 - f[..., 0]) + h(x + 1, y) * f[..., 0]
        hi = h(x, y + 1) * (1 - f[..., 0]) + h(x + 1, y + 1) * f[..., 0]
        total = total + weight * (lo * (1 - f[..., 1]) + hi * f[..., 1])
    return total


def on_line(s, scale, seed):
    return noise(np.c_[s, np.zeros(len(s))], scale, seed)


class Surface:
    """Vertical probe over the actual exported triangles."""

    def __init__(self):
        from sight import rtcore_scene
        self.engine, self.keep, self.tags = rtcore_scene.EmbreeScene(), [], []

    def add(self, points, faces, tag):
        from sight import TriangleMesh
        if len(faces):
            self.keep.append(TriangleMesh(self.engine, np.array(points, 'f', order='C'),
                                          np.array(faces[:, :3], '<i4', order='C')))
            self.tags.append(tag)

    def drop(self, xy, top=90.):
        n = len(xy)
        z, tag = np.full(n, -np.inf), np.full(n, -1)
        for a in range(0, n if self.keep else 0, 200000):
            p = xy[a:a + 200000]
            o = np.column_stack((p, np.full(len(p), top))).astype('f')
            d = np.zeros_like(o)
            d[:, 2] = -1.
            hit = self.engine.run(o, d, output=True)
            ok = hit['geomID'] >= 0
            z[a:a + len(p)][ok] = top - hit['tfar'][ok]
            tag[a:a + len(p)] = hit['geomID']
        return z, tag

    def among(self, tag, prefixes):
        return np.array([t.startswith(tuple(prefixes)) for t in self.tags] + [False])[tag]


class Line:
    """Route samples, with chainage, signed offset and distance."""

    def __init__(self, points, chain):
        from scipy.spatial import cKDTree
        self.p, self.s, self.tree = points[:, :2], chain, cKDTree(points[:, :2])
        t = np.gradient(self.p, axis=0)
        self.t = t / np.linalg.norm(t, axis=1)[:, None]

    def __call__(self, xy):
        d, i = self.tree.query(xy)
        r, t = xy - self.p[i], self.t[i]
        side = t[:, 0] * r[:, 1] - t[:, 1] * r[:, 0]
        return self.s[i] + np.clip(np.sum(r * t, axis=1), -.2, .2), np.where(side < 0, -d, d), d


def refine(p, faces, slot, values, target):
    """Conforming longest-edge refinement. Old boundary lines stay straight."""
    for _ in range(30):
        e = np.sort(faces[:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2), axis=1)
        edges, inv = np.unique(e, axis=0, return_inverse=True)
        inv = inv.reshape(-1, 3)
        length = np.linalg.norm(p[edges[:, 0]] - p[edges[:, 1]], axis=1)
        mark = length > target(p[edges].mean(1)[:, :2])
        if not mark.any():
            break
        # Rank equal lengths by edge number so both neighbours agree.
        rank = np.empty(len(edges), int)
        rank[np.lexsort((np.arange(len(edges)), length))] = np.arange(len(edges))
        longest = np.argmax(rank[inv], axis=1)
        main = inv[np.arange(len(inv)), longest]
        while True:
            grow = mark[inv].any(1) & ~mark[main]
            if not grow.any():
                break
            mark[main[grow]] = True
        mid = np.cumsum(mark) - 1 + len(p)
        a, b = edges[mark].T
        p = np.vstack((p, .5 * (p[a] + p[b])))
        values = np.vstack((values, .5 * (values[a] + values[b])))
        roll = (longest[:, None] + np.arange(3)) % 3
        f, k = np.take_along_axis(faces, roll, 1), np.take_along_axis(inv, roll, 1)
        m = np.where(mark[k], mid[k], -1)
        a, b, c = f.T
        m0, m1, m2 = m.T                   # splits of a-b (longest), b-c, c-a
        split = m0 >= 0
        out, slots = [f[~split]], [slot[~split]]
        for use, tri in ((split & (m2 < 0), (a, m0, c)), (split & (m2 >= 0), (a, m0, m2)),
                         (split & (m2 >= 0), (m2, m0, c)), (split & (m1 < 0), (m0, b, c)),
                         (split & (m1 >= 0), (m0, b, m1)), (split & (m1 >= 0), (m0, m1, c))):
            out.append(np.column_stack(tri)[use])
            slots.append(slot[use])
        faces, slot = np.vstack(out), np.concatenate(slots)
    return p, faces, slot, values


def turf_colour(xy):
    a, b, c = noise(xy, 1.9, 11), noise(xy, .62, 12), noise(xy, 11., 13)
    dry = np.clip(.5 + 1.25 * (c - .5) + .5 * (a - .5), 0., 1.)[:, None]
    return TURF * (np.array([.80, .93, .86]) + dry * np.array([.36, .14, .22])) * (.90 + .2 * b)[:, None]


def soil_colour(xy):
    return SOIL * (.84 + .24 * noise(xy, 1.9, 11) + .13 * (noise(xy, .62, 12) - .5))[:, None]


def melt(a, b, t):
    """Even visual steps between two reflectances."""
    t = np.reshape(t, (-1, 1))
    return np.exp(np.log(np.maximum(a, 1e-3)) * (1. - t) + np.log(np.maximum(b, 1e-3)) * t)


def lane_soil(s, side, xy):
    """Coverage and wheel wear of the lane between the wood and the rise."""
    n1, n2 = noise(xy, 1.9, 11), noise(xy, .62, 12)
    q = side - .13 * (on_line(s, 7.5, 14) - .5)
    half = np.interp(s, [6., 152., 168.], [1.72, 1.72, 2.05]) + .75 * (n1 - .5) + .45 * (n2 - .5)
    soil = (1. - smooth(-.32, .34, abs(q) - half)) * smooth(9., 17., s)
    seam = smooth(24., 46., s) * (1. - smooth(152., 166., s)) * smooth(.36, .52, on_line(s, 5.2, 15))
    soil *= 1. - .92 * seam * (1. - smooth(.10, .44, abs(q) - .22 * (n2 - .5)))
    wheel = np.exp(-((abs(q) - .78) / .20) ** 2)
    relief = (-.024 * wheel + .012 * np.exp(-(q / .3) ** 2)) * (1. - smooth(1.9, 2.3, abs(q))) * smooth(9., 17., s)
    return soil, wheel, relief


def apply(root, stage, scene, sources, studies):
    from scipy import ndimage
    from scipy.spatial import cKDTree
    from galata_route import route
    from galata_stage import VERTEX, positions, require, signature, store_mesh, unpack

    require(not any(n.startswith('GT_Blend_') for n in scene['meshes']), 'Galata blend is already applied')
    meshes, materials, actors = scene['meshes'], scene['materials'], scene['actors']
    scale = {n: np.array(materials[n]['color']) * MAPS[n] for n in MAPS}
    base_dir = root / 'Art/Scene'
    rng = np.random.default_rng(SEED)
    stats = {'seed': SEED}

    label, chain, trail, _ = route(studies)
    ridge, quay = label == 'Ridge', label == 'Quay'
    end = float(chain[ridge].max()) + .25
    total = chain + np.where(quay, end, 0.)      # chainage runs on past the ridge
    lower = (ridge & (chain >= ROAD_START)) | quay
    upper = ridge & (chain < ROAD_START + 6.)
    track, whole, rising = (Line(trail[k], total[k]) for k in (lower, ridge | quay, upper))
    leaving = ridge & (chain >= 6.) & (chain <= 172.)
    approach = Line(trail[leaving], total[leaving])
    cache = {}

    def load(name):
        if name not in cache:
            cache[name] = unpack(sources.get(name, base_dir / (name + '.regia')), meshes[name])
        return cache[name]

    def surfaces(rows, target):
        for r in rows:
            v, f = load(r[0])
            q = positions(v['pos'], r)
            for i, m in enumerate(meshes[r[0]]['materials']):
                target.add(q, f[f[:, 3] == i], m)

    ground_rows = [r for r in actors if 'Ground_' in r[0] and not meshes[r[0]]['proxy']
                   and r[0].startswith(('GT_P_', 'GT_R_', 'GT_W_', 'GT_F_'))]
    cover = Surface()
    surfaces([r for r in ground_rows if r[0].startswith(('GT_P_', 'GT_R_'))], cover)

    # ---- choose the old visual triangles to replace -----------------------
    bank_row, = [r for r in actors if r[0] == 'GT_Base_Sykai']
    require(list(bank_row[1:8]) == [0., 0., 0., 0., 1., 1., 1.], 'Old bank moved')
    v, f = load('GT_Base_Sykai')
    names = meshes['GT_Base_Sykai']['materials']
    require(set(names) == {'Upland', 'SykaiMeadow'}, 'Old bank surfaces changed')
    P = v['pos'].astype(float)
    pick = track.tree.query(P[f[:, :3], :2].mean(1))[0] < REACH
    pick &= P[f[:, :3], 2].max(1) > SEA - .3     # leave the sea bed alone

    def gather(pick):
        """Welded copy of the picked bank with its reflectance and normals."""
        old = Surface()
        old.add(P, f[pick], 'old')
        corner = f[pick, :3].ravel()
        base_colour = (v['rgba'][corner, :3] / 255.) * np.array([scale[n] for n in names])[np.repeat(f[pick, 3], 3)]
        _, first, inv = np.unique(np.round(P[corner], 4), axis=0, return_index=True, return_inverse=True)
        inv = inv.ravel()
        count = np.bincount(inv)[:, None]

        def pooled(x):
            return np.column_stack([np.bincount(inv, x[:, i]) for i in range(3)]) / count

        p = P[corner][first]
        extra = np.hstack((pooled(base_colour), pooled(v['normal'][corner].astype(float))))
        faces = inv.reshape(-1, 3)
        good = (faces[:, 0] != faces[:, 1]) & (faces[:, 1] != faces[:, 2]) & (faces[:, 2] != faces[:, 0])
        return old, p, faces[good], f[pick, 3][good], extra

    def raster(p, step=.25):
        lo = np.floor(p[:, :2].min(0)) - 2.
        shape = tuple(np.ceil((p[:, :2].max(0) + 2. - lo) / step).astype(int))
        gx, gy = np.meshgrid(np.arange(shape[0]), np.arange(shape[1]), indexing='ij')

        def read_at(field, xy, order=1):
            return ndimage.map_coordinates(np.asarray(field, float), ((xy - lo) / step).T, order=order, mode='nearest')

        return np.column_stack((gx.ravel(), gy.ravel())) * step + lo, shape, step, read_at

    def join(p, d, cover, old, default=None):
        """Seat the bank against approved ground. Returns height and edge distances."""
        grid, shape, step, read_at = raster(p)
        xy = p[:, :2]
        zc, zb = cover.drop(grid)[0].reshape(shape), old.drop(grid)[0].reshape(shape)
        over, both = np.isfinite(zc), np.isfinite(zc) & np.isfinite(zb)
        diff = np.zeros(shape)
        diff[both] = zc[both] - zb[both]
        # Deck and sea wall stand far above the bed. They need no shoulder.
        usable = both & (abs(diff) < .5) & (zb > SEA + .3)
        away, near = ndimage.distance_transform_edt(~usable, return_indices=True)
        lift = ndimage.gaussian_filter(diff[near[0], near[1]] - .014, 1.3)
        inside = ndimage.distance_transform_edt(over) * step
        low = ndimage.minimum_filter(np.where(over, zc, 1e3), 5)
        level = np.where(over, zc, 0.)[tuple(ndimage.distance_transform_edt(~over, return_indices=True)[1])]
        far, ins, under = read_at(away * step, xy), read_at(inside, xy), read_at(low, xy, 0)
        beside = 1. - smooth(0., 1.1, far)
        rise = read_at(lift, xy) * beside
        if default is not None:
            # Away from an edge, follow the floor that carries the visitor.
            zw = default.drop(grid)[0].reshape(shape)
            known = np.isfinite(zw) & np.isfinite(zb)
            gap = np.zeros(shape)
            gap[known] = np.clip(zw[known] - zb[known], -.12, .12)
            rise = rise + read_at(ndimage.gaussian_filter(gap, 1.), xy) * (1. - beside)
        z = p[:, 2] + rise * (1. - smooth(REACH - 30., REACH - 15., d))
        # Stay below every approved surface. The dip starts at its edge.
        covered = (ins > .2) & (under < 900.)
        # At the limit keep just under the turf, or the notches open as black holes.
        seat_z = read_at(level, xy) - .016
        deep = smooth(.45, 1.2, ins)
        z[covered] = np.minimum(z, seat_z + (under - .086 - seat_z) * deep)[covered]
        return z, far, ins, covered

    def shade_faces(p, faces, moved, old_normal):
        cross = -np.cross(p[faces[:, 1]] - p[faces[:, 0]], p[faces[:, 2]] - p[faces[:, 0]])
        solid = np.einsum('ij,ij->i', cross, cross) > 1e-13
        acc = np.column_stack([np.bincount(faces.ravel(), np.repeat(cross[:, i], 3), len(p)) for i in range(3)])
        acc /= np.maximum(1e-12, np.linalg.norm(acc, axis=1))[:, None]
        require(np.median(acc[:, 2]) > .8, 'Bank winding changed')
        return solid, np.where(moved[:, None], acc, old_normal)

    def write_mesh(name, p, faces, kind, normal, colour):
        verts, tris, start = [], [], 0
        slots = [m for m in (MEADOW, TRACK, 'SykaiMeadow', 'Upland') if np.any(kind == m)]
        for i, m in enumerate(slots):
            t = faces[kind == m]
            ids, local = np.unique(t.ravel(), return_inverse=True)
            a = np.zeros(len(ids), VERTEX)
            a['pos'], a['normal'] = p[ids], normal[ids]
            if m in UV:
                a['uv'] = (p[ids, :2] - RISE) * UV[m] + (0., 1.)
            else:
                a['uv'] = p[ids, :2] / (4.62963 if m == 'SykaiMeadow' else 4.12712)
            a['detail'] = a['uv']
            a['rgba'][:, :3] = np.clip(np.round(255. * colour[ids] / scale[m]), 12, 255)
            a['rgba'][:, 3] = 255
            verts.append(a)
            tris.append(np.c_[local.reshape(-1, 3) + start, np.full(len(t), i)])
            start += len(ids)
        path = stage / (name + '.regia')
        template = dict(meshes['GT_Base_Sykai'], materials=slots, proxy=False, cast=False, df=False)
        meshes[name] = store_mesh(path, template, np.concatenate(verts), np.vstack(tris).astype('<i4'), False)
        sources[name] = path
        actors.append([name, 0., 0., 0., 0., 1., 1., 1., 0., True, ''])
        return meshes[name]['triangles']

    old, p, faces, slot, extra = gather(pick)

    def edge_length(xy):
        return np.interp(track.tree.query(xy)[0], [0., 2.7, 3.6, 9., 24., 50., 84.],
                         [.27, .27, .5, .85, 1.5, 2.6, 5.5])

    p, faces, slot, extra = refine(p, faces, slot, extra, edge_length)
    # The quay turf has a toothed limit. Follow it closely enough to close each notch.
    quay_cover = Surface()
    surfaces([r for r in ground_rows if r[0] in ('GT_P_Ground_Bank', 'GT_P_Ground_PackLane')], quay_cover)
    around = np.arange(-6., 6.1, 1.) * .4

    def limit_length(xy):
        size = edge_length(xy)
        close = np.flatnonzero(track.tree.query(xy)[0] < 14.)
        offsets = np.array([(a, b) for a in around[::3] for b in around[::3]])
        hit = np.isfinite(quay_cover.drop((xy[close, None] + offsets).reshape(-1, 2))[0]).reshape(-1, len(offsets))
        size[close[hit.any(1) & ~hit.all(1)]] = .30
        return np.minimum(size, edge_length(xy))

    p, faces, slot, extra = refine(p, faces, slot, extra, limit_length)
    old_colour, old_normal = extra[:, :3], extra[:, 3:]
    old_normal = old_normal / np.linalg.norm(old_normal, axis=1)[:, None]

    # ---- height field that joins quay turf and rise ground ----------------
    xy = p[:, :2]
    s, side, d = track(xy)
    z, far, ins, covered = join(p, d, cover, old)

    # ---- the used pair of wheel lines -------------------------------------
    n1, n2, n3 = noise(xy, 1.9, 11), noise(xy, .62, 12), noise(xy, 11., 13)
    q = side - .13 * (on_line(s, 7.5, 14) - .5)
    half = np.interp(s, [ROAD_START, 542., 562., 684., 698.], [2., 1.95, 1.62, 1.62, 2.15])
    half = half + .75 * (n1 - .5) + .45 * (n2 - .5)
    soil = 1. - smooth(-.32, .34, abs(q) - half)
    # Growth survives between the wheels in broken lengths.
    seam = smooth(538., 558., s) * smooth(.36, .52, on_line(s, 5.2, 15))
    soil *= 1. - .92 * seam * (1. - smooth(.10, .44, abs(q) - .22 * (n2 - .5)))
    # Bare patches wander off the verge where animals pass.
    soil = np.maximum(soil, .8 * smooth(.71, .80, noise(xy, 2.6, 16)) * (1. - smooth(3., 9., d)))
    wheel = np.exp(-((abs(q) - .78) / .20) ** 2)
    relief = (-.024 * wheel + .012 * np.exp(-(q / .3) ** 2)) * (1. - smooth(1.9, 2.3, abs(q)))
    relief += .022 * (n2 - .5) * (1. - smooth(6., 11., d))
    z += np.where(covered, 0., relief * smooth(0., .8, far))

    # ---- reflectance and material -----------------------------------------
    blend = 1. - smooth(CORE, REACH - 6., d + 20. * (n3 - .5))
    grass = turf_colour(xy)
    # Meet the darker olive turf at the quay limit, then return to the hill mix.
    by_quay = np.isfinite(quay_cover.drop(xy)[0])
    beside = cKDTree(xy[by_quay]).query(xy)[0]
    grass += (np.array([.182, .150, .036]) * (.86 + .28 * n2)[:, None] - grass) * (
        .85 * (1. - smooth(.1, 2.6, beside + 1.2 * (n1 - .5))))[:, None]
    colour = old_colour + (grass - old_colour) * blend[:, None]
    colour += (soil_colour(xy) * (1. + .07 * wheel)[:, None] - colour) * soil[:, None]
    fc = p[faces].mean(1)[:, :2]
    kind = np.array(names, dtype=object)[slot]
    kind[blend[faces].mean(1) > .30 + .45 * noise(fc, 3.4, 17)] = MEADOW
    kind[soil[faces].mean(1) > .5] = TRACK
    moved = abs(z - p[:, 2]) > .001
    shoulder = float(abs(z - p[:, 2])[(far > .05) & ~covered].max())
    p = np.column_stack((xy, z))
    solid, normal = shade_faces(p, faces, moved, old_normal)

    # ---- floor for the closed pack lane shoulders --------------------------
    # The old floor has a trough here. Carry the feet on the visible bank.
    # Nothing is added over the lane, and existing colliders stay in place.
    feet = Surface()
    surfaces([r for r in actors if r[0] == 'GT_Base_Walk' or meshes[r[0]]['collision']
              and r[0].startswith('GT_P_Ground_')], feet)
    beside_lane = np.flatnonzero((s > end - 1.) & (d < 9.) & (z > SEA + .8))
    sink = np.full(len(p), -9.)
    sink[beside_lane] = z[beside_lane] - feet.drop(xy[beside_lane])[0]
    # Run on beneath the paving edge, or a narrow trench is left along it.
    free = ((d > LANE_EDGE) | (sink < -.008)) & (ins < 1.6) & (sink > -1.5) & (sink < .8)
    allowed = solid & free[faces].all(1)
    core = allowed & (sink[faces] > .010).any(1)
    ring_points = np.zeros(len(p), bool)
    ring_points[faces[core]] = True
    strip = faces[allowed & ring_points[faces].any(1)]
    require(len(strip) > 100, 'Missing pack lane shoulder')
    ids, local = np.unique(strip.ravel(), return_inverse=True)
    a = np.zeros(len(ids), VERTEX)
    a['pos'], a['normal'], a['rgba'] = p[ids], normal[ids], 255
    a['uv'] = a['detail'] = p[ids, :2] / 4.62963
    path = stage / 'GT_Blend_Walk_Verge.regia'
    template = dict(meshes['GT_Base_Walk'], materials=['SykaiMeadow'], proxy=True, cast=False, df=False)
    meshes['GT_Blend_Walk_Verge'] = store_mesh(path, template, a, np.c_[local.reshape(-1, 3),
                                                np.zeros(len(strip), int)].astype('<i4'), True)
    sources['GT_Blend_Walk_Verge'] = path
    verge_row = ['GT_Blend_Walk_Verge', 0., 0., 0., 0., 1., 1., 1., 0., True, '']
    stats['verge_floor'] = dict(triangles=len(strip), highest_m=round(float(sink[ids].max()), 3))
    del feet

    # Buried pieces cannot be seen and only cost fill rate.
    solid &= ~((ins[faces] > 2.2).all(1) & covered[faces].all(1))
    fs, _, fd = track(fc)
    tiles = np.where(fd < 8., np.digitize(fs, (620., end + 30.)), 3 + np.digitize(fs, (625., end + 20.)))
    stats['triangles'] = {}
    for i, n in enumerate(('RoadHigh', 'RoadLow', 'Landing', 'High', 'Low', 'Harbour')):
        use = solid & (tiles == i)
        stats['triangles'][n] = write_mesh('GT_Blend_Bank_' + n, p, faces[use], kind[use], normal, colour)
    actors.append(verge_row)

    # ---- from the wood to the rise -----------------------------------------
    up = approach.tree.query(P[f[:, :3], :2].mean(1))[0] < REACH
    require(not (up & pick).any(), 'The two road studies overlap')
    old, p, faces, slot, extra = gather(up)
    p, faces, slot, extra = refine(p, faces, slot, extra, lambda q: np.interp(
        approach.tree.query(q)[0], [0., 2.7, 3.6, 9., 24., 50., 84.], [.30, .30, .55, 1., 1.8, 3.2, 6.]))
    wood_rows = [r for r in ground_rows if r[0].startswith('GT_W_')
                 and approach.tree.query(r[1:3])[0] < REACH + 80.]
    farm_rows = [r for r in ground_rows if r[0].startswith('GT_F_')]
    wood = Surface()
    surfaces(wood_rows + farm_rows, wood)
    grid, shape, step, read_at = raster(p)
    margin = ndimage.distance_transform_edt(np.isfinite(wood.drop(grid)[0]).reshape(shape)) * step

    def opened(xy):
        """Positive where the wood ground gives way to the lane or the hill."""
        s, _, d = approach(xy)
        gate = smooth(9., 20., s)
        lane = (3.0 + 1.7 * (noise(xy, 2.4, 62) - .5)) * gate - 4. * (1. - gate) - d
        rim = 4.6 + 8. * (noise(xy, 6.5, 61) - .5) + 1.6 * (noise(xy, 1.3, 63) - .5) - read_at(margin, xy)
        rim = np.where(d < REACH - 14., rim, -9.)
        return np.maximum(lane, rim)

    kept, litter, litter_at = [r for r in farm_rows], [], []
    for row in wood_rows:
        source = row[0]
        meta = meshes[source]
        vw, fw = load(source)
        world = positions(vw['pos'], row)[:, :2]
        rate = np.array([np.array(materials[m]['color']) * WOOD[m[12:]] for m in meta['materials']])
        near = approach.tree.query(world)[0] < REACH
        if near.any() and (opened(world[near]) > -1.).any():
            values = np.hstack([vw[k].astype(float) for k in ('normal', 'uv', 'detail', 'rgba')])

            def cut_size(q):
                at = positions(np.column_stack((q, np.zeros(len(q)))), row)[:, :2]
                d = approach.tree.query(at)[0]
                size = np.full(len(q), 99.)
                close = np.flatnonzero(d < REACH - 10.)
                size[close[abs(opened(at[close])) < 1.3]] = 1.
                return np.where(size < 2., np.interp(d, [12., 40.], [.34, 1.]), size)

            q, fw2, slots, values = refine(vw['pos'].astype(float), fw[:, :3].astype(int), fw[:, 3], values, cut_size)
            at = positions(q, row)[:, :2]
            gone = opened(at[fw2].mean(1)) > 0.
            if gone.any() and not gone.all():
                cut = np.zeros(len(q), VERTEX)
                values[:, :3] /= np.linalg.norm(values[:, :3], axis=1)[:, None]
                cut['pos'], cut['normal'], cut['uv'], cut['detail'] = q, values[:, :3], values[:, 3:5], values[:, 5:7]
                cut['rgba'] = np.round(values[:, 7:])
                vw, fw = cut, np.c_[fw2, slots][~gone].astype('<i4')
                edge = np.cross(q[fw[:, 1]] - q[fw[:, 0]], q[fw[:, 2]] - q[fw[:, 0]])
                fw = fw[np.einsum('ij,ij->i', edge, edge) > 1e-13]
                alias = source.replace('GT_W_Ground_', 'GT_Blend_Wood_')
                path = stage / (alias + '.regia')
                meta = store_mesh(path, meta, vw, fw, False)
                meta['nanite'] = meshes[source]['nanite']
                meta['hash'] = signature(meta, path.read_bytes())
                meshes[alias], sources[alias] = meta, path
                cache[alias] = unpack(path, meta)
                row[0] = alias
                del sources[source]
                vw, fw = cache[alias]
                world = positions(vw['pos'], row)[:, :2]
            elif gone.all():
                # Too small a scrap to matter. Keep it rather than unplace an approved tile.
                pass
        kept.append(row)
        ids = np.unique(np.c_[np.repeat(fw[:, 3], 3), fw[:, :3].ravel()], axis=0)
        litter.append(vw['rgba'][ids[:, 1], :3] / 255. * rate[ids[:, 0]])
        litter_at.append(world[ids[:, 1]])
    litter, wood_tree = np.vstack(litter), cKDTree(np.vstack(litter_at))
    held = Surface()
    surfaces(kept + [r for r in ground_rows if r[0].startswith('GT_R_')], held)
    feet = Surface()
    surfaces([r for r in actors if r[0] == 'GT_Base_Walk' or r[0].startswith('GT_W_GroundWalk_')], feet)
    old_colour, old_normal = extra[:, :3], extra[:, 3:]
    old_normal = old_normal / np.linalg.norm(old_normal, axis=1)[:, None]
    xy = p[:, :2]
    s, side, d = approach(xy)
    z, far, ins, covered = join(p, d, held, old, feet)
    soil, wheel, relief = lane_soil(s, side, xy)
    n1, n2, n3 = noise(xy, 1.9, 11), noise(xy, .62, 12), noise(xy, 11., 13)
    relief = relief + .018 * (n2 - .5) * (1. - smooth(6., 11., d))
    z += np.where(covered, 0., relief * smooth(0., .8, far))
    from_wood, ids = wood_tree.query(xy, k=12)
    outside = from_wood[:, 0]
    dark = litter[ids].mean(1) * (.92 + .22 * n2)[:, None]
    grass = melt(dark, turf_colour(xy), smooth(0., 21., outside + 7. * (n1 - .5)))
    earth = melt(WOOD_SOIL * (.84 + .32 * n1)[:, None], soil_colour(xy), smooth(1., 42., outside))
    earth *= (1. + .07 * wheel)[:, None]
    soil = np.maximum(soil, .7 * smooth(.70, .80, noise(xy, 2.6, 16)) * (1. - smooth(3., 9., d)) * smooth(9., 17., s))
    blend = 1. - smooth(CORE, REACH - 6., d + 20. * (n3 - .5))
    colour = old_colour + (grass - old_colour) * blend[:, None]
    colour += (earth - colour) * soil[:, None]
    fc = p[faces].mean(1)[:, :2]
    kind = np.array(names, dtype=object)[slot]
    kind[blend[faces].mean(1) > .30 + .45 * noise(fc, 3.4, 17)] = MEADOW
    kind[soil[faces].mean(1) > .5] = TRACK
    moved = abs(z - p[:, 2]) > .001
    p = np.column_stack((xy, z))
    solid, normal = shade_faces(p, faces, moved, old_normal)
    solid &= ~((ins[faces] > 2.2).all(1) & covered[faces].all(1))
    fs, _, fd = approach(fc)
    tiles = np.where(fd < 8., np.digitize(fs, (88.,)), 2 + np.digitize(fs, (88.,)))
    for i, n in enumerate(('RoadWood', 'RoadHill', 'Wood', 'Hill')):
        use = solid & (tiles == i)
        stats['triangles'][n] = write_mesh('GT_Blend_Approach_' + n, p, faces[use], kind[use], normal, colour)
    del feet, held, wood, old

    path = stage / 'GT_Blend_Sykai.regia'
    meshes['GT_Blend_Sykai'] = store_mesh(path, meshes['GT_Base_Sykai'], v, f[~(pick | up)], False)
    sources['GT_Blend_Sykai'] = path
    bank_row[0] = 'GT_Blend_Sykai'
    del sources['GT_Base_Sykai']

    # ---- open the old green fade at both ends of the rise -----------------
    opened_lip = 0
    rise = Surface()
    surfaces([r for r in ground_rows if r[0].startswith('GT_R_')], rise)
    ring = np.array([(math.cos(a), math.sin(a)) for a in np.arange(12) * math.pi / 6])
    for row in ground_rows:
        source = row[0]
        if source not in ('GT_R_Ground_Track_1', 'GT_R_Ground_MeadowNear_1', 'GT_R_Ground_Track_4',
                          'GT_R_Ground_MeadowNear_4', 'GT_R_Ground_MeadowFar'):
            continue
        meta = meshes[source]
        vs, fr = load(source)
        vs = vs.copy()
        world = positions(vs['pos'], row)[:, :2]
        gap = np.minimum(track.tree.query(world)[0], approach.tree.query(world)[0])
        edge = np.zeros(len(world))
        want = np.flatnonzero(gap < REACH)
        for radius, value in ((7., .4), (5., .75), (3., 1.), (1.2, 1.)):
            hit = np.isfinite(rise.drop((world[want, None] + ring * radius).reshape(-1, 2))[0]).reshape(-1, 12)
            edge[want[~hit.all(1)]] = value
        edge *= 1. - smooth(CORE, REACH - 6., gap)
        for i, m in enumerate(meta['materials']):
            ids = np.unique(fr[fr[:, 3] == i][:, :3])
            goal = soil_colour(world[ids]) if m == TRACK else turf_colour(world[ids])
            if source.endswith('_1'):
                # Carry the earth lane through the old meadow lip.
                a, b, _ = approach(world[ids])
                goal += (soil_colour(world[ids]) - goal) * lane_soil(a, b, world[ids])[0][:, None]
            was = vs['rgba'][ids, :3].astype(float)
            # Only the faded rim is warmed. Interior meadow colour is approved.
            vs['rgba'][ids, :3] = np.round(was + (np.clip(255. * goal / scale[m], 12, 255) - was) * edge[ids, None])
        if source.endswith('_1'):
            # The meadow lip lay right across the lane. Show it as earth there.
            a, b, _ = approach(world)
            earth = lane_soil(a, b, world)[0] * (a < 170.) * (gap < 4.)
            meadow = np.array([m != TRACK for m in meta['materials']])[fr[:, 3]]
            turn = np.flatnonzero(meadow & (earth[fr[:, :3]].mean(1) > .5))
            opened_lip += len(turn)
            if len(turn):
                ids, local = np.unique(fr[turn, :3].ravel(), return_inverse=True)
                patch = vs[ids].copy()
                patch['rgba'][:, :3] = np.clip(np.round(255. * soil_colour(world[ids]) / scale[TRACK]), 12, 255)
                fr = fr.copy()
                fr[turn, :3] = local.reshape(-1, 3) + len(vs)
                meta = dict(meta, materials=list(meta['materials']))
                if TRACK not in meta['materials']:
                    meta['materials'].append(TRACK)
                fr[turn, 3] = meta['materials'].index(TRACK)
                fr = fr[np.argsort(fr[:, 3], kind='stable')]
                vs = np.concatenate((vs, patch))
        alias = source.replace('GT_R_Ground_', 'GT_Blend_Rise_')
        path = stage / (alias + '.regia')
        meshes[alias] = store_mesh(path, meta, vs, fr, False)
        sources[alias] = path
        row[0] = alias
        del sources[source]

    require(opened_lip > 0, 'Missing lane through the meadow lip')

    # ---- clear the way through the wood ------------------------------------
    # Low, soft plants that stood in the lane step to its side. Trees stay.
    cache.clear()
    seen = Surface()
    surfaces([r for r in actors if r[0].startswith(('GT_Blend_Approach_', 'GT_Blend_Wood_', 'GT_W_Ground_'))
              and not meshes[r[0]]['proxy']], seen)
    shifted = 0
    for r in actors:
        if not r[0].startswith(('GT_W_Bramble', 'GT_W_Fern')) or meshes[r[0]]['collision']:
            continue
        here, _, d = approach(np.array([r[1:3]]))
        crown = float(np.max(np.abs(np.array(meshes[r[0]]['bbox'])[:, :2])) * max(r[5:7]))
        if not 18. < here[0] < 172. or d[0] > 1.7 + .6 * crown:
            continue
        start = np.array(r[1:3])
        i = approach.tree.query(start)[1]
        across = np.array([-approach.t[i, 1], approach.t[i, 0]])
        ways = [start + across * k * j for j in np.arange(.2, 8., .2) for k in (1., -1.)]
        clear = approach.tree.query(np.array(ways))[0] > 1.75 + .6 * crown
        spot = ways[int(np.argmax(clear))]
        require(clear.any(), 'No room beside the lane for ' + r[0])
        rise_z = seen.drop(np.array([spot, start]))[0]
        r[1:4] = [round(float(spot[0]), 4), round(float(spot[1]), 4), round(float(r[3] + rise_z[0] - rise_z[1]), 4)]
        shifted += 1
    stats['understory_moved_from_lane'] = shifted
    del seen

    # ---- what the planting must respect ------------------------------------
    cache.clear()
    floor = Surface()
    surfaces(ground_rows + [r for r in actors if r[0].startswith(('GT_Blend_Bank_', 'GT_Blend_Approach_'))
                            or r[0] == 'GT_Blend_Sykai'], floor)
    blocks = Surface()
    low_xy, high_xy = whole.p.min(0) - REACH, whole.p.max(0) + REACH
    trunks, shrubs, others = [], [], []
    for r in actors:
        n, x, y = r[:3]
        m = meshes[n]
        if 'Ground_' in n or n.startswith('GT_Blend_') or n in (
                'GT_Path_Sykai', 'GT_Base_Walk', 'GT_Base_Slopes', 'GT_Base_Peninsula'):
            continue
        reach = max(abs(np.array(m['bbox'])[:, :2]).max(0) * np.array(r[5:7])) * 1.42
        if (np.array([x, y]) + reach < low_xy).any() or (np.array([x, y]) - reach > high_xy).any():
            continue
        if n.startswith('SykaiBush'):
            shrubs.append((x, y, reach / 1.42 * .72))
        elif n.startswith('DistantTree'):
            trunks.append((x, y, .55))
        elif m['collision'] or n.startswith(('GT_P_', 'GT_F_', 'Prospect', 'Sykai')) and not n.startswith(
                ('GT_P_Weed', 'GT_P_Leaf', 'GT_F_Verge')):
            va, fa = load(n)
            blocks.add(positions(va['pos'], r), fa, n)
        elif n.startswith(('GT_R_', 'GT_W_')):
            others.append((x, y))
    cache.clear()
    require(blocks.keep and shrubs and others, 'Incomplete surroundings beside the lane')
    posts = np.array(trunks + shrubs)
    post_tree, shade = cKDTree(posts[:, :2]), cKDTree(np.array(shrubs)[:, :2])
    grown = cKDTree(np.array(others))

    def slopes(xy, e=.35):
        g = [floor.drop(xy + o)[0] for o in ((e, 0.), (-e, 0.), (0., e), (0., -e))]
        ok = np.isfinite(g).all(0)
        g = np.where(ok, g, 0.)
        return np.column_stack((g[0] - g[1], g[2] - g[3])) / (2 * e), ok

    def seat(xy, radius):
        """Height, slope, surface and permission at every proposed root."""
        z, tag = floor.drop(xy)
        slope, ok = slopes(xy)
        ok &= (z > SEA + 1.1) & floor.among(tag, GROWING) & (np.linalg.norm(slope, axis=1) < np.where(floor.among(tag, ('GT_P_Turf',)), .85, .5))
        z = np.where(np.isfinite(z), z, -999.)
        radius = np.reshape(radius, (-1, 1, 1))
        points = xy[:, None] + np.concatenate((np.zeros((1, 2)), ring))[None] * radius
        high = blocks.drop(points.reshape(-1, 2))[0].reshape(len(xy), -1)
        ok &= ~(high > z[:, None] - .25).any(1)
        # Crowns stay off stone, stair and paving but may cross a turf edge.
        zr, tr = floor.drop((xy[:, None] + ring[None, ::2] * .62 * radius).reshape(-1, 2))
        ok &= floor.among(tr, GROWING + ('GT_P_Earth',)).reshape(len(xy), -1).all(1)
        ok &= (abs(zr.reshape(len(xy), -1) - z[:, None]) < .35 + .3 * radius[:, 0]).all(1)
        for i, close in enumerate(post_tree.query_ball_point(xy, 9.)):
            if ok[i] and close:
                a = posts[close]
                ok[i] = np.all(np.hypot(*(a[:, :2] - xy[i]).T) > a[:, 2] + .15)
        return z, slope, tag, ok

    # Exported variants carry a baked tilt. Recover it from approved rows.
    approved, families = {}, {}
    wanted = {n for group in (MIDS, FARS, TALLS, LOWS, SEAMS) for n, _ in group}
    for r in actors:
        if r[0].startswith('GT_R_') and r[0].rsplit('_', 1)[0][5:] in wanted:
            approved.setdefault(r[0], []).append(r)
    for n, group in approved.items():
        group = group[::max(1, len(group) // 40)]
        yaw = np.radians([r[4] for r in group])
        g, ok = slopes(np.array([r[1:3] for r in group]), .5)
        if ok.any():
            a, b = g.T
            own = np.column_stack((a * np.cos(yaw) + b * np.sin(yaw), b * np.cos(yaw) - a * np.sin(yaw)))[ok]
            families.setdefault(n.rsplit('_', 1)[0][5:], []).append((n, np.median(own, axis=0)))
    for n, _ in FRINGE:
        require('GT_W_' + n in meshes, 'Missing approved plant ' + n)
        families[n] = [('GT_W_' + n, np.zeros(2))]
    require(wanted == set(families) - {n for n, _ in FRINGE}, 'Missing approved plants ' + str(wanted - set(families)))
    added, planted = [], Counter()

    def place(zone, family, at, z, slope, k, radius, tries=9, flat=1.):
        best = None
        for yaw in rng.uniform(-math.pi, math.pi, tries):
            c, n = math.cos(yaw), math.sin(yaw)
            own = (slope[0] * c + slope[1] * n, slope[1] * c - slope[0] * n)
            for name, tilt in families[family]:
                err = math.hypot(own[0] - tilt[0], own[1] - tilt[1])
                if best is None or err < best[0]:
                    best = (err, name, yaw)
        tall = k * flat * float(rng.uniform(.88, 1.1))
        if best[0] * radius > .22:
            return
        added.append([best[1], round(float(at[0]), 4), round(float(at[1]), 4),
                      round(float(z) - .008 - .25 * best[0] * radius, 4), round(math.degrees(best[2]), 3),
                      round(k, 4), round(k, 4), round(tall, 4), KINDS[family.split('_')[0]][0], True, ''])
        planted[zone] += 1

    def sow(zone, xy, choice, size, lane, spare=None):
        kinds = np.array([c.split('_')[0] for c in choice])
        radius = np.array([KINDS[k][1] for k in kinds]) * size
        ok = whole.tree.query(xy)[0] - radius * .62 > lane
        if spare is not None:
            ok &= grown.query(xy)[0] > spare
        xy, choice, size, radius, kinds = xy[ok], choice[ok], size[ok], radius[ok], kinds[ok]
        if not len(xy):
            return
        z, slope, tag, ok = seat(xy, radius * .85)
        # Side paths stay open. Only creeping growth may take their margins.
        ok &= ~(floor.among(tag, (TRACK,)) & (whole.tree.query(xy)[0] > 3.4)
                & ~np.isin(kinds, ('TURF', 'WORNSET', 'ROSETTE')))
        for i in np.flatnonzero(ok):
            place(zone, choice[i], xy[i], z[i], slope[i], float(size[i]), float(radius[i]))

    def scatter(cell, seed, line, reach):
        """Jittered, warped roots around a line, so no rows survive."""
        a, b = line.p.min(0) - reach, line.p.max(0) + reach
        x, y = np.meshgrid(np.arange(a[0], b[0], cell), np.arange(a[1], b[1], cell))
        q = np.column_stack((x.ravel(), y.ravel()))
        q = q + rng.uniform(-.58, .58, q.shape) * cell
        q += cell * 1.2 * (np.column_stack((noise(q, 6., seed), noise(q, 6., seed + 1))) - .5)
        return q[line.tree.query(q)[0] < reach]

    def draw(options, wet):
        """Pick communities. High wet favours the names listed first."""
        names, weights = zip(*options)
        w = np.array(weights)[None] * np.exp(1.9 * (wet[:, None] - .5) * np.linspace(1., -1., len(names))[None])
        w = np.cumsum(w / w.sum(1)[:, None], axis=1)
        return np.array(names)[(rng.random(len(wet))[:, None] > w).sum(1).clip(0, len(names) - 1)]

    def moisture(xy):
        return np.clip(.5 - 1.25 * (noise(xy, 11., 13) - .5) + .35 * (1. - smooth(2., 6., shade.query(xy)[0])), 0., 1.)

    def speck(q, amount):
        return amount * (rng.random(len(q)) - .5)

    # ---- planting ----------------------------------------------------------
    # Hillside: broad mixed patches with real gaps between them.
    q = scatter(2.22, 31, track, 58.)
    d = track.tree.query(q)[0]
    q = q[(d > 3.4) & (noise(q, 7.5, 32) + speck(q, .16) > np.interp(d, [3., 12., 40., 58.], [.43, .39, .45, .55]))]
    size = .56 + .46 * smooth(3., 12., track.tree.query(q)[0]) * (.6 + .6 * noise(q, 5., 33))
    sow('hillside', q, draw(MIDS, moisture(q)), np.clip(size * rng.uniform(.8, 1.12, len(q)), .42, 1.12), 2.3, .55)
    # Outer hill: sparse drifts carry the change of cover into the old turf.
    q = scatter(3.8, 35, track, 92.)
    d = track.tree.query(q)[0]
    q = q[(d > 50.) & (noise(q, 14., 36) + speck(q, .2) > np.interp(d, [50., 92.], [.42, .62]))]
    sow('outer hill', q, draw(FARS, moisture(q)), rng.uniform(.5, .88, len(q)), 4., 1.)
    # Lane shoulders: knots of tall and low growth, never a hedge.
    q = scatter(.60, 41, track, 9.)
    d = track.tree.query(q)[0]
    tall = (d > 2.1) & (noise(q, 2.3, 42) + speck(q, .22) > np.interp(d, [2., 3., 9.], [.69, .62, .70]))
    a = q[tall]
    size = rng.uniform(.62, 1.02, len(a)) * np.interp(d[tall], [2., 3.4], [.62, 1.])
    sow('lane knots', a, draw(TALLS, moisture(a)), size, 1.92)
    a = q[(d > 1.7) & ~tall & (d < 5.8) & (noise(q, 1.5, 43) > np.interp(d, [1.7, 2.8, 5.8], [.60, .49, .62]))]
    sow('lane turf', a, draw(LOWS, moisture(a)), rng.uniform(.55, 1.05, len(a)), 1.62)
    # Fray the toothed turf limit with small mixed growth.
    q = scatter(.41, 45, track, 9.)
    on_turf = floor.among(floor.drop(q)[1], ('GT_P_Turf',))
    a = q[on_turf & (noise(q, 1.7, 46) + speck(q, .3) > .37)]
    mix = LOWS + [('CLUMP_Lush_B', 1.8), ('CLUMP_Mixed_C', 1.2), ('TALL_Grass_D', .9)]
    sow('quay turf limit', a, draw(mix, moisture(a)), rng.uniform(.5, .92, len(a)), 1.8)
    # Existing shrubs gather rank growth, heavier on one side.
    a = []
    for x, y, r in shrubs:
        if track.tree.query((x, y))[0] < 75.:
            bare = rng.uniform(-math.pi, math.pi)
            for t in rng.uniform(-math.pi, math.pi, int(4 + 2.2 * r)):
                if math.cos(t - bare) < .55:
                    reach = r + abs(rng.normal(.45, .4)) + .2
                    a.append((x + reach * math.cos(t), y + reach * math.sin(t)))
    a = np.array(a)
    sow('shrub feet', a, draw(TALLS[:9], np.clip(moisture(a) + .1, 0, 1)), rng.uniform(.66, 1.12, len(a)), 2.)

    # Rise verge: break the bare metre beside the approved planting.
    q = scatter(.62, 51, rising, 6.2)
    s, _, d = rising(q)
    crossing = abs(s - 192.) < 5.
    need = np.interp(s, [0., 150., 185., 430., 540.], [.655, .64, .60, .60, .61]) + .035 * smooth(3.5, 6., d)
    tall = (d > 2.25) & (noise(q, 2.1, 52) + speck(q, .2) > need) & (abs(s - 438.5) > 4.) & ~crossing
    a = q[tall]
    size = rng.uniform(.62, 1.04, len(a)) * np.interp(d[tall], [2.2, 3.4], [.66, 1.])
    sow('rise knots', a, draw(TALLS, moisture(a)), size, 2.02, .24)
    a = q[(d > 1.95) & (d < 4.) & ~tall & (noise(q, 1.4, 53) > .535) & ~crossing]
    sow('rise turf', a, draw(LOWS, moisture(a)), rng.uniform(.5, .98, len(a)), 1.8, .22)

    # Between wood and rise: the same hillside, thinning into fern and litter.
    def in_wood(q):
        return wood_tree.query(q)[0] < .5

    q = scatter(2.75, 61, approach, 58.)
    d = approach.tree.query(q)[0]
    q = q[(d > 3.4) & (noise(q, 7.5, 32) + speck(q, .16) > np.interp(d, [3., 12., 40., 58.], [.44, .41, .48, .58]))]
    q = q[~in_wood(q)]
    size = .56 + .46 * smooth(3., 12., approach.tree.query(q)[0]) * (.6 + .6 * noise(q, 5., 33))
    sow('approach hillside', q, draw(MIDS, moisture(q)), np.clip(size * rng.uniform(.8, 1.12, len(q)), .42, 1.12), 2.3, .6)
    q = scatter(5., 65, approach, 92.)
    d = approach.tree.query(q)[0]
    q = q[(d > 50.) & (noise(q, 14., 36) + speck(q, .2) > np.interp(d, [50., 92.], [.45, .64]))]
    q = q[~in_wood(q)]
    sow('approach outer hill', q, draw(FARS, moisture(q)), rng.uniform(.5, .88, len(q)), 4., 1.2)
    q = scatter(.72, 71, approach, 9.)
    s, _, d = approach(q)
    q, d = q[(s > 22.) & (s < 162.)], d[(s > 22.) & (s < 162.)]
    tall = (d > 2.1) & (noise(q, 2.3, 72) + speck(q, .22) > np.interp(d, [2., 3., 9.], [.69, .62, .70]))
    a = q[tall]
    size = rng.uniform(.62, 1.02, len(a)) * np.interp(d[tall], [2., 3.4], [.62, 1.])
    sow('approach knots', a, draw(TALLS, moisture(a)), size, 1.95, .25)
    a = q[(d > 1.7) & ~tall & (d < 5.) & (noise(q, 1.5, 73) > np.interp(d, [1.7, 2.8, 5.], [.60, .50, .63]))]
    sow('approach turf', a, draw(LOWS, moisture(a)), rng.uniform(.55, 1.05, len(a)), 1.65, .2)
    # The old square limit of the wood becomes a loose fern and grass edge.
    q = scatter(1.05, 75, approach, 46.)
    fringe = opened(q)
    a = q[(fringe > -1.5) & (fringe < 2.6) & (noise(q, 2.6, 76) + speck(q, .3) > .50)
          & (approach(q)[0] > 18.) & (approach.tree.query(q)[0] > 2.1)]
    sow('wood edge', a, draw(FRINGE, moisture(a)), rng.uniform(.7, 1.15, len(a)), 1.9, .25)

    # Broken low growth between the wheels, to the first quay bend.
    at = np.arange(4., end + 30., .29)
    limit = np.interp(at, [0., 536., 560., 690., end + 8., end + 30.], [.585, .585, .45, .45, .53, .75])
    at = at[(on_line(at, 5.2, 15) + speck(at, .16) > limit) & (abs(at - 192.) > 5.)]
    i = np.minimum(np.searchsorted(whole.s, at), len(whole.s) - 1)
    offset = rng.normal(0., .15, len(at)) + .13 * (on_line(at, 7.5, 14) - .5)
    a = np.column_stack([np.interp(at, whole.s, whole.p[:, j]) for j in (0, 1)])
    a += np.c_[-whole.t[i, 1], whole.t[i, 0]] * offset[:, None]
    z, slope, tag, _ = seat(a, np.full(len(a), .16))
    # The pack lane surface is earth here. This narrow seam is the only growth on it.
    ok = floor.among(tag, GROWING + ('GT_P_Earth',)) & (blocks.drop(a)[0] < z + .04)
    for i, family in enumerate(draw(SEAMS, moisture(a))):
        if ok[i]:
            place('centre seam', family, a[i], z[i], slope[i], float(rng.uniform(.42, .74)), .16, flat=.85)

    require(len(added) < 15500, f'Planting exceeds its allowance: {len(added)} {dict(planted)}')
    actors.extend(added)
    stats.update(rows=len(added), planted=dict(planted), replaced_bank_triangles=int((pick | up).sum()),
                 placed_foliage_triangles=int(sum(meshes[r[0]]['triangles'] for r in added)),
                 largest_shoulder_m=round(shoulder, 3))
    return stats

"""Street and shop props with convex collision hulls, for physics.
Run:  blender -b --factory-startup -P build_props.py -- [render]
Writes ..\\<Name>.glb (mesh + UCX_<Name>_NN hulls), ..\\props.json, ..\\Props.blend
and, with "render", ..\\Preview\\*.jpg.
Frame: metres, +Z up, origin at the centre of the base.
"""
import bpy
import bmesh
import json
import math
import os
import random
import sys
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, '..'))
TEX = os.path.join(OUT, 'Textures')
TILE = 0.40
PI = math.pi
RND = random.Random(1150)
MATS = {}


def out_group():
    ng = bpy.data.node_groups.get('glTF Material Output')
    if ng is None:
        ng = bpy.data.node_groups.new('glTF Material Output', 'ShaderNodeTree')
        ng.interface.new_socket(name='Occlusion', in_out='INPUT', socket_type='NodeSocketFloat')
        ng.nodes.new('NodeGroupInput')
    return ng


def pbr(name):
    if name in MATS:
        return MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes['Principled BSDF']

    def img(suffix, colour):
        n = nt.nodes.new('ShaderNodeTexImage')
        n.image = bpy.data.images.load(os.path.join(TEX, f'{name}_{suffix}.png'), check_existing=True)
        n.image.colorspace_settings.name = 'sRGB' if colour else 'Non-Color'
        return n
    nt.links.new(img('BaseColor', True).outputs['Color'], bsdf.inputs['Base Color'])
    sep = nt.nodes.new('ShaderNodeSeparateColor')
    nt.links.new(img('ORM', False).outputs['Color'], sep.inputs[0])
    nt.links.new(sep.outputs[1], bsdf.inputs['Roughness'])
    nt.links.new(sep.outputs[2], bsdf.inputs['Metallic'])
    og = nt.nodes.new('ShaderNodeGroup')
    og.node_tree = out_group()
    nt.links.new(sep.outputs[0], og.inputs[0])
    nm = nt.nodes.new('ShaderNodeNormalMap')
    nt.links.new(img('Normal', False).outputs['Color'], nm.inputs['Color'])
    nt.links.new(nm.outputs['Normal'], bsdf.inputs['Normal'])
    MATS[name] = m
    return m


class B:
    """Mesh under construction: vertices, faces with UVs, and a hull group per vertex."""

    def __init__(self):
        self.v, self.g, self.f = [], [], []
        self.grp = 0
        self.M = Matrix.Identity(4)

    def vert(self, p):
        self.v.append(self.M @ Vector(p))
        self.g.append(self.grp)
        return len(self.v) - 1

    def face(self, idx, mat, uvs):
        self.f.append((tuple(idx), mat, tuple(uvs)))

    # -- solids of revolution about local Z ---------------------------------
    def lathe(self, prof, mat, segs=20, M=None, warp=None, grain_v=False, nrep=None, voff=0.0, planar=False):
        M = M or Matrix.Identity(4)
        rmax = max(r for r, z in prof)
        nrep = nrep or max(1, round(2 * PI * rmax / TILE))
        rows, vs = [], [0.0]
        for i, (r, z) in enumerate(prof):
            if i:
                vs.append(vs[-1] + math.hypot(r - prof[i - 1][0], z - prof[i - 1][1]) / TILE)
            if r < 1e-6:
                p = Vector((0, 0, z))
                rows.append([self.vert(M @ (warp(p, 0.0) if warp else p))])
            else:
                row = []
                for j in range(segs):
                    a = 2 * PI * j / segs
                    p = Vector((r * math.cos(a), r * math.sin(a), z))
                    row.append(self.vert(M @ (warp(p, a) if warp else p)))
                rows.append(row)

        def uv(i, j):
            if planar:                                           # boards sawn across the disc
                a = 2 * PI * j / segs
                return (prof[i][0] * math.cos(a) / TILE, prof[i][0] * math.sin(a) / TILE + prof[i][1])
            u, v = nrep * j / segs, vs[i] + voff
            return (v, u) if grain_v else (u, v)
        for i in range(len(prof) - 1):
            a, b = rows[i], rows[i + 1]
            for j in range(segs):
                k = (j + 1) % segs
                if len(a) == 1 and len(b) == 1:
                    continue
                if len(a) == 1:
                    self.face((a[0], b[k], b[j]), mat, (uv(i, j + .5), uv(i + 1, j + 1), uv(i + 1, j)))
                elif len(b) == 1:
                    self.face((a[j], a[k], b[0]), mat, (uv(i, j), uv(i, j + 1), uv(i + 1, j + .5)))
                else:
                    self.face((a[j], a[k], b[k], b[j]), mat, (uv(i, j), uv(i, j + 1), uv(i + 1, j + 1), uv(i + 1, j)))

    # -- round bar along a path ----------------------------------------------
    def tube(self, pts, rad, mat, segs=8, caps=True, squash=1.0):
        pts = [Vector(p) for p in pts]
        n = len(pts)
        rad = rad if isinstance(rad, (list, tuple)) else [rad] * n
        tans = []
        for i in range(n):
            t = pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]
            tans.append(t.normalized())
        ref = Vector((0, 0, 1)) if abs(tans[0].z) < 0.9 else Vector((1, 0, 0))
        nrm = (ref - tans[0] * ref.dot(tans[0])).normalized()
        rows, ls = [], [0.0]
        for i in range(n):
            if i:
                ls.append(ls[-1] + (pts[i] - pts[i - 1]).length / TILE)
                nrm = (nrm - tans[i] * nrm.dot(tans[i])).normalized()
            bi = tans[i].cross(nrm)
            rows.append([self.vert(pts[i] + rad[i] * (math.cos(2 * PI * j / segs) * nrm
                                                    + squash * math.sin(2 * PI * j / segs) * bi)) for j in range(segs)])
        w = 2 * PI * max(rad) / TILE
        for i in range(n - 1):
            a, b = rows[i], rows[i + 1]
            for j in range(segs):
                k = (j + 1) % segs
                self.face((a[j], a[k], b[k], b[j]), mat,
                          ((ls[i], w * j / segs), (ls[i], w * (j + 1) / segs), (ls[i + 1], w * (j + 1) / segs), (ls[i + 1], w * j / segs)))
        if caps:
            for end, row, flip in ((0, rows[0], True), (n - 1, rows[-1], False)):
                c = self.vert(pts[end])
                for j in range(segs):
                    k = (j + 1) % segs
                    tri = (c, row[k], row[j]) if flip else (c, row[j], row[k])
                    self.face(tri, mat, ((0.5, 0.5), (0.52, 0.5), (0.5, 0.52)))

    # -- plank ----------------------------------------------------------------
    def box(self, c, size, mat, R=None, grain=None):
        R = R or Matrix.Identity(3)
        c = Vector(c)
        h = [s / 2 for s in size]
        grain = max(range(3), key=lambda i: size[i]) if grain is None else grain
        o = (RND.random(), RND.random())
        vid = {}
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    vid[(sx, sy, sz)] = self.vert(c + R @ Vector((sx * h[0], sy * h[1], sz * h[2])))
        for ax in range(3):
            a1, a2 = [i for i in range(3) if i != ax]
            for s in (-1, 1):
                def corner(p, q):
                    k = [0, 0, 0]
                    k[ax], k[a1], k[a2] = s, p, q
                    return tuple(k)
                loop = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
                if s < 0:
                    loop.reverse()
                uax = a1 if (a1 == grain or (a2 != grain and size[a1] >= size[a2])) else a2
                vax = a2 if uax == a1 else a1
                uvs = []
                for p, q in loop:
                    d = {a1: p, a2: q}
                    uvs.append((o[0] + d[uax] * h[uax] / TILE, o[1] + d[vax] * h[vax] / TILE + 0.37 * ax))
                self.face([vid[corner(p, q)] for p, q in loop], mat, uvs)

    def beam(self, p0, p1, w, d, mat, up=(0, 0, 1)):
        p0, p1 = Vector(p0), Vector(p1)
        x = (p1 - p0).normalized()
        up = Vector(up)
        if abs(x.dot(up)) > 0.95:
            up = Vector((0, 1, 0))
        y = up.cross(x).normalized()
        z = x.cross(y)
        R = Matrix((x, y, z)).transposed()
        self.box((p0 + p1) / 2, ((p1 - p0).length, w, d), mat, R, grain=0)

    def ring(self, r, z, rad, mat, segs=20, tsegs=6):
        pts = [(r * math.cos(2 * PI * j / segs), r * math.sin(2 * PI * j / segs), z) for j in range(segs + 1)]
        self.tube(pts, rad, mat, tsegs, caps=False)


def arc(p0, pm, p1, n=10):
    p0, pm, p1 = Vector(p0), Vector(pm), Vector(p1)
    c = 2 * pm - (p0 + p1) / 2                       # control point so the curve passes through pm
    return [(1 - t) ** 2 * p0 + 2 * t * (1 - t) * c + t * t * p1 for t in (i / n for i in range(n + 1))]


def band(b, r0, r1, z0, z1, mat, t=0.004, segs=20):
    b.lathe([(r0, z0 - 0.001), (r0 + t, z0), (r1 + t, z1), (r1, z1 + 0.001)], mat, segs)


# ============================== the props ==================================
def amphora_tall():
    b = B()
    b.lathe([(0, 0), (0.045, 0.004), (0.085, 0.05), (0.122, 0.16), (0.146, 0.30), (0.150, 0.38), (0.135, 0.45),
             (0.09, 0.505), (0.048, 0.535), (0.040, 0.60), (0.050, 0.625), (0.052, 0.635), (0.038, 0.632),
             (0.033, 0.56), (0, 0.545)], 'Clay', 24)
    for s in (-1, 1):
        b.tube(arc((s * 0.128, 0, 0.455), (s * 0.135, 0, 0.70), (s * 0.040, 0, 0.60), 12), 0.021, 'Clay', 8, squash=0.7)
    return b


def amphora_round():
    b = B()
    b.lathe([(0, 0), (0.05, 0.003), (0.10, 0.04), (0.132, 0.12), (0.135, 0.19), (0.115, 0.26), (0.07, 0.305),
             (0.042, 0.325), (0.040, 0.36), (0.050, 0.375), (0.036, 0.372), (0.032, 0.33), (0, 0.32)], 'Clay', 24)
    for s in (-1, 1):
        b.tube(arc((s * 0.118, 0, 0.25), (s * 0.115, 0, 0.375), (s * 0.042, 0, 0.355), 10), 0.017, 'Clay', 8, squash=0.7)
    return b


def jug():
    b = B()
    b.lathe([(0, 0), (0.05, 0), (0.055, 0.008), (0.085, 0.06), (0.09, 0.10), (0.07, 0.155), (0.04, 0.19),
             (0.038, 0.225), (0.048, 0.245), (0.042, 0.243), (0.032, 0.20), (0.06, 0.15), (0.078, 0.10),
             (0.045, 0.012), (0, 0.012)], 'ClayPale', 20)
    b.tube(arc((0.082, 0, 0.125), (0.115, 0, 0.215), (0.044, 0, 0.235), 10), 0.011, 'ClayPale', 6, squash=0.6)
    return b


def cup(r=0.04, h=0.075, mat='ClayPale'):
    b = B()
    b.lathe([(0, 0), (r * 0.55, 0), (r * 0.6, h * 0.08), (r * 0.9, h * 0.5), (r, h), (r - 0.004, h),
             (r * 0.8, h * 0.5), (r * 0.5, h * 0.12), (0, h * 0.12)], mat, 16)
    return b


def bowl():
    b = B()
    b.lathe([(0, 0.004), (0.035, 0.004), (0.035, 0), (0.042, 0), (0.044, 0.012), (0.085, 0.04), (0.105, 0.072),
             (0.100, 0.072), (0.08, 0.044), (0.04, 0.02), (0, 0.018)], 'ClayPale', 20)
    return b


def cooking_pot():
    b = B()
    b.lathe([(0, 0), (0.05, 0.004), (0.095, 0.04), (0.118, 0.09), (0.112, 0.135), (0.092, 0.158), (0.105, 0.178),
             (0.098, 0.178), (0.085, 0.158), (0.104, 0.13), (0.108, 0.09), (0.088, 0.045), (0, 0.012)], 'Clay', 20)
    for s in (-1, 1):
        b.tube(arc((s * 0.112, 0, 0.125), (s * 0.135, 0, 0.155), (s * 0.100, 0, 0.172), 8), 0.009, 'Clay', 6)
    return b


def basket(r=0.21, h=0.30, handle=True):
    b = B()
    b.lathe([(0, 0), (r * 0.70, 0), (r * 0.80, h * 0.06), (r * 0.98, h * 0.95), (r, h), (r - 0.014, h),
             (r * 0.94 - 0.014, h * 0.9), (r * 0.76, h * 0.1), (0, h * 0.08)], 'Wicker', 24)
    b.ring(r - 0.005, h, 0.012, 'Wicker', 24)
    b.ring(r * 0.74, 0.008, 0.010, 'Wicker', 24)
    if handle:
        b.tube(arc((-r + 0.005, 0, h), (0, 0, h + r * 0.95), (r - 0.005, 0, h), 14), 0.011, 'Wicker', 6)
    return b


def sack():
    b = B()

    def warp(p, a):
        k = 1 + 0.07 * math.sin(3 * a + 1.0) * math.sin(9 * p.z + 0.5) + 0.04 * math.sin(5 * a + 2 * p.z * 10)
        sag = 1 + 0.25 * max(0.0, 0.25 - p.z)
        return Vector((p.x * 1.15 * k * sag, p.y * 0.86 * k * sag, p.z + 0.012 * math.sin(2 * a) * (p.z > 0.5)))
    b.lathe([(0, 0), (0.12, 0.0), (0.17, 0.03), (0.195, 0.12), (0.20, 0.25), (0.19, 0.40), (0.15, 0.52),
             (0.08, 0.59), (0.045, 0.615), (0.04, 0.63), (0.06, 0.66), (0.09, 0.70), (0.07, 0.69), (0, 0.64)],
            'Sackcloth', 24, warp=warp)
    b.ring(0.046, 0.626, 0.007, 'Straw', 12, 5)
    return b


def box_wooden():
    b = B()
    L, W, H, t = 0.62, 0.42, 0.34, 0.022
    b.box((0, 0, t / 2), (L, W, t), 'Wood')
    for s in (-1, 1):
        for k in range(2):                                           # two boards per side, a gap between
            z = t + (H - t) * (0.25 + 0.5 * k)
            b.box((0, s * (W - t) / 2, z), (L, t, (H - t) / 2 - 0.004), 'Wood')
            b.box((s * (L - t) / 2, 0, z), (t, W - 2 * t, (H - t) / 2 - 0.004), 'Wood', grain=1)
        for e in (-1, 1):
            b.box((e * (L / 2 - 0.07), s * (W / 2 + 0.008), H / 2 + 0.01), (0.05, 0.016, H - 0.03), 'WoodPale', grain=2)
    return b


def stool():
    b = B()
    b.lathe([(0, 0.385), (0.15, 0.385), (0.165, 0.395), (0.165, 0.418), (0.155, 0.425), (0, 0.418)], 'Wood', 20)
    for k in range(3):
        a = 2 * PI * k / 3 + 0.3
        b.grp = 0
        b.tube([(0.10 * math.cos(a), 0.10 * math.sin(a), 0.39), (0.20 * math.cos(a), 0.20 * math.sin(a), 0.0)],
               [0.022, 0.017], 'WoodPale', 8)
    return b


def bench():
    b = B()
    b.box((0, 0, 0.44), (1.5, 0.29, 0.042), 'Wood')
    for s in (-1, 1):
        b.box((s * 0.58, 0, 0.21), (0.04, 0.26, 0.42), 'Wood', grain=2)
    b.box((0, 0, 0.20), (1.2, 0.03, 0.07), 'WoodPale')
    return b


def trestle_table():
    b = B()
    for k in range(3):
        b.box((RND.uniform(-0.012, 0.012), (k - 1) * 0.252, 0.742 + 0.002 * (k % 2)), (1.9, 0.246, 0.036), 'Wood')
    for g, s in ((1, -1), (2, 1)):
        b.grp = g
        x = s * 0.68
        b.beam((x, -0.36, 0.695), (x, 0.36, 0.695), 0.06, 0.06, 'WoodPale')
        for sy in (-1, 1):
            for sx in (-1, 1):
                b.beam((x + sx * 0.03, sy * 0.28, 0.67), (x + sx * 0.20, sy * 0.33, 0.0), 0.05, 0.045, 'WoodPale')
        b.beam((x - 0.14, 0, 0.25), (x + 0.14, 0, 0.25), 0.03, 0.05, 'WoodPale', up=(0, 1, 0))
        for sx in (-1, 1):
            b.beam((x + sx * 0.137, -0.31, 0.25), (x + sx * 0.137, 0.31, 0.25), 0.03, 0.05, 'WoodPale')
    b.grp = 0
    return b


def bucket():
    b = B()
    b.lathe([(0, 0), (0.125, 0), (0.150, 0.30), (0.136, 0.30), (0.114, 0.022), (0, 0.022)], 'WoodPale', 20, grain_v=True)
    band(b, 0.130, 0.134, 0.05, 0.085, 'Iron')
    band(b, 0.144, 0.147, 0.225, 0.26, 'Iron')
    b.tube(arc((-0.146, 0, 0.285), (0, 0, 0.46), (0.146, 0, 0.285), 14), 0.008, 'Straw', 6)
    return b


def barrel():
    b = B()
    H, r0, r1 = 0.62, 0.165, 0.215
    prof = [(0, 0.025), (r0 - 0.02, 0.025), (r0 - 0.02, 0), (r0, 0)]
    for i in range(1, 10):
        t = i / 10
        prof.append((r0 + (r1 - r0) * math.sin(PI * t), H * t))
    prof += [(r0, H), (r0 - 0.02, H), (r0 - 0.02, H - 0.025), (0, H - 0.025)]
    b.lathe(prof, 'Wood', 24, grain_v=True)
    for t in (0.08, 0.26, 0.74, 0.92):
        r = r0 + (r1 - r0) * math.sin(PI * t)
        b.ring(r + 0.004, H * t, 0.011, 'WoodPale', 24, 6)
    return b


def bread_loaf():
    b = B()

    def warp(p, a):
        k = 1 + 0.05 * math.sin(2 * a + 0.7) + 0.03 * math.sin(5 * a)
        return Vector((p.x * k, p.y * k, p.z * (1 + 0.08 * math.sin(3 * a))))
    b.lathe([(0, 0), (0.085, 0.0), (0.112, 0.014), (0.122, 0.036), (0.108, 0.060), (0.06, 0.078), (0, 0.082)],
            'Bread', 20, warp=warp)
    return b


def melon():
    b = B()
    M = Matrix.Translation((0, 0, 0.105)) @ Matrix.Rotation(PI / 2, 4, 'Y') @ Matrix.Translation((0, 0, -0.135))
    prof = [(0.105 * math.sin(PI * i / 12), 0.135 - 0.135 * math.cos(PI * i / 12)) for i in range(13)]
    prof[0], prof[-1] = (0, 0), (0, 0.27)
    b.lathe(prof, 'Melon', 30, M=M, nrep=1,
            warp=lambda p, a: Vector((p.x * (1 + 0.03 * math.cos(10 * a)), p.y * (1 + 0.03 * math.cos(10 * a)), p.z)))
    b.tube([(-0.135, 0, 0.105), (-0.150, 0, 0.112), (-0.160, 0.004, 0.125)], [0.006, 0.005, 0.004], 'WoodPale', 5)
    return b


def fish():
    b = B()
    T = 0.36                                                            # thickness / depth of the body
    M = Matrix(((0, 0, 1, -0.17), (1, 0, 0, 0), (0, 1, 0, 0.05 * T + 0.002), (0, 0, 0, 1)))
    b.lathe([(0, 0), (0.016, 0.008), (0.036, 0.05), (0.050, 0.12), (0.044, 0.20), (0.024, 0.27), (0.009, 0.305),
             (0, 0.31)], 'Fish', 16, M=M, nrep=1, warp=lambda p, a: Vector((p.x, p.y * T, p.z)))
    z = 0.05 * T + 0.002
    q = [b.vert(p) for p in ((0.130, 0, z), (0.185, 0.050, z), (0.168, 0, z), (0.185, -0.050, z))]
    uv = ((0.9, 0.1), (1.0, 0.0), (0.95, 0.1), (1.0, 0.2))
    b.face(q, 'Fish', uv)
    b.face(q[::-1], 'Fish', uv[::-1])
    return b


def oil_lamp():
    b = B()
    b.lathe([(0, 0), (0.036, 0), (0.032, 0.010), (0.016, 0.020), (0.016, 0.034), (0.048, 0.046), (0.056, 0.066),
             (0.051, 0.066), (0.044, 0.050), (0, 0.044)], 'ClayPale', 16,
            warp=lambda p, a: Vector((p.x * (1 + 0.35 * max(0, math.cos(a)) ** 6 * (p.z > 0.04)), p.y, p.z)))
    b.tube(arc((-0.050, 0, 0.060), (-0.078, 0, 0.045), (-0.040, 0, 0.040), 8), 0.005, 'ClayPale', 5)
    return b


def balance():
    b = B()
    b.box((0, 0, 0.0125), (0.24, 0.12, 0.025), 'Wood')
    b.tube([(0, 0, 0.025), (0, 0, 0.40)], [0.010, 0.007], 'Bronze', 8)
    b.lathe([(0, 0.40), (0.012, 0.405), (0.006, 0.42), (0, 0.425)], 'Bronze', 8)
    b.beam((-0.18, 0, 0.385), (0.18, 0, 0.385), 0.007, 0.012, 'Bronze')
    for s, dz in ((-1, 0.0), (1, 0.018)):
        x, zp = s * 0.172, 0.10 + dz
        b.lathe([(0, 0.004), (0.035, 0), (0.058, 0.012), (0.060, 0.016), (0.035, 0.006), (0, 0.009)], 'Bronze', 16,
                M=Matrix.Translation((x, 0, zp)))
        for k in range(3):
            a = 2 * PI * k / 3 + 0.5
            b.tube([(x, 0, 0.380), (x + 0.058 * math.cos(a), 0.058 * math.sin(a), zp + 0.014)], 0.0016, 'Bronze', 4, caps=False)
    return b


def weight():
    b = B()
    b.lathe([(0, 0), (0.020, 0), (0.023, 0.003), (0.023, 0.011), (0.020, 0.014), (0.017, 0.012), (0, 0.012)], 'Bronze', 12)
    return b


def broom():
    b = B()
    b.lathe([(0, 0), (0.075, 0.0), (0.085, 0.06), (0.050, 0.30), (0.030, 0.38), (0, 0.38)], 'Straw', 16, grain_v=True,
            warp=lambda p, a: Vector((p.x * (1 + 0.08 * math.sin(7 * a)), p.y * (0.8 + 0.08 * math.cos(5 * a)), p.z)))
    band(b, 0.046, 0.036, 0.30, 0.345, 'Sackcloth', 0.006, 12)
    b.tube([(0, 0, 0.32), (0.006, 0, 0.8), (-0.004, 0.004, 1.15), (0, 0, 1.45)], [0.015, 0.014, 0.013, 0.012], 'WoodPale', 8)
    return b


def ladder():
    b = B()
    H = 2.6
    for s in (-1, 1):
        b.beam((0, s * 0.22, 0), (0, s * 0.18, H), 0.036, 0.055, 'WoodPale', up=(1, 0, 0))
    for k in range(8):
        z = 0.28 + k * 0.30
        w = 0.22 - 0.04 * z / H + 0.025
        b.tube([(RND.uniform(-0.004, 0.004), -w, z), (0, w, z + RND.uniform(-0.006, 0.006))], 0.016, 'Wood', 6)
    return b


def silk_bolt():
    b = B()
    M = Matrix.Translation((-0.40, 0, 0.078)) @ Matrix.Rotation(PI / 2, 4, 'Y')
    b.lathe([(0.018, 0), (0.070, 0), (0.076, 0.006), (0.076, 0.794), (0.070, 0.80), (0.018, 0.80)], 'Silk', 20, M=M,
            grain_v=True, warp=lambda p, a: Vector((p.x * (1 + 0.04 * (a > 5.6)), p.y, p.z * 1.0)))
    b.tube([(-0.45, 0, 0.078), (0.45, 0, 0.078)], 0.019, 'WoodPale', 8)
    return b


def hand_cart():
    b = B()
    zb = 0.56
    for k in range(4):
        b.box((0, (k - 1.5) * 0.19, zb), (1.30, 0.186, 0.03), 'Wood')
    for s in (-1, 1):
        b.box((0, s * 0.385, zb + 0.125), (1.30, 0.026, 0.20), 'Wood')
        b.beam((-0.55, s * 0.30, zb - 0.045), (0.55, s * 0.30, zb - 0.045), 0.05, 0.06, 'WoodPale')
    b.box((-0.64, 0, zb + 0.125), (0.026, 0.745, 0.20), 'Wood', grain=1)
    b.tube([(0, -0.50, 0.42), (0, 0.50, 0.42)], 0.028, 'WoodPale', 8)
    for s in (-1, 1):
        b.beam((0, s * 0.30, 0.45), (0, s * 0.30, zb - 0.07), 0.07, 0.09, 'WoodPale', up=(1, 0, 0))
    b.beam((-0.52, 0, zb - 0.02), (-0.60, 0, 0.0), 0.05, 0.05, 'WoodPale', up=(0, 1, 0))
    for g, s in ((1, -1), (2, 1)):
        b.grp = g
        M = Matrix.Translation((0, s * 0.455, 0.42)) @ Matrix.Rotation(PI / 2, 4, 'X')
        b.lathe([(0, -0.045), (0.05, -0.045), (0.06, -0.028), (0.40, -0.028), (0.42, -0.02), (0.42, 0.02), (0.40, 0.028),
                 (0.06, 0.028), (0.05, 0.045), (0, 0.045)], 'Wood', 28, M=M, planar=True)
        for e in (-1, 1):                                        # battens holding the three boards together
            b.box((e * 0.17, s * 0.455 + s * 0.036, 0.42), (0.07, 0.018, 0.74), 'WoodPale', grain=2)
    b.grp = 3
    for s in (-1, 1):
        b.beam((0.55, s * 0.30, zb - 0.045), (1.55, s * 0.27, zb + 0.12), 0.045, 0.05, 'WoodPale')
    b.tube([(1.50, -0.29, zb + 0.112), (1.50, 0.29, zb + 0.112)], 0.018, 'WoodPale', 8)
    b.grp = 0
    return b


def roasting_pan():
    b = B()
    b.lathe([(0, 0), (0.11, 0), (0.14, 0.036), (0.136, 0.038), (0.108, 0.004), (0, 0.004)], 'Iron', 20)
    b.beam((0.135, 0, 0.034), (0.40, 0, 0.05), 0.02, 0.006, 'Iron')
    b.tube([(0.38, 0, 0.049), (0.56, 0, 0.060)], [0.014, 0.016], 'Wood', 8)
    return b


def mortar():
    b = B()
    b.lathe([(0, 0), (0.055, 0), (0.060, 0.008), (0.048, 0.02), (0.060, 0.07), (0.078, 0.125), (0.082, 0.135),
             (0.068, 0.135), (0.050, 0.075), (0.035, 0.03), (0, 0.025)], 'Bronze', 20)
    return b


def pestle():
    b = B()
    M = Matrix.Translation((-0.10, 0, 0.022)) @ Matrix.Rotation(PI / 2, 4, 'Y')
    b.lathe([(0, 0), (0.016, 0.004), (0.022, 0.02), (0.018, 0.045), (0.011, 0.07), (0.010, 0.16), (0.015, 0.185),
             (0.012, 0.20), (0, 0.203)], 'Bronze', 12, M=M)
    return b


# name, builder, mass kg, sound, breaks, bevel m, note
PROPS = [
    ('Amphora_Tall', amphora_tall, 9.0, 'clay', True, 0, 'Guensenin type 3 shape, 12th century: pear body, handles above the rim. Empty; about 25 kg full.'),
    ('Amphora_Round', amphora_round, 4.5, 'clay', True, 0, 'Guensenin type 1 shape (Ganos wine jar), 10th to 12th century. Empty.'),
    ('Jug', jug, 0.9, 'clay', True, 0, 'Table jug, generic.'),
    ('Cup', cup, 0.15, 'clay', True, 0, 'Handleless beaker, generic.'),
    ('Bowl', bowl, 0.45, 'clay', True, 0, 'Ring-footed bowl of the shape of glazed table ware; plain, no painted pattern yet.'),
    ('CookingPot', cooking_pot, 1.6, 'clay', True, 0, 'Two-handled stewpot, generic.'),
    ('Basket_Round', basket, 1.1, 'wicker', False, 0, 'Generic.'),
    ('Basket_Shallow', lambda: basket(0.28, 0.12, False), 0.9, 'wicker', False, 0, 'Display tray for fruit, bread or fish.'),
    ('Sack', sack, 30.0, 'cloth', False, 0, 'Grain sack, full. Too heavy to carry; can be pushed over.'),
    ('Box_Wooden', box_wooden, 7.0, 'wood', False, 0.003, 'Open board box, generic.'),
    ('Stool', stool, 3.0, 'wood', False, 0, 'Three-legged, generic.'),
    ('Bench', bench, 14.0, 'wood', False, 0.004, 'Generic.'),
    ('TrestleTable', trestle_table, 32.0, 'wood', False, 0.004, 'Shop counter on two trestles. Push only.'),
    ('Bucket', bucket, 2.5, 'wood', False, 0, 'Staved, iron hoops, rope bail. Empty.'),
    ('Barrel', barrel, 16.0, 'wood', False, 0, 'Small cask with withy hoops, empty. Push or roll.'),
    ('BreadLoaf', bread_loaf, 0.7, 'food', False, 0, 'Round loaf.'),
    ('Melon', melon, 2.2, 'food', False, 0, 'Rolls.'),
    ('Fish', fish, 0.5, 'food', False, 0, 'About 35 cm, generic sea fish.'),
    ('OilLamp', oil_lamp, 0.2, 'clay', True, 0, 'Saucer lamp on a short stem, the medieval form. Secular use only.'),
    ('Balance', balance, 1.4, 'metal', False, 0, 'Pan balance on a stand, one rigid piece.'),
    ('Weight_Bronze', weight, 0.16, 'metal', False, 0, 'Disc weight for the balance.'),
    ('Broom', broom, 1.0, 'wood', False, 0, 'Besom.'),
    ('Ladder', ladder, 11.0, 'wood', False, 0.003, '2.6 m, built upright; lean it or lay it down.'),
    ('SilkBolt', silk_bolt, 6.0, 'cloth', False, 0, 'Red patterned silk on a wooden roller, for the silk workshop.'),
    ('HandCart', hand_cart, 55.0, 'wood', False, 0.004, 'Two solid wheels. Push only; wheels are part of the rigid body in this version.'),
    ('RoastingPan', roasting_pan, 1.3, 'metal', False, 0, 'For the coffee shop, which is an approved anachronism.'),
    ('CoffeeCup', lambda: cup(0.032, 0.042), 0.07, 'clay', True, 0, 'For the coffee shop, which is an approved anachronism.'),
    ('Mortar', mortar, 2.8, 'metal', False, 0, 'Bronze.'),
    ('Pestle', pestle, 0.5, 'metal', False, 0, 'Bronze, lying on its side.'),
]


# ============================ mesh, hulls, export ===========================
def to_object(name, b, bevel):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in b.v], [], [f[0] for f in b.f])
    names = []
    for f in b.f:
        if f[1] not in names:
            names.append(f[1])
            me.materials.append(pbr(f[1]))
    uvl = me.uv_layers.new(name='UVMap')
    for poly, f in zip(me.polygons, b.f):
        poly.material_index = names.index(f[1])
        for li, uv in zip(poly.loop_indices, f[2]):
            uvl.data[li].uv = uv
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    if bevel:
        md = ob.modifiers.new('Bevel', 'BEVEL')
        md.width, md.segments, md.limit_method, md.angle_limit = bevel, 2, 'ANGLE', math.radians(50)
        dg = bpy.context.evaluated_depsgraph_get()
        me2 = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        ob.modifiers.clear()
        ob.data = me2
        me2.name = name
        me = me2
    bm = bmesh.new()
    bm.from_mesh(me)
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        e.smooth = not (len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(38))
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    return ob


def hull_object(name, pts, limit=40):
    def hull(points):
        bm = bmesh.new()
        for p in points:
            bm.verts.new(p)
        r = bmesh.ops.convex_hull(bm, input=bm.verts[:])
        junk = [v for v in bm.verts if not v.link_faces]
        bmesh.ops.delete(bm, geom=junk, context='VERTS')
        return bm
    bm = hull(pts)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    n = len(bm.verts)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    if n > limit:
        md = ob.modifiers.new('D', 'DECIMATE')
        md.ratio = limit / n
        dg = bpy.context.evaluated_depsgraph_get()
        pts2 = [v.co.copy() for v in ob.evaluated_get(dg).data.vertices]
        ob.modifiers.clear()
        bm = hull(pts2)
        bm.to_mesh(me)
        bm.free()
    ob.display_type = 'WIRE'
    ob.hide_render = True
    return ob


def build_all():
    report = {}
    objs = {}
    for name, fn, mass, sound, breaks, bevel, note in PROPS:
        b = fn()
        ob = to_object(name, b, bevel)
        hulls = []
        for g in sorted(set(b.g)):
            pts = [b.v[i] for i in range(len(b.v)) if b.g[i] == g]
            hulls.append(hull_object(f'UCX_{name}_{len(hulls) + 1:02d}', pts))
        lo = [min(v[i] for v in b.v) for i in range(3)]
        hi = [max(v[i] for v in b.v) for i in range(3)]
        hv = [v.co for h in hulls for v in h.data.vertices]
        com = [sum(v[i] for v in hv) / len(hv) for i in range(3)]
        report[name] = {
            'file': name + '.glb', 'size_m': [round(hi[i] - lo[i], 3) for i in range(3)],
            'bbox_min': [round(x, 3) for x in lo], 'bbox_max': [round(x, 3) for x in hi],
            'triangles': len(ob.data.polygons), 'hulls': [h.name for h in hulls],
            'hull_vertices': [len(h.data.vertices) for h in hulls],
            'mass_kg': mass, 'centre_of_mass_approx': [round(x, 3) for x in com],
            'sound': sound, 'carry': mass <= 15.0, 'breaks': breaks, 'sacred': False, 'note': note,
        }
        objs[name] = (ob, hulls)
    return objs, report


def export(objs):
    for name, (ob, hulls) in objs.items():
        bpy.ops.object.select_all(action='DESELECT')
        for o in [ob] + hulls:
            o.hide_render = False
            o.select_set(True)
        bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, name + '.glb'), export_format='GLB', use_selection=True,
                                  export_apply=True, export_yup=True)
        for o in hulls:
            o.hide_render = True


def render(objs, report):
    sc = bpy.context.scene
    order = sorted(report, key=lambda n: -report[n]['size_m'][2])
    rows = [order[0:5], order[5:13], order[13:21], order[21:]]
    y = 0.0
    centres = {}
    for row in rows:
        x = 0.0
        depth = max(report[n]['size_m'][1] for n in row)
        for n in row:
            w = report[n]['size_m'][0]
            lo, hi = report[n]['bbox_min'], report[n]['bbox_max']
            ob, hulls = objs[n]
            off = Vector((x - lo[0], y - (lo[1] + hi[1]) / 2, 0))
            for o in [ob] + hulls:
                o.location = off
            centres[n] = Vector((x + w / 2, y, (hi[2]) / 2))
            x += w + 0.22
        for n in row:                                            # centre the row
            for o in [objs[n][0]] + objs[n][1]:
                o.location.x -= (x - 0.22) / 2
            centres[n].x -= (x - 0.22) / 2
        y -= depth / 2 + 0.75
    me = bpy.data.meshes.new('Ground')
    me.from_pydata([(-12, -12, 0), (12, -12, 0), (12, 12, 0), (-12, 12, 0)], [], [(0, 1, 2, 3)])
    g = bpy.data.objects.new('Ground', me)
    gm = bpy.data.materials.new('Ground')
    gm.use_nodes = True
    gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.42, 0.40, 0.37, 1)
    gm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.9
    me.materials.append(gm)
    sc.collection.objects.link(g)
    sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN'))
    sun.data.energy, sun.data.angle = 3.5, math.radians(3)
    sun.rotation_euler = (math.radians(52), 0, math.radians(35))
    sc.collection.objects.link(sun)
    w = bpy.data.worlds.new('W')
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.62, 0.72, 0.9, 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = 0.9
    sc.world = w
    sc.render.engine = 'BLENDER_EEVEE'
    try:
        sc.eevee.taa_render_samples = 48
        sc.eevee.use_raytracing = True
    except Exception as e:
        print('eevee option skipped', e)
    sc.view_settings.view_transform = 'AgX'
    sc.render.image_settings.file_format = 'JPEG'
    sc.render.image_settings.quality = 90
    cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam'))
    sc.collection.objects.link(cam)
    sc.camera = cam
    os.makedirs(os.path.join(OUT, 'Preview'), exist_ok=True)

    def shot(fname, names, res=(1800, 1000), lens=50, elev=22, az=-78):
        pts = [centres[n] for n in names]
        c = sum(pts, Vector()) / len(pts)
        span = max(max((p - c).length for p in pts) + max(max(report[n]['size_m']) for n in names) * 0.6, 0.3)
        cam.data.lens = lens
        dist = span / math.tan(math.atan(18 / lens)) * 1.05
        e, a = math.radians(elev), math.radians(az)
        cam.location = c + dist * Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)))
        cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler()
        sc.render.resolution_x, sc.render.resolution_y = res
        sc.render.filepath = os.path.join(OUT, 'Preview', fname)
        bpy.ops.render.render(write_still=True)
    shot('01_all_props.jpg', order, lens=35, elev=28)
    shot('02_large.jpg', rows[0])
    shot('03_medium_a.jpg', rows[1])
    shot('04_medium_b.jpg', rows[2])
    shot('05_small.jpg', rows[3], elev=30)
    shot('06_pottery.jpg', ['Amphora_Tall', 'Amphora_Round'] if False else [n for n in rows[1] + rows[2] if report[n]['sound'] == 'clay'] or rows[3])


def main():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    objs, report = build_all()
    export(objs)
    with open(os.path.join(OUT, 'props.json'), 'w') as f:
        json.dump({'units': 'metres', 'frame': 'Blender: +Z up, origin at centre of base; GLB is Y-up',
                   'collision': 'convex hulls named UCX_<Name>_NN inside each GLB',
                   'texture_tile_m': TILE, 'rule': 'Secular props only. Sacred objects get no physics (owner, 18 Dec 2026).',
                   'props': report}, f, indent=1)
    for n, r in report.items():
        print(f"{n:16s} {r['size_m']} tris {r['triangles']:5d} hulls {r['hull_vertices']}")
    if 'render' in sys.argv:
        render(objs, report)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'Props.blend'))


if __name__ == '__main__':
    main()

"""Helpers for the lighting kit: materials, a mesh builder with lathe, tube
and pierced-plate tools, and the chain kit (forged links, hooks, S-links).

The material and mesh-builder pattern follows SouthAisleBay/Source/build_bay.py
(copied and extended here; nothing is imported from that script).
"""
import bpy
import bmesh
import math
import os
import random
import time

from mathutils import Vector, Matrix
from mathutils import geometry as geo

import plates as PL

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TEX = os.path.join(ROOT, 'Textures')
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
MATS = {}
TILE = 0.30            # metres per repeat of the metal texture sets
T0 = time.time()


def log(*a):
    print('[light %6.1fs]' % (time.time() - T0), *a, flush=True)


def smooth(e0, e1, x):
    t = min(1.0, max(0.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def vnoise(x, y, z=0.0):
    """Cheap repeatable smooth noise in -1..1 from sums of sines."""
    return (math.sin(x * 1.7 + y * 2.3 + z * 1.1 + 0.5) + math.sin(x * 3.1 - y * 1.3 + z * 2.7 + 1.9)
            + math.sin(-x * 0.9 + y * 4.1 - z * 1.9 + 4.2)) / 3.0


# ---------------------------------------------------------------- materials
def gltf_output_group():
    """The node group the glTF exporter reads the occlusion map from."""
    ng = bpy.data.node_groups.get('glTF Material Output')
    if ng is None:
        ng = bpy.data.node_groups.new('glTF Material Output', 'ShaderNodeTree')
        ng.interface.new_socket(name='Occlusion', in_out='INPUT', socket_type='NodeSocketFloat')
        ng.nodes.new('NodeGroupInput')
    return ng


def image(name, colour):
    img = bpy.data.images.get(name) or bpy.data.images.load(os.path.join(TEX, name))
    img.colorspace_settings.name = 'sRGB' if colour else 'Non-Color'
    return img


def pbr(name, tex=None, grime=True, glass=False):
    """Principled material from a <tex>_BaseColor/_Normal/_ORM set; base colour
    multiplied by the Grime vertex colours.  glass=True adds transmission
    driven by <tex>_Transmission (exported as KHR_materials_transmission)."""
    if name in MATS:
        return MATS[name]
    tex = tex or name
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes['Principled BSDF']
    base = nt.nodes.new('ShaderNodeTexImage')
    base.image = image(tex + '_BaseColor.png', True)
    if grime:
        vc = nt.nodes.new('ShaderNodeVertexColor')
        vc.layer_name = 'Grime'
        mix = nt.nodes.new('ShaderNodeMix')
        mix.data_type = 'RGBA'
        mix.blend_type = 'MULTIPLY'
        mix.inputs[0].default_value = 1.0
        nt.links.new(base.outputs['Color'], mix.inputs[6])
        nt.links.new(vc.outputs['Color'], mix.inputs[7])
        nt.links.new(mix.outputs[2], bsdf.inputs['Base Color'])
    else:
        nt.links.new(base.outputs['Color'], bsdf.inputs['Base Color'])
    orm = nt.nodes.new('ShaderNodeTexImage')
    orm.image = image(tex + '_ORM.png', False)
    sep = nt.nodes.new('ShaderNodeSeparateColor')
    nt.links.new(orm.outputs['Color'], sep.inputs[0])
    nt.links.new(sep.outputs[1], bsdf.inputs['Roughness'])
    nt.links.new(sep.outputs[2], bsdf.inputs['Metallic'])
    out = nt.nodes.new('ShaderNodeGroup')
    out.node_tree = gltf_output_group()
    nt.links.new(sep.outputs[0], out.inputs[0])
    nrm = nt.nodes.new('ShaderNodeTexImage')
    nrm.image = image(tex + '_Normal.png', False)
    nm = nt.nodes.new('ShaderNodeNormalMap')
    nt.links.new(nrm.outputs['Color'], nm.inputs['Color'])
    nt.links.new(nm.outputs['Normal'], bsdf.inputs['Normal'])
    if glass:
        tr = nt.nodes.new('ShaderNodeTexImage')
        tr.image = image(tex + '_Transmission.png', False)
        nt.links.new(tr.outputs['Color'], bsdf.inputs['Transmission Weight'])
        bsdf.inputs['IOR'].default_value = 1.5
        for attr, val in (('use_raytrace_refraction', True), ('thickness_mode', 'SLAB'), ('use_transparent_shadow', True)):
            try:
                setattr(m, attr, val)
            except Exception as e:
                log('glass setting skipped:', attr, e)
        try:                                           # a thin wall, not the bounding box of the joined mesh
            val = nt.nodes.new('ShaderNodeValue')
            val.outputs[0].default_value = 0.003
            mo = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]
            nt.links.new(val.outputs[0], mo.inputs['Thickness'])
        except Exception as e:
            log('glass thickness skipped:', e)
    MATS[name] = m
    return m


def flame_material(strength=9.0):
    """Emissive only: Flame_Emissive.png (left half the flame, right half the
    glow of the lit oil and water)."""
    if 'Flame' in MATS:
        return MATS['Flame']
    m = bpy.data.materials.new('Flame')
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0, 0, 0, 1)
    b.inputs['Roughness'].default_value = 0.25
    em = nt.nodes.new('ShaderNodeTexImage')
    em.image = image('Flame_Emissive.png', True)
    em.extension = 'EXTEND'
    nt.links.new(em.outputs['Color'], b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = strength
    MATS['Flame'] = m
    return m


def plain(name, colour, rough=0.8, metal=0.0, emit=0.0):
    if name in MATS:
        return MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*colour, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = (*colour, 1)
        b.inputs['Emission Strength'].default_value = emit
    MATS[name] = m
    return m


# ---------------------------------------------------------------- mesh builder
def collection(name):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    return c


class MeshB:
    """Accumulates faces with per-corner UVs, then makes a welded object.
    self.xf, if set, is a 4x4 matrix applied to every face added."""

    def __init__(self, name, mat, smooth_angle=math.radians(40)):
        self.name, self.mat, self.smooth_angle = name, mat, smooth_angle
        self.v, self.f, self.uv = [], [], []
        self.xf = None

    def face(self, pts, uvs, facing=None):
        pts = [Vector(p) for p in pts]
        if self.xf is not None:
            pts = [self.xf @ p for p in pts]
            if facing is not None:
                facing = self.xf.to_3x3() @ Vector(facing)
        if facing is not None and len(pts) >= 3:
            n = Vector((0, 0, 0))
            for i in range(len(pts)):
                a, b = pts[i], pts[(i + 1) % len(pts)]
                n += Vector(((a.y - b.y) * (a.z + b.z), (a.z - b.z) * (a.x + b.x), (a.x - b.x) * (a.y + b.y)))
            if n.length < 1e-14:
                return
            if n.dot(facing) < 0:
                pts, uvs = pts[::-1], list(uvs)[::-1]
        i = len(self.v)
        self.v.extend(pts)
        self.f.append(tuple(range(i, i + len(pts))))
        self.uv.extend(uvs)

    # ---- surface of revolution, hand-made: out of round, bent, uneven at the rim
    def lathe(self, prof, segs, c=(0.0, 0.0), wob=0.0, zwob=0.0, seed=0, bend=None, vseg=None, uspan=None, u0=0.0, lobes=None, rag=0.0, tile=TILE):
        """Revolve an (r, z) profile about a vertical axis through c.  Walk the
        profile anticlockwise in the (r, z) plane (up the outside, down the
        inside) and the faces come out facing away from the material.
        wob: fractional ovality; zwob: metres of unevenness at the widest radius;
        rag: fractional raggedness of the outline; bend(z) -> (dx, dy); vseg: explicit (v0, v1) per segment; uspan: u range
        round the turn; lobes=(n, depth, r_lo, r_hi): radial gadroons."""
        rr = random.Random(seed)
        ph = [rr.uniform(0, 6.283) for _ in range(4)]
        rmax = max(r for r, z in prof) or 1.0
        if uspan is None:
            uspan = max(1, round(2 * math.pi * rmax / tile))

        def P(r, z, i):
            a = 2 * math.pi * (i % segs) / segs
            f = 1 + wob * (math.cos(2 * a + ph[0]) + 0.5 * math.cos(3 * a + ph[1] + z * 25))
            if rag:                                    # ragged outline (spilt wax)
                f += rag * (math.sin(5 * a + ph[2]) * 0.6 + math.sin(9 * a + ph[3] + z * 60) * 0.4 + math.sin(13 * a + ph[0]) * 0.3)
            if lobes and lobes[2] <= r <= lobes[3]:
                w = math.sin(math.pi * (r - lobes[2]) / (lobes[3] - lobes[2]))
                z = z - lobes[1] * w * (0.5 + 0.5 * math.cos(lobes[0] * a))
            cx, cy = c
            if bend:
                bx, by = bend(z)
                cx, cy = cx + bx, cy + by
            if rag:
                f = 1 + (f - 1) * (r / rmax) ** 2
            zz = z + zwob * (r / rmax) ** 2 * (math.cos(a + ph[2]) + 0.6 * math.cos(2 * a + ph[3]))
            return (cx + r * f * math.cos(a), cy + r * f * math.sin(a), zz)
        s = [0.0]
        for k in range(len(prof) - 1):
            s.append(s[-1] + math.hypot(prof[k + 1][0] - prof[k][0], prof[k + 1][1] - prof[k][1]))
        for k in range(len(prof) - 1):
            (r0, z0), (r1, z1) = prof[k], prof[k + 1]
            if r0 < 1e-7 and r1 < 1e-7:
                continue
            v0, v1 = vseg[k] if vseg else (s[k] / tile, s[k + 1] / tile)
            for i in range(segs):
                ua, ub = u0 + uspan * i / segs, u0 + uspan * (i + 1) / segs
                if r0 < 1e-7:
                    self.face([P(r0, z0, i), P(r1, z1, i + 1), P(r1, z1, i)], [((ua + ub) / 2, v0), (ub, v1), (ua, v1)])
                elif r1 < 1e-7:
                    self.face([P(r0, z0, i), P(r0, z0, i + 1), P(r1, z1, i)], [(ua, v0), (ub, v0), ((ua + ub) / 2, v1)])
                else:
                    self.face([P(r0, z0, i), P(r0, z0, i + 1), P(r1, z1, i + 1), P(r1, z1, i)], [(ua, v0), (ub, v0), (ub, v1), (ua, v1)])

    # ---- swept round bar
    def tube(self, pts, r, sides=5, closed=False, rf=None, cap=True, n0=None, tile=TILE, uv=None):
        """Sweep a bar of radius r along pts.  rf(t) scales the radius along an
        open bar (t 0..1).  uv=(u0, u1, v0, v1) maps the bar into a texture
        rectangle (length along v) instead of tiling."""
        P = [Vector(p) for p in pts]
        n = len(P)
        T = []
        for i in range(n):
            a = P[(i - 1) % n] if (closed or i > 0) else P[i]
            b = P[(i + 1) % n] if (closed or i < n - 1) else P[i]
            T.append((b - a).normalized())
        N0 = Vector(n0) if n0 is not None else T[0].orthogonal()
        N0 = (N0 - T[0] * N0.dot(T[0])).normalized()
        N = [N0]
        for i in range(1, n):
            nn = T[i - 1].rotation_difference(T[i]) @ N[-1]
            N.append((nn - T[i] * nn.dot(T[i])).normalized())
        if closed:                                     # spread the closing twist round the loop
            ne = T[-1].rotation_difference(T[0]) @ N[-1]
            ang = math.atan2(T[0].dot(ne.cross(N[0])), ne.dot(N[0]))
            N = [Matrix.Rotation(ang * i / n, 3, T[i]) @ N[i] for i in range(n)]
        rings, acc = [], [0.0]
        for i in range(n):
            B = T[i].cross(N[i])
            ri = r * (rf(i / (n - 1)) if (rf and not closed) else 1.0)
            rings.append([P[i] + (N[i] * math.cos(2 * math.pi * j / sides) + B * math.sin(2 * math.pi * j / sides)) * ri for j in range(sides)])
            if i:
                acc.append(acc[-1] + (P[i] - P[i - 1]).length)
        if closed:
            acc.append(acc[-1] + (P[0] - P[-1]).length)
        girth = 2 * math.pi * r
        for i in range(n if closed else n - 1):
            R0, R1 = rings[i], rings[(i + 1) % n]
            for j in range(sides):
                k = (j + 1) % sides
                if uv:
                    la, lb = acc[i] / acc[-1], acc[i + 1] / acc[-1]
                    q = [(uv[0] + (uv[1] - uv[0]) * j / sides, uv[2] + (uv[3] - uv[2]) * la), (uv[0] + (uv[1] - uv[0]) * (j + 1) / sides, uv[2] + (uv[3] - uv[2]) * la),
                         (uv[0] + (uv[1] - uv[0]) * (j + 1) / sides, uv[2] + (uv[3] - uv[2]) * lb), (uv[0] + (uv[1] - uv[0]) * j / sides, uv[2] + (uv[3] - uv[2]) * lb)]
                else:
                    q = [(acc[i] / tile, girth * j / sides / tile), (acc[i] / tile, girth * (j + 1) / sides / tile),
                         (acc[i + 1] / tile, girth * (j + 1) / sides / tile), (acc[i + 1] / tile, girth * j / sides / tile)]
                self.face([R0[j], R0[k], R1[k], R1[j]], q)
        if cap and not closed:
            cu = [(uv[0], uv[2])] * sides if uv else [(0.0, 0.0)] * sides
            self.face(rings[0][::-1], cu)
            self.face(rings[-1], cu)

    def ball(self, c, r, segs=8, rings=5, squash=(1, 1, 1), tile=TILE, uv=None):
        """Small ellipsoid (knobs, drips, paws)."""
        c = Vector(c)
        for k in range(rings):
            p0, p1 = math.pi * k / rings, math.pi * (k + 1) / rings
            for i in range(segs):
                a0, a1 = 2 * math.pi * i / segs, 2 * math.pi * (i + 1) / segs

                def pt(p, a):
                    return c + Vector((r * squash[0] * math.sin(p) * math.cos(a), r * squash[1] * math.sin(p) * math.sin(a), -r * squash[2] * math.cos(p)))
                q = [pt(p0, a0), pt(p0, a1), pt(p1, a1), pt(p1, a0)]
                if uv:
                    t = [(uv[0], uv[1])] * 4
                else:
                    t = [(r * a0 / tile, r * p0 / tile), (r * a1 / tile, r * p0 / tile), (r * a1 / tile, r * p1 / tile), (r * a0 / tile, r * p1 / tile)]
                if k == 0:
                    self.face([q[0], q[2], q[3]], [t[0], t[2], t[3]])
                elif k == rings - 1:
                    self.face([q[0], q[1], q[3]], [t[0], t[1], t[3]])
                else:
                    self.face(q, t)

    def plate(self, name, lod, M=None, buckle=0.0, seed=0, tile=TILE):
        """Add a pierced plate (see plates.py) lying in the XY plane of M."""
        old = self.xf
        if M is not None:
            self.xf = (old @ M) if old is not None else M
        rr = random.Random(seed)
        ph = [rr.uniform(0, 6.283) for _ in range(3)]
        for kind, pts, uvs, facing in plate_faces(name, lod):
            if buckle:
                pts = [(p[0], p[1], p[2] + buckle * (math.sin(p[0] * 5.1 + ph[0]) * math.cos(p[1] * 4.3 + ph[1]) + 0.5 * math.sin((p[0] - p[1]) * 9 + ph[2]))) for p in pts]
            self.face(pts, [(u / tile, v / tile) for (u, v) in uvs], facing)
        self.xf = old

    def build(self, parent=None, coll='Kit', weld=1.2e-4):
        me = bpy.data.meshes.new(self.name)
        me.from_pydata([tuple(p) for p in self.v], [], self.f)
        uvl = me.uv_layers.new(name='UVMap')
        uvl.data.foreach_set('uv', [c for uv in self.uv for c in uv])
        bm = bmesh.new()
        bm.from_mesh(me)
        if weld:
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=weld)
        if self.smooth_angle is not None:
            for f in bm.faces:
                f.smooth = True
            for e in bm.edges:
                if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > self.smooth_angle:
                    e.smooth = False
        bm.to_mesh(me)
        bm.free()
        me.materials.append(self.mat)
        ob = bpy.data.objects.new(self.name, me)
        collection(coll).objects.link(ob)
        if parent is not None:
            ob.parent = parent
        return ob


# ---------------------------------------------------------------- pierced plates
_DESIGN, _PLATE = {}, {}
PLATE_TOL = {'disc': (0.0013, 0.0045), 'cross': (0.0009, 0.0040), 'wheel': (0.0008, 0.0015), 'spacer': (0.0006, 0.0020), 'holder': (0.0004, 0.0012)}
PLATE_CHAMFER = ('wheel', 'holder')     # small plates seen close get a chamfered edge at LOD0


def design(name):
    if name not in _DESIGN:
        _DESIGN[name] = PL.DESIGNS[name]()
    return _DESIGN[name]


def plate_faces(name, lod):
    """Triangulate a design: [(kind, points, uvs in metres, facing or None)].
    The outline is traced from the field, thinned, triangulated with a
    constrained Delaunay triangulation, and triangles outside the metal are
    dropped by looking the field up at their centres."""
    key = (name, lod)
    if key in _PLATE:
        return _PLATE[key]
    d = design(name)
    f, rel, x0, h, t, bev = d['f'], d['rel'], d['x0'], d['h'], d['t'], d['bev']
    tol = PLATE_TOL[name][lod]
    loops = [PL.simplify(l, tol) for l in PL.contours(f, x0, h, 0.0)]
    loops = [l for l in loops if len(l) >= 3]
    cham = name in PLATE_CHAMFER and lod == 0
    allp, edges = [], []

    def add(loop):
        b = len(allp)
        allp.extend(loop)
        edges.extend((b + i, b + (i + 1) % len(loop)) for i in range(len(loop)))
    for l in loops:
        add(l)
    if cham:
        for l in PL.contours(f, x0, h, -bev):
            l = PL.simplify(l, tol)
            if len(l) >= 3:
                add(l)
    res = geo.delaunay_2d_cdt([Vector(p) for p in allp], edges, [], 0, 1e-7)
    V, F = res[0], res[2]
    fv = [float(PL.sample(f, x0, h, v.x, v.y)) for v in V]
    rv = [float(PL.sample(rel, x0, h, v.x, v.y)) for v in V]

    def zt(i):
        return t / 2 + rv[i] - (0.5 * bev * smooth(-bev, 0.0, fv[i]) if cham else 0.0)

    def zb(i):
        return -t / 2 + (0.5 * bev * smooth(-bev, 0.0, fv[i]) if cham else 0.0)
    out = []
    for tri in F:
        if len(tri) != 3:
            continue
        a, b, c = (V[i] for i in tri)
        if PL.sample(f, x0, h, (a.x + b.x + c.x) / 3, (a.y + b.y + c.y) / 3) >= 0:
            continue
        if (b - a).cross(c - a) < 0:
            tri = (tri[0], tri[2], tri[1])
        uv = [(V[i].x, V[i].y) for i in tri]
        out.append(('top', [(V[i].x, V[i].y, zt(i)) for i in tri], uv, None))
        out.append(('bottom', [(V[i].x, V[i].y, zb(i)) for i in tri[::-1]], [(u + 0.137, v + 0.071) for (u, v) in uv[::-1]], None))
    for l in ([] if (lod and name in ('disc', 'cross')) else loops):       # the big plates lose their edge faces at LOD1
        run = 0.0
        for i in range(len(l)):
            a, b = l[i], l[(i + 1) % len(l)]
            dx, dy = b[0] - a[0], b[1] - a[1]
            ln = math.hypot(dx, dy)
            if ln < 1e-9:
                continue
            nx, ny = dy / ln, -dx / ln
            mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            if PL.sample(f, x0, h, mx + nx * h, my + ny * h) < PL.sample(f, x0, h, mx - nx * h, my - ny * h):
                nx, ny = -nx, -ny
            za = t / 2 + float(PL.sample(rel, x0, h, a[0], a[1])) - (0.5 * bev if cham else 0.0)
            zc = t / 2 + float(PL.sample(rel, x0, h, b[0], b[1])) - (0.5 * bev if cham else 0.0)
            lo = -t / 2 + (0.5 * bev if cham else 0.0)
            out.append(('side', [(a[0], a[1], za), (b[0], b[1], zc), (b[0], b[1], lo), (a[0], a[1], lo)],
                        [(run, za), (run + ln, zc), (run + ln, lo), (run, lo)], (nx, ny, 0.0)))
            run += ln
    _PLATE[key] = out
    return out


# ---------------------------------------------------------------- chain kit
# outer length, outer width, bar diameter of one link (metres)
LINK = {
    'large': dict(L=0.066, W=0.040, d=0.0085, ns=5),     # forged iron suspension chain
    'medium': dict(L=0.046, W=0.028, d=0.0054, ns=4),    # bronze chains of the polykandela
    'small': dict(L=0.021, W=0.0125, d=0.0026, ns=4),    # fine bronze chain of a single lamp
    'twist': dict(L=0.036, W=0.0135, d=0.0028, ns=0),
    'rod': dict(L=0.050, W=0.0090, d=0.0019, ns=0),       # rod links: a wire with an eye at each end, the eyes at right angles    # twisted figure-of-eight links (silver)
}
SPACER_SPAN = 0.043    # hole to hole of a spacer disc


def link_oval(mb, c, ax, u, L, W, d, lod, rr, ns=4):
    """One forged oval link lying in the plane (ax, u): never quite symmetrical."""
    v = ax.cross(u)
    b = W / 2 - d / 2
    a = L / 2 - d / 2 - b
    skew = rr.uniform(-0.12, 0.12) * b
    ns = ns if lod == 0 else 2
    pts = []
    for end in (1, -1):
        be = b * (1 + rr.uniform(-0.08, 0.08))
        for i in range(ns):
            t = math.pi * i / (ns - 1) if ns > 1 else 0
            if end < 0:
                t += math.pi
            pts.append(c + ax * (end * a + be * math.sin(t)) + u * (be * math.cos(t) + (skew if end > 0 else -skew) * 0))
    if lod:
        pts = [c + ax * (L / 2 - d / 2), c - u * b, c - ax * (L / 2 - d / 2), c + u * b]
    mb.tube(pts, d / 2, sides=4 if lod == 0 else 3, closed=True, n0=v)


def link_eight(mb, c, ax, u, L, W, d, lod, rr):
    """A figure-of-eight link with its two eyes at right angles (twisted wire)."""
    v = ax.cross(u)
    A = L / 2 - d / 2
    n = 10 if lod == 0 else 4
    pts = []
    for i in range(n):
        s = 2 * math.pi * (i + 0.5) / n
        phi = math.pi / 4 * (1 + math.sin(s))
        lat = u * math.cos(phi) + v * math.sin(phi)
        nrm = ax.cross(lat)
        pts.append(c + ax * (A * math.sin(s)) + lat * ((W - d) * 0.5 * math.sin(2 * s)) + nrm * (d * 0.55 * math.cos(s)))
    mb.tube(pts, d / 2, sides=3, closed=True)


def link_rod(mb, c, ax, u, L, W, d, lod, rr):
    """A rod link: a length of wire with an eye turned at each end, the two
    eyes at right angles (Met 2002.483.7).  Never quite straight."""
    v = ax.cross(u)
    re = (W - d) / 2
    e = L / 2 - W / 2
    n = 6 if lod == 0 else 3
    pts = []
    for i in range(n):                                  # lower eye, in the plane (ax, u)
        t = math.radians(35) + math.radians(325) * i / (n - 1)
        pts.append(c - ax * e + (ax * math.cos(t) + u * math.sin(t)) * re)
    bow = u * rr.uniform(-0.0012, 0.0012) + v * rr.uniform(-0.0012, 0.0012)
    if lod:                                             # far away a rod link is a bent wire
        mb.tube([c - ax * (L / 2), c + bow, c + ax * (L / 2)], d * 0.7, sides=3, cap=False)
        return
    pts.append(c + bow)
    for i in range(n):                                  # upper eye, in the plane (ax, v)
        t = math.radians(325) * i / (n - 1)
        pts.append(c + ax * e + (-ax * math.cos(t) + v * math.sin(t)) * re)
    mb.tube(pts, d / 2, sides=3, cap=False)


def chain_path(p0, p1, slack=0.0, bow=(0, 0, 0), n=24):
    """Points along a hanging chain: slack is the extra length as a fraction
    (the chain sags under its weight); bow is a sideways belly in metres."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    horiz = math.hypot(d.x, d.y)
    sag = horiz * math.sqrt(max(slack, 0.0) * 3 / 8)
    off = Vector((0, 0, -sag)) + Vector(bow)
    return [p0 + d * (i / n) + off * (4 * (i / n) * (1 - i / n)) for i in range(n + 1)]


def hang_chain(mb, p0, p1, kind='medium', slack=0.0, bow=(0, 0, 0), seed=0, lod=0, twist=0.0, spacers=(), spacer_mb=None, roll0=None, ref=None, even=False, jitter=1.0):
    """Hang a chain of forged links from p0 to p1.
    ref, roll0: with ref = X and roll0 = 0 the first link of a chain hanging
    straight down lies in the YZ plane.  even: use an even number of links.
    kind: a key of LINK.  slack, bow: see chain_path.  twist: radians of roll
    gained per link (no two chains hang the same).  spacers: positions 0..1
    along the chain where a pierced disc replaces a link.  Each link gets its
    own length, width, bar thickness and a little roll and play.
    Returns the number of links."""
    rr = random.Random(seed * 7919 + 13)
    S = LINK[kind]
    path = chain_path(p0, p1, slack, bow)
    acc = [0.0]
    for i in range(1, len(path)):
        acc.append(acc[-1] + (path[i] - path[i - 1]).length)
    total = acc[-1]
    pitch0 = S['L'] - {'twist': 2.7 * S['d'], 'rod': S['W'] - (S['W'] - S['d']) / 2}.get(kind, 2.0 * S['d'])
    plain = kind not in ('twist', 'rod')               # plain links turn a quarter from one to the next
    L0 = S['L']
    if lod and kind != 'rod':                           # far away: half as many links, each twice the pitch
        L0, pitch0 = L0 + pitch0, pitch0 * 2
    nsp = len(spacers) if spacer_mb is not None else 0
    n = max(1, round((total - nsp * SPACER_SPAN) / pitch0))
    if even and n % 2:
        n += 1
    pitch = (total - nsp * SPACER_SPAN) / n
    sp_at = sorted(min(n - 2, max(1, round(f * n))) for f in spacers) if nsp else []

    def at(s):
        s = min(max(s, 0.0), total)
        for i in range(1, len(acc)):
            if s <= acc[i] or i == len(acc) - 1:
                t = (s - acc[i - 1]) / max(acc[i] - acc[i - 1], 1e-9)
                return path[i - 1].lerp(path[i], t), (path[i] - path[i - 1]).normalized()
    ref = Vector(ref) if ref is not None else Vector((math.cos(seed * 1.7 + 0.3), math.sin(seed * 1.7 + 0.3), 0.0))
    roll = rr.uniform(0, math.pi) if roll0 is None else roll0
    s, k, count = 0.0, 0, 0
    while k < n or sp_at:
        is_sp = bool(sp_at) and sp_at[0] == k
        span = SPACER_SPAN if is_sp else pitch
        c, ax = at(s + span / 2)
        s1 = ax.cross(ref)
        if s1.length < 0.05:
            s1 = ax.cross(X)
        s1.normalize()
        s2 = ax.cross(s1)
        ang = roll + count * (math.pi / 2 if plain else 0.0) + twist * count + rr.uniform(-0.16, 0.16) * jitter
        u = s1 * math.cos(ang) + s2 * math.sin(ang)
        c = c + s1 * rr.uniform(-0.03, 0.03) * S['d'] * 4 + s2 * rr.uniform(-0.03, 0.03) * S['d'] * 4
        if is_sp:
            sp_at.pop(0)
            w = ax.cross(u)
            M = Matrix((u, ax, w)).transposed().to_4x4()      # plate Y along the chain
            M.translation = c
            spacer_mb.plate('spacer', lod, M)
        else:
            f = pitch / pitch0
            tilt = Matrix.Rotation(rr.uniform(-0.07, 0.07), 3, u)
            axk = tilt @ ax
            args = (c, axk, (u - axk * u.dot(axk)).normalized(), L0 * f * rr.uniform(0.97, 1.05), S['W'] * rr.uniform(0.92, 1.08), S['d'] * rr.uniform(0.9, 1.1), lod, rr)
            if kind == 'twist':
                link_eight(mb, *args)
            elif kind == 'rod':
                link_rod(mb, *args)
            else:
                link_oval(mb, *args, ns=S['ns'])
            k += 1
        s += span
        count += 1
    return count


def ring_link(mb, c, normal, r, d, lod=0, sides=4, squash=1.0, up=Z):
    """A round or slightly oval ring; `normal` is the axis of the hole."""
    c, normal = Vector(c), Vector(normal).normalized()
    a = normal.cross(up)
    if a.length < 0.05:
        a = normal.cross(X)
    a.normalize()
    b = normal.cross(a)
    n = 10 if lod == 0 else 5
    mb.tube([c + a * (r * math.cos(2 * math.pi * i / n)) + b * (r * squash * math.sin(2 * math.pi * i / n)) for i in range(n)], d / 2, sides=sides if lod == 0 else 3, closed=True, n0=normal)


def hook(mb, top, size=0.09, d=0.008, lod=0, yaw=0.0, eye=True):
    """A forged hook hanging from `top`: an eye, a shank and an upturned point.
    Returns the point where a ring rests in the hook."""
    top = Vector(top)
    R = Matrix.Rotation(yaw, 3, 'Z')
    er = size * 0.14
    pts = []
    n = 8 if lod == 0 else 4
    if eye:
        for i in range(n):
            a = math.pi * 0.5 - 2 * math.pi * 0.93 * i / (n - 1)
            pts.append(Vector((er * math.cos(a) + 0.0, 0, -er + er * math.sin(a))))
    else:
        pts.append(Vector((0, 0, 0)))
    z0 = -2 * er if eye else 0.0
    hr = size * 0.20
    shank = size - 2 * er - 2 * hr if eye else size - 2 * hr
    pts.append(Vector((0.0, 0, z0 - shank * 0.5)))
    cz = z0 - shank
    m = 6 if lod == 0 else 3
    for i in range(m + 1):
        a = math.pi * 1.25 * i / m
        pts.append(Vector((hr - hr * math.cos(a), 0, cz - hr * math.sin(a))))
    pts = [top + R @ p for p in pts]
    mb.tube(pts, d / 2, sides=5 if lod == 0 else 3, rf=lambda t: 1.0 if t < 0.8 else 1.0 - 0.75 * (t - 0.8) / 0.2)
    return top + R @ Vector((hr, 0, cz - hr + d * 0.5))


def s_link(mb, top, size=0.08, d=0.007, lod=0, yaw=0.0):
    """An S-shaped link hanging by its upper bend on `top` (the upper side of
    the bar it hangs from).  The S lies in the XZ plane turned by yaw.
    Returns the seat of its lower bend, where the next ring rests."""
    top = Vector(top)
    R = Matrix.Rotation(yaw, 3, 'Z')
    r = (size - d) / 4
    n = 7 if lod == 0 else 3
    pts = []
    for i in range(n + 1):                              # upper bend: over the top and down to the middle
        a = math.radians(-40) + math.radians(310) * i / n
        pts.append(Vector((r * math.cos(a), 0, -r + r * math.sin(a))))
    for i in range(1, n + 1):                           # lower bend: on round the bottom, the other way
        a = math.radians(90) - math.radians(310) * i / n
        pts.append(Vector((r * math.cos(a), 0, -3 * r + r * math.sin(a))))
    pts = [top + Vector((0, 0, d / 2)) + R @ p for p in pts]
    mb.tube(pts, d / 2, sides=5 if lod == 0 else 3, rf=lambda t: 0.5 + 0.5 * min(1.0, 7 * t, 7 * (1 - t)))
    return top + Vector((0, 0, -size + 2 * d))

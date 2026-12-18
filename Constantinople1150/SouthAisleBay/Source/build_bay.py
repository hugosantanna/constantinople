"""Build one bay of the ground-floor south aisle of Hagia Sophia, c. 1150.

Run headless:
    blender -b --factory-startup -P build_bay.py -- [--render a,b,c,d,e,f,g,h]
            [--res 1600 1000] [--no-export] [--samples 64]

Reads the textures written by make_textures.py from ../Textures, builds
every mesh from the numbers in layout.py, writes a grime vertex-colour
layer, saves ../SouthAisleBay.blend, exports ../SouthAisleBay.glb and
renders EEVEE previews into ../Preview.  Everything is deterministic.
"""
import bpy
import bmesh
import math
import os
import random
import sys
import time

import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout as L  # noqa: E402

ROOT = os.path.dirname(HERE)
TEX = os.path.join(ROOT, 'Textures')
PREVIEW = os.environ.get('BAY_PREVIEW') or os.path.join(ROOT, 'Preview')   # BAY_PREVIEW: scratch folder for test renders
RND = random.Random(1150)
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
MATS = {}
EXPORT = []            # objects that go into the GLB
T0 = time.time()


def log(*a):
    print('[bay %6.1fs]' % (time.time() - T0), *a, flush=True)


def smooth(e0, e1, x):
    """Smoothstep."""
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
    """Load a texture once; data maps are flagged Non-Color."""
    path = os.path.join(TEX, name)
    img = bpy.data.images.get(name) or bpy.data.images.load(path)
    img.colorspace_settings.name = 'sRGB' if colour else 'Non-Color'
    return img


DETAIL = []            # materials that carry preview-only detail nodes: (plain links, detail links)
DETAIL_REPEAT = 0.30   # metres per repeat of the detail maps (see tex_detail.py)


def pbr(name, tex=None, grime=True, extend='REPEAT', detail=None):
    """Principled material from a <tex>_BaseColor/_Normal/_ORM set.
    Base colour is multiplied by the Grime vertex colours.
    detail=(su, sv, texels_u, texels_v): add the close-range detail layer;
    su, sv are how many times the detail maps repeat across UV 0..1 and
    texels_* the size of the hero map (for the one-texel UV jitter)."""
    if name in MATS:
        return MATS[name]
    tex = tex or name
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes['Principled BSDF']
    base = nt.nodes.new('ShaderNodeTexImage')
    base.image = image(tex + '_BaseColor.png', True)
    base.extension = extend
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
        base_in = mix.inputs[6]
    else:
        nt.links.new(base.outputs['Color'], bsdf.inputs['Base Color'])
        base_in = bsdf.inputs['Base Color']
    orm = nt.nodes.new('ShaderNodeTexImage')
    orm.image = image(tex + '_ORM.png', False)
    orm.extension = extend
    sep = nt.nodes.new('ShaderNodeSeparateColor')
    nt.links.new(orm.outputs['Color'], sep.inputs[0])
    nt.links.new(sep.outputs[1], bsdf.inputs['Roughness'])
    nt.links.new(sep.outputs[2], bsdf.inputs['Metallic'])
    out = nt.nodes.new('ShaderNodeGroup')
    out.node_tree = gltf_output_group()
    nt.links.new(sep.outputs[0], out.inputs[0])
    nrm = nt.nodes.new('ShaderNodeTexImage')
    nrm.image = image(tex + '_Normal.png', False)
    nrm.extension = extend
    nm = nt.nodes.new('ShaderNodeNormalMap')
    nt.links.new(nrm.outputs['Color'], nm.inputs['Color'])
    nt.links.new(nm.outputs['Normal'], bsdf.inputs['Normal'])
    if detail:
        add_detail(nt, bsdf, base, orm, nrm, sep, nm, base_in, detail)
    MATS[name] = m
    return m


def add_detail(nt, bsdf, base, orm, nrm, sep, nm, base_in, detail):
    """Close-range detail layer (Blender preview only; glTF has no detail
    maps, so export_glb() unplugs these links and plugs them back after).
    - the hero UV is jittered by about one texel so magnified texels turn grainy
    - a detail normal is added to the hero normal: scratches and pits where
      the hero roughness is low (polished), sandy grain where it is high
    - roughness and albedo get a fine breakup."""
    su, sv, tu, tv = detail
    N = nt.nodes.new
    Lk = nt.links.new

    def dimg(name):
        nd = N('ShaderNodeTexImage')
        nd.image = image(name, False)
        nd.extension = 'REPEAT'
        return nd
    uv = N('ShaderNodeUVMap')
    mp = N('ShaderNodeVectorMath'); mp.operation = 'MULTIPLY'
    mp.inputs[1].default_value = (su, sv, 1.0)
    Lk(uv.outputs[0], mp.inputs[0])
    dm, dg, mk, jt = dimg('DetailMarble_Normal.png'), dimg('DetailGrain_Normal.png'), dimg('Detail_Mask.png'), dimg('Detail_Jitter.png')
    for nd in (dm, dg, mk):
        Lk(mp.outputs[0], nd.inputs['Vector'])
    # jitter sampled at a different scale so it does not line up with the scratches
    mp2 = N('ShaderNodeVectorMath'); mp2.operation = 'MULTIPLY'
    mp2.inputs[1].default_value = (su * 1.37, sv * 1.37, 1.0)
    Lk(uv.outputs[0], mp2.inputs[0]); Lk(mp2.outputs[0], jt.inputs['Vector'])
    j0 = N('ShaderNodeVectorMath'); j0.operation = 'SUBTRACT'; j0.inputs[1].default_value = (0.5, 0.5, 0.5)
    Lk(jt.outputs['Color'], j0.inputs[0])
    j1 = N('ShaderNodeVectorMath'); j1.operation = 'MULTIPLY'; j1.inputs[1].default_value = (1.3 / tu, 1.3 / tv, 0.0)
    Lk(j0.outputs[0], j1.inputs[0])
    j2 = N('ShaderNodeVectorMath'); j2.operation = 'ADD'
    Lk(uv.outputs[0], j2.inputs[0]); Lk(j1.outputs[0], j2.inputs[1])
    # how matt is the hero surface here: 0 polished marble, 1 brick, mortar, dirt
    matt = N('ShaderNodeMapRange'); matt.interpolation_type = 'SMOOTHSTEP'
    matt.inputs[1].default_value, matt.inputs[2].default_value = 0.50, 0.85
    Lk(sep.outputs[1], matt.inputs[0])
    dn = N('ShaderNodeMix'); dn.data_type = 'RGBA'
    Lk(matt.outputs[0], dn.inputs[0]); Lk(dm.outputs['Color'], dn.inputs[6]); Lk(dg.outputs['Color'], dn.inputs[7])
    d0 = N('ShaderNodeVectorMath'); d0.operation = 'SUBTRACT'; d0.inputs[1].default_value = (0.5, 0.5, 1.0)
    Lk(dn.outputs[2], d0.inputs[0])
    d1 = N('ShaderNodeVectorMath'); d1.operation = 'SCALE'; d1.inputs[3].default_value = 1.0
    Lk(d0.outputs[0], d1.inputs[0])
    d2 = N('ShaderNodeVectorMath'); d2.operation = 'ADD'
    Lk(nrm.outputs['Color'], d2.inputs[0]); Lk(d1.outputs[0], d2.inputs[1])
    msep = N('ShaderNodeSeparateColor')
    Lk(mk.outputs['Color'], msep.inputs[0])
    r0 = N('ShaderNodeMath'); r0.operation = 'SUBTRACT'; r0.inputs[1].default_value = 0.5
    Lk(msep.outputs[0], r0.inputs[0])
    r1 = N('ShaderNodeMath'); r1.operation = 'MULTIPLY_ADD'; r1.inputs[1].default_value = 0.36; r1.use_clamp = True
    Lk(r0.outputs[0], r1.inputs[0]); Lk(sep.outputs[1], r1.inputs[2])
    a0 = N('ShaderNodeMath'); a0.operation = 'MULTIPLY_ADD'; a0.inputs[1].default_value = 0.22; a0.inputs[2].default_value = 0.89
    Lk(msep.outputs[1], a0.inputs[0])
    a1 = N('ShaderNodeMath'); a1.operation = 'MULTIPLY'
    Lk(a0.outputs[0], a1.inputs[0]); Lk(msep.outputs[2], a1.inputs[1])
    a2 = N('ShaderNodeVectorMath'); a2.operation = 'SCALE'
    Lk(base.outputs['Color'], a2.inputs[0]); Lk(a1.outputs[0], a2.inputs[3])
    plain_links = [(base.outputs['Color'], base_in), (sep.outputs[1], bsdf.inputs['Roughness']), (nrm.outputs['Color'], nm.inputs['Color'])]
    detail_links = [(a2.outputs[0], base_in), (r1.outputs[0], bsdf.inputs['Roughness']), (d2.outputs[0], nm.inputs['Color'])]
    uv_links = [(j2.outputs[0], nd.inputs['Vector']) for nd in (base, orm, nrm)]
    info = dict(nt=nt, plain=plain_links, detail=detail_links, uv=uv_links)
    DETAIL.append(info)
    set_detail(info, True)


def set_detail(info, on):
    """Switch one material between its detailed and its plain glTF form."""
    nt = info['nt']
    for a, b in (info['detail'] if on else info['plain']):
        nt.links.new(a, b)
    for a, b in info['uv']:
        if on:
            nt.links.new(a, b)
        else:
            for lk in list(b.links):
                nt.links.remove(lk)


def plain(name, colour, rough=0.8, metal=0.0, emit=0.0, transmission=0.0):
    """Untextured material for placeholders, glass, flames and blockers."""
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
    if transmission:
        b.inputs['Transmission Weight'].default_value = transmission
        b.inputs['IOR'].default_value = 1.5
    MATS[name] = m
    return m


# ---------------------------------------------------------------- mesh builder
def collection(name):
    """Get or create a scene collection."""
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    return c


class MeshB:
    """Accumulates faces with per-corner UVs, then makes a welded object."""

    def __init__(self, name, mat, smooth_angle=None, coll='Bay', export=True):
        self.name, self.mat, self.smooth_angle = name, mat, smooth_angle
        self.coll, self.export = coll, export
        self.v, self.f, self.uv = [], [], []

    def face(self, pts, uvs, facing=None):
        """Add a polygon; reversed if needed so its normal follows `facing`."""
        pts = [Vector(p) for p in pts]
        if facing is not None and len(pts) >= 3:
            n = Vector((0, 0, 0))
            for i in range(len(pts)):
                a, b = pts[i], pts[(i + 1) % len(pts)]
                n += Vector(((a.y - b.y) * (a.z + b.z), (a.z - b.z) * (a.x + b.x), (a.x - b.x) * (a.y + b.y)))
            if n.length < 1e-10:
                return
            if n.dot(facing) < 0:
                pts, uvs = pts[::-1], list(uvs)[::-1]
        i = len(self.v)
        self.v.extend(pts)
        self.f.append(tuple(range(i, i + len(pts))))
        self.uv.extend(uvs)

    def sheet(self, fun, nu, nv, uvf, facing_fun):
        """Parametric grid: fun(u, v) -> point, uvf(u, v) -> uv."""
        P = [[Vector(fun(i / nu, j / nv)) for j in range(nv + 1)] for i in range(nu + 1)]
        for i in range(nu):
            for j in range(nv):
                q = [P[i][j], P[i + 1][j], P[i + 1][j + 1], P[i][j + 1]]
                uv = [uvf(i / nu, j / nv), uvf((i + 1) / nu, j / nv), uvf((i + 1) / nu, (j + 1) / nv), uvf(i / nu, (j + 1) / nv)]
                self.face(q, uv, facing_fun((q[0] + q[2]) / 2))

    def lathe(self, profile, segs, centre, uvf, flip=False):
        """Revolve an (r, z) profile about a vertical axis through centre."""
        cx, cy = centre
        for k in range(len(profile) - 1):
            (r0, z0), (r1, z1) = profile[k], profile[k + 1]
            for i in range(segs):
                a0, a1 = 2 * math.pi * i / segs, 2 * math.pi * (i + 1) / segs
                q = [(cx + r0 * math.cos(a0), cy + r0 * math.sin(a0), z0), (cx + r0 * math.cos(a1), cy + r0 * math.sin(a1), z0),
                     (cx + r1 * math.cos(a1), cy + r1 * math.sin(a1), z1), (cx + r1 * math.cos(a0), cy + r1 * math.sin(a0), z1)]
                uv = [uvf(i / segs, k), uvf((i + 1) / segs, k), uvf((i + 1) / segs, k + 1), uvf(i / segs, k + 1)]
                am = (a0 + a1) / 2
                out = Vector((math.cos(am), math.sin(am), 0)) * (r0 + r1) + Vector((0, 0, (r0 - r1) * 2 if abs(z1 - z0) < 1e-6 else 0))
                if abs(z1 - z0) < 1e-6:
                    out = Vector((0, 0, 1 if r0 > r1 else -1))
                self.face(q, uv, -out if flip else out)

    def box(self, lo, hi, uv_scale=1.0, bevel=0.0, skip=()):
        """Axis-aligned box with optional chamfered vertical and top edges; box-mapped UVs."""
        (x0, y0, z0), (x1, y1, z1) = lo, hi
        b = bevel
        faces = [  # (corner list, facing)
            ([(x0 + b, y0, z0), (x1 - b, y0, z0), (x1 - b, y0, z1 - b), (x0 + b, y0, z1 - b)], -Y),
            ([(x0 + b, y1, z0), (x1 - b, y1, z0), (x1 - b, y1, z1 - b), (x0 + b, y1, z1 - b)], Y),
            ([(x0, y0 + b, z0), (x0, y1 - b, z0), (x0, y1 - b, z1 - b), (x0, y0 + b, z1 - b)], -X),
            ([(x1, y0 + b, z0), (x1, y1 - b, z0), (x1, y1 - b, z1 - b), (x1, y0 + b, z1 - b)], X),
            ([(x0 + b, y0 + b, z1), (x1 - b, y0 + b, z1), (x1 - b, y1 - b, z1), (x0 + b, y1 - b, z1)], Z),
            ([(x0 + b, y0 + b, z0), (x1 - b, y0 + b, z0), (x1 - b, y1 - b, z0), (x0 + b, y1 - b, z0)], -Z)]
        if b:
            faces += [
                ([(x0 + b, y0, z1 - b), (x1 - b, y0, z1 - b), (x1 - b, y0 + b, z1), (x0 + b, y0 + b, z1)], Z - Y),
                ([(x0 + b, y1, z1 - b), (x1 - b, y1, z1 - b), (x1 - b, y1 - b, z1), (x0 + b, y1 - b, z1)], Z + Y),
                ([(x0, y0 + b, z1 - b), (x0, y1 - b, z1 - b), (x0 + b, y1 - b, z1), (x0 + b, y0 + b, z1)], Z - X),
                ([(x1, y0 + b, z1 - b), (x1, y1 - b, z1 - b), (x1 - b, y1 - b, z1), (x1 - b, y0 + b, z1)], Z + X)]
            for sx, sy in ((0, 0), (1, 0), (0, 1), (1, 1)):
                xa, xb = (x0, x0 + b) if sx == 0 else (x1, x1 - b)
                ya, yb = (y0, y0 + b) if sy == 0 else (y1, y1 - b)
                n = Vector((-1 if sx == 0 else 1, -1 if sy == 0 else 1, 0))
                faces.append(([(xb, ya, z0), (xa, yb, z0), (xa, yb, z1 - b), (xb, ya, z1 - b)], n))
                faces.append(([(xb, ya, z1 - b), (xa, yb, z1 - b), (xb, yb, z1)], n + Z))
        for k, (pts, n) in enumerate(faces):
            if k in skip:
                continue
            self.face(pts, [box_uv(p, n, uv_scale) for p in pts], n)

    def build(self, parent=None, weld=2e-4):
        """Create the Blender object."""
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
        collection(self.coll).objects.link(ob)
        if parent is not None:
            ob.parent = parent
        if self.export:
            EXPORT.append(ob)
        return ob


def box_uv(p, n, scale):
    """Box projection: pick the plane the normal faces most."""
    p = Vector(p)
    ax = max(range(3), key=lambda i: abs(n[i]))
    if ax == 0:
        return (p.y / scale, p.z / scale)
    if ax == 1:
        return (p.x / scale, p.z / scale)
    return (p.x / scale, p.y / scale)


def tile(mb, O, U, V, N, a0, a1, b0, b1, proud, back, bevel, gap, uvf, sub=0.55, xf=None):
    """One stone slab on a plane: a subdivided face, a bevel ring and
    side faces going back into the joint.  (a, b) are plane coordinates."""
    def P(a, b, d):
        p = O + U * a + V * b + N * d
        return xf(p, a, b) if xf else p
    A0, A1, B0, B1 = a0 + gap, a1 - gap, b0 + gap, b1 - gap
    bv = min(bevel, (A1 - A0) * 0.3, (B1 - B0) * 0.3)
    ia0, ia1, ib0, ib1 = A0 + bv, A1 - bv, B0 + bv, B1 - bv
    na, nb = max(1, round((ia1 - ia0) / sub)), max(1, round((ib1 - ib0) / sub))
    for i in range(na):
        for j in range(nb):
            aa = [ia0 + (ia1 - ia0) * k / na for k in (i, i + 1)]
            bb = [ib0 + (ib1 - ib0) * k / nb for k in (j, j + 1)]
            c = [(aa[0], bb[0]), (aa[1], bb[0]), (aa[1], bb[1]), (aa[0], bb[1])]
            mb.face([P(a, b, proud) for a, b in c], [uvf(a, b) for a, b in c], N)
    inner = [(ia0, ib0), (ia1, ib0), (ia1, ib1), (ia0, ib1)]
    outer = [(A0, B0), (A1, B0), (A1, B1), (A0, B1)]
    for k in range(4):
        i0, i1, o0, o1 = inner[k], inner[(k + 1) % 4], outer[k], outer[(k + 1) % 4]
        side = [-V, U, V, -U][k]
        mb.face([P(*o0, proud - bv * 0.7), P(*o1, proud - bv * 0.7), P(*i1, proud), P(*i0, proud)],
                [uvf(*o0), uvf(*o1), uvf(*i1), uvf(*i0)], N + side)
        # the edge of the slab shows the stone just inside it (not one texel smeared back)
        dep = min(0.04, abs(proud - back), (A1 - A0) * 0.4, (B1 - B0) * 0.4)
        ia, ib = [(0, dep), (-dep, 0), (0, -dep), (dep, 0)][k]
        mb.face([P(*o0, back), P(*o1, back), P(*o1, proud - bv * 0.7), P(*o0, proud - bv * 0.7)],
                [uvf(o0[0] + ia, o0[1] + ib), uvf(o1[0] + ia, o1[1] + ib), uvf(*o1), uvf(*o0)], side)


def pierced(mb, O, U, V, N, a0, a1, b0, b1fun, depth, openings, uvf, sub=0.6):
    """A flat wall face with round-headed openings, built as vertical strips.
    openings: (centre, half width, sill, spring).  b1fun(a) is the top edge."""
    cuts = {a0, a1}
    for (ac, hw, sill, spring) in openings:
        for k in range(17):
            cuts.add(ac - hw + 2 * hw * k / 16)
    n = max(1, round((a1 - a0) / sub))
    for k in range(n + 1):
        cuts.add(a0 + (a1 - a0) * k / n)
    cuts = sorted(c for c in cuts if a0 - 1e-9 <= c <= a1 + 1e-9)

    def P(a, b):
        return O + U * a + V * b + N * depth

    def quad(aa, ab, lo_a, lo_b, hi_a, hi_b):
        nb = max(1, round(((hi_a + hi_b) - (lo_a + lo_b)) / 2 / sub))
        for j in range(nb):
            t0, t1 = j / nb, (j + 1) / nb
            c = [(aa, lo_a + (hi_a - lo_a) * t0), (ab, lo_b + (hi_b - lo_b) * t0),
                 (ab, lo_b + (hi_b - lo_b) * t1), (aa, lo_a + (hi_a - lo_a) * t1)]
            mb.face([P(a, b) for a, b in c], [uvf(a, b) for a, b in c], N)
    for aa, ab in zip(cuts[:-1], cuts[1:]):
        if ab - aa < 1e-6:
            continue
        mid = (aa + ab) / 2
        hit = None
        for (ac, hw, sill, spring) in openings:
            if abs(mid - ac) < hw:
                hit = (ac, hw, sill, spring)
        if hit is None:
            quad(aa, ab, b0, b0, b1fun(aa), b1fun(ab))
        else:
            ac, hw, sill, spring = hit
            head = lambda a: spring + math.sqrt(max(0.0, hw * hw - (a - ac) ** 2))
            if sill > b0 + 1e-6:
                quad(aa, ab, b0, b0, sill, sill)
            quad(aa, ab, head(aa), head(ab), b1fun(aa), b1fun(ab))


def reveal(mb, xc, hw, sill, spring, ya, yb, scale=2.0):
    """Jambs, sill and arched soffit of a window opening through the wall."""
    pts = [(xc - hw, sill), (xc - hw, spring)]
    pts += [(xc - hw * math.cos(math.pi * k / 16), spring + hw * math.sin(math.pi * k / 16)) for k in range(1, 16)]
    pts += [(xc + hw, spring), (xc + hw, sill), (xc - hw, sill)]
    run = 0.0
    for (xa, za), (xb, zb) in zip(pts[:-1], pts[1:]):
        ln = math.hypot(xb - xa, zb - za)
        inward = Vector((xc - (xa + xb) / 2, 0, (sill + spring) / 2 + 0.3 - (za + zb) / 2))
        nd = max(1, round(abs(yb - ya) / 0.4))
        for j in range(nd):
            y0, y1 = ya + (yb - ya) * j / nd, ya + (yb - ya) * (j + 1) / nd
            mb.face([(xa, y0, za), (xb, y0, zb), (xb, y1, zb), (xa, y1, za)],
                    [(run / scale, y0 / scale), ((run + ln) / scale, y0 / scale), ((run + ln) / scale, y1 / scale), (run / scale, y1 / scale)], inward)
        run += ln


# ---------------------------------------------------------------- the bay
def uv_floor(x, y):
    return ((x - L.FX0) / L.EXT, (y - L.FY0) / L.EXT)


def uv_wall(x, z):
    return ((x - L.WX0) / L.WEXT, z / L.WMAP_H)


def build_floor():
    """Every pavement slab as its own bevelled, slightly tilted tile."""
    mb = MeshB('Floor', pbr('Floor', extend='EXTEND', detail=(L.EXT / DETAIL_REPEAT, L.EXT / DETAIL_REPEAT, 4096, 4096)), smooth_angle=None)
    # a base sheet under the joints
    mb.face([(L.FX0, L.FY0, -0.012), (L.FX1, L.FY0, -0.012), (L.FX1, L.FY1, -0.012), (L.FX0, L.FY1, -0.012)],
            [uv_floor(L.FX0, L.FY0), uv_floor(L.FX1, L.FY0), uv_floor(L.FX1, L.FY1), uv_floor(L.FX0, L.FY1)], Z)
    for s in L.floor_slabs():
        cx, cy = (s['x0'] + s['x1']) / 2, (s['y0'] + s['y1']) / 2

        def xf(p, a, b, s=s, cx=cx, cy=cy):
            return p + Z * (s['tx'] * (a - cx) + s['ty'] * (b - cy))
        jr = random.Random(s['seed'] + 3)               # no two joints are the same width
        tile(mb, Vector((0, 0, 0)), X, Y, Z, s['x0'], s['x1'], s['y0'], s['y1'],
             s['dz'], -0.012, jr.uniform(0.006, 0.012), jr.choice([0.0014, 0.0020, 0.0024, 0.0030, 0.0042]), uv_floor, 0.6, xf)
    mb.build()
    # plain floor running on through the pier passage (context)
    cb = MeshB('Context_FloorBeyond', pbr('MarbleWhite'))
    for i in range(6):
        x0, x1 = L.FX1 + i * 0.9, L.FX1 + (i + 1) * 0.9
        cb.face([(x0, 1.5, -0.004), (x1, 1.5, -0.004), (x1, 8.7, -0.004), (x0, 8.7, -0.004)],
                [(x0 / 2, 0.75), (x1 / 2, 0.75), (x1 / 2, 4.35), (x0 / 2, 4.35)], Z)
    cb.build()


def lower_openings():
    return [(xc, L.LIGHT_W / 2, L.WIN_SILL, L.WIN_SPRING) for xc in L.LIGHTS]


def build_wall():
    """Outer wall: the window wall at Y = 14.0 in stretches between wall
    piers that stand 0.7 m forward opposite the columns; brick backing,
    revetment slabs, pierced window surrounds, reveals, parapet slabs and
    lattices, cornice, mosaic lunette."""
    N = -Y
    back = -0.03                                   # backing plane sits 30 mm behind the datum
    mat = pbr('Wall', extend='EXTEND', detail=(L.WEXT / DETAIL_REPEAT, L.WMAP_H / DETAIL_REPEAT, 4096, 2048))
    mb = MeshB('Wall_Revetment', mat)
    for (x0, x1, wy, kind) in L.WALL_SEGMENTS:
        pierced(mb, Vector((0, wy, 0)), X, Z, N, x0, x1, 0.0, lambda a: L.WALL_H, back,
                lower_openings() if kind in ('hero', 'strip') else [], uv_wall)
    for s in L.wall_slabs():
        O = Vector((0, s['wy'], 0))
        if s['state'] == 'missing':
            bricks(mb, s, back, lambda x, z: True)
            continue
        if s['state'] == 'broken':
            broken_slab(mb, O, N, s, back)
            bricks(mb, s, back, lambda x, z, s=s: z - s['z0'] < L.broken_h(s, x) + 0.03)
            continue
        if s['kind'] == 'surround':
            pierced(mb, O, X, Z, N, s['x0'], s['x1'], s['z0'], lambda a, s=s: s['z1'], s['proud'], lower_openings(), uv_wall, 0.5)
            continue
        xf = None
        if s['state'] == 'slipped':
            ang = RND.choice([-1, 1]) * RND.uniform(0.004, 0.008)
            cx, cz = (s['x0'] + s['x1']) / 2, (s['z0'] + s['z1']) / 2

            def xf(p, a, b, ang=ang, cx=cx, cz=cz):
                # dropped 14 mm, turned a little in its plane, foot kicked out
                return p + Z * (-0.014 + ang * (a - cx)) + X * (-ang * (b - cz)) + N * (0.010 * (1 - (b - cz) / 1.2))
        bev = 0.012 if s['kind'] in ('plinth', 'band') else 0.006
        if xf is None:
            # no slab is set dead true: each stands a hair proud or shy and leans a little,
            # so reflections break from slab to slab and the fillets are not ruled lines
            jr = random.Random(s['seed'] + 9)
            amp = 0.0022 if s['kind'] == 'fillet' else 0.0014
            d0, ta, tb = jr.uniform(-amp, amp), jr.gauss(0, 0.0012), jr.gauss(0, 0.0010)
            cx, cz = (s['x0'] + s['x1']) / 2, (s['z0'] + s['z1']) / 2
            long_fillet = s['kind'] == 'fillet' and (s['x1'] - s['x0']) > 0.5

            def xf(p, a, b, d0=d0, ta=ta, tb=tb, cx=cx, cz=cz, lf=long_fillet, sd=s['seed']):
                q = p + N * (d0 + ta * (a - cx) + tb * (b - cz))
                if lf:                                   # the long horizontal fillets wander a millimetre or two
                    q = q + Z * (0.0018 * vnoise(a * 2.3, sd * 0.01))
                return q
        tile(mb, O, X, Z, N, s['x0'], s['x1'], s['z0'], s['z1'], s['proud'], back, bev, 0.0013, uv_wall, 0.3 if s['kind'] == 'fillet' and (s['x1'] - s['x0']) > 0.5 else 0.6, xf)
    mb.build()
    build_debris(L.wall_slabs(), back)

    white = pbr('MarbleWhite')
    # the returns of the wall piers (0.7 m deep), lined from the pier map
    pr = MeshB('Wall_PierReturns', pier_material())
    pc = MeshB('Wall_PierCornice', white)
    pu = MeshB('Wall_PierUpper', pbr('MosaicGold'))
    pslabs = L.pier_slabs()
    for k, (x0, x1, wy, kind) in enumerate(L.WALL_SEGMENTS):
        if kind != 'pier':
            continue
        depth = L.WALL_Y - wy
        for xs, n, off in ((x0, -X, 1.9 + 0.7 * k), (x1, X, 4.6 - 0.5 * k)):
            O = Vector((xs, wy, 0))
            uvf = lambda a_, b_, off=off: ((a_ + off) / L.PIER_MAP_W, b_ / L.WMAP_H)
            bx = xs - n.x * 0.03
            pr.face([(bx, wy, 0), (bx, wy + depth, 0), (bx, wy + depth, L.WALL_H), (bx, wy, L.WALL_H)],
                    [uvf(0, 0), uvf(depth, 0), uvf(depth, L.WALL_H), uvf(0, L.WALL_H)], n)
            for s in pslabs:
                a0, a1 = max(s['x0'] - off, 0.0), min(s['x1'] - off, depth)
                if a1 - a0 < 0.03:
                    continue
                tile(pr, O, Y, Z, n, a0, a1, s['z0'], s['z1'], s['proud'], -0.03, 0.006, 0.0013, uvf, 0.7)
            pc.box((min(xs, xs + n.x * 0.17) - 0.01, wy - 0.17, L.WALL_H), (max(xs, xs + n.x * 0.17) + 0.01, L.WALL_Y, L.SPRING + 0.03), 2.0, 0.03)
        # the pier runs on above the cornice as a pilaster into the vault
        pu.box((x0 + 0.04, wy + 0.03, L.SPRING + 0.03), (x1 - 0.04, L.WALL_Y + 0.02, L.CROWN + 0.03), 5.9)
    pr.build(); pc.build(); pu.build()

    # window reveals, parapets and marble lattices
    rv = MeshB('Wall_WindowReveals', white, smooth_angle=math.radians(30))
    lat = MeshB('Wall_WindowLattice', mat)
    yl = L.WALL_Y + L.LATTICE_Y
    for xc in L.LIGHTS:
        hw = L.LIGHT_W / 2
        reveal(rv, xc, hw, L.WIN_SILL, L.WIN_SPRING, L.WALL_Y - 0.036, L.WALL_Y + L.WALL_T)
        # solid slab closing the foot of the light (carved cross is in the map)
        lat.face([(xc - hw, yl, L.WIN_SILL), (xc + hw, yl, L.WIN_SILL), (xc + hw, yl, L.WIN_PARAPET), (xc - hw, yl, L.WIN_PARAPET)],
                 [uv_wall(xc - hw, L.WIN_SILL), uv_wall(xc + hw, L.WIN_SILL), uv_wall(xc + hw, L.WIN_PARAPET), uv_wall(xc - hw, L.WIN_PARAPET)], -Y)
        lattice(lat, xc, hw, L.WIN_PARAPET, L.WIN_SPRING, yl, uv_wall, seed=int(xc * 10) + 100)
    # upper windows in the lunette
    lat2 = MeshB('Wall_UpperLattice', white)
    for k, (xc, w) in enumerate(L.UP_WINDOWS):
        reveal(rv, xc, w / 2, L.UP_SILL, L.UP_SPRING, L.WALL_Y, L.WALL_Y + L.WALL_T)
        lattice(lat2, xc, w / 2, L.UP_SILL, L.UP_SPRING, yl, lambda x, z: (x / 2, z / 2), seed=99 + k)
    rv.build(); lat.build(); lat2.build()

    # projecting cornice at the top of the marble, stretch by stretch
    co = MeshB('Wall_Cornice', white, smooth_angle=math.radians(50))
    z0, z1 = L.CORNICE
    prof = [(0.03, z0 - 0.02), (-0.05, z0 - 0.02), (-0.065, z0 + 0.02), (-0.13, z0 + 0.065), (-0.17, z0 + 0.085), (-0.185, z0 + 0.10),
            (-0.185, z1 - 0.012), (-0.173, z1), (0.03, z1)]
    for (sx0, sx1, wy, kind) in L.WALL_SEGMENTS:
        n = max(1, round((sx1 - sx0) / 0.5))
        for i in range(n):
            xa, xb = sx0 + (sx1 - sx0) * i / n, sx0 + (sx1 - sx0) * (i + 1) / n
            run = 0.0
            for (ya, za), (yb, zb) in zip(prof[:-1], prof[1:]):
                ln = math.hypot(yb - ya, zb - za)
                # outward is toward -Y (into the aisle), top faces up, bottom faces down
                face_n = Vector((0, -abs(zb - za) - 1e-6, (ya - yb) if abs(zb - za) < 0.03 else 0))
                if abs(zb - za) < 1e-6:
                    face_n = Z if za > z0 + 0.05 else -Z
                co.face([(xa, wy + ya, za), (xb, wy + ya, za), (xb, wy + yb, zb), (xa, wy + yb, zb)],
                        [(xa / 2, run / 2), (xb / 2, run / 2), (xb / 2, (run + ln) / 2), (xa / 2, (run + ln) / 2)], face_n)
                run += ln
    co.build()

    # mosaic lunette above the cornice, pierced by the upper windows
    lu = MeshB('Wall_Lunette', pbr('MosaicGold'))
    pierced(lu, Vector((0, L.WALL_Y, 0)), X, Z, N, L.WX0, L.PIER_X, L.SPRING, lambda a: L.CROWN + 0.02, 0.0,
            [(xc, w / 2, L.UP_SILL, L.UP_SPRING) for xc, w in L.UP_WINDOWS], lambda a, b: (a / 5.9, b / 5.9))
    lu.build()


def pier_material():
    return pbr('Pier', extend='EXTEND', detail=(L.PIER_MAP_W / DETAIL_REPEAT, L.WMAP_H / DETAIL_REPEAT, 2048, 2048))


def bricks(mb, s, back, keep):
    """Real bricks standing proud of their mortar beds where a slab is lost.
    Each is a chamfered block with its own projection; a few are missing."""
    r = random.Random(s['seed'] + 5)
    for (z0, z1, row) in L.brick_courses(s):
        for (x0, x1) in row:
            if not keep((x0 + x1) / 2, (z0 + z1) / 2) or r.random() < 0.06:
                continue
            d0 = back - 0.002
            d1 = back + r.uniform(0.005, 0.013)
            b = 0.004
            sk = r.uniform(-0.003, 0.003)                       # one end sits further out

            def P(x, z, d):
                return Vector((x, s['wy'] - (d + sk * (x - x0) / (x1 - x0)), z))
            o = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
            i = [(x0 + b, z0 + b), (x1 - b, z0 + b), (x1 - b, z1 - b), (x0 + b, z1 - b)]
            mb.face([P(x, z, d1) for x, z in i], [uv_wall(x, z) for x, z in i], -Y)
            for k in range(4):
                o0, o1, i0, i1 = o[k], o[(k + 1) % 4], i[k], i[(k + 1) % 4]
                side = [-Z, X, Z, -X][k]
                mb.face([P(*o0, d1 - b), P(*o1, d1 - b), P(*i1, d1), P(*i0, d1)],
                        [uv_wall(*o0), uv_wall(*o1), uv_wall(*i1), uv_wall(*i0)], side - Y)
                mb.face([P(*o0, d0), P(*o1, d0), P(*o1, d1 - b), P(*o0, d1 - b)],
                        [uv_wall(*i0), uv_wall(*i1), uv_wall(*i1), uv_wall(*i0)], side)


def broken_slab(mb, O, N, s, back):
    """A panel that has lost its lower corner: the face stops at a scalloped
    break line, the thickness of the slab shows along the break, and the
    wedge between the two cracks that run on into the slab stands a couple
    of millimetres proud (layout.broken_offset)."""
    gap = 0.0013
    x0, x1, zt = s['x0'] + gap, s['x1'] - gap, s['z1'] - gap
    n = max(8, round((x1 - x0) / 0.006))
    xs = [x0 + (x1 - x0) * k / n for k in range(n + 1)]
    zb = [max(s['z0'] + gap, s['z0'] + L.broken_h(s, x)) for x in xs]
    pr = s['proud']

    def P(x, z, d):
        return O + X * x + Z * z + N * d

    def F(x, z):
        return P(x, z, pr + L.broken_offset(s, x, z))
    nv = 26
    rows = [(j / nv) ** 1.6 for j in range(nv + 1)]          # closer rows near the break
    for k in range(n):
        xa, xb, za, zc = xs[k], xs[k + 1], zb[k], zb[k + 1]
        for j in range(nv):
            f0, f1 = rows[j], rows[j + 1]
            q = [(xa, za + (zt - za) * f0), (xb, zc + (zt - zc) * f0), (xb, zc + (zt - zc) * f1), (xa, za + (zt - za) * f1)]
            mb.face([F(x, z) for x, z in q], [uv_wall(x, z) for x, z in q], N)
        # the break: a shell-shaped face running back to the wall.  It dives in
        # steeply at the arris, then runs back under the slab by a varying amount.
        ua = 0.004 + 0.007 * (0.5 + 0.5 * vnoise(xa * 55, 3.3))
        ub = 0.004 + 0.007 * (0.5 + 0.5 * vnoise(xb * 55, 3.3))
        wa = 0.010 + 0.012 * (0.5 + 0.5 * vnoise(xa * 23, 7.7))
        wb = 0.010 + 0.012 * (0.5 + 0.5 * vnoise(xb * 23, 7.7))
        mid = pr - 0.009
        mb.face([F(xa, za), F(xb, zc), P(xb, zc + ub, mid), P(xa, za + ua, mid)],
                [uv_wall(xa, za + 0.004), uv_wall(xb, zc + 0.004), uv_wall(xb, zc + 0.012), uv_wall(xa, za + 0.012)], -Z)
        mb.face([P(xa, za + ua, mid), P(xb, zc + ub, mid), P(xb, zc + ub + wb, back), P(xa, za + ua + wa, back)],
                [uv_wall(xa, za + 0.012), uv_wall(xb, zc + 0.012), uv_wall(xb, zc + 0.022), uv_wall(xa, za + 0.022)], -Z)
        mb.face([P(xa, zt, pr), P(xb, zt, pr), P(xb, zt, back), P(xa, zt, back)], [uv_wall(xa, zt)] * 2 + [uv_wall(xb, zt)] * 2, Z)
    for x, zlo in ((x0, zb[0]), (x1, zb[-1])):
        mb.face([P(x, zlo, pr), P(x, zt, pr), P(x, zt, back), P(x, zlo, back)], [uv_wall(x, zlo), uv_wall(x, zt), uv_wall(x, zt), uv_wall(x, zlo)],
                -X if x == x0 else X)


def mortar_dabs(mb, s, back):
    """Dabs of bedding mortar standing off the brick where a slab is lost:
    low flat-topped domes with a ragged outline (positions from layout, so
    the painted mortar in the Wall map lies exactly on them)."""
    seg = 14
    for dab in L.mortar_dabs(s):
        x, z, rx, rz, th, sd = dab
        top = back + 0.008 + th * 0.75
        prof = [(0.0, top), (0.45, top - 0.0010), (0.72, top - 0.0035), (0.92, top - 0.0085), (1.10, back + 0.003)]
        ring = []
        for (f, d) in prof:
            row = []
            for i in range(seg):
                a = 2 * math.pi * i / seg
                rr = f * L.dab_radius(dab, a)
                dd = d + (0.0012 * vnoise(i * 1.9 + sd, f * 7.0) if 0 < f < 1 else 0.0)
                px_, pz_ = x + rx * rr * math.cos(a), z + rz * rr * math.sin(a)
                row.append((Vector((px_, s['wy'] - dd, pz_)), uv_wall(px_, pz_)))
            ring.append(row)
        for k in range(len(prof) - 1):
            for i in range(seg):
                j = (i + 1) % seg
                if k == 0:
                    q = [ring[0][0], ring[1][i], ring[1][j]]
                else:
                    q = [ring[k][i], ring[k + 1][i], ring[k + 1][j], ring[k][j]]
                c = sum((v[0] for v in q), Vector()) / len(q)
                mb.face([v[0] for v in q], [v[1] for v in q], Vector((c.x - x, -1.5 * max(rx, rz), c.z - z)) if k else -Y)


def shard(mb, r, pos, rad, thick, yaw, tilt, uv_c, uv_mirror=False, lean=None):
    """One fallen fragment of a slab: an irregular flat polygon with broken
    edges.  pos: where its middle rests; uv_c: (x, z) on the wall map that
    its polished face shows; lean: (axis angle) to prop it against the wall."""
    n = r.choice([4, 5, 5, 6])
    # keep the polygon from collapsing: spread the corners
    angs = [2 * math.pi * (k + r.uniform(-0.3, 0.3)) / n for k in range(n)]
    top, bot = [], []
    asp = r.uniform(0.45, 0.9)                               # splinters are longer than wide
    for a in angs:
        rr = rad * r.uniform(0.5, 1.15)
        top.append((rr * math.cos(a), asp * rr * math.sin(a)))
        sh = r.uniform(0.75, 1.12)                           # the broken edge is never square to the face
        bot.append((rr * sh * math.cos(a + r.uniform(-0.12, 0.12)), asp * rr * sh * math.sin(a + r.uniform(-0.12, 0.12))))
    rot = Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(tilt[0], 4, 'X') @ Matrix.Rotation(tilt[1], 4, 'Y')
    if lean is not None:
        rot = Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(lean, 4, 'X')
    org = Vector(pos)

    def W(p, z):
        return org + rot @ Vector((p[0], p[1], z))

    def uvt(p):
        sx = -1 if uv_mirror else 1
        return uv_wall(uv_c[0] + sx * p[0], uv_c[1] + p[1])
    nrm = rot @ Vector((0, 0, 1))
    mb.face([W(p, thick) for p in top], [uvt(p) for p in top], nrm)
    mb.face([W(p, 0.0) for p in bot], [uvt(p) for p in bot], -nrm)
    cen = W((0, 0), thick / 2)
    for k in range(n):
        j = (k + 1) % n
        q = [W(bot[k], 0.0), W(bot[j], 0.0), W(top[j], thick), W(top[k], thick)]
        # the broken edge shows pale bruised stone: sample the bruise along the break in the map
        e = [uv_wall(EDGE_UV[0] + 0.004 * k, EDGE_UV[1]), uv_wall(EDGE_UV[0] + 0.004 * k + 0.02, EDGE_UV[1]),
             uv_wall(EDGE_UV[0] + 0.004 * k + 0.02, EDGE_UV[1] + 0.006), uv_wall(EDGE_UV[0] + 0.004 * k, EDGE_UV[1] + 0.006)]
        mb.face(q, e, (q[0] + q[2]) / 2 - cen)


EDGE_UV = [0.0, 0.0]


def build_debris(slabs, back):
    """Mortar dabs on the exposed brick and fragments of the broken panel
    lying at the foot of the wall (their faces are cut from the surviving
    book-matched leaf, mirrored, so the veining belongs)."""
    mb = MeshB('Wall_Debris', pbr('Wall'), smooth_angle=math.radians(38))
    r = random.Random(1150 + 44)
    brk = [s for s in slabs if s['state'] == 'broken'][0]
    mis = [s for s in slabs if s['state'] == 'missing'][0]
    for s in (mis, brk):
        mortar_dabs(mb, s, back)
    sis = [s for s in slabs if s['pair'] == brk['pair'] and s is not brk][0]
    # bruised stone just above the break, about a third of the way along
    xe = brk['x0'] + 0.30 * (brk['x1'] - brk['x0'])
    EDGE_UV[0], EDGE_UV[1] = xe, brk['z0'] + L.broken_h(brk, xe) + 0.006
    yf = brk['wy'] - 0.060                                  # face of the skirting
    xm = (brk['x0'] + brk['x1']) / 2

    def face_uv():
        # the lost corner of the right leaf is the mirror of this part of the left leaf
        return (sis['x0'] + r.uniform(0.12, 0.5), sis['z0'] + r.uniform(0.10, 0.45))
    # three larger pieces on the pavement, one propped against the skirting
    shard(mb, r, (xm - 0.10, yf - 0.115, 0.004), 0.085, 0.024, 0.5, (0.03, -0.02), face_uv(), True)
    shard(mb, r, (xm + 0.24, yf - 0.20, 0.004), 0.060, 0.024, 2.1, (-0.04, 0.02), face_uv(), True)
    shard(mb, r, (xm - 0.33, yf - 0.012, 0.048), 0.070, 0.024, 0.12, (0, 0), face_uv(), True, lean=math.radians(76))
    # chips and crumbs, thinning out away from the wall
    for k in range(16):
        d = abs(r.gauss(0, 0.13)) + 0.02
        x = xm + r.gauss(-0.02, 0.30)
        rad = r.uniform(0.008, 0.026)
        shard(mb, r, (x, yf - d, 0.003), rad, r.uniform(0.006, 0.018), r.uniform(0, 6.28),
              (r.uniform(-0.12, 0.12), r.uniform(-0.12, 0.12)), face_uv(), True)
    # a few chips caught on the ledge of the skirting (z 0.25, 40 mm deep)
    for k in range(5):
        x = xm + r.gauss(0.0, 0.22)
        shard(mb, r, (x, brk['wy'] - r.uniform(0.030, 0.050), L.Z_PLINTH[1] + 0.001), r.uniform(0.007, 0.016), r.uniform(0.005, 0.011),
              r.uniform(0, 6.28), (r.uniform(-0.1, 0.1), r.uniform(-0.1, 0.1)), face_uv(), True)
    # two chips of the lost green slab
    grn = [s for s in slabs if s['kind'] == 'run' and s['stone'] == 'verde' and s['state'] == 'ok' and s['x0'] >= mis['x1'] - 0.01][0]
    for k in range(3):
        shard(mb, r, ((mis['x0'] + mis['x1']) / 2 + r.gauss(0.25, 0.2), yf - r.uniform(0.03, 0.22), 0.003), r.uniform(0.012, 0.03), r.uniform(0.008, 0.02),
              r.uniform(0, 6.28), (r.uniform(-0.1, 0.1), r.uniform(-0.1, 0.1)), (grn['x0'] + r.uniform(0.1, 0.6), grn['z0'] + r.uniform(0.1, 0.5)))
    mb.build()


def lattice(mb, xc, hw, z0, spring, y, uvf, seed=0):
    """Pierced marble window lattice: bars 90 mm wide round 200 mm panes."""
    bw, bd = 0.045, 0.07

    def bar(xa, xb, za, zb):
        lo, hi = (xa, y - bd / 2, za), (xb, y + bd / 2, zb)
        for pts, n in (([(xa, lo[1], za), (xb, lo[1], za), (xb, lo[1], zb), (xa, lo[1], zb)], -Y),
                       ([(xa, hi[1], za), (xb, hi[1], za), (xb, hi[1], zb), (xa, hi[1], zb)], Y),
                       ([(xa, lo[1], za), (xa, hi[1], za), (xa, hi[1], zb), (xa, lo[1], zb)], -X),
                       ([(xb, lo[1], za), (xb, hi[1], za), (xb, hi[1], zb), (xb, lo[1], zb)], X),
                       ([(xa, lo[1], za), (xb, lo[1], za), (xb, hi[1], za), (xa, hi[1], za)], -Z),
                       ([(xa, lo[1], zb), (xb, lo[1], zb), (xb, hi[1], zb), (xa, hi[1], zb)], Z)):
            mb.face(pts, [uvf(p[0], p[2]) for p in pts], n)
    # hand-cut: every lattice has its own spacing and bar widths, and sits a little off true
    r = random.Random(4400 + seed)
    y = y + r.uniform(-0.008, 0.008)
    nvb = max(1, round(2 * hw / 0.29)) - 1
    for k in range(1, nvb + 1):
        dx = -hw + 2 * hw * k / (nvb + 1) + r.uniform(-0.014, 0.014)
        w = bw * r.uniform(0.82, 1.18)
        top = spring + math.sqrt(max(0.0, hw * hw - dx * dx))
        bar(xc + dx - w, xc + dx + w, z0, top)
    z = z0
    top = spring + hw
    while z < top - 0.12:
        half = hw if z <= spring else math.sqrt(max(0.0, hw * hw - (z - spring) ** 2))
        w = bw * r.uniform(0.82, 1.18)
        zz = z + (r.uniform(-0.012, 0.012) if z > z0 else 0.0)
        bar(xc - half, xc + half, zz - w, zz + w)
        z += 0.29


def capital_height():
    """Load the capital height map (0..1) as a NumPy array, row 0 at the bottom."""
    img = bpy.data.images.load(os.path.join(TEX, 'Capital_Height.png'))
    img.colorspace_settings.name = 'Non-Color'
    w, h = img.size
    a = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(a)
    bpy.data.images.remove(img)
    return a.reshape(h, w, 4)[:, :, 0]


def build_column(idx, cx, cy, hmap):
    """One column: plinth, Attic base, bronze collars, verde antico shaft
    with entasis, displaced basket capital, impost block.  The parts hang
    from an empty that carries the column's individual lean."""
    names = L.COLUMN_NAMES
    root = bpy.data.objects.new('Column_' + names[idx], None)
    collection('Bay').objects.link(root)
    EXPORT.append(root)
    white = pbr('MarbleWhite')
    bronze = pbr('Bronze')
    c = (cx, cy)
    # ---- white marble base: square plinth and Attic mouldings
    base = MeshB('Column_%s_Base' % names[idx], white, smooth_angle=math.radians(35))
    chipped_block(base, (cx - 0.66, cy - 0.66, 0.0), (cx + 0.66, cy + 0.66, 0.20), 0.022, seed=idx)
    prof = [(0.60, 0.20)]
    for k in range(9):                              # lower torus
        a = -math.pi / 2 + math.pi * k / 8
        prof.append((0.585 + 0.055 * math.cos(a), 0.265 + 0.062 * math.sin(a)))
    prof += [(0.565, 0.335), (0.545, 0.345)]
    for k in range(7):                              # scotia
        a = math.pi * k / 6
        prof.append((0.545 - 0.035 * math.sin(a), 0.345 + 0.06 * k / 6))
    prof += [(0.555, 0.412)]
    for k in range(7):                              # upper torus
        a = -math.pi / 2 + math.pi * k / 6
        prof.append((0.535 + 0.038 * math.cos(a), 0.455 + 0.042 * math.sin(a)))
    prof += [(0.50, 0.50), (0.50, 0.52)]
    wob = lambda r, z: r * (1 + 0.004 * vnoise(z * 40, idx * 3.1))        # worn, not lathe-perfect
    base.lathe([(wob(r, z), z) for r, z in prof], 48, c, lambda u, k: (u * 3.6 / 2, prof[k][1] * 4 + prof[k][0]))
    base.build(root)
    # ---- bronze collars (three mouldings each) and the square 'lock'
    br = MeshB('Column_%s_Collars' % names[idx], bronze, smooth_angle=math.radians(40))

    def collar(z0, h, r):
        pr = [(r, z0), (r + 0.030, z0 + 0.01), (r + 0.036, z0 + h * 0.22), (r + 0.016, z0 + h * 0.30), (r + 0.016, z0 + h * 0.42),
              (r + 0.040, z0 + h * 0.50), (r + 0.016, z0 + h * 0.58), (r + 0.016, z0 + h * 0.70), (r + 0.036, z0 + h * 0.78),
              (r + 0.030, z0 + h - 0.01), (r, z0 + h)]
        br.lathe(pr, 48, c, lambda u, k: (u * 5, pr[k][1] * 1.6))
    collar(0.52, 0.18, 0.468)
    collar(L.CAP_Z0 - 0.22, 0.22, 0.418)
    br.box((cx - 0.09, cy - 0.50, L.CAP_Z0 - 0.19), (cx + 0.09, cy - 0.42, L.CAP_Z0 - 0.03), 0.6, 0.012)     # lock facing the nave
    if idx == 2:
        # a plain later band clamped round a cracked shaft
        z0 = 2.55
        r = 0.458
        br.lathe([(r, z0), (r + 0.014, z0 + 0.004), (r + 0.014, z0 + 0.086), (r, z0 + 0.09)], 48, c, lambda u, k: (u * 5, k * 0.1))
        br.box((cx + 0.455, cy - 0.03, z0 + 0.01), (cx + 0.50, cy + 0.03, z0 + 0.08), 0.6, 0.006)
    br.build(root)
    # ---- shaft with entasis, its own quarter of the atlas
    sh = MeshB('Column_%s_Shaft' % names[idx], pbr('Shafts', detail=(40.0, 19.0, 4096, 2048)), smooth_angle=math.radians(60))
    z0, z1 = 0.66, L.CAP_Z0 - 0.16
    rings = 18
    prof = []
    for k in range(rings + 1):
        t = k / rings
        prof.append((L.COL_R * (1 - 0.105 * t * t) + 0.006 * math.sin(math.pi * t), z0 + (z1 - z0) * t))
    sh.lathe(prof, 48, c, lambda u, k: ((idx + u) / 4, k / rings))
    sh.build(root)
    # ---- capital: circle below, rounded square above, displaced by the carving.
    # Each capital is turned a different number of quarter turns, so the four
    # separately drawn faces (and their broken leaf tips) fall differently.
    cap = MeshB('Column_%s_Capital' % names[idx], pbr('Capital'), smooth_angle=math.radians(180))
    cz0, cz1 = L.CAP_Z0, L.CAP_Z1
    na, nv = 288, 92
    H, W = hmap.shape
    uo = idx * 0.25

    def surf(u, v, disp=True):
        phi = (u - 0.125) * 2 * math.pi
        w = 0.435 + (0.635 - 0.435) * (v ** 0.75) + 0.050 * math.sin(math.pi * v) ** 1.5
        n = 2.0 + 3.2 * smooth(0.15, 0.95, v)
        rho = w / (abs(math.cos(phi)) ** n + abs(math.sin(phi)) ** n) ** (1 / n)
        # the corners swell out a little under the scrolls
        dphi = (phi - math.pi / 4) % (math.pi / 2)
        dphi = min(dphi, math.pi / 2 - dphi)
        rho *= 1 + 0.06 * smooth(0.74, 0.90, v) * math.exp(-(dphi / 0.22) ** 2)
        if disp:
            fx, fy = (u + uo) * W - 0.5, min(H - 1.001, max(0.0, v * H - 0.5))
            ix, iy = math.floor(fx), int(fy)
            tx, ty = fx - ix, fy - iy
            hv = ((hmap[iy, ix % W] * (1 - tx) + hmap[iy, (ix + 1) % W] * tx) * (1 - ty)
                  + (hmap[iy + 1, ix % W] * (1 - tx) + hmap[iy + 1, (ix + 1) % W] * tx) * ty)
            rho += L.CAP_H_LO + float(hv) * L.CAP_H_RANGE
        return Vector((cx + rho * math.cos(phi), cy + rho * math.sin(phi), cz0 + (cz1 - cz0) * v))
    cap.sheet(surf, na, nv, lambda u, v: (u + uo, v), lambda p: Vector((p.x - cx, p.y - cy, 0)))
    for k in range(4):
        volute(cap, cx, cy, k, uo, chipped=(k == (idx * 3 + 1) % 4), seed=idx * 4 + k)
    cap.build(root)
    # ---- impost block ('a tile placed above the bowl')
    ab = MeshB('Column_%s_Impost' % names[idx], white, smooth_angle=math.radians(35))
    h = L.ABACUS / 2
    chipped_block(ab, (cx - h, cy - h, cz1 - 0.01), (cx + h, cy + h, L.SPRING), 0.02, seed=idx + 10, chips=3)
    ab.build()                                       # the impost stays put: it is built into the arches
    # ---- lean and settlement, different for every column
    lean = [(0.0030, -0.0016, -0.004), (-0.0012, 0.0034, -0.009), (0.0041, 0.0020, 0.0), (-0.0025, -0.0008, -0.006)][idx]
    root.location = Vector((cx, cy, lean[2]))
    root.rotation_euler = (lean[0], lean[1], 0)
    for ch in root.children:
        ch.location = Vector((-cx, -cy, 0))


def volute(mb, cx, cy, k, uo, chipped=False, seed=0):
    """One corner scroll of a capital: a thick disc standing in the diagonal
    plane under the corner of the impost block, both faces cut with the same
    spiral channel that is painted at the corners of the Capital map (so the
    map's dirt and shading sit in the real channel).  `chipped`: the lower
    outer part has been knocked off."""
    R = L.VOLUTE_R
    phi = math.pi / 4 + k * math.pi / 2
    ed = Vector((math.cos(phi), math.sin(phi), 0))
    et = Vector((-math.sin(phi), math.cos(phi), 0))
    C = Vector((cx, cy, 0)) + ed * 0.80 + Z * (L.CAP_Z0 + (L.CAP_Z1 - L.CAP_Z0) * L.VOLUTE_YM / 840.0 - 0.006)
    uc = 0.25 + 0.25 * k + uo                   # this corner in the map
    mm = 92.0 / R                               # drawing millimetres per metre of scroll
    nr, ns = 14, 32
    rnd = random.Random(7100 + seed)
    R = R * rnd.uniform(0.96, 1.04)
    droop = rnd.uniform(-0.05, 0.05)            # no two scrolls are cut quite alike
    cut_n = (ed * 0.75 - Z * 0.55 + et * rnd.choice([-0.35, 0.35])).normalized()
    cut_d = R * 0.42

    def half(r, th):
        t = r / R
        turn = r / (L.VOLUTE_R * 0.30) - th / (2 * math.pi)
        fil = abs((turn % 1.0) - 0.5) * 2
        # a horn: thick where it grows out of the capital, narrow at the outer nose,
        # so each spiral face turns toward the front of its side of the capital
        d = t * math.cos(th + droop)
        body = 0.112 - 0.080 * smooth(-1.0, 1.0, d)
        hw = body + 0.010 * max(0.0, 1 - t) ** 1.5 + 0.012 * smooth(0.22, 0.62, fil) - 0.004
        if t < 0.17:
            hw = body + 0.010 + 0.014 * math.cos(t / 0.17 * math.pi / 2)            # the eye is a boss
        return hw * (0.6 + 0.4 * smooth(1.0, 0.90, t))                             # rounded arris at the rim

    def pt(r, th, side):
        d, z = r * math.cos(th + droop), r * math.sin(th + droop)
        p = C + ed * d + Z * z + et * (side * half(r, th))
        uv = (uc + r * math.cos(th) * mm / 4000.0, (L.VOLUTE_YM + r * math.sin(th) * mm) / 840.0)
        if chipped:
            over = (p - C).dot(cut_n) - cut_d
            if over > 0:                         # knocked off: a rough break face, plain stone
                p = p - cut_n * (over - 0.004 * vnoise(p.x * 60, p.y * 60, p.z * 60))
                uv = (uc + 0.004 * math.cos(th), 818.0 / 840.0 + 0.012 * r / R * math.sin(th))
        return p, uv
    for side in (1, -1):
        grid = [[pt(R * i / nr, 2 * math.pi * j / ns, side) for j in range(ns + 1)] for i in range(nr + 1)]
        for i in range(nr):
            for j in range(ns):
                q = [grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]]
                if i == 0:
                    q = q[1:]
                mb.face([v[0] for v in q], [v[1] for v in q], et * side)
    # the tread between the two faces, with a shallow groove round the middle
    for j in range(ns):
        th0, th1 = 2 * math.pi * j / ns, 2 * math.pi * (j + 1) / ns
        cols = []
        for th in (th0, th1):
            a_, _ = pt(R, th, 1)
            b_, _ = pt(R, th, -1)
            out = (ed * math.cos(th + droop) + Z * math.sin(th + droop))
            row = []
            for f, bulge in ((0.0, 0.0), (0.3, 0.004), (0.5, 0.001), (0.7, 0.004), (1.0, 0.0)):
                p = a_.lerp(b_, f)
                if not (chipped and (p - C).dot(cut_n) - cut_d > -0.002):
                    p = p + out * bulge
                row.append((p, (uc + (f - 0.5) * 0.02, (800.0 + 30.0 * th / (2 * math.pi)) / 840.0)))
            cols.append(row)
        for f in range(4):
            q = [cols[0][f], cols[1][f], cols[1][f + 1], cols[0][f + 1]]
            mid = (q[0][0] + q[2][0]) / 2
            mb.face([v[0] for v in q], [v[1] for v in q], mid - C)


def chipped_block(mb, lo, hi, bevel, seed=0, chips=7):
    """A marble block with rounded arrises and knocked-off corners: built
    with bmesh (subdivide, bevel, push vertices in at chip sites)."""
    r = random.Random(900 + seed)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    size = Vector(hi) - Vector(lo)
    cen = (Vector(hi) + Vector(lo)) / 2
    for v in bm.verts:
        v.co = Vector((v.co.x * size.x, v.co.y * size.y, v.co.z * size.z))
    cuts = max(2, round(max(size.x, size.y) / 0.11))
    bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if abs((e.verts[0].co - e.verts[1].co).z) < 1e-6],
                              cuts=cuts, use_grid_fill=True)
    sharp = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > 1.0]
    bmesh.ops.bevel(bm, geom=sharp, offset=bevel, segments=2, profile=0.6, affect='EDGES')
    # chip sites along the upper arrises and the four vertical corners
    sites = []
    for _ in range(chips):
        sx, sy = r.choice([-1, 1]), r.choice([-1, 1])
        if r.random() < 0.5:
            p = Vector((sx * size.x / 2, r.uniform(-0.5, 0.5) * size.y, size.z / 2))
        else:
            p = Vector((r.uniform(-0.5, 0.5) * size.x, sy * size.y / 2, size.z / 2))
        if r.random() < 0.35:
            p = Vector((sx * size.x / 2, sy * size.y / 2, r.uniform(-0.3, 0.5) * size.z))
        sites.append((p, r.uniform(0.035, 0.085), r.uniform(0.010, 0.026)))
    for v in bm.verts:
        for p, rad, depth in sites:
            d = (v.co - p).length
            if d < rad:
                pull = depth * (1 - d / rad) ** 0.7
                dirv = Vector((-v.co.x, -v.co.y, -v.co.z * 1.5))
                if dirv.length > 0:
                    v.co += dirv.normalized() * pull
    bm.normal_update()
    for f in bm.faces:
        pts = [v.co + cen for v in f.verts]
        mb.face(pts, [box_uv(p, f.normal, 2.0) for p in pts], f.normal)
    bm.free()


def build_arch(band, gold, C, A, T, span, high, inner_sign, ztop_in, ztop_out, clip=None, smax_in=None, name=''):
    """One aisle arch: mosaic soffit and archivolt band (ArchBand map) plus
    plain gold spandrels up to the vault.  C: centre at floor level, A: unit
    vector along the span, T: unit vector across the thickness."""
    a, rise = span / 2, high - L.SPRING
    n = 48
    pts, nrm, arc = [], [], [0.0]
    for k in range(n + 1):
        th = math.pi * k / n
        pts.append((a * math.cos(th), L.SPRING + rise * math.sin(th)))
        v = Vector((math.cos(th) / a, math.sin(th) / rise))
        nrm.append(v.normalized())
        if k:
            arc.append(arc[-1] + math.hypot(pts[k][0] - pts[k - 1][0], pts[k][1] - pts[k - 1][1]))
    total = arc[-1]

    def W(s, z, t):
        return C + A * s + Z * z + T * t
    hT = L.ARCH_T / 2
    for k in range(n):
        (s0, z0), (s1, z1) = pts[k], pts[k + 1]
        if clip and not (clip[0] <= (C + A * ((s0 + s1) / 2)).dot(A) <= clip[1]):
            continue
        u0, u1 = arc[k] / 13.7, arc[k + 1] / 13.7
        down = -(Vector((nrm[k][0], 0, nrm[k][1])))
        down = -(A * nrm[k][0] + Z * nrm[k][1])
        # soffit, three strips across for vertex colours
        for j in range(3):
            ta, tb = -hT + L.ARCH_T * j / 3, -hT + L.ARCH_T * (j + 1) / 3
            va = (0.27 + (ta * inner_sign * -1 + hT)) / 1.5
            vb = (0.27 + (tb * inner_sign * -1 + hT)) / 1.5
            band.face([W(s0, z0, ta), W(s1, z1, ta), W(s1, z1, tb), W(s0, z0, tb)],
                      [(u0, va), (u1, va), (u1, vb), (u0, vb)], down)
        for sign in (1, -1):                       # the two faces
            inner = sign == inner_sign
            t = sign * hT
            lim = smax_in if (inner and smax_in) else 99.0
            o0 = (max(-lim, min(lim, s0 + nrm[k][0] * 0.27)), z0 + nrm[k][1] * 0.27)
            o1 = (max(-lim, min(lim, s1 + nrm[k + 1][0] * 0.27)), z1 + nrm[k + 1][1] * 0.27)
            vv0, vv1 = (0.27 / 1.5, 0.0) if inner else (1.23 / 1.5, 1.0)
            band.face([W(s0, z0, t), W(s1, z1, t), W(o1[0], o1[1], t), W(o0[0], o0[1], t)],
                      [(u0, vv0), (u1, vv0), (u1, vv1), (u0, vv1)], T * sign)
            ztop = ztop_in if inner else ztop_out
            pa, pb = W(o0[0], o0[1], t), W(o1[0], o1[1], t)
            za, zb = ztop(pa), ztop(pb)
            if za - pa.z < 0.01 and zb - pb.z < 0.01:
                continue
            nseg = max(1, round(max(za - pa.z, zb - pb.z) / 0.6))
            for j in range(nseg):
                f0, f1 = j / nseg, (j + 1) / nseg
                q = [pa + Z * (za - pa.z) * f0, pb + Z * (zb - pb.z) * f0, pb + Z * (zb - pb.z) * f1, pa + Z * (za - pa.z) * f1]
                gold.face(q, [((p.dot(A)) / 5.9, p.z / 5.9) for p in q], T * sign)
    # the slivers of wall between the arch foot and the corner of the bay
    if smax_in and not clip:
        for sg in (-1, 1):
            t = inner_sign * hT
            pa, pb = W(sg * (a + 0.27), L.SPRING, t), W(sg * smax_in, L.SPRING, t)
            if abs(pa.dot(A) - pb.dot(A)) > 1e-4 and (a + 0.27) < smax_in:
                q = [pa, pb, Vector((pb.x, pb.y, ztop_in(pb))), Vector((pa.x, pa.y, ztop_in(pa)))]
                gold.face(q, [((p.dot(A)) / 5.9, p.z / 5.9) for p in q], T * inner_sign)


def strip_out(y):
    """Soffit height of the vault strip between the outer columns and the window wall."""
    t = min(1.0, max(0.0, (y - L.BAY_W) / (L.WALL_Y - L.BAY_W)))
    return L.SHOULDER + 0.06 + (L.CROWN - L.SHOULDER - 0.06) * math.sqrt(max(0.0, 1 - (1 - t) ** 2))


def strip_nave(y):
    """Soffit height of the quadrant vault between the nave line and the inner columns."""
    t = min(1.0, max(0.0, (y - L.NAVE_Y) / (0.0 - L.NAVE_Y)))
    return L.SHOULDER + 0.06 + (L.CROWN - L.SHOULDER - 0.06) * math.sqrt(max(0.0, 1 - t * t))


def barrel(x):
    """Soffit of the barrel vault over the 4.70 m strip between the column pairs (axis north-south)."""
    u = min(1.0, abs(x - L.BARREL_XC) / (L.PAIR_GAP / 2))
    return (L.SHOULDER - 0.34) + (L.CROWN - L.SHOULDER + 0.34) * math.sqrt(max(0.0, 1 - u * u))


def west_vault_z(x, y):
    """Soffit of the west domed compartment: the mirror image of the east one."""
    xm = min(max(-L.PAIR_GAP - x, L.ARCH_IN), L.BAY_L - L.ARCH_IN)
    return L.vault_z(xm, min(max(y, L.ARCH_IN), L.BAY_W - L.ARCH_IN))


def build_vault_and_arches():
    """The domical vault of the east compartment with its three arches (the
    fourth side lands on the main pier), the barrel vault over the middle
    strip, the short arches from the columns to the wall piers and to the
    nave colonnade, and the strips of vault beside the nave and the windows."""
    a, b = L.BAY_L / 2, L.BAY_W / 2
    W = -L.PAIR_GAP
    vm = MeshB('Vault', pbr('Vault', extend='EXTEND'), smooth_angle=math.radians(60))

    def vault(u, v):
        x = a + a * L.vault_param(u, L.XN_MAX_X)
        y = b + b * L.vault_param(v, L.XN_MAX_Y)
        # an old vault is never a perfect surface: a centimetre or two of wander
        edge = smooth(0.0, 0.08, min(u, 1 - u, v, 1 - v))
        return (x, y, L.vault_z(x, y) + 0.018 * vnoise(x * 0.9, y * 0.9) * edge)
    vm.sheet(vault, 72, 72, lambda u, v: (u, v), lambda p: -Z)
    vm.build()

    band = MeshB('Arch_Bands', pbr('ArchBand', extend='EXTEND'), smooth_angle=math.radians(40))
    gold = MeshB('Arch_Spandrels', pbr('MosaicGold'), smooth_angle=math.radians(40))
    in_x, in_y = a - L.ARCH_IN, b - L.ARCH_IN
    zin = lambda p: L.vault_z(min(max(p.x, L.ARCH_IN), L.BAY_L - L.ARCH_IN), min(max(p.y, L.ARCH_IN), L.BAY_W - L.ARCH_IN))
    zbar = lambda p: barrel(p.x)
    # east-west arches on the two column rows, from the column to the respond on the pier
    build_arch(band, gold, Vector((a, 0, 0)), X, Y, L.SPAN_X, L.SHOULDER, 1, zin, lambda p: strip_nave(p.y), smax_in=in_x)
    build_arch(band, gold, Vector((a, L.BAY_W, 0)), X, Y, L.SPAN_X, L.SHOULDER, -1, zin, lambda p: strip_out(p.y), smax_in=in_x)
    # north-south arches between the paired columns: 9.26 m clear (Salzenberg)
    build_arch(band, gold, Vector((0, b, 0)), Y, X, L.SPAN_Y, L.SHOULDER, 1, zin, zbar, smax_in=in_y)
    build_arch(band, gold, Vector((W, b, 0)), Y, X, L.SPAN_Y, L.SHOULDER, -1, lambda p: west_vault_z(p.x, p.y), zbar, smax_in=in_y)
    # short arches that carry the column lines on to the wall piers and to the nave colonnade
    h = L.ABACUS / 2
    for xc, sg in ((0.0, 1), (W, -1)):
        for ya, yb, ztop in ((L.BAY_W + h, L.WALL_PIER_Y, lambda p: strip_out(p.y)), (L.NAVE_Y, -h, lambda p: strip_nave(p.y))):
            span = yb - ya
            build_arch(band, gold, Vector((xc, (ya + yb) / 2, 0)), Y, X, span, L.SPRING + span / 2, sg, ztop, zbar)
        # the masonry over each column on the side of the barrel (set 2 mm back from the arch faces)
        xf_ = xc - sg * (L.ARCH_IN - 0.002)
        for y0, y1 in ((-h - 0.3, 0.75), (L.BAY_W - 0.75, L.BAY_W + h + 0.3)):
            q = [Vector((xf_, y0, L.SPRING)), Vector((xf_, y1, L.SPRING)), Vector((xf_, y1, barrel(xf_))), Vector((xf_, y0, barrel(xf_)))]
            gold.face(q, [(p.y / 5.9, p.z / 5.9) for p in q], X * -sg)
        # and on the side of the strips, between the long arch and the short one
        xg = xc + sg * (L.ARCH_IN - 0.002)
        for y0, y1, zt in ((-h - 0.3, -L.ARCH_IN + 0.02, strip_nave), (L.BAY_W + L.ARCH_IN - 0.02, L.BAY_W + h + 0.3, strip_out)):
            q = [Vector((xg, y0, L.SPRING)), Vector((xg, y1, L.SPRING)), Vector((xg, y1, zt(y1))), Vector((xg, y0, zt(y0)))]
            gold.face(q, [(p.y / 5.9, p.z / 5.9) for p in q], X * sg)
    band.build(); gold.build()

    # ---- barrel vault over the middle strip: gold ground, a band along each springing (CONJECTURE)
    bx0, bx1 = W + L.ARCH_IN, -L.ARCH_IN
    bv = MeshB('Vault_Barrel', pbr('MosaicGold'), smooth_angle=math.radians(50))
    ywob = lambda x, y: 0.012 * vnoise(x * 1.1 + 3.0, y * 0.7)
    bv.sheet(lambda u, v: (bx0 + (bx1 - bx0) * u, L.NAVE_Y + (L.WALL_Y - L.NAVE_Y) * v,
                           barrel(bx0 + (bx1 - bx0) * u) + ywob(bx0 + (bx1 - bx0) * u, L.NAVE_Y + (L.WALL_Y - L.NAVE_Y) * v)), 16, 30,
             lambda u, v: ((bx0 + (bx1 - bx0) * u) / 5.9 * 1.08, (L.NAVE_Y + (L.WALL_Y - L.NAVE_Y) * v) / 5.9), lambda p: -Z)
    bv.build()
    bb = MeshB('Vault_BarrelBands', pbr('ArchBand', extend='EXTEND'), smooth_angle=math.radians(50))
    bw_ = 0.75
    half_len = (L.WALL_Y - L.NAVE_Y) / 2
    for xa, xb in ((bx0, bx0 + bw_), (bx1, bx1 - bw_)):
        for part in (0, 1):
            y0 = L.NAVE_Y + half_len * part
            bb.sheet(lambda u, v, xa=xa, xb=xb, y0=y0: (xa + (xb - xa) * u, y0 + half_len * v,
                                                         barrel(xa + (xb - xa) * u) + ywob(xa + (xb - xa) * u, y0 + half_len * v) - 0.004), 4, 16,
                     lambda u, v, part=part: ((v if part == 0 else 1 - v) * half_len / (13.7 * bw_ / 0.96), (0.27 + 0.96 * u) / 1.5), lambda p: -Z)
    bb.build()

    # ---- the strips of vault beside the nave and beside the windows (east compartment)
    sg_ = MeshB('Vault_Strips', pbr('MosaicGold'), smooth_angle=math.radians(50))
    x0, x1 = L.ARCH_IN, L.PIER_X
    y0, y1 = L.BAY_W + L.ARCH_IN, L.WALL_Y
    sg_.sheet(lambda u, v: (x0 + (x1 - x0) * u, y0 + (y1 - y0) * v, strip_out(y0 + (y1 - y0) * v)), 20, 8,
              lambda u, v: ((x0 + (x1 - x0) * u) / 5.9, (y0 + (y1 - y0) * v) / 5.9), lambda p: -Z)
    yn0, yn1 = L.NAVE_Y, -L.ARCH_IN
    sg_.sheet(lambda u, v: (x0 + (x1 - x0) * u, yn0 + (yn1 - yn0) * v, strip_nave(yn0 + (yn1 - yn0) * v)), 20, 8,
              lambda u, v: ((x0 + (x1 - x0) * u) / 5.9, (yn0 + (yn1 - yn0) * v) / 5.9), lambda p: -Z)
    sg_.build()

    # ---- context: the start of the west domed compartment
    cg = MeshB('Context_Vaults', pbr('MosaicGold'), smooth_angle=math.radians(50))
    xa, xb = L.FX0, W - L.ARCH_IN
    cg.sheet(lambda u, v: (xa + (xb - xa) * u, L.ARCH_IN + (L.BAY_W - 2 * L.ARCH_IN) * v,
                           west_vault_z(xa + (xb - xa) * u, L.ARCH_IN + (L.BAY_W - 2 * L.ARCH_IN) * v)), 6, 24,
             lambda u, v: ((xa + (xb - xa) * u) / 5.9, (L.BAY_W * v) / 5.9), lambda p: -Z)
    cg.sheet(lambda u, v: (xa + (xb - xa) * u, y0 + (y1 - y0) * v, strip_out(y0 + (y1 - y0) * v)), 4, 8,
             lambda u, v: ((xa + (xb - xa) * u) / 5.9, (y0 + (y1 - y0) * v) / 5.9), lambda p: -Z)
    cg.sheet(lambda u, v: (xa + (xb - xa) * u, yn0 + (yn1 - yn0) * v, strip_nave(yn0 + (yn1 - yn0) * v)), 4, 8,
             lambda u, v: ((xa + (xb - xa) * u) / 5.9, (yn0 + (yn1 - yn0) * v) / 5.9), lambda p: -Z)
    cg.build()
    cb = MeshB('Context_ArchBands', pbr('ArchBand', extend='EXTEND'), smooth_angle=math.radians(40))
    cs = MeshB('Context_ArchSpandrels', pbr('MosaicGold'))
    zw = lambda p: west_vault_z(p.x, p.y)
    for yrow, sign, ztop in ((0.0, 1, lambda p: strip_nave(p.y)), (L.BAY_W, -1, lambda p: strip_out(p.y))):
        build_arch(cb, cs, Vector((W - a, yrow, 0)), X, Y, L.SPAN_X, L.SHOULDER, sign, zw, ztop, clip=(L.FX0, W), smax_in=in_x)
    cb.build(); cs.build()


def build_piers():
    """Context: the two masses of the main pier east of the bay, the
    barrel-vaulted passage between them, with their own revetment map, and
    the two shallow responds that take the east-west arches."""
    pm = MeshB('Context_PierRevetment', pier_material())
    gold = MeshB('Context_PierMosaic', pbr('MosaicGold'), smooth_angle=math.radians(40))
    white = MeshB('Context_PierCornice', pbr('MarbleWhite'))
    px = L.PIER_X
    W = L.PIER_MAP_W
    slabs = L.pier_slabs()
    # west faces: viewer looks toward +X, so the wall's 'right' is -Y
    for (ya, yb), off in zip(L.PIER_MASSES, (0.0, 1.6)):
        width = yb - ya
        O = Vector((px, yb, 0))
        uvf = lambda a_, b_, off=off: ((a_ + off) / W, b_ / L.WMAP_H)
        pm.face([O + Vector((0.03, 0, 0)), O + Vector((0.03, -width, 0)), O + Vector((0.03, -width, L.WALL_H)), O + Vector((0.03, 0, L.WALL_H))],
                [uvf(0, 0), uvf(width, 0), uvf(width, L.WALL_H), uvf(0, L.WALL_H)], -X)
        for s in slabs:
            a0, a1 = s['x0'] - off, s['x1'] - off
            if a1 <= 0.0 or a0 >= width:
                continue
            a0, a1 = max(a0, 0.0), min(a1, width)
            if a1 - a0 < 0.03:
                continue
            tile(pm, O, -Y, Z, -X, a0, a1, s['z0'], s['z1'], s['proud'], -0.03, 0.006, 0.0013, uvf, 0.7)
        gold.face([(px, yb, L.SPRING), (px, ya, L.SPRING), (px, ya, L.TOP), (px, yb, L.TOP)],
                  [(yb / 5.9, 0), (ya / 5.9, 0), (ya / 5.9, 0.86), (yb / 5.9, 0.86)], -X)
        white.box((px - 0.17, ya, L.WALL_H), (px + 0.02, yb, L.SPRING + 0.03), 2.0, 0.03, skip=(3,))
    # responds: plain Proconnesian pilasters under the feet of the east-west arches
    rs = MeshB('Context_PierResponds', pbr('MarbleWhite'), smooth_angle=math.radians(35))
    hh = L.ABACUS / 2
    for k, row in enumerate((0.0, L.BAY_W)):
        chipped_block(rs, (px - L.RESPOND, row - hh + 0.06, 0.0), (px + 0.02, row + hh - 0.06, L.WALL_H), 0.02, seed=40 + k, chips=5)
        chipped_block(rs, (px - L.RESPOND - 0.10, row - hh, L.WALL_H), (px + 0.02, row + hh, L.SPRING), 0.02, seed=50 + k, chips=3)
    rs.build()
    # passage reveals lined with the same banding, running east
    depth = 6.2
    y_n, y_s = L.PIER_MASSES[0][1], L.PIER_MASSES[1][0]
    for yside, n, off in ((y_n, Y, 0.4), (y_s, -Y, 0.9)):
        U = X if n.y < 0 else -X
        O = Vector((px if n.y < 0 else px + depth, yside, 0))
        uvf = lambda a_, b_, off=off: ((a_ + off) / W, b_ / L.WMAP_H)
        for s in slabs:
            a0, a1 = max(s['x0'] - off, 0.0), min(s['x1'] - off, depth)
            if a1 - a0 < 0.03 or s['z1'] > L.Z_FIL4[1] + 0.05:
                continue
            tile(pm, O, U, Z, n, a0, a1, s['z0'], s['z1'], s['proud'], -0.03, 0.006, 0.0013, uvf, 0.9)
    # passage arch and its barrel
    cen, span, spring, high = (y_n + y_s) / 2, y_s - y_n, L.SPRING - 0.8, L.SHOULDER - 0.22
    n = 24
    prev = None
    run = 0.0
    for k in range(n + 1):
        th = math.pi * k / n
        p = (cen + span / 2 * math.cos(th), spring + (high - spring) * math.sin(th))
        if prev:
            # the barrel is unrolled along its arc so the tesserae keep their size
            ln = math.hypot(p[0] - prev[0], p[1] - prev[1])
            q = [(px, prev[0], prev[1]), (px, p[0], p[1]), (px + depth, p[0], p[1]), (px + depth, prev[0], prev[1])]
            gold.face(q, [(px / 5.9, run / 5.9), (px / 5.9, (run + ln) / 5.9), ((px + depth) / 5.9, (run + ln) / 5.9), ((px + depth) / 5.9, run / 5.9)],
                      Vector((0, cen - (p[0] + prev[0]) / 2, spring - (p[1] + prev[1]) / 2 + 1.0)))
            run += ln
            q = [(px, prev[0], prev[1]), (px, p[0], p[1]), (px, p[0], L.TOP), (px, prev[0], L.TOP)]
            gold.face(q, [(v[1] / 5.9, v[2] / 5.9) for v in q], -X)
        prev = p
    # plain masonry between the top of the passage lining and the arch springing
    for yside, n in ((y_n, Y), (y_s, -Y)):
        q = [(px, yside, L.Z_FIL4[1]), (px + depth, yside, L.Z_FIL4[1]), (px + depth, yside, spring + 0.02), (px, yside, spring + 0.02)]
        gold.face(q, [(v[0] / 5.9, v[2] / 5.9) for v in q], n)
    pm.build(); gold.build(); white.build()


def build_ties():
    """Forged iron tie bars at the springing, with king rods up to the arch crowns."""
    mb = MeshB('TieBars', pbr('Iron'), smooth_angle=math.radians(50))
    z = L.SPRING - 0.065
    h = 0.05

    def bar(p0, p1, sag, seed):
        p0, p1 = Vector(p0), Vector(p1)
        d = (p1 - p0)
        ln = d.length
        ax = d.normalized()
        side = Z.cross(ax)
        n = max(2, round(ln / 0.45))
        ring = []
        for k in range(n + 1):
            t = k / n
            c = p0 + d * t - Z * sag * 4 * t * (1 - t) + side * 0.004 * vnoise(t * 9, seed)
            tw = 0.06 * vnoise(t * 3.0, seed + 5.0)                      # hand-forged bars wander and twist
            hh = h * (1 + 0.06 * vnoise(t * 14, seed + 9.0))
            cs = [(-hh, -hh), (hh, -hh), (hh, hh), (-hh, hh)]
            ring.append([c + side * (a_ * math.cos(tw) - b_ * math.sin(tw)) + Z * (a_ * math.sin(tw) + b_ * math.cos(tw)) for a_, b_ in cs])
        for k in range(n):
            for j in range(4):
                q = [ring[k][j], ring[k][(j + 1) % 4], ring[k + 1][(j + 1) % 4], ring[k + 1][j]]
                mid = (q[0] + q[2]) / 2 - (p0 + d * ((k + 0.5) / n) - Z * sag * 4 * ((k + .5) / n) * (1 - (k + .5) / n))
                u0, u1 = ln * k / n / 0.6, ln * (k + 1) / n / 0.6
                mb.face(q, [(u0, j * 0.17), (u0, (j + 1) * 0.17), (u1, (j + 1) * 0.17), (u1, j * 0.17)], mid)

    def rod(p, ztop):
        r = 0.018
        mb.lathe([(r, p[2]), (r, ztop)], 6, (p[0], p[1]), lambda u, k: (u * 0.2, k * 3.0))
        mb.lathe([(0.035, p[2] - 0.07), (0.05, p[2] - 0.03), (0.035, p[2] + 0.02)], 6, (p[0], p[1]), lambda u, k: (u * 0.3, k * 0.1))
    b = L.BAY_W / 2
    # iron runs north-south only: nave column, aisle column, aisle column, wall pier
    for i, x in enumerate((0.0, -L.PAIR_GAP)):
        bar((x, L.NAVE_Y, z), (x, 0, z), 0.004, i)
        bar((x, 0, z), (x, L.BAY_W, z), 0.035, i + 2)
        bar((x, L.BAY_W, z), (x, L.WALL_PIER_Y + 0.05, z), 0.002, i + 4)
        rod((x, b, z - 0.035 + 0.05), L.SHOULDER + 0.02)
    mb.build()
    # east-west, across the 4.70 m strip, the paired columns are joined by timber struts
    tb = MeshB('TimberStruts', plain('Timber', (0.085, 0.055, 0.035), rough=0.82), smooth_angle=math.radians(40))
    for k, row in enumerate((0.0, L.BAY_W)):
        x0, x1 = -L.PAIR_GAP + 0.30, -0.30
        n = 10
        hw, hh = 0.085, 0.11
        ch = 0.022                                         # chamfered arrises, stopped short of the ends
        ring = []
        for i in range(n + 1):
            t = i / n
            c = Vector((x0 + (x1 - x0) * t, row + 0.006 * vnoise(t * 5, k * 3.0), z + 0.12 - 0.018 * 4 * t * (1 - t)))
            cc = ch if 0.12 < t < 0.88 else 0.004
            tw = 0.025 * vnoise(t * 2.0, k + 7.0)
            sec = [(-hw + cc, -hh), (hw - cc, -hh), (hw, -hh + cc), (hw, hh - cc), (hw - cc, hh), (-hw + cc, hh), (-hw, hh - cc), (-hw, -hh + cc)]
            ring.append([c + Y * (a_ * math.cos(tw) - b_ * math.sin(tw)) + Z * (a_ * math.sin(tw) + b_ * math.cos(tw)) for a_, b_ in sec])
        for i in range(n):
            for j in range(8):
                q = [ring[i][j], ring[i][(j + 1) % 8], ring[i + 1][(j + 1) % 8], ring[i + 1][j]]
                mid = (q[0] + q[2]) / 2
                cen = sum(ring[i], Vector()) / 8
                tb.face(q, [(0, 0)] * 4, Vector((0, mid.y - cen.y, mid.z - cen.z)))
        for i, sgn in ((0, -X), (n, X)):
            tb.face(ring[i], [(0, 0)] * 8, sgn)
    tb.build()


def chain(mb, p0, p1, link=0.055, wire=0.006, sway=0.0):
    """A chain of low-polygon oval links from p0 to p1, alternately turned."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    n = max(1, round(d.length / (link * 0.72)))
    ax = d.normalized()
    s1 = ax.cross(X if abs(ax.x) < 0.9 else Y).normalized()
    s2 = ax.cross(s1)
    cr = random.Random(int(abs(p0.x * 977 + p0.y * 313 + p0.z * 131) * 100) % 100003)
    for k in range(n):
        t = (k + 0.5) / n
        # a hanging chain is never a ruled line: a slight belly, and links that sit a little askew
        c = p0 + d * t + (s1 * sway + s2 * sway * 0.4) * (4 * t * (1 - t)) + s1 * cr.uniform(-0.0012, 0.0012) + s2 * cr.uniform(-0.0012, 0.0012)
        tw = cr.uniform(-0.35, 0.35)
        ua, va = (s1, s2) if k % 2 == 0 else (s2, s1)
        u = ua * math.cos(tw) + va * math.sin(tw)
        v = va * math.cos(tw) - ua * math.sin(tw)
        ring = []
        for i in range(6):
            a = 2 * math.pi * i / 6
            cc = c + ax * (math.cos(a) * link * 0.5) + u * (math.sin(a) * link * 0.3)
            out = (ax * math.cos(a) * 0.6 + u * math.sin(a)).normalized()
            ring.append([cc + out * wire, cc + v * wire, cc - out * wire, cc - v * wire])
        for i in range(6):
            r0, r1 = ring[i], ring[(i + 1) % 6]
            for j in range(4):
                q = [r0[j], r0[(j + 1) % 4], r1[(j + 1) % 4], r1[j]]
                mb.face(q, [(i * 0.05, j * 0.05), (i * 0.05, j * 0.05 + 0.05), (i * 0.05 + 0.05, j * 0.05 + 0.05), (i * 0.05 + 0.05, j * 0.05)],
                        (q[0] + q[2]) / 2 - ((r0[0] + r0[2]) / 2 + (r1[0] + r1[2]) / 2) / 2)


def build_lamp():
    """Polykandelon: a pierced bronze ring on three chains with twelve small
    glass oil lamps, hung from the crown of the vault."""
    cx, cy, cz = L.LAMP
    br = MeshB('Lamp_Polykandelon', pbr('Bronze'), smooth_angle=math.radians(40))
    seg = 48
    ro, ri, th = 0.56, 0.36, 0.012
    cups = [(0.46 * math.cos(2 * math.pi * k / 12), 0.46 * math.sin(2 * math.pi * k / 12)) for k in range(12)]
    # flat ring with raised rims, and a cross of bars across the middle
    prof = [(ri, cz - th), (ro, cz - th), (ro + 0.008, cz), (ro, cz + th + 0.006), (ro - 0.03, cz + th), (ri + 0.03, cz + th), (ri, cz + th + 0.006), (ri - 0.008, cz), (ri, cz - th)]
    br.lathe(prof, seg, (cx, cy), lambda u, k: (u * 4, prof[k][0] * 2))
    for ang in (0, math.pi / 2):
        ca, sa = math.cos(ang), math.sin(ang)
        for k in range(8):
            t0, t1 = -ri + 2 * ri * k / 8, -ri + 2 * ri * (k + 1) / 8
            w = 0.022
            for dz, n in ((th * 0.6, Z), (-th * 0.6, -Z)):
                q = [(cx + ca * t0 - sa * w, cy + sa * t0 + ca * w, cz + dz), (cx + ca * t1 - sa * w, cy + sa * t1 + ca * w, cz + dz),
                     (cx + ca * t1 + sa * w, cy + sa * t1 - ca * w, cz + dz), (cx + ca * t0 + sa * w, cy + sa * t0 - ca * w, cz + dz)]
                br.face(q, [(t0, 0), (t1, 0), (t1, 0.1), (t0, 0.1)], n)
    pr2 = [(0.05, cz - th), (0.085, cz - th), (0.09, cz), (0.085, cz + th), (0.05, cz + th), (0.045, cz), (0.05, cz - th)]
    br.lathe(pr2, 16, (cx, cy), lambda u, k: (u, k * 0.1))
    for (dx, dy) in cups:                               # collars that hold the glass cups
        pr = [(0.047, cz + th), (0.056, cz + th + 0.004), (0.056, cz + th + 0.016), (0.047, cz + th + 0.02)]
        br.lathe(pr, 10, (cx + dx, cy + dy), lambda u, k: (u * 0.5, k * 0.05))
    hub = Vector((cx, cy, cz + 1.25))
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.3
        chain(br, (cx + (ro - 0.02) * math.cos(a), cy + (ro - 0.02) * math.sin(a), cz + th), hub, sway=[0.010, -0.006, 0.014][k])
    pr3 = [(0.0, hub.z - 0.05), (0.035, hub.z - 0.02), (0.045, hub.z + 0.02), (0.02, hub.z + 0.06), (0.0, hub.z + 0.07)]
    br.lathe(pr3, 10, (cx, cy), lambda u, k: (u * 0.4, k * 0.05))
    chain(br, hub + Z * 0.06, (cx, cy, L.CROWN - 0.02), link=0.07, wire=0.007, sway=0.012)
    br.build()
    gl = MeshB('Lamp_Glass', plain('LampGlass', (0.55, 0.72, 0.60), rough=0.12, transmission=0.85), smooth_angle=math.radians(50))
    fl = MeshB('Lamp_Flames', plain('LampFlame', (1.0, 0.50, 0.14), rough=0.5, emit=14.0), smooth_angle=math.radians(60))
    for (dx, dy) in cups:
        c = (cx + dx, cy + dy)
        pr = [(0.012, cz - 0.11), (0.022, cz - 0.09), (0.034, cz - 0.02), (0.046, cz + th + 0.02), (0.058, cz + th + 0.05), (0.050, cz + th + 0.05), (0.040, cz + th + 0.02)]
        gl.lathe(pr, 10, c, lambda u, k: (u, k * 0.1))
        f0 = cz + th + 0.035
        pf = [(0.0, f0), (0.008, f0 + 0.006), (0.010, f0 + 0.016), (0.005, f0 + 0.032), (0.0, f0 + 0.045)]
        fl.lathe(pf, 6, c, lambda u, k: (u, k * 0.2))
    gl.build(); fl.build()


def build_figure():
    """Placeholder person, 1.70 m, for scale; a separate object so it can be hidden."""
    mb = MeshB('ScaleFigure_1m70', plain('PlaceholderCloth', (0.16, 0.11, 0.10), rough=0.9), smooth_angle=math.radians(60))
    c = (0.0, 0.0)
    robe = [(0.0, 0.0), (0.26, 0.0), (0.27, 0.05), (0.23, 0.5), (0.21, 0.95), (0.24, 1.18), (0.25, 1.34), (0.18, 1.43), (0.065, 1.47), (0.06, 1.50)]
    mb.lathe(robe, 14, c, lambda u, k: (u, k * 0.1))
    head = [(0.0, 1.47)] + [(0.105 * math.sin(math.pi * k / 8), 1.595 - 0.105 * math.cos(math.pi * k / 8)) for k in range(1, 8)] + [(0.0, 1.70)]
    mb.lathe(head, 12, c, lambda u, k: (u, k * 0.1))
    ob = mb.build()
    ob.location = (0.9, 7.6, 0.0)                   # beside the outer east column, out of the walking line
    ob.rotation_euler = (0, 0, 0.5)


def build_blockers():
    """Dark planes that close the view beyond the bay and stop stray sunlight.
    They live in their own collection and are not exported."""
    dark = plain('Blocker', (0.0015, 0.0015, 0.0015), rough=1.0)
    dark.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0.0
    mb = MeshB('Blockers', dark, coll='PreviewOnly', export=False)
    q = lambda pts, n: mb.face(pts, [(0, 0)] * 4, n)
    zt = 14.0
    q([(-14, L.NAVE_Y - 0.05, 0), (30, L.NAVE_Y - 0.05, 0), (30, L.NAVE_Y - 0.05, zt), (-14, L.NAVE_Y - 0.05, zt)], Y)         # nave side
    q([(L.FX0 - 0.02, -4, 0), (L.FX0 - 0.02, 15.5, 0), (L.FX0 - 0.02, 15.5, zt), (L.FX0 - 0.02, -4, zt)], X)                     # west
    q([(L.PIER_X + 6.25, -4, 0), (L.PIER_X + 6.25, 15.5, 0), (L.PIER_X + 6.25, 15.5, zt), (L.PIER_X + 6.25, -4, zt)], -X)       # east end of passage
    q([(-14, -4, L.TOP + 0.25), (30, -4, L.TOP + 0.25), (30, 16, L.TOP + 0.25), (-14, 16, L.TOP + 0.25)], -Z)                      # roof
    q([(-14, -4, -0.05), (30, -4, -0.05), (30, 16, -0.05), (-14, 16, -0.05)], Z)                                                    # ground
    # outer wall continued west and east so no sun slips round its ends
    yw = L.WALL_Y + 0.02
    q([(-14, yw, 0), (L.FX0, yw, 0), (L.FX0, yw, zt), (-14, yw, zt)], -Y)
    q([(L.FX1, yw, 0), (30, yw, 0), (30, yw, zt), (L.FX1, yw, zt)], -Y)
    q([(L.PIER_X, L.WALL_Y, 0), (L.PIER_X + 7, L.WALL_Y, 0), (L.PIER_X + 7, L.WALL_Y, zt), (L.PIER_X, L.WALL_Y, zt)], -Y)
    for ya, yb in L.PIER_MASSES:
        q([(L.PIER_X + 0.02, ya, 0), (L.PIER_X + 0.02, yb, 0), (L.PIER_X + 0.02, yb, zt), (L.PIER_X + 0.02, ya, zt)], -X)
    mb.build()
    # brick-dark outside face of the wall with the same openings, so only the windows admit the sun
    ow = MeshB('Blocker_WallBack', dark, coll='PreviewOnly', export=False)
    O = Vector((0, L.WALL_Y + L.WALL_T - 0.01, 0))
    pierced(ow, O, X, Z, -Y, L.FX0, L.FX1, 0.0, lambda a: zt, 0.0,
            lower_openings() + [(xc, w / 2, L.UP_SILL, L.UP_SPRING) for xc, w in L.UP_WINDOWS], lambda a, b: (0, 0), 3.0)
    ow.build()
    # the sky seen through the windows
    sky = MeshB('SkyCard', plain('Sky', (1.0, 0.86, 0.66), emit=9.0), coll='PreviewOnly', export=False)
    ys = L.WALL_Y + L.WALL_T + 0.6
    sky.face([(-8, ys, 3), (12, ys, 3), (12, ys, 13.5), (-8, ys, 13.5)], [(0, 0)] * 4, -Y)
    so = sky.build()
    so.visible_shadow = False


# ---------------------------------------------------------------- grime vertex colours
def bake_grime():
    """Per-vertex dirt: short-range occlusion (corners, bases, under ledges)
    plus rising dirt near the floor, stored as the colour layer 'Grime'."""
    dg = bpy.context.evaluated_depsgraph_get()
    meshes = [o for o in EXPORT if o.type == 'MESH']
    verts, polys = [], []
    for o in meshes:
        mw = o.matrix_world
        base = len(verts)
        verts.extend(mw @ v.co for v in o.data.vertices)
        polys.extend(tuple(base + i for i in p.vertices) for p in o.data.polygons)
    tree = BVHTree.FromPolygons(verts, polys, all_triangles=False, epsilon=0.0)
    r = random.Random(7)
    dirs = []
    while len(dirs) < 10:
        v = Vector((r.gauss(0, 1), r.gauss(0, 1), abs(r.gauss(0, 1)) + 0.25)).normalized()
        dirs.append(v)
    reach = 0.45
    tint = Vector((0.50, 0.42, 0.33))
    for o in meshes:
        me = o.data
        mw = o.matrix_world
        rot = mw.to_3x3()
        ca = me.color_attributes.new('Grime', 'FLOAT_COLOR', 'POINT')
        cols = []
        is_mosaic = o.data.materials[0].name in ('Vault', 'MosaicGold', 'ArchBand')
        for v in me.vertices:
            p = mw @ v.co
            n = (rot @ v.normal).normalized()
            t = n.orthogonal().normalized()
            b = n.cross(t)
            occ = 0.0
            for d in dirs:
                w = t * d.x + b * d.y + n * d.z
                hit = tree.ray_cast(p + n * 0.006, w, reach)
                if hit[0] is not None:
                    occ += 1 - hit[3] / reach
            occ /= len(dirs)
            k = min(1.0, occ * 1.5)
            if not is_mosaic:
                k = max(k, 0.55 * math.exp(-max(p.z, 0) / 0.22) * (0.6 + 0.4 * vnoise(p.x * 3, p.y * 3)))
                if n.z < -0.5:
                    k = min(1.0, k + 0.2)                 # undersides collect soot
            k = min(1.0, k) * (0.45 if is_mosaic else 1.0)
            c = Vector((1, 1, 1)).lerp(tint, k)
            cols.extend((c.x, c.y, c.z, 1.0))
        ca.data.foreach_set('color', cols)
        me.color_attributes.active_color = ca
        me.color_attributes.render_color_index = 0


# ---------------------------------------------------------------- lights, cameras, render
CAMERAS = {
    'a': ('A_along_the_aisle', (-6.3, 4.9, 1.70), (8.0, 5.2, 3.5), 17),
    'b': ('B_toward_the_outer_wall', (3.6, 0.6, 1.70), (4.6, 14.0, 4.3), 18),
    'c': ('C_up_at_the_vault', (3.2, 3.3, 1.70), (4.66, 5.1, 12.5), 15),
    'd': ('D_column_base_and_floor', (1.75, 2.05, 1.70), (0.2, 0.25, 0.28), 35),
    'e': ('E_capital', (2.2, 2.7, 1.70), (0.0, 0.0, L.CAP_Z0 + 0.38), 90),
    'f': ('F_revetment_damage', (1.85, 11.6, 1.70), (3.2, 14.0, 1.85), 30),
    'g': ('G_pavonazzetto_close', (5.30, 13.46, 1.70), (5.58, 13.984, 2.06), 28),
    'h': ('H_floor_close', (3.97, 4.78, 0.40), (4.29, 5.08, 0.0), 28),
}
# raking lights that are switched on only for the close cameras, so the
# wide views keep their lighting: key -> (position, watts, colour)
RAKE = {
    'g': ((4.35, 13.79, 2.75), 55.0, (1.0, 0.86, 0.68)),
    'h': ((5.65, 6.2, 0.22), 110.0, (1.0, 0.84, 0.62)),
}


def setup_preview(samples):
    """EEVEE preview: low warm sun through the windows, faint haze, dim cool
    fill from the nave, a warm point light at the lamp."""
    sc = bpy.context.scene
    try:
        sc.render.engine = 'BLENDER_EEVEE'
    except TypeError:
        sc.render.engine = 'BLENDER_EEVEE_NEXT'
    ee = sc.eevee
    ee.taa_render_samples = samples
    for attr, val in (('use_raytracing', True), ('use_shadows', True), ('use_volumetric_shadows', True),
                      ('volumetric_tile_size', '4'), ('volumetric_samples', 128), ('volumetric_start', 0.2),
                      ('volumetric_end', 45.0), ('volumetric_shadow_samples', 32), ('use_gtao', True),
                      ('shadow_ray_count', 2), ('shadow_step_count', 8), ('fast_gi_method', 'GLOBAL_ILLUMINATION'),
                      ('use_fast_gi', True)):
        try:
            setattr(ee, attr, val)
        except Exception as e:                       # the API differs a little between versions
            log('eevee setting skipped:', attr, e)
    try:
        ee.ray_tracing_options.resolution_scale = '2'
        ee.ray_tracing_options.trace_max_roughness = 0.6
        ee.ray_tracing_method = 'SCREEN'
    except Exception as e:
        log('raytracing options skipped:', e)
    sc.view_settings.view_transform = 'AgX'
    try:
        sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception:
        pass
    sc.view_settings.exposure = 0.6
    w = bpy.data.worlds.new('World')
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.30, 0.38, 0.52, 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = 0.06
    sc.world = w
    pc = collection('PreviewOnly')

    def light(name, kind, loc, energy, colour, **kw):
        d = bpy.data.lights.new(name, kind)
        d.energy = energy
        d.color = colour
        for k, v in kw.items():
            try:
                setattr(d, k, v)
            except Exception as e:
                log('light setting skipped:', k, e)
        o = bpy.data.objects.new(name, d)
        o.location = loc
        pc.objects.link(o)
        return o
    sun = light('Sun', 'SUN', (5, 20, 15), 30.0, (1.0, 0.80, 0.56), angle=math.radians(1.2))
    # rays travel toward -Y, downward at 30 degrees, raking toward +X
    d = Vector((0.30, -1.0, -math.tan(math.radians(30)) * math.hypot(0.30, 1.0)))
    sun.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    lamp = light('LampGlow', 'POINT', (L.LAMP[0], L.LAMP[1], L.LAMP[2] + 0.12), 300.0, (1.0, 0.58, 0.24), shadow_soft_size=0.35, volume_factor=0.25)
    fill = light('NaveFill', 'AREA', (L.BAY_L / 2, L.NAVE_Y + 0.3, 5.0), 2300.0, (0.62, 0.74, 1.0), shape='RECTANGLE', size=14.0, size_y=8.0, volume_factor=0.0, specular_factor=0.35)
    fill.rotation_euler = (math.radians(-90), 0, 0)             # shines toward +Y
    bounce = light('FloorBounce', 'AREA', (6.4, 4.2, 0.15), 1100.0, (1.0, 0.82, 0.62), shape='RECTANGLE', size=6.0, size_y=3.0, volume_factor=0.0, specular_factor=0.0)
    bounce.rotation_euler = (math.radians(180), 0, 0)           # shines upward
    try:
        bounce.data.use_shadow = False
    except Exception:
        pass
    # haze: a box of thin scattering medium filling the aisle
    hz = bpy.data.materials.new('Haze')
    hz.use_nodes = True
    nt = hz.node_tree
    for nd in list(nt.nodes):
        if nd.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(nd)
    vs = nt.nodes.new('ShaderNodeVolumeScatter')
    vs.inputs['Density'].default_value = 0.0105
    vs.inputs['Anisotropy'].default_value = 0.45
    vs.inputs['Color'].default_value = (0.95, 0.93, 0.90, 1)
    nt.links.new(vs.outputs[0], [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0].inputs['Volume'])
    hb = MeshB('HazeVolume', hz, coll='PreviewOnly', export=False)
    hb.box((L.FX0, L.NAVE_Y, 0.0), (L.PIER_X + 6.2, L.WALL_Y + L.WALL_T + 0.5, L.TOP + 0.2))
    ho = hb.build()
    ho.display_type = 'WIRE'
    ho.visible_shadow = False
    # reflection probe so that gold and polished marble mirror the lit interior
    try:
        lp = bpy.data.lightprobes.new('BayProbe', 'SPHERE')
        lp.influence_distance = 14.0
        lp.clip_start = 0.3
        lp.clip_end = 40.0
        po = bpy.data.objects.new('BayProbe', lp)
        po.location = (L.BAY_L / 2, L.BAY_W / 2, 2.2)
        pc.objects.link(po)
    except Exception as e:
        log('light probe skipped:', e)
    for key, (loc, watts, colour) in RAKE.items():
        ro = light('Rake_' + key.upper(), 'POINT', loc, watts, colour, shadow_soft_size=0.04, volume_factor=0.0)
        ro.hide_render = True
    for key, (name, loc, target, lens) in CAMERAS.items():
        cd = bpy.data.cameras.new(name)
        cd.lens = lens
        cd.sensor_width = 36
        cd.clip_start = 0.05
        cd.clip_end = 80
        co = bpy.data.objects.new('Cam_' + name, cd)
        co.location = loc
        co.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        pc.objects.link(co)


def render(keys, res):
    """Render the chosen cameras one at a time."""
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.image_settings.file_format = 'JPEG'
    sc.render.image_settings.quality = 92
    os.makedirs(PREVIEW, exist_ok=True)
    for k in keys:
        name = CAMERAS[k][0]
        sc.camera = bpy.data.objects['Cam_' + name]
        sc.render.filepath = os.path.join(PREVIEW, name + '.jpg')
        for rk in RAKE:
            bpy.data.objects['Rake_' + rk.upper()].hide_render = (rk != k)
        bpy.ops.render.render(write_still=True)
        log('rendered', name)


def export_glb():
    """Export the bay (no cameras, lights, blockers or haze) as one GLB."""
    for o in bpy.context.scene.objects:
        o.select_set(o in EXPORT)
    bpy.context.view_layer.objects.active = EXPORT[0]
    path = os.path.join(ROOT, 'SouthAisleBay.glb')
    kw = dict(filepath=path, export_format='GLB', use_selection=True, export_apply=True, export_cameras=False,
              export_lights=False, export_yup=True, export_tangents=False, export_image_format='AUTO')
    for info in DETAIL:                              # glTF wants plain image -> socket links
        set_detail(info, False)
    try:
        bpy.ops.export_scene.gltf(export_vertex_color='ACTIVE', export_all_vertex_colors=False, **kw)
    except TypeError:
        bpy.ops.export_scene.gltf(**kw)
    for info in DETAIL:
        set_detail(info, True)
    log('exported', path, '%.1f MB' % (os.path.getsize(path) / 1e6))


def collision_boxes():
    """Simple proxies in the bay frame: name -> ('box', lo, hi) or ('prism', centre, radius, height)."""
    out = {'Col_Floor': ('box', (L.FX0, L.FY0, -0.30), (L.PIER_X + 6.2, L.WALL_Y + L.WALL_T, 0.0))}
    for name, (cx, cy) in zip(L.COLUMN_NAMES, L.COLUMNS):
        out['Col_Column_' + name] = ('prism', (cx, cy), 0.66, L.SPRING)
    for k, (x0, x1, wy, kind) in enumerate(L.WALL_SEGMENTS):
        out['Col_%s_%d' % ('WallPier' if kind == 'pier' else 'Wall', k)] = ('box', (x0, wy - 0.06, 0.0), (x1, L.WALL_Y + L.WALL_T, L.SPRING))
    for k, (ya, yb) in enumerate(L.PIER_MASSES):
        out['Col_MainPier_%d' % k] = ('box', (L.PIER_X - 0.06, ya, 0.0), (L.PIER_X + 6.2, yb, L.SPRING))
    for k, row in enumerate((0.0, L.BAY_W)):
        out['Col_Respond_%d' % k] = ('box', (L.PIER_X - L.RESPOND - 0.10, row - L.ABACUS / 2, 0.0), (L.PIER_X, row + L.ABACUS / 2, L.SPRING))
    return out


def export_collision():
    """Write SouthAisleBay.collision.glb: floor, columns as 12-sided prisms, walls and piers as boxes."""
    objs = []
    for name, spec in collision_boxes().items():
        mb = MeshB(name, plain('Collision', (0.8, 0.2, 0.8), rough=1.0), coll='Collision', export=False)
        if spec[0] == 'box':
            mb.box(spec[1], spec[2])
        else:
            (cx, cy), r, h = spec[1:]
            mb.lathe([(0.0, 0.0), (r, 0.0), (r, h), (0.0, h)], 12, (cx, cy), lambda u, k: (u, k))
        ob = mb.build()
        ob.hide_render = True
        ob.display_type = 'WIRE'
        objs.append(ob)
    for o in bpy.context.scene.objects:
        o.select_set(o in objs)
    bpy.context.view_layer.objects.active = objs[0]
    path = os.path.join(ROOT, 'SouthAisleBay.collision.glb')
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_apply=True, export_cameras=False,
                              export_lights=False, export_yup=True, export_materials='NONE')
    log('exported', path, '%.0f kB' % (os.path.getsize(path) / 1e3), len(objs), 'proxies')


def clearance(tree, x, y):
    """Free distance round a standing point: the nearest hit of 16 horizontal
    rays at three heights, and the height of the floor under it."""
    best = 99.0
    for z in (0.35, 1.0, 1.65):
        for k in range(16):
            a = 2 * math.pi * k / 16
            hit = tree.ray_cast(Vector((x, y, z)), Vector((math.cos(a), math.sin(a), 0)), 30.0)
            if hit[0] is not None:
                best = min(best, hit[3])
    down = tree.ray_cast(Vector((x, y, 1.0)), -Z, 5.0)
    return best, (down[0].z if down[0] is not None else None)


def write_placement(tris):
    """SouthAisleBay.placement.json for whoever sets the bay into the church and the city."""
    import json
    verts, polys = [], []
    for o in EXPORT:
        if o.type != 'MESH' or o.name.startswith('ScaleFigure'):
            continue
        base = len(verts)
        verts.extend(o.matrix_world @ v.co for v in o.data.vertices)
        polys.extend(tuple(base + i for i in p.vertices) for p in o.data.polygons)
    tree = BVHTree.FromPolygons(verts, polys, all_triangles=False, epsilon=0.0)
    starts = []
    for name, pos, view in (('middle strip, looking east into the domed compartment', (L.BARREL_XC, 5.1), (1.0, 0.03, 0.0)),
                            ('domed compartment by the nave-side columns, looking at the window wall', (4.3, 1.6), (0.05, 1.0, 0.1))):
        free, floor = clearance(tree, *pos)
        starts.append(dict(name=name, position=[pos[0], pos[1], 0.0], eye_height=1.70, view_direction=list(view),
                           tested=dict(method='16 horizontal rays at 0.35, 1.0 and 1.65 m and one ray down, against the exported meshes',
                                       nearest_obstacle_m=round(free, 2), floor_z_m=None if floor is None else round(floor, 3),
                                       passed=bool(free > 0.8 and floor is not None and abs(floor) < 0.03))))
        log('start point', pos, 'free %.2f m, floor %s' % (free, floor))
    r3 = lambda v: [round(c, 3) for c in v]
    doc = {
        'asset': 'SouthAisleBay',
        'what': 'Hagia Sophia about AD 1150, central division of an aisle at ground level: one domed compartment, the 4.70 m barrel-vaulted middle strip with both column pairs, and the outer strip to the window wall with its wall piers.',
        'files': {'model': 'SouthAisleBay.glb', 'collision': 'SouthAisleBay.collision.glb', 'source': 'Source/build_bay.py, Source/layout.py'},
        'units': 'metres',
        'axes': {'blender': '+X along the aisle toward the apse, +Y from the nave side to the window wall, +Z up; floor at Z = 0',
                 'glb': 'glTF Y-up: glTF X = Blender X, glTF Y = Blender Z, glTF Z = -Blender Y',
                 'handedness_note': 'The frame is right-handed. With +X toward the apse and +Z up, +Y points to the LEFT of the apse direction, which is the NORTH side of the church. See placements.'},
        'local_origin': 'foot of the east column of the nave-side row (the column behind the third nave column), at pavement level',
        'anchor': {'name': 'dome centre at pavement', 'local': [-L.CHURCH_X0, -(17.35 + L.COLONNADE_Y), 0.0],
                   'derivation': 'church X = 2.35 + local X; distance from the long axis = 17.35 (colonnade axis, survey fit) + 3.40 (colonnade to first aisle row) + local Y = 20.75 + local Y'},
        'placements': [
            {'name': 'south aisle, west domed compartment (no mirroring; recommended)', 'azimuth_of_local_plus_x_deg_clockwise_from_true_north': 303.5,
             'note': 'Rotate so that local +X points away from the apse. The window wall then faces south-south-west, the pier is the south-west main pier. Anchor point unchanged.'},
            {'name': 'north aisle, east domed compartment (no mirroring)', 'azimuth_of_local_plus_x_deg_clockwise_from_true_north': 123.5,
             'note': 'As modelled. The window wall is the north wall.'},
            {'name': 'south aisle, east domed compartment (mirrored)', 'azimuth_of_local_plus_x_deg_clockwise_from_true_north': 123.5,
             'note': 'Scale local Y by -1 about the anchor line. The monogram medallions and all veining come out mirrored; face winding must be flipped by the importer.'}],
        'azimuth_working_value_deg': 123.5,
        'extents_local': {'hero_and_strip': {'min': r3((L.WX0, L.NAVE_Y, 0.0)), 'max': r3((L.PIER_X, L.WALL_Y + L.WALL_T, L.TOP))},
                          'with_context': {'min': r3((L.FX0, L.NAVE_Y, -0.012)), 'max': r3((L.PIER_X + 6.2, L.WALL_Y + L.WALL_T, L.TOP))}},
        'nominal_height_m': round(L.TOP, 3),
        'key_levels_m': {'vault_springing': L.SPRING, 'arch_crown': round(L.SHOULDER, 3), 'vault_crown': round(L.CROWN, 3), 'top_of_marble': round(L.WALL_H, 3)},
        'plan_m': {'column_pairs_at_local_x': [0.0, -L.PAIR_GAP], 'column_rows_at_local_y': [0.0, L.BAY_W], 'main_pier_face_x': L.PIER_X,
                   'nave_colonnade_axis_y': L.NAVE_Y, 'window_wall_face_y': L.WALL_Y, 'wall_pier_face_y': L.WALL_PIER_Y},
        'walking_start_points': starts,
        'triangles': tris,
        'context_objects_to_drop': sorted(o.name for o in EXPORT if o.name.startswith('Context_')) + ['ScaleFigure_1m70'],
        'sources': ['Docs/research-nave-arcade-bay.html (plan from Lethaby and Swainson 1894 fig. 5, Salzenberg figures in Prussian feet, survey fit of the nave columns)',
                    'Docs/research-south-aisle-bay.html (revetment, floor, columns, vault mosaic)', 'Docs/south-aisle-bay.html (what was built and what is conjecture)'],
        'uncertainties': ['Plan dimensions are LIKELY, about +-0.3 m (scaled from a small published plan).',
                          'Main pier face at church X 11.2 could be 11.1 to 11.3; exposed as layout.PIER_X.',
                          'Window wall at 14.0 and wall piers 0.7 deep and 1.30 wide: plan reading and conjecture.',
                          'Springing 7.72 from a Prussian-foot figure for the column height; crowns raised by the same 0.227 m.',
                          'Forms of the vault strips beside the nave and the windows are kept from the earlier model (conjecture).',
                          'Windows, their number and size are conjecture.',
                          'Azimuth 123.5 degrees is the agreed working value, not a survey.'],
    }
    path = os.path.join(ROOT, 'SouthAisleBay.placement.json')
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(doc, f, indent=2)
    log('wrote', path)


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    keys = []
    res = (1600, 1000)
    samples = 64
    if '--render' in argv:
        keys = [k for k in argv[argv.index('--render') + 1].split(',') if k in CAMERAS]
    if '--res' in argv:
        i = argv.index('--res')
        res = (int(argv[i + 1]), int(argv[i + 2]))
    if '--samples' in argv:
        samples = int(argv[argv.index('--samples') + 1])
    if '--cam' in argv:                              # test view: --cam x y z tx ty tz lens  (rendered as Z_test)
        i = argv.index('--cam')
        v = [float(a) for a in argv[i + 1:i + 8]]
        CAMERAS['z'] = ('Z_test', tuple(v[0:3]), tuple(v[3:6]), v[6])
        keys.append('z')
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    build_floor(); log('floor')
    build_wall(); log('wall')
    hmap = capital_height()
    for i, (cx, cy) in enumerate(L.COLUMNS):
        build_column(i, cx, cy, hmap)
    log('columns')
    build_vault_and_arches(); log('vault and arches')
    build_piers(); log('piers')
    build_ties(); build_lamp(); build_figure(); log('ties, lamp, figure')
    build_blockers()
    bpy.context.view_layer.update()
    bake_grime(); log('grime vertex colours')
    tris = sum(len(p.vertices) - 2 for o in EXPORT if o.type == 'MESH' for p in o.data.polygons)
    log('TRIANGLES', tris, 'in', sum(1 for o in EXPORT if o.type == 'MESH'), 'mesh objects')
    for o in EXPORT:
        if o.type == 'MESH':
            log('   %-28s %7d' % (o.name, sum(len(p.vertices) - 2 for p in o.data.polygons)))
    setup_preview(samples)
    blend = os.path.join(ROOT, 'SouthAisleBay.blend')
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    bpy.ops.file.make_paths_relative()
    for img in bpy.data.images:
        if img.filepath and not img.filepath.startswith('//'):
            img.filepath = bpy.path.relpath(img.filepath)
    bpy.ops.wm.save_mainfile()
    log('texture paths are relative:', all(i.filepath.startswith('//') for i in bpy.data.images if i.filepath))
    log('saved', blend)
    write_placement(tris)
    if '--no-export' not in argv:
        export_glb()
        export_collision()
    if keys:
        render(keys, res)


main()

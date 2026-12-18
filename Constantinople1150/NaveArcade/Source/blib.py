"""Blender helpers for the nave arcade build.

MeshB, box_uv, tile, pbr, plain, gltf_output_group, chipped_block and the
detail-layer helpers were copied from SouthAisleBay/Source/build_bay.py
(the approved pattern) on 18 December 2026 and are maintained here as this
asset's own code; grime baking, export and the sweep helpers are new.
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
ROOT = os.path.dirname(HERE)
TEX = os.path.join(ROOT, 'Textures')
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
MATS = {}
EXPORT = []            # objects that go into the GLB
T0 = time.time()
DETAIL = []            # materials that carry preview-only detail nodes
DETAIL_REPEAT = 0.30   # metres per repeat of the detail maps


def log(*a):
    print('[arcade %6.1fs]' % (time.time() - T0), *a, flush=True)


def smooth(e0, e1, x):
    """Smoothstep."""
    t = min(1.0, max(0.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def vnoise(x, y, z=0.0):
    """Cheap repeatable smooth noise in -1..1 from sums of sines."""
    return (math.sin(x * 1.7 + y * 2.3 + z * 1.1 + 0.5) + math.sin(x * 3.1 - y * 1.3 + z * 2.7 + 1.9)
            + math.sin(-x * 0.9 + y * 4.1 - z * 1.9 + 4.2)) / 3.0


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


def collection(name):
    """Get or create a scene collection."""
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    return c


class MeshB:
    """Accumulates faces with per-corner UVs, then makes a welded object."""

    def __init__(self, name, mat, smooth_angle=None, coll='Arcade', export=True):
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


def chipped_block(mb, lo, hi, bevel, seed=0, chips=7, rad=(0.035, 0.085), depth=(0.010, 0.026)):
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
        sites.append((p, r.uniform(*rad), r.uniform(*depth)))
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


# ---------------------------------------------------------------- new helpers
def load_gray(name):
    """A grey PNG from Textures as a float array 0..1, row 0 at the BOTTOM."""
    img = bpy.data.images.load(os.path.join(TEX, name))
    img.colorspace_settings.name = 'Non-Color'
    w, h = img.size
    a = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(a)
    bpy.data.images.remove(img)
    return a.reshape(h, w, 4)[:, :, 0].copy()


def sample(hm, u, v, wrap_u=False):
    """Bilinear sample of a load_gray array at uv (v up)."""
    H, W = hm.shape
    fx, fy = u * W - 0.5, min(H - 1.001, max(0.0, v * H - 0.5))
    ix, iy = math.floor(fx), int(fy)
    tx, ty = fx - ix, fy - iy
    if wrap_u:
        x0, x1 = ix % W, (ix + 1) % W
    else:
        x0, x1 = min(W - 1, max(0, ix)), min(W - 1, max(0, ix + 1))
    return float((hm[iy, x0] * (1 - tx) + hm[iy, x1] * tx) * (1 - ty) + (hm[iy + 1, x0] * (1 - tx) + hm[iy + 1, x1] * tx) * ty)


def slab(mb, x0, x1, y0, y1, top, back, bevel, gap, uvc, sub=0.6, zf=None, cuts=()):
    """A floor slab as one grid: the outer ring of vertices is dropped to
    make the worn arris, a skirt runs down into the joint.  uvc(x, y, cx)
    gets the centre of the face so that a map stored in two halves can be
    addressed; `cuts` are x values that must be grid lines."""
    def axis(a0, a1, extra=()):
        A0, A1 = a0 + gap, a1 - gap
        bv = min(bevel, (A1 - A0) * 0.3)
        n = max(1, round((A1 - A0 - 2 * bv) / sub))
        pts = [A0] + [A0 + bv + (A1 - A0 - 2 * bv) * k / n for k in range(n + 1)] + [A1]
        for c in extra:
            if A0 + bv + 0.05 < c < A1 - bv - 0.05:
                pts.append(c)
        return sorted(set(pts)), bv
    xs, bv = axis(x0, x1, cuts)
    ys, _ = axis(y0, y1)
    zf = zf or (lambda x, y: 0.0)

    def Pt(i, j):
        ring = i in (0, len(xs) - 1) or j in (0, len(ys) - 1)
        return Vector((xs[i], ys[j], top + zf(xs[i], ys[j]) - (0.7 * bv if ring else 0.0)))
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            cx = (xs[i] + xs[i + 1]) / 2
            q = [Pt(i, j), Pt(i + 1, j), Pt(i + 1, j + 1), Pt(i, j + 1)]
            mb.face(q, [uvc(p.x, p.y, cx) for p in q], Z)
    dep = 0.03
    for i in range(len(xs) - 1):
        cx = (xs[i] + xs[i + 1]) / 2
        for j, n, dy in ((0, -Y, dep), (len(ys) - 1, Y, -dep)):
            a, b = Pt(i, j), Pt(i + 1, j)
            mb.face([Vector((a.x, a.y, back)), Vector((b.x, b.y, back)), b, a],
                    [uvc(a.x, a.y + dy, cx), uvc(b.x, b.y + dy, cx), uvc(b.x, b.y, cx), uvc(a.x, a.y, cx)], n)
    for j in range(len(ys) - 1):
        for i, n, dx in ((0, -X, dep), (len(xs) - 1, X, -dep)):
            a, b = Pt(i, j), Pt(i, j + 1)
            cx = a.x + dx
            mb.face([Vector((a.x, a.y, back)), Vector((b.x, b.y, back)), b, a],
                    [uvc(a.x + dx, a.y, cx), uvc(b.x + dx, b.y, cx), uvc(b.x, b.y, cx), uvc(a.x, a.y, cx)], n)


def twist_rod(mb, p0, p1, w, turns_per_m=9.0, sag=0.0, uv_scale=0.6, seg=0.022):
    """A twisted square rod standing in for a twisted chain."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    ln = d.length
    ax = d.normalized()
    s1 = ax.cross(X if abs(ax.x) < 0.9 else Y).normalized()
    s2 = ax.cross(s1)
    n = max(2, round(ln / seg))
    rings = []
    for k in range(n + 1):
        t = k / n
        c = p0 + d * t - Z * sag * 4 * t * (1 - t)
        a = 2 * math.pi * turns_per_m * ln * t
        hw = w * (1 + 0.25 * math.sin(a * 2))                  # links swell and thin as they turn
        rings.append([c + (s1 * math.cos(a + q) + s2 * math.sin(a + q)) * hw for q in (0, math.pi / 2, math.pi, 3 * math.pi / 2)])
    for k in range(n):
        for j in range(4):
            q = [rings[k][j], rings[k][(j + 1) % 4], rings[k + 1][(j + 1) % 4], rings[k + 1][j]]
            u0, u1 = ln * k / n / uv_scale, ln * (k + 1) / n / uv_scale
            cen = (rings[k][0] + rings[k][2]) / 2
            mb.face(q, [(u0, j * 0.1), (u0, j * 0.1 + 0.1), (u1, j * 0.1 + 0.1), (u1, j * 0.1)], (q[0] + q[1]) / 2 - cen)


def bake_grime(low_dirt=True):
    """Per-vertex dirt: short-range occlusion (corners, bases, under ledges)
    plus rising dirt near the floor, stored as the colour layer 'Grime'."""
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
    while len(dirs) < 8:
        dirs.append(Vector((r.gauss(0, 1), r.gauss(0, 1), abs(r.gauss(0, 1)) + 0.25)).normalized())
    reach = 0.45
    tint = Vector((0.50, 0.42, 0.33))
    for o in meshes:
        me = o.data
        mw = o.matrix_world
        rot = mw.to_3x3()
        ca = me.color_attributes.new('Grime', 'FLOAT_COLOR', 'POINT')
        cols = []
        soft = o.get('grime', 1.0)                    # carved meshes carry their dirt in the map already
        film = o.get('film', 0.0)                     # an even skin of old dirt on plain tiled stone
        for v in me.vertices:
            p = mw @ v.co
            n = (rot @ v.normal).normalized()
            t = n.orthogonal().normalized()
            b = n.cross(t)
            occ = 0.0
            for d in dirs:
                w = t * d.x + b * d.y + n * d.z
                hit = tree.ray_cast(p + n * 0.008, w, reach)
                if hit[0] is not None:
                    occ += 1 - hit[3] / reach
            occ /= len(dirs)
            k = min(1.0, occ * 1.5)
            if low_dirt:
                k = max(k, 0.55 * math.exp(-max(p.z, 0) / 0.22) * (0.6 + 0.4 * vnoise(p.x * 3, p.y * 3)))
            if n.z < -0.5:
                k = min(1.0, k + 0.2)                 # undersides collect soot
            k = max(min(1.0, k) * soft, film * (0.7 + 0.3 * vnoise(p.x * 2.1, p.y * 2.3, p.z * 2.7)))
            # broad uneven film so that repeated maps do not look repeated
            k = min(1.0, k + 0.10 * soft * (0.5 + 0.5 * vnoise(p.x * 0.7, p.z * 0.9, p.y * 0.8)))
            c = Vector((1, 1, 1)).lerp(tint, k)
            cols.extend((c.x, c.y, c.z, 1.0))
        ca.data.foreach_set('color', cols)
        me.color_attributes.active_color = ca
        me.color_attributes.render_color_index = 0


def export_glb(path, objects):
    """Export the given objects (no cameras or lights) as one GLB, Y up."""
    for o in bpy.context.scene.objects:
        o.select_set(o in objects)
    bpy.context.view_layer.objects.active = objects[0]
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

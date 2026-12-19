"""Vault, arches and surrounding vault strips of one aisle end compartment.
    blender -b --factory-startup -P build_vaults.py -- [--render]
Writes ../AisleEndVault.glb, ../AisleEndVault.blend and ../Preview/*.jpg."""
import bpy, bmesh, math, os, sys, json
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import dims as D
ROOT = os.path.dirname(HERE)
BAYTEX = os.path.normpath(os.path.join(ROOT, '..', 'SouthAisleBay', 'Textures'))
OWNTEX = os.path.join(ROOT, 'Textures')
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
MATS, EXPORT = {}, []


def smooth(e0, e1, x):
    t = min(1.0, max(0.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def vnoise(x, y):
    return (math.sin(x * 1.7 + y * 2.3 + 0.5) + math.sin(x * 3.1 - y * 1.3 + 1.9) + math.sin(-x * 0.9 + y * 4.1 + 4.2)) / 3.0


def gltf_group():
    ng = bpy.data.node_groups.get('glTF Material Output')
    if ng is None:
        ng = bpy.data.node_groups.new('glTF Material Output', 'ShaderNodeTree')
        ng.interface.new_socket(name='Occlusion', in_out='INPUT', socket_type='NodeSocketFloat')
        ng.nodes.new('NodeGroupInput')
    return ng


def pbr(name, folder, extend='REPEAT'):
    if name in MATS:
        return MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes['Principled BSDF']

    def tex(suffix, colour):
        n = nt.nodes.new('ShaderNodeTexImage')
        n.image = bpy.data.images.load(os.path.join(folder, name + suffix))
        n.image.colorspace_settings.name = 'sRGB' if colour else 'Non-Color'
        n.extension = extend
        return n
    base, orm, nrm = tex('_BaseColor.png', True), tex('_ORM.png', False), tex('_Normal.png', False)
    nt.links.new(base.outputs['Color'], bsdf.inputs['Base Color'])
    sep = nt.nodes.new('ShaderNodeSeparateColor')
    nt.links.new(orm.outputs['Color'], sep.inputs[0])
    nt.links.new(sep.outputs[1], bsdf.inputs['Roughness'])
    nt.links.new(sep.outputs[2], bsdf.inputs['Metallic'])
    out = nt.nodes.new('ShaderNodeGroup')
    out.node_tree = gltf_group()
    nt.links.new(sep.outputs[0], out.inputs[0])
    nm = nt.nodes.new('ShaderNodeNormalMap')
    nt.links.new(nrm.outputs['Color'], nm.inputs['Color'])
    nt.links.new(nm.outputs['Normal'], bsdf.inputs['Normal'])
    MATS[name] = m
    return m


class MeshB:
    def __init__(self, name, mat, smooth_angle=None):
        self.name, self.mat, self.smooth_angle = name, mat, smooth_angle
        self.v, self.f, self.uv = [], [], []

    def face(self, pts, uvs, facing=None):
        pts = [Vector(p) for p in pts]
        if facing is not None:
            n = Vector((0, 0, 0))
            for i in range(len(pts)):
                a, b = pts[i], pts[(i + 1) % len(pts)]
                n += Vector(((a.y - b.y) * (a.z + b.z), (a.z - b.z) * (a.x + b.x), (a.x - b.x) * (a.y + b.y)))
            if n.length < 1e-10:
                return
            if n.dot(facing) < 0:
                pts, uvs = pts[::-1], list(uvs)[::-1]
        i = len(self.v)
        self.v.extend(pts); self.f.append(tuple(range(i, i + len(pts)))); self.uv.extend(uvs)

    def sheet(self, fun, nu, nv, uvf, facing):
        P = [[Vector(fun(i / nu, j / nv)) for j in range(nv + 1)] for i in range(nu + 1)]
        for i in range(nu):
            for j in range(nv):
                q = [P[i][j], P[i + 1][j], P[i + 1][j + 1], P[i][j + 1]]
                uv = [uvf(i / nu, j / nv), uvf((i + 1) / nu, j / nv), uvf((i + 1) / nu, (j + 1) / nv), uvf(i / nu, (j + 1) / nv)]
                self.face(q, uv, facing)

    def build(self):
        me = bpy.data.meshes.new(self.name)
        me.from_pydata([tuple(p) for p in self.v], [], self.f)
        me.uv_layers.new(name='UVMap').data.foreach_set('uv', [c for uv in self.uv for c in uv])
        bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-4)
        if self.smooth_angle is not None:
            for f in bm.faces:
                f.smooth = True
            for e in bm.edges:
                if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > self.smooth_angle:
                    e.smooth = False
        bm.to_mesh(me); bm.free()
        ca = me.color_attributes.new('Grime', 'BYTE_COLOR', 'CORNER')
        ca.data.foreach_set('color', [1.0] * (4 * len(ca.data)))
        me.materials.append(self.mat)
        ob = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(ob)
        EXPORT.append(ob)
        return ob


AI = D.ARCH_IN


def zin(p):
    return D.vault_z(min(max(p.x, AI), D.BAY_L - AI), min(max(p.y, AI), D.BAY_W - AI))


def cove_xy(x, y):
    """Soffit of the vault strips round the compartment: rises from just above
    the arch crowns at the arch face to the vault crown level at the wall."""
    t = 0.0
    if y > D.BAY_W + AI:
        t = max(t, (y - D.BAY_W - AI) / (D.Y_WALL - D.BAY_W - AI))
    if x > D.BAY_L + AI:
        t = max(t, (x - D.BAY_L - AI) / (D.X_END - D.BAY_L - AI))
    if x < -AI:
        t = max(t, (-AI - x) / (-AI - D.X_PIER))
    t = min(1.0, t)
    return D.SHOULDER + 0.06 + (D.CROWN - D.SHOULDER - 0.06) * math.sqrt(max(0.0, 1 - (1 - t) ** 2))


def cove(p):
    return cove_xy(p.x, p.y)


def build_arch(band, gold, C, A, T, span, inner_sign, ztop_in, ztop_out, smax_in):
    a, rise = span / 2, D.SHOULDER - D.SPRING
    n = 56
    pts, nrm, arc = [], [], [0.0]
    for k in range(n + 1):
        th = math.pi * k / n
        pts.append((a * math.cos(th), D.SPRING + rise * math.sin(th)))
        nrm.append(Vector((math.cos(th) / a, math.sin(th) / rise)).normalized())
        if k:
            arc.append(arc[-1] + math.hypot(pts[k][0] - pts[k - 1][0], pts[k][1] - pts[k - 1][1]))
    ulen = max(13.7, arc[-1])
    hT = D.ARCH_T / 2

    def W(s, z, t):
        return C + A * s + Z * z + T * t
    for k in range(n):
        (s0, z0), (s1, z1) = pts[k], pts[k + 1]
        u0, u1 = arc[k] / ulen, arc[k + 1] / ulen
        down = -(A * nrm[k][0] + Z * nrm[k][1])
        for j in range(3):
            ta, tb = -hT + D.ARCH_T * j / 3, -hT + D.ARCH_T * (j + 1) / 3
            va = (0.27 + (ta * inner_sign * -1 + hT)) / 1.5
            vb = (0.27 + (tb * inner_sign * -1 + hT)) / 1.5
            band.face([W(s0, z0, ta), W(s1, z1, ta), W(s1, z1, tb), W(s0, z0, tb)], [(u0, va), (u1, va), (u1, vb), (u0, vb)], down)
        for sign in (1, -1):
            inner = sign == inner_sign
            t = sign * hT
            lim = smax_in if inner else 99.0
            o0 = (max(-lim, min(lim, s0 + nrm[k][0] * 0.27)), z0 + nrm[k][1] * 0.27)
            o1 = (max(-lim, min(lim, s1 + nrm[k + 1][0] * 0.27)), z1 + nrm[k + 1][1] * 0.27)
            vv0, vv1 = (0.27 / 1.5, 0.0) if inner else (1.23 / 1.5, 1.0)
            band.face([W(s0, z0, t), W(s1, z1, t), W(o1[0], o1[1], t), W(o0[0], o0[1], t)], [(u0, vv0), (u1, vv0), (u1, vv1), (u0, vv1)], T * sign)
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
    for sg in (-1, 1):       # slivers between the arch foot and the corner
        t = inner_sign * hT
        pa, pb = W(sg * (a + 0.27), D.SPRING, t), W(sg * smax_in, D.SPRING, t)
        if (a + 0.27) < smax_in - 1e-4:
            q = [pa, pb, Vector((pb.x, pb.y, ztop_in(pb))), Vector((pa.x, pa.y, ztop_in(pa)))]
            gold.face(q, [((p.dot(A)) / 5.9, p.z / 5.9) for p in q], T * inner_sign)


def build():
    a, b = D.BAY_L / 2, D.BAY_W / 2
    vm = MeshB('End_Vault', pbr('VaultEnd', OWNTEX, 'EXTEND'), math.radians(60))

    def vault(u, v):
        x = a + a * D.vault_param(u, D.XN_MAX_X)
        y = b + b * D.vault_param(v, D.XN_MAX_Y)
        edge = smooth(0.0, 0.08, min(u, 1 - u, v, 1 - v))
        return (x, y, D.vault_z(x, y) + 0.018 * vnoise(x * 0.9, y * 0.9) * edge)
    vm.sheet(vault, 96, 72, lambda u, v: (u, v), -Z)
    vm.build()
    band = MeshB('End_ArchBands', pbr('EndArchBand', OWNTEX, 'EXTEND'), math.radians(40))
    gold = MeshB('End_Spandrels', pbr('EndGold', OWNTEX), math.radians(40))
    top = lambda p: D.CROWN
    build_arch(band, gold, Vector((a, 0, 0)), X, Y, D.SPAN_X, 1, zin, top, a - AI)            # nave side
    build_arch(band, gold, Vector((a, D.BAY_W, 0)), X, Y, D.SPAN_X, -1, zin, cove, a - AI)    # wall side
    build_arch(band, gold, Vector((0, b, 0)), Y, X, D.SPAN_Y, 1, zin, cove, b - AI)           # pier side
    build_arch(band, gold, Vector((D.BAY_L, b, 0)), Y, X, D.SPAN_Y, -1, zin, cove, b - AI)    # end side
    band.build(); gold.build()
    st = MeshB('End_Strips', MATS['EndGold'], math.radians(50))
    uvf = lambda x, y: (x / 5.9, y / 5.9)

    def strip(x0, x1, y0, y1, nu, nv):
        st.sheet(lambda u, v: (x0 + (x1 - x0) * u, y0 + (y1 - y0) * v, cove_xy(x0 + (x1 - x0) * u, y0 + (y1 - y0) * v)), nu, nv,
                 lambda u, v: uvf(x0 + (x1 - x0) * u, y0 + (y1 - y0) * v), -Z)
    strip(D.X_PIER, D.X_END, D.BAY_W + AI, D.Y_WALL, 48, 10)        # along the window wall, corners included
    strip(D.BAY_L + AI, D.X_END, -AI, D.BAY_W + AI, 10, 28)         # toward the end wall
    strip(D.X_PIER, -AI, -AI, D.BAY_W + AI, 4, 28)                  # toward the main pier
    st.build()


def export():
    for o in bpy.context.scene.objects:
        o.select_set(o in EXPORT)
    bpy.context.view_layer.objects.active = EXPORT[0]
    path = os.path.join(ROOT, 'AisleEndVault.glb')
    kw = dict(filepath=path, export_format='GLB', use_selection=True, export_apply=True, export_cameras=False,
              export_lights=False, export_yup=True, export_tangents=False, export_image_format='AUTO')
    try:
        bpy.ops.export_scene.gltf(export_vertex_color='ACTIVE', export_all_vertex_colors=False, **kw)
    except TypeError:
        bpy.ops.export_scene.gltf(**kw)
    return path


def preview():
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'
    try:
        sc.eevee.taa_render_samples = 48
        sc.eevee.use_raytracing = True
    except Exception:
        pass
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.exposure = 0.4
    w = bpy.data.worlds.new('World'); w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.30, 0.38, 0.52, 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = 0.08
    sc.world = w

    def light(name, kind, loc, energy, colour, **kw):
        d = bpy.data.lights.new(name, kind); d.energy = energy; d.color = colour
        for k, v in kw.items():
            setattr(d, k, v)
        o = bpy.data.objects.new(name, d); o.location = loc
        sc.collection.objects.link(o)
        return o
    light('Lamp', 'POINT', (D.BAY_L / 2, D.BAY_W / 2, 3.4), 900.0, (1.0, 0.62, 0.30), shadow_soft_size=0.4)
    f = light('Windows', 'AREA', (D.BAY_L / 2, D.Y_WALL - 0.3, 5.5), 5200.0, (0.80, 0.86, 1.0), shape='RECTANGLE', size=12.0, size_y=4.0)
    f.rotation_euler = (math.radians(60), 0, 0)
    g = light('Floor', 'AREA', (D.BAY_L / 2, D.BAY_W / 2, 0.1), 2600.0, (1.0, 0.86, 0.68), shape='RECTANGLE', size=12.0, size_y=9.0)
    g.rotation_euler = (math.radians(180), 0, 0)
    sc.render.resolution_x, sc.render.resolution_y = 1600, 1000
    sc.render.image_settings.file_format = 'JPEG'
    cams = {'A_up_at_the_vault': ((2.2, 1.4, 1.7), (D.BAY_L / 2 + 1.0, D.BAY_W / 2 + 0.6, D.CROWN), 16),
            'B_along_from_the_pier': ((-0.9, D.BAY_W / 2, 1.7), (D.BAY_L, D.BAY_W / 2 + 1.0, 10.6), 18),
            'C_crown_close': ((D.BAY_L / 2 + 0.4, D.BAY_W / 2 - 0.3, 6.5), (D.BAY_L / 2, D.BAY_W / 2, D.CROWN), 30)}
    for name, (loc, tgt, lens) in cams.items():
        cd = bpy.data.cameras.new(name); cd.lens = lens; cd.clip_start = 0.05; cd.clip_end = 80
        co = bpy.data.objects.new(name, cd); co.location = loc
        co.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        sc.collection.objects.link(co); sc.camera = co
        sc.render.filepath = os.path.join(ROOT, 'Preview', name + '.jpg')
        bpy.ops.render.render(write_still=True)


for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
build()
tris = sum(len(p.vertices) - 2 for o in EXPORT for p in o.data.polygons)
ext = [[min((o.matrix_world @ Vector(c))[i] for o in EXPORT for c in o.bound_box) for i in range(3)],
       [max((o.matrix_world @ Vector(c))[i] for o in EXPORT for c in o.bound_box) for i in range(3)]]
path = export()
print('TRIS', tris, 'EXT', ext, 'GLB MB', os.path.getsize(path) / 1e6, flush=True)
json.dump({'triangles': tris, 'extents_local': ext, 'objects': {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in EXPORT}},
          open(os.path.join(ROOT, 'build_report.json'), 'w'), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, 'AisleEndVault.blend'))
if '--render' in sys.argv:
    preview()

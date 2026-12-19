"""Mosaic vaults of the inner narthex: nine groin-vaulted bays and the eight
transverse arches between them.  Surfaces above the springing only.
    blender -b --factory-startup -P build_narthex.py -- [--render]"""
import bpy, math, os, sys, json
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, '..', '..', 'AisleVaults', 'Source')))
import build_vaults as B
import ndims as N
ROOT = os.path.dirname(HERE)
OWN = os.path.join(ROOT, 'Textures')
X, Y, Z = B.X, B.Y, B.Z


def build():
    vm = B.MeshB('Narthex_Vaults', B.pbr('NarthexVault', OWN, 'EXTEND'), math.radians(35))
    for yc, d in N.BAYS:
        b = d / 2

        def vault(u, v, yc=yc, b=b):
            xn, yn = N.param(u), N.param(v)
            x, y = N.HALL_X + N.H * xn, yc + b * yn
            return (x, y, N.vault_z(xn, yn) + 0.012 * B.vnoise(x * 0.9, y * 0.9) * B.smooth(0.0, 0.06, min(u, 1 - u, v, 1 - v)))
        vm.sheet(vault, 64, 56, lambda u, v: (u, v), -Z)
    vm.build()
    band = B.MeshB('Narthex_ArchBands', B.pbr('EndArchBand', B.OWNTEX, 'EXTEND'), math.radians(40))
    gold = B.MeshB('Narthex_ArchSpandrels', B.pbr('EndGold', B.OWNTEX), math.radians(40))
    a, rise, hT = N.H, N.ARCH_RISE, N.ARCH_T / 2
    n = 56
    pts, nrm, arc = [], [], [0.0]
    for k in range(n + 1):
        th = math.pi * k / n
        pts.append((a * math.cos(th), N.SPRING + rise * math.sin(th)))
        nrm.append(Vector((math.cos(th) / a, math.sin(th) / rise)).normalized())
        if k:
            arc.append(arc[-1] + math.hypot(pts[k][0] - pts[k - 1][0], pts[k][1] - pts[k - 1][1]))
    ulen = max(13.7, arc[-1])

    def zv(s):
        return N.SPRING + N.RISE * math.sqrt(max(0.0, 1 - (s / a) ** 2))

    def outer(k):
        s = max(-a, min(a, pts[k][0] + nrm[k][0] * N.BAND))
        return (s, min(pts[k][1] + nrm[k][1] * N.BAND, zv(s) - 0.004))
    for yax in N.AXES[1:-1]:
        def Wp(s, z, t, yax=yax):
            return Vector((N.HALL_X + s, yax + t, z))
        for k in range(n):
            (s0, z0), (s1, z1) = pts[k], pts[k + 1]
            u0, u1 = arc[k] / ulen, arc[k + 1] / ulen
            down = -(X * nrm[k][0] + Z * nrm[k][1])
            for j in range(3):
                ta, tb = -hT + N.ARCH_T * j / 3, -hT + N.ARCH_T * (j + 1) / 3
                va, vb = (0.27 + 0.96 * j / 3) / 1.5, (0.27 + 0.96 * (j + 1) / 3) / 1.5
                band.face([Wp(s0, z0, ta), Wp(s1, z1, ta), Wp(s1, z1, tb), Wp(s0, z0, tb)], [(u0, va), (u1, va), (u1, vb), (u0, vb)], down)
            o0, o1 = outer(k), outer(k + 1)
            for sign in (1, -1):
                t = sign * hT
                if max(o0[1] - z0, o1[1] - z1) > 0.01:
                    band.face([Wp(s0, z0, t), Wp(s1, z1, t), Wp(o1[0], o1[1], t), Wp(o0[0], o0[1], t)],
                              [(u0, 0.27 / 1.5), (u1, 0.27 / 1.5), (u1, 0.0), (u0, 0.0)], Y * sign)
                za, zb = zv(o0[0]), zv(o1[0])
                if za - o0[1] > 0.012 or zb - o1[1] > 0.012:
                    q = [Wp(o0[0], o0[1], t), Wp(o1[0], o1[1], t), Wp(o1[0], zb, t), Wp(o0[0], za, t)]
                    gold.face(q, [(p.x / 5.9, p.z / 5.9) for p in q], Y * sign)
    band.build(); gold.build()


def preview():
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.exposure = 0.4
    w = bpy.data.worlds.new('World'); w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.30, 0.38, 0.52, 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = 0.08
    sc.world = w
    for i, (yc, d) in enumerate(N.BAYS):
        dl = bpy.data.lights.new('L%d' % i, 'POINT'); dl.energy = 1500.0; dl.color = (1.0, 0.80, 0.58); dl.shadow_soft_size = 0.5
        o = bpy.data.objects.new('L%d' % i, dl); o.location = (N.HALL_X, yc, 3.0); sc.collection.objects.link(o)
    sc.render.resolution_x, sc.render.resolution_y = 1600, 1000
    sc.render.image_settings.file_format = 'JPEG'
    cams = {'A_along_the_hall': ((N.HALL_X + 0.6, -29.0, 1.7), (N.HALL_X, 4.0, 10.2), 16),
            'B_up_at_one_bay': ((N.HALL_X + 1.0, -2.0, 1.7), (N.HALL_X, 0.4, 12.0), 14),
            'C_arch_between_bays': ((N.HALL_X - 2.0, 6.5, 4.0), (N.HALL_X + 1.5, 3.583, 11.4), 24)}
    for name, (loc, tgt, lens) in cams.items():
        cd = bpy.data.cameras.new(name); cd.lens = lens; cd.clip_start = 0.05; cd.clip_end = 120
        co = bpy.data.objects.new(name, cd); co.location = loc
        co.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        sc.collection.objects.link(co); sc.camera = co
        sc.render.filepath = os.path.join(ROOT, 'Preview', name + '.jpg')
        bpy.ops.render.render(write_still=True)


for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
build()
E = B.EXPORT
tris = sum(len(p.vertices) - 2 for o in E for p in o.data.polygons)
ext = [[round(min((o.matrix_world @ Vector(c))[i] for o in E for c in o.bound_box), 3) for i in range(3)],
       [round(max((o.matrix_world @ Vector(c))[i] for o in E for c in o.bound_box), 3) for i in range(3)]]
for o in bpy.context.scene.objects:
    o.select_set(o in E)
bpy.context.view_layer.objects.active = E[0]
path = os.path.join(ROOT, 'NarthexVaults.glb')
bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_apply=True, export_cameras=False,
                          export_lights=False, export_yup=True, export_tangents=False, export_image_format='AUTO',
                          export_vertex_color='ACTIVE', export_all_vertex_colors=False)
print('TRIS', tris, 'EXT', ext, 'MB', round(os.path.getsize(path) / 1e6, 1), flush=True)
json.dump({'triangles': tris, 'extents': ext, 'objects': {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in E}},
          open(os.path.join(ROOT, 'build_report.json'), 'w'), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, 'NarthexVaults.blend'))
if '--render' in sys.argv:
    preview()

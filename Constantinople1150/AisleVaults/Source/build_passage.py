"""Mosaic of a passage through a main pier of the aisles, ground level: the
barrel vault of the passage and the two upper pier faces (above the cornice)
that close the aisle compartments either side of it, each with an archivolt
band round the passage arch.
    blender -b --factory-startup -P build_passage.py -- [--render]
Local frame, metres, right-handed: X toward the apse, Y away from the long
axis, Z up.  Origin on the pier face toward the central aisle bay, on the
axis of the passage: church X 11.20, 25.855 from the long axis.  Modelled as
the NORTH-EAST pier."""
import bpy, math, os, sys, json
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, '..', '..', 'SouthAisleBay', 'Source')))
import build_vaults as B
import dims as D
import layout as L
X, Y, Z = B.X, B.Y, B.Z
CHURCH_X0, AXIS_Y0 = 11.20, 25.855
LEN = 18.988 - 11.20               # 7.788 through the pier (district Tower_* x0, x1)
R = (28.84 - 22.87) / 2            # 2.985: half the clear passage
SPRING = L.SPRING
BAND = 0.27
YB = AXIS_Y0 - 20.75               # bay local y = passage y + 5.105


def strip_out(y):
    t = min(1.0, max(0.0, (y - L.BAY_W) / (L.WALL_Y - L.BAY_W)))
    return L.SHOULDER + 0.06 + (L.CROWN - L.SHOULDER - 0.06) * math.sqrt(max(0.0, 1 - (1 - t) ** 2))


def strip_nave(y):
    t = min(1.0, max(0.0, (y - L.NAVE_Y) / (0.0 - L.NAVE_Y)))
    return L.SHOULDER + 0.06 + (L.CROWN - L.SHOULDER - 0.06) * math.sqrt(max(0.0, 1 - t * t))


def top_bay(y):
    """Soffit the central bay presents along this pier face."""
    yb = y + YB
    if yb < -L.ARCH_IN:
        return strip_nave(yb)
    if yb > L.BAY_W + L.ARCH_IN:
        return strip_out(yb)
    if yb < L.ARCH_IN or yb > L.BAY_W - L.ARCH_IN:
        return L.SHOULDER + 0.06
    return L.vault_z(L.BAY_L - L.ARCH_IN, yb)


def top_end(y):
    """Soffit of the end compartment along the other face: its pier strip ends level."""
    return D.CROWN


def arch_z(y, r):
    return SPRING + math.sqrt(max(0.0, r * r - y * y))


def face(gold, band, x, facing, y0, y1, top):
    n = 96
    for k in range(n):
        ya, yb = y0 + (y1 - y0) * k / n, y0 + (y1 - y0) * (k + 1) / n
        za = arch_z(ya, R + BAND) if abs(ya) < R + BAND else SPRING
        zb = arch_z(yb, R + BAND) if abs(yb) < R + BAND else SPRING
        ta, tb = top(ya), top(yb)
        if ta - za < 0.005 and tb - zb < 0.005:
            continue
        m = max(1, round(max(ta - za, tb - zb) / 0.5))
        for j in range(m):
            f0, f1 = j / m, (j + 1) / m
            q = [(x, ya, za + (ta - za) * f0), (x, yb, zb + (tb - zb) * f0), (x, yb, zb + (tb - zb) * f1), (x, ya, za + (ta - za) * f1)]
            gold.face(q, [(p[1] / 5.9, p[2] / 5.9) for p in q], facing)
    n = 56                              # archivolt band round the opening
    arc = math.pi * R
    for k in range(n):
        a0, a1 = math.pi * k / n, math.pi * (k + 1) / n
        q = []
        for a, r in ((a0, R), (a1, R), (a1, R + BAND), (a0, R + BAND)):
            q.append((x, r * math.cos(a), SPRING + r * math.sin(a)))
        u0, u1 = a0 * R / max(13.7, arc), a1 * R / max(13.7, arc)
        band.face(q, [(u0, 0.27 / 1.5), (u1, 0.27 / 1.5), (u1, 0.0), (u0, 0.0)], facing)


def build():
    gold_m = B.pbr('EndGold', B.OWNTEX)
    band_m = B.pbr('EndArchBand', B.OWNTEX, 'EXTEND')
    bar = B.MeshB('Passage_Barrel', gold_m, math.radians(50))
    bw = 0.75                            # band along each springing, as over the bay's middle strip
    a_b = bw / R                         # angle the band covers

    def pt(u, a):
        return (LEN * u, R * math.cos(a), SPRING + R * math.sin(a) + 0.010 * B.vnoise(LEN * u * 1.1 + 3.0, a * 2.0))
    hc = a_b / 2                         # half angle of the band along the crown
    for a0, a1 in ((a_b, math.pi / 2 - hc), (math.pi / 2 + hc, math.pi - a_b)):
        bar.sheet(lambda u, v, a0=a0, a1=a1: pt(u, a0 + (a1 - a0) * v), 20, 18,
                  lambda u, v, a0=a0, a1=a1: (LEN * u / 5.9, R * (a0 + (a1 - a0) * v) / 5.9), -Z)
    bar.build()
    bb = B.MeshB('Passage_BarrelBands', band_m, math.radians(50))
    for a0, a1 in ((0.0, a_b), (math.pi, math.pi - a_b), (math.pi / 2 - hc, math.pi / 2 + hc)):
        bb.sheet(lambda u, v, a0=a0, a1=a1: pt(v, a0 + (a1 - a0) * u), 6, 20,
                 lambda u, v: (v * LEN / (13.7 * bw / 0.96), (0.27 + 0.96 * u) / 1.5), -Z)
    bb.build()
    gold = B.MeshB('Passage_Faces', gold_m)
    band = B.MeshB('Passage_ArchBands', band_m, math.radians(40))
    face(gold, band, 0.0, -X, L.NAVE_Y - YB, L.WALL_Y - YB, top_bay)                       # toward the central bay
    face(gold, band, LEN, X, D.AXIS_Y0 - D.ARCH_IN - AXIS_Y0, D.AXIS_Y0 + D.Y_WALL - AXIS_Y0, top_end)   # toward the end compartment
    gold.build(); band.build()


def preview():
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.exposure = 0.4
    w = bpy.data.worlds.new('World'); w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.30, 0.38, 0.52, 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = 0.08
    sc.world = w
    for name, loc, e in (('A', (-5.0, 0.5, 3.0), 2500.0), ('B', (LEN / 2, 0, 2.0), 700.0), ('C', (LEN + 5.0, 1.0, 3.0), 2500.0)):
        d = bpy.data.lights.new(name, 'POINT'); d.energy = e; d.color = (1.0, 0.80, 0.58); d.shadow_soft_size = 0.5
        o = bpy.data.objects.new(name, d); o.location = loc; sc.collection.objects.link(o)
    sc.render.resolution_x, sc.render.resolution_y = 1600, 1000
    sc.render.image_settings.file_format = 'JPEG'
    cams = {'P1_from_the_central_bay': ((-7.5, -1.2, 1.7), (0.0, 0.3, 9.6), 20),
            'P2_inside_the_passage': ((0.6, -0.8, 1.7), (LEN, 0.4, 9.2), 16),
            'P3_from_the_end_compartment': ((LEN + 7.5, 1.5, 1.7), (LEN, 0.5, 9.8), 20)}
    for name, (loc, tgt, lens) in cams.items():
        cd = bpy.data.cameras.new(name); cd.lens = lens; cd.clip_start = 0.05; cd.clip_end = 80
        co = bpy.data.objects.new(name, cd); co.location = loc
        co.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        sc.collection.objects.link(co); sc.camera = co
        sc.render.filepath = os.path.join(B.ROOT, 'Preview', name + '.jpg')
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
path = os.path.join(B.ROOT, 'AislePierPassage.glb')
bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_apply=True, export_cameras=False,
                          export_lights=False, export_yup=True, export_tangents=False, export_image_format='AUTO',
                          export_vertex_color='ACTIVE', export_all_vertex_colors=False)
print('TRIS', tris, 'EXT', ext, 'MB', round(os.path.getsize(path) / 1e6, 1), flush=True)
json.dump({'triangles': tris, 'extents_local': ext, 'objects': {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in E}},
          open(os.path.join(B.ROOT, 'passage_report.json'), 'w'), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(B.ROOT, 'AislePierPassage.blend'))
if '--render' in sys.argv:
    preview()

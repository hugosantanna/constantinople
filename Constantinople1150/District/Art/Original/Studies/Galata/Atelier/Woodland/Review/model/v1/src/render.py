"""Proof renders from the master. Changes are in memory only. args: view[,view] [width] [samples] [outdir]"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import *; import bpy, scene, time
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; W = int(a[1]) if len(a) > 1 else 960; SPP = int(a[2]) if len(a) > 2 else 32; OUT = Path(a[3]).resolve() if len(a) > 3 else ROOT / 'renders'; OUT.mkdir(exist_ok=True)
SC = bpy.context.scene; TREES = [o for c in bpy.data.collections['30_TREES'].children for o in c.objects]; sun = bpy.data.objects['STAGING_Sun']; bg = next(n for n in SC.world.node_tree.nodes if n.type == 'BACKGROUND')
def light(el, az, e=5.2, sky=.13, ex=.35): sun.rotation_euler = (math.radians(90 - el), 0, math.radians(180 - az)); sun.data.energy = e; bg.inputs[1].default_value = sky; SC['ex'] = ex
def stand(P, d, near=26, mid=75, far=230, allv=False):
    """Only stands that can reach this view, each at a distance LOD."""
    n = [0, 0, 0]
    for o in TREES:
        v = Vector(o.location) - P; r = v.length; ahead = v.dot(d); vis = allv or (r < far and (ahead > -9 or r < 24)); o.hide_render = not vis
        if vis: l = 0 if r < near else 1 if r < mid else 2; o.data = bpy.data.meshes[f"{o['prototype']}_LOD{l}"]; n[l] += 1
    print('VISIBLE by LOD', n, flush=True)
def extra(kind, name, scale=None, clip=None): c = bpy.data.cameras.new(name); c.type = kind; o = bpy.data.objects.new(name, c); SC.collection.objects.link(o); c.clip_end = 2000; c.ortho_scale = scale or 10; return o
VIEWS = {'01_Saddle_ShadedBend': ('CAM_Saddle_ShadedBend_S471', 1.5), '02_Saddle_FirstRoof': ('CAM_Saddle_FirstRoof_S493', 1.5), '03_Saddle_PackFork': ('CAM_Saddle_PackFork_S501', 1.5), '04_Saddle_Arrival': ('CAM_Saddle_Arrival_S522', 1.5), '05_Walker_Bank': ('CAM_Walker_Bank_S476', 1.5), '06_Walker_Footpath': ('CAM_Walker_Footpath_Hornbeam', 1.5), '07_Walker_FigPath': ('CAM_Walker_FigPath', 1.5), '08_Ride_S118': ('CAM_Saddle_Ride_S118', 1.5), '09_Ride_S318': ('CAM_Saddle_Ride_S318', 1.5), '10_Detail_RootBankFern': ('CAM_Detail_RootBankFern', 1.5), '15_Saddle_Verge': ('CAM_Saddle_Verge_S488', 1.5), '16_Low_Verge': ('CAM_Low_Verge_S488', 1.5), '17_Wear_CrownAndRuts': ('CAM_Wear_CrownAndRuts', 1.5), '11_Oblique_BendAndFarm': ('CAM_Oblique_BendAndFarm', 1.5)}
LIGHT = {'11': (48, 225, 5, .16, .1), '06': (48, 200, 7, .34, 1.0), '08': (48, 235, 7, .34, 1.0), '09': (48, 235, 7, .34, 1.0)}
ALL = list(VIEWS) + ['13_W05_Plan_Ortho', '12_W03_Section_Ortho', '14_Prototype_Shelf']   # the section cuts meshes in memory, so it follows the site views
for name in ALL if a[0] == 'all' else [n for n in ALL if n[:2] in a[0].split(',')]:
    t = time.time(); light(*LIGHT.get(name[:2], (46, 232, 7, .34, 1.0))); tmp = []; und = bpy.data.collections['40_UNDERSTORY']; und.hide_render = False
    if name in VIEWS:
        cam = bpy.data.objects[VIEWS[name][0]]; h = round(W / VIEWS[name][1]); d = cam.matrix_world.to_quaternion() @ Vector((0, 0, -1)); ob = name[:2] == '11'; stand(cam.location, d, 30 if not ob else 0, 80 if not ob else 170, 230 if not ob else 330)
    elif name[:2] == '12':   # matched to sheet W03: same station, scale range and direction
        c = route_xy(np.array([480.0485]))[0]; r = route_xy(np.array([480.0485]), np.array([1.]))[0] - c; f = np.array([-r[1], r[0]]); z0 = float(route_z(np.array([480.0485]), np.array([0.]))[0])
        cam = extra('ORTHO', 'TMP_W03', 22.2); cam.location = (*(c - r * .33 - f * 25), z0 + 6.2); cam.rotation_euler = Vector((*f, 0)).to_track_quat('-Z', 'Y').to_euler(); h = round(W * 1194 / 1776)
        for o in TREES: k = o['schedule_id'] in ('O001', 'H001', 'C001', 'C002'); o.hide_render = not k; o.data = bpy.data.meshes[f"{o['prototype']}_LOD0"]
        import bmesh   # in-memory cut: retain only the ground, bank and floor plants 0 to 12 m beyond the section
        for o in [bpy.data.objects['TERRAIN_Woodland_Finished'], *bpy.data.collections['20_STONE_BANK'].objects, *bpy.data.collections['40_UNDERSTORY'].objects]:
            bm = bmesh.new(); bm.from_mesh(o.data)
            if bm.faces and o.name.startswith('TERRAIN'): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(*c, 0), plane_no=(*f, 0))
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if not -.001 <= (v.co.x - c[0]) * f[0] + (v.co.y - c[1]) * f[1] <= 12], context='VERTS'); bm.to_mesh(o.data); bm.free()
        D = np.linspace(-11.6, 11, 160); P = c + r * D[:, None] - f * 2.2; Z = finish_z(np.full(160, 480.0485), D)
        def panel(n, V, F, col, em):
            me = bpy.data.meshes.new(n); me.from_pydata(V, [], F); mt = bpy.data.materials.new('STAGING_' + n); mt.use_nodes = True; q = mt.node_tree.nodes['Principled BSDF']; q.inputs['Base Color'].default_value = (*(col if not em else (0, 0, 0)), 1); q.inputs['Emission Color'].default_value = (*col, 1); q.inputs['Emission Strength'].default_value = em; me.materials.append(mt); o = bpy.data.objects.new('TMP_' + n, me); SC.collection.objects.link(o); tmp.append(o); return o
        panel('Cut', [(*p, z) for p, z in zip(P, Z)] + [(*p, z0 - 2.5) for p in P], [(i, i + 1, 161 + i, 160 + i) for i in range(159)], (.40, .28, .16), .55); e = c + f * 13; o = panel('Paper', [(*(e - r * 40), z0 - 20), (*(e + r * 40), z0 - 20), (*(e + r * 40), z0 + 40), (*(e - r * 40), z0 + 40)], [(0, 1, 2, 3)], (.86, .83, .72), 1.); o.visible_shadow = False; o.visible_diffuse = False
        bpy.data.collections['95_STAGING_not_for_export'].hide_render = True; key = bpy.data.lights.new('TMP_Key', 'SUN'); key.energy = 5; key.angle = .05; o = bpy.data.objects.new('TMP_Key', key); SC.collection.objects.link(o); o.rotation_euler = Vector((*(f * .75 + r * .35), -.62)).to_track_quat('-Z', 'Y').to_euler(); tmp.append(o); bg.inputs[1].default_value = .3; SC['ex'] = .5
    elif name[:2] == '13':
        cam = extra('ORTHO', 'TMP_W05', 188); cam.location = (16, 17, 180); h = round(W * 1090 / 1266); light(52, 330, 5, .3, .35); und.hide_render = True
        for o in TREES: v = o.location; o.hide_render = abs(v.x - 16) > 105 or abs(v.y - 17) > 92; o.data = bpy.data.meshes[f"{o['prototype']}_LOD1"]
    else:
        lib = bpy.data.collections['99_PROTOTYPES']; lib.hide_render = False; L = [o for o in lib.objects]; h = round(W * .56); x0 = min(o.location.x for o in L if 'OAK_Vet' in o.name) - 9; x1 = max(o.location.x for o in L if 'FIG_Up' in o.name) + 4
        for o in TREES: o.hide_render = True
        und.hide_render = True; i = 0; row = [0, 0, 0]
        for o in L:
            if o.name.endswith('_LOD0'):
                r = 7.4 if 'OAK' in o.name else 6.9 if 'HORN' in o.name else 3.2 if 'STOOL' in o.name else 3; k = 0 if 'OAK' in o.name else 1 if 'HORN' in o.name else 2; row[k] += r; o.location = (row[k] + (8 if k == 2 else 0), 1000 + (0, 20, -19)[k] * 1., (0, 5, -1)[k] * 0); row[k] += r
            else: o.hide_render = True
        me = bpy.data.meshes.new('floor'); me.from_pydata([(-300, 700, 0), (400, 700, 0), (400, 1400, 0), (-300, 1400, 0)], [], [(0, 1, 2, 3)]); mt = bpy.data.materials.new('STAGING_Floor'); mt.use_nodes = True; mt.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.34, .29, .21, 1); me.materials.append(mt); o = bpy.data.objects.new('TMP_Floor', me); SC.collection.objects.link(o); tmp.append(o); cam = extra('PERSP', 'TMP_Shelf'); cam.data.angle = math.radians(48.5); cam.location = (row[0] / 2, 1000 - 104, 30); cam.rotation_euler = (Vector((row[0] / 2, 1001, 5.5)) - cam.location).to_track_quat('-Z', 'Y').to_euler(); light(42, 215, 5, .2, .3)
    SC.camera = cam; scene.settings(SC, W, h, SPP); SC.view_settings.exposure = SC['ex']; SC.render.filepath = str(OUT / (name + '.png')); bpy.ops.render.render(write_still=True); print(f'RENDER {name} {W}x{h} {SPP}spp {time.time() - t:.0f}s', flush=True)
    for o in tmp: bpy.data.objects.remove(o)
    bpy.data.collections['95_STAGING_not_for_export'].hide_render = False

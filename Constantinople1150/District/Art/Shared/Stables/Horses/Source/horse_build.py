"""blender -b --factory-startup -t 2 -P Source/horse_build.py -- master   writes Horse.blend, Horse-Manifest.json
blender -b --factory-startup -t 2 -P Source/horse_build.py -- game     writes Horse-Game.blend, Horse-Game-Manifest.json
Both come from the same sculpt, pivots, part names and colour functions. Seeds are fixed."""
import bpy, bmesh, sys, os, json, time
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.dirname(HERE); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import horse_field as hf, horse_parts as hp
T0 = time.time(); log = lambda *a: print(f'[{time.time()-T0:6.1f}s]', *a, flush=True)
MODE = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'master'; assert MODE in ('master', 'game')
GAME = MODE == 'game'; hp.LOD.update(hp.GAME if GAME else hp.MASTER); NAME = 'Horse-Game' if GAME else 'Horse'
TRIS = dict(head=18300, barrel=21700, legs=10000, hooves=5000) if GAME else dict(head=42000, barrel=62000, legs=26000, hooves=9000)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = 1
sc.render.threads_mode = 'FIXED'; sc.render.threads = 2

def arrays(me):
    V = np.empty(len(me.vertices)*3); me.vertices.foreach_get('co', V); return V.reshape(-1, 3)

# ---------------------------------------------------------------- continuous skin
V, Q = hf.polygonise(1.0); log('nets', len(V))
hm = ((V[:, 1:] - np.array([1.10, 1.50])) @ hf.NA > -.03) | (V[:, 1] > 1.13)
reg = np.where(hm, 0, np.where(V[:, 2] < .108, 3, np.where((V[:, 2] < .78), 2, 1)))
fr = reg[Q].min(1)                                          # face region
# sub-millimetre jitter on the barrel makes the collapse spread vertices evenly (coat colour lives on vertices);
# the exact surface is restored by projection below
VJ = V.copy(); b = reg == 1; VJ[b] += np.random.default_rng(3).normal(0, .0009, (b.sum(), 3)); b = reg == 2; VJ[b] += np.random.default_rng(4).normal(0, .00025, (b.sum(), 3))
def piece(F, target, name):
    """decimate one region; its open boundary is protected so the weld stays exact"""
    ids, inv = np.unique(F, return_inverse=True); me = bpy.data.meshes.new(name); me.from_pydata(VJ[ids].tolist(), [], inv.reshape(F.shape).tolist())
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); bpy.context.view_layer.objects.active = o
    bm = bmesh.new(); bm.from_mesh(me); free = [v.index for v in bm.verts if not v.is_boundary]; bm.free()
    g = o.vertex_groups.new(name='k'); g.add(free, 1, 'REPLACE')
    m = o.modifiers.new('d', 'DECIMATE'); m.vertex_group = 'k'; m.vertex_group_factor = 1000.; m.use_symmetry = name == 'head'; m.symmetry_axis = 'X'; m.ratio = target/(2*len(F))
    with bpy.context.temp_override(object=o, active_object=o): bpy.ops.object.modifier_apply(modifier='d')
    P = arrays(o.data); f = [tuple(p.vertices) for p in o.data.polygons]; log(name, 2*len(F), '->', len(f)); bpy.data.objects.remove(o); return P, f
PP, FF, n0 = [], [], 0
for i, nm in enumerate(('head', 'barrel', 'legs', 'hooves')):
    p, f = piece(Q[fr == i], TRIS[nm], nm); PP.append(p); FF += [tuple(j + n0 for j in q) for q in f]; n0 += len(p)
me = bpy.data.meshes.new('skin'); me.from_pydata(np.vstack(PP).tolist(), [], FF)
bm = bmesh.new(); bm.from_mesh(me); log('open after join', sum(e.is_boundary for e in bm.edges)); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5)
bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-4); bmesh.ops.triangulate(bm, faces=bm.faces)
# open the few pinched edges left in the lip, nostril and lid creases and close them cleanly
for it in range(16):
    pin = {v for e in bm.edges if len(e.link_faces) != 2 for v in e.verts} | {v for v in bm.verts if not v.is_manifold}
    if not pin: break
    if it > 1: pin |= {e.other_vert(v) for v in list(pin) for e in v.link_edges}      # widen the patch if a corner is stubborn
    log('pinched vertices', len(pin)); bmesh.ops.delete(bm, geom=list(pin), context='VERTS')
    bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
# relax tangentially, then return every vertex to the exact sculpted surface
bm.verts.index_update()
P = np.array([v.co[:] for v in bm.verts]); E = np.array([[e.verts[0].index, e.verts[1].index] for e in bm.edges])
deg = np.bincount(E.ravel(), minlength=len(P)).astype(float)
A = P.copy(); A[:, 0] = np.abs(A[:, 0]); fine = np.minimum(np.linalg.norm(A - hf.EYE_C, axis=1) - .045, hf.seg_dist(A, hf.NOSP)[0] - .025)
fine = np.minimum(fine, hf.seg_dist(A, hf.MOUTH)[0] - .012); k = np.maximum(.5*hf.sstep(0, .02, fine), .12)*(P[:, 2] > .006)
for it in range(4):
    S = np.zeros_like(P); np.add.at(S, E[:, 0], P[E[:, 1]]); np.add.at(S, E[:, 1], P[E[:, 0]])
    P = P + (S/deg[:, None] - P)*k[:, None]; P = hf.project(P, 2 if it < 3 else 4)
P[:, 2] = np.maximum(P[:, 2], 0)
for v, p in zip(bm.verts, P): v.co = p
bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.normal_update()
NONMAN = sum(not e.is_manifold for e in bm.edges); log('skin tris', len(bm.faces), 'verts', len(bm.verts), 'non-manifold edges', NONMAN, 'residual mm p99.9/max', np.percentile(np.abs(hf.field(P)), 99.9)*1e3, np.abs(hf.field(P)).max()*1e3)
[log('  edge', np.round(e.verts[0].co, 3), len(e.link_faces)) for e in [e for e in bm.edges if not e.is_manifold][:12]]
REST_P = P; REST_N = np.array([v.normal[:] for v in bm.verts]); REST_F = [tuple(v.index for v in f.verts) for f in bm.faces]
bm.free(); bpy.data.meshes.remove(me)
bvh = BVHTree.FromPolygons(REST_P.tolist(), REST_F)
def near(p):
    c, n, i, d = bvh.find_nearest(Vector(p)); return np.array(c), np.array(n)
def ray(g, y, z):
    c, n, i, d = bvh.ray_cast(Vector((g*.6, y, z)), Vector((-g, 0, 0))); return np.array(c)
def topz(x, y):
    c, n, i, d = bvh.ray_cast(Vector((x, y, 2.4)), Vector((0, 0, -1))); return c.z

# ---------------------------------------------------------------- objects
def material(name, rgb, rough, metal=0., coatw=0., sheen=0., spec=.5):
    m = bpy.data.materials.new(name); m.use_nodes = True; m.diffuse_color = (*map(float, rgb), 1); m.roughness = rough; m.metallic = metal
    b = m.node_tree.nodes['Principled BSDF']; a = m.node_tree.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; a.location = (-300, 200)
    m.node_tree.links.new(a.outputs['Color'], b.inputs['Base Color'])
    for k, v in (('Roughness', rough), ('Metallic', metal), ('Coat Weight', coatw), ('Coat Roughness', .04), ('Sheen Weight', sheen), ('Sheen Roughness', .45), ('Specular IOR Level', spec)): b.inputs[k].default_value = v
    return m
STAT = {}
def mesh_ob(name, V, F, C, mats, col, root, smooth=0, slots=None, group=None):
    me = bpy.data.meshes.new(name); me.from_pydata(np.asarray(V).tolist(), [], F); a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    a.data.foreach_set('color', np.c_[C, np.ones(len(C))].astype(np.float32).ravel()); me.color_attributes.active_color = a; me.color_attributes.render_color_index = 0
    for m in mats: me.materials.append(m)
    if slots is not None: me.polygons.foreach_set('material_index', np.asarray(slots, np.int32))
    if me.validate(verbose=True): log('WARNING invalid geometry corrected in', name)
    me.shade_smooth()
    if smooth: me.set_sharp_from_angle(angle=np.radians(smooth))
    o = bpy.data.objects.new(name, me); col.objects.link(o); o.parent = root
    if group: o.vertex_groups.new(name=group).add(list(range(len(V))), 1, 'REPLACE')
    STAT[name] = sum(len(p.vertices) - 2 for p in me.polygons); return o

def groups(o, P):
    x, y, z = P.T; ss = hf.sstep; _, s, h = hp.to_head(P); t = (P[:, 1:] - hf.NO) @ hf.NA
    head = ss(.42, .56, t)*ss(1.02, 1.12, y); mouth_h = np.interp(s, [.2, .452, .52, .58], [-.10, -.050, -.045, -.012])
    fz = 1 - ss(.80, 1.0, z); fo = ss(.30, .44, y)*fz; hi = (1 - ss(-.46, -.30, y))*fz; L = x < 0; nk = ss(.02, .40, t)
    W = {'head': head, 'jaw': head*ss(.0, .012, mouth_h - h)*ss(.10, .24, s), 'neck': nk*(1 - head), 'barrel': np.clip(1 - nk - fo - hi, 0, 1)}
    for nm, m in (('leg_fore', fo), ('leg_hind', hi)):
        for sd, k in (('L', L), ('R', ~L)): W[f'{nm}_{sd}'] = m*k
    for n, w in W.items():
        g = o.vertex_groups.new(name=n); w = np.round(w, 2)
        for val in np.unique(w[w > 0]): g.add(np.nonzero(w == val)[0].tolist(), float(val), 'REPLACE')

MAN = {}
def build(kind, xoff, sd):
    col = bpy.data.collections.new(kind); sc.collection.children.link(col); N = kind + '_'
    root = bpy.data.objects.new(N + 'Root', None); root.empty_display_size = .3; root.location = (xoff, 0, 0); col.objects.link(root)
    C, hoof = hp.coat(REST_P, REST_N, kind); avg = C[hoof < .5].mean(0); havg = C[hoof >= .5].mean(0)
    M = {'coat': material(f'M_{kind}_Coat', avg, .60, sheen=.10, spec=.30), 'hoof': material(f'M_{kind}_Hoof', havg, .5), 'hair': material(f'M_{kind}_Hair', hp.HAIR[kind]['mid'], .50, spec=.35),
         'eye': material(f'M_{kind}_Eye_Wet', hp.lin(30, 19, 14), .05, coatw=.7), 'lash': material(f'M_{kind}_Lash', hp.lin(26, 21, 20) if kind == 'Bay' else hp.lin(80, 76, 75), .5),
         'leather': material(f'M_{kind}_Halter_Leather', hp.LEATHER, .5), 'thread': material(f'M_{kind}_Halter_Linen', hp.lin(186, 160, 118), .8), 'gilt': material(f'M_{kind}_Halter_Gilt', hp.GILT, .3, metal=1.)}
    slots = [int(sum(hoof[i] for i in f) > 1.5) for f in REST_F]; ps = lambda V, **k: hp.pose(V, kind, **k)
    groups(mesh_ob(N + 'Body', ps(REST_P), REST_F, C, [M['coat'], M['hoof']], col, root, 0, slots), REST_P)
    def add(nm, part, mat, smooth=0, group=None, tail=False):
        V, F, c = part; mesh_ob(N + nm, ps(V, legs=False, tail=tail), F, c, [M[mat]], col, root, smooth, group=group)
    for g, sfx in ((-1, 'L'), (1, 'R')):
        add('Ear_' + sfx, hp.ear(kind, g), 'coat', group='ear_' + sfx)
        add('Eye_' + sfx, hp.eye(kind, g), 'eye', group='eye_' + sfx)
        add('Lashes_' + sfx, hp.lashes(kind, g), 'lash', group='eye_' + sfx)
    add('Mane', hp.mane(kind, topz, near, sd), 'hair', group='mane'); add('Forelock', hp.forelock(kind, near, topz, sd), 'hair', group='forelock')
    add('Tail', hp.tail(kind, sd), 'hair', group='tail', tail=True); add('Whiskers', hp.whiskers(kind, near), 'lash', group='head')
    V, F, c = hp.feathers(kind, near); mesh_ob(N + 'Fetlock_Hair', ps(V), F, c, [M['hair']], col, root)
    a, b, c = hp.halter(near, ray)
    add('Halter_Leather', a, 'leather', 50, 'tack'); add('Halter_Stitching', b, 'thread', 0, 'tack'); add('Halter_Gilt', c, 'gilt', 50, 'tack')
    piv = {'withers': (0, .40, 1.533), 'neck_base': (0, .60, 1.36), 'poll': (0, 1.14, 1.85), 'ear_root_L': hp.EAR_B*[-1, 1, 1], 'ear_root_R': hp.EAR_B, 'eye_centre_L': hf.EYE_C*[-1, 1, 1], 'eye_centre_R': hf.EYE_C,
           'jaw_hinge': hf.H3(0, .10, -.06), 'tail_dock': (0, -.745, 1.462), 'tail_mid': (0, -.938, .85)}
    res = {}
    for n, p in piv.items():
        q = ps(np.array([p], float), legs=False, tail=n.startswith('tail'))[0]; e = bpy.data.objects.new(f'{kind}_Pivot_{n}', None); e.empty_display_type = 'ARROWS'; e.empty_display_size = .05
        e.location = q; e.parent = root; col.objects.link(e); res[n] = [round(float(v), 4) for v in q]
    parts = {k: v for k, v in STAT.items() if k.startswith(N)}; pts = np.concatenate([arrays(o.data) for o in col.objects if o.type == 'MESH'])
    MAN[kind] = dict(root_world_offset_m=[xoff, 0, 0], triangles=parts, triangles_total=sum(parts.values()), pivots_local_m=res, bounds_local_m=[pts.min(0).round(4).tolist(), pts.max(0).round(4).tolist()],
        materials_linear_rgb={m.name: [round(v, 4) for v in m.diffuse_color[:3]] for m in M.values()}, skin_nonmanifold_edges=NONMAN)
    log(kind, sum(parts.values()), 'tris', parts)
build('Bay', 0., 11); build('Grey', 2.0, 29)
json.dump(MAN, open(os.path.join(OUT, NAME + '-Manifest.json'), 'w'), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, NAME + '.blend'), compress=True); log('saved')

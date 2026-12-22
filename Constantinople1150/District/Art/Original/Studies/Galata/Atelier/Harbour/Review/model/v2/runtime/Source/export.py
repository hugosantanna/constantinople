"""Write the frozen harbour master as Regia meshes, textures and world.json. Reads the master, never saves it.

blender --background --factory-startup --disable-autoexec Galata_Harbour_v2.blend --threads 2 --python-exit-code 1 --python runtime/Source/export.py

Frame. Blender X quay, Y inland, Z above sea. The game reflects Y once. A mesh vertex is written as (x,-y,z) about its pivot, and
the triangle order stays as it is in Blender, so cross(b-a, c-a) points against the normal, as Regia expects.
"""
import bpy, json, math, os, re, struct, sys, zlib, hashlib, collections
import numpy as np
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.dirname(HERE); MODEL = os.path.dirname(OUT)
sys.path.insert(0, HERE)
from frame import game, YAW, FROZEN
P = 'GT_P_'; SCENE = os.path.join(OUT, 'Scene'); TEX = os.path.join(OUT, 'Textures')
for d in (SCENE, TEX):
    os.makedirs(d, exist_ok=True)
    for f in os.listdir(d):
        if f.startswith(P) or f == 'world.json': os.remove(os.path.join(d, f))
digest = lambda p: hashlib.file_digest(open(p, 'rb'), 'sha256').hexdigest()
MASTER = bpy.data.filepath
assert digest(MASTER) == FROZEN, 'The master is not the frozen file'
bpy.context.view_layer.update()

VERTEX = np.dtype([('pos', '<3f4'), ('normal', '<3f4'), ('uv', '<2f4'), ('detail', '<2f4'), ('rgba', '4u1')]); assert VERTEX.itemsize == 44
FLIP = np.diag([1., -1., 1.])
stats = collections.Counter(); meshes = {}; actors = []; sources = {}
FOLIAGE = {'Leaf'}
finish = lambda m: P + m.name.removeprefix('HB_')

CACHE = {}
def corners(me):
    """Triangles of one Blender mesh with corner normals, UV and tint."""
    if me.name in CACHE: return CACHE[me.name]
    me.calc_loop_triangles(); n = len(me.loop_triangles); g = lambda c, a, k, t: (lambda b: (c.foreach_get(a, b), b.reshape(-1, k))[1])(np.empty(len(c) * k, t))
    lo = g(me.loop_triangles, 'loops', 3, np.int32); mi = g(me.loop_triangles, 'material_index', 1, np.int32)[:, 0]; assert n
    co = g(me.vertices, 'co', 3, np.float32).astype(float); vi = g(me.loops, 'vertex_index', 1, np.int32)[:, 0]
    r = dict(p=co[vi][lo], mi=mi, mats=[finish(m) for m in me.materials], metres=[float(m['uv_metres_per_repeat']) for m in me.materials])
    if me.uv_layers:
        r['n'] = g(me.corner_normals, 'vector', 3, np.float32).astype(float)[lo]; r['uv'] = g(me.uv_layers['UVMap'].data, 'uv', 2, np.float32)[lo]
        r['c'] = g(me.color_attributes['Tint'].data, 'color', 4, np.float32)[lo][..., :3]        # linear multiplier
    CACHE[me.name] = r; return r

class Piece:
    def __init__(s, name, proxy=False, **k): s.name = P + name; s.proxy = proxy; s.k = k; s.parts = []; s.src = []
    def add(s, me, rel, src):
        """rel: Blender matrix from the mesh to the pivot of this piece."""
        q = corners(me); M = np.array(rel); L = M[:3, :3]; p = (q['p'] @ L.T + M[:3, 3]) @ FLIP; order = [0, 1, 2] if np.linalg.det(L) > 0 else [2, 1, 0]
        if s.proxy:
            nn = -np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); nn /= np.maximum(np.linalg.norm(nn, axis=1), 1e-20)[:, None]
            s.parts.append((P + 'Collision', p[:, order], np.repeat(nn[:, None], 3, 1), np.zeros((len(p), 3, 2)), np.zeros((len(p), 3, 2)), np.ones((len(p), 3, 3))))
        else:
            n = q['n'] @ np.linalg.inv(L) @ FLIP; n /= np.linalg.norm(n, axis=2)[..., None]; uv = q['uv'] * [1., -1.]
            for i, m in enumerate(q['mats']):
                t = q['mi'] == i
                if t.any(): s.parts.append((m, p[t][:, order], n[t][:, order], uv[t][:, order], uv[t][:, order] * q['metres'][i], q['c'][t][:, order]))
        s.src.append(src)
    def save(s):
        mats = sorted({q[0] for q in s.parts}); VV = []; FF = []; base = 0
        for i, m in enumerate(mats):
            p, n, uv, de, c = (np.concatenate([q[j] for q in s.parts if q[0] == m]) for j in range(1, 6))
            cr = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); ar = np.linalg.norm(cr, axis=1); ok = ar > 1e-8      # Regia's own limit
            stats['below_regia_area_limit'] += int((~ok).sum()); p, n, uv, de, c, cr, ar = (a[ok] for a in (p, n, uv, de, c, cr, ar)); face = -cr / ar[:, None]
            fold = (np.einsum('ij,ikj->ik', face, n) < .015).any(1); stats['folded_corner_normals_reset'] += int(fold.sum()); n[fold] = face[fold][:, None]
            v = np.zeros(len(p) * 3, VERTEX); v['pos'] = p.reshape(-1, 3); v['normal'] = n.reshape(-1, 3); v['uv'] = uv.reshape(-1, 2); v['detail'] = de.reshape(-1, 2)
            # Unreal's mesh builder encodes these colours as sRGB and the shader reads the bytes unchanged. Store the inverse, so the shader receives the tint itself.
            c = np.clip(c.reshape(-1, 3), 0, 1); c = np.where(c > .04045, ((c + .055) / 1.055) ** 2.4, c / 12.92); v['rgba'][:, :3] = np.rint(c * 255); v['rgba'][:, 3] = 255
            for k in ('pos', 'normal', 'uv', 'detail'): v[k] += 0.                                                            # no negative zero
            raw = v.view(np.dtype((np.void, 44))); u, first, inv = np.unique(raw, return_index=True, return_inverse=True); inv = inv.reshape(-1)
            keep = np.argsort(first); rank = np.empty(len(u), int); rank[keep] = np.arange(len(u))                               # source order, good for the vertex cache
            VV.append(v[first[keep]]); f = np.empty((len(p), 4), '<i4'); f[:, :3] = rank[inv].reshape(-1, 3) + base; f[:, 3] = i; FF.append(f); base += len(u)
        V = np.concatenate(VV); F = np.concatenate(FF); T = len(F)
        meta = dict(materials=mats, nanite=bool(not s.proxy and T >= 64), collision=bool(s.proxy or s.k.get('solid')), proxy=s.proxy, cast=bool(not s.proxy and s.k.get('cast', True)),
                    df=bool(not s.proxy and s.k.get('df', False)), triangles=T, bbox=[np.round(V['pos'].min(0).astype(float), 4).tolist(), np.round(V['pos'].max(0).astype(float), 4).tolist()])
        data = struct.pack('<4i', 115023, len(V), T, len(mats)) + V.tobytes() + F.tobytes()
        meta['hash'] = hashlib.sha256(json.dumps(meta, sort_keys=True).encode() + data).hexdigest()
        assert s.name.isascii() and len(s.name) < 55 and s.name not in meshes; open(os.path.join(SCENE, s.name + '.regia'), 'wb').write(data); meshes[s.name] = meta; sources[s.name] = sorted(set(s.src)); return s.name

def actor(name, M, cull=0.):
    l, q, sc = M.decompose(); yaw = (YAW - math.degrees(q.to_euler('XYZ').z) + 180) % 360 - 180
    actors.append([name, *[round(float(v), 5) for v in (*game(l.x, l.y, l.z), yaw, *sc, cull)], True, ''])
def cull(me, scale=1.):
    d = max(me_dim[me.name]) * scale; return 0. if d >= 5 else float(max(35, round(110 * d)))

root = bpy.data.collections['HB_MASTER']; UCX = set(bpy.data.collections['HB_COLLISION'].all_objects); LOCAL = set(bpy.data.collections['HB_PropProxySources'].objects)
OB = sorted((o for o in root.all_objects if o.type == 'MESH' and o not in UCX), key=lambda o: o.name)
by = collections.defaultdict(list)
for o in OB: by[o.data.name].append(o)
me_dim = {n: np.ptp(np.array([v.co for v in L[0].data.vertices]), axis=0) for n, L in by.items()}
I4 = np.eye(4); inv = lambda M: np.linalg.inv(np.array(M)); ANCHOR = {o.name[3:-7]: o for o in root.all_objects if o.type == 'EMPTY' and re.fullmatch(r'HB_[A-Z]\d_Anchor', o.name)}; assert len(ANCHOR) == 14
from mathutils import Matrix
SITE = Matrix.Identity(4); pieces = {}
def into(name, o, pivot, **k):
    q = pieces.setdefault(name, [Piece(name, **k), pivot]); q[0].add(o.data, inv(q[1]) @ np.array(o.matrix_world), o.name); done.add(o.name)
done = set()
GROUND = dict(JoiningBank='Bank', QuayPaving='QuayPaving', Yards='Yards', Aprons='Yards', ShedFootings='Yards', Returns='Returns', MarketStair='MarketStair', StairDrains='MarketStair', PackLane='PackLane', WestAisle='WestAisle', Footpaths='Footpaths', SeaWall='SeaWall')
BERTH = dict(Deck='Berth', Piles='Berth', WallFenders='Berth', MooringLines='Berth', SlipStone='Slip', SlipTimber='Slip')
for o in OB:
    n = o.name; cn = o.users_collection[0].name; tilt = o.matrix_world.to_3x3().col[2].normalized().z < .99999; tw = o.get('turned_with')
    if cn[3:] in ANCHOR: into('House_' + cn[3:], o, ANCHOR[cn[3:]].matrix_world, df=True)
    elif n.startswith('HB_Ground_'):
        g = GROUND[n[10:]]; into('Ground_' + g, o, SITE, df=g != 'Bank', cast=g != 'Bank', solid=g in ('Bank', 'Returns', 'SeaWall'))
    elif n.startswith('HB_Berth_'): into(BERTH[n[9:]], o, SITE, df=True, solid=BERTH[n[9:]] == 'Slip')
    elif cn == 'HB_MovingLeaves': pass
    elif tilt: into('Leaning', o, SITE)
    elif n.startswith('HB_SilkRack'): into('SilkRacks', o, SITE)
    elif len(by[o.data.name]) == 1 and tw in ANCHOR and cn == 'HB_Props': into('Work_' + tw, o, ANCHOR[tw].matrix_world)
for name, (p, pivot) in pieces.items(): actor(p.save(), pivot)
for dn in sorted(by):                                     # everything else is shared and placed
    L = [o for o in by[dn] if o.name not in done]
    if not L: continue
    big = max(max(o.matrix_world.to_scale()) for o in L); boat = 'Boat_' in dn; leafy = dn.startswith('HB_Leaf'); tuft = dn == 'HB_Prop_WeedTuft'
    q = Piece(dn.removeprefix('HB_').replace('Prop_', ''), df=boat, cast=not tuft); q.add(L[0].data, I4, dn); nm = q.save(); far = 0. if boat or leafy else 40. if tuft else cull(L[0].data, big)
    for o in L: assert o.matrix_world.determinant() > 0; actor(nm, o.matrix_world, far); done.add(o.name)
assert done == {o.name for o in OB}

# Collision. The review hulls, baked into one hidden mesh for each place. The bank, edge returns, sea wall and slip also collide on their own surface, and the bank's 437 rough soil hulls are left out.
CP = {}; hulls = collections.Counter()
def solid(name, o, M):
    if name not in CP: CP[name] = Piece('Col_' + name, proxy=True)
    CP[name].add(o.data, M, o.name); hulls[name] += 1
local = collections.defaultdict(list)
for o in LOCAL: local[o['proxy_for']].append(o)
for o in sorted(UCX - LOCAL, key=lambda o: o.name):
    w = o['proxy_for']; h = re.match(r'HB_([A-Z]\d)_', w)
    if w == 'HB_Ground_JoiningBank': hulls['(soil hulls left out)'] += 1; continue
    solid(h[1] if h and h[1] in ANCHOR else GROUND[w[10:]] if w.startswith('HB_Ground_') else BERTH[w[9:]] if w.startswith('HB_Berth_') else 'Dressing', o, np.array(o.matrix_world))
for o in OB:
    for u in sorted(local.get(o.data.name, []), key=lambda u: u.name): solid('Dressing', u, np.array(o.matrix_world) @ np.array(u.matrix_world))
for name in sorted(CP): actor(CP[name].save(), SITE)

# Textures. Colour as made. Normal green turned from OpenGL to Unreal. Roughness packed as occlusion 1, roughness, metal.
def png(path, a):
    h, w, c = a.shape; d = a.astype(np.int16); sub = d.copy(); sub[:, 1:] -= d[:, :-1]; up = d.copy(); up[1:] -= d[:-1]
    s, u = (np.abs(((x + 128) % 256) - 128).sum((1, 2)) for x in (sub, up)); row = np.where((u < s)[:, None, None], up, sub) % 256
    raw = np.concatenate([np.where(u < s, 2, 1).astype(np.uint8)[:, None], row.astype(np.uint8).reshape(h, -1)], 1).tobytes(); ch = lambda t, b: struct.pack('>I', len(b)) + t + b + struct.pack('>I', zlib.crc32(t + b))
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>2I5B', w, h, 8, 2, 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw, 9)) + ch(b'IEND', b''))
def pixels(f):
    im = bpy.data.images.load(os.path.join(MODEL, 'textures', f), check_existing=False); im.colorspace_settings.name = 'Non-Color'; w, h = im.size; b = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(b); bpy.data.images.remove(im)
    return np.rint(b.reshape(h, w, 4)[::-1, :, :3] * 255).astype(np.uint8)
used = sorted({m for r in meshes.values() for m in r['materials']}); materials = {}
for m in used:
    if m == P + 'Collision': materials[m] = dict(color=[.6, .005, .005], rough=.7, metal=0., metres=[1., 1.]); continue
    k = m.removeprefix(P); mt = bpy.data.materials['HB_' + k]; s = float(mt['uv_metres_per_repeat'])
    c = pixels(f'T_{k}_BC.png'); n = pixels(f'T_{k}_N.png'); r = pixels(f'T_{k}_R.png'); assert max(c.shape) <= 2048
    png(f'{TEX}/{m}_C.png', c); n[..., 1] = 255 - n[..., 1]; png(f'{TEX}/{m}_N.png', n)
    a = np.empty_like(r); a[..., 0] = 255; a[..., 1] = r[..., 0]; a[..., 2] = round(mt.metallic * 255); png(f'{TEX}/{m}_M.png', a)
    materials[m] = dict(color=[1., 1., 1.], rough=1., metal=1., metres=[s, s], colorMap=m + '_C', normalMap=m + '_N', armMap=m + '_M')
    if mt['two_sided']: materials[m]['both'] = True
    if k in FOLIAGE: materials[m]['foliage'] = True
json.dump(dict(master=FROZEN, meshes=dict(sorted(meshes.items())), materials=materials, actors=actors), open(os.path.join(SCENE, 'world.json'), 'w', encoding='utf8', newline='\n'), indent=1)
placed = collections.Counter(a[0] for a in actors); vis = [k for k in meshes if not meshes[k]['proxy']]
json.dump(dict(master=FROZEN, meshes=len(meshes), visible_meshes=len(vis), collision_meshes=len(meshes) - len(vis), actors=len(actors), unique_triangles=sum(meshes[k]['triangles'] for k in vis), placed_triangles=sum(meshes[k]['triangles'] * placed[k] for k in vis),
     collision_triangles=sum(r['triangles'] for r in meshes.values() if r['proxy']), hulls=dict(hulls), cleaning=dict(below_regia_area_limit=stats['below_regia_area_limit'], folded_corner_normals_reset=stats['folded_corner_normals_reset']), sources=sources),
     open(os.path.join(OUT, 'ExportReport.json'), 'w', encoding='utf8', newline='\n'), indent=1)
assert digest(MASTER) == FROZEN
print('EXPORTED', len(meshes), 'meshes', len(actors), 'actors', dict(stats), dict(hulls))

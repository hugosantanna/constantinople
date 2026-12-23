"""Spring Lane v2: write Scene/*.regia, Scene/world.json, Textures/*.png and Doors.json from the frozen master.
Run through runtime.ps1. The master is opened read-only in effect: this script never saves a .blend.

Frames. Blender (X right, Y uphill, Z up, metres) -> bank (201+X, -688.5-Y, 57.47+Z) -> game metres.
Bank to game is one rotation of -71.5 degrees about the fort origin, with sea level at -34.2.
Local vertices are reflected once (y -> -y) with their index order kept, so faces run clockwise in game.
Actor yaw = -71.5 - Blender Z angle. Texture V is flipped once; normal map green is flipped once.
"""
import bpy, hashlib, json, math, os, re, struct, sys, zlib
import numpy as np
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
SCENE = os.path.join(HERE, 'Scene'); TEX = os.path.join(HERE, 'Textures')
MASTER = 'e3ad333bdd84d424cb90909b530659c95acf45d735d4e261bee20512f9d6eed6'
P = 'GT_F_'
PLOT = (32., 29.)
VERTEX = np.dtype([('pos', '<3f4'), ('normal', '<3f4'), ('uv', '<2f4'), ('detail', '<2f4'), ('rgba', '4u1')])

# ---- placement -------------------------------------------------------------
def rot(x, y, a): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return x*c-y*s, x*s+y*c
BANK_YAW = -38.-33.5; FORT = rot(-293.55, -1565.98, -33.5); SEA = -34.2
def game(x, y, z): a, b = rot(201.+x, -688.5-y, BANK_YAW); return FORT[0]+a, FORT[1]+b, SEA+57.47+z
def yaw_of(rz): return (BANK_YAW-math.degrees(rz)+180.) % 360.-180.

# ---- what gets special treatment -------------------------------------------
# Open sheets and blades whose back faces are seen (found by casting rays from the review cameras and walk points).
TWO_SIDED_ALWAYS = {'M_Clay_RoofTile', 'M_Linen_Wool', 'M_Straw_Dry', 'M_Wicker_Hazel'}
TWO_SIDED = {(a, b) for a in ('SM_Barrel', 'SM_Bucket') for b in ('M_Chestnut_Sawn', 'M_Plank_Weathered')}
# Things lying on the ground keep their full tilt, so they are baked to the ground in four pieces.
FLATS = ('Trampled', 'ShortTuft', 'Plantain', 'Clods', 'Grit', 'Litter', 'FallenLeaf')
COLLIDE = ('SM_Ground_Finished', 'SM_EavesDrains')
FIELD = ('SM_Byre', 'SM_CoolStore', 'SM_Cottage_', 'SM_Gallery', 'SM_Spring_Tank', 'SM_Stair', 'SM_Terrace', 'SM_Villa', 'SM_Ground', 'SM_PlaneTree_Wood')
CULL = [('SM_(Bowl|Loaf|Jug|CookPot)', 35), ('SM_(Amphora|Basket|Bucket|Stool|OnionString|Sack|Shelf|Bed|Bench|Chest|Table|Barrel|Firewood|Pithos)', 60),
        ('SM_(CottageHearth|LivingRoom|Byre_Straw|ToolsAndTack)', 70), ('SM_Crop', 70), ('SM_Verge_Grass', 60), ('SM_Verge_', 75),
        ('SM_LanePebbles', 60), ('SM_VergeRock', 110), ('SM_Shrub', 130), ('SM_Shutter', 160)]
def cull(mesh): return next((c for k, c in CULL if re.match(k, mesh)), 0)

# ---- textures --------------------------------------------------------------
def png(name, a):
    a = np.ascontiguousarray(a); h, w, c = a.shape; b = a.reshape(h, -1).astype(np.int16); f = b.copy(); f[:, c:] -= b[:, :-c]
    raw = np.empty((h, 1+w*c), np.uint8); raw[:, 0] = 1; raw[:, 1:] = (f & 255).astype(np.uint8)
    ch = lambda t, d: struct.pack('>I', len(d))+t+d+struct.pack('>I', zlib.crc32(t+d))
    with open(os.path.join(TEX, P+name+'.png'), 'wb') as fh:
        fh.write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, {3: 2, 4: 6}[c], 0, 0, 0))+ch(b'IDAT', zlib.compress(raw.tobytes(), 6))+ch(b'IEND', b''))
def image(name):
    """Stored 8-bit values, row 0 at the top."""
    im = bpy.data.images[name+'.png']; w, h = im.size; a = np.empty(w*h*4, np.float32); im.pixels.foreach_get(a); im.buffers_free()
    return np.rint(a.reshape(h, w, 4)[::-1, :, :3]*255).astype(np.uint8)
lin = lambda c: np.where(c <= .04045, c/12.92, ((np.maximum(c, 0)+.055)/1.055)**2.4).astype(np.float32)
enc = lambda c: np.where(c <= .0031308, c*12.92, 1.055*np.maximum(c, 1e-9)**(1/2.4)-.055).astype(np.float32)
u8 = lambda a: np.rint(np.clip(a, 0, 1)*255).astype(np.uint8)
def unit(n): return n/np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)
def normal_png(name, n):          # n: OpenGL vectors -> green flipped once for the game
    n = unit(n); out = n*.5+.5; out[..., 1] = 1-out[..., 1]; png(name, u8(out))
done = {}
def plain(tex, strength):
    c, n, m = tex+'_C', tex+'_N'+('' if strength > .99 else '%02d' % round(strength*100)), tex+'_M'
    if c not in done: png(c, image('T_'+tex+'_BC')); done[c] = 1
    if n not in done: v = image('T_'+tex+'_N')/127.5-1; normal_png(n, unit(v)*strength+np.array((0, 0, 1-strength))); done[n] = 1
    if m not in done: r = image('T_'+tex+'_R')[..., :1]; png(m, np.concatenate([np.full_like(r, 255), r, np.full_like(r, 255)], -1)); done[m] = 1
    return dict(colorMap=P+c, normalMap=P+n, armMap=P+m)
def weights(centres, scale, n, wrap=False):
    """Sparse resampling taps (indices, weights), one row per output pixel. centres in source pixels; Catmull-Rom, widened when the source is finer."""
    k = max(1., scale); r = int(math.ceil(2*k)); d = np.arange(-r, r+1); j = np.floor(centres).astype(int)[:, None]+d; t = np.abs((j+.5-centres[:, None])/k)
    w = np.where(t < 1, 1.5*t**3-2.5*t**2+1, np.where(t < 2, -.5*t**3+2.5*t**2-4*t+2, 0)); w = (w/w.sum(1, keepdims=True)).astype(np.float32); keep = w.any(0)
    return (j % n if wrap else np.clip(j, 0, n-1))[:, keep], w[:, keep]
def resample(a, wy, wx):
    (jy, vy), (jx, vx) = wy, wx; lo, hi = jx.min(), jx.max()+1; a = a[:, lo:hi]; o = 0
    for t in range(jy.shape[1]): o = o+a[jy[:, t]]*vy[:, t, None, None]
    q = 0
    for t in range(jx.shape[1]): q = q+o[:, jx[:, t]-lo]*vx[None, :, t, None]
    return q
GRID = 3; TPX = 2048; PPM = 187.; COVER = TPX/PPM; TILE = (PLOT[0]/GRID, PLOT[1]/GRID)
def tile_origin(i, j): return i*TILE[0]-(COVER-TILE[0])/2, j*TILE[1]-(COVER-TILE[1])/2
def ground_textures():
    """The master's ground shader (painted ground + 2 m turf/earth detail by soft light and mixed normals) baked at 187 px/m."""
    bc = lin(image('T_Ground_BC')/255.); nm = (image('T_Ground_N')/255.).astype(np.float32); mk = (image('T_Ground_Mask')/255.).astype(np.float32); rg = (image('T_Ground_R')[..., :1]/255.).astype(np.float32)
    fine = {k: (lin(image(f'T_{k}_BC')/255.), (image(f'T_{k}_N')/255.).astype(np.float32)) for k in ('Turf', 'Earth')}
    for j in range(GRID):
        for i in range(GRID):
            x0, y0 = tile_origin(i, j); x = x0+(np.arange(TPX)+.5)/PPM; y = (y0+(np.arange(TPX)+.5)/PPM)[::-1]
            def take(a, x, y, ppm, size, wrap=False): n = a.shape[0]; s = n/size; return resample(a, weights((np.mod(size-y, size) if wrap else size-y)*s, s/ppm, n, wrap), weights((np.mod(x, size) if wrap else x)*s, s/ppm, n, wrap))
            a = np.clip(take(bc, x, y, PPM, 32.), 0, 1); m = np.clip(take(mk, x, y, PPM, 32.), 0, 1); r, g = m[..., :1], m[..., 1:2]
            t, e = (np.clip(take(fine[k][0], x, y, PPM, 2., True), 0, 1) for k in ('Turf', 'Earth')); b = t*(1-r)+e*r; f = .42*g
            a = (1-f)*a+f*((1-a)*b*a+a*(1-(1-b)*(1-a))); png(f'Ground_{i}{j}_C', u8(enc(a))); del t, e, b, a
            t, e = (take(fine[k][1], x, y, PPM, 2., True) for k in ('Turf', 'Earth')); d = t*(1-r)+e*r; f = .55*g
            normal_png(f'Ground_{i}{j}_N', (take(nm, x, y, PPM, 32.)*(1-f)+d*f)*2-1); del t, e, d
            q = TPX//4; x4 = x0+(np.arange(q)+.5)*4/PPM; y4 = (y0+(np.arange(q)+.5)*4/PPM)[::-1]; v = u8(take(rg, x4, y4, PPM/4, 32.)); png(f'Ground_{i}{j}_M', np.concatenate([np.full_like(v, 255), v, np.full_like(v, 255)], -1))
            print('GROUND', i, j, flush=True)

# ---- materials -------------------------------------------------------------
materials = {}
manifest = json.load(open(os.path.join(ROOT, 'Manifest.json'), encoding='utf8'))['materials']
def recipe(m):
    n = m.node_tree.nodes; bs = next(q for q in n if q.type == 'BSDF_PRINCIPLED'); im = [q.image.name for q in n if q.type == 'TEX_IMAGE']; tile = manifest[m.name]['uv_tile_metres']
    if not im: return dict(color=[round(v, 4) for v in bs.inputs['Base Color'].default_value[:3]], rough=round(bs.inputs['Roughness'].default_value, 4), metal=0., metres=[1., 1.])
    tint = [q.inputs[k].default_value[:3] for q in n if q.type == 'MIX' and q.blend_type == 'MULTIPLY' for k in range(len(q.inputs)) if q.inputs[k].name == 'B' and q.inputs[k].enabled and not q.inputs[k].is_linked and q.data_type == 'RGBA' and q.inputs[k].type == 'RGBA']
    strength = next(q.inputs['Strength'].default_value for q in n if q.type == 'NORMAL_MAP'); tex = re.fullmatch(r'T_(\w+)_BC\.png', next(k for k in im if k.endswith('_BC.png')))[1]
    return dict(color=[round(v, 4) for v in (tint[0] if tint else (1, 1, 1))], rough=1., metal=round(bs.inputs['Metallic'].default_value, 4), metres=[tile, tile], **plain(tex, strength))
def material(m, two=False):
    name = P+m.name[2:]+('_2S' if two else '')
    if name not in materials:
        r = recipe(m)
        if m.name == 'M_Leaf_Atlas': r.update(both=True, foliage=True)
        elif two or m.name in TWO_SIDED_ALWAYS: r['both'] = True
        materials[name] = r
    return name

# ---- meshes ----------------------------------------------------------------
meshes = {}; actors = []; stats = dict(dropped=Counter(), colour_over_one={})
def corners(me, world=None):
    """Triangle corners of a Blender mesh, reflected for the game. world: optional 4x4 bake."""
    me.calc_loop_triangles(); nt = len(me.loop_triangles); nl = len(me.loops)
    L = np.empty(nt*3, np.int32); me.loop_triangles.foreach_get('loops', L); S = np.empty(nt, np.int32); me.loop_triangles.foreach_get('material_index', S)
    vi = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', vi); co = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3).astype(float)
    nr = np.empty(nl*3, np.float32); me.corner_normals.foreach_get('vector', nr); nr = nr.reshape(-1, 3).astype(float)
    uv = np.zeros(nl*2, np.float32); col = np.ones((nl, 4), np.float32)
    if me.uv_layers: me.uv_layers['UVMap'].data.foreach_get('uv', uv)
    uv = uv.reshape(-1, 2).astype(float); at = me.color_attributes.get('Col')
    if at:
        c = np.empty(len(at.data)*4, np.float32); at.data.foreach_get('color', c); c = c.reshape(-1, 4); col = c if at.domain == 'CORNER' else c[vi]
        if col[:, :3].max() > 1.0005: stats['colour_over_one'][me.name] = round(float(col[:, :3].max()), 3)
    if world is not None: A = np.array(world); co = co@A[:3, :3].T+A[:3, 3]; nr = nr@np.linalg.inv(A[:3, :3])
    v = np.zeros(nt*3, VERTEX); p = co[vi[L]]; n = unit(nr[L]); v['pos'] = p*(1, -1, 1); v['normal'] = np.round(n*(1, -1, 1), 4); v['uv'][:, 0] = uv[L, 0]; v['uv'][:, 1] = 1-uv[L, 1]
    v['rgba'] = np.rint(np.clip(col[L], 0, 1)*255); v['rgba'][:, 3] = 255; v['detail'] = uv[L]*(1, -1)
    return v, S
class Piece:
    def __init__(s): s.v = []; s.m = []; s.names = []
    def slot(s, n):
        if n not in s.names: s.names.append(n)
        return s.names.index(n)
    def add(s, v, slots, names, metres):
        """slots: per triangle index into names."""
        ids = np.array([s.slot(n) for n in names]); k = np.array(metres, np.float32)[slots]; v['detail'] *= np.repeat(k, 3)[:, None]; s.v.append(v); s.m.append(ids[slots])
    def save(s, name, collision=False, proxy=False, cast=True, df=False):
        assert name.isascii() and len(name) < 55 and name not in meshes, name
        v = np.concatenate(s.v); m = np.concatenate(s.m); q = v['pos'].reshape(-1, 3, 3); cr = np.cross(q[:, 1]-q[:, 0], q[:, 2]-q[:, 0]); ok = np.einsum('ij,ij->i', cr, cr) > 1e-16
        if (~ok).any(): stats['dropped'][name] = int((~ok).sum())
        v = v[np.repeat(ok, 3)]; m = m[ok]; used = np.unique(m); names = [s.names[i] for i in used]; m = np.searchsorted(used, m)
        for f in ('pos', 'normal', 'uv', 'detail'): v[f] += 0.   # no negative zeros
        assert all(np.isfinite(v[f]).all() for f in ('pos', 'normal', 'uv', 'detail')), name
        _, first, inv = np.unique(v.view('V%d' % VERTEX.itemsize), return_index=True, return_inverse=True); order = np.argsort(first); rank = np.empty(len(order), np.int64); rank[order] = np.arange(len(order))
        V = v[first[order]]; F = np.empty((len(m), 4), '<i4'); F[:, :3] = rank[inv.ravel()].reshape(-1, 3); F[:, 3] = m
        meta = dict(materials=names, nanite=bool(not proxy and len(F) >= 64), collision=bool(collision), proxy=bool(proxy), cast=bool(cast and not proxy), df=bool(df and not proxy), triangles=len(F),
                    bbox=[np.round(V['pos'].min(0).astype(float), 4).tolist(), np.round(V['pos'].max(0).astype(float), 4).tolist()])
        payload = struct.pack('<4i', 115023, len(V), len(F), len(names))+V.tobytes()+F.tobytes(); meta['hash'] = hashlib.sha256(json.dumps(meta, sort_keys=True).encode()+payload).hexdigest()
        with open(os.path.join(SCENE, name+'.regia'), 'wb') as f: f.write(payload)
        meshes[name] = meta
def place(name, x, y, z, rz=0., s=(1, 1, 1), limit=0):
    g = game(x, y, z); actors.append([name, *[round(v, 4) for v in g], round(yaw_of(rz), 4), *[round(v, 4) for v in s], limit, True, ''])
def slots_of(me): return [material(m, (me.name, m.name) in TWO_SIDED) for m in me.materials], [manifest[m.name]['uv_tile_metres'] for m in me.materials]
def export(me, name, **k): p = Piece(); v, s = corners(me); n, t = slots_of(me); p.add(v, s, n, t); p.save(name, **k)
def flags(n): return dict(collision=n in COLLIDE, df=n.startswith(FIELD) and 'StrawShade' not in n and 'Linen' not in n and 'Straw' not in n, cast=n not in ('SM_LanePebbles', 'SM_Spring_WaterSurface', 'SM_Spring_WaterJets'))

def main():
    have = hashlib.sha256(open(bpy.data.filepath, 'rb').read()).hexdigest(); assert have == MASTER, 'not the frozen master: '+have
    for d in (SCENE, TEX):
        os.makedirs(d, exist_ok=True)
        for f in os.listdir(d):
            if f.startswith(P) and f.endswith(('.regia', '.png')): os.remove(os.path.join(d, f))
    C = bpy.data.collections; dg = bpy.context.evaluated_depsgraph_get(); farm = [c for c in C['FARM_MASTER'].children if not c.name.startswith('07')]; doors = []
    # Ordinary objects. Shared meshes become instance rows.
    done_mesh = {}
    for c in farm:
        for o in c.objects:
            if o.type != 'MESH' or o.name.startswith(('INST_', 'SRC_')) or o.name == 'SM_Ground_Finished': continue
            me = o.data; e = o.matrix_world.to_euler(); assert abs(e.x)+abs(e.y) < 1e-5 and not o.modifiers, o.name
            if me.name not in done_mesh: done_mesh[me.name] = P+me.name[3:]; export(me, done_mesh[me.name], **flags(me.name))
            l, rz = o.matrix_world.translation, e.z
            if c.name.startswith('06'):
                closed = math.radians(o['closed_rot_z_deg']); opened = closed+math.radians(o['open_delta_deg']); rz = opened
                doors.append(dict(object=P+o.name[3:], mesh=done_mesh[me.name], kind=o['kind'], schedule_index=o['schedule_index'], pin=[round(v, 4) for v in game(*l)], yaw_closed=round(yaw_of(closed), 3), yaw_open=round(yaw_of(opened), 3), swing_to_open=round(-o['open_delta_deg'], 3), placed='open'))
            place(done_mesh[me.name], *l, rz, o.matrix_world.to_scale(), cull(me.name))
    # Ground: nine pieces, one texture set each.
    ground_textures(); go = bpy.data.objects['SM_Ground_Finished']; v, _ = corners(go.data, go.matrix_world); xy = v['pos'][:, :2]*(1, -1); assert abs(v['uv'][:, 0]-xy[:, 0]/32).max() < 2e-3 and abs(1-v['uv'][:, 1]-xy[:, 1]/32).max() < 2e-3
    cen = xy.reshape(-1, 3, 2).mean(1); key = np.minimum((cen/TILE).astype(int), GRID-1); v['detail'] = xy*(1, -1)
    for j in range(GRID):
        for i in range(GRID):
            k = np.repeat((key == (i, j)).all(1), 3); w = v[k].copy(); x0, y0 = tile_origin(i, j); w['uv'][:, 0] = (xy[k, 0]-x0)/COVER; w['uv'][:, 1] = 1-(xy[k, 1]-y0)/COVER; assert w['uv'].min() > 0 and w['uv'].max() < 1
            n = f'{P}Ground_{i}{j}'; materials[n] = dict(color=[1., 1., 1.], rough=1., metal=0., metres=[round(COVER, 4)]*2, colorMap=n+'_C', normalMap=n+'_N', armMap=n+'_M')
            p = Piece(); p.add(w, np.zeros(len(w)//3, int), [n], [1.]); p.save(n, collision=True, df=True); place(n, 0, 0, 0)
    # Scattered growth.
    flat = {(i, j): Piece() for i in (0, 1) for j in (0, 1)}; crown = Piece(); cache = {}; tilt = Counter(); groups = defaultdict(list)
    for q in dg.object_instances:
        if q.is_instance and q.parent.name.startswith('INST_') and 'PREVIEW' not in q.parent.name: groups[q.parent.name].append((q.object.data.name, q.matrix_world.copy()))
    for g in sorted(groups):
        for k, M in groups[g]:
            me = bpy.data.meshes[k]
            if 'PlaneTree' in g or any(g.endswith('_'+f) for f in FLATS):
                l = M.translation; dest = crown if 'PlaneTree' in g else flat[int(l.x > PLOT[0]/2), int(l.y > PLOT[1]/2)]; v, s = corners(me, M); dest.add(v, s, *cache.setdefault(k, slots_of(me)))
            else:
                n = P+k[3:]; e = M.to_euler('XYZ'); tilt[n] = max(tilt[n], abs(e.x), abs(e.y))
                if k not in done_mesh: done_mesh[k] = n; export(me, n)
                place(n, *M.translation, e.z, M.to_scale(), cull(k))
        print('GROWTH', g, len(groups[g]), flush=True)
    crown.save(P+'PlaneTree_Leaves'); place(P+'PlaneTree_Leaves', 0, 0, 0)
    for (i, j), p in flat.items(): n = f'{P}LowGrowth_{i}{j}'; p.save(n, cast=False); place(n, 0, 0, 0, limit=90)
    # One hidden walking and blocking proxy from all collision hulls.
    p = Piece(); materials[P+'Collision'] = dict(color=[1., 0., 1.], rough=1., metal=0., metres=[1., 1.]); hulls = {}
    for o in C['07_Collision_UCX'].objects:
        v, s = corners(o.data, o.matrix_world); t = v['pos'].reshape(-1, 3, 3); n = -np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]); v['normal'] = np.repeat(unit(n), 3, 0); p.add(v, s*0, [P+'Collision'], [1.]); hulls[o.name] = len(s)
    p.save(P+'Collision', collision=True, proxy=True); place(P+'Collision', 0, 0, 0)
    # Records.
    actors.sort(key=lambda r: r[0]); n = Counter(r[0] for r in actors)
    with open(os.path.join(SCENE, 'world.json'), 'w', encoding='utf8', newline='\n') as f: json.dump(dict(master=MASTER, meshes=dict(sorted(meshes.items())), materials=dict(sorted(materials.items())), actors=actors), f, indent=None, separators=(',', ':'))
    json.dump(dict(note='Game metres and degrees. Every leaf turns about vertical through pin. Placed open so all entrances are clear; leaves carry no collision.', leaves=doors), open(os.path.join(HERE, 'Doors.json'), 'w', newline='\n'), indent=1)
    size = lambda d: sum(os.path.getsize(os.path.join(d, f)) for f in os.listdir(d))
    rep = dict(master=MASTER, meshes=len(meshes), materials=len(materials), textures=len([f for f in os.listdir(TEX) if f.endswith('.png')]), actor_rows=len(actors), draw_groups=len({(r[0], r[8]) for r in actors}), unique_triangles=sum(m['triangles'] for m in meshes.values()),
               placed_triangles=sum(meshes[k]['triangles']*c for k, c in n.items() if not meshes[k]['proxy']), collision_hulls=len(hulls), scene_bytes=size(SCENE), texture_bytes=size(TEX), instances={k: c for k, c in sorted(n.items()) if c > 1},
               dropped_slivers=dict(stats['dropped']), vertex_colour_clipped=stats['colour_over_one'], collision_hull_triangles_in_order=hulls, dropped_instance_tilt_degrees={k: round(math.degrees(t), 2) for k, t in sorted(tilt.items()) if t > 1e-4})
    json.dump(rep, open(os.path.join(HERE, 'ExportReport.json'), 'w', newline='\n'), indent=1); print('EXPORT', {k: v for k, v in rep.items() if not isinstance(v, dict)}, flush=True)
    assert hashlib.sha256(open(bpy.data.filepath, 'rb').read()).hexdigest() == MASTER
if __name__ == '__main__': main()

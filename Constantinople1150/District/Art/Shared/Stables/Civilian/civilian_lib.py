"""Shared deterministic mesh tools for the civilian stable assets. Metres, Z up. Blender 5.3+."""
import bpy, bmesh, math, random
import numpy as np
from mathutils import Matrix, Vector, noise

def hexl(h):
    """sRGB hex to linear RGB."""
    c = np.array([int(h[i:i+2], 16)/255 for i in (0, 2, 4)])
    return np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4)

def nz(P, f=1.0, seed=0.0):
    """Perlin noise (-1..1) for an (n,3) array; f may be a 3-vector for stretched grain."""
    Q = np.asarray(P, float)*np.asarray(f, float) + np.array([seed*7.13, seed*3.71, seed*5.37])
    return np.array([noise.noise(Vector(q)) for q in Q])

def mix(a, b, t):
    t = np.clip(np.asarray(t, float), 0, 1)[..., None]
    return np.asarray(a)*(1-t) + np.asarray(b)*t

def frame(p0, p1, up=(0, 0, 1)):
    """Matrix with local X running p0 to p1 and local Z as near `up` as possible."""
    p0, p1, up = np.array(p0, float), np.array(p1, float), np.array(up, float)
    x = p1-p0; L = np.linalg.norm(x); x = x/L
    y = np.cross(up, x); y /= np.linalg.norm(y)
    M = np.eye(4); M[:3, 0] = x; M[:3, 1] = y; M[:3, 2] = np.cross(x, y); M[:3, 3] = p0
    return M, L

def catmull(pts, n):
    P = np.array(pts, float); k = len(P); out = []
    g = lambda a: P[a] if 0 <= a < k else (2*P[0]-P[1] if a < 0 else 2*P[-1]-P[-2])
    for q in np.linspace(0, k-1, n):
        i = min(int(q), k-2); t = q-i
        a, b, c, d = g(i-1), g(i), g(i+1), g(i+2)
        out.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(out)

# ------------------------------------------- primitives return V, F, UV (per face corner)
def strip(R, caps='ngon', loop=False):
    """Loft rings R (rings, points, 3). caps: 'ngon', 'C' (outer arc then reversed inner arc), None."""
    R = np.asarray(R, float); a, m, _ = R.shape
    V = R.reshape(-1, 3); F = []; UV = []
    ring = np.concatenate([R, R[:, :1]], 1)
    per = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(ring, axis=1), axis=2).max(0))])
    ctr = R.mean(1); ctr2 = np.concatenate([ctr, ctr[:1]]) if loop else ctr
    ln = np.concatenate([[0], np.cumsum(np.maximum(np.linalg.norm(np.diff(ctr2, axis=0), axis=1), 1e-4))])
    for i in range(a if loop else a-1):
        i2 = (i+1) % a
        for j in range(m):
            j2 = (j+1) % m
            F.append((i*m+j, i*m+j2, i2*m+j2, i2*m+j))
            UV.append(((ln[i], per[j]), (ln[i], per[j+1]), (ln[i+1], per[j+1]), (ln[i+1], per[j])))
    if caps and not loop:
        for b, rev in ((0, True), ((a-1)*m, False)):
            if caps == 'ngon': fs = [list(range(b, b+m))]
            else: fs = [[b+i, b+i+1, b+m-2-i, b+m-1-i] for i in range(m//2-1)]
            for f in fs:
                if rev: f = f[::-1]
                Q = V[f]; e = Q.max(0)-Q.min(0); ax = np.sort(np.argsort(e)[-2:])
                F.append(tuple(f)); UV.append([tuple(q[ax]) for q in Q])
    return V, F, UV

def tube(path, r, sides=8, loop=False, rb=None, twist=None, up=(0, 0, 1)):
    """Tube on a path; r scalar or per point; rb = half height along transported up; twist = 3 strand rope pitch."""
    P = np.asarray(path, float); n = len(P)
    T = (np.roll(P, -1, 0)-np.roll(P, 1, 0)) if loop else np.gradient(P, axis=0)
    T = T/np.linalg.norm(T, axis=1)[:, None]
    r = np.broadcast_to(np.asarray(r, float), (n,)); rb = r if rb is None else np.broadcast_to(np.asarray(rb, float), (n,))
    N = np.array(up, float); N = N-T[0]*N.dot(T[0])
    if np.linalg.norm(N) < 1e-3: N = np.cross(T[0], (1, 0, .3))
    ang = np.arange(sides)*2*math.pi/sides; R = []; s = 0
    for i in range(n):
        N = N-T[i]*N.dot(T[i]); N /= np.linalg.norm(N); B = np.cross(T[i], N)
        if i: s += np.linalg.norm(P[i]-P[i-1])
        w = 1 if twist is None else 1+.16*np.cos(3*ang-2*math.pi*s/twist)
        R.append(P[i]+(np.cos(ang)*rb[i]*w)[:, None]*N+(np.sin(ang)*r[i]*w)[:, None]*B)
    return strip(R, 'ngon', loop)

def beam(L, w, h, rng, step=.25, fine=True, cham=.012, wob=.004, crack=.007):
    """Hewn timber, local X 0..L, centred on Y and Z, kept within nominal w x h."""
    tz = [rng.uniform(-.24, .24) for _ in range(4)]          # each face checks along its own line
    n = max(2, int(L/step)+1); hw, hh = w/2, h/2; R = []
    sd = rng.uniform(0, 90)
    for i in range(n):
        x = L*i/(n-1); pts = []
        for s in range(4):
            ts = [-1, -.72, -.4, tz[s]-.05, tz[s], tz[s]+.05, .4, .72, 1] if fine else [-1, -.3, .3, 1]
            a, b = (hw, hh) if s % 2 == 0 else (hh, hw)
            for t in ts:
                along = t*(a-cham); out = b
                g = noise.noise(Vector((x*1.7, s*9.1, sd)))
                if fine and t == tz[s]: out -= crack*max(0, min(1, g*3.2))
                out -= wob*(.5+.5*noise.noise(Vector((x*3+sd, along*9, s*5.0))))
                if abs(t) == 1: out -= cham*.35*max(0, noise.noise(Vector((x*5, sd+t, s*3.0))))
                pts.append([(along, -out), (out, along), (-along, out), (-out, -along)][s])
        R.append([(x, p[0], p[1]) for p in pts])
    V, F, UV = strip(R)
    col = np.ones(len(V))
    if fine:                                               # darken only where the check really opens
        for i in range(n):
            for s in range(4): col[i*36+s*9+4] = 1-.62*max(0, min(1, 3.2*noise.noise(Vector((L*i/(n-1)*1.7, s*9.1, sd)))))
    return V, F, UV, col

def block(lx, ly, lz, r=.014, nx=4, ny=1, nk=2, rng=None, amp=.008, leaf=False, freq=7):
    """Worn stone, local box 0..l. leaf: plain flat back at y=ly (bedded in the wall core)."""
    r = min(r, lx*.3, ly*.3, lz*.3)
    ax = lambda l, k: np.concatenate([[0], np.linspace(r, l-r, k+1), [l]])
    cx, cz = ax(lx, nx), ax(lz, nk); cy = np.array([0, r, ly]) if leaf else ax(ly, ny)
    X, Y, Z = len(cx), len(cy), len(cz); idx = {}; V = []
    lo = np.array([r, r, r]); hi = np.array([lx-r, ly if leaf else ly-r, lz-r])
    sd = rng.uniform(0, 300); tilt = rng.uniform(-.003, .003), rng.uniform(-.003, .003)
    for i in range(X):
        for j in range(Y):
            for k in range(Z):
                if 0 < i < X-1 and 0 < j < Y-1 and 0 < k < Z-1: continue
                if leaf and j == Y-1 and 0 < i < X-1 and 0 < k < Z-1: continue
                p = np.array([cx[i], cy[j], cz[k]]); q = np.clip(p, lo, hi); d = p-q; l = np.linalg.norm(d)
                if l > 0:
                    d = d/l
                    e = amp*(.5+.5*noise.noise(Vector(p*freq)+Vector((sd, sd*.3, 0))))+amp*.35*(.5+.5*noise.noise(Vector(p*freq*3.1)+Vector((sd, 0, 0))))
                    if np.count_nonzero(d) > 1: e += amp*2.6*max(0, noise.noise(Vector(p*11)+Vector((sd, 9, sd)))-.12)   # broken arrises
                    p = q+d*(r-e)
                p[2] += tilt[0]*(p[0]/lx-.5)*(1 if k > Z/2 else 0); p[0] += tilt[1]*(p[2]/lz-.5)
                idx[i, j, k] = len(V); V.append(p)
    F = []
    for i in range(X-1):
        for j in range(Y-1):
            F += [(idx[i, j, 0], idx[i, j+1, 0], idx[i+1, j+1, 0], idx[i+1, j, 0]), (idx[i, j, Z-1], idx[i+1, j, Z-1], idx[i+1, j+1, Z-1], idx[i, j+1, Z-1])]
        for k in range(Z-1):
            F.append((idx[i, 0, k], idx[i+1, 0, k], idx[i+1, 0, k+1], idx[i, 0, k+1]))
            if not leaf: F.append((idx[i, Y-1, k], idx[i, Y-1, k+1], idx[i+1, Y-1, k+1], idx[i+1, Y-1, k]))
    for j in range(Y-1):
        for k in range(Z-1):
            F += [(idx[0, j, k], idx[0, j, k+1], idx[0, j+1, k+1], idx[0, j+1, k]), (idx[X-1, j, k], idx[X-1, j+1, k], idx[X-1, j+1, k+1], idx[X-1, j, k+1])]
    if leaf:
        b = Y-1
        F.append([idx[i, b, 0] for i in range(X)][::-1]+[idx[0, b, k] for k in range(1, Z)]+[idx[i, b, Z-1] for i in range(1, X)]+[idx[X-1, b, k] for k in range(Z-2, 0, -1)])
    V = np.array(V)
    return V, F, boxuv(V, F)

def box(lo, hi):
    x0, y0, z0 = lo; x1, y1, z1 = hi
    V = np.array([(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], float)
    F = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return V, F, boxuv(V, F)

def boxuv(V, F):
    UV = []
    for f in F:
        Q = V[list(f)]; n = np.zeros(3)
        for a in range(1, len(Q)-1): n += np.cross(Q[a]-Q[0], Q[a+1]-Q[0])
        b = [(1, 2), (0, 2), (0, 1)][int(np.argmax(abs(n)))]; UV.append([(q[b[0]], q[b[1]]) for q in Q])
    return UV

def sheet(P, thick):
    """Closed thin cloth/leather from a grid P (a,b,3). The grid is one face; thickness goes along +normal."""
    P = np.asarray(P, float); a, b, _ = P.shape
    N = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)); N /= np.maximum(np.linalg.norm(N, axis=2), 1e-9)[..., None]
    V = np.concatenate([P.reshape(-1, 3), (P+N*thick).reshape(-1, 3)]); o = a*b; F = []; cell = []
    for i in range(a-1):
        for j in range(b-1):
            q = (i*b+j, i*b+j+1, (i+1)*b+j+1, (i+1)*b+j)
            F += [q, tuple(o+k for k in q[::-1])]; cell += [(i, j)]*2
    for i in range(a-1):
        for j, s in ((0, 1), (b-1, -1)):
            q = (i*b+j, (i+1)*b+j, o+(i+1)*b+j, o+i*b+j); F.append(q[::s]); cell.append((i, min(j, b-2)))
    for j in range(b-1):
        for i, s in ((0, -1), (a-1, 1)):
            q = (i*b+j, i*b+j+1, o+i*b+j+1, o+i*b+j); F.append(q[::s]); cell.append((min(i, a-2), j))
    lu = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2).mean(1))]); lv = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2).mean(0))])
    UV = [[(lu[(k % o)//b], lv[(k % o) % b]+(.004 if k >= o else 0)) for k in f] for f in F]
    return V, F, UV, cell

def sheet_dir(P, thick, d):
    """sheet() with the thickness forced to the side facing direction d at the centre of the grid."""
    P = np.asarray(P, float); i, j = P.shape[0]//2, P.shape[1]//2
    n = np.cross(np.gradient(P, axis=0)[i, j], np.gradient(P, axis=1)[i, j])
    return sheet(P if n.dot(np.array(d, float)) > 0 else P[::-1], thick)

# ------------------------------------------- mesh collection
class Builder:
    def __init__(s, name, mats):
        s.name = name; s.mats = mats if isinstance(mats, (list, tuple)) else [mats]
        s.V = []; s.F = []; s.C = []; s.UV = []; s.MI = []; s.n = 0
    def add(s, geo, col, M=None, mi=0, fcol=None, uvo=(0, 0)):
        """col: rgb or (n,3); mi: int or per face; fcol: {face index: rgb} crisp per-face override."""
        V, F, UV = geo[:3]; V = np.asarray(V, float)
        if M is not None: V = V@np.asarray(M)[:3, :3].T+np.asarray(M)[:3, 3]
        C = np.broadcast_to(np.asarray(col, float), (len(V), 3)); o = s.n
        s.V.append(V); s.n += len(V)
        for i, f in enumerate(F):
            s.F.append([k+o for k in f]); s.MI.append(mi if isinstance(mi, int) else mi[i])
            s.UV += [(u+uvo[0], v+uvo[1]) for u, v in UV[i]]
            fc = None if fcol is None else fcol.get(i)
            s.C += [C[k] if fc is None else fc for k in f]
        return V
    def finish(s, coll, clip=None, sharp=42):
        me = bpy.data.meshes.new(s.name); me.from_pydata(np.concatenate(s.V).tolist(), [], s.F)
        for m in s.mats: me.materials.append(material(m))
        me.polygons.foreach_set('material_index', s.MI)
        me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.array(s.UV, np.float32).ravel())
        ca = me.color_attributes.new('Albedo', 'FLOAT_COLOR', 'CORNER')
        C = np.clip(np.array(s.C), .003, .95); ca.data.foreach_set('color', np.concatenate([C, np.ones((len(C), 1))], 1).astype(np.float32).ravel())
        bm = bmesh.new(); bm.from_mesh(me)
        if clip:
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=clip[0], plane_no=clip[1], clear_outer=True, dist=1e-5)
            fs = bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)['faces']
            cl = bm.loops.layers.float_color['Albedo']; uv = bm.loops.layers.uv['UVMap']
            for f in fs:
                for l in f.loops: l[cl] = (*clip[2], 1); l[uv].uv = (l.vert.co.x, l.vert.co.y)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free()
        me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(sharp))
        me.color_attributes.active_color = me.color_attributes['Albedo']; me.color_attributes.render_color_index = 0
        ob = bpy.data.objects.new(s.name, me); coll.objects.link(ob); return ob

# name: (sRGB fallback, roughness, metallic)
MATS = {
 'Limestone': ('CDBE9F', .9, 0), 'Lime mortar': ('D8CDB4', .95, 0), 'Red brick': ('A9593F', .9, 0),
 'Terracotta tile': ('B9603C', .85, 0), 'Chestnut wood': ('7A5539', .8, 0), 'Peeled pole wood': ('8C6B49', .8, 0),
 'Iron': ('3B3734', .55, .9), 'Bronze': ('9A7440', .4, .9), 'Water': ('46564F', .06, 0), 'Willow': ('B08A4C', .75, 0),
 'Saddle leather': ('6B3A24', .5, 0), 'Indigo wool': ('34486B', .95, 0), 'Cream wool': ('DCCFB0', .95, 0),
 'Flax cord': ('B79F6E', .95, 0), 'Flax cloth': ('D3C096', .95, 0), 'Madder flax': ('9A3B2C', .95, 0),
 'Straw': ('C6A557', .9, 0), 'Glazed earthenware': ('99502F', .22, 0), 'Raw earthenware': ('B4704A', .85, 0)}

def material(name):
    m = bpy.data.materials.get(name)
    if m: return m
    h, rough, metal = MATS[name]; m = bpy.data.materials.new(name); c = (*hexl(h), 1)
    m.diffuse_color = c; m.roughness = rough; m.metallic = metal; m.use_nodes = True; nt = m.node_tree
    p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Albedo'
    nt.links.new(a.outputs['Color'], p.inputs['Base Color']); p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal
    return m

def wood(V, base, rng, crackmask=None, grey=.35, fx=(1.2, 22, 22)):
    """Weathered timber colour in part-local space (X along the grain)."""
    sd = rng.uniform(0, 50); C = mix(hexl(base)*rng.uniform(.82, 1.15), hexl('9C9080'), grey*(.7+1.1*nz(V, (.9, 9, 9), sd+3)))
    C = C*(1+.55*nz(V, fx, sd)+.4*nz(V, (fx[0]*3, fx[1]*2.3, fx[2]*2.3), sd+1))[:, None]
    if crackmask is not None: C = C*crackmask[:, None]
    return C

def dowel(b, p, axis, r, l, col):
    p, axis = np.array(p, float), np.array(axis, float); axis /= np.linalg.norm(axis)
    up = (0, 0, 1) if abs(axis[2]) < .9 else (1, 0, 0)
    b.add(tube([p-axis*l/2, p+axis*(l/2-.003), p+axis*l/2], [r, r, r*.75], 8, up=up), col)

def hull(coll, name, pts):
    bm = bmesh.new()
    for p in pts: bm.verts.new(p)
    bmesh.ops.convex_hull(bm, input=bm.verts[:])
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bmesh.ops.dissolve_limit(bm, angle_limit=.002, verts=bm.verts[:], edges=bm.edges[:])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); coll.objects.link(ob); ob.display_type = 'WIRE'; ob.hide_render = True; return ob

def hbox(coll, name, lo, hi, M=None):
    V = box(lo, hi)[0]
    if M is not None: V = V@M[:3, :3].T+M[:3, 3]
    return hull(coll, name, V)

def hcyl(coll, name, x, y, r0, r1, z0, z1, n=12, ry=1):
    a = np.arange(n)*2*math.pi/n
    return hull(coll, name, [(x+r*math.cos(t), y+ry*r*math.sin(t), z) for r, z in ((r0, z0), (r1, z1)) for t in a])

def start(name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; sc.name = name; sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = 1
    cs = []
    for n in (name, 'Collision'):
        c = bpy.data.collections.new(n); sc.collection.children.link(c); cs.append(c)
    return cs

def save(path, coll):
    coll.hide_viewport = True; coll.hide_render = True
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)

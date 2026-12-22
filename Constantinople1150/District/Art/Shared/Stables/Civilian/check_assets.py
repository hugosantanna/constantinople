"""Read-only checks. blender -b Asset.blend -t 2 -P check_assets.py"""
import bpy, bmesh, hashlib, numpy as np
name = bpy.path.basename(bpy.data.filepath); tot = 0; lo, hi = np.full(3, 9e9), np.full(3, -9e9); bad = 0; H = hashlib.sha256()
print('CHECK', name, 'images', [i.name for i in bpy.data.images], 'libraries', [l.name for l in bpy.data.libraries])
for ob in sorted(bpy.data.objects, key=lambda o: (o.name.startswith('UCX_'), o.name)):
    me = ob.data; q = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', q); H.update(ob.name.encode()+q.tobytes()); bm = bmesh.new(); bm.from_mesh(me); n = sum(len(f.verts)-2 for f in bm.faces); V = np.array([v.co for v in bm.verts])
    nm = sum(not e.is_manifold for e in bm.edges); dg = sum(f.calc_area() < 1e-10 for f in bm.faces); seen = set(); inv = isl = 0
    for f in bm.faces:
        if f.index in seen: continue
        st = [f]; seen.add(f.index); vol = 0; isl += 1; o = f.verts[0].co.copy()
        while st:
            g = st.pop(); vs = [v.co-o for v in g.verts]
            for i in range(1, len(vs)-1): vol += vs[0].dot(vs[i].cross(vs[i+1]))
            for e in g.edges:
                for h in e.link_faces:
                    if h.index not in seen: seen.add(h.index); st.append(h)
        inv += vol <= 0
    a, b = V.min(0), V.max(0); ucx = ob.name.startswith('UCX_'); conv = ''
    if ucx:
        ok = all((v.co-f.calc_center_median()).dot(f.normal) < 1e-3 for f in bm.faces for v in bm.verts); conv = f'convex={ok}'; bad += not ok
    else: tot += n; lo, hi = np.minimum(lo, a), np.maximum(hi, b)
    bad += nm+dg+inv
    print(f"{ob.name:34} tris {n:6} islands {isl:5} nonmanifold {nm} degenerate {dg} inverted {inv} min {np.round(a,3)} max {np.round(b,3)} {[m.name for m in me.materials]} {conv}"); bm.free()
print('TOTAL visible tris', tot, 'bounds', np.round(lo, 4), np.round(hi, 4), 'problems', bad, 'geometry sha256', H.hexdigest()[:16])

if bad:
    raise RuntimeError(f'{bad} asset check errors')

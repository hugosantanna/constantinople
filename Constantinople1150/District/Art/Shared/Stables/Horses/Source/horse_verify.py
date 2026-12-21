"""Reopen check.   blender -b Horse.blend --factory-startup -t 2 -P Source/horse_verify.py   (same for Horse-Game.blend)"""
import bpy, numpy as np
dg = bpy.context.evaluated_depsgraph_get(); ok = True
for kind in ('Bay', 'Grey'):
    col = bpy.data.collections[kind]; root = bpy.data.objects[kind + '_Root']; inv = root.matrix_world.inverted(); lo, hi, tot = np.full(3, 9.), np.full(3, -9.), 0
    for o in sorted(col.objects, key=lambda o: o.name):
        if o.type != 'MESH': continue
        e = o.evaluated_get(dg); me = e.to_mesh(); n = len(me.vertices); V = np.empty(n*3); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3)
        M = np.array(inv @ o.matrix_world); V = V @ M[:3, :3].T + M[:3, 3]; me.calc_loop_triangles(); T = np.empty(len(me.loop_triangles)*3, int); me.loop_triangles.foreach_get('vertices', T); T = T.reshape(-1, 3)
        a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; vol = np.einsum('ij,ij->i', a - V.mean(0), np.cross(b - V.mean(0), c - V.mean(0))).sum()/6
        ca = me.color_attributes.active_color; C = np.empty(n*4, np.float32); ca.data.foreach_get('color', C); C = C.reshape(-1, 4)
        area = np.linalg.norm(np.cross(b - a, c - a), axis=1)/2; deg = int((area < 1e-10).sum()); E = np.sort(np.vstack([T[:, :2], T[:, 1:], T[:, ::2]]), 1); _, cnt = np.unique(E[:, 0]*n + E[:, 1], return_counts=True); nm = int((cnt != 2).sum())
        D = np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); wind = len(D) - len(np.unique(D[:, 0]*n + D[:, 1]))   # repeated directed edges = inconsistent winding
        good = deg == 0 and wind == 0 and (nm == 0 or 'Body' not in o.name) and ca.name == 'Col' and ca.data_type == 'FLOAT_COLOR' and np.isfinite(V).all() and np.isfinite(C).all() and vol > 0 and all(m for m in me.materials)
        ok &= bool(good); lo, hi, tot = np.minimum(lo, V.min(0)), np.maximum(hi, V.max(0)), tot + len(T)
        print(f'VERIFY {o.name:24s} tris {len(T):6d} vol {vol*1e3:8.3f} L  degenerate {deg} winding {wind} open/nonmanifold {nm}  albedo {C[:, :3].mean(0).round(3)}  {[m.name for m in me.materials]} {"ok" if good else "PROBLEM"}'); e.to_mesh_clear()
    print('VERIFY', kind, 'total', tot, 'local min', lo.round(4), 'max', hi.round(4), 'pivots', sum(o.type == 'EMPTY' and 'Pivot' in o.name for o in col.objects)); ok &= abs(lo[2]) < 1e-4
print('VERIFY RESULT', 'PASS' if ok else 'FAIL')

"""Co-placement against the other Galata runtimes, read only. args: <world.json> ... Appends to runtime/CoPlacement.json."""
import json, sys, math; from pathlib import Path; import numpy as np
H = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(H.parent/'src')); from common import FIELD
def boxes(w):
    out = []
    for a in w['actors']:
        m = w['meshes'].get(a[0])
        if not m: continue
        b = np.array(m['bbox']); c = np.array([[x*a[5], y*a[6]] for x in b[:, 0] for y in b[:, 1]]); t = math.radians(a[4]); q = np.column_stack([c[:, 0]*math.cos(t)-c[:, 1]*math.sin(t)+a[1], c[:, 0]*math.sin(t)+c[:, 1]*math.cos(t)+a[2]]); out.append((a[0], *q.min(0), *q.max(0), b[0, 2]*a[7]+a[3], b[1, 2]*a[7]+a[3], m['proxy']))
    return out
me = boxes(json.loads((H/'Scene/world.json').read_text())); big = [b for b in me if b[0].startswith(('GT_R_Cottage', 'GT_R_FRUIT', 'GT_R_OAK', 'GT_R_BUSH', 'GT_R_Skyline'))]; mine = np.array([b[1:5] for b in big]); mz = np.array([b[5:7] for b in big]); R = {}
for f in sys.argv[1:]:
    p = Path(f); w = json.loads(p.read_text(encoding='utf-8')); names = {}; fld = {}
    dup = sorted(set(w['meshes']) & set(json.loads((H/'Scene/world.json').read_text())['meshes']))
    for b in boxes(w):
        if b[3]-b[1] > 60 or b[4]-b[2] > 60: names.setdefault('_large_meshes_skipped', set()).add(b[0]); continue
        o = (mine[:, 0] < b[3]) & (mine[:, 2] > b[1]) & (mine[:, 1] < b[4]) & (mine[:, 3] > b[2]) & (mz[:, 0] < b[6]) & (mz[:, 1] > b[5])
        for i in np.flatnonzero(o): names.setdefault(big[i][0].rsplit('_', 1)[0], set()).add(b[0])
        x, y = (b[1]+b[3])/2, (b[2]+b[4])/2; i, j = int((x-FIELD.lo[0])/.25), int((y-FIELD.lo[1])/.25); g = FIELD.d['inside']
        if 0 <= j < g.shape[0] and 0 <= i < g.shape[1] and g[j, i] > .3: fld[b[0]] = fld.get(b[0], 0)+1
    R[p.parents[4].name+'/'+p.parents[2].name if p.parents[4].name != 'GalataAtelier' else p.parents[4].name] = dict(rows=len(w['actors']), name_clashes=dup, xy=[min((b[1] for b in boxes(w)), default=0), min((b[2] for b in boxes(w)), default=0), max((b[3] for b in boxes(w)), default=0), max((b[4] for b in boxes(w)), default=0)], bounding_box_overlaps={k: sorted(v)[:12] for k, v in names.items()}, their_actors_centred_in_my_field=fld)
(H/'CoPlacement.json').write_text(json.dumps(R, indent=1)); print(json.dumps(R, indent=0)[:6000])

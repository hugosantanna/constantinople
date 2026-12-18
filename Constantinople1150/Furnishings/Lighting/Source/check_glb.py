"""Check the exported GLB files of the lighting kit without Blender.

    python check_glb.py            prints one line per file and exits 1 on a fault

For every ../*.glb: triangle count, mesh primitives, flame nodes (Flame_*),
whether the metal and wax carry COLOR_0 (the Grime layer), the glTF
extensions used, the bounding box in metres (glTF axes, Y up) and the
translation of the root node (must be zero: the origin is the suspension
point, the floor or the seat).
"""
import glob
import json
import os
import struct
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
bad = 0
total = 0
for path in sorted(glob.glob(os.path.join(ROOT, '*.glb'))):
    with open(path, 'rb') as f:
        magic, ver, length = struct.unpack('<4sII', f.read(12))
        clen, ctype = struct.unpack('<I4s', f.read(8))
        g = json.loads(f.read(clen))
    acc = g['accessors']
    tris = 0
    lo, hi = [1e9] * 3, [-1e9] * 3
    nogrime = []
    used = {}
    for n in g['nodes']:
        if 'mesh' in n:
            used[n['mesh']] = used.get(n['mesh'], 0) + 1
    for mi, m in enumerate(g['meshes']):
        for p in m['primitives']:
            tris += acc[p['indices']]['count'] // 3 * used.get(mi, 1)
            mat = g['materials'][p['material']]['name']
            if mat in ('Bronze', 'BronzeRubbed', 'Silver', 'Iron', 'Wax', 'Soot') and 'COLOR_0' not in p['attributes']:
                nogrime.append(m['name'])
    roots = [g['nodes'][i] for i in g['scenes'][0]['nodes']]
    flames = [n['name'] for n in g['nodes'] if n['name'].startswith('Flame_')]
    off = [r.get('translation') for r in roots if r.get('translation') and max(abs(c) for c in r['translation']) > 1e-6]
    ext = ','.join(e.replace('KHR_materials_', '') for e in g.get('extensionsUsed', []))
    fault = bool(nogrime or off or len(roots) != 1)
    bad += fault
    total += os.path.getsize(path)
    print('%-32s %6d tris %2d prims %2d flames %5.2f MB  ext[%s]%s' % (
        os.path.basename(path), tris, sum(len(m['primitives']) for m in g['meshes']), len(flames), os.path.getsize(path) / 1e6, ext,
        '  FAULT no COLOR_0: %s  root offset: %s  roots: %d' % (nogrime, off, len(roots)) if fault else ''))
print('%d files, %.1f MB, %d faults' % (len(glob.glob(os.path.join(ROOT, '*.glb'))), total / 1e6, bad))
sys.exit(1 if bad else 0)

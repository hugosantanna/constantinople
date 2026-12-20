"""Check the house kit against baked, occupied plots. Run after world.py."""
from collections import Counter
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import json
from housefronts import (BEARERS, COVERS, EDGES, SHADES, WORK, install,
                         layout, model, read_rules)
from stonework import DATA, chunks, mesh_records, surfaces


def check(world):
    rules = read_rules()
    rows = [p for p in world['parcels'] if p.get('household')]
    assert rows
    first = {p['name']:layout(p,rules) for p in rows}
    assert first == {p['name']:layout(p,rules) for p in reversed(rows)}
    for p in rows:
        parts = first[p['name']]
        fields = {slot:style for slot,style,_,_ in parts}
        assert p.get('frontage', {}) == fields, p['name']
        assert ('cover' in fields) == ('bearer' in fields)
        assert ('edge' in fields) == (fields.get('cover') in ('tiles','boards'))
        clone = deepcopy(p)
        clone['stage'] = True
        assert layout(clone,rules) == []
        clone['stage'] = False
        clone['door']['free'] = 1.
        assert not any(s == 'cover' for s,*_ in layout(clone, dict(rules,plots={})))
        if 'cover' in rules['plots'].get(p['household']['key'],{}).get('frontage',{}):
            try:
                layout(clone, rules)
            except ValueError as exc:
                assert 'no seat' in str(exc)
            else:
                raise AssertionError('override breached door setback')

    surfaces.update(world['materials'])
    sample = deepcopy(rows)
    install(sample, rules)
    assert rows == sample
    actors = [a for a in world['actors'] if a[0].startswith('Front_')]
    assert Counter(map(tuple,actors)) == Counter(map(tuple,chunks)), 'missing or duplicate instances'
    for p in rows:
        x = p['door']['x']
        for slot, style, u, z in first[p['name']]:
            name = model(slot,style)
            meta = mesh_records[name]
            assert not meta['collision']
            lo,hi = meta['bbox']
            assert min(lo[0]+u, -hi[0]-u) > -.5*p['width']
            assert hi[2]+z < p['heights'][0]
            if slot in ('work','shade'):
                assert abs(u-x)-max(abs(lo[0]),hi[0]) > 1.27
            elif slot == 'bearer':
                assert lo[2] > 2.08
            else:
                assert lo[2] > 2.30
    print(len(rows),'occupied plots,',len(actors),'street parts,',len(mesh_records),'instanced models')
    for slot in ('cover','bearer','edge','shade','work'):
        print(slot,dict(Counter(r.get('frontage',{}).get(slot,'none') for r in rows)))
    # Cover every authored piece even when it didn't appear in this seed.
    groups = {'cover':set(sum(COVERS.values(),()))-{'open'}, 'bearer':BEARERS,
              'edge':EDGES, 'work':set(sum(WORK.values(),())), 'shade':SHADES[1:]}
    for slot,styles in groups.items():
        for style in sorted(styles):
            meta = mesh_records[model(slot,style)]
            assert set(meta['materials']) <= surfaces.keys(), (slot,style)
            assert 0 < meta['triangles'] <= 6500, (slot,style,meta['triangles'])
    print(len(mesh_records),'kit meshes tested, largest',max(r['triangles'] for r in mesh_records.values()),'triangles')


if __name__ == '__main__':
    # Rebuild into scratch space. Never replace the joined district meshes.
    with TemporaryDirectory(dir=DATA) as scratch, patch('stonework.DATA',Path(scratch)):
        check(json.loads((DATA/'world.json').read_bytes()))

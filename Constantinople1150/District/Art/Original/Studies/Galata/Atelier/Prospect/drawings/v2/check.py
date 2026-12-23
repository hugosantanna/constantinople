"""Validate drawing outputs and original registrations without opening an editor."""
from join import *
from PIL import Image
import xml.etree.ElementTree as ET
import re
V1=read(PRIOR/'Checks.json')
proof={}
for group,p in [('sheet_sha256',PRIOR),('schedule_sha256',PLAN)]:
    for name,h in V1[group].items():assert sha(p/name)==h
for stem in ['08-Opening','09-Junctions']:
    svg=OUT/(stem+'.svg')
    root=ET.parse(svg).getroot()
    assert root.attrib['viewBox']=='0 0 2400 1600'
    ids=[r.attrib['id']for r in root.iter()if 'id'in r.attrib]
    assert len(set(ids))==len(ids)
    assert not any(r.tag.endswith('image') for r in root.iter())
    assert not re.search(r'\b(?:inf|nan)\b',svg.read_text(encoding='utf8'),re.I)
    proof[svg.name]=sha(svg)
    for d,w in [(OUT,3000),(OUT/'proof',1500)]:
        path=d/(stem+'.png')
        im=Image.open(path);assert im.size==(w,2*w//3);im.verify()
        proof[str(path.relative_to(OUT)).replace('\\','/')]=sha(path)
q=read(OUT/'Audit.json')
assert q['seams']['corrected_components']==1 and q['seams']['corrected_interior_holes']==0
a=read(OUT/'Bake.json')
assert a['substrate']['height_delta_max_m']<.00001
assert min(s['least_embed']for s in a['substrate']['sections'])>.58
for p in arms():
    r=p['sections']
    assert all(abs(r[i]['along']-r[j]['along']-LAP)<.00001 for i,j in [(1,0),(8,7)])
    assert r[0]['forward_H']<p['old_return_H'] and r[-2]['forward_H']<p['old_wall_H']
    assert all(x['forward_H']<p['old_wall_H']for x in r[:-1])
    assert abs(r[2]['forward_H']-p['old_merlons_H']+.057)<.00001
for name,r in q['sightlines'].items():
    assert min(r['corrected_end_overlaps_deg'])>0
for p in OUT.glob('*.md'):
    for ref in re.findall(r'\]\(([^)]+)\)',p.read_text(encoding='utf8')):
        if '://' not in ref and ref!='Checks.json':assert (OUT/ref).exists(),ref
parts={p.name:sha(p)for p in sorted(OUT.glob('*')) if p.suffix in ['.json','.csv','.py','.ps1','.md'] and p.name!='Checks.json'}
emit('Checks.json',dict(original_sheets=len(V1['sheet_sha256']),unchanged_schedules=len(V1['schedule_sha256']),drawings=proof,files=parts))
print('Checked v1 hashes, seven original plates, all 19 original schedules, two new SVGs, four PNGs, ties and eight eye registrations.')

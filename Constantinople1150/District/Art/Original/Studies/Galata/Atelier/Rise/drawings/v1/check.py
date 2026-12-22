"""Check four drawings, registered inputs, clearance and both additional crown reserves."""
from siteplan import *
import xml.etree.ElementTree as ET
from PIL import Image
import itertools
for name in ('Witnesses','FarSources'):
    for file,hash0 in read(OUT/f'{name}.json').items():
        assert sha(ROOT/file)==hash0,file
oaks=read(OUT/'Clearance.json')
for q in oaks:
    assert not q['dome_any_s'] and (q['low_clear_m'] is None or q['low_clear_m']>4.2)
    for n,a in q['by_eye'].items():
        assert not sum(v for k,v in a.items() if k!='water')
        if n!='180':assert not a['water']
trees=data(OUT/'FarTrees.csv')
a=np.array([xy(q)for q in trees]);r=np.array([float(q['radius'])for q in trees])
assert len(trees)==188
assert min(float(q['plan_clear'])-float(q['radius'])for q in trees)>=1.2
own=norm(a[:,None]-a[None,:])-r[:,None]-r[None,:]
assert min(own[np.triu_indices(len(a),1)])>1.699
info={}
for k in 'BC':
    lock=data(S/f'CrownLock{k}.csv')
    v=np.array([xy(t)for t in lock]);b=np.array([float(t['radius_m'])for t in lock])
    guard=(norm(a[:,None]-v[None,:])-b[None,:]-r[:,None]).min(axis=1)
    assert min(guard)>.77
    assert max(abs(guard-np.array([float(q['free_'+k])for q in trees])))<.001
    info[k]=round(min(guard),4)
for q in data(OUT/'Registration.csv'):
    e=Eye(int(q['s']));p=e.point(M[q['mark']])
    assert norm(np.array(p)-[float(q['art_px']),float(q['art_py'])])<.0008
digests={}
for stem in ['01-Trees','02-Bend','03-Limits','04-Groves']:
    svg=OUT/(stem+'.svg')
    xml=ET.parse(svg)
    assert not any(q.tag.endswith('image')for q in xml.iter())
    for root,size in [(OUT,(3600,2400)),(OUT/'proof',(1500,1000))]:
        p=root/(stem+'.png');im=Image.open(p);assert im.size==size;im.verify()
        digests[p.relative_to(OUT).as_posix()]=sha(p)
    digests[svg.name]=sha(svg)
result=dict(sheets=digests,centreline_samples=len(C),registered_eyes=FRAMES,clearance_before_final_model=True,low_clearance_m=oaks[1]['low_clear_m'],roof_references=900+len(read(OUT/'ObservedKeys.json')),extra_trees=len(trees),closest_locked_edge_m=info,visible_estimates={n:sum(float(q[f'eye_{n}'])>=.85 for q in trees)for n in FRAMES},plan_safety_m=round(min(float(q['plan_clear'])-float(q['radius'])for q in trees),4),ground_clearance_tests_pending=True)
write('Checks.json',result)
print({k:v for k,v in result.items()if k!='sheets'})

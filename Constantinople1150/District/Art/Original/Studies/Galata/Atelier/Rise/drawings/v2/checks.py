"""Numerical and editorial integrity of the signed issue. Re-open SVGs and PNGs, no authoring app."""
from cover import *
from PIL import Image
import xml.etree.ElementTree as ET
def audit():
    q=np.load(HERE/'Cover.npz');use=np.load(HERE/'UseMask.npy')
    stored=read(HERE/'FieldLimits.json')
    points=q['XYH'][use]
    tar=unary_union([Polygon(z['shell'],z['holes'])for z in stored['active_polygons']])
    assert abs(tar.area-stored['net_m2'])<.08
    assert len(points)==95859 and len(use)==98060
    assert max(q['top_agl'])<=1.35001
    dn=sh.distance(sh.points(points[:,:2]),newpath)
    assert min(dn)>=1.999
    fixed=unary_union([Polygon(t['shell'],t['holes'])for t in stored['retained_exclusions']])
    measured=cKDTree(points[:,:2])
    rows=[]
    for name,f in source['views'].items():
        a=point_read(name)
        mask=(a[:,3]<100)&(a[:,4]>2)
        a=a[mask];p=a[:,:2]
        tests=measured.query(p)[0]
        contact=sh.contains_xy(fixed.union(fork).union(wall),p[:,0],p[:,1])
        visible=np.minimum(tests,a[:,5])<=.6
        rows.append(dict(view=name,n=len(a),old=int((a[:,5]<=.60).sum()),near_new_or_old=int(visible.sum()),
                      cut=int((contact&~visible).sum()),uncertain=int((~contact&~visible).sum()),
                      remaining_worst_m=round(float(np.max(tests[~contact&~visible],initial=0)),4)))
    table('AppliedCoverage.csv',rows)
    print('net',sum(r['n']for r in rows),sum(r['near_new_or_old']for r in rows),sum(r['cut']for r in rows),sum(r['uncertain']for r in rows))
    assert sum(r['n']for r in rows)==59283
    o=read(HERE/'Orchard.json')
    assert min(o['spur_roof_clear'],o['spur_wall_clear'])>.21
    assert all(z['existing']>2.5 and z['track_edge']>15 and z['old_garden']>2 for z in o['plan_checks'])
    sights=read(HERE/'SightChecks.json');assert all(not a['cap_all_s'] and not a['fort_s']for a in sights)
    for a in sights:
        assert all(a['shots'][str(s)]==0 for s in (192,386,389,405))
    assert max(t['px_error_max']for t in read(HERE/'Registration.json'))<.04
    regs=[ROOT/'Site/RidgeRoad.csv',S/'RiderSight.csv',S/'Hillside01.png',S.parent/'model/v1/renders/_early389.png',S.parent/'model/v1/renders/_s389_low.png',
          FARM/'Dimensions.json',HB/'Buildings.csv',HB/'BankFootprints.json',HB/'PackLane.csv',HB/'WorkLimits.json',V/'Existing.csv',V/'Verge.json',V/'Oaks.json',V/'Banks.json',V/'RoofSight.json',V/'LockedSight.csv',V/'FarTrees.csv',V/'atmosphere.py',V/'ride.py',V/'siteplan.py',P/'Site/Barrier.json',
          P/'model/v1/Renders/Wider_RidgeTight_Day.png',D/'pen.py',AUDIT/'Meadow.json']
    regs+=[ROOT/f'Site/{q}.json'for q in ('SykaiGardens','SykaiPlots','SykaiStones')]
    regs+=sorted(TS.glob('*.csv'))+sorted(AUDIT.glob('*.csv'))
    refs={p.relative_to(ROOT).as_posix():sha(p)for p in regs}
    signed={}
    for f in ['01-Rider','02-Bank','03-Limits','04-Sections']:
        p=HERE/(f+'.svg');tree=ET.parse(p)
        assert not any(t.tag.endswith('image') for t in tree.iter())
        assert not any('file:' in str(t.attrib) for t in tree.iter())
        signed[p.name]=sha(p)
        for k,w in [(HERE/'proof'/(f+'.png'),(1500,1000)),(HERE/(f+'.png'),(3600,2400))]:
            with Image.open(k)as im:
                assert im.size==w
                im.verify()
            signed[k.relative_to(HERE).as_posix()]=sha(k)
    for name,size in [('Rider1280',(1280,720)),('Bank2560',(2560,481))]:
        k=HERE/(name+'.png')
        with Image.open(k)as im:
            assert im.size==size;im.verify()
        signed[k.name]=sha(k)
    for name in ['Grade.npz','BrushWeights.npz','Areas.json','FieldLimits.json','Cover.npz','UseMask.npy','Orchard.json','ProbeCoverage.csv','AppliedCoverage.csv','Registration.json','Landmarks.csv','Baseline.csv','SightChecks.json']:
        signed[name]=sha(HERE/name)
    save('Issue.json',dict(issue=2,stage='Original 2D drawings for review',measured_inputs=refs,sheets_and_schedules=signed,
                 cover_cells=int(use.sum()),minimum_sample_offset_m=round(float(min(dn)),5),net_area_m2=round(tar.area,2),
                 registration='eight original views retained, four new measured projections',game_model_created=False))
    print('checked',len(signed),min(dn))
if __name__=='__main__':audit()

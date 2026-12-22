"""2D acceptance checks only. Do not substitute these for a game walk."""
from Tables import *
import xml.etree.ElementTree as xml
from scipy.optimize import brentq
import struct
from collections import Counter
def verify():
    all_new=trees+outer
    assert len({t['id'] for t in all_new})==len(all_new)
    assert np.allclose(heights[np.where(ds==0)[0][0]],track[:,3])
    assert np.max(np.abs(xy(end)-[217,-688.5]))<1e-6
    assert abs(z(end)-cfg['village']['ground_local_16_0'])<.0001
    assert np.linalg.norm(pack(0)-xy(507.74))<.00025 and np.allclose(pack(1),[237,-651])
    assert np.linalg.norm(xy(532.3181)-[216.887,-681.491])<.0005
    assert max(abs(uvs(dense_s[dense_s>=end-30])[:,0]-217))<.79
    for t in all_new:
        assert np.isfinite(t['z']) and 0<t['under']<t['h']
        if t['id'] not in ['H008','O008']:assert clear_box(t['p'])>t['r']
    p=np.array([t['p'] for t in all_new])
    g=np.array([t['z'] for t in all_new])
    wood_pts=np.array([t['p'] for t in all_new if t['kind'] in ['oak','hornbeam']])
    distns=cKDTree(wood_pts).query(wood_pts,k=2)[0][:,1]
    # Body and low growth clearance to the three mounted reserves and side trails.
    walk=walk_axis.query(p)[0];horse=horse_axis.query(p)[0]
    rw=np.array([t['r'] if t['kind'] in ['fig','stool'] else t['db']*.5 for t in all_new])
    assert min(walk-rw)>.81 and min(horse-rw)>2.0
    assert min(horse_axis.query(older)[0])>4
    assert min(walk_axis.query(older)[0])>2.5
    assert max(shade(full_axis))<0
    # Sweep 5 parallel lines through each corridor. Intersect all potential foliage cylinders.
    crown_pts=np.array([t['co'] for t in all_new]);crown_tree=cKDTree(crown_pts)
    crown_r=np.array([t['r'] for t in all_new])
    base=np.array([t['z']+t['under'] for t in all_new])
    def clear(ps,half):
        tangent=np.gradient(ps,axis=0);unit=tangent/np.linalg.norm(tangent,axis=1)[:,None]
        R=np.stack([-unit[:,1],unit[:,0]],axis=1)
        least=99.
        for off in np.linspace(-half,half,5):
            points=ps+R*off;H0=project(points)
            for q,level,nears in zip(points,H0,crown_tree.query_ball_point(points,max(crown_r))):
                idx=[k for k in nears if math.dist(q,crown_pts[k])<crown_r[k]]
                if idx:least=min(least,min(base[idx])-level)
        return least
    ck={k:round(float(clear(ps,dx)),3) for k,ps,dx in [('approach',axis_uv[::2],2),('straight',axis,2),('pack',pax,2),('summit',trails['Summit'],2)]+[(k,p,.8) for k,p in trails.items() if k!='Summit']}
    assert ck['approach']>3.5 and ck['straight']>3.6 and ck['pack']>3.5 and ck['summit']>3.6
    assert min(ck[k] for k in ['Foot','Fig','East','Byre'])>2.4
    measures={}
    for k,pts in trails.items():
        ds0=np.linalg.norm(np.diff(pts,axis=0),axis=1)
        absolute_grade=np.max(np.abs(np.diff(project(pts))/ds0))*100
        measures[k]={'length_plan_m':round(float(sum(ds0)),3),'peak_percent':round(float(absolute_grade),3)}
    # Learn the first sampled line of sight, without assuming exact foliage density.
    from Layout import trees as sightset
    sightset.extend(outer)
    try:
        st=np.arange(0,end,.25)
        first={}
        for ident,tgt in zip(['ridge','near_left_eave','near_right_eave','far_left_eave','far_right_eave','flue'],targets):
            visible=np.concatenate([sight(grp,tgt) for grp in np.array_split(st,8)])
            first[ident]=float(st[visible][0])
        assert first['ridge']==493.25 and min(first.values())==491.
        for x,y,h in [(21.45,18.5,1.65),(29,18.5,1.65),(9.8,8.55,1.25)]:
            assert trace(532.3181,np.array([201+x,-688.5-y,57.47+h]))
    finally:
        del sightset[-len(outer):]
    svg_files=sorted(BASE.glob('0?-*.svg'))
    assert len(svg_files)==5
    drawings={}
    for f in svg_files:
        root=xml.parse(f).getroot()
        assert root.attrib['width']=='594mm' and root.attrib['height']=='420mm'
        ids=[t.attrib['id'] for t in root.iter() if 'id' in t.attrib]
        assert len(ids)==len(set(ids)),f.name
        assert all(not t.tag.endswith('image') for t in root.iter())
        h=f.with_suffix('.png').read_bytes()[:24]
        assert struct.unpack('>II',h[16:24])==(2376,1680)
        drawings[f.name]=sum(t.tag.endswith('text') for t in root.iter())
    result=dict(alignment_plan_m=float(end),rise_m=round(float(track[-1,3]-track[0,3]),4),min_radius_sample_m=float(min(track[:,5])),sample_extremes_percent=[float(min(track[:,4])),float(max(track[:,4]))],
        junction_station_m=round(float(brentq(lambda t:uvs(t)[1]+657.,506,509)),4),
        shoulder_axial_bow_m=round(float(max(abs(uvs(dense_s[dense_s>=end-30])[:,0]-217))),4),
        tree_count=Counter(w['kind'] for w in all_new),nearest_broadleaf_metres_percentiles_10_50_90=np.round(np.percentile(distns,[10,50,90]),3).tolist(),
        lowest_planned_foliage_m=ck,side_paths=measures,centre_crown_coverage_margin_m=round(float(-max(shade(full_axis))),3),
        nearest_new_low_growth_or_bole_to_mounted_axis_m=round(float(min(horse-rw)),3),nearest_new_low_growth_or_bole_to_foot_axis_m=round(float(min(walk-rw)),3),
        nearest_existing_trunk_centre_m=round(float(min(horse_axis.query(older)[0])),3),nearest_existing_trunk_to_foot_axis_m=round(float(min(walk_axis.query(older)[0])),3),
        shrub_centres_in_reserve=[q['id'] for q in moves if q['margin']<2],inspect_shrub_reach=[q['id'] for q in moves if q['margin']>=2]+['B49'],
        first_visible_stations_m=first, village_views_clear=['spring','byre','villa arch'],
        max_grid_difference_at_new_bases_m=round(float(np.max(np.abs(g-project(p)))),5),
        max_coord_error_at_village_m=round(float(np.linalg.norm(xy(end)-[217,-688.5])),5),
        svg_live_text=drawings,notes='Route and design cylinders on campaign grids only. Clearance along five strips. No lighting, collision or game tests.')
    print(json.dumps(result,indent=2));(BASE/'Checks.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
if __name__=='__main__':verify()

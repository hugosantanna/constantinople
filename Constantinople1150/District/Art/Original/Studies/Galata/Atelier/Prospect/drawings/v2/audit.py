"""Independent numerical checks on the addendum, in plan and in angular projection."""
from join import *
from measure import extract
def strip():
    markers=[]
    output={}
    for host,group in OLD.items():
        p=np.array([rowxy(r) for r in group]);l,r=joinring(p,2.58)
        t=slab(l,r)
        assert t.is_valid
        output[host]=t
        for j,(a,b)in enumerate(zip(group,group[1:])):
            markers.append((host,a,b,slab(l[j:j+2],r[j:j+2])))
    assert len(markers)==160
    return output,markers
def ramps(work):
    grid=extract(work)
    out,spans=strip()
    records=[]
    for name,a,b,shape in spans:
        z,Z,l,h,m=grid.support(shape)
        records.append(dict(run=name,S0=a['station'],S1=b['station'],min_H=round(z,5),max_H=round(Z,5),
           toe_margin=round(z-a['base'],5),clear_crown=round(min(a['crown'],b['crown'])-Z,5)))
    table('SpanWitness.csv',records)
def continuity():
    out,spans=strip()
    base=[Polygon(t['rubble'])for t in returns()];old=watch()
    exits=[(b['host'],Polygon(b['plan']))for b in arms()]
    all0=unary_union([*base,old])
    assert all0.geom_type=='Polygon'
    assert unary_union([*base,old,*out.values()]).geom_type=='MultiPolygon'
    full=unary_union([*out.values(),*base,old,*[x for _,x in exits]])
    assert full.is_valid and full.geom_type=='Polygon'
    corners=[]
    for name,p in exits:
        assert abs(p.intersection(all0).area-WD*LAP)<.00001
        assert abs(sum(p.intersection(u).area for u in out.values())-WD*LAP)<.00001
        corners.append([name,round(p.intersection(all0).area,7),round(p.intersection(out[name]).area,7)])
    for p,q in zip(base[:2]+base[3:5],base[1:3]+base[4:]):
        assert p.intersection(q).area>0
    span_check=scan(OUT/'SpanWitness.csv',['run'])
    minbed=min(z['toe_margin']for z in span_check)
    mindry=min(z['clear_crown']for z in span_check)
    assert minbed>0 and mindry>0
    return dict(existing=len(spans),existing_roots=2,initial_components=3,corrected_components=1,
                corrected_interior_holes=len(full.interiors),lap_areas_m2=corners,min_existing_toe_cover=minbed,min_existing_free_crown=mindry,
                min_exposed_solid_H=min(z['h_body']for z in returns()),
                tower_return_union=all0.geom_type,old_root_gap=round(out['West'].distance(out['East']),6))
def safety():
    first=np.array(B['Start'][:2]);d=vec(B['Yaw'])
    mstart=first+(17.22-33.89)*vec(-85.5+90)
    track=LineString([mstart,first,first+B['Width']*d]).buffer(1.0)
    chute=unary_union([track,*[Polygon(q['envelope'])for q in B['Actors'] if q['model']=='KastellionPair']])
    everybody=unary_union([Polygon(q['envelope'])for q in B['Actors']if q['model']!='Kentenarion'])
    hull=Polygon(K['envelope'])
    line=LineString([first,B['Far'][:2]])
    buildings=read(PLAN/'Roofs.json')
    candidates=unary_union([Polygon(q['eaves'])for q in buildings if 4540<q['bank_s']<5200])
    out={}
    for t in arms():
        p=Polygon(t['plan'])
        out[t['id']]=dict(beam_centreline=round(p.distance(line),5),fixed_or_moving_actors=round(p.distance(everybody),5),
                moving_guide_buffer=round(p.distance(chute),5),reserve_lap_area=round(p.intersection(hull).area,5),
                nearest_plot=round(p.distance(candidates),5))
        assert p.distance(chute)>500 and p.distance(everybody)>50
    return out
def projected():
    # Use continuous azimuth at the western end, even where the ray passes 180 degrees.
    walls,spans=strip()
    spans=[(h,a,b,q)for h,a,b,q in spans]
    existing=unary_union([watch(),*[Polygon(t['rubble'])for t in returns()]])
    rows=[];v1_omission=[];byname={}
    for cam in ['SurveyReveal','Jetty','East','West','Saddle','Step','SurveyGlimpse','SurveyRidge']:
        eye=EYES[cam]
        units_per_degree=1538/37
        def bearings(poly):
            m=coords(poly)-eye[:2]
            yaw=np.degrees(np.arctan2(m[:,1],m[:,0]));yaw[yaw< -40]+=360
            return min(yaw),max(yaw)
        group={'Watch+six':existing,**walls,**{t['id']:Polygon(t['plan'])for t in arms()}}
        bands={k:neat(bearings(t)) for k,t in group.items()}
        # Detect the real two angular gaps, separately from the angular span of the tower.
        lo,hi=bands['Watch+six']
        unrepaired=[lo-bands['East'][1],bands['West'][0]-hi]
        complete=[bands['East'][1]-bands['K-E'][0],bands['K-E'][1]-lo,hi-bands['K-W'][0],bands['K-W'][1]-bands['West'][0]]
        assert min(complete)>0
        byname[cam]=dict(intervals_deg=bands,unrepaired_gaps_deg=neat(unrepaired),corrected_end_overlaps_deg=neat(complete))
        for label,(a,b)in bands.items():
            rows.append(dict(origin=cam,part=label,lo=a,hi=b))
        for h,a,b,q in spans:
            left,right=bearings(q)
            u,v=sorted([yaw(rowxy(m),eye)for m in [a,b]])
            if max(26,u)<min(63,v) and (v-u)*units_per_degree>100 and v-u<90:
                v1_omission.append(dict(field='26..63',eye=cam,run=h,S0=a['station'],S1=b['station'],lower=round(u,5),upper=round(v,5)))
            if cam=='Jetty' and v-u<90:
                if max(59,u)<min(123,v) and (v-u)*2266/64>100:
                    v1_omission.append(dict(field='59..123',eye=cam,run=h,S0=a['station'],S1=b['station'],lower=round(u,5),upper=round(v,5)))
                if max(9,u)<min(68,v):assert (v-u)*1538/59<100
    table('Bearings.csv',rows)
    table('DrawOnly.csv',v1_omission)
    assert len([r for r in v1_omission if r['eye']=='Jetty'and r['field']=='26..63'])==7
    assert len([r for r in v1_omission if r['eye']=='SurveyReveal'])==0
    return byname
def audit():
    checks=read(OUT/'Bake.json')
    assert all(q['least_embed']>.58 for q in checks['substrate']['sections'])
    ties=arms()
    assert read(OUT/'Overlay.json')==origin_plan()
    m=read(PRIOR/'Checks.json')
    for name,k in m['schedule_sha256'].items():
        assert k==sha(PLAN/name)
    inp=[PRIOR/'03-Descent.svg',PRIOR/'profile.py',PRIOR/'pen.py',PRIOR/'approach.py',PRIOR/'Checks.json',
         PLAN/'Curtain.csv',PLAN/'Towers.csv',PLAN/'Roofs.json',SITE/'Barrier.json',SITE/'Bank.csv',SITE/'Eyes.json']
    report=dict(source_hashes={str(p.relative_to(SITE.parent)).replace('\\','/'):sha(p) for p in inp},
       station_interval=END[-1][0]['station']-END[1][0]['station'],end_chord=round(float(norm(rowxy(END[-1][0])-rowxy(END[1][0]))),6),
       reservation='This is a station interval. Preserve the six returns and tower within it.',
       seams=continuity(),clearances_m=safety(),sightlines=projected())
    emit('Audit.json',report)
    for k in ['seams','clearances_m']:print(k,report[k])
    print('SurveyReveal',report['sightlines']['SurveyReveal'])
    print('Jetty',report['sightlines']['Jetty'])
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--city',type=Path)
    root=parser.parse_args().city
    emit('Overlay.json',origin_plan())
    table('Ends.csv',[z for q in arms() for z in q['sections']])
    if root:ramps(root)
    audit()

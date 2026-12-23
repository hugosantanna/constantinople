"""Witness checks on the 2D handoff. No claim of camera, GPU or lighting acceptance."""
from folio import *
from PIL import Image
import xml.etree.ElementTree as ET
import re
def small_selection():
    # Keep actual roof controls on newly exposed angular crests.
    # These are scalar and plan references for the small trial, not new plots.
    a=np.array([r['xy'] for r in PLOTS])
    ridge=np.array([r['h_ridge']for r in PLOTS])
    scores=np.zeros(len(a))
    for name in ['Jetty','West','East','Saddle','Step','SurveyReveal','SurveyGlimpse','SurveyRidge']:
        b=EYES[name]
        p=a-b[:2]
        yaw=np.degrees(np.arctan2(p[:,1],p[:,0]))
        yaw=np.where(yaw< -50,yaw+360,yaw)
        pitch=np.arctan2(ridge-b[2],np.linalg.norm(p,axis=1))
        bins=np.floor(yaw/.39)
        mask=(yaw>=-5)&(yaw<=165)
        if name.startswith('Survey'):mask&=(yaw>=14)&(yaw<=101)
        top={}
        for i in np.where(mask)[0][np.argsort(-pitch[mask])]:
            if bins[i] in top:continue
            top[bins[i]]=i
            scores[i]+=1.+(0.5 if 18<=yaw[i]<=84 else 0.)
    trace=[i for i,q in enumerate(PLOTS)if q['role']=='trace']
    crest=[i for i,q in enumerate(PLOTS)if q['role']=='crest']
    crest.sort(key=lambda i:(-scores[i],PLOTS[i]['inland_m'],PLOTS[i]['key']))
    fill=[i for i,q in enumerate(PLOTS)if q['role']=='fill'and q['inland_m']<430]
    # Distribute infill along the working reach and leave the headland quiet.
    fill.sort(key=lambda i: (not 3400<PLOTS[i]['bank_s']<4750,
        PLOTS[i]['inland_m']>160,-scores[i],-ridge[i]))
    groups=set()
    keep=[]
    for i in fill:
        t=PLOTS[i]
        k=int(t['bank_s']/26),int(t['inland_m']/74)
        if k in groups:continue
        groups.add(k);keep.append(i)
        if len(keep)>=100:break
    selected=trace+crest[:800-len(trace)]+keep
    table(S/'Trial.csv','key role inland_m station_m',[(PLOTS[i]['key'],PLOTS[i]['role'],PLOTS[i]['inland_m'],PLOTS[i]['bank_s'])for i in selected])
    return dict(Counter(PLOTS[i]['role']for i in selected))
def section():
    # Compute the actual crossing station and drawable cut through the curtain.
    a=np.array([[r['from_eye'],r['h']]for r in typed('SectionHagia',{})])
    z=float(np.interp(0,a[220:250,1],a[220:250,0]))
    ln=LineString([EYE[:2],[0,0]])
    p=Point(EYE[:2])
    for l,r in zip(NODES,NODES[1:]):
        if l['run']!=r['run']:continue
        segment=LineString([at(l,['x','y']),at(r,['x','y'])])
        if not segment.intersects(ln):continue
        station=segment.intersection(ln);ratio=segment.project(station,normalized=True)
        wall_h=l['crown']+(r['crown']-l['crown'])*ratio
        h=p.distance(station)/ln.length*(59.78-EYE[-1])+EYE[-1]
        return dict(shore_m=round(z,3),cut_yards=[k for k,g in BUILT.items()if g.intersects(ln)],
                    towers=[k for k,g in STAND.items()if g.intersects(ln)],
                    centre_curtain_m=round(p.distance(station),4),curtain_h=round(wall_h,4),
                    clearance_to_h59p78_m=round(h-wall_h,4))
    raise ValueError('Missing wall crossing')
def lights():
    L=[]
    for k,b in EYES.items():
        for row in LAMPS:
            target=np.array([row['x'],row['y'],row['h']])
            line=LineString([b[:2],target[:2]])
            # The source contour array holds game ground every 8 m.
            t=np.linspace(.02,.998,420)[:,None];points=b+(target-b)*t
            h=float(min(points[:,2]-terrain(points[:,:2])))
            paths=[k for k,c in {**BUILT,**WALL,**STAND,**BOATS}.items() if line.intersects(c)and k!=row['host']]
            yaw,pitch,r=ray(target,b)
            L.append((k,row['id'],round(yaw,4),round(pitch,4),round(r,2),round(h,3),' '.join(paths)))
    table(S/'LampViews.csv','origin id yaw pitch metres min_h_above_ground crossed_plans',L)
    return [r[1]for r in L if r[0]=='Jetty' and r[5]<0]
def validate():
    tower=[dict(r,gate=r['gate']=='True')for r in TOWERS]
    out=distances(LOTS,NODES,tower,LAMPS)
    assert len(BAR)==234 and out['barrier_clearance']['clear_m']>=18.29
    assert out['axis_or_dimension_max_error']<.0002 and out['largest_lamp_error_px']<.02
    assert min(out[k]['clear_m']for k in ['plinth_to_wall','plinth_to_tower','plinths','boats','boats_to_pier'])>0.
    assert len({q['key']for q in PLOTS})==len(PLOTS) and all(q['h_foot']<q['h_eaves']<q['h_ridge'] for q in PLOTS)
    assert len({t['id']for t in LAMPS})==len(LAMPS)
    assert max(abs(METRIC['hero']-EYE))<.0001
    parts=read(S/'Setout.json')
    assert np.allclose(np.array(parts['jetty_blender'])*[1,-1,1],EYE,rtol=0,atol=1e-7)
    assert parts['water_game_Z']==WATER and parts['stage']['top_H']==HDECK and parts['apron']['top_H']==HAP
    assert parts['stage']['front_V']==VDECK and parts['apron']['front_V']==VAP
    assert all(abs(f['h']-parts['lamp']['post_wick_H' if f['anchor']=='post' else 'gate_wick_H'])<.0001 for f in LAMPS)
    assert parts['lamp']['night_hero']+parts['lamp']['night_other']+parts['lamp']['reserve_off']==[l['id']for l in LAMPS]
    assert all(r['span']==parts['gate'if r['gate']else'ordinary_tower']['width'] for r in tower)
    assert all(n['width']==parts['curtain']['depth'] for n in NODES)
    assert all(x['apron_back']==parts['apron']['U2_D1_back_V'if k in ['U2','D1']else'standard_back_V']for k,x in LOTS.items())
    out['controls']=dict(grounds=METRIC['ground_sample_check'],plots=dict(Counter(q['role']for q in PLOTS)),groves=len(GROVES),relief=len(rows('Relief')),profile_columns=len(PROFILE))
    out['trial_roofs']=small_selection()
    out['cut']=section()
    out['jetty_terrain_masks']=lights()
    assert out['jetty_terrain_masks']==['L14','L15']
    out['counts']['primary_lamps']=9
    out['counts']['wing_lamps']=4
    out['counts']['reserve_lamps']=2
    out['counts']['barrier_envelopes']=len(BAR)
    t={};gutters=[]
    for k,r in LOTS.items():
        s=r['station'];u,v=frame(s)
        assert max(abs(coast(s)-r['origin']))<.0001
        assert all(BUILT[k].is_valid for k in LOTS)
        for z in r['sheds']:
            a,b=z['u0']-.28,z['u1']+.28
            f,j=z['front']-.28,z['front']+z['depth']+.28
            assert f>=VAP and j<=r['apron_back'] and a>=-r['span']/2 and b<=r['stair_u']-1.2
            assert z['eave']>HAP+z['door_height']
            t[z['id']]=Polygon(loop(s,a,b,f,j))
        for h in r['posts']:
            if h['h']<4.4:continue
            lamp=next(l for l in LAMPS if l['host']==k and l['u']==h['u'])
            err=pos(s,h['u'],h['v'])-np.array([lamp['x'],lamp['y']])
            assert np.linalg.norm(err)<.00015 and abs(h['h']+.45-lamp['h'])<.0001
    out['clear_eaves']=gap(t,t)
    assert out['clear_eaves']['clear_m']>.25
    upper=[w for w in csv.DictReader(open(SITE/'UpperHorn.csv'))if 165<=float(w['angle_deg'])<=187]
    out['upper_horn']=dict(samples=len(upper),trees_and_brush=sum(w['model'].startswith(('DistantTree','SykaiBush'))for w in upper),at_40_125m=sum(40<float(w['metres'])<125 for w in upper))
    out['context_only']=['Near-bank vegetation','Jetty','Moving Lateen','Ocean','Sky','Barrier']
    r=[q for q in PLOTS if q['source']=='Scenery']
    out['scenery_plots']=len(r)
    sketches=SITE.parent/'sketches'/'v1'
    expected=['943012ade5db240ff21d9fd0b8d30daab065f2184cc9f9ef97d400fd7fe3e919','a46af8db6ce95a0f95f0ddaf7c478a7e4c16607c378739b2519ab109106b1386']
    inputs={str(p.relative_to(SITE.parent)).replace('\\','/'):sha(p)for p in sorted(SITE.glob('*'))if p.suffix in ('.json','.csv','.png','.py','.cpp')}
    for i,t in enumerate(['B-Day','B-Night']):
        h=sha(sketches/(t+'.png'));assert h==expected[i]
        inputs['sketches/v1/'+t+'.png']=h
    out['input_sha256']=inputs
    tickets={}
    for path in sorted(BASE.glob('[0-9][0-9]-*.svg')):
        root=ET.parse(path).getroot();assert root.attrib['viewBox']=='0 0 2400 1600'
        assert not re.search(r'(?i)\b(?:nan|inf)\b',path.read_text(encoding='utf8'))
        ids=[q.attrib['id']for q in root.iter() if 'id' in q.attrib]; assert len(ids)==len(set(ids))
        assert not any(q.tag.endswith('image')for q in root.iter())
        tickets[path.name]=sha(path)
        for folder,w in [(BASE,3000),(BASE/'proof',1500)]:
            px=folder/(path.stem+'.png');im=Image.open(px)
            assert im.size==(w,2*w//3);im.verify()
            tickets[str(px.relative_to(BASE)).replace('\\','/')]=sha(px)
    assert len(tickets)==21
    out['sheet_sha256']=tickets
    out['schedule_sha256']={p.name:sha(p)for p in sorted(S.glob('*'))}
    emit(BASE/'Checks.json',out)
    print('Verified 7 editable drawings, 14 raster proofs, two unchanged approved proposals.')
    for key in ['counts','trial_roofs','cut','clear_eaves','upper_horn']:print(key,out[key])
if __name__=='__main__':validate()

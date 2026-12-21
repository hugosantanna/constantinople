"""Export and verify portable metre schedules from the same XY working drawings."""
from harbour import *
import hashlib,xml.etree.ElementTree as ET
from PIL import Image
def fileref(p):
 return hashlib.sha256(p.read_bytes()).hexdigest()
def result():
 export_road();export_site()
 checks=dict(audit)
 main=[{k:v for k,v in b.items()if k not in ['wall_plan','roof_plan']} for b in buildings]
 front_count=0
 assert floorzone.geom_type=='Polygon'
 for b in buildings:
  assert not b['wall_plan'].intersection(floorzone).area>1e-5,(b['id'],'overlap')
  for o in openings:
   if o['kit']!=b['kit'] or o['sill']>0:continue
   front_count+=1
   for u in np.linspace(-o['clear_width']*.5,o['clear_width']*.5,21):
    d=o['offset']+u
    p0=Point(b['centre_xy'][0]+d,b['front']+.04)if o['face']=='+Y'else Point(b['left']-.04,b['centre_xy'][1]+d)
    assert floorzone.covers(p0),(b['id'],o['kind'],'ungrounded')
 for b in main:
  if b['kit']in ['H','R']:
   st=stairs[b['kit']]
   assert abs((st['startX']-st['endX'])-(st['n']-1)*st['going'])<1e-6
   assert abs(st['rise']*st['n']-b['storey'])<1e-6
   assert b['width']*.5-.45-st['startX']>=1.04
   assert b['width']*.5-.28+st['endX']>1.04
  assert abs(b['ridge']+b['ffl']-b['ridge_z'])<1e-7
  for k,p0 in enumerate(b['corners_bank']):assert np.linalg.norm(np.array(loc(*p0))-b['wall_xy'][k])<1e-5
 assert turnenv.within(access) and turnenv.within(quay)
 assert not checks['trees_for_review'] and not checks['cross_route_wall_intersections'] and not checks['opening_issues']
 assert checks['max_descent_pct']<10 and checks['max_climb_pct']<.0001 and checks['road_edge_to_eave_m']>.9
 assert min(checks['landing_clearances_m'].values())>4
 assert checks['grade_mismatch_at_crossings_m']<1e-5
 for n,(a,b) in enumerate(zip(street,crosses)):
  assert abs(a['lower']+a['risers']*a['rise']-a['upper'])<1e-7
  assert abs(a['first_y']-a['top_y']-a['goings']*a['going'])<1e-6
  assert abs(b['z']-a['upper'])<1e-7
  assert a['top_y']>b['y']+b['width']*.5 and b['y']-b['width']*.5>a['first_y']-10
 assert abs(float(profile(length))-1.84)<1e-6
 assert float(profile(0))==ridge[-1,3]
 assert abs(float(profile(0,1))*100-ridge[-1,4])<1e-5
 checks.update(ground_openings_tested=front_count,opening_samples_each=21,one_paved_network=True,upper_path_m=roundmetric(trail_s[-1]),upper_path_join_bank_uvz=[*pt(*bank(*trailxy[-1])),roundmetric(trailz[-1])],upper_path_average_pct=roundmetric(100*(trailz[-1]-trailz[0])/trail_s[-1]),upper_path_max_pct=roundmetric(100*max(np.diff(trailz)/np.diff(trail_s))),walk_spur_end_clear_of_west=True,horse_test=dict(poses=len(turnxy),proxy_length=2.6,proxy_width=1.50,min_swept_margin_m=roundmetric(turnenv.distance(access.boundary)),min_path_radius_m=roundmetric(turnradius),min_swept_quay_margin_m=roundmetric(turnenv.distance(quay.boundary))),physical_tests='Geometric only. No game collision, expanded mesh verification, navigation, camera or physics test.')
 finished=dict(units='metres',axes=dict(x='along shore to right',y='seaward',Z='above model water',basis='U,V = (-72,-42) + R(+28 degrees) * (X,Y). R positive clockwise with V down on plan. Keep bank coordinates and local coordinates distinct.',right_handed_art_space='Use X, -Y, Z for a right-handed Z-up drawing frame, then apply the project conversion once. Place local XY origin on west stage pivot, not the geometric centre of new buildings. Do not parent the existing jetty.'),buildings=main,openings= openings,opening_key='All face offsets relative to plan centre in X on +Y and -Y, or Y on +X and -X. Sills and heads relative to the ground-level threshold. Shift M2 and W3 upper +Y windows onto outer oriel plane.',building_stairs=stairs,projecting_elements=extras,frame_post_centres=posts,frames=dict(B1=dict(post=[.24,.24],centres_Y=3.6,tie=[.30,.24],brace=.16,bearing_stone=[.42,.42,.20],end_screen='-Y only'),S2=dict(post=[.24,.24],tie=[.30,.24],brace=.16,bearing_stone=[.42,.42,.20],end_screen='-Y only')),canopy=canopy,racks=racks,workfaces_xy={k:outlines(g)for k,g in workfaces.items()if k!='horse'},streets=crosses,market_stair=street,landing=pier,launch=slipway,quay=dict(front_xy=quayfront,ffl=1.84,quay_curb_depth=.88,quay_foot_z=-.81),western_foot_lane_yz=westkn,upper_foot_path_xyz=[[roundmetric(u),roundmetric(v),roundmetric(h)]for (u,v),h in zip(trailxy,trailz)],foot_spur_xyz=walkmarks,pack_lane=dict(clear_width=4,clear_height=4,samples='PackSetout.csv',turn=[-45.60,-5.70,1.84],turn_radius=5.50,swing='HorseTurn.csv',vertical_hermite_knots_s_z_dzds=[[roundmetric(x),roundmetric(h),round(float(t),7)]for x,h,t in zip(kn,kz,ks)]),scenery='SceneryActions.csv',protected_hulls='BankFootprints.json',input_sha256={p.name:fileref(p)for p in sorted(site.iterdir())if p.is_file()})
 jsonout('HarbourSetout.json',finished)
 jsonout('Checks.json',checks)
 cols=['id','use','kit','left','front','right','rear','width','depth','ffl','wall','storey','upper_wall','eaves','pitch','overhang','form','ridge_z']
 csvout('Buildings.csv',cols+['centre_bank_u','centre_bank_v','yaw_deg_in_bank'],[[b[i]for i in cols]+[*b['centre_bank'],28]for b in main])
 csvout('Openings.csv',list(openings[0].keys()),[list(o.values())for o in openings])
 csvout('HorseTurn.csv',['pose','x','y','yaw_from_x_deg','centre_bank_u','centre_bank_v','ffl'],[[i,*pt(*p0),roundmetric(ang),*pt(*bank(*p0)),1.84]for i,(p0,ang)in enumerate(zip(turnxy,turnyaw))])
 csvout('SceneryActions.csv',['input_component_or_csv_row','proposed_local_treatment','quay_X','quay_Y','screening_radius_m'],actions)
 csvout('StairLevels.csv',['flight','riser','X_left','X_right','Y','Z_low','Z_high'],[[st['id'],i+1,-64,-59,round(st['first_y']-i*.38,2),round(st['lower']+i*.14,2),round(st['lower']+(i+1)*.14,2)]for st in street for i in range(6)])
 # Export geometric cut masks. The holes are protected areas and must be subtracted.
 def masked(g):return dict(outside=[pt(*bank(*p))for p in g.exterior.coords],holes=[[pt(*bank(*p))for p in ring.coords]for ring in g.interiors])
 jsonout('WorkLimits.json',dict(frame='bank U,V metres',mask=[masked(g)for g in shp.get_parts(disturbed)],shoulder=.65,roof_margin=.40,mode='only review components in SceneryActions.csv inside these contours, respect holes and protected objects'))
 sheets=sorted(root.glob('[0-9][0-9]-*.svg'));assert len(sheets)==8
 for s0 in sheets:
  n=ET.parse(s0).getroot();assert n.attrib['viewBox']=='0 0 2400 1680'
  with Image.open(s0.with_suffix('.png'))as f:assert f.size==(3000,2100);f.verify()
 print(len(sheets),'SVG / PNG pairs verified.',front_count,'ground openings meet a paved surface.',len(actions),'affected components.')
 print(checks['horse_test'])
 print(checks['masks'])
 print('Current top link max grade',checks['upper_path_max_pct'])
if __name__=='__main__':result()

"""Issue 2 portable set-out, 2D clearance and grade checks. No model dependencies."""
from audit import *
from swing import leafs,low,swing_checks
import xml.etree.ElementTree as ET
from PIL import Image
def fileref(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def uvpoly(g):return [arr([bank(*p)for p in loop])for loop in outlines(g)]
def fileseq():
 cols=['id','X1','Y1','Z1','X2','Y2','Z2','delta_X','delta_Y','delta_Z','clockwise_plan_deg','Rz_Blender_deg','U2','V2','clockwise_bank_deg','reason']
 m=[];trs=[];pw={}
 for k,b in by.items():
  x,y,a,reason=anchors[k];u,v=bank(x,y);x0,y0=b['centre_xy'];h=b['ffl']
  vals=[k,x0,y0,h,x,y,h,round(x-x0,5),round(y-y0,5),0,a,-a,*pt(u,v),28+a,reason]
  trs.append(vals)
  cos0=cos(radians(a));sin0=sin(radians(a))
  pw[k]=dict(zip(cols,vals));pw[k]['Blender_plan_affine_2x3']=arr([[cos0,sin0,x-cos0*x0+sin0*y0],[-sin0,cos0,-y+sin0*x0+cos0*y0]])
  p=np.array(corners(k));w,d=np.linalg.norm(np.diff(p,axis=0),axis=1)[:2]
  assert abs(w-b['width'])<1e-6 and abs(d-b['depth'])<1e-6 and abs(np.linalg.det(np.array(pw[k]['Blender_plan_affine_2x3'])[:,:2])-1)<2e-6
  for q in b['wall_xy']:
   X,Y=T(k,*q);v0=np.array(pw[k]['Blender_plan_affine_2x3'])@np.array([q[0],-q[1],1.])
   assert np.linalg.norm(v0-[X,-Y])<.00015
   assert np.linalg.norm(np.array(loc(*bank(X,Y)))-[X,Y])<1e-8
  use={s:r for s,r in b.items() if s not in ('left','rear','front','right','wall_plan','roof_plan','centre_xy','centre_bank','building_yaw_from_bank_deg','wall_xy','corners_bank')}
  use.update(centre_xy=[x,y],centre_bank=pt(u,v),building_yaw_from_bank_deg=28+a,plan_cw_deg=a,wall_xy=arr(p),corners_bank=arr([bank(*t)for t in p]),roof_xy=arr(ring(G2(k,b['roof_plan']))))
  m.append(use)
 csvout('Transforms.csv',cols,trs)
 return m,pw
def surface_data():
 extra={'A-link':(trail,trailheight,'Upper footpath. Retain centreline and tie to old track.'),'F-link':(shorewalk,shorez,'Fishing spur. Keep final transition free.'),'Berth':(jetty,pierheight,'0.52 descent over first 5.20, level after Y=9.20')}
 surface={}
 for k,(g,h,t)in {**patches,**extra}.items():
  surface[k]=dict(description=t,components=[dict(outline_xy=arr(ring(poly)),boundary_xyz=arr([(x,y,h(x,y))for x,y in shp.segmentize(poly,.20).exterior.coords]))for poly in shp.get_parts(g)])
 jsonout('SurfaceLoops.json',dict(units='quay xy and game z, metres',loops=surface,notes='XY outline controls plan. Sampled Z guides edges. Use exact grade functions in streets.py on interior vertices and both edges, cut collar lines at x=-49,-42.20 for pack blends. Do not cap concave loops with quads. Road from PackSetout, stair from StairLevels.',west_drain_xyz=joints,hide_path_xy=arr(hide_axis.coords),hide_grade_distance_z=[[0,2.15],[2.28,2.15],[hide_axis.length-1.86,3.52],[hide_axis.length,3.52]],shore_spur_xyz=walkmarks))
def checks2():
 checks=dict(audit)
 for b in buildings:
  if b['kit']in ['H','R']:
   st=stairs[b['kit']]
   assert abs((st['startX']-st['endX'])-(st['n']-1)*st['going'])<1e-6
   assert abs(st['rise']*st['n']-b['storey'])<1e-6
   assert b['width']*.5-.45-st['startX']>=1.04
   assert b['width']*.5-.28+st['endX']>1.04
  assert abs(b['ridge']+b['ffl']-b['ridge_z'])<1e-7
  for k,p0 in enumerate(b['corners_bank']):assert np.linalg.norm(np.array(loc(*p0))-b['wall_xy'][k])<1e-5
 assert turnenv.within(access) and turnenv.within(landing.union(road))
 assert not checks['trees_for_review'] and not checks['cross_route_wall_intersections'] and not checks['opening_issues']
 assert checks['max_descent_pct']<10 and checks['max_climb_pct']<.0001 and checks['road_edge_to_eave_m']>.60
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
 checks.update(ground_openings_tested=len(doors),landing_tests='full plan area plus a 0.40 m walking radius spine',one_paved_network=True,upper_path_m=roundmetric(trail_s[-1]),upper_path_join_bank_uvz=[*pt(*bank(*trailxy[-1])),roundmetric(trailz[-1])],upper_path_average_pct=roundmetric(100*(trailz[-1]-trailz[0])/trail_s[-1]),upper_path_max_pct=roundmetric(100*max(np.diff(trailz)/np.diff(trail_s))),walk_spur_end_clear_of_west=True,horse_test=dict(poses=len(turnxy),proxy_length=2.6,proxy_width=1.50,min_swept_margin_m=roundmetric(turnenv.distance(access.boundary)),min_path_radius_m=roundmetric(turnradius),min_swept_quay_margin_m=roundmetric(turnenv.distance(landing.union(road).boundary))),physical_tests='Geometric only. No game collision, expanded mesh verification, navigation, camera or physics test.')

 assert paving.geom_type=='Polygon' and paving.is_valid
 assert not rigids.intersects(walk.union(access))
 assert walk.distance(roofs)>.5 and access.distance(roofs)>.6
 assert all(landing.buffer(.00001).covers(marine[k])or walls['B1'].covers(marine[k])for k in ['NewHull','SkiffRepair'])
 assert min(marine[k].distance(jetty.union(landing))for k in ['Coaster','Skiff'])>.60
 assert len(doors)==19
 assert min((tp.distance(work)-r)for i,k,tp,r in trees)>.10
 assert all(g.distance(work)>0 for i,k,g in standins)
 for name,(k,g,u)in pockets.items():
  assert patches[k][0].buffer(.000001).covers(g)
 for name,ps in racks2.items():
  for a,b in ps:assert patches['Silk'if name=='silk'else'T1 yard'][0].covers(LineString([a,b]).buffer(.50))
 for a,b in combinations(patches,2):assert patches[a][0].intersection(patches[b][0]).area<2e-5,(a,b)
 lf,mg,mp=swing_checks()
 assert len(lf)==94 and mg>1.70 and mp[0]>.22
 assert min(min(j[-4:-1])for j in lf)>.5
 assert low.distance(rigids)>.22
 assert all(low.distance(o['landing'])>.50 for o in doors)
 csvout('SwingChecks.csv',['tag','leaf','local_face','hinge_end','hinge_X','hinge_Y','limit_deg','sill','head','to_adjacent_shell','to_stair','to_pack','to_back_link','plan_gap_to_props_ignore_if_above'],lf)
 checks['leaf_test']=dict(count=len(lf),sweep_step_degrees=1,hardware_allowance_m=.077,nearest_adjacent_shell=roundmetric(mg),min_low_leaf_to_work=roundmetric(mp[0]),nearest_low_leaf=mp[1],min_stair=roundmetric(min(j[-4]for j in lf)),min_pack=roundmetric(min(j[-3]for j in lf)),min_old_link=roundmetric(min(j[-2]for j in lf)),exclusions='same-building details, interiors and high shutter overlap with lower objects require visual and model checks')
 net=max(shp.get_parts(public.difference(low).buffer(-.40)),key=lambda g:g.area)
 labels={'B1 threshold':(-80.70,-12.60),'S2 open floor':(-19.03,-46.72),'quay spur':(-10.60,-7.90),'berth':(-61.50,14.00),'ridge tie 1 m in':rxy[4],'old lane 0.85 m in':trailxy[-8],'turn':(-45.6,-5.7)}
 for i,(x,y,h)in enumerate(joints):labels['drain '+str(i)]=(x,y) if i!=9 else (x,y+.55)
 for k,p0 in labels.items():assert net.covers(Point(*p0)),(k,p0,net.distance(Point(*p0)))
 res=[]
 for o in doors:
  k=o['tag'];g=o['landing'];ax,ay=aim(o);passage=Point(ax,ay)
  assert net.covers(passage)and g.intersection(rigids).area<1e-6 and paving.buffer(.000002).covers(g)
  assert all(v.distance(g)>.15 for j,v in walls.items()if j!=k)
  cover=[(p,f)for p,(poly,f,txt)in patches.items()if poly.buffer(.000002).covers(g)]
  assert len(cover)==1,(k,cover)
  name,f=cover[0];error=max(abs(f(x,y)-o['sill'])for x,y in shp.get_coordinates(shp.segmentize(g,.08)))
  assert error<.000001,(k,error)
  res.append([k,o['kind'],name,*pt(*o['centre']),*pt(ax,ay),o['width'],.95 if o['face']=='-X'else 1.20,o['sill'],roundmetric(error),roundmetric(g.distance(rigids)),roundmetric(passage.distance(public.difference(low).boundary))])
 csvout('DoorLandings.csv',['tag','type','apron','sill_X','sill_Y','aim_X','aim_Y','clear_width','approach_depth','FFL','max_level_gap','min_prop_margin','aim_margin'],res)
 joins=[];errs=[]
 for name,(g,f,n)in patches.items():
  assert g.intersection(walk.union(road)).area<.00002,(name,'overlap')
  if name not in ('B1 floor','S2 floor'):assert g.intersection(allwalls).area<.00002,(name,'wall')
  for other,target,zz in [('Road',road,lambda x,y:roadz(y)),('Stair',walk,stepheight),('Link',trail,trailheight),('Shore',shorewalk,shorez),('Berth',jetty,pierheight),*[(m,q,t)for m,(q,t,_)in patches.items()if m>name]]:
   if target.distance(g)>.000005:continue
   edge0=g.boundary.intersection(target.buffer(.000002));arr0=shp.get_coordinates(shp.segmentize(edge0,.08))
   if edge0.length<.005:continue
   dif=max(abs(f(x,y)-zz(x,y))for x,y in arr0)
   joins.append([name,other,roundmetric(edge0.length),round(dif,6)])
   if dif>.00005:errs.append(joins[-1])
 assert not errs,errs
 assert max(abs(trailheight(x,-57.5)-5.2)for x in np.linspace(-63.18,-60.12,101))<1e-6
 assert abs(trailz[-1]-L(*trailxy[-1]))<1e-6 and oldlane.distance(Point(*trailxy[-1]))<1e-6
 assert abs(pierheight(0,9.2)-1.32)<1e-6 and abs(pierheight(0,4)-1.84)<1e-6
 csvout('SeamChecks.csv',['A','B','sampled_contact_m','max_difference_m'],joins)
 results=[];ridges=[];maxcut=[]
 for k,b in by.items():
  t=b['overhang'];ww=b['width']/2+t;dd=b['depth']/2+t
  if b['form']=='long gable':p0=rel(k,0,-dd);p1=rel(k,0,dd)
  else:r=ww-dd if b['form']=='hip'else ww;p0=rel(k,-r,0);p1=rel(k,r,0)
  assert abs(b['ridge_z']-(b['ffl']+b['eaves']+b['pitch']*(ww if b['form']=='long gable'else dd)))<.00001
  ridges.append([k,*pt(*p0),*pt(*p1),b['ridge_z'],roundmetric(dist(p0,p1))])
  d0=[(other,shells[k].distance(shells[other]))for other in by if other!=k]
  j0,dist0=min(d0,key=lambda t:t[1]);assert dist0>1.8
  results.append([k,j0,roundmetric(dist0),*[roundmetric(shells[k].distance(z0)) for z0 in (walk,access,trail,oldlane)],*next(t[1:]for t in audit['wall_cut_fill']if t[0]==k)])
 csvout('RidgeLines.csv',['id','x_start','y_start','x_end','y_end','ridge_z','length'],ridges)
 csvout('Clearances.csv',['id','nearest','gap_overhang','to_stair','to_pack','to_rear_link','to_old_lane','wall_min_fill_positive','wall_max_fill_positive'],results)
 # Confirm a clear axle from the landing to the first tread and keep any cheeks beyond the tread.
 quay_axis=box(-64,-16,-59,3.18)
 berth_axis=box(-62.70,4,-60.3,15.20)
 assert not quay_axis.intersects(rigids) and landing.buffer(.00001).covers(quay_axis)
 assert berth_axis.distance(rigids)>.015
 csvout('Cheeks.csv',['row','min_X','max_X','toe_Y','end_Y','next_street_min_depth_Y','next_street_max_depth_Y'],cheek_rows)
 assert all(g[0].intersection(cheeks).area<1e-5 for g in patches.values())
 assert cheeks.distance(roofs)>.18 and cheeks.distance(rigids)>.15
 assert all(o['landing'].intersection(cheeks).area<.00001 for o in doors)
 checks['stair_and_shore']=dict(stair_flights=len(street),market_risers=24,quay_axis_m=5,berth_axis_m=2.40,cheek_width_m=.30,cheek_to_overhang=roundmetric(cheeks.distance(roofs)),cheek_to_staging=roundmetric(cheeks.distance(rigids)),old_track_join=roundmetric(oldlane.distance(Point(*trailxy[-1]))))
 checks.update(continuous_pedestrian_net=dict(radius=.40,aims=len(res),terminals={k:pt(*v)for k,v in labels.items()},area_m2=roundmetric(net.area)),roof_and_attachments_minimum=roundmetric(min(d[2]for d in results)),seams_tested=len(joins),highest_seam_error_m=max(j[3]for j in joins),worst_drain_grade_pct=roundmetric(max(abs((z1-z0)/(y1-y0))*100 for (x0,y0,z0),(x1,y1,z1)in zip(joints,joints[1:]))),hide_grade_pct=roundmetric(137/(hide_axis.length-4.14)),nearest_tree_reserve_to_work_m=min((roundmetric(pt0.distance(work)-r),i)for i,k,pt0,r in trees),hitch_reserve_to_pack_m=roundmetric(staging['hitch'].distance(access)),pier_fall_m=.52,pier_grade_pct=10,marine_to_berth_m={k:roundmetric(marine[k].distance(jetty))for k in ['Coaster','Skiff']},rotation_range_plan_deg=[-23,21],fixed=['M1','B1'],max_cut_at_wall=roundmetric(-min(j[1]for j in audit['wall_cut_fill'])),max_fill_at_wall=roundmetric(max(j[2]for j in audit['wall_cut_fill'])),roof_margin_to_old_lane=roundmetric(roofs.distance(oldlane)))
 return checks
def exports():
 main,transforms=fileseq()
 checks=checks2()
 surface_data()
 jsonout('Checks.json',checks)
 export_road()
 csvout('HorseTurn.csv',['pose','x','y','yaw_from_x_deg','centre_bank_u','centre_bank_v','ffl'],[[i,*pt(*p0),roundmetric(ang),*pt(*bank(*p0)),1.84]for i,(p0,ang)in enumerate(zip(turnxy,turnyaw))])
 csvout('SceneryActions.csv',['input_component_or_csv_row','proposed_local_treatment','quay_X','quay_Y','screening_radius_m'],actions)
 csvout('StairLevels.csv',['flight','riser','X_left','X_right','Y','Z_low','Z_high'],[[st['id'],i+1,-64,-59,round(st['first_y']-i*.38,2),round(st['lower']+i*.14,2),round(st['lower']+(i+1)*.14,2)]for st in street for i in range(6)])
 # Export geometric cut masks. The holes are protected areas and must be subtracted.
 def masked(g):return dict(outside=[pt(*bank(*p))for p in g.exterior.coords],holes=[[pt(*bank(*p))for p in ring.coords]for ring in g.interiors])
 jsonout('WorkLimits.json',dict(frame='bank U,V metres',mask=[masked(g)for g in shp.get_parts(work)],shoulder=.65,roof_margin=.40,mode='only review components in SceneryActions.csv inside these contours, respect holes and protected objects'))

 cols=['id','use','kit','width','depth','ffl','wall','storey','upper_wall','eaves','pitch','overhang','form','ridge_z']
 csvout('Buildings.csv',cols+['centre_x','centre_y','centre_bank_u','centre_bank_v','plan_cw','bank_cw'],[[b[i]for i in cols]+[*b['centre_xy'],*b['centre_bank'],b['plan_cw_deg'],b['building_yaw_from_bank_deg']]for b in main])
 csvout('Openings.csv',list(openings[0].keys()),[list(o.values())for o in openings])
 csvout('OpeningPositions.csv',['id','opening','face','left_X','left_Y','right_X','right_Y','sill_Z','head_Z','width'],[[o['tag'],o['kind'],o['face'],*pt(*o['ends'][0]),*pt(*o['ends'][1]),roundmetric(o['sill']),roundmetric(o['head']),o['width']]for o in openings_world()])
 footprints=dict(units='bank metres, U right, V seaward, Z model sea',origin_bank=[-72,-42],yaw=28,main_roofs={k:uvpoly(G2(k,b['roof_plan']))[0]for k,b in by.items()},walls={k:uvpoly(w)[0]for k,w in walls.items()},extra_roofs={k:uvpoly(g)[0]for k,g in E.items()},shade=uvpoly(shade)[0],porch=uvpoly(porch)[0],cooper=uvpoly(hood)[0],quay=uvpoly(landing)[0],turn=uvpoly(turn)[0],wharf=uvpoly(jetty)[0],hull_slip=uvpoly(slip)[0],stair=uvpoly(walk)[0],flights=[uvpoly(box(c['left'],c['top_y'],c['right'],c['first_y']))[0]for c in street],streets=[poly for g in lanes for poly in uvpoly(g)],silk=uvpoly(patches['Silk'][0])[0],top_link=uvpoly(trail)[0],crossing_link=uvpoly(shorewalk)[0],footpaths=[p0 for k in ('D','D0','B1 apron','B2 yard','B3 yard','Hide path','Hitch strip')for p0 in uvpoly(patches[k][0])],drycourt=uvpoly(patches['T1 yard'][0])[0],pack=uvpoly(road)[0],preserve_fort=uvpoly(fort)[0],boat_envelopes={k:uvpoly(g)[0]for k,g in marine.items()})
 jsonout('BankFootprints.json',footprints)
 basis1=[]
 for k,b in by.items():basis1.append({i:j for i,j in b.items()if i not in ['wall_plan','roof_plan']})
 jsonout('ModuleBasis.json',dict(warning='Original unrotated coordinates for reuse before applying Transforms.csv exactly once. Not placement data.',buildings=basis1,projecting_elements=extras,canopy=canopy,frame_post_centres=posts,openings=openings,building_stairs=stairs))
 attachments={}
 for k,e in extras.items():
  a0={i:j for i,j in e.items()if i not in ('bounds','xy','posts')}
  a0.update(xy=arr(ring(E[k])),posts=arr(post_centres.get(k,[])))
  attachments[k]=a0
 c={**canopy,'cooper':{**canopy['cooper'],'edge':arr(ring(hood)),'posts':arr(post_centres['W1'])}}
 finish=dict(issue=2,units='metres',axes=dict(x='along shore right on plan',y='seaward down on plan',Z='above game sea',base='UV = (-72,-42) + R(28) XY, clockwise on the page. Quay origin is existing west stage pivot.',art_space='Blender X = X, Blender Y = -Y. Z stays up. Rotation about Blender Z = negative plan yaw. Apply the bank placement once outside the local assembly.'),buildings=main,rigid_transforms=transforms,module_baseline='ModuleBasis.json',openings=openings,opening_key='Module coordinates about old plan centre. Offsets on local X for +/-Y and on local Y for +/-X. Sills/heads relative to floor. M2 and W3 upper +Y on oriel face. OpeningPositions.csv gives transformed coordinates.',building_stairs=stairs,projecting_elements=attachments,frame_post_centres={k:arr(post_centres[k])for k in posts},frames={k:dict(post=[.24,.24],tie=[.30,.24],brace=.16,bearing_stone=[.42,.42,.20],end_screen='local -Y only')for k in posts},canopy=c,racks={**racks2,'silk_height':2.48,'hide_height':1.87},surface_specs='SurfaceLoops.json',workfaces_xy={k:outlines(g)for k,(g,f,n)in patches.items()},work_pockets={k:dict(patch=n,xy=arr(ring(g)),purpose=u)for k,(n,g,u)in pockets.items()},fixed_reserves={k:arr(ring(g))for k,g in staging.items()},rear_screens={k:arr(ring(g))for k,g in screens.items()},boats_X_Y_Z_cw_beam_length=boats,cheek_lengths='Cheeks.csv',streets=[dict(id=c['id'],y=c['y'],z=c['z'],lane_mouth_width=2.4,polygons_xy=outlines(g))for c,g in zip(crosses,lanes)],market_stair=street,landing=pier,launch=slipway,quay=dict(front_xy=quayfront,ffl=1.84,quay_curb_depth=.88,quay_foot_z=-.81),western_foot_lane_xyz=joints,upper_foot_path_xyz=arr([(*p,z0)for p,z0 in zip(trailxy,trailz)]),foot_spur_xyz=walkmarks,pack_lane=dict(clear_width=4,clear_height=4,samples='PackSetout.csv',turn=[-45.6,-5.7,1.84],turn_radius=5.50,swing='HorseTurn.csv',vertical_hermite_knots_s_z_dzds=[[roundmetric(x),roundmetric(h),round(float(t),7)]for x,h,t in zip(kn,kz,ks)]),scenery='SceneryActions.csv',protected_hulls='BankFootprints.json',input_sha256={p.name:fileref(p)for p in sorted(site.iterdir())if p.is_file()})
 jsonout('HarbourSetout.json',finish)
 print('Ground openings',len(doors),'tested, seams',checks['seams_tested'],'worst mismatch',checks['highest_seam_error_m'])
 print(checks['horse_test'])
 print(checks['masks'],checks['upper_path_max_pct'])
if __name__=='__main__':exports()

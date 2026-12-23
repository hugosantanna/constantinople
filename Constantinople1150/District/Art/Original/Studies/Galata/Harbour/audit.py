"""Geometric review in plan. Binormal distances, ground ties and clear approaches in metres."""
from streets import *
disturbed=work
floorzone=paving
lanes=[merge([patches[s+' '+p][0]for s in tags])for p,tags in [('yard',['M2','W2']),('yard',['M3','W3']),('yard',['M4','W4']),('back',['M','W'])]]
def overlay():
 actions=[]
 for k in ['SykaiGardens','SykaiStones','SykaiPlots']:
  for n0,pol,zz in mesh[k]:
   if pol.intersects(disturbed):
    task='trim garden wall' if k=='SykaiGardens'else 'omit or re-seat shore stone'if k=='SykaiStones'else 'trim plot edge'
    actions.append([n0,task,round(pol.centroid.x,3),round(pol.centroid.y,3),0])
 for i,k,tp,r in bushes:
  if tp.distance(disturbed)<=r:
   actions.append([f'PortPreserve.csv:{i} / {k}','withhold overlapping shrub',round(tp.x,3),round(tp.y,3),round(r,3)])
 return actions
actions=overlay()
def marks():
 # Full cross-level checks use both shoulders as well as the track centre.
 dense=np.linspace(0,length,4001)
 xy=xy_at(dense)
 ds=np.gradient(xy,dense,axis=0);ds/=np.linalg.norm(ds,axis=1)[:,None]
 normal=np.stack([-ds[:,1],ds[:,0]],axis=1)
 dz=profile(dense)
 sweep=[]
 for i in [-2,-1,0,1,2]:
  x,y=(xy+normal*i).T
  u,v=bank(x,y); target=G(np.stack([v,u],axis=1))
  sweep.extend((dz-target).tolist())
 rawd=np.gradient(p,s,axis=0);rmin=1/np.linalg.norm(np.gradient(rawd,s,axis=0),axis=1).max()
 grad=profile(dense,1)
 data=dict(sample_count=len(dense),centre_m=roundmetric(length),uphill_tie_uvz=ridge[-1,1:4].tolist(),uphill_tie_bank_tangent=coords([[(ridge[-1,1]-ridge[-2,1]),(ridge[-1,2]-ridge[-2,2])]])[0],tie_grade_pct=roundmetric(100*profile(0,1)),max_descent_pct=roundmetric(-100*grad.min()),max_climb_pct=roundmetric(100*grad.max()),min_curve_radius_m=roundmetric(rmin),grade_mismatch_at_crossings_m=max([roundmetric(abs(roadz(c['y'])-c['z']))for c in crosses]),peak_cut_m=roundmetric(-min(sweep)),peak_fill_m=roundmetric(max(sweep)),pack_width_m=4,pack_free_height_m=4,turn_diameter_m=11,road_edge_to_eave_m=roundmetric(access.distance(roofs)),near_eave=min([(roundmetric(access.distance(shells[b['id']])),b['id'])for b in buildings]),turn_contained_within_quay=landing.union(road).covers(turn),landing_clearances_m={a:roundmetric(disturbed.distance(geom))for a,geom in [('Kastellion & gear',gates),('west stage',stages[0]),('east stage',stages[1]),('chain axis',chain),('Prospect proxies',unary_union([p for i,k,p in standins])),('SykaiPlots',unary_union([p for i,p,zz in mesh['SykaiPlots']]))]},nearest_roof_to_fort_m=roundmetric(roofs.distance(fort)),nearest_roof_to_west_stage_m=roundmetric(roofs.distance(stages[0])),min_roof_separation_m=min(roundmetric(shells[b['id']].distance(shells[c['id']]))for b,c in combinations(buildings,2)),closest_tree_stem_to_work_m=min((roundmetric(p0.distance(disturbed)),i)for i,k,p0,r in trees),closest_tree_reserve_to_pack_m=min((roundmetric(p0.distance(access)-r),i)for i,k,p0,r in trees),trees_for_review=[dict(row=i,key=k,x=roundmetric(p0.x),y=roundmetric(p0.y),offset=roundmetric(p0.distance(disturbed)-r),hard=roundmetric(min(p0.distance(roofs),p0.distance(floorzone))-r)) for i,k,p0,r in trees if p0.distance(disturbed)<r],min_stairs_to_roof_m=roundmetric(walk.distance(roofs)),masks=dict(Counter(t[1]for t in actions)),footprints=len(buildings),retained_stages=len(mesh['SykaiStages']),retained_homes=len(standins),retained_trees=len(trees),cross_route_wall_intersections=[(c['id'],b['id'])for c,segment in zip(crosses,lanes)for b in buildings if segment.intersection(walls[b['id']]).area>.001],opening_issues=[],wall_cut_fill=[])
 for b in buildings:
  for o in openings:
   if o['kit']!=b['kit']:continue
   span=b['width']if o['face'].endswith('Y')else b['depth']
   if abs(o['offset'])+o['clear_width']/2+.45>span/2 or o['head_or_spring']+o['arch_radius']+.15>b['eaves']:data['opening_issues'].append([b['id'],o['kind']])
  a=shp.segmentize(walls[b['id']],.5)
  cuts=[b['ffl']-L(x,y)for x,y in a.exterior.coords]
  data['wall_cut_fill'].append([b['id'],roundmetric(min(cuts)),roundmetric(max(cuts))])
 return data
audit=marks()

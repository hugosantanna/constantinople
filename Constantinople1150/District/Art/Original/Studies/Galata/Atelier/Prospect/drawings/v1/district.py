"""Select original surveyed roof groups. Output plan and height schedules, no meshes."""
from checks import *
from scipy.spatial import cKDTree
from scipy.ndimage import maximum_filter1d
from collections import defaultdict
def ground_plan():
    a=PATH[PATH[:,0]<8400,1:3].tolist()
    a.extend([[-1080,1320],[-1760,1360],[-2200,1570],[-3400,1510],[-4710,1300],[-4918,200]])
    return Polygon(a).buffer(0)
FRAME=ground_plan()
def observed():
    angles=[]; points=defaultdict(list)
    for shot in ['Headland','Across','Dome','WesternHills','Hero01']:
        for r in csv.DictReader(open(SITE/(shot+'.csv'),encoding='utf8')):
            m=r['model'];a=float(r['angle_deg']);d=float(r['metres']);ph=float(r['top_deg'])
            xy=EYE[:2]+d*vector(a)
            if m.startswith(('Quarter','Prospect','Domus_')):points[m].append(xy)
            if m.startswith(('Lateen','Kastellion','DistantTree'))or d<470 or not -5<=a<=174:continue
            angles.append([a,ph,d,m,shot])
    return points,angles
def topmarks():
    P=read(SRC/'Parts.json')
    # Code, title, control part, use, shape grade, landmark crest reference.
    rows=[
      ('01','Column of the Goths','Landmark_Goths','shaft','D'),
      ('02','Hagia Eirene','Landmark_Eirene','two domes','C'),
      ('03','Hagia Sophia','GreatDome','dome and shoulders','B/D'),
      ('04','Justinian','ImperialBronze','rider and column','D'),
      ('05','Carceres','Landmark_Carceres','masked upper lip only','D'),
      ('06','Column of Constantine','Landmark_Constantine','bare porphyry shaft','D'),
      ('07','Taurus','Landmark_Taurus','partly screened column','D'),
      ('08','Valens','Landmark_Valens','five turns','C'),
      ('09','Pantokrator','Landmark_Pantokrator','paired churches','C'),
      ('10','Holy Apostles','Landmark_Apostles','five domes','D')]
    marks=[]
    for code_,label,key,kind,grade in rows:
        mi,ma=np.asarray(P[key]['xyz_minmax']);x,y=(mi[:2]+ma[:2])*.5
        # Keep the bbox centre available separately even when the dome is eccentric.
        src=METRIC['reservations'];center=[x,y]
        if key=='Landmark_Eirene':
            e=src['eirene']['centre'];center=np.array(e)+rot(-.41,0,-3.5)
        if key=='Landmark_Apostles':center=src['apostles']['centre']
        if key=='Landmark_Pantokrator':center=np.array(src['pantokrator']['centre'])+rot(0,14.1,-14.5)
        a,ph,d=ray([x,y,ma[2]])
        marks.append(dict(code=code_,name=label,source=key,part=kind,appearance=grade,box_x=x,box_y=y,
                          crest_x=center[0],crest_y=center[1],h_top=ma[2],h_min=mi[2],box_x_m=round(ma[0]-mi[0],4),
                          box_y_m=round(ma[1]-mi[1],4),yaw_box_deg=round(a,4),pitch_box_deg=round(ph,4),range_m=round(d,2)))
    for row in marks:
        for k,z in row.items():
            if isinstance(z,(np.floating,float)):row[k]=round(float(z),5)
    records(S/'Markers.csv',marks)
    return marks
def profiles():
    points,angles=observed()
    bins={}
    for a,h,d,m,source in angles:
        k=round(a*25)
        if k not in bins or bins[k][1]<h:bins[k]=(a,h,d,m,source)
    table(S/'Profile.csv','angle_deg top_deg metres model source',[bins[k]for k in sorted(bins)])
    return points
def parcel_data():
    def item(code_,name,plan,ridge,eave,base,kind,source):
        a=np.asarray(plan,float);c=np.mean(a[:,:2],0)
        return dict(key=code_,model=name,source=source,xy=vec(c),eaves=tup(a[:,:2]),ridge_xy=tup(ridge),h_foot=round(base-WATER,4),
            h_eaves=round(eave-WATER,4),h_ridge=round(float(source_peak)-WATER,4),family=kind)
    def ridge2(a):
        a=np.asarray(a)[:,:2]
        if np.linalg.norm(a[1]-a[0])<np.linalg.norm(a[2]-a[1]):a=np.roll(a,-1,axis=0)
        return [(a[0]+a[3])/2,(a[1]+a[2])/2]
    for r in read(SITE/'Parcels.json'):
        source_peak=r['bbox_top']
        yield item('Q'+str(r['index']),r['model'],r['eaves'],np.asarray(r['ridge'])[:,:2],
                    r['eaves'][0][2],r['pose'][2],r['roof'],'Parcels')
    for r in read(SITE/'Domus.json'):
        source_peak=r['wall_top']+r['rise']
        yield item(r['name'],r['model'],r['roof'],ridge2(r['roof']),r['wall_top'],r['origin'][2],r['kind'],'Domus')
    for i,r in enumerate(read(SITE/'Scenery.json')):
        source_peak=r['max_z']
        yield item('S'+str(i),r['model'],r['bbox'],ridge2(r['bbox']),r['max_z']-1.17,r['pose'][2],'ridge','Scenery')
def roof_selection(pts,lots,nodes,towers):
    blocks,lines,stations,_=footprints(lots,nodes,towers)
    occupied=unary_union([*blocks.values(),*lines.values(),*stations.values(),LOCK]).buffer(.62)
    par=list(parcel_data())
    p=np.array([row['xy']for row in par])
    allplanes=sh.polygons(np.array([r['eaves']for r in par]))
    sh.prepare(FRAME);sh.prepare(occupied)
    good=sh.contains_xy(FRAME,*p.T)&~sh.intersects(occupied,allplanes)
    good&=(p[:,0]>-4700)&(p[:,1]<1300)
    # Apply an inland setback along each local bank face, excluding the opposite shore entirely.
    dist,j=cKDTree(PATH[PATH[:,0]<=5600,1:3]).query(p)
    good &= (dist>np.array(depth(PATH[j,0]))+4.2)
    pool=np.flatnonzero(good)
    key=defaultdict(list)
    for i in pool:key[par[i]['model']].append(i)
    # Take actual upper contours in all three sectors first.
    chosen={}
    for m,cloud in pts.items():
        ids=np.asarray(key[m],int)
        if not len(ids):continue
        dd,j=cKDTree(p[ids]).query(np.asarray(cloud))
        for i in np.unique(ids[j[dd<16]]):chosen[int(i)]='trace'
    anchor_count=len(chosen)
    # Secondary high and displaced lines of sight. Each search uses the same old plots.
    # An oblique roof never becomes an artificial continuous skyline wall.
    top=np.array([r['h_ridge']for r in par])
    for view,stride in [('Jetty',.28),('SurveyGlimpse',.45),('Saddle',.6),('SurveyTown',.7)]:
        eye=EYES[view]
        d=p-eye[:2]; r=np.linalg.norm(d,axis=1)
        a=np.degrees(np.arctan2(d[:,1],d[:,0]));a=np.where(a< -30,a+360,a)
        pitch=(top-eye[2])/r
        bins=np.floor(a/stride)
        for i in pool[np.lexsort((-pitch[pool],bins[pool]))][np.unique(bins[pool][np.lexsort((-pitch[pool],bins[pool]))],return_index=True)[1]]:
            chosen.setdefault(int(i),'crest')
    # Isolated front and middle street groups. An incomplete plan is intentional.
    for low,high,cell in [(0,160,30),(160,430,49),(430,880,75),(880,1750,110)]:
        band=pool[(dist[pool]>=low)&(dist[pool]<high)]
        seen=set()
        for i in band[np.argsort(-top[band])]:
            size=cell*(1 if -2100<p[i,0]<110 else 1.72)
            tile=(int(p[i,0]//size),int(p[i,1]//size))
            if tile in seen:continue
            seen.add(tile)
            chosen.setdefault(int(i),'fill')
    # Account for overlaps in raw inputs without modifying a parcel.
    keep=[];decisions=[];tree=sh.STRtree(allplanes)
    used=set()
    for i,why in chosen.items():
        overlap=next((j for j in tree.query(allplanes[i],predicate='intersects')if j in used and allplanes[j].intersection(allplanes[i]).area>4.),None)
        if overlap is not None:
            decisions.append((par[i]['key'],par[overlap]['key']))
            continue
        used.add(i);row=par[i];row['role']=why;row['inland_m']=round(float(dist[i]),2);row['bank_s']=0.
        keep.append(row)
    # Record chainage nearest the unmodified game bank.
    _,indices=cKDTree(PATH[PATH[:,0]<=5600,1:3]).query([r['xy']for r in keep])
    for r,k in zip(keep,indices):r['bank_s']=round(float(PATH[k,0]),3)
    emit(S/'Roofs.json',keep)
    table(S/'Conflicts.csv','withhold_in_study keep_in_study',decisions)
    print('Trace',anchor_count,'Input proposals',len(chosen),'Overlaps withheld',len(decisions),'Retained',len(keep),dict(Counter(r['role'] for r in keep)))
    return keep
def terrain_grid(path,keep,lots,nodes,towers):
    # A set of height observations. No faces, triangulation, or runtime placements.
    sys.path.insert(0,str(path/'District/Tools'))
    from district_land import ground_z
    def h(xy):
        return ground_z(*np.asarray(xy).T)-WATER
    sh.prepare(FRAME)
    rows=[]
    for spacing,lo,hi in [(38,0,150),(58,150,700),(82,700,2500)]:
        xs=np.arange(-4830,520,spacing)
        ys=np.arange(-1300,1290,spacing)
        p=np.array(np.meshgrid(xs,ys)).reshape(2,-1).T
        p=p[sh.contains_xy(FRAME,*p.T)]
        d,_=cKDTree(PATH[PATH[:,0]<5550,1:3]).query(p)
        p=p[(d>=lo)&(d<hi)]
        rows.extend([('relief',0,x,y,z) for (x,y),z in zip(p,h(p))])
    stations=np.unique(np.r_[np.arange(0,5550,23.),5550.])
    for v in [0,12,35]:
        p=np.array([axis(s,v)for s in stations])
        rows.extend([('shore'+str(v),s,x,y,z)for s,(x,y),z in zip(stations,p,h(p))])
    # Profile from Galata tip through the church. It includes the active waterline.
    for name,aim in [('Hagia',(0.,0.)),('Column',(-640.63467,386.97141)),('Apostles',(-2822.02289,350.50219))]:
        d=np.array(aim)-EYE[:2];r=np.linalg.norm(d);t=np.r_[np.arange(0.,r,2.5),r]
        p=EYE[:2]+t[:,None]*d/r
        table(S/('Section'+name+'.csv'),'from_eye x y h',fmt(np.c_[t,p,h(p)]))
    table(S/'Relief.csv','sample station x y h',[(k,s,*vec([x,y,z]))for k,s,x,y,z in rows])
    # Planting controls follow the original grove plots. No conjectural height above nearby roofline.
    groups=read(SITE/'OpenLand.json')
    xy=np.array([r['pose'][:2]for r in groups]);d,_=cKDTree(PATH[PATH[:,0]<5550,1:3]).query(xy)
    mask=sh.contains_xy(FRAME,*xy.T)&(d>45)&(d<540)&(xy[:,1]<900)
    cells={};grove=[]
    for i in np.flatnonzero(mask):
        x,y=xy[i]
        g=(int(x//64),int(y//64))
        if g in cells:continue
        cells[g]=1
        r=groups[i]
        grove.append([i,x,y,r['pose'][2]-WATER,round(4.5+(r['seed']%18)*.18,2)])
    table(S/'Groves.csv','OpenLand_index x y h_ground height_limit',grove)
    print('Terrain controls',len(rows),'grove sites',len(grove))
def run(work):
    lots,nodes,towers,l=publish()
    topmarks()
    keep=roof_selection(profiles(),lots,nodes,towers)
    terrain_grid(work,keep,lots,nodes,towers)
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('work',type=Path)
    run(ap.parse_args().work)

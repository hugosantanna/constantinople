"""Street trades attached to the quarter plan, in church metres.

Each artist module owns its sources. These occupational groupings, the two
household incidents and all their settings are invented. District labels
come from the planning study. They are not historical administrative limits.
"""
from collections import Counter, defaultdict
from dataclasses import dataclass
from importlib import import_module
from math import atan2, cos, degrees, hypot, radians, sin
from random import Random

import numpy as np
import shapely as shp
from shapely.strtree import STRtree
from shapely.ops import nearest_points

import district_land as land
from mason import Frame, Piece
from quarters_furnish import protected_paths
from stonework import OUT, chunks, emit, inspection, mesh_records, place, seedfor, stop


# Trade, suggested daytime costumes for either motif, number of shop groups,
# and minimum separation between repeated shops of this kind in metres.
_DISTRICTS = {
    'First hill':      ('firsthill',  ('Clerk','Seller'),   13,  84.),
    'Mese':            ('mese',       ('Cloth','Spinner'),  24,  83.),
    'Marmara':         ('marmara',    ('Seller','Cook'),    17, 106.),
    'East gardens':    ('east',       ('Gardener','Seller'), 4,  65.),
    'Mangana':         ('mangana',    ('Spice','Guest'),     4,  65.),
    'Acropolis':       ('acropolis',  ('Reader','Clerk'),    3, 108.),
    'Golden Horn':     ('horn',       ('Spinner','Seller'), 22, 100.),
    'Blachernae':      ('blachernai', ('Pilgrim','Guest'),   7, 115.),
    'Western gardens': ('western',    ('Gardener','Seller'),17, 142.),
    'Lykos':           ('lykos',      ('Gardener','Spinner'),26,146.),
    'Stoudios':        ('stoudios',   ('Clerk','Reader'),    7, 133.),
}
_STORIES = {'repair': ('Carpenter','Mason'), 'shortage': ('Spinner','Cloth')}


def _model(key,variant):
    return 'Ambience'+key.title()+str(variant)


def _library():
    from district_surfaces import dress_prop
    modules = {}
    for key in [r[0] for r in _DISTRICTS.values()]+list(_STORIES):
        artist = import_module('ambience_'+key)
        modules[key] = artist
        for variant in (0,1):
            p = Frame(Piece(_model(key,variant),df=False))
            artist.make(p,variant)
            dress_prop(p.mesh,key,variant)
            p.mesh.save(False)
    return modules


@dataclass
class Group:
    owner: int
    key: str
    edge: str
    pieces: tuple
    score: float


def _proposals(lots,story):
    """Build small tableaux in the house frame. Local +Y looks out.

    Partners straddle a door, work side by side or turn towards each other.
    A single lower piece can fit a narrow frontage. The two specific street
    incidents must keep both parts together and leave room for people.
    """
    sizes = {}
    for name,meta in mesh_records.items():
        if name.startswith('Ambience'):
            a,b = meta['bbox']
            sizes[name] = ((a[0]+b[0])*.5,(a[1]+b[1])*.5,b[0]-a[0],b[1]-a[1])

    for i,q in enumerate(lots):
        if not q.levels:
            continue
        core = -314.<q.x<-179. and -180.<q.y<75.
        if story and not core:
            continue
        trade = _DISTRICTS[q.zone][0]
        home = Frame(None,q.x,q.y,0.,q.yaw)
        hx,hy = q.width*.5,q.depth*.5
        for key in (_STORIES if story else (trade,)):
            rng = Random(seedfor('quarter-art/'+key+'/'+str(q.seed)))
            if not story and not q.near and rng.random()>.245 and key not in (
                    'acropolis','blachernai','mangana','east','stoudios'):
                continue
            if key=='repair' and q.levels==1:
                continue
            sides = [('front',0.,hy,0.,hx),('left',-hx,0.,90.,hy),
                     ('right',hx,0.,-90.,hy),('court',0.,-hy,180.,hx)]
            for edge,x,y,yaw,span in sides:
                face = home.sub(x,y,0.,yaw)
                front = edge=='front'
                if not story and edge=='court' and key not in (
                        'western','mangana','east','lykos','marmara') and rng.random()>.28:
                    continue
                for attempt in range(4 if story else 1):
                    side = (-1 if attempt%2 else 1) if story else rng.choice((-1,1))
                    flags = (0,1)
                    if not story and rng.random()<(.31 if front else .17):
                        flags = (rng.choice((0,1,1)),)
                    pieces = []
                    offset = 0. if not story or attempt<2 else rng.uniform(.57,1.3)
                    # House-sized stories retain their designed dimensions.
                    scales = [(1.,1.,1.) if story else (rng.uniform(.896,1.058),
                              rng.uniform(.912,1.047),rng.uniform(.937,1.054)) for _ in flags]
                    dims = [sizes[_model(key,k)] for k in flags]
                    widths = [a[2]*s[0] for a,s in zip(dims,scales)]
                    if front and len(flags)==2:
                        centres = [side*(span-widths[0]*.5-.206),
                                   -side*(span-widths[1]*.5-.206)]
                    elif len(flags)==1:
                        centres = [side*(span-widths[0]*.5-rng.uniform(.196,1.047))]
                    else:
                        gap = rng.uniform(.61,1.217)
                        shift = rng.uniform(-.61,.61)
                        centres = [shift+side*(widths[1]+gap)*.5,
                                   shift-side*(widths[0]+gap)*.5]
                    for k,u,dim,scale in zip(flags,centres,dims,scales):
                        cx,cy,w,d = dim
                        a = rng.uniform(-4.,4.) if k==0 else -side*rng.uniform(2.,15.)
                        if key=='repair' and k==0:
                            a = 0.
                        v = d*scale[1]*.5+.249+offset+abs(sin(radians(a)))*w*.5
                        if k:
                            v += rng.uniform(.012,1.15 if not front else .264)
                        frame = face.sub(u,v,0.,a)
                        ox,oy,_ = frame.pt(-cx*scale[0],-cy*scale[1],0.)
                        pieces.append((k,ox,oy,frame.a,*scale))
                    score = rng.uniform(0.,1.) + (1.15 if front else -.58 if edge=='court' else .24)
                    score += .81 if len(flags)==2 else 0.
                    if core:
                        score += 2.6
                    elif q.near:
                        score += 1.2
                    yield Group(i,key,edge,tuple(pieces),score)


class _Plan:
    def __init__(self,blocks,streets,survey,upright,views,furniture):
        self.blocks = np.asarray(blocks)
        shp.prepare(self.blocks)
        eyes = [shp.Point(v[1:3]) for v in views]
        for v in views:
            if v[3]-float(land.ground_z(*v[1:3]))<3.:
                a = radians(v[5])
                eyes.append(shp.LineString((v[1:3],(v[1]+cos(a)*8.,v[2]+sin(a)*8.))))
        self.obstacles = STRtree(upright)
        self.plots = STRtree(shp.polygons([r['envelope'] for r in survey]))
        self.lanes = STRtree([shp.Polygon(r['footprint'][0],r['footprint'][1:]) for r in streets])
        self.entries = STRtree(protected_paths(survey))
        self.props = STRtree([shp.Polygon(r['envelope']) for r in furniture])
        self.eyes = STRtree(eyes)

    def clear(self,items,walking=False):
        keep = np.ones(len(items),bool)
        checks = ((self.obstacles,.94),(self.plots,.36 if walking else .163),
                  (self.lanes,.397 if walking else .211),(self.entries,.94),
                  (self.props,.413 if walking else .315),(self.eyes,2.13))
        for tree,gap in checks:
            ids = np.flatnonzero(keep)
            a,_ = tree.query(items[ids],predicate='dwithin',distance=gap)
            keep[ids[a]] = False
        return keep

    def filter(self,lots,groups):
        if not groups:
            return
        keys = [_model(g.key,p[0]) for g in groups for p in g.pieces]
        poses = np.asarray([p[1:] for g in groups for p in g.pieces]).round(5)
        owner = [g.owner for g in groups for p in g.pieces]
        indices = np.repeat(np.arange(len(groups)),[len(g.pieces) for g in groups])
        boxes = np.array([mesh_records[k]['bbox'] for k in keys])[:,:,:2]
        sizes = boxes*poses[:,None,3:5]+np.array([[-.029],[.029]])
        x,y,yaw = poses[:,:3].T
        c,s = np.cos(np.radians(yaw)),np.sin(np.radians(yaw))
        def move(u,v):
            return np.stack((x[:,None]+u*c[:,None]-v*s[:,None],
                             y[:,None]+u*s[:,None]+v*c[:,None]),axis=-1)
        corners = move(sizes[:,[0,1,1,0],0],sizes[:,[0,0,1,1],1])
        shapes = shp.polygons(corners)
        ok = shp.contains(self.blocks[[lots[i].block for i in owner]],shapes)
        use = np.flatnonzero(ok)
        ok[use] &= self.clear(shapes[use])
        samples = np.concatenate((corners,(corners+np.roll(corners,1,axis=1))*.5,
                                  corners.mean(axis=1,keepdims=True)),axis=1)
        heights = land.ground_z(*samples.transpose(2,0,1))
        rise = np.ptp(heights,axis=1)
        ok &= land.dry(*samples.transpose(2,0,1),2.).all(axis=1)&(rise<.185)
        valid = np.ones(len(groups),bool)
        valid[indices[~ok]] = False
        # Every suggested person faces a working edge from outside the art.
        offsets_x = {_model('repair',1):-.728, _model('shortage',1):-.492}
        u = np.asarray([offsets_x.get(k,0.) for k in keys])
        stands = move(u[:,None],sizes[:,1,1:2]+.655)[:,0]
        stand_ok = self.clear(shp.points(stands),True)
        zh = land.ground_z(*stands.T)
        stand_ok &= (abs(zh-heights[:,-1])<.132)
        # A standing person needs room beside their partner's bench too.
        coupled = np.flatnonzero(indices[:-1]==indices[1:])
        anchor = shp.points(stands)
        other = coupled+1
        stand_ok[coupled] &= shp.distance(anchor[coupled],shapes[other])>.51
        stand_ok[other] &= shp.distance(anchor[other],shapes[coupled])>.51
        if groups[0].key in _STORIES:
            valid[indices[~stand_ok]] = False
        offsets = np.cumsum([0]+[len(g.pieces) for g in groups])
        for i in np.flatnonzero(valid):
            row = groups[i]
            j,k = offsets[i:i+2]
            if k-j==2 and shapes[j].distance(shapes[j+1])<.354:
                continue
            yield Setting(row,poses[j:k],shapes[j:k],heights[j:k],stands[j:k],zh[j:k],stand_ok[j:k])


@dataclass
class Setting:
    group: Group
    poses: np.ndarray
    shapes: np.ndarray
    h: np.ndarray
    stands: np.ndarray
    feet: np.ndarray
    free: np.ndarray

    def centre(self):
        return self.poses[:,:2].mean(axis=0)


def _approach(plan,setting):
    """Both workers can walk straight out to a lane with shoulder clearance."""
    paths = []
    for stand in setting.stands:
        foot = shp.Point(stand)
        if not len(plan.lanes.geometries):
            return []
        lane = plan.lanes.geometries[plan.lanes.nearest(foot)]
        point = nearest_points(foot,lane)[1]
        path = shp.LineString((foot,point))
        if (path.length>12. or any(path.distance(g)<.403 for g in setting.shapes)
                or any(tree.query(path,predicate='dwithin',distance=.403).size for tree in
                       (plan.plots,plan.props,plan.obstacles))):
            return []
        paths.append([round(c,5) for c in point.coords[0]])
    return paths


# Detail views are aimed over a worker's shoulder. Both the eye and the
# target are local to the corresponding prop, so a moved workshop still reads.
_DETAILS = {
    ('repair',0): ((.44,.02,3.492),(2.58,3.54),61.),
    ('repair',1): ((-.22,.128,.589),(1.117,2.123),66.),
    ('shortage',0): ((.592,.084,.828),(1.178,1.64),57.),
    ('shortage',1): ((-.157,.101,1.091),(.67,1.571),54.),
}


def _view(plan,entry,which=None):
    """Frame the group across the work fronts. Reject hidden or wet views."""
    row,poses,shapes,heights = entry.group,entry.poses,entry.shapes,entry.h
    members = range(len(poses)) if which is None else (which,)
    v = 0 if which is None else which
    x,y,a = poses[v,:3]
    frame = Frame(None,x,y,0.,a)
    ext = np.concatenate([np.asarray(shapes[i].exterior.coords)[:4] for i in members])
    dx,dy = (ext-[x,y]).T
    u,t = dx*frame.c+dy*frame.s,dy*frame.c-dx*frame.s
    mid = (u.min()+u.max())*.5
    top = max(heights[i].mean()+poses[i,5]*mesh_records[
        _model(row.key,row.pieces[i][0])]['bbox'][1][2] for i in members)
    ground = heights[v].mean()
    h = top-ground
    aim = ground+h*(.416 if h>2.6 else .575)
    # Upper and lower edges get breathing room even at widescreen aspect.
    distance = max(1.79,.782*np.ptp(u),1.36*h)
    centre = (t.max()+t.min())*.5
    px,py,_ = frame.pt(mid,centre,0.)
    views = []
    if which is None:
        angles = ((.19,1.132),(-.22,1.079),(.039,.95),(-.346,.932),(.375,.981),(-.062,.847))
        positions = [(mid+distance*side,centre+distance*factor,
                      min(88.,72.+max(0.,1.09-factor)*54.)) for side,factor in angles]
    else:
        (tx,ty,tz),(u,v),lens = _DETAILS[row.key,which]
        px,py,_ = frame.pt(tx,ty,0.)
        aim = ground+tz-.008
        positions = [(u,v,lens),(-u,v,lens),(u*.746,v*1.283,lens+5.),
                     (-u*.746,v*1.283,lens+5.)]
    for u,v,lens in positions:
        ex,ey,_ = frame.pt(u,v,0.)
        eye = shp.Point(ex,ey)
        fan = shp.MultiPoint([*ext,(ex,ey)]).convex_hull
        if any(tree.query(fan,predicate='dwithin',distance=gap).size for tree,gap in (
                (plan.obstacles,.41),(plan.plots,.107),(plan.props,.119))):
            continue
        if any(fan.distance(g)<.09 for k,g in enumerate(shapes) if k not in members):
            continue
        if which is not None:
            look = shp.LineString(((px,py),(ex,ey)))
            if any(look.distance(shp.Point(p))<.379 for p in entry.stands):
                continue
        if not land.dry(ex,ey,2.):
            continue
        road = bool(plan.lanes.query(eye,predicate='intersects').size)
        z = float(land.ground_z(ex,ey)) + (.027 if road else 0.)
        if abs(z-ground)>.18*distance:
            continue
        pitch = degrees(atan2(aim-(z+1.699),hypot(ex-px,ey-py)))
        yaw = degrees(atan2(py-ey,px-ex))
        shot = [ex,ey,z,pitch,yaw,lens]
        if which is not None or road:
            return shot
        views.append(shot)
    return views[0] if views else None


# Preserve the two authored compositions as long as their approaches remain open.
# If a house moves or disappears, other leads still have to pass the same tests.
_PREFERRED = {'repair': (1586109825,'First hill'), 'shortage': (2404038261,'Mese')}


def _stories(plan,lots):
    options = list(plan.filter(lots,list(_proposals(lots,True))))
    selected = []
    for key,(seed,zone) in _PREFERRED.items():
        rows = [r for r in options if r.group.key==key]
        def rank(r):
            home = lots[r.group.owner]
            return home.seed==seed,home.zone==zone,r.group.score
        for item in sorted(rows,key=rank,reverse=True):
            if any(hypot(*(item.centre()-p))<46. for p in selected):
                continue
            paths = _approach(plan,item)
            if not paths:
                continue
            shots = [_view(plan,item,k) for k in (None,0,1)]
            if all(shots):
                selected.append(item.centre())
                yield item,shots,paths
                break
        else:
            raise ValueError('No visible and accessible household pair for '+key)


def _regional(plan,lots,used):
    """A handful of related workshops and occasional lone details.

    Every cluster owns a different house. A constant interval never dictates
    a position. Reserve space around every earlier cluster for its approach,
    then apply a longer separation between copies of the same artwork.
    """
    rows = list(plan.filter(lots,list(_proposals(lots,False))))
    by_zone = defaultdict(list)
    for row in rows:
        q = lots[row.group.owner]
        by_zone[q.zone].append(row)

    for zone,(_,_,limit,gap) in _DISTRICTS.items():
        if not by_zone[zone]:
            continue
        # A good first view shows both compositions beside one another.
        # Later shops take some of the smaller frontage pockets.
        def score(item):
            return (item.group.score+.41*item.free.mean()
                    -.55*np.ptp(item.h,axis=1).max())
        ordered = sorted(by_zone[zone],key=score,reverse=True)
        centres = []
        chosen = []
        singles = round(.23*limit)
        preferred = [r for r in ordered if len(r.poses)==2]
        individual = [r for r in ordered if len(r.poses)==1]
        for pool,stop_after in ((preferred,1),(individual,singles+1),(ordered,limit)):
            for row in pool:
                if len(centres)>=stop_after:
                    break
                p = row.centre()
                if any(hypot(p[0]-x,p[1]-y)<gap for x,y in centres):
                    continue
                if any(hypot(p[0]-x,p[1]-y)<26. for x,y in used):
                    continue
                shots = []
                if not centres:
                    wide = _view(plan,row)
                    if not wide:
                        continue
                    shots.append(wide)
                centres.append(p)
                used.append(p)
                chosen.append((row,shots))
        if not chosen:
            continue
        # On broad rural lots a pair separated by the front door may span
        # thirteen metres. Prefer a joint view where the tools fill the frame.
        def span(i):
            row = chosen[i][0]
            if len(row.poses)<2:
                return 100.
            return hypot(*(row.poses[0,:2]-row.poses[1,:2]))+.075*np.ptp(row.h)
        focus,wide = 0,chosen[0][1]
        if span(0)>4.2:
            for i in sorted(range(1,len(chosen)),key=span):
                if span(i)>=span(0):
                    break
                shot = _view(plan,chosen[i][0])
                if shot:
                    focus,wide = i,[shot]
                    break
        for i,(row,_) in enumerate(chosen):
            yield row,wide if i==focus else [],[]


def _place(entry,lots,artist,focus,approaches):
    row = entry.group
    q = lots[row.owner]
    key = row.key
    story = key in _STORIES
    roles = _STORIES[key] if story else _DISTRICTS[q.zone][1]
    cluster = '%s/%d/%d'%(key,q.block,q.seed)
    records = []
    for i,p in enumerate(row.pieces):
        variant = p[0]
        x,y,a,sx,sy,sz = entry.poses[i]
        h = entry.h[i]
        z = float(h.mean())-.008
        model = _model(key,variant)
        high = float(mesh_records[model]['bbox'][1][2])*sz
        limit = 159. if story else 124. if high>2.38 else 91.
        place(model,(x,y,z),a,(sx,sy,sz),limit=limit)
        pose = chunks[-1][1:8]
        footprint = np.asarray(entry.shapes[i].exterior.coords)[:4].round(5).tolist()
        stand = None
        if entry.free[i]:
            stand = np.round([*entry.stands[i],entry.feet[i],(a+90.)%360.-180.],5).tolist()
        records.append(dict(
            model=model,pose=pose,x=pose[0],y=pose[1],z=pose[2],yaw=pose[3],
            limit=limit,source=[q.block,q.seed],position=row.edge,cluster=cluster,
            district=q.zone,key=key,variant=variant,motif=artist.MOTIFS[variant],
            footprint=footprint,grade=round(float(np.ptp(h)),5),
            assignments=[roles[variant]] if stand else [],stand=stand,
            approach=approaches[i] if approaches else None,
            focus=focus,night=False,evidence='E' if story else 'D'))
    return records


def _stop(name,shot,hold):
    x,y,z,pitch,yaw,lens = shot
    return stop(name,*[round(float(t),5) for t in (x,y,z,pitch,yaw)],hold,True)+[round(lens,2)]


def build(lots,blocks,streets,survey,upright,views,furniture):
    """Add scenery only, after quarter furniture. Return the actor survey."""
    modules = _library()
    plan = _Plan(blocks,streets,survey,upright,views,furniture)
    records = []
    used = []
    scenes = {}
    for entry,shots,paths in _stories(plan,lots):
        key = entry.group.key
        used.append(entry.centre())
        records.extend(_place(entry,lots,modules[key],True,paths))
        scenes[key] = shots
    for entry,shots,paths in _regional(plan,lots,used):
        key = entry.group.key
        records.extend(_place(entry,lots,modules[key],bool(shots),paths))
        if shots:
            scenes[key] = shots

    route = []
    for key in ('firsthill','repair','mese','shortage','marmara','east','mangana',
                'acropolis','horn','blachernai','western','lykos','stoudios'):
        if key in scenes:
            tags = {'repair':('Kitchen','Scaffold','Lime'),
                    'shortage':('Menders','Horse','Till')}.get(key,(key.title(),))
            for shot,tag in zip(scenes[key],tags):
                route.append(_stop(tag,shot,2.68 if key in _STORIES else 2.15))
    inspection('QuarterArt',route)
    report = dict(metres='church',collision=False,inspection='QuarterArt',
                  counts=dict(Counter(r['key'] for r in records)),
                  assignments=sum(bool(r['stand']) for r in records),
                  artists={k:dict(title=m.TITLE,sources=m.SOURCES,motifs=m.MOTIFS)
                           for k,m in modules.items()},placements=records)
    emit(OUT/'Ambience.json',report)
    print('Quarter art',len(used),'households',len(records),'pieces',
          len(route),'views',report['counts'],flush=True)
    return records

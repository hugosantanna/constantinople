"""Independent inventory, support and clearance checks for the sea gate."""
import json
from math import radians,cos,sin
import numpy as np
from shapely.affinity import rotate
from shapely.geometry import box,LineString,Point
from stonework import DATA
from sight import Probe
from headcheck import route


def checked_stock(w):
    book=w['wares']
    probe=Probe(False,bounds=([383.,-459.,-37.],[518.,-349.,-26.]),manifest=w)
    allstock=[]
    paths={}
    for name in ('ManganaWalk','Moorings','Boarding'):
        paths[name]=LineString([p[1:3] for p in route(name)])
    errors=[]
    for p in book['places']:
        if p['at'][0]<383.:continue
        spec=book['types'][p['kind']]
        key=p['id']
        x,y,z=p['at']
        lo,hi=spec['bounds']
        angle=radians(p['yaw'])
        a,b=cos(angle),sin(angle)
        shape=rotate(box(x+lo[0],y+lo[1],x+hi[0],y+hi[1]),p['yaw'],(x,y))
        low,high=z+lo[2],z+hi[2]
        for other,area,l,h in allstock:
            if low<h and high>l and shape.intersection(area).area>.00012:
                errors.append((key,'crosses',other))
        allstock.append((key,shape,low,high))
        for label,path in paths.items():
            if path.distance(shape)<.341:errors.append((label,'path',key,round(path.distance(shape),3)))
        # Pick the true table top from its UCX hull. All other supports
        # must be solid static floors or deck surfaces at the right Z.
        if p['group'].startswith('Catch') or p['group']=='Quay':
            table=next(row for row in book['places'] if
                       row['group']==p['group'] and row['kind']=='TrestleTable')
            if low>table['at'][2]+.68:
                actual=table['at'][2]+book['types']['TrestleTable']['bounds'][1][2]
                if abs(low-actual)>.004:errors.append((key,'table offset',low-actual))
                continue
        pts=[]
        for u in [0.,lo[0]*.71,hi[0]*.71]:
            for v in [0.,lo[1]*.71,hi[1]*.71]:
                pts.append([x+a*u-b*v,y+a*v+b*u,low+max(.35,high-low+.03)])
        distance,ids=probe.cast(np.asarray(pts),[0.,0.,-1.])
        diff=pts[0][2]-distance-low
        if np.max(abs(diff))>.02:
            j=np.argmax(abs(diff))
            errors.append((key,'floor',probe.names[ids[j]],round(float(diff[j]),3)))
    assert len(allstock)>=100 and len(set(p[0] for p in allstock))==len(allstock)
    for label in ['QuayShoulder','QuayTrade','SeaDrop','SeaFilm','DockGoods','ShoreViews','WetDetails']:
        for pose in route(label):
            d,key=min((shape.distance(Point(pose[1:3])),k) for k,shape,_,__ in allstock)
            if d<.32:errors.append((label,pose[0],key,round(d,3)))
    if errors:raise ValueError(errors)
    print(len(allstock),'waterfront wares. Checked support, overlap, walking routes and camera positions.')


if __name__=='__main__':
    checked_stock(json.loads((DATA/'world.json').read_text('utf8')))

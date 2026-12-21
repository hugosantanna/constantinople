"""Read back the First Hill backdrop from campaign.py. No editor or GPU."""
import json
from math import cos, hypot, pi, radians, sin

import numpy as np
import shapely

import boukoleon_ships_routes as fleet
import campaign_mesh as mesh
from coast_ground import Bank
import marmara_site as site
import stonework as sw
from west_coast import COPSE, PREFIX, WALL, reserve


def local(points,row):
    name,x,y,z,angle,sx,sy,sz,*_=row
    u,v=site.local(x,y)
    theta=radians(angle-site.ANGLE)
    a,b=cos(theta),sin(theta)
    rot=np.array([[a,b,0.],[-b,a,0.],[0.,0.,1.]])
    return (points.astype('d')*[sx,sy,sz])@rot+[u,v,z-site.SEA]


def clear_line(eye,target,tri):
    # Segment vs all new scenic triangles, with both face windings allowed.
    d=target-eye
    a,b,c=tri[:,0],tri[:,1],tri[:,2]
    u,v=b-a,c-a
    s=eye-a
    p=np.cross(d,v)
    q=np.cross(s,u)
    dot=lambda x,y:(x*y).sum(axis=1)
    det=dot(p,u)
    inv=np.divide(1.,det,where=abs(det)>1.e-8,out=np.zeros_like(det))
    m,n,t=dot(s,p)*inv,dot(q,d)*inv,dot(q,v)*inv
    return not np.any((m>=0)&(n>=0)&(m+n<=1.)&(t>0.)&(t<1.))


def lanes():
    for boat in fleet.VESSELS:
        radius=hypot(boat.beam,boat.length)*.5+1.
        if boat.course=='Fixed':
            path=shapely.Point(*fleet.LAUNCH)
        elif boat.course=='Drift':
            path=shapely.Point(*fleet.NET)
            radius+=1.51
        else:
            period=fleet.COURSES[boat.course][-1][0]
            path=shapely.LineString([fleet.position(boat,t)[:2] for t in np.arange(0.,period,.25)])
        yield boat.key,path,radius


def check(scene,world,read=None):
    if read is None:
        read=lambda name:mesh.load(scene/(name+'.regia'))
    actors=world['actors']
    models=world['meshes']
    bank=Bank(scene)
    edge=shapely.LineString(WALL)
    points=[edge.interpolate(t) for t in np.arange(0.,edge.length,.5)]
    heights=[bank(p.x,p.y) for p in points]
    assert min(heights)>0. and max(heights)<4.
    protected=reserve(actors,models,scene)
    routes=list(lanes())
    cache={}
    triangles=[]
    rooted=0
    all_rows=[a for a in actors if a[0].startswith(PREFIX)]
    for row in all_rows:
        key=row[0]
        meta=models[key]
        assert row[-2] and not row[-1] and not meta['proxy'] and not meta['collision'] and not meta['df']
        if key not in cache:
            cache[key]=read(key)
        v,f=cache[key]
        pts=local(v['pos'],row)
        triangles.append(pts[f[:,:3]])
        if key.endswith(('Cypress','Fig','Scrub','Copse')):
            anchors=COPSE if key.endswith('Copse') else ((0.,0.,1.,1.),)
            for x,y,w,h in anchors:
                u,v,z=local(np.array([[x,y,0.]]),row)[0]
                dz=bank(u,v)-z
                assert z>0. and -3.3*row[7]<dz<h*row[7],(key,u,v,dz)
                rooted+=1
    tri=np.concatenate(triangles)
    xy=tri[:,:,:2]
    x,y=site.world(xy[:,:,0],xy[:,:,1])[:2]
    # A whole triangle must lie past a supporting line of the walking rim.
    distance=np.full(len(tri),-np.inf)
    for a,b,c in mesh.planes():
        distance=np.maximum(distance,(-a*x-b*y-c).min(axis=1))
    assert min(distance)>1.
    for batch in np.array_split(xy,16):
        overlaps=protected.query(shapely.polygons(batch),predicate='intersects')
        assert overlaps.shape[1]==0,'roof, church, tree or lane conflict'
    footprints=[shapely.box(*t[:,:,:2].min(axis=(0,1)),*t[:,:,:2].max(axis=(0,1))) for t in triangles]
    clearances={key:round(min(p.distance(route) for p in footprints)-r,2)
                for key,route,r in routes}
    assert min(clearances.values())>15.,clearances
    # The crown of the original Sergios and Bakchos, from the three
    # western-facing shot origins in the EastHarbourViews inspection.
    landmark=next(a for a in actors if a[0]=='FH_DistanceSergios')
    dome=local(read(landmark[0])[0]['pos'],landmark)
    crown=dome[dome[:,2]>31.].mean(axis=0)
    eyes=((175.312953,762.552424,11.101),(143.244411,743.8546,-32.599),
          (40.36843,768.487556,-31.599))
    for x,y,z in eyes:
        eye=np.array([*site.local(x,y),z-site.SEA+1.699])
        assert clear_line(eye,crown,tri),'new obstruction in front of the church'
    return dict(models=len(cache),placements=len(all_rows),uniqueTriangles=sum(models[n]['triangles'] for n in cache),
                placedTriangles=len(tri),rooted=rooted,rimMetres=round(min(distance),3),
                hullClearanceMetres=clearances,wallProbes=len(points),dryMetres=round(min(heights),3),
                clearDomeRays=len(eyes))


if __name__=='__main__':
    directory=sw.OUT/'Campaign'/'Scene'
    manifest=json.loads((directory/'world.json').read_bytes())
    print(json.dumps(check(directory,manifest),indent=1))

"""Geometry-only audit of a saved St George church. No editor is required."""
import argparse
import json
from pathlib import Path

import numpy as np
import stonework as sw
from monastery_church import VIEWS, WALK, build
from george_mosaic import PITCH
from monastery_church_body import BAY, CORNERS, EDGE
from monastery_church_stone import STONES
from monastery_church_front import NARTHEX, NORTH_DOOR, PORTAL_HALF, WEST
from monastery_site import NAOS, ORIGIN, point
from sight import Probe, read_mesh


def isolated(materials):
    """Export just the church in Checks, borrowing only a material dictionary."""
    import mangana_finishes
    import monastery_craft
    out=sw.OUT/'Campaign'/'ChurchProof'/'Scene'
    out.mkdir(parents=True,exist_ok=True)
    sw.DATA=out
    source=json.loads(materials.read_bytes())
    world={'materials':source['materials']}
    sw.surfaces.update(world['materials'])
    mangana_finishes.register(world)
    monastery_craft.register()
    facts=build(world)
    world.update(actors=sw.chunks,meshes=sw.mesh_records,lights=sw.lights,church=facts)
    sw.emit(out/'world.json',world)
    return out


def coords(x,y,z):
    return np.stack(np.broadcast_arrays(*point(x,y,z)),axis=-1)


def samples(path):
    for a,b in zip(path,path[1:]):
        count=max(2,int(np.linalg.norm(np.subtract(b,a))/.066))
        yield np.linspace(a,b,count)


def route(probe,visual):
    # Exact movement from the court, plus the usable aisles, threshold of
    # the sanctuary, west side doors and the eastern and southern rooms.
    routes=[[p[:2] for p in WALK],
            [(-17.61,0.),(6.59,0.),(11.47,0.)],
            [(0.,0.),(0.,8.31),(0.,13.19)],
            [(NARTHEX,-12.904),(NARTHEX,9.19)],
            [(NARTHEX,-13.211),(NORTH_DOOR,-13.211)]]
    for s in (-1,1):
        routes.extend([[(-17.28,4.67*s),(NARTHEX,4.67*s)],
                       [(NARTHEX,s*BAY),(BAY,s*BAY),(12.886,s*BAY)],
                       [(s*BAY,-BAY),(s*BAY,BAY)]])
    pts=np.concatenate([p for path in routes for p in samples(path)])
    x,y=pts.T
    # The flight proxies are ramps. A common garden slab supplied by the
    # site covers the court outside the two flights.
    d,ids=probe.cast(coords(x,y,1.223),(0.,0.,-1.))
    garden=(x<-17.619)|(y<-16.199)
    feet=np.where(garden & (ids<0),0.,1.223-d)
    on_steps=(x<np.where(np.abs(y)>3.55,-16.176,-16.314))|(y<-14.999)
    valid=np.where(on_steps,(feet>-.02)&(feet<NAOS+.026),
                   (feet>=NAOS-.004)&(feet<NAOS+.17))
    if not valid.all():
        i=np.where(~valid)[0][0]
        raise AssertionError(('Missing floor or obstruction',visual,pts[i],feet[i],probe.names[ids[i]]))
    d,ids=probe.cast(coords(x,y,feet+.11),(0.,0.,1.))
    if d.min()<2.12:
        i=d.argmin()
        raise AssertionError(('Low lintel',visual,pts[i],d[i],probe.names[ids[i]]))
    theta=np.arange(24)*np.pi/12
    a=np.cos(theta)
    b=np.sin(theta)
    dirs=np.stack([ORIGIN.c*a-ORIGIN.s*b,ORIGIN.s*a+ORIGIN.c*b,np.zeros_like(a)],axis=-1)
    # Radius around the visitor sampled at the knees, chest and eye.
    clear=[]
    for dz in (.491,1.116,1.779):
        d,ids=probe.cast(coords(x,y,feet+dz)[:,None,:],dirs)
        j,k=np.unravel_index(d.argmin(),d.shape)
        if d[j,k]<.493:
            raise AssertionError(('Blocked walk',visual,pts[j],dz,d[j,k],probe.names[ids[j,k]]))
        clear.append(d[j,k])
    return dict(stations=len(x),clearRadius=round(float(min(clear)),3))


def portal(probe):
    """Measure the occupied width, including both cast bronze pulls."""
    x,z=np.mgrid[-16.49:-10.79:.011,.57:2.77:.007]
    o=coords(x,0.,z)
    spans=[probe.cast(o,(-ORIGIN.s*i,ORIGIN.c*i,0.))[0] for i in (-1,1)]
    width=float(min(np.min(d) for d in spans))*2
    if not 3.<=width<=2*PORTAL_HALF:
        raise AssertionError(('West clearance',width))
    return round(width,3)


def enclosing(probe):
    """A visible ray may reach the sky only if it passes through an open door."""
    a,t=np.mgrid[1.:90.:.25,-180.:180.:.25]
    elev,az=np.deg2rad(a),np.deg2rad(t)
    dx,dy,dz=np.cos(az)*np.cos(elev),np.sin(az)*np.cos(elev),np.sin(elev)
    rays=np.stack((ORIGIN.c*dx-ORIGIN.s*dy,ORIGIN.s*dx+ORIGIN.c*dy,dz),axis=-1)
    positions=((0.,0.),*CORNERS,(NARTHEX,0.),(-8.,0.),(0.,BAY),(0.,-BAY),(9.,0.),(13.,0.),(0.,13.))
    total=0
    doors=0
    for x,y in positions:
        _,ids=probe.cast(point(x,y,2.),rays)
        miss=ids<0
        total+=int(ids.size)
        doors+=int(miss.sum())
        if not miss.any():
            continue
        ux,uy,uz=dx[miss],dy[miss],dz[miss]
        def aperture(offset,ax,centre,ay,width,top):
            length=offset/np.where(np.abs(ax)>.00001,ax,.00001)
            return (length>0.)&(np.abs(centre+length*ay)<width*.5+.006)&(2.+length*uz<top+NAOS+.006)
        ok=aperture(WEST-x,ux,y,uy,2*PORTAL_HALF,3.22)
        for yc in (-4.67,4.67):
            ok|=aperture(WEST-x,ux,y-yc,uy,1.85,2.87)
        for xc,w in ((NORTH_DOOR,1.838),(NARTHEX,1.6)):
            ok|=aperture(-EDGE-y,uy,x-xc,ux,w,2.845)
        if not ok.all():
            i=np.where(~ok)[0][0]
            raise AssertionError(('Exposed roof or wall',x,y,int((~ok).sum()),a[miss][i],t[miss][i]))
    if doors==0:
        raise AssertionError('No open door sightlines in the shell')
    return dict(tested=total,doorSightlines=doors,leaks=0)


def sightlines(probe):
    z=NAOS+15.566
    origin=point(0.,0.,z)
    a=(np.arange(16)+.134)*np.pi/8
    dx=ORIGIN.c*np.cos(a)-ORIGIN.s*np.sin(a)
    dy=ORIGIN.s*np.cos(a)+ORIGIN.c*np.sin(a)
    _,ids=probe.cast(origin,np.stack([dx,dy,0*a],axis=-1))
    # The glass admits light during baking and is separate from the masonry.
    if not np.all(probe.names[ids]=='FH_GeorgeDrumLightHigh'):
        raise AssertionError(('Obscured drum light',probe.names[ids]))
    # Straight through the lamp ring. A foundation pier in this volume
    # would mask the central dome or interrupt the player's floor.
    d,ids=probe.cast(point(0.,0.,NAOS+.1),(0.,0.,1.))
    if (probe.names[ids]!='FH_GeorgeChurchCrown') or float(d)<22.:
        raise AssertionError(('Interrupted crossing',d,probe.names[ids]))
    views={}
    for tag,x,y,h,yaw,pitch,_ in VIEWS:
        a=np.radians(yaw+ORIGIN.a)
        b=np.radians(pitch)
        d,ids=probe.cast(point(x,y,h+1.64),(np.cos(a)*np.cos(b),np.sin(a)*np.cos(b),np.sin(b)))
        views[tag]=str(probe.names[ids])
        if d<.407:
            raise AssertionError(('View too close',tag,d,views[tag]))
    for tag,part in (('Patron','ChurchFurnishings'),('Portal','WestBronze'),('Dome','ChurchCrown')):
        if views[tag]!='FH_George'+part:
            raise AssertionError(('Missing subject',tag,views[tag]))
    return dict(clearDrumLights=16,views=views)


def audit(folder):
    manifest=json.loads((folder/'world.json').read_bytes())
    meshes=manifest['meshes']
    materials=manifest['materials']
    tags=('GreatSupport','Westwork','Eastwork','ArmArcades','Ambulatory','Church','WestBronze',
          'CrossArm','ChapelRoof','Drum','Carved','Impost','Figured','Suspension')
    names=tuple('FH_George'+key for key in tags)

    def keep(name,description):
        return name.startswith(names)

    used={k:v for k,v in meshes.items() if keep(k,v)}
    if 'FH_GeorgeChurchCrown' not in used:
        raise AssertionError('The chosen scene has no St George of Mangana church')
    active={key for entry in used.values() for key in entry['materials']}
    borrowed=active & {'Verde','Cipollino','Porphyry','RedMarble','Pavonazzetto','Proconnesian'}
    expected=set(STONES)|set(PITCH)|{'FG_Portal','FG_Marble','FG_Paving','FG_Sectile'}
    if borrowed or expected-active:
        raise AssertionError(('Church surface regression',sorted(borrowed),sorted(expected-active)))
    for key in sorted(set(STONES)|set(PITCH)):
        if not all(materials[key][slot]==key+'_'+kind for slot,kind in
                   (('colorMap','C'),('normalMap','N'),('armMap','M'))):
            raise AssertionError(('Incomplete map set',key))
    for k,m in used.items():
        for key in m['materials']:
            if key not in materials:
                raise AssertionError(('Missing material',k,key))
        v,t=read_mesh(k,folder)
        for key in ('pos','normal','uv'):
            if not np.isfinite(v[key]).all():
                raise AssertionError(('Non-finite vertex data',k,key))
        if len(t)!=m['triangles'] or t[:,:3].max()>=len(v) or t.min()<0:
            raise AssertionError(('Invalid mesh indices',k,len(v),len(t)))
    poses=[r for r in manifest['actors'] if r[0] in used]
    report=dict(meshes=len(used),placements=len(poses),churchSurfaces=sorted(set(STONES)|set(PITCH)),
                uniqueTriangles=sum(m['triangles'] for m in used.values()),
                placedTriangles=sum(used[r[0]]['triangles'] for r in poses))
    for visual in (False,True):
        probe=Probe(manifest=manifest,folder=folder,visual=visual,filter=keep)
        lane=route(probe,visual)
        lane.update(westWidth=portal(probe))
        report['visible' if visual else 'collision']=lane
        if visual:
            report['shell']=enclosing(probe)
            report.update(sightlines(probe))
    return report


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    group=parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--materials',type=Path,help='Read base world.json and export the isolated church to Checks')
    group.add_argument('--scene',type=Path,help='Inspect this saved church scene directory without exporting')
    arg=parser.parse_args()
    folder=isolated(arg.materials) if arg.materials else arg.scene
    print(json.dumps(audit(folder),indent=2))
